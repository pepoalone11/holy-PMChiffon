#!/usr/bin/env python3
"""Automated pipeline to assemble and render 9:16 Shorts from Meta AI video clips with Edge TTS and animated captions."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

# Add script directory to sys.path
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.append(str(SCRIPT_DIR))

import render_story
import meta_ai_bridge
from render_story import (
    synthesize_tts,
    group_caption_chunks,
    write_srt,
    build_caption_concat,
    WordTiming,
    CAPTION_BAND_Y,
    probe_duration,
)


def extract_recent_meta_video_urls(count: int = 8, target_chat: str | None = None) -> list[str]:
    """Extract recent unique mp4 video URLs from Meta AI.app active chat session."""
    urls = meta_ai_bridge.get_active_session_urls(target_chat=target_chat)
    if not urls:
        return []
    if len(urls) >= count:
        return urls[-count:]
    return urls


def build_meta_directive(title: str, acts: list[dict]) -> str:
    """Build a structured Master Goal Directive for Meta AI.app."""
    lines = [
        f"[GOAL DIRECTIVE: VERTICAL 9:16 CINEMATIC STORYTELLING VIDEO - {title.upper()}]",
        "",
        "Act as an elite dark folklore storyteller and cinematic AI video director.",
        f"Your goal is to produce an atmospheric, haunting, vertical 9:16 narrative storytelling video about: {title}.",
        "",
        "Follow these strict production rules:",
        "1. FORMAT: Vertical 9:16 (1080x1920 or 720x1280), 24-30 fps, total duration ~50-58 seconds.",
        "2. VISUAL AESTHETIC: 2D tactile layered paper-cutout and hand-drawn dark ink sketch collage on warm textured kraft paper, subtle cut-paper drop shadows, muted documentary palette with charcoal black, slate blue, warm amber lantern glow, and stark crimson accents. Pure visual storytelling—NO on-screen text, NO captions, NO subtitles, NO watermarks.",
        "3. SOUND DESIGN / AUDIO: Rich atmospheric Foley and somber ambient score—distant cavern rumbles, creaking mine timbers, dripping water, solemn heavy boots thumping onto a wooden table, sobbing wind, and a chilling dark suspenseful undertone.",
        "4. SCENE-BY-SCENE NARRATIVE TIMELINE:",
    ]
    for act in acts:
        aid = act.get("id", 1)
        dur = act.get("duration", 7.0)
        start = act.get("start", 0.0)
        end = start + dur
        desc = act.get("prompt", act.get("narration", ""))
        lines.append(f"- Act {aid} ({start:.0f}:{end:02.0f} | {dur:.0f}s): {desc}")

    lines.append("")
    lines.append("Please generate this complete atmospheric vertical 9:16 cinematic video sequence.")
    return "\n".join(lines)


def render_meta_pipeline(
    project_dir: Path,
    voice: str = "en-US-AndrewNeural",
    rate: str = "+0%",
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
) -> Path:
    project_dir = project_dir.resolve()
    meta_clips_dir = project_dir / "meta_clips"
    meta_clips_dir.mkdir(parents=True, exist_ok=True)
    audio_dir = project_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    captions_dir = project_dir / "captions"
    captions_dir.mkdir(parents=True, exist_ok=True)

    storyboard_path = project_dir / "storyboard.json"
    if not storyboard_path.exists():
        raise FileNotFoundError(f"Missing storyboard.json in {project_dir}")

    sb = json.loads(storyboard_path.read_text(encoding="utf-8"))
    acts = sb.get("scenes", [])
    if not acts:
        raise ValueError("No scenes found in storyboard.json")

    target_chat = sb.get("chat_title") or project_dir.name.replace("-", " ")

    # Step 1: Ensure raw clips exist
    clip_files = sorted(meta_clips_dir.glob("act_*.mp4"))
    if len(clip_files) < len(acts):
        print(f"Checking Meta AI session '{target_chat}' for {len(acts)} video clips...")
        urls = extract_recent_meta_video_urls(len(acts), target_chat=target_chat)
        if len(urls) == len(acts):
            print(f"Found {len(urls)} matching URLs from Meta AI! Downloading...")
            for idx, url in enumerate(urls, 1):
                out_p = meta_clips_dir / f"act_{idx:02d}.mp4"
                print(f"Downloading Act {idx} -> {out_p.name}...")
                subprocess.run(["curl", "-sL", url, "-o", str(out_p)], check=True)
            clip_files = sorted(meta_clips_dir.glob("act_*.mp4"))
        else:
            raise RuntimeError(
                f"Expected {len(acts)} clips from Meta AI, but found {len(urls)}. "
                "Ensure Meta AI has finished generating before running render."
            )

    # Step 2: Trim & assemble video
    trimmed_dir = meta_clips_dir / "trimmed"
    trimmed_dir.mkdir(exist_ok=True)
    concat_list = []
    total_duration = 0.0

    print("Trimming act clips to storyboard durations...")
    for idx, (act, clip_p) in enumerate(zip(acts, clip_files), 1):
        dur = float(act.get("duration", 7.0))
        out_trim = trimmed_dir / f"act_{idx:02d}.mp4"
        cmd = [
            "ffmpeg", "-y", "-i", str(clip_p),
            "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-c:a", "aac",
            "-r", str(fps), "-pix_fmt", "yuv420p",
            str(out_trim)
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        concat_list.append(f"file '{out_trim.resolve()}'\n")
        total_duration += dur

    list_file = trimmed_dir / "concat_list.txt"
    list_file.write_text("".join(concat_list), encoding="utf-8")

    assembled_mp4 = project_dir / "meta_ai_assembled.mp4"
    print(f"Concatenating clips into {assembled_mp4.name} ({total_duration:.2f}s)...")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(list_file),
        "-c", "copy",
        str(assembled_mp4)
    ], check=True, capture_output=True)

    # Step 3: Synthesize Edge TTS & calculate word timestamps
    print("Synthesizing Edge TTS narration per act...")
    all_words: list[WordTiming] = []
    audio_paths: list[Path] = []
    cursor = 0.0

    for act in acts:
        aid = act["id"]
        text = act["narration"]
        dur = float(act.get("duration", 7.0))
        out_mp3 = audio_dir / f"act_{aid:02d}.mp3"
        timings = synthesize_tts(text=text, voice=voice, rate=rate, out_mp3=out_mp3)
        audio_paths.append(out_mp3)

        for w in timings:
            all_words.append(WordTiming(
                text=w.text,
                start=w.start + cursor,
                end=w.end + cursor
            ))
        cursor += dur

    # Step 4: Generate animated caption cards & SRT
    print("Generating animated Shorts captions and SRT...")
    chunks = group_caption_chunks(all_words)
    srt_path = captions_dir / "subtitles.srt"
    write_srt(chunks, srt_path)

    font_path = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
    manifest_path = build_caption_concat(
        chunks=chunks,
        total_duration=total_duration,
        width=width,
        captions_dir=captions_dir,
        font_path=font_path
    )

    # Step 5: Mix audio timeline & overlay captions
    print("Mixing voiceover with Meta AI Foley audio and burning captions...")
    audio_filter_parts = []
    amix_inputs = []
    cursor = 0.0

    for idx, act in enumerate(acts):
        input_idx = idx + 2
        dur = float(act.get("duration", 7.0))
        delay_ms = int(cursor * 1000)
        audio_filter_parts.append(f"[{input_idx}:a]adelay={delay_ms}|{delay_ms}[a{idx}]")
        amix_inputs.append(f"[a{idx}]")
        cursor += dur

    amix_str = "".join(amix_inputs) + f"amix=inputs={len(acts)}:normalize=0[voice];"
    mix_foley = f"[0:a]volume=0.35[foley];[voice][foley]amix=inputs=2:duration=first:normalize=0[aout]"

    full_filter_complex = (
        f"[0:v]scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1,fps={fps}[bg];"
        f"[1:v]fps={fps}[cap];"
        f"[bg][cap]overlay=0:{CAPTION_BAND_Y}:shortest=1[vout];"
        + ";".join(audio_filter_parts) + ";"
        + amix_str
        + mix_foley
    )

    final_mp4 = project_dir / "final.mp4"
    cmd = [
        "ffmpeg", "-y",
        "-i", str(assembled_mp4),
        "-f", "concat", "-safe", "0", "-i", str(manifest_path),
    ]
    for ap in audio_paths:
        cmd.extend(["-i", str(ap)])

    cmd.extend([
        "-filter_complex", full_filter_complex,
        "-map", "[vout]",
        "-map", "[aout]",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-t", f"{total_duration:.2f}",
        str(final_mp4)
    ])

    subprocess.run(cmd, check=True)
    print(f"\nRender Complete! Output saved to: {final_mp4}")
    return final_mp4


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Paper Story from Meta AI clips")
    parser.add_argument("--project", type=Path, required=True, help="Project directory path")
    parser.add_argument("--voice", type=str, default="en-US-AndrewNeural", help="Edge TTS voice")
    parser.add_argument("--rate", type=str, default="+0%", help="Edge TTS rate")
    args = parser.parse_args()

    render_meta_pipeline(project_dir=args.project, voice=args.voice, rate=args.rate)


if __name__ == "__main__":
    main()
