#!/usr/bin/env python3
"""Sequentially generate 7 10s clips via Meta AI.app from lifecycle.json and assemble a ~57s 9:16 video."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))
import meta_ai_bridge

DEFAULT_DURATIONS = [5.5, 7.5, 10.0, 10.0, 10.0, 8.5, 8.5]
CROSSFADE_SEC = 0.5
FFPROBE_BIN = "/opt/homebrew/bin/ffprobe"
FFMPEG_BIN = "/opt/homebrew/bin/ffmpeg"


def probe_duration(path: Path) -> float:
    res = subprocess.run(
        [
            FFPROBE_BIN,
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        return 0.0
    try:
        return float(res.stdout.strip())
    except ValueError:
        return 0.0


def has_audio(path: Path) -> bool:
    res = subprocess.run(
        [
            FFPROBE_BIN,
            "-v", "error",
            "-select_streams", "a",
            "-show_entries", "stream=index",
            "-of", "csv=p=0",
            str(path),
        ],
        capture_output=True,
        text=True,
    )
    return bool(res.stdout.strip())


def build_clip_prompt(stage: dict, species: str, subject: str) -> str:
    sid = stage.get("id", 1)
    stage_name = stage.get("stage_name", f"Stage {sid}")
    action = stage.get("prompt_i2v") or stage.get("prompt_keyframe") or stage_name
    return (
        f"Generate a vertical 9:16 ultra-realistic 8k National Geographic documentary video (10 seconds) "
        f"for {subject} ({species}), Stage {sid}/7 ({stage_name}). "
        f"{action} "
        "STRICT RULES: NO on-screen text, NO badges, NO day counters, NO TV logos, NO watermarks. "
        "AUDIO: 100% pure nature ASMR Foley only — crisp organic environmental sounds matching the scene. "
        "NO voiceover, NO narration, NO human speech, NO background music."
    )


def generate_clips(project_dir: Path, stages: list[dict], species: str, subject: str) -> list[Path]:
    videos_dir = project_dir / "videos"
    videos_dir.mkdir(parents=True, exist_ok=True)

    seen_urls: set[str] = set()
    initial_url = meta_ai_bridge.get_cdn_url()
    if initial_url:
        seen_urls.add(initial_url)
        print(f"[*] Recorded existing Meta AI URL to ignore: {initial_url[:80]}...", flush=True)

    clip_paths: list[Path] = []
    for stage in stages:
        sid = int(stage.get("id", len(clip_paths) + 1))
        title = stage.get("stage_name", f"Stage {sid}")
        out_path = videos_dir / f"clip_{sid:02d}.mp4"
        clip_paths.append(out_path)

        if out_path.is_file() and out_path.stat().st_size > 500_000 and probe_duration(out_path) >= 6.0:
            print(f"[-] Clip {sid:02d} ({title}) already exists ({probe_duration(out_path):.2f}s). Skipping.", flush=True)
            continue

        prompt = build_clip_prompt(stage, species, subject)
        print(f"\n[*] Sending Clip {sid:02d}/07: {title}...", flush=True)
        new_url: str | None = None

        for send_round in range(1, 3):
            for attempt in range(1, 4):
                try:
                    meta_ai_bridge.send_directive(prompt)
                    break
                except RuntimeError as e:
                    if attempt == 3:
                        raise
                    print(f"    [!] Attempt {attempt} failed ({e}); retrying in 5s...", flush=True)
                    time.sleep(5)

            deadline = time.time() + 240
            while time.time() < deadline:
                time.sleep(10)
                url = meta_ai_bridge.get_cdn_url()
                if url and url not in seen_urls:
                    new_url = url
                    seen_urls.add(url)
                    break
                print(f"    waiting for Clip {sid:02d} (round {send_round})...", flush=True)

            if new_url:
                break
            print(f"    [!] Round {send_round} timed out for Clip {sid:02d}; retrying send...", flush=True)

        if not new_url:
            raise RuntimeError(f"Timed out waiting for Clip {sid:02d} ({title}) in Meta AI.app")

        print(f"[✓] Clip {sid:02d} URL ready. Downloading...", flush=True)
        meta_ai_bridge.download_video(new_url, out_path)
        dur = probe_duration(out_path)
        print(f"[✓] Saved {out_path.name} ({out_path.stat().st_size} bytes, {dur:.2f}s)", flush=True)
        time.sleep(3)

    return clip_paths


def assemble_clips(clip_paths: list[Path], output_path: Path, crossfade: float = CROSSFADE_SEC) -> float:
    if len(clip_paths) != 7:
        raise RuntimeError(f"Expected 7 clips to assemble, got {len(clip_paths)}")

    inputs: list[str] = []
    durations: list[float] = []
    audio_flags: list[bool] = []

    for i, clip_file in enumerate(clip_paths):
        actual_d = probe_duration(clip_file)
        if actual_d < 1.0:
            raise RuntimeError(f"Invalid clip duration ({actual_d:.2f}s) for {clip_file}")
        use_d = min(DEFAULT_DURATIONS[i], max(0.5, actual_d - 0.05))
        durations.append(use_d)
        audio_flags.append(has_audio(clip_file))
        inputs.extend(["-i", str(clip_file)])
        print(f"  Clip {i + 1:02d}: actual={actual_d:.2f}s, using={use_d:.2f}s, audio={audio_flags[-1]}")

    filter_parts: list[str] = []
    for i, d in enumerate(durations):
        filter_parts.append(
            f"[{i}:v]trim=0:{d:.3f},setpts=PTS-STARTPTS,fps=24,"
            f"scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280[v{i}];"
        )
        if audio_flags[i]:
            filter_parts.append(
                f"[{i}:a]atrim=0:{d:.3f},asetpts=PTS-STARTPTS,aresample=44100,"
                f"aformat=channel_layouts=stereo[a{i}];"
            )
        else:
            filter_parts.append(
                f"anullsrc=channel_layout=stereo:sample_rate=44100,atrim=0:{d:.3f},asetpts=PTS-STARTPTS[a{i}];"
            )

    curr_v = "v0"
    curr_a = "a0"
    timeline = durations[0]

    for idx in range(len(durations) - 1):
        offset = timeline - crossfade
        next_v = f"v{idx + 1}"
        next_a = f"a{idx + 1}"
        out_v = f"x_v{idx + 1}" if idx < len(durations) - 2 else "v_final"
        out_a = f"x_a{idx + 1}" if idx < len(durations) - 2 else "a_final"

        filter_parts.append(
            f"[{curr_v}][{next_v}]xfade=transition=fade:duration={crossfade}:offset={offset:.3f}[{out_v}];"
        )
        filter_parts.append(
            f"[{curr_a}][{next_a}]acrossfade=d={crossfade}[{out_a}];"
        )
        curr_v = out_v
        curr_a = out_a
        timeline = offset + durations[idx + 1]

    total_dur = min(58.0, timeline)
    cmd = [
        FFMPEG_BIN,
        "-y",
        *inputs,
        "-filter_complex", "".join(filter_parts),
        "-map", "[v_final]",
        "-map", "[a_final]",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", "18",
        "-preset", "slow",
        "-c:a", "aac",
        "-b:a", "192k",
        "-t", f"{total_dur:.3f}",
        "-movflags", "+faststart",
        str(output_path),
    ]

    print(f"\n[*] Assembling 7 clips into {output_path} (target ~{total_dur:.2f}s)...", flush=True)
    subprocess.run(cmd, check=True)
    final_d = probe_duration(output_path)
    if final_d < 55.0 or final_d > 59.5:
        raise RuntimeError(f"Final video duration {final_d:.2f}s is outside Shorts 55–59.5s range!")
    print(f"[✓] Final video ready: {output_path} ({output_path.stat().st_size} bytes, {final_d:.2f}s)", flush=True)
    return final_d


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 7 10s Meta AI clips and assemble ~57s Short.")
    parser.add_argument("--project", type=Path, required=True, help="Project directory containing lifecycle.json")
    parser.add_argument("--assemble-only", action="store_true", help="Skip Meta AI generation and only assemble existing videos/clip_01..07.mp4")
    args = parser.parse_args()

    project_dir = args.project.expanduser().resolve()
    lifecycle_path = project_dir / "lifecycle.json"
    if not lifecycle_path.is_file():
        raise FileNotFoundError(f"Missing {lifecycle_path}")

    data = json.loads(lifecycle_path.read_text(encoding="utf-8"))
    stages = data.get("stages", [])
    species = data.get("species", "")
    subject = data.get("subject", project_dir.name)
    slug = project_dir.name
    output_path = project_dir / f"{slug}_lifecycle_final_58s.mp4"

    if args.assemble_only:
        clip_paths = [project_dir / "videos" / f"clip_{i:02d}.mp4" for i in range(1, 8)]
    else:
        clip_paths = generate_clips(project_dir, stages, species, subject)

    assemble_clips(clip_paths, output_path, crossfade=float(data.get("crossfade_sec", CROSSFADE_SEC)))


if __name__ == "__main__":
    main()
