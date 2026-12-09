#!/usr/bin/env python3
"""
YouTube Multi-Channel Upload Tool for Paper-Story Shorts.
Supports:
  - Multi-channel management (add, list, switch, set default)
  - Automatic metadata parsing from metadata.txt
  - Resumable chunked uploads with progress
  - Shorts auto-detection & tagging
"""

import os
import sys
import argparse
import json
import re
from pathlib import Path
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

SCOPES = [
    'https://www.googleapis.com/auth/youtube.upload',
    'https://www.googleapis.com/auth/youtube.readonly'
]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.expanduser("~/.gemini/config/skills/paper-story")

SEARCH_PATHS = [
    os.path.expanduser("~/Movies/paper-story"),
    SKILL_DIR,
    BASE_DIR,
    os.getcwd()
]

def find_file(filename):
    for base in SEARCH_PATHS:
        p = os.path.join(base, filename)
        if os.path.exists(p):
            return p
    return os.path.join(SEARCH_PATHS[0], filename)

def get_config_dir():
    # Prefer project dir if inside ~/Movies/paper-story, else skill dir
    proj_dir = os.path.expanduser("~/Movies/paper-story")
    if os.path.exists(proj_dir):
        return proj_dir
    return SKILL_DIR

def get_registry_path():
    cfg_dir = get_config_dir()
    return os.path.join(cfg_dir, "channels.json")

