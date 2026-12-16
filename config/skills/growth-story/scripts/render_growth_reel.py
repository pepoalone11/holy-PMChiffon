#!/usr/bin/env python3
"""Render a 9:16 Growth Baby Reel (4 scenes, <60s) from Meta AI clips with Thai story cards."""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import subprocess
import sys
import textwrap
from pathlib import Path
from typing import Any

import edge_tts
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.append(str(SCRIPT_DIR))

import meta_ai_bridge

DEFAULT_THAI_FONT = "/System/Library/Fonts/Supplemental/SukhumvitSet.ttc"
FALLBACK_THAI_FONT = "/System/Library/Fonts/ThonburiUI.ttc"
DEFAULT_THAI_VOICE = "th-TH-NiwatNeural"
DEFAULT_BGM_DIR = Path("~/Movies/growth-baby-content/_bgm").expanduser()
BGM_EXTENSIONS = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}

BRAND_WARM_WHITE = (248, 249, 247, 238)
BRAND_SAGE = (108, 162, 72, 255)
BRAND_TEAL = (53, 131, 153, 255)
BRAND_CHARCOAL = (38, 45, 48, 255)


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    """Run subprocess and raise with stderr on failure."""
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(cmd)}\n"
            f"STDERR:\n{proc.stderr.strip()}"
        )
    return proc


def probe_duration(media_path: Path) -> float:
    """Return media duration in seconds using ffprobe."""
    proc = run_cmd([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(media_path),
    ])
    return float(proc.stdout.strip())


def resolve_thai_font(size: int, font_path: str | None = None) -> ImageFont.FreeTypeFont:
    """Load Thai-capable macOS font cleanly."""
    for candidate in ([font_path] if font_path else []) + [DEFAULT_THAI_FONT, FALLBACK_THAI_FONT]:
        if candidate and Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def split_thai_lines(text: str, max_chars: int = 26) -> list[str]:
    """Wrap Thai caption text preferring explicit spaces/slashes or character width."""
    if "\n" in text:
        lines: list[str] = []
        for part in text.splitlines():
            lines.extend(split_thai_lines(part.strip(), max_chars=max_chars))
        return lines
    words = text.split(" ")
    if len(words) > 1:
        lines, cur = [], ""
        for w in words:
            cand = f"{cur} {w}".strip()
            if len(cand) <= max_chars:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines
    return textwrap.wrap(text, width=max_chars) or [text]


