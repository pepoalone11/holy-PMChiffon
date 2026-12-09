#!/usr/bin/env python3
"""Render a 9:16 paper-cutout cartoon short video from storyboard.json."""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import edge_tts
from PIL import Image, ImageDraw, ImageFont

DEFAULT_VOICE = "en-US-AndrewNeural"
DEFAULT_BGM_DIR = Path("~/Movies/paper-story/_bgm")
BGM_EXTENSIONS = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}
DEFAULT_FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Black.ttf",
    "/System/Library/Fonts/Supplemental/Impact.ttf",
    "/System/Library/Fonts/HelveticaNeue.ttc",
]
CAPTION_BAND_HEIGHT = 420
CAPTION_BAND_Y = 1220


@dataclass
class WordTiming:
    text: str
    start: float
    end: float


@dataclass
class CaptionChunk:
    words: list[WordTiming]
    start: float
    end: float


@dataclass
class SceneRenderInfo:
    scene_id: int
    image_path: Path
    audio_path: Path
    padded_audio_path: Path
    clip_path: Path
    speech_duration: float
    slot_duration: float
    motion: str
    words: list[WordTiming]


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    """Run a subprocess command and raise a clear error on failure."""
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(cmd)}\n"
            f"STDERR:\n{proc.stderr.strip()}"
        )
    return proc


def probe_duration(media_path: Path) -> float:
    """Return media duration in seconds using ffprobe."""
    proc = run_cmd(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ]
    )
    return float(proc.stdout.strip())


def _proportional_word_timings(
    text: str, start_sec: float, duration_sec: float
) -> list[WordTiming]:
    """Fallback word splitter when a voice only emits SentenceBoundary."""
    raw_words = [w for w in text.strip().split() if w]
    if not raw_words:
        return []
    weights = [max(len(w), 1) for w in raw_words]
    total_weight = sum(weights)
    cursor = start_sec
    result: list[WordTiming] = []
    for word, weight in zip(raw_words, weights):
        word_dur = duration_sec * (weight / total_weight)
        result.append(WordTiming(text=word, start=cursor, end=cursor + word_dur))
        cursor += word_dur
    return result


async def _synthesize_tts_async(
    text: str, voice: str, rate: str, out_mp3: Path
) -> list[WordTiming]:
    """Synthesize Edge TTS audio and extract word-level timings."""
    last_exc: Exception | None = None
    for attempt in range(3):
        if attempt > 0:
            await asyncio.sleep(1.5 * attempt)
        for boundary in ("WordBoundary", "SentenceBoundary"):
            communicate = edge_tts.Communicate(
                text=text, voice=voice, rate=rate, boundary=boundary
            )
            events: list[dict[str, Any]] = []
            audio_chunks: list[bytes] = []
            try:
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        audio_chunks.append(chunk["data"])
                    else:
                        events.append(chunk)
            except edge_tts.exceptions.NoAudioReceived as exc:
                last_exc = exc
                continue

            if not audio_chunks:
                continue

            out_mp3.write_bytes(b"".join(audio_chunks))
            timings: list[WordTiming] = []
            if boundary == "WordBoundary":
                for ev in events:
                    ev_text = str(ev.get("text", "")).strip()
                    if not ev_text:
                        continue
                    start_s = float(ev["offset"]) / 10_000_000.0
                    dur_s = max(float(ev["duration"]) / 10_000_000.0, 0.08)
                    timings.append(
                        WordTiming(text=ev_text, start=start_s, end=start_s + dur_s)
                    )
            else:
                for ev in events:
                    ev_text = str(ev.get("text", "")).strip()
                    start_s = float(ev["offset"]) / 10_000_000.0
                    dur_s = max(float(ev["duration"]) / 10_000_000.0, 0.2)
                    timings.extend(_proportional_word_timings(ev_text, start_s, dur_s))

            if not timings:
                dur = probe_duration(out_mp3)
                timings = _proportional_word_timings(text, 0.0, dur)
            return timings

    if last_exc is not None:
        raise last_exc
    raise RuntimeError(f"Failed to synthesize TTS for voice={voice}")


def synthesize_tts(text: str, voice: str, rate: str, out_mp3: Path) -> list[WordTiming]:
    """Synchronous wrapper for Edge TTS synthesis."""
    return asyncio.run(_synthesize_tts_async(text, voice, rate, out_mp3))


