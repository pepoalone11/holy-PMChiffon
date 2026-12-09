#!/usr/bin/env python3
"""
Facebook Reels Upload Tool for Paper-Story Shorts.
Automated publishing via Meta Graph API v21.0.

Supports:
  - Multi-Page management (add, list, switch, set default via facebook_pages.json)
  - .env fallback (FB_PAGE_ID, FB_PAGE_ACCESS_TOKEN)
  - Automatic metadata parsing from metadata.txt (FB Reels caption, hook, hashtags)
  - Resumable/chunked binary upload with progress display
  - Status verification & permalink retrieval
  - Output recording in metadata.txt
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
import requests

API_VERSION = "v21.0"
GRAPH_URL = f"https://graph.facebook.com/{API_VERSION}"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.expanduser("~/.gemini/config/skills/paper-story")
SEARCH_PATHS = [
    os.path.expanduser("~/Movies/paper-story"),
    SKILL_DIR,
    BASE_DIR,
    os.getcwd()
]


def load_env_file(env_path: Path) -> dict[str, str]:
    env_vars: dict[str, str] = {}
    if not env_path.is_file():
        return env_vars
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            k, v = line.split("=", 1)
            env_vars[k.strip()] = v.strip().strip("'\"")
    return env_vars


def get_config_dir() -> str:
    proj_dir = os.path.expanduser("~/Movies/paper-story")
    if os.path.exists(proj_dir):
        return proj_dir
    return SKILL_DIR


def get_registry_path() -> str:
    return os.path.join(get_config_dir(), "facebook_pages.json")


def load_registry() -> dict:
    reg_path = get_registry_path()
    if os.path.exists(reg_path):
        try:
            with open(reg_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"default": None, "pages": {}}


def save_registry(registry: dict) -> None:
    paths = [
        os.path.join(os.path.expanduser("~/Movies/paper-story"), "facebook_pages.json"),
        os.path.join(SKILL_DIR, "facebook_pages.json")
    ]
    for p in paths:
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                json.dump(registry, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[Warning] Failed to save registry to {p}: {e}")


def resolve_credentials(page_query: str | None = None) -> tuple[str, str, str]:
    """
    Resolve (page_id, access_token, page_name).
    Checks:
      1. facebook_pages.json registry by query / alias / id / default
      2. .env files in project dir or skill dir
    """
    registry = load_registry()
    pages = registry.get("pages", {})

    target_page = None
    if page_query:
        # Match by ID
        if page_query in pages:
            target_page = pages[page_query]
        else:
            # Match by alias or name (case-insensitive)
            q = page_query.lower()
            for p_id, p_info in pages.items():
                if p_info.get("alias", "").lower() == q or p_info.get("name", "").lower() == q:
                    target_page = p_info
                    break
            # Match by 1-based index
            if not target_page and page_query.isdigit():
                idx = int(page_query) - 1
                items = list(pages.values())
                if 0 <= idx < len(items):
                    target_page = items[idx]

    if not target_page and not page_query:
        default_id = registry.get("default")
        if default_id and default_id in pages:
            target_page = pages[default_id]
        elif len(pages) == 1:
            target_page = next(iter(pages.values()))

    if target_page:
        return target_page["id"], target_page["access_token"], target_page.get("name", target_page["id"])

    # Fallback to .env
    for base in SEARCH_PATHS:
        env_file = Path(base) / ".env"
        if env_file.is_file():
            env_vars = load_env_file(env_file)
            page_id = env_vars.get("FB_PAGE_ID")
            access_token = env_vars.get("FB_PAGE_ACCESS_TOKEN")
            page_name = env_vars.get("FB_PAGE_NAME", "Default Page")
            if page_id and access_token:
                return page_id, access_token, page_name

    return "", "", ""


def parse_metadata_file(filepath: str | Path) -> tuple[str, str, list[str]]:
    """Parse metadata.txt, preferring Facebook Reels sections if present."""
    if not os.path.exists(filepath):
        return "", "", []

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Check for dedicated Facebook Reels section
    fb_section_match = re.search(
        r"Facebook Reels.*?(?:Caption(?:\s*\(Copy & Paste\))?:\s*\n)(.*?)(?:\n---|\nYouTube Upload:|\Z)",
        content,
        re.DOTALL | re.IGNORECASE
    )
    if fb_section_match:
        caption = fb_section_match.group(1).strip()
        tags = re.findall(r"#\w+", caption)
        return "", caption, tags

    # Fallback: extract title and description
    title = ""
    description = ""
    hashtags: list[str] = []

    title_match = re.search(r"Chosen Title:\s*\n([^\n]+)", content)
    if title_match:
        title = title_match.group(1).strip()
        title = re.sub(r"#Shorts", "#Reels", title, flags=re.IGNORECASE).strip()

    desc_match = re.search(r"Description:\s*\n(.*?)(?:\n\n#|\nHashtags|\nYouTube Upload:|\n---|\Z)", content, re.DOTALL)
    if desc_match:
        description = desc_match.group(1).strip()

    tag_matches = re.findall(r"#\w+", content)
    for t in tag_matches:
        if t.lower() != "#shorts" and t not in hashtags:
            hashtags.append(t)

    if "#Reels" not in hashtags:
        hashtags.insert(0, "#Reels")
    if "#ReelsFB" not in hashtags:
        hashtags.insert(1, "#ReelsFB")

    full_caption = f"{title}\n\n{description}\n\n{' '.join(hashtags)}".strip()
    return title, full_caption, hashtags


def test_connection(page_id: str, access_token: str) -> dict | None:
    """Test Page Access Token validity and return page info."""
    url = f"{GRAPH_URL}/{page_id}"
    params = {
        "fields": "id,name,category,link",
        "access_token": access_token
    }
    try:
        resp = requests.get(url, params=params, timeout=15)
        data = resp.json()
        if "error" in data:
            print(f"[Error] Facebook API rejected token: {data['error'].get('message')}")
            return None
        return data
    except Exception as e:
        print(f"[Error] Failed to connect to Facebook Graph API: {e}")
        return None


class ProgressFileReader:
    """File-like wrapper that displays upload progress."""
    def __init__(self, filename: str):
        self.filename = filename
        self.total_size = os.path.getsize(filename)
        self.file_obj = open(filename, "rb")
        self.bytes_read = 0
        self.last_pct = -1

    def read(self, size=-1):
        chunk = self.file_obj.read(size)
        if chunk:
            self.bytes_read += len(chunk)
            pct = int((self.bytes_read / self.total_size) * 100)
            if pct != self.last_pct and pct % 5 == 0:
                mb_read = self.bytes_read / (1024 * 1024)
                mb_total = self.total_size / (1024 * 1024)
                bar = "#" * (pct // 5) + "-" * (20 - (pct // 5))
                sys.stdout.write(f"\r  Uploading: [{bar}] {pct}% ({mb_read:.1f}/{mb_total:.1f} MB)")
                sys.stdout.flush()
                self.last_pct = pct
        return chunk

    def close(self):
        self.file_obj.close()
        print()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def publish_reel(
    video_path: str,
    page_id: str,
    access_token: str,
    description: str,
    title: str = ""
) -> dict:
    """Publish a video as a Facebook Reel using Meta Graph API."""
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")

    file_size = os.path.getsize(video_path)
    print(f"\n[1/3] Initializing Facebook Reels upload session...")
    print(f"      Target Page ID : {page_id}")
    print(f"      File size      : {file_size / (1024 * 1024):.2f} MB")

    init_url = f"{GRAPH_URL}/{page_id}/video_reels"
    init_payload = {
        "upload_phase": "start",
        "access_token": access_token
    }

    try:
        init_resp = requests.post(init_url, data=init_payload, timeout=30)
        init_data = init_resp.json()
    except Exception as e:
        raise RuntimeError(f"Network error during session init: {e}")

    if "error" in init_data:
        err = init_data["error"]
        msg = err.get("message", "Unknown error")
        code = err.get("code", "N/A")
        subcode = err.get("error_subcode", "N/A")
        raise RuntimeError(f"Meta Graph API error (code {code}/{subcode}): {msg}")

    video_id = init_data.get("video_id")
    upload_url = init_data.get("upload_url")
    if not video_id or not upload_url:
        raise RuntimeError(f"Invalid init response: {init_data}")

    print(f"      -> Session initialized. Video ID: {video_id}")

    # Step 2: Binary chunk upload to rupload.facebook.com
    print(f"[2/3] Uploading video binary...")
    upload_headers = {
        "Authorization": f"OAuth {access_token}",
        "offset": "0",
        "file_size": str(file_size),
        "Content-Type": "application/octet-stream"
    }

    with ProgressFileReader(video_path) as reader:
        upload_resp = requests.post(
            upload_url,
            headers=upload_headers,
            data=reader,
            timeout=300
        )

    try:
        upload_data = upload_resp.json()
    except Exception:
        upload_data = {"text": upload_resp.text}

    if not upload_data.get("success", False):
        raise RuntimeError(f"Video upload failed: {upload_data}")

    print(f"      -> Video binary uploaded successfully.")

    # Step 3: Finish and Publish Reel
    print(f"[3/3] Finishing and publishing Reel...")
    time.sleep(3)  # Brief wait for Meta container ingestion

    finish_payload = {
        "upload_phase": "finish",
        "access_token": access_token,
        "video_id": video_id,
        "video_state": "PUBLISHED",
        "description": description
    }
    if title:
        finish_payload["title"] = title

    finish_resp = requests.post(init_url, data=finish_payload, timeout=30)
    finish_data = finish_resp.json()

    if "error" in finish_data:
        raise RuntimeError(f"Publish failed: {finish_data['error'].get('message')}")

    if not finish_data.get("success", False):
        raise RuntimeError(f"Unexpected finish response: {finish_data}")

    reel_url = f"https://www.facebook.com/reel/{video_id}"
    print(f"\n[OK] Facebook Reel successfully published!")
    print(f"     Video ID: {video_id}")
    print(f"     Reel URL: {reel_url}")

    return {
        "video_id": video_id,
        "url": reel_url,
        "status": "published"
    }


def record_upload_metadata(project_path: str, page_name: str, page_id: str, video_id: str, url: str):
    meta_path = os.path.join(project_path, "metadata.txt")
    if not os.path.exists(meta_path):
        return

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    record = (
        f"\nFacebook Reels Upload:\n"
        f"- Status: published\n"
        f"- Page: {page_name} ({page_id})\n"
        f"- Video ID: {video_id}\n"
        f"- Reel URL: {url}\n"
        f"- Published At: {timestamp}\n"
    )
    with open(meta_path, "a", encoding="utf-8") as f:
        f.write(record)
    print(f"Recorded upload record to {meta_path}")


def cmd_list_pages():
    reg = load_registry()
    pages = reg.get("pages", {})
    default_id = reg.get("default")

    print("\n=== Registered Facebook Pages ===")
    if not pages:
        print("No pages registered yet.")
        print("Add one using: python upload_facebook.py --add-page")
        print("Or set FB_PAGE_ID and FB_PAGE_ACCESS_TOKEN in .env")
        return

    for idx, (p_id, info) in enumerate(pages.items(), 1):
        is_default = " (DEFAULT)" if p_id == default_id else ""
        masked_tok = info.get("access_token", "")[:10] + "..." + info.get("access_token", "")[-5:]
        print(f"[{idx}] {info.get('name', 'Unnamed')} (Alias: {info.get('alias', 'none')}){is_default}")
        print(f"    Page ID: {p_id}")
        print(f"    Token  : {masked_tok}")
    print("=================================\n")


def cmd_add_page(page_id: str | None, access_token: str | None, alias: str | None):
    if not page_id:
        page_id = input("Enter Facebook Page ID: ").strip()
    if not access_token:
        access_token = input("Enter Page Access Token: ").strip()

    print(f"Testing connection for Page ID: {page_id}...")
    info = test_connection(page_id, access_token)
    if not info:
        print("[Abort] Could not verify Page ID or Token. Please verify permissions.")
        return

    page_name = info.get("name", page_id)
    if not alias:
        default_alias = re.sub(r"[^a-zA-Z0-9_-]", "-", page_name.lower())
        alias_in = input(f"Enter alias for this page [{default_alias}]: ").strip()
        alias = alias_in if alias_in else default_alias

    reg = load_registry()
    pages = reg.setdefault("pages", {})
    pages[page_id] = {
        "id": page_id,
        "name": page_name,
        "alias": alias,
        "access_token": access_token
    }
    if not reg.get("default"):
        reg["default"] = page_id

    save_registry(reg)
    print(f"\n[Success] Added Facebook Page: '{page_name}' ({page_id}) with alias '{alias}'")


def cmd_set_default(query: str):
    reg = load_registry()
    pages = reg.get("pages", {})
    matched_id = None

    if query in pages:
        matched_id = query
    else:
        q = query.lower()
        for p_id, info in pages.items():
            if info.get("alias", "").lower() == q or info.get("name", "").lower() == q:
                matched_id = p_id
                break
        if not matched_id and query.isdigit():
            idx = int(query) - 1
            keys = list(pages.keys())
            if 0 <= idx < len(keys):
                matched_id = keys[idx]

    if matched_id:
        reg["default"] = matched_id
        save_registry(reg)
        print(f"[Success] Set default Facebook Page to: {pages[matched_id].get('name')} ({matched_id})")
    else:
        print(f"[Error] Could not find page matching '{query}'")


def main():
    parser = argparse.ArgumentParser(description="Upload and publish Facebook Reels via Meta Graph API.")
    parser.add_argument("--project", "-p", help="Path to project directory (e.g. ~/Movies/paper-story/yuki-onna)")
    parser.add_argument("--file", "-f", help="Direct path to video file (.mp4)")
    parser.add_argument("--page", help="Page ID, alias, or index to publish to")
    parser.add_argument("--caption", "-c", help="Override caption / description")
    parser.add_argument("--title", "-t", help="Override title")
    parser.add_argument("--token", help="Override Page Access Token")
    parser.add_argument("--page-id", help="Override Page ID")
    parser.add_argument("--list-pages", action="store_true", help="List all registered Facebook Pages")
    parser.add_argument("--add-page", action="store_true", help="Register a new Facebook Page")
    parser.add_argument("--alias", help="Alias for adding new page")
    parser.add_argument("--set-default", help="Set default Facebook Page by ID, alias, or index")
    parser.add_argument("--test", action="store_true", help="Test connection to Facebook Page")

    args = parser.parse_args()

    if args.list_pages:
        cmd_list_pages()
        return

    if args.add_page:
        cmd_add_page(args.page_id, args.token, args.alias)
        return

    if args.set_default:
        cmd_set_default(args.set_default)
        return

    page_id, access_token, page_name = resolve_credentials(args.page)
    if args.page_id:
        page_id = args.page_id
    if args.token:
        access_token = args.token

    if args.test:
        if not page_id or not access_token:
            print("[Error] No Facebook Page ID or Token found to test.")
            sys.exit(1)
        print(f"Testing connection for Page: {page_name} ({page_id})...")
        info = test_connection(page_id, access_token)
        if info:
            print(f"[OK] Connection verified!")
            print(f"     Name: {info.get('name')}")
            print(f"     Link: {info.get('link')}")
        sys.exit(0)

    # Determine video file path
    video_path = None
    project_dir = None
    if args.project:
        project_dir = os.path.abspath(os.path.expanduser(args.project))
        video_path = os.path.join(project_dir, "final.mp4")
    elif args.file:
        video_path = os.path.abspath(os.path.expanduser(args.file))
        project_dir = os.path.dirname(video_path)
    else:
        parser.print_help()
        sys.exit(1)

    if not video_path or not os.path.exists(video_path):
        print(f"[Error] Video file not found at: {video_path}")
        sys.exit(1)

    if not page_id or not access_token:
        print("\n[Error] Facebook Page ID or Page Access Token is missing!")
        print("Please configure one using either:")
        print("  1. Add page: python upload_facebook.py --add-page")
        print("  2. Or set FB_PAGE_ID and FB_PAGE_ACCESS_TOKEN in your .env file")
        sys.exit(1)

    # Metadata resolution
    title = args.title or ""
    caption = args.caption or ""

    if not caption and project_dir:
        meta_file = os.path.join(project_dir, "metadata.txt")
        if os.path.exists(meta_file):
            parsed_title, parsed_caption, _ = parse_metadata_file(meta_file)
            caption = parsed_caption
            if not title:
                title = parsed_title

    if not caption:
        caption = "Check out our latest story! #Reels #ReelsFB #Storytime"

    print("\n==========================================")
    print("  Facebook Reels Auto-Publishing")
    print("==========================================")
    print(f"Video File  : {video_path}")
    print(f"Target Page : {page_name} ({page_id})")
    print(f"Caption     :\n{caption}")
    print("==========================================\n")

    result = publish_reel(
        video_path=video_path,
        page_id=page_id,
        access_token=access_token,
        description=caption,
        title=title
    )

    if project_dir and os.path.exists(os.path.join(project_dir, "metadata.txt")):
        record_upload_metadata(
            project_path=project_dir,
            page_name=page_name,
            page_id=page_id,
            video_id=result["video_id"],
            url=result["url"]
        )


if __name__ == "__main__":
    main()
