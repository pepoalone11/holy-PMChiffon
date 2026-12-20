#!/usr/bin/env python3
"""Standalone 3-act Meta AI producer & hard-cut FFmpeg assembler for anime-pet-shorts."""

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

FFMPEG_BIN = "/opt/homebrew/bin/ffmpeg"
FFPROBE_BIN = "/opt/homebrew/bin/ffprobe"


def probe_info(path: Path) -> dict:
    res = subprocess.run(
        [
            FFPROBE_BIN,
            "-v", "error",
            "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
            "-of", "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(res.stdout)


def probe_duration(path: Path) -> float:
    try:
        return float(probe_info(path).get("format", {}).get("duration", 0.0))
    except Exception:
        return 0.0


def has_audio(path: Path) -> bool:
    try:
        streams = probe_info(path).get("streams", [])
        return any(s.get("codec_type") == "audio" for s in streams)
    except Exception:
        return False


def make_contact_sheet(video_path: Path, out_jpg: Path, fps: float = 1.0, cols: int = 5, rows: int = 2, ss: float | None = None, dur: float | None = None) -> Path:
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    cmd = [FFMPEG_BIN, "-y", "-v", "error"]
    if ss is not None:
        cmd.extend(["-ss", f"{ss:.3f}"])
    if dur is not None:
        cmd.extend(["-t", f"{dur:.3f}"])
    cmd.extend([
        "-i", str(video_path),
        "-vf", f"fps={fps},scale=270:480:force_original_aspect_ratio=decrease,pad=270:480:(ow-iw)/2:(oh-ih)/2,tile={cols}x{rows}",
        "-frames:v", "1",
        str(out_jpg),
    ])
    subprocess.run(cmd, check=True)
    print(f"[✓] Contact sheet saved: {out_jpg}", flush=True)
    return out_jpg


def generate_acts(project_dir: Path, acts: list[dict]) -> list[Path]:
    videos_dir = project_dir / "videos"
    sheets_dir = project_dir / "sheets"
    videos_dir.mkdir(parents=True, exist_ok=True)
    sheets_dir.mkdir(parents=True, exist_ok=True)

    seen_urls: set[str] = set()
    initial_url = meta_ai_bridge.get_cdn_url()
    if initial_url:
        seen_urls.add(initial_url)
        print(f"[*] Ignoring existing Meta AI URL: {initial_url[:80]}...", flush=True)

    clip_paths: list[Path] = []
    for act in acts:
        aid = int(act.get("id", len(clip_paths) + 1))
        name = act.get("name", f"Act {aid}")
        prompt = act["prompt"]
        out_path = videos_dir / f"clip_{aid:02d}.mp4"
        clip_paths.append(out_path)

        if out_path.is_file() and out_path.stat().st_size > 300_000 and probe_duration(out_path) >= 5.0:
            print(f"[-] Act {aid:02d} ({name}) exists ({probe_duration(out_path):.2f}s). Skipping generation.", flush=True)
            sheet_path = sheets_dir / f"clip_{aid:02d}_sheet.jpg"
            if not sheet_path.is_file():
                make_contact_sheet(out_path, sheet_path, fps=1.0, cols=5, rows=2)
            continue

        print(f"\n[*] Sending Act {aid:02d}/{len(acts):02d}: {name}...", flush=True)
        new_url: str | None = None

        for send_round in range(1, 3):
            for attempt in range(1, 4):
                try:
                    meta_ai_bridge.send_directive(prompt)
                    break
                except RuntimeError as e:
                    if attempt == 3:
                        raise
                    print(f"    [!] Send attempt {attempt} failed ({e}); retrying in 5s...", flush=True)
                    time.sleep(5)

            deadline = time.time() + 240
            while time.time() < deadline:
                time.sleep(10)
                url = meta_ai_bridge.get_cdn_url()
                if url and url not in seen_urls:
                    new_url = url
                    seen_urls.add(url)
                    break
                print(f"    waiting for Act {aid:02d} (round {send_round})...", flush=True)

            if new_url:
                break
            print(f"    [!] Round {send_round} timed out for Act {aid:02d}; retrying...", flush=True)

        if not new_url:
            raise RuntimeError(f"Timed out waiting for Act {aid:02d} ({name}) in Meta AI.app")

        print(f"[✓] Act {aid:02d} URL ready. Downloading...", flush=True)
        meta_ai_bridge.download_video(new_url, out_path)
        print(f"[✓] Saved {out_path.name} ({out_path.stat().st_size} bytes, {probe_duration(out_path):.2f}s)", flush=True)
        make_contact_sheet(out_path, sheets_dir / f"clip_{aid:02d}_sheet.jpg", fps=1.0, cols=5, rows=2)
        time.sleep(2)

    return clip_paths


def assemble_cuts(project_dir: Path, cuts: list[dict], output_path: Path) -> float:
    videos_dir = project_dir / "videos"
    sheets_dir = project_dir / "sheets"
    sheets_dir.mkdir(parents=True, exist_ok=True)

    if not cuts:
        raise RuntimeError("No cuts defined in storyboard.json")

    unique_clips: list[str] = []
    clip_index: dict[str, int] = {}
    clip_audio: dict[str, bool] = {}

    for c in cuts:
        name = c["clip"]
        if name not in clip_index:
            full = videos_dir / name
            if not full.is_file():
                raise FileNotFoundError(f"Missing clip file: {full}")
            clip_index[name] = len(unique_clips)
            unique_clips.append(name)
            clip_audio[name] = has_audio(full)

    inputs: list[str] = []
    for name in unique_clips:
        inputs.extend(["-i", str(videos_dir / name)])

    filter_parts: list[str] = []
    concat_inputs: list[str] = []
    total_target = 0.0

    for i, c in enumerate(cuts):
        idx = clip_index[c["clip"]]
        start = float(c["start"])
        end = float(c["end"])
        seg_dur = end - start
        if seg_dur <= 0.1:
            raise RuntimeError(f"Invalid cut segment duration ({seg_dur:.2f}s): {c}")
        total_target += seg_dur

        filter_parts.append(
            f"[{idx}:v]trim={start:.3f}:{end:.3f},setpts=PTS-STARTPTS,fps=24,"
            f"scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280[v{i}];"
        )

        fade_in = 0.0 if i == 0 else 0.03
        fade_out = 0.10 if i == len(cuts) - 1 else 0.04
        fade_out_st = max(0.0, seg_dur - fade_out)

        if clip_audio[c["clip"]]:
            a_chain = f"[{idx}:a]atrim={start:.3f}:{end:.3f},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo"
            if fade_in > 0:
                a_chain += f",afade=t=in:st=0:d={fade_in:.3f}"
            a_chain += f",afade=t=out:st={fade_out_st:.3f}:d={fade_out:.3f}[a{i}];"
            filter_parts.append(a_chain)
        else:
            filter_parts.append(
                f"anullsrc=channel_layout=stereo:sample_rate=44100,atrim=0:{seg_dur:.3f},asetpts=PTS-STARTPTS[a{i}];"
            )
        concat_inputs.append(f"[v{i}][a{i}]")

    filter_parts.append(f"{''.join(concat_inputs)}concat=n={len(cuts)}:v=1:a=1[v_final][a_final]")

    cmd = [
        FFMPEG_BIN, "-y", "-v", "error",
        *inputs,
        "-filter_complex", "".join(filter_parts),
        "-map", "[v_final]",
        "-map", "[a_final]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        str(output_path),
    ]

    print(f"[*] Assembling {len(cuts)} hard cuts into {output_path} (target ~{total_target:.2f}s)...", flush=True)
    subprocess.run(cmd, check=True)

    info = probe_info(output_path)
    final_d = float(info["format"]["duration"])
    size_b = int(info["format"]["size"])
    print(f"[✓] Final video ready: {output_path} ({final_d:.2f}s, {size_b} bytes)", flush=True)

    fps = min(1.0, max(0.5, 20.0 / max(1.0, final_d)))
    make_contact_sheet(output_path, sheets_dir / "final_sheet.jpg", fps=fps, cols=5, rows=4)
    return final_d


def main() -> None:
    parser = argparse.ArgumentParser(description="Anime Pet Shorts — Meta AI 3-act producer & hard-cut assembler.")
    parser.add_argument("--project", type=Path, required=True, help="Episode directory containing storyboard.json")
    parser.add_argument("--assemble-only", action="store_true", help="Skip Meta AI generation and assemble from storyboard.json cuts")
    parser.add_argument("--sheets-only", action="store_true", help="Generate 1 fps contact sheets for videos/clip_*.mp4 only")
    parser.add_argument("--zoom", type=str, help="Clip filename inside videos/ for zoomed 4 fps audit sheet")
    parser.add_argument("--ss", type=float, default=0.0, help="Start timestamp (seconds) for --zoom")
    parser.add_argument("--dur", type=float, default=3.0, help="Duration (seconds) for --zoom")
    parser.add_argument("--fps", type=float, default=4.0, help="Sampling fps for --zoom")
    args = parser.parse_args()

    project_dir = args.project.expanduser().resolve()
    sb_path = project_dir / "storyboard.json"
    if not sb_path.is_file():
        raise FileNotFoundError(f"Missing {sb_path}")

    data = json.loads(sb_path.read_text(encoding="utf-8"))

    if args.zoom:
        src = project_dir / "videos" / args.zoom
        out = project_dir / "sheets" / f"zoom_{Path(args.zoom).stem}_{args.ss:.1f}s.jpg"
        make_contact_sheet(src, out, fps=args.fps, cols=6, rows=2, ss=args.ss, dur=args.dur)
        return

    if args.sheets_only:
        sheets_dir = project_dir / "sheets"
        for mp4 in sorted((project_dir / "videos").glob("clip_*.mp4")):
            make_contact_sheet(mp4, sheets_dir / f"{mp4.stem}_sheet.jpg", fps=1.0, cols=5, rows=2)
        return

    if not args.assemble_only:
        generate_acts(project_dir, data.get("acts", []))

    output_name = data.get("output_name", f"{project_dir.name}_final.mp4")
    assemble_cuts(project_dir, data.get("cuts", []), project_dir / output_name)


if __name__ == "__main__":
    main()