def pad_audio(in_mp3: Path, out_wav: Path, pad_sec: float) -> float:
    """Convert MP3 to 48kHz stereo WAV with trailing silence padding."""
    run_cmd(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(in_mp3),
            "-af",
            f"apad=pad_dur={pad_sec:.3f}",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            str(out_wav),
        ]
    )
    return probe_duration(out_wav)


def motion_filter(motion: str, frames: int, width: int, height: int, fps: int) -> str:
    """Build ffmpeg zoompan filter expression for smooth Ken Burns motion."""
    frames = max(frames, 2)
    denom = frames - 1
    up_w, up_h = width * 2, height * 2

    if motion == "zoom_out":
        expr = f"z='1.12-0.12*on/{denom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
    elif motion == "pan_left":
        expr = (
            f"z='1.10':x='(iw-iw/zoom)*(1-on/{denom})':y='ih/2-(ih/zoom/2)'"
        )
    elif motion == "pan_right":
        expr = f"z='1.10':x='(iw-iw/zoom)*(on/{denom})':y='ih/2-(ih/zoom/2)'"
    elif motion == "pan_up":
        expr = (
            f"z='1.10':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{denom})'"
        )
    else:  # zoom_in default
        expr = f"z='1.0+0.12*on/{denom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"

    return (
        f"scale={up_w}:{up_h}:force_original_aspect_ratio=increase,"
        f"crop={up_w}:{up_h},"
        f"setsar=1,"
        f"zoompan={expr}:d={frames}:s={width}x{height}:fps={fps},"
        f"format=yuv420p"
    )


def render_scene_clip(
    image_path: Path,
    out_mp4: Path,
    duration_sec: float,
    motion: str,
    width: int,
    height: int,
    fps: int,
) -> None:
    """Render a single still scene image into a motion video clip."""
    if out_mp4.exists() and out_mp4.stat().st_size > 1000:
        return
    frames = max(int(math.ceil(duration_sec * fps)), 2)
    vf = motion_filter(motion, frames, width, height, fps)
    run_cmd(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(image_path),
            "-vf",
            vf,
            "-t",
            f"{duration_sec:.4f}",
            "-r",
            str(fps),
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            str(out_mp4),
        ]
    )


def group_caption_chunks(words: list[WordTiming]) -> list[CaptionChunk]:
    """Group word timings into punchy 2-4 word Shorts caption chunks."""
    chunks: list[CaptionChunk] = []
    buf: list[WordTiming] = []
    char_count = 0

    def flush() -> None:
        nonlocal buf, char_count
        if not buf:
            return
        chunks.append(CaptionChunk(words=buf, start=buf[0].start, end=buf[-1].end))
        buf = []
        char_count = 0

    for idx, w in enumerate(words):
        if buf and (len(buf) >= 3 or char_count + len(w.text) + 1 > 18):
            flush()
        if buf and w.start - buf[-1].end > 0.35:
            flush()
        buf.append(w)
        char_count += len(w.text) + 1
        if w.text.endswith((".", "!", "?", ",", ";", ":")):
            flush()
        elif idx == len(words) - 1:
            flush()
    return chunks