def render_overlay_png(
    scene_label: str,
    caption_text: str,
    out_png: Path,
    width: int = 1080,
    height: int = 1920,
    font_path: str | None = None,
    show_brand_pill: bool = True,
) -> Path:
    """Render transparent 1080x1920 PNG with top brand badge and bottom Thai story card."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    if show_brand_pill:
        badge_font = resolve_thai_font(30, font_path)
        badge_text = "Growth Baby"
        bbox = draw.textbbox((0, 0), badge_text, font=badge_font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        pad_x, pad_y = 26, 14
        bx2 = width - 48
        bx1 = bx2 - tw - pad_x * 2
        by1 = 76
        by2 = by1 + th + pad_y * 2
        draw.rounded_rectangle([bx1, by1, bx2, by2], radius=28, fill=BRAND_WARM_WHITE, outline=BRAND_SAGE, width=3)
        draw.text((bx1 + pad_x, by1 + pad_y - 4), badge_text, font=badge_font, fill=BRAND_TEAL)

    tag_font = resolve_thai_font(32, font_path)
    body_font = resolve_thai_font(46, font_path)
    lines = split_thai_lines(caption_text, max_chars=24)

    line_heights: list[int] = []
    max_line_w = 0
    for line in lines:
        bb = draw.textbbox((0, 0), line, font=body_font)
        max_line_w = max(max_line_w, bb[2] - bb[0])
        line_heights.append((bb[3] - bb[1]) + 16)

    tag_bb = draw.textbbox((0, 0), scene_label, font=tag_font)
    tag_w, tag_h = tag_bb[2] - tag_bb[0], tag_bb[3] - tag_bb[1]

    card_w = min(width - 96, max(max_line_w + 88, tag_w + 120, 620))
    card_h = 44 + tag_h + 24 + sum(line_heights) + 32
    cx1 = (width - card_w) // 2
    cx2 = cx1 + card_w
    cy2 = height - 210
    cy1 = cy2 - card_h

    draw.rounded_rectangle([cx1 + 4, cy1 + 8, cx2 + 4, cy2 + 8], radius=34, fill=(0, 0, 0, 75))
    draw.rounded_rectangle([cx1, cy1, cx2, cy2], radius=34, fill=BRAND_WARM_WHITE, outline=BRAND_SAGE, width=4)

    pill_x1 = cx1 + 36
    pill_y1 = cy1 + 28
    pill_x2 = pill_x1 + tag_w + 36
    pill_y2 = pill_y1 + tag_h + 18
    draw.rounded_rectangle([pill_x1, pill_y1, pill_x2, pill_y2], radius=20, fill=BRAND_SAGE)
    draw.text((pill_x1 + 18, pill_y1 + 6), scene_label, font=tag_font, fill=(255, 255, 255, 255))

    y_cursor = pill_y2 + 22
    for line, lh in zip(lines, line_heights):
        draw.text((cx1 + 40, y_cursor), line, font=body_font, fill=BRAND_CHARCOAL)
        y_cursor += lh

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


async def _synth_tts(text: str, voice: str, rate: str, out_mp3: Path) -> None:
    last_exc: Exception | None = None
    for attempt in range(3):
        if attempt > 0:
            await asyncio.sleep(1.5 * attempt)
        for boundary in ("SentenceBoundary", "WordBoundary"):
            try:
                communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, boundary=boundary)
                await communicate.save(str(out_mp3))
                return
            except Exception as exc:
                last_exc = exc
    raise RuntimeError(f"Edge TTS failed for voice={voice}: {last_exc}")


def find_bgm(bgm_path: Path | None) -> Path | None:
    """Return explicit BGM or first audio file in ~/Movies/growth-baby-content/_bgm."""
    if bgm_path and bgm_path.exists():
        return bgm_path
    if DEFAULT_BGM_DIR.exists():
        for p in sorted(DEFAULT_BGM_DIR.iterdir()):
            if p.suffix.lower() in BGM_EXTENSIONS:
                return p
    return None


def detect_best_split(raw_clip: Path) -> float:
    """Find cleanest scene cut or silence midpoint between 3.2s and 6.8s."""
    scene_proc = subprocess.run(
        ["ffmpeg", "-i", str(raw_clip), "-vf", "select='gt(scene,0.25)',showinfo", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    scene_times = [float(m.group(1)) for m in re.finditer(r"pts_time:(\d+(?:\.\d+)?)", scene_proc.stderr)]
    valid_cuts = [t for t in scene_times if 3.2 <= t <= 6.8]
    if valid_cuts:
        return min(valid_cuts, key=lambda t: abs(t - 5.0))

    sil_proc = subprocess.run(
        ["ffmpeg", "-i", str(raw_clip), "-af", "silencedetect=noise=-30dB:d=0.2", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    starts = [float(m.group(1)) for m in re.finditer(r"silence_start:\s*(\d+(?:\.\d+)?)", sil_proc.stderr)]
    ends = [float(m.group(1)) for m in re.finditer(r"silence_end:\s*(\d+(?:\.\d+)?)", sil_proc.stderr)]
    mids = [(s + e) / 2.0 for s, e in zip(starts, ends) if 3.2 <= (s + e) / 2.0 <= 6.8]
    if mids:
        return min(mids, key=lambda t: abs(t - 5.0))
    return 5.0


def auto_split_two_parts(meta_clips_dir: Path) -> list[Path]:
    """Split raw_part1.mp4 and raw_part2.mp4 into act_01.mp4..act_04.mp4 cleanly."""
    p1 = meta_clips_dir / "raw_part1.mp4"
    p2 = meta_clips_dir / "raw_part2.mp4"
    if not (p1.exists() and p2.exists()):
        return []
    out_paths: list[Path] = []
    for part_idx, raw_p in enumerate((p1, p2)):
        split_t = detect_best_split(raw_p)
        total_t = probe_duration(raw_p)
        segments = [(0.0, split_t), (split_t, max(total_t - split_t, 1.0))]
        for seg_idx, (ss, dur) in enumerate(segments):
            act_num = part_idx * 2 + seg_idx + 1
            out_p = meta_clips_dir / f"act_{act_num:02d}.mp4"
            run_cmd([
                "ffmpeg", "-y", "-i", str(raw_p),
                "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}",
                "-c:v", "libx264", "-c:a", "aac", "-ar", "48000", "-ac", "2",
                str(out_p),
            ])
            out_paths.append(out_p)
    return out_paths


def render_growth_reel(
    project_dir: Path,
    mode: str = "overlay",
    voice: str = DEFAULT_THAI_VOICE,
    rate: str = "+5%",
    bgm: Path | None = None,
    font_path: str | None = None,
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
) -> Path:
    """Assemble Meta AI clips into a 1080x1920 Growth Baby Reel under 60s."""
    project_dir = project_dir.resolve()
    sb_path = project_dir / "storyboard.json"
    if not sb_path.exists():
        raise FileNotFoundError(f"Missing storyboard.json in {project_dir}")

    sb = json.loads(sb_path.read_text(encoding="utf-8"))
    acts: list[dict[str, Any]] = sb.get("scenes", [])
    if not acts:
        raise ValueError("No scenes found in storyboard.json")

    meta_clips_dir = project_dir / "meta_clips"
    overlays_dir = project_dir / "overlays"
    trimmed_dir = meta_clips_dir / "trimmed"
    audio_dir = project_dir / "audio"
    for d in (meta_clips_dir, overlays_dir, trimmed_dir, audio_dir):
        d.mkdir(parents=True, exist_ok=True)

    target_chat = sb.get("chat_title") or project_dir.name.replace("-", " ")
    raw_single = meta_clips_dir / "raw.mp4"
    clip_files = sorted(meta_clips_dir.glob("act_*.mp4"))
    if not clip_files and len(acts) == 1 and raw_single.exists():
        clip_files = [raw_single]
    if len(clip_files) < len(acts) and len(acts) == 4:
        clip_files = auto_split_two_parts(meta_clips_dir) or clip_files
    if len(clip_files) < len(acts):
        urls = meta_ai_bridge.get_active_session_urls(target_chat=target_chat)
        if len(urls) < len(acts):
            raise RuntimeError(
                f"Expected {len(acts)} act clips in {meta_clips_dir} or Meta AI session '{target_chat}', "
                f"found {len(clip_files)} local clips and {len(urls)} Meta AI URLs."
            )
        for idx, url in enumerate(urls[-len(acts):], 1):
            out_p = meta_clips_dir / f"act_{idx:02d}.mp4"
            subprocess.run(["curl", "-sL", url, "-o", str(out_p)], check=True)
        clip_files = sorted(meta_clips_dir.glob("act_*.mp4"))

    rendered_parts: list[Path] = []
    tts_paths: list[Path] = []
    actual_durs: list[float] = []
    total_dur = 0.0

    for idx, (act, clip_p) in enumerate(zip(acts, clip_files), 1):
        dur = float(act.get("duration", 5.5))
        label = act.get("label", f"ฉาก {idx}")
        caption = act.get("overlay_text") or act.get("narration") or ""
        overlay_png = render_overlay_png(
            scene_label=label,
            caption_text=caption,
            out_png=overlays_dir / f"act_{idx:02d}.png",
            width=width,
            height=height,
            font_path=font_path,
        )

        if mode == "tts" and act.get("narration"):
            mp3_p = audio_dir / f"act_{idx:02d}.mp3"
            asyncio.run(_synth_tts(act["narration"], voice, rate, mp3_p))
            dur = max(dur, probe_duration(mp3_p) + 0.4)
            tts_paths.append(mp3_p)

        src_dur = probe_duration(clip_p)
        if mode == "overlay":
            dur = src_dur
        speed_factor = max(dur / max(src_dur, 0.5), 1.0)
        v_pts = f"setpts={speed_factor:.4f}*(PTS-STARTPTS)," if speed_factor > 1.02 else ""
        a_filter = f"atempo={1.0 / speed_factor:.5f},apad=whole_dur={dur:.3f}" if speed_factor > 1.02 else f"apad=whole_dur={dur:.3f}"

        part_mp4 = trimmed_dir / f"part_{idx:02d}.mp4"
        run_cmd([
            "ffmpeg", "-y",
            "-i", str(clip_p),
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(overlay_png),
            "-filter_complex",
            f"[0:v]{v_pts}scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},setsar=1,fps={fps}[bg];"
            f"[bg][1:v]overlay=0:0:shortest=1[vout];"
            f"[0:a]{a_filter}[aout]",
            "-map", "[vout]",
            "-map", "[aout]",
            "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000", "-ac", "2",
            str(part_mp4),
        ])
        rendered_parts.append(part_mp4)
        actual_durs.append(dur)
        total_dur += dur

    if total_dur > 59.5:
        raise RuntimeError(f"Total duration {total_dur:.2f}s exceeds 60s Reel limit.")

    concat_txt = trimmed_dir / "concat.txt"
    concat_txt.write_text("".join(f"file '{p.resolve()}'\n" for p in rendered_parts), encoding="utf-8")

    assembled = project_dir / "assembled.mp4"
    run_cmd(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(assembled)])

    final_mp4 = project_dir / "final.mp4"
    bgm_file = find_bgm(bgm)

    if mode == "tts" and tts_paths:
        # Mix voiceover (1.0) + native Foley (0.30) + optional BGM (0.15)
        cmd = ["ffmpeg", "-y", "-i", str(assembled)]
        for tp in tts_paths:
            cmd.extend(["-i", str(tp)])
        cursor = 0.0
        parts, labels = [], []
        for idx, dur_val in enumerate(actual_durs):
            delay_ms = int(cursor * 1000)
            parts.append(f"[{idx + 1}:a]adelay={delay_ms}|{delay_ms}[a{idx}]")
            labels.append(f"[a{idx}]")
            cursor += dur_val
        amix_voice = "".join(labels) + f"amix=inputs={len(acts)}:normalize=0[voice];"
        if bgm_file:
            bgm_idx = len(tts_paths) + 1
            cmd.extend(["-stream_loop", "-1", "-i", str(bgm_file)])
            audio_fc = (
                ";".join(parts) + ";" + amix_voice +
                f"[0:a]volume=0.30[foley];[{bgm_idx}:a]volume=0.15[bgm];"
                f"[voice][foley][bgm]amix=inputs=3:duration=first:normalize=0[aout]"
            )
        else:
            audio_fc = (
                ";".join(parts) + ";" + amix_voice +
                "[0:a]volume=0.30[foley];[voice][foley]amix=inputs=2:duration=first:normalize=0[aout]"
            )
        cmd.extend(["-filter_complex", audio_fc, "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-t", f"{total_dur:.2f}", str(final_mp4)])
        run_cmd(cmd)
    elif bgm_file:
        run_cmd([
            "ffmpeg", "-y", "-i", str(assembled), "-stream_loop", "-1", "-i", str(bgm_file),
            "-filter_complex", "[0:a]volume=0.65[foley];[1:a]volume=0.25[bgm];[foley][bgm]amix=inputs=2:duration=first:normalize=0[aout]",
            "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-t", f"{total_dur:.2f}", str(final_mp4),
        ])
    else:
        assembled.replace(final_mp4)

    print(f"Render complete ({total_dur:.2f}s): {final_mp4}")
    return final_mp4


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Growth Baby 9:16 Reel from Meta AI clips")
    parser.add_argument("--project", type=Path, required=True, help="Output folder under ~/Movies/growth-baby-content/<slug>")
    parser.add_argument("--mode", choices=["overlay", "tts"], default="overlay", help="overlay (Foley+BGM+Thai cards) or tts (Edge TTS Thai)")
    parser.add_argument("--voice", default=DEFAULT_THAI_VOICE)
    parser.add_argument("--rate", default="+5%")
    parser.add_argument("--bgm", type=Path, default=None)
    parser.add_argument("--font", type=str, default=None)
    args = parser.parse_args()

    render_growth_reel(
        project_dir=args.project,
        mode=args.mode,
        voice=args.voice,
        rate=args.rate,
        bgm=args.bgm,
        font_path=args.font,
    )


if __name__ == "__main__":
    main()
