#!/usr/bin/env python3
"""Trigger due scheduled posts in fb-autopost via its configured MCP endpoint."""

from __future__ import annotations

import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

MCP_CONFIG_PATH = Path("~/.gemini/antigravity/mcp_config.json").expanduser()


def load_mcp_url() -> str:
    cfg = json.loads(MCP_CONFIG_PATH.read_text(encoding="utf-8"))
    url = cfg.get("mcpServers", {}).get("fb-autopost", {}).get("serverUrl", "").strip()
    if not url:
        raise RuntimeError("Missing fb-autopost.serverUrl in mcp_config.json")
    return url


def call_mcp(mcp_url: str, tool_name: str, arguments: dict, req_id: int) -> dict:
    payload = {
        "jsonrpc": "2.0",
        "id": req_id,
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": arguments},
    }
    req = urllib.request.Request(
        mcp_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    if "error" in raw:
        raise RuntimeError(f"MCP error: {raw['error']}")
    return json.loads(raw["result"]["content"][0]["text"])


def main() -> None:
    mcp_url = load_mcp_url()
    now = datetime.now(timezone.utc)
    posts = call_mcp(mcp_url, "list_posts", {"status": "scheduled"}, 1).get("posts", [])

    due_posts = []
    for p in posts:
        sched = p.get("scheduledAt")
        if not sched:
            continue
        dt = datetime.fromisoformat(sched.replace("Z", "+00:00"))
        if dt <= now:
            due_posts.append(p)

    print(f"[{now.isoformat()}] Scheduled={len(posts)}, Due={len(due_posts)}")
    for idx, p in enumerate(due_posts, 2):
        res = call_mcp(mcp_url, "publish_post", {"postId": p["id"]}, idx)
        post = res.get("post", {})
        targets = post.get("targets", [])
        fc_statuses = [t.get("firstCommentStatus") for t in targets]
        print(f"Published {p['id']} -> status={post.get('status')} firstComment={fc_statuses}")


if __name__ == "__main__":
    main()
