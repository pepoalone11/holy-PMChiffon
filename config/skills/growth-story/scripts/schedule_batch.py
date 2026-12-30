#!/usr/bin/env python3
"""Upload rendered Growth Baby Reels and batch-schedule them via fb-autopost MCP."""

from __future__ import annotations

import argparse
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.append(str(SCRIPT_DIR))

import trigger_due_posts

GROWTH_BABY_PAGE_ID = "1352256757969013"
MOVIES_ROOT = Path("~/Movies/growth-baby-content").expanduser()


def parse_pack_markdown(md_path: Path) -> dict[str, str]:
    """Extract slug, scheduledAt, caption, and firstComment from a weekly pack markdown file."""
    text = md_path.read_text(encoding="utf-8")

    slug_m = re.search(r"^- \*\*Slug\*\*:\s*`([^`]+)`", text, re.M)
    sched_m = re.search(r"^- \*\*Schedule\*\*:\s*`([^`]+)`", text, re.M)
    cap_m = re.search(r"## 1\. โพสต์หลัก[^\n]*\n+(.*?)\n+---", text, re.S)
    fc_m = re.search(r"## 2\. คอมเมนต์เฉลย[^\n]*\n+(.*?)\n+---", text, re.S)

    if not (slug_m and sched_m and cap_m and fc_m):
        raise ValueError(f"Could not parse required sections in {md_path}")

    return {
        "slug": slug_m.group(1).strip(),
        "scheduledAt": sched_m.group(1).strip(),
        "caption": cap_m.group(1).strip(),
        "firstComment": fc_m.group(1).strip(),
    }


def upload_mp4(mcp_url: str, mp4_path: Path, req_id: int) -> str:
    """Create signed upload URL and PUT MP4 bytes, returning publicUrl."""
    size = mp4_path.stat().st_size
    up = trigger_due_posts.call_mcp(
        mcp_url,
        "create_upload_url",
        {"mimeType": "video/mp4", "size": size},
        req_id,
    )
    signed_url = up["signedUrl"]
    public_url = up["publicUrl"]

    data = mp4_path.read_bytes()
    for attempt in range(3):
        req = urllib.request.Request(
            signed_url,
            data=data,
            headers={"Content-Type": "video/mp4", "Content-Length": str(len(data))},
            method="PUT",
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                if resp.status not in (200, 201, 204):
                    raise RuntimeError(f"Upload failed with HTTP {resp.status}")
            return public_url
        except (urllib.error.HTTPError, urllib.error.URLError) as exc:
            if attempt == 2:
                raise
            print(f"[RETRY] Upload error for {mp4_path.name}: {exc}; retrying...")
            time.sleep(2 * (attempt + 1))
    return public_url


def resolve_growth_baby_target_id(mcp_url: str) -> str:
    """Lookup internal page ID for Growth Baby."""
    pages = trigger_due_posts.call_mcp(mcp_url, "list_channels", {}, 1).get("pages", [])
    for p in pages:
        if p.get("pageId") == GROWTH_BABY_PAGE_ID:
            return p["id"]
    raise RuntimeError(f"Growth Baby pageId {GROWTH_BABY_PAGE_ID} not found in fb-autopost")


def write_metadata(ep_dir: Path, final_mp4: Path, pack: dict[str, str], post_id: str, action: str) -> None:
    """Save clean copy & scheduled/published post ID metadata alongside final.mp4."""
    status_label = "published" if action == "publish_now" else "scheduled"
    content = (
        f"[VIDEO]\n{final_mp4}\n\n"
        f"[FACEBOOK REELS CAPTION]\n{pack['caption']}\n\n"
        f"[FIRST COMMENT]\n{pack['firstComment']}\n\n"
        f"[FB-AUTOPOST RESULT]\n"
        f"post_id: {post_id}\n"
        f"page: Growth Baby ({GROWTH_BABY_PAGE_ID})\n"
        f"scheduledAt: {pack['scheduledAt']}\n"
        f"status: {status_label}\n"
    )
    (ep_dir / "metadata.txt").write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch schedule Growth Baby Reels to fb-autopost")
    parser.add_argument("packs", nargs="+", type=Path, help="Weekly markdown pack files")
    parser.add_argument("--dry-run", action="store_true", help="Parse and verify files without uploading")
    args = parser.parse_args()

    packs = [parse_pack_markdown(p) for p in sorted(args.packs)]
    for pk in packs:
        mp4 = MOVIES_ROOT / pk["slug"] / "final.mp4"
        if not mp4.exists():
            raise FileNotFoundError(f"Missing video: {mp4}")

    if args.dry_run:
        for pk in packs:
            print(f"[DRY-RUN] {pk['slug']} -> {pk['scheduledAt']} | cap={len(pk['caption'])} chars | fc={len(pk['firstComment'])} chars")
        return

    mcp_url = trigger_due_posts.load_mcp_url()
    target_id = resolve_growth_baby_target_id(mcp_url)
    existing_posts = (
        trigger_due_posts.call_mcp(mcp_url, "list_posts", {"status": "scheduled"}, 2).get("posts", [])
        + trigger_due_posts.call_mcp(mcp_url, "list_posts", {"status": "published"}, 3).get("posts", [])
    )
    existing_captions = {p.get("caption", "").strip() for p in existing_posts}

    req_id = 10
    for pk in packs:
        if pk["caption"] in existing_captions:
            print(f"[SKIP] Already scheduled/published matching caption for {pk['slug']}")
            continue
        ep_dir = MOVIES_ROOT / pk["slug"]
        final_mp4 = ep_dir / "final.mp4"
        public_url = upload_mp4(mcp_url, final_mp4, req_id)
        req_id += 1
        is_now = pk["scheduledAt"] == "publish_now"
        action = "publish_now" if is_now else "schedule"
        post_args = {
            "postType": "reel",
            "mediaUrls": [public_url],
            "targetPageIds": [target_id],
            "caption": pk["caption"],
            "firstComment": pk["firstComment"],
            "action": action,
        }
        if not is_now:
            post_args["scheduledAt"] = pk["scheduledAt"]
        created = trigger_due_posts.call_mcp(mcp_url, "create_post", post_args, req_id)
        req_id += 1
        post_id = created.get("post", {}).get("id") or created.get("id", "")
        write_metadata(ep_dir, final_mp4, pk, post_id, action)
        tag = "PUBLISHED" if is_now else "SCHEDULED"
        print(f"[{tag}] {pk['slug']} @ {pk['scheduledAt']} -> post_id={post_id}")


if __name__ == "__main__":
    main()