def format_srt_timestamp(seconds: float) -> str:
    """Format seconds as SRT timestamp HH:MM:SS,mmm."""
    ms_total = max(int(round(seconds * 1000)), 0)
    hours, rem = divmod(ms_total, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def write_srt(chunks: list[CaptionChunk], out_srt: Path) -> None:
    """Write standard SRT subtitle file from caption chunks."""
    lines: list[str] = []
    for idx, chunk in enumerate(chunks, start=1):
        text = " ".join(w.text for w in chunk.words)
        lines.append(
            f"{idx}\n"
            f"{format_srt_timestamp(chunk.start)} --> {format_srt_timestamp(chunk.end)}\n"
            f"{text}\n"
        )
    out_srt.write_text("\n".join(lines), encoding="utf-8")


def resolve_font(font_path: str | None, size: int) -> ImageFont.FreeTypeFont:
    """Load bold TrueType font for Shorts caption rendering."""
    candidates = ([font_path] if font_path else []) + DEFAULT_FONT_CANDIDATES
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def render_caption_png(
    words: list[WordTiming],
    active_idx: int | None,
    width: int,
    band_height: int,
    font: ImageFont.FreeTypeFont,
    out_png: Path,
) -> None:
    """Render a transparent PNG caption card with active-word highlight."""
    img = Image.new("RGBA", (width, band_height), (0, 0, 0, 0))
    if not words:
        img.save(out_png)
        return

    draw = ImageDraw.Draw(img)
    display_words = [w.text.upper() for w in words]
    space_w = draw.textlength(" ", font=font)
    word_widths = [draw.textlength(t, font=font) for t in display_words]
    max_line_w = width - 120

    # Split into at most 2 lines if needed
    lines: list[list[int]] = [[]]
    cur_w = 0.0
    for i, ww in enumerate(word_widths):
        add_w = ww if not lines[-1] else space_w + ww
        if lines[-1] and cur_w + add_w > max_line_w and len(lines) == 1:
            lines.append([i])
            cur_w = ww
        else:
            lines[-1].append(i)
            cur_w += add_w

    bbox = draw.textbbox((0, 0), "AY", font=font)
    line_h = (bbox[3] - bbox[1]) + 22
    total_h = line_h * len(lines)
    y = (band_height - total_h) // 2

    for line_indices in lines:
        lw = sum(word_widths[i] for i in line_indices) + space_w * max(
            len(line_indices) - 1, 0
        )
        x = (width - lw) / 2.0
        for i in line_indices:
            text = display_words[i]
            fill = (255, 224, 51, 255) if i == active_idx else (255, 255, 255, 255)
            # Subtle drop shadow
            draw.text(
                (x + 4, y + 6),
                text,
                font=font,
                fill=(0, 0, 0, 175),
                stroke_width=8,
                stroke_fill=(0, 0, 0, 175),
            )
            # Crisp foreground with thick black stroke
            draw.text(
                (x, y),
                text,
                font=font,
                fill=fill,
                stroke_width=8,
                stroke_fill=(12, 12, 12, 255),
            )
            x += word_widths[i] + space_w
        y += line_h

    img.save(out_png)


def build_caption_concat(
    chunks: list[CaptionChunk],
    total_duration: float,
    width: int,
    captions_dir: Path,
    font_path: str | None,
) -> Path:
    """Create timed caption PNG frames and an ffconcat manifest."""
    captions_dir.mkdir(parents=True, exist_ok=True)
    font = resolve_font(font_path, size=66)
    blank_png = captions_dir / "cap_blank.png"
    render_caption_png([], None, width, CAPTION_BAND_HEIGHT, font, blank_png)

    segments: list[tuple[Path, float]] = []
    cursor = 0.0
    frame_idx = 0

    for chunk in chunks:
        for i, word in enumerate(chunk.words):
            w_start = max(word.start, cursor)
            next_start = (
                chunk.words[i + 1].start
                if i + 1 < len(chunk.words)
                else max(word.end + 0.12, word.start + 0.15)
            )
            w_end = max(min(next_start, total_duration), w_start)
            if w_start - cursor > 0.02:
                segments.append((blank_png, w_start - cursor))
                cursor = w_start
            dur = w_end - cursor
            if dur >= 0.02:
                frame_idx += 1
                png_path = captions_dir / f"cap_{frame_idx:04d}.png"
                render_caption_png(
                    chunk.words, i, width, CAPTION_BAND_HEIGHT, font, png_path
                )
                segments.append((png_path, dur))
                cursor += dur

    if total_duration - cursor > 0.02:
        segments.append((blank_png, total_duration - cursor))
    if not segments:
        segments.append((blank_png, total_duration))

    manifest_path = captions_dir / "captions_concat.txt"
    lines = ["ffconcat version 1.0"]
    for path, dur in segments:
        lines.append(f"file '{path.resolve()}'")
        lines.append(f"duration {dur:.4f}")
    # Repeat last frame per ffconcat spec so final frame holds until end
    lines.append(f"file '{segments[-1][0].resolve()}'")
    manifest_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return manifest_path


def assemble_final_video(
    scenes: list[SceneRenderInfo],
    caption_manifest: Path,
    total_duration: float,
    crossfade_sec: float,
    fps: int,
    bgm_path: Path | None,
    bgm_volume: float,
    work_dir: Path,
    out_mp4: Path,
) -> None:
    """Concatenate voiceover, crossfade scene clips, overlay captions, and mux final MP4."""
    # 1. Concatenate padded voiceover tracks
    audio_list_txt = work_dir / "audio_concat.txt"
    audio_list_txt.write_text(
        "\n".join(f"file '{s.padded_audio_path.resolve()}'" for s in scenes) + "\n",
        encoding="utf-8",
    )
    voice_wav = work_dir / "voice_full.wav"
    run_cmd(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(audio_list_txt),
            "-c:a",
            "pcm_s16le",
            str(voice_wav),
        ]
    )

    # 2. Mix optional BGM with smooth fade-out
    mixed_wav = work_dir / "audio_mixed.wav"
    if bgm_path and bgm_path.exists():
        fade_start = max(total_duration - 1.5, 0.0)
        run_cmd(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(voice_wav),
                "-stream_loop",
                "-1",
                "-i",
                str(bgm_path),
                "-filter_complex",
                (
                    f"[1:a]atrim=0:{total_duration:.4f},asetpts=PTS-STARTPTS,"
                    f"volume={bgm_volume:.3f},"
                    f"afade=t=in:st=0:d=0.5,afade=t=out:st={fade_start:.3f}:d=1.5[bgm];"
                    f"[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=0[aout]"
                ),
                "-map",
                "[aout]",
                "-c:a",
                "pcm_s16le",
                str(mixed_wav),
            ]
        )
    else:
        shutil.copyfile(voice_wav, mixed_wav)

    # 3. Build crossfaded video + caption overlay filter graph
    cmd: list[str] = ["ffmpeg", "-y"]
    for s in scenes:
        cmd.extend(["-i", str(s.clip_path)])
    cap_input_idx = len(scenes)
    cmd.extend(["-f", "concat", "-safe", "0", "-i", str(caption_manifest)])
    audio_input_idx = cap_input_idx + 1
    cmd.extend(["-i", str(mixed_wav)])

    filters: list[str] = []
    if len(scenes) == 1:
        video_label = "[0:v]"
    else:
        prev_label = "[0:v]"
        cum_audio = 0.0
        for idx in range(len(scenes) - 1):
            cum_audio += scenes[idx].slot_duration
            offset = max(cum_audio - (crossfade_sec / 2.0), 0.0)
            out_label = "[vx]" if idx == len(scenes) - 2 else f"[v{idx}]"
            filters.append(
                f"{prev_label}[{idx + 1}:v]xfade=transition=fade:"
                f"duration={crossfade_sec:.4f}:offset={offset:.4f}{out_label}"
            )
            prev_label = out_label
        video_label = prev_label

    filters.append(
        f"[{cap_input_idx}:v]fps={fps},format=rgba[cap];"
        f"{video_label}[cap]overlay=0:{CAPTION_BAND_Y}:shortest=1,format=yuv420p[vout]"
    )

    cmd.extend(
        [
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[vout]",
            "-map",
            f"{audio_input_idx}:a",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "-t",
            f"{total_duration:.4f}",
            str(out_mp4),
        ]
    )
    run_cmd(cmd)


