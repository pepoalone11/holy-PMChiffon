#!/usr/bin/env python3
"""Sequential, idempotent Meta AI batch producer for Growth Baby Reels."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.append(str(SCRIPT_DIR))

import meta_ai_bridge
import render_growth_reel


def wait_for_url_count(expected_count: int, timeout_sec: int = 180, poll_sec: int = 10) -> list[str]:
    """Poll active Meta AI chat until at least expected_count video URLs appear."""
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        urls = meta_ai_bridge.get_active_session_urls()
        if len(urls) >= expected_count:
            time.sleep(3)
            return meta_ai_bridge.get_active_session_urls()
        time.sleep(poll_sec)
    raise TimeoutError(f"Timed out waiting for {expected_count} video URLs in active Meta AI chat.")


def produce_episode(ep_dir: Path) -> Path:
    """Generate a single-scene clip (or legacy 2-part clips) via Meta AI and render final.mp4."""
    ep_dir = ep_dir.resolve()
    final_mp4 = ep_dir / "final.mp4"
    if final_mp4.exists() and final_mp4.stat().st_size > 100_000:
        print(f"[SKIP] Already rendered: {final_mp4}")
        return final_mp4

    clips_dir = ep_dir / "meta_clips"
    clips_dir.mkdir(parents=True, exist_ok=True)
    single_directive = ep_dir / "meta_ai_directive.txt"

    if single_directive.exists():
        raw_mp4 = clips_dir / "raw.mp4"
        if not (raw_mp4.exists() and raw_mp4.stat().st_size > 100_000):
            print(f"\n=== [{ep_dir.name}] Sending single-scene directive (new chat) ===")
            prompt_txt = single_directive.read_text(encoding="utf-8")
            meta_ai_bridge.send_directive(prompt_txt, new_chat=True, project_dir=ep_dir)
            urls = wait_for_url_count(1, timeout_sec=180, poll_sec=10)
            meta_ai_bridge.download_video(urls[-1], raw_mp4)
            print(f"[{ep_dir.name}] Downloaded raw.mp4 ({render_growth_reel.probe_duration(raw_mp4):.2f}s)")
    else:
        p1_raw = clips_dir / "raw_part1.mp4"
        p2_raw = clips_dir / "raw_part2.mp4"
        p1_txt = (ep_dir / "meta_ai_directive_part1.txt").read_text(encoding="utf-8")
        p2_txt = (ep_dir / "meta_ai_directive_part2.txt").read_text(encoding="utf-8")

        if not (p1_raw.exists() and p2_raw.exists()):
            print(f"\n=== [{ep_dir.name}] Sending Part 1 (new chat) ===")
            meta_ai_bridge.send_directive(p1_txt, new_chat=True, project_dir=ep_dir)
            urls_1 = wait_for_url_count(1, timeout_sec=180, poll_sec=10)
            meta_ai_bridge.download_video(urls_1[-1], p1_raw)
            print(f"[{ep_dir.name}] Downloaded Part 1 ({render_growth_reel.probe_duration(p1_raw):.2f}s)")

            print(f"=== [{ep_dir.name}] Sending Part 2 (same chat) ===")
            meta_ai_bridge.send_directive(p2_txt, new_chat=False, project_dir=ep_dir)
            urls_2 = wait_for_url_count(2, timeout_sec=180, poll_sec=10)
            meta_ai_bridge.download_video(urls_2[-1], p2_raw)
            print(f"[{ep_dir.name}] Downloaded Part 2 ({render_growth_reel.probe_duration(p2_raw):.2f}s)")

    out = render_growth_reel.render_growth_reel(project_dir=ep_dir, mode="overlay")
    print(f"[{ep_dir.name}] DONE -> {out}")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch produce Growth Baby Reels via Meta AI")
    parser.add_argument("projects", nargs="+", type=Path, help="Episode directories under ~/Movies/growth-baby-content/")
    args = parser.parse_args()

    for proj in args.projects:
        produce_episode(proj)


if __name__ == "__main__":
    main()
