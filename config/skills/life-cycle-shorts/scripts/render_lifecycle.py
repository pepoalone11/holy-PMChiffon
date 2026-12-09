#!/usr/bin/env python3
"""Render a seamless 9:16 life-cycle-shorts timelapse video with ASMR audio & minimalist overlays."""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

DEFAULT_AUDIO_DIR = Path("~/Movies/life-cycle-shorts/_audio")
AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}

FONT_CANDIDATES = [
    "/System/Library/Fonts/HelveticaNeue.ttc",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/System/Library/Fonts/SFCompact.ttf",
]


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for f in FONT_CANDIDATES:
        p = Path(f)
        if p.is_file():
            try:
                return ImageFont.truetype(str(p), size)
            except Exception:
                continue
    return ImageFont.load_default()


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(cmd)}\n"
            f"STDERR:\n{proc.stderr.strip()}"
        )
    return proc


def probe_duration(media_path: Path) -> float:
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


def pick_ambient_audio(project_dir: Path, custom_bgm: Path | None, audio_dir: Path) -> Path | None:
    if custom_bgm and custom_bgm.is_file():
        return custom_bgm

    # 1. Check project dir for audio
    for f in sorted(project_dir.iterdir()):
        if f.is_file() and f.suffix.lower() in AUDIO_EXTENSIONS:
            return f

    # 2. Check global audio pool
    resolved_dir = audio_dir.expanduser().resolve()
    if resolved_dir.is_dir():
        for f in sorted(resolved_dir.iterdir()):
            if f.is_file() and f.suffix.lower() in AUDIO_EXTENSIONS:
                return f

    return None


def generate_still_clip(img_path: Path, out_path: Path, duration: float = 5.0, fps: int = 30) -> None:
    """Fallback generator: create slow cinematic macro zoom clip from a keyframe image."""
    cmd = [
        "ffmpeg",
        "-y",
        "-loop", "1",
        "-i", str(img_path),
        "-vf", (
            f"scale=1080:1920:force_original_aspect_ratio=increase,"
            f"crop=1080:1920,"
            f"zoompan=z='min(zoom+0.0008,1.06)':d={int(duration * fps)}:s=1080x1920:fps={fps}"
        ),
        "-t", str(duration),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        str(out_path),
    ]
    run_cmd(cmd)