def resolve_bgm(bgm_raw: str | None, bgm_dir_raw: str | None) -> Path | None:
    """Resolve an explicit BGM path or pick the first audio file in bgm_dir."""
    if bgm_raw:
        path = Path(bgm_raw).expanduser().resolve()
        return path if path.exists() else None
    bgm_dir = Path(bgm_dir_raw or DEFAULT_BGM_DIR).expanduser().resolve()
    if not bgm_dir.is_dir():
        return None
    for candidate in sorted(bgm_dir.iterdir()):
        if candidate.is_file() and candidate.suffix.lower() in BGM_EXTENSIONS:
            return candidate
    return None


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render a 9:16 paper-story video from storyboard.json"
    )
    parser.add_argument("--project", required=True, help="Project directory path")
    parser.add_argument("--voice", default=None, help="Override Edge TTS voice")
    parser.add_argument("--rate", default=None, help="Override TTS rate (e.g. +5%%)")
    parser.add_argument("--bgm", default=None, help="Optional background music path")
    parser.add_argument(
        "--bgm-dir",
        default=str(DEFAULT_BGM_DIR),
        help="Folder to auto-pick BGM from when --bgm is omitted",
    )
    parser.add_argument(
        "--bgm-volume", type=float, default=0.12, help="BGM volume (default 0.12)"
    )
    parser.add_argument("--font", default=None, help="Optional TTF/TTC font path")
    args = parser.parse_args()

    project_dir = Path(args.project).expanduser().resolve()
    sb_path = project_dir / "storyboard.json"
    if not sb_path.exists():
        raise FileNotFoundError(f"Missing storyboard.json in {project_dir}")

    sb = json.loads(sb_path.read_text(encoding="utf-8"))
    scenes_cfg = sb.get("scenes", [])
    if not scenes_cfg:
        raise ValueError("storyboard.json has no scenes")

    voice = args.voice or sb.get("voice") or DEFAULT_VOICE
    rate = args.rate or sb.get("rate") or "+0%"
    fps = int(sb.get("fps", 30))
    width = int(sb.get("width", 1080))
    height = int(sb.get("height", 1920))
    crossfade_sec = float(sb.get("crossfade_sec", 0.25))
    scene_pad_sec = float(sb.get("scene_pad_sec", 0.20))
    bgm_path = resolve_bgm(args.bgm or sb.get("bgm"), args.bgm_dir)

    audio_dir = project_dir / "audio"
    clips_dir = project_dir / "clips"
    captions_dir = project_dir / "captions"
    audio_dir.mkdir(parents=True, exist_ok=True)
    clips_dir.mkdir(parents=True, exist_ok=True)
    captions_dir.mkdir(parents=True, exist_ok=True)

    rendered_scenes: list[SceneRenderInfo] = []
    all_words: list[WordTiming] = []
    timeline_cursor = 0.0
    total_scenes = len(scenes_cfg)

    missing_images = [
        sc for sc in scenes_cfg
        if not (Path(sc["image"]) if Path(sc["image"]).is_absolute() else (project_dir / Path(sc["image"]))).exists()
    ]
    if missing_images:
        print(f"Detected {len(missing_images)} missing scene images. Triggering automatic image generation via Cloudflare FLUX...")
        try:
            from generate_images import generate_project_images
            generate_project_images(project_dir)
        except Exception as e:
            print(f"Auto image generation warning: {e}")

    for idx, sc in enumerate(scenes_cfg):
        scene_id = int(sc.get("id", idx + 1))
        narration = str(sc["narration"]).strip()
        motion = str(sc.get("motion", "zoom_in"))
        rel_img = Path(sc["image"])
        img_path = rel_img if rel_img.is_absolute() else (project_dir / rel_img)
        if not img_path.exists():
            raise FileNotFoundError(f"Scene {scene_id} image not found: {img_path}")

        raw_mp3 = audio_dir / f"scene_{scene_id:02d}.mp3"
        padded_wav = audio_dir / f"scene_{scene_id:02d}_pad.wav"
        clip_mp4 = clips_dir / f"scene_{scene_id:02d}.mp4"

        words = synthesize_tts(narration, voice, rate, raw_mp3)
        speech_dur = probe_duration(raw_mp3)
        pad = 0.40 if idx == total_scenes - 1 else scene_pad_sec
        slot_dur = pad_audio(raw_mp3, padded_wav, pad)

        # Video duration accounts for centered crossfade overlaps
        if total_scenes == 1:
            clip_dur = slot_dur
        elif idx == 0 or idx == total_scenes - 1:
            clip_dur = slot_dur + (crossfade_sec / 2.0)
        else:
            clip_dur = slot_dur + crossfade_sec

        render_scene_clip(img_path, clip_mp4, clip_dur, motion, width, height, fps)

        shifted_words = [
            WordTiming(
                text=w.text,
                start=timeline_cursor + w.start,
                end=timeline_cursor + w.end,
            )
            for w in words
        ]
        all_words.extend(shifted_words)
        timeline_cursor += slot_dur

        rendered_scenes.append(
            SceneRenderInfo(
                scene_id=scene_id,
                image_path=img_path,
                audio_path=raw_mp3,
                padded_audio_path=padded_wav,
                clip_path=clip_mp4,
                speech_duration=speech_dur,
                slot_duration=slot_dur,
                motion=motion,
                words=shifted_words,
            )
        )

    total_duration = timeline_cursor
    chunks = group_caption_chunks(all_words)
    srt_path = captions_dir / "subtitles.srt"
    write_srt(chunks, srt_path)
    caption_manifest = build_caption_concat(
        chunks, total_duration, width, captions_dir, args.font
    )

    final_mp4 = project_dir / "final.mp4"
    assemble_final_video(
        scenes=rendered_scenes,
        caption_manifest=caption_manifest,
        total_duration=total_duration,
        crossfade_sec=crossfade_sec,
        fps=fps,
        bgm_path=bgm_path,
        bgm_volume=args.bgm_volume,
        work_dir=clips_dir,
        out_mp4=final_mp4,
    )

    final_dur = probe_duration(final_mp4)
    print(f"Rendered: {final_mp4}")
    print(f"Subtitles: {srt_path}")
    print(f"Duration: {final_dur:.2f}s across {total_scenes} scenes")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