def load_registry():
    reg_path = get_registry_path()
    if os.path.exists(reg_path):
        try:
            with open(reg_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {"default": None, "channels": {}}

def save_registry(registry):
    # Save to both project dir and skill dir if possible
    paths = [
        os.path.join(os.path.expanduser("~/Movies/paper-story"), "channels.json"),
        os.path.join(SKILL_DIR, "channels.json")
    ]
    for p in paths:
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w', encoding='utf-8') as f:
                json.dump(registry, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[Warning] Failed to save registry to {p}: {e}")

def get_tokens_dir():
    cfg_dir = get_config_dir()
    tok_dir = os.path.join(cfg_dir, "tokens")
    os.makedirs(tok_dir, exist_ok=True)
    return tok_dir

def parse_metadata_file(filepath):
    """Parse metadata.txt into title, description, and hashtags."""
    if not os.path.exists(filepath):
        return None, None, []
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    title = ""
    description = ""
    hashtags = []
    
    title_match = re.search(r"Chosen Title:\s*\n([^\n]+)", content, re.IGNORECASE)
    if title_match:
        title = title_match.group(1).strip()
    
    desc_match = re.search(r"Description:\s*\n(.*?)(?=\n\s*(?:Hashtags|Tags):|\Z)", content, re.DOTALL | re.IGNORECASE)
    if desc_match:
        description = desc_match.group(1).strip()
    
    tags_match = re.search(r"(?:Hashtags|Tags):\s*\n([^\n]+)", content, re.IGNORECASE)
    if tags_match:
        raw_tags = tags_match.group(1).strip()
        if ',' in raw_tags:
            hashtags = [t.strip().lstrip('#') for t in raw_tags.split(',') if t.strip()]
        else:
            hashtags = [t.strip().lstrip('#') for t in raw_tags.split() if t.strip()]
        
    return title, description, hashtags

def get_channel_info_from_creds(creds):
    youtube = build('youtube', 'v3', credentials=creds)
    res = youtube.channels().list(mine=True, part='snippet').execute()
    items = res.get('items', [])
    if not items:
        raise ValueError("No YouTube channel found for these credentials.")
    channel_id = items[0]['id']
    title = items[0]['snippet']['title']
    return channel_id, title

def auto_migrate_existing_token():
    """Migrate legacy token.json to tokens/ if not already registered."""
    registry = load_registry()
    legacy_token = find_file("token.json")
    if os.path.exists(legacy_token) and not registry.get("channels"):
        try:
            creds = Credentials.from_authorized_user_file(legacy_token, SCOPES)
            if creds and creds.valid or (creds and creds.refresh_token):
                if creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                channel_id, title = get_channel_info_from_creds(creds)
                tok_dir = get_tokens_dir()
                new_token_file = os.path.join(tok_dir, f"token_{channel_id}.json")
                with open(new_token_file, 'w', encoding='utf-8') as f:
                    f.write(creds.to_json())
                registry["channels"][channel_id] = {
                    "id": channel_id,
                    "title": title,
                    "token_file": new_token_file
                }
                registry["default"] = channel_id
                save_registry(registry)
                print(f"[Migration] Migrated existing token for channel: {title} ({channel_id})")
        except Exception as e:
            print(f"[Warning] Failed to migrate legacy token.json: {e}")

def add_new_channel(alias=None):
    client_secret_file = find_file('client_secret.json')
    if not os.path.exists(client_secret_file):
        raise FileNotFoundError(f"client_secret.json not found in search paths: {SEARCH_PATHS}")
    
    print("\n[OAuth] Initiating authorization flow to connect a YouTube channel...")
    print("[OAuth] When the browser opens, select the Google Account and the specific YouTube Channel/Brand Account you want to connect.")
    
    flow = InstalledAppFlow.from_client_secrets_file(client_secret_file, SCOPES)
    # prompt='select_account' forces Google to show account & channel picker
    creds = flow.run_local_server(port=0, open_browser=True, prompt='select_account')
    
    channel_id, title = get_channel_info_from_creds(creds)
    
    tok_dir = get_tokens_dir()
    token_file = os.path.join(tok_dir, f"token_{channel_id}.json")
    with open(token_file, 'w', encoding='utf-8') as f:
        f.write(creds.to_json())
        
    registry = load_registry()
    registry["channels"][channel_id] = {
        "id": channel_id,
        "title": title,
        "alias": alias or title,
        "token_file": token_file
    }
    if not registry.get("default"):
        registry["default"] = channel_id
        
    save_registry(registry)
    print(f"\n[Success] Successfully connected channel: '{title}' (ID: {channel_id})")
    print(f"Token saved to: {token_file}")
    return channel_id, title

def list_channels():
    auto_migrate_existing_token()
    registry = load_registry()
    channels = registry.get("channels", {})
    default_id = registry.get("default")

    if not channels:
        print("[Channels] No YouTube channels currently registered.")
        print("Run with `--add-channel` to connect your first channel.")
        return []

    print("\n--- Connected YouTube Channels ---")
    channel_list = []
    for idx, (cid, info) in enumerate(channels.items(), 1):
        is_def = " (DEFAULT)" if cid == default_id else ""
        alias = f" [Alias: {info.get('alias')}]" if info.get('alias') and info.get('alias') != info.get('title') else ""
        print(f" [{idx}] {info.get('title')} (ID: {cid}){alias}{is_def}")
        channel_list.append((cid, info))
    print("----------------------------------\n")
    return channel_list

def resolve_channel(channel_query=None):
    """Resolve channel by index, title, alias, or ID. Fallback to default or single channel."""
    auto_migrate_existing_token()
    registry = load_registry()
    channels = registry.get("channels", {})

    if not channels:
        raise ValueError("No YouTube channels connected. Run with `--add-channel` first.")

    # If channel_query is provided
    if channel_query:
        q = str(channel_query).strip().lower()
        # Check by 1-based index
        if q.isdigit():
            idx = int(q) - 1
            all_cids = list(channels.keys())
            if 0 <= idx < len(all_cids):
                return channels[all_cids[idx]]

        # Check by ID exact match
        for cid, info in channels.items():
            if cid.lower() == q:
                return info

        # Check by Title or Alias (case-insensitive substring or exact match)
        for cid, info in channels.items():
            title = info.get('title', '').lower()
            alias = info.get('alias', '').lower()
            if q == title or q == alias or q in title or q in alias:
                return info

        raise ValueError(f"Channel '{channel_query}' not found in registered channels: {[c['title'] for c in channels.values()]}")

    # If only 1 channel exists
    if len(channels) == 1:
        return list(channels.values())[0]

    # If default exists
    def_id = registry.get("default")
    if def_id and def_id in channels:
        return channels[def_id]

    # Multiple channels exist and no default
    return list(channels.values())[0]

def get_authenticated_service_for_channel(channel_info):
    token_file = channel_info.get("token_file")
    if not token_file or not os.path.exists(token_file):
        raise FileNotFoundError(f"Token file for channel '{channel_info.get('title')}' not found at: {token_file}")

    creds = Credentials.from_authorized_user_file(token_file, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print(f"[OAuth] Refreshing token for channel '{channel_info.get('title')}'...")
            creds.refresh(Request())
            with open(token_file, 'w', encoding='utf-8') as f:
                f.write(creds.to_json())
        else:
            raise RuntimeError(f"Credentials for channel '{channel_info.get('title')}' are invalid. Please run `--add-channel` to re-authenticate.")

    return build('youtube', 'v3', credentials=creds)

def upload_video(youtube, video_path, title, description, tags, privacy_status='unlisted', category_id='24', channel_title=""):
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")

    if "#Shorts" not in title and "#Shorts" not in description:
        description = f"{description}\n\n#Shorts"

    body = {
        'snippet': {
            'title': title,
            'description': description,
            'tags': tags,
            'categoryId': category_id
        },
        'status': {
            'privacyStatus': privacy_status,
            'selfDeclaredMadeForKids': False
        }
    }

    print(f"\n[Upload] Preparing upload:")
    print(f"  - Target Channel: {channel_title}")
    print(f"  - File: {video_path} ({os.path.getsize(video_path) / (1024*1024):.2f} MB)")
    print(f"  - Title: {title}")
    print(f"  - Privacy: {privacy_status}")
    print(f"  - Category: {category_id}")
    print(f"  - Tags: {', '.join(tags)}")
    print(f"  - Description:\n{description}\n")

    media = MediaFileUpload(
        video_path,
        mimetype='video/*',
        chunksize=1024 * 1024 * 4,
        resumable=True
    )

    request = youtube.videos().insert(
        part=','.join(body.keys()),
        body=body,
        media_body=media
    )

    response = None
    print("[Upload] Uploading in progress...")
    while response is None:
        status, response = request.next_chunk()
        if status:
            progress = int(status.progress() * 100)
            print(f"[Upload] Progress: {progress}%")

    video_id = response.get('id')
    print(f"\n[Success] Upload complete!")
    print(f"Channel: {channel_title}")
    print(f"Video ID: {video_id}")
    print(f"Watch URL: https://www.youtube.com/watch?v={video_id}")
    print(f"Shorts URL: https://www.youtube.com/shorts/{video_id}")
    return response

def main():
    parser = argparse.ArgumentParser(description="Multi-Channel YouTube Upload Tool for Paper-Story Shorts")
    parser.add_argument("--file", "-f", help="Path to video file (e.g. appalachian-forest-rules/final.mp4)")
    parser.add_argument("--title", "-t", help="Video title")
    parser.add_argument("--desc", "-d", help="Video description")
    parser.add_argument("--tags", help="Comma-separated tags")
    parser.add_argument("--privacy", "-p", choices=['public', 'unlisted', 'private'], default='unlisted', help="Privacy status (default: unlisted)")
    parser.add_argument("--category", "-c", default="24", help="YouTube category ID (default: 24 - Entertainment)")
    parser.add_argument("--metadata", "-m", help="Path to metadata.txt file to auto-populate title/description/tags")
    parser.add_argument("--project", help="Project directory path (auto-resolves final.mp4 and metadata.txt)")
    
    # Multi-channel commands
    parser.add_argument("--channel", help="Specify channel name, index (1, 2...), or Channel ID")
    parser.add_argument("--list-channels", action="store_true", help="List all registered YouTube channels")
    parser.add_argument("--add-channel", action="store_true", help="Connect and authorize an additional YouTube channel")
    parser.add_argument("--set-default", help="Set the default channel by name, index, or ID")
    parser.add_argument("--alias", help="Optional alias for newly added channel")

    args = parser.parse_args()

    # 1. List channels action
    if args.list_channels:
        list_channels()
        return

    # 2. Add channel action
    if args.add_channel:
        add_new_channel(alias=args.alias)
        list_channels()
        return

    # 3. Set default channel action
    if args.set_default:
        ch = resolve_channel(args.set_default)
        reg = load_registry()
        reg["default"] = ch["id"]
        save_registry(reg)
        print(f"[Default Channel] Set default channel to: '{ch['title']}' ({ch['id']})")
        return

    # 4. Upload action
    if args.project:
        proj_dir = os.path.abspath(os.path.expanduser(args.project))
        if not args.file:
            cand = os.path.join(proj_dir, "final.mp4")
            if os.path.exists(cand):
                args.file = cand
        if not args.metadata:
            cand_meta = os.path.join(proj_dir, "metadata.txt")
            if os.path.exists(cand_meta):
                args.metadata = cand_meta

    if not args.file:
        # If no file and no command, list channels for convenience
        list_channels()
        print("Note: To upload a video, specify --file or --project, and optionally --channel.")
        return

    # Resolve target channel
    target_channel = resolve_channel(args.channel)
    youtube = get_authenticated_service_for_channel(target_channel)

    title = args.title
    desc = args.desc
    tags = [t.strip() for t in args.tags.split(',')] if args.tags else []

    if args.metadata:
        m_title, m_desc, m_tags = parse_metadata_file(args.metadata)
        if not title and m_title:
            title = m_title
        if not desc and m_desc:
            desc = m_desc
        if not tags and m_tags:
            tags = m_tags

    if not title:
        title = os.path.splitext(os.path.basename(args.file))[0]
    if not desc:
        desc = title

    upload_video(
        youtube=youtube,
        video_path=args.file,
        title=title,
        description=desc,
        tags=tags,
        privacy_status=args.privacy,
        category_id=args.category,
        channel_title=target_channel.get('title')
    )

if __name__ == "__main__":
    main()
