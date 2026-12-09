#!/usr/bin/env python3
"""Generate scene images for paper-story projects using Cloudflare Workers AI (FLUX.1-schnell).

Engineered for @PaperBillionsTV 2D layered papercut shadowbox aesthetic with kraft cardboard frame.
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from PIL import Image

DEFAULT_MODEL = "@cf/black-forest-labs/flux-1-schnell"

SHADOWBOX_TEMPLATE = (
    "Centered vertical 9:16 portrait composition. A tall narrow layered papercut shadowbox diorama "
    "mounted on warm brown kraft cardstock. Outer visible border of rough tan kraft cardboard framing a "
    "recessed vertical rectangular paper cutout window. Inside the cutout: {action}. "
    "Receding 3D cut paper layers with crisp physical drop shadows, intricate black ink woodcut hatching and pen "
    "contours on textured paper. Muted atmospheric palette with amber lantern and crimson accents, physical papercraft depth. "
    "No text, no letters, no words, no watermark."
)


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


def resolve_credentials(project_dir: Path) -> tuple[str, str, str]:
    account_id = os.environ.get("CLOUDFLARE_ACCOUNT_ID")
    api_token = os.environ.get("CLOUDFLARE_API_TOKEN")
    model = os.environ.get("CLOUDFLARE_MODEL", DEFAULT_MODEL)

    candidates = [
        project_dir / ".env",
        Path.cwd() / ".env",
        Path(__file__).resolve().parent.parent / ".env",
        Path.home() / "Movies" / "paper-story" / ".env",
    ]

    for c in candidates:
        if account_id and api_token:
            break
        loaded = load_env_file(c)
        account_id = account_id or loaded.get("CLOUDFLARE_ACCOUNT_ID")
        api_token = api_token or loaded.get("CLOUDFLARE_API_TOKEN")
        model = model or loaded.get("CLOUDFLARE_MODEL", DEFAULT_MODEL)

    if not account_id or not api_token:
        raise RuntimeError(
            "Missing Cloudflare credentials! Please set CLOUDFLARE_ACCOUNT_ID and "
            "CLOUDFLARE_API_TOKEN in .env or environment variables."
        )

    return account_id, api_token, model


def parse_prompts_txt(prompts_path: Path) -> dict[int, str]:
    if not prompts_path.is_file():
        return {}
    content = prompts_path.read_text(encoding="utf-8")
    mapping: dict[int, str] = {}
    pattern = re.compile(
        r"===\s*SCENE\s*(\d+)(?:\s*\([^)]*\))?\s*===\s*\n(.*?)(?====\s*SCENE|\Z)",
        re.DOTALL | re.IGNORECASE,
    )
    for match in pattern.finditer(content):
        scene_id = int(match.group(1))
        prompt_text = match.group(2).strip()
        mapping[scene_id] = prompt_text
    return mapping


def call_cloudflare_flux(
    account_id: str,
    api_token: str,
    model: str,
    prompt: str,
    steps: int = 4,
    max_retries: int = 3,
) -> bytes:
    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model}"
    payload = json.dumps({"prompt": prompt, "steps": steps}).encode("utf-8")

    last_err: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            req = urllib.request.Request(
                url,
                data=payload,
                headers={
                    "Authorization": f"Bearer {api_token}",
                    "Content-Type": "application/json",
                    "User-Agent": "paper-story/1.0",
                },
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = resp.read()
                try:
                    data = json.loads(body.decode("utf-8"))
                    if "result" in data and "image" in data["result"]:
                        return base64.b64decode(data["result"]["image"])
                    elif "errors" in data and data["errors"]:
                        raise RuntimeError(f"Cloudflare error: {data['errors']}")
                except (json.JSONDecodeError, UnicodeDecodeError):
                    return body
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="ignore")
            last_err = RuntimeError(f"HTTP {e.code}: {err_body}")
            if e.code in (429, 500, 502, 503, 504):
                sleep_sec = 2**attempt
                print(f"  [Attempt {attempt}/{max_retries}] Retryable error {e.code}, waiting {sleep_sec}s...")
                time.sleep(sleep_sec)
                continue
            raise last_err
        except Exception as e:
            last_err = e
            sleep_sec = 2**attempt
            print(f"  [Attempt {attempt}/{max_retries}] Network error: {e}, waiting {sleep_sec}s...")
            time.sleep(sleep_sec)

    raise RuntimeError(f"Failed after {max_retries} attempts: {last_err}")


def format_shadowbox_prompt(raw_prompt: str) -> str:
    """Ensure the prompt carries the signature tactile papercut cues."""
    p_lower = raw_prompt.lower()
    if "paper-cutout" in p_lower or "papercut" in p_lower or "kraft" in p_lower:
        return raw_prompt
    return SHADOWBOX_TEMPLATE.format(action=raw_prompt)


def process_image_to_916(raw_bytes: bytes, target_w: int = 1080, target_h: int = 1920) -> bytes:
    """Crop square 1024x1024 FLUX output to center 9:16 and upscale to crisp 1080x1920."""
    im = Image.open(io.BytesIO(raw_bytes))
    w, h = im.size
    
    # Target 9:16 width for current height
    crop_w = int(h * (9.0 / 16.0))
    offset_x = (w - crop_w) // 2
    cropped = im.crop((offset_x, 0, offset_x + crop_w, h))
    
    # Upscale to target resolution with high-fidelity Lanczos
    resized = cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    out_buf = io.BytesIO()
    resized.save(out_buf, format="PNG", optimize=True)
    return out_buf.getvalue()


def generate_project_images(
    project_dir: Path,
    force: bool = False,
    override_model: str | None = None,
    steps: int = 4,
) -> int:
    sb_path = project_dir / "storyboard.json"
    if not sb_path.is_file():
        raise FileNotFoundError(f"Missing storyboard.json in {project_dir}")

    account_id, api_token, default_model = resolve_credentials(project_dir)
    model = override_model or default_model

    sb = json.loads(sb_path.read_text(encoding="utf-8"))
    scenes = sb.get("scenes", [])
    if not scenes:
        raise ValueError("storyboard.json contains no scenes")

    prompts_map = parse_prompts_txt(project_dir / "prompts.txt")
    scenes_dir = project_dir / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    generated_count = 0
    total = len(scenes)

    print(f"=== Generating {total} Scene Images via Cloudflare Workers AI ({model}) ===")

    for idx, sc in enumerate(scenes):
        scene_id = int(sc.get("id", idx + 1))
        rel_img = Path(sc.get("image", f"scenes/scene_{scene_id:02d}.png"))
        out_path = rel_img if rel_img.is_absolute() else (project_dir / rel_img)

        if out_path.exists() and out_path.stat().st_size > 1024 and not force:
            print(f"[{idx + 1}/{total}] Scene {scene_id}: Already exists at {out_path.name} (Skipping)")
            continue

        raw_prompt = sc.get("prompt")
        if not raw_prompt and scene_id in prompts_map:
            raw_prompt = prompts_map[scene_id]
        if not raw_prompt:
            raw_prompt = sc.get("narration", f"Scene {scene_id}")

        final_prompt = format_shadowbox_prompt(raw_prompt)

        print(f"[{idx + 1}/{total}] Scene {scene_id}: Generating shadowbox image...", end="", flush=True)
        start_t = time.time()
        raw_bytes = call_cloudflare_flux(account_id, api_token, model, final_prompt, steps=steps)
        processed_png = process_image_to_916(raw_bytes, target_w=1080, target_h=1920)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(processed_png)
        elapsed = time.time() - start_t
        print(f" Done ({elapsed:.2f}s, 1080x1920 -> {out_path.name})")
        generated_count += 1

    print(f"=== Completed! Generated {generated_count} new 1080x1920 shadowbox scene images in {scenes_dir} ===")
    return generated_count


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate scene images for paper-story via Cloudflare Workers AI.")
    parser.add_argument("--project", "-p", required=True, type=Path, help="Path to project directory")
    parser.add_argument("--force", "-f", action="store_true", help="Force regenerate existing images")
    parser.add_argument("--model", type=str, default=None, help="Cloudflare model override")
    parser.add_argument("--steps", type=int, default=4, help="Inference steps for FLUX.1-schnell (default: 4)")
    args = parser.parse_args()

    project_dir = args.project.expanduser().resolve()
    generate_project_images(project_dir, force=args.force, override_model=args.model, steps=args.steps)


if __name__ == "__main__":
    main()