def create_hook_overlay(hook_text: str, out_path: Path, width: int = 1080, height: int = 1920) -> Path:
    """Render high-res transparent PNG badge for hook title."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = load_font(48)

    bbox = draw.textbbox((0, 0), hook_text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    pad_x = 36
    pad_y = 20
    pill_w = tw + pad_x * 2
    pill_h = th + pad_y * 2

    x0 = (width - pill_w) // 2
    y0 = 240
    x1 = x0 + pill_w
    y1 = y0 + pill_h

    # Translucent rounded capsule with subtle border
    draw.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=(15, 23, 42, 180), outline=(255, 255, 255, 45), width=2)
    # Text centered
    tx = x0 + pad_x
    ty = y0 + pad_y - bbox[1]
    draw.text((tx, ty), hook_text, font=font, fill=(255, 255, 255, 245))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG")
    return out_path


def create_stage_overlay(stage_label: str, out_path: Path, width: int = 1080, height: int = 1920) -> Path:
    """Render high-res transparent PNG badge for Day/Stage counter."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = load_font(42)

    bbox = draw.textbbox((0, 0), stage_label, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    pad_x = 32
    pad_y = 16
    pill_w = tw + pad_x * 2
    pill_h = th + pad_y * 2

    x0 = (width - pill_w) // 2
    y0 = height - 260
    x1 = x0 + pill_w
    y1 = y0 + pill_h

    # Discreet modern badge
    draw.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(15, 23, 42, 195), outline=(255, 255, 255, 40), width=2)
    tx = x0 + pad_x
    ty = y0 + pad_y - bbox[1]
    draw.text((tx, ty), stage_label, font=font, fill=(255, 255, 255, 240))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Render life-cycle-shorts video.")
    parser.add_argument("--project", "-p", type=Path, required=True, help="Path to project directory")
    parser.add_argument("--bgm", type=Path, default=None, help="Explicit background audio file")
    parser.add_argument("--bgm-dir", type=Path, default=DEFAULT_AUDIO_DIR, help="Audio pool folder")
    parser.add_argument("--bgm-volume", type=float, default=0.75, help="Audio volume multiplier (0.0 - 1.0)")
    parser.add_argument("--crossfade", type=float, default=0.5, help="Crossfade duration between clips in seconds")
    parser.add_argument("--preview", action="store_true", help="Generate video preview directly from keyframes")
    parser.add_argument("--no-overlay", action="store_true", help="Disable on-screen text overlays")
    args = parser.parse_args()

    project_dir: Path = args.project.expanduser().resolve()
    if not project_dir.is_dir():
        print(f"Error: Project directory not found: {project_dir}", file=sys.stderr)
        sys.exit(1)

    lifecycle_file = project_dir / "lifecycle.json"
    if not lifecycle_file.is_file():
        print(f"Error: lifecycle.json not found in {project_dir}", file=sys.stderr)
        sys.exit(1)

    with open(lifecycle_file, "r", encoding="utf-8") as f:
        lifecycle_data = json.load(f)

    stages = lifecycle_data.get("stages", [])
    if not stages:
        print("Error: No stages defined in lifecycle.json", file=sys.stderr)
        sys.exit(1)

    hook_title = lifecycle_data.get("hook_title", "")
    crossfade = float(lifecycle_data.get("crossfade_sec", args.crossfade))

    videos_dir = project_dir / "videos"
    keyframes_dir = project_dir / "keyframes"
    overlays_dir = project_dir / "overlays"
    videos_dir.mkdir(parents=True, exist_ok=True)
    overlays_dir.mkdir(parents=True, exist_ok=True)

    # Collect video clips or generate preview clips
    clip_paths: list[Path] = []
    print(f"[+] Processing {len(stages)} stages for: {lifecycle_data.get('subject', project_dir.name)}")

    for stage in stages:
        sid = stage.get("id", 1)
        expected_clip = project_dir / stage.get("video_clip", f"videos/clip_{sid:02d}.mp4")

        if expected_clip.is_file() and not args.preview:
            clip_paths.append(expected_clip)
        else:
            # Need fallback / preview clip from keyframe
            keyframe_path = project_dir / stage.get("keyframe", f"keyframes/stage_{sid:02d}.png")
            if not keyframe_path.is_file():
                print(
                    f"Error: Neither video clip ({expected_clip.name}) nor keyframe ({keyframe_path.name}) exists for stage {sid}.",
                    file=sys.stderr,
                )
                print("Run generate_keyframes.py first!", file=sys.stderr)
                sys.exit(1)

            preview_clip = videos_dir / f"preview_clip_{sid:02d}.mp4"
            if not preview_clip.is_file():
                print(f"  [*] Generating preview motion clip for Stage {sid:02d} from keyframe...")
                generate_still_clip(keyframe_path, preview_clip, duration=5.0)
            clip_paths.append(preview_clip)

    clip_durations = [probe_duration(p) for p in clip_paths]
    print(f"[+] Loaded {len(clip_paths)} clips. Individual durations: {[round(d, 2) for d in clip_durations]}")

    # Build XFADE filter graph
    n_clips = len(clip_durations)
    filters = []

    if n_clips == 1:
        v_stream = "[0:v]"
        total_duration = clip_durations[0]
    else:
        v_stream = "[0:v]"
        curr_offset = clip_durations[0] - crossfade
        total_duration = clip_durations[0]

        for i in range(1, n_clips):
            next_stream = f"[{i}:v]"
            out_stream = f"[v_xfade_{i}]"
            filters.append(
                f"{v_stream}{next_stream}xfade=transition=fade:duration={crossfade}:offset={curr_offset:.3f}{out_stream}"
            )
            v_stream = out_stream
            total_duration = curr_offset + clip_durations[i]
            if i < n_clips - 1:
                curr_offset = total_duration - crossfade

    print(f"[+] Total estimated stitched video duration: {total_duration:.2f}s")

    # Prepare Overlays
    overlay_inputs: list[tuple[Path, float, float]] = []
    if not args.no_overlay:
        accum = 0.0
        for idx, dur in enumerate(clip_durations):
            s_start = accum
            s_end = accum + dur
            if idx > 0:
                s_start -= crossfade * 0.5
            if idx < n_clips - 1:
                s_end -= crossfade * 0.5
            accum += (dur - crossfade) if idx < n_clips - 1 else dur

            time_label = stages[idx].get("time_label", f"Stage {idx+1}")
            stage_png = overlays_dir / f"overlay_stage_{idx+1:02d}.png"
            create_stage_overlay(time_label, stage_png)
            overlay_inputs.append((stage_png, max(0.0, s_start), min(total_duration, s_end)))

        if hook_title:
            hook_png = overlays_dir / "overlay_hook.png"
            create_hook_overlay(hook_title, hook_png)
            overlay_inputs.append((hook_png, 0.0, min(3.5, total_duration)))

    # Apply Overlays in FFmpeg
    curr_v = v_stream
    overlay_base_idx = n_clips

    for idx, (png_path, s_start, s_end) in enumerate(overlay_inputs):
        in_idx = overlay_base_idx + idx
        out_v = f"[v_over_{idx}]"
        filters.append(
            f"{curr_v}[{in_idx}:v]overlay=0:0:enable='between(t,{s_start:.2f},{s_end:.2f})':format=auto{out_v}"
        )
        curr_v = out_v

    filters.append(f"{curr_v}format=yuv420p[outv]")
    filter_complex = ";".join(filters)

    # Audio selection
    bgm_path = pick_ambient_audio(project_dir, args.bgm, args.bgm_dir)
    final_output = project_dir / "final.mp4"

    cmd = ["ffmpeg", "-y"]
    # 1. Video inputs
    for p in clip_paths:
        cmd.extend(["-i", str(p)])

    # 2. Overlay inputs
    for png_path, _, _ in overlay_inputs:
        cmd.extend(["-i", str(png_path)])

    total_inputs = len(clip_paths) + len(overlay_inputs)

    if bgm_path:
        print(f"[+] Adding background ambient track: {bgm_path.name}")
        cmd.extend(["-stream_loop", "-1", "-i", str(bgm_path)])
        bgm_input_idx = total_inputs
        audio_filter = (
            f"[{bgm_input_idx}:a]volume={args.bgm_volume},"
            f"afade=t=in:st=0:d=1.0,"
            f"afade=t=out:st={total_duration - 1.2:.2f}:d=1.2,"
            f"atrim=0:{total_duration:.3f}[outa]"
        )
        full_filter = f"{filter_complex};{audio_filter}"
        cmd.extend(["-filter_complex", full_filter])
        cmd.extend(["-map", "[outv]", "-map", "[outa]"])
    else:
        print("[!] Warning: No audio found in project or _audio folder. Generating soothing ambient pad tone...")
        synth_audio = (
            f"aevalsrc=sin(110*2*PI*t)*0.08+sin(165*2*PI*t)*0.05+sin(220*2*PI*t)*0.03:"
            f"d={total_duration:.3f},"
            f"afade=t=in:st=0:d=1.0,"
            f"afade=t=out:st={total_duration - 1.2:.2f}:d=1.2[outa]"
        )
        full_filter = f"{filter_complex};{synth_audio}"
        cmd.extend(["-filter_complex", full_filter])
        cmd.extend(["-map", "[outv]", "-map", "[outa]"])

    cmd.extend([
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-r", "30",
        "-c:a", "aac",
        "-b:a", "192k",
        "-t", f"{total_duration:.3f}",
        "-movflags", "+faststart",
        str(final_output),
    ])

    print("[*] Rendering final video with FFmpeg...")
    run_cmd(cmd)

    if final_output.is_file():
        actual_dur = probe_duration(final_output)
        size_mb = final_output.stat().st_size / (1024 * 1024)
        print(f"\n[✓] Video successfully rendered!")
        print(f"    Path:     {final_output}")
        print(f"    Duration: {actual_dur:.2f}s")
        print(f"    Size:     {size_mb:.2f} MB")
        print(f"    Format:   1080x1920 @ 30 fps (Seamless Loop Ready)")
    else:
        print("Error: Output video was not created.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
