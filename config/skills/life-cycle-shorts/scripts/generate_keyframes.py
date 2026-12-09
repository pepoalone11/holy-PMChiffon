#!/usr/bin/env python3
"""Generate 4K ultra-realistic macro keyframe images for life-cycle-shorts.

Uses Cloudflare Workers AI (FLUX.1-schnell) to produce hyper-detailed,
National Geographic / BBC Planet Earth style macro photography keyframes
for each stage in an organism's life cycle.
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

NATURE_KEYFRAME_TEMPLATE = (
    "Vertical 9:16 portrait composition. Ultra-realistic 8k cinematic macro photography of {action}. "
    "Rich organic textures, moist dark fertile soil or natural habitat, delicate translucent details, tiny dew and water droplets, "
    "soft natural ray of sunlight piercing through, shallow depth of field with creamy natural bokeh background. "
    "BBC Planet Earth National Geographic documentary aesthetic, shot on 90mm macro lens, 8k resolution, "
    "hyper-detailed, photorealistic, pristine natural lighting. No text, no letters, no watermark, no digital artifacts."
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
        Path.home() / "Movies" / "life-cycle-shorts" / ".env",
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
    headers = {
        "Authorization": f"Bearer {api_token}",
        "Content-Type": "application/json",
        "User-Agent": "life-cycle-shorts/1.0",
    }

    last_err: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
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
                time.sleep(attempt * 2)
                continue
            raise last_err
        except Exception as e:
            last_err = e
            time.sleep(attempt * 2)

    raise RuntimeError(f"Failed to generate image after {max_retries} attempts: {last_err}")


def export_prompts_markdown(project_dir: Path, lifecycle_data: dict) -> Path:
    """Export clean markdown guide with I2V prompts for Kling, Luma, Runway, etc."""
    md_path = project_dir / "prompts.md"
    subject = lifecycle_data.get("subject", "Life Cycle")
    stages = lifecycle_data.get("stages", [])

    lines = [
        f"# Image-to-Video (I2V) Prompts: {subject}",
        "",
        "Use these prompts and keyframes in your preferred AI Video generator (Kling AI, Luma Dream Machine, Runway Gen-3, Hailuo Minimax, or Higgsfield).",
        "",
        "### Workflow Instructions:",
        "1. Open your AI Video tool (e.g. Kling, Luma, Runway).",
        "2. Set mode to **Image-to-Video (I2V)**.",
        "3. Upload the specified **Start Keyframe** image.",
        "4. Copy and paste the **Motion / Growth Prompt**.",
        "5. Generate a **5-second clip** (9:16 vertical ratio).",
        "6. Save the downloaded mp4 into this project's `videos/` folder as indicated below.",
        "7. Run `render_lifecycle.py --project .` to assemble the final seamless loop video with sound!",
        "",
        "---",
        "",
        "| Stage | Time Label | Start Keyframe | Motion Prompt (I2V) | Save Output Clip As |",
        "| :---: | :--- | :--- | :--- | :--- |",
    ]

    for stage in stages:
        sid = stage.get("id", 1)
        time_label = stage.get("time_label", f"Stage {sid}")
        keyframe = stage.get("keyframe", f"keyframes/stage_{sid:02d}.png")
        clip = stage.get("video_clip", f"videos/clip_{sid:02d}.mp4")
        prompt_i2v = stage.get("prompt_i2v", "").replace("|", "\\|")
        lines.append(f"| {sid} | **{time_label}** | `{keyframe}` | {prompt_i2v} | `{clip}` |")

    lines.append("")
    lines.append("---")
    lines.append("### Keyframe Image Generation Prompts (FLUX 1.1 Schnell):")
    lines.append("")
    for stage in stages:
        sid = stage.get("id", 1)
        name = stage.get("stage_name", f"Stage {sid}")
        p_img = stage.get("prompt_keyframe", "")
        lines.append(f"#### Stage {sid}: {name}")
        lines.append(f"- **Keyframe**: `keyframes/stage_{sid:02d}.png`")
        lines.append(f"- **Raw Prompt**: `{p_img}`")
        lines.append("")

    md_path.write_text("\n".join(lines), encoding="utf-8")
    return md_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate life-cycle-shorts keyframes via Cloudflare Workers AI.")
    parser.add_argument("--project", "-p", type=Path, required=True, help="Path to project directory")
    parser.add_argument("--force", "-f", action="store_true", help="Regenerate existing keyframes")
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

    keyframes_dir = project_dir / "keyframes"
    videos_dir = project_dir / "videos"
    keyframes_dir.mkdir(parents=True, exist_ok=True)
    videos_dir.mkdir(parents=True, exist_ok=True)

    account_id, api_token, model = resolve_credentials(project_dir)
    print(f"[+] Loaded Cloudflare AI config. Model: {model}")
    print(f"[+] Total stages to process: {len(stages)}")

    for stage in stages:
        sid = stage.get("id", 1)
        stage_name = stage.get("stage_name", f"Stage {sid}")
        time_label = stage.get("time_label", "")
        out_name = f"stage_{sid:02d}.png"
        out_path = keyframes_dir / out_name

        if out_path.is_file() and not args.force:
            print(f"  [-] Stage {sid:02d} ({time_label}: {stage_name}) already exists. Skipping.")
            continue

        raw_action = stage.get("prompt_keyframe") or stage_name
        full_prompt = NATURE_KEYFRAME_TEMPLATE.format(action=raw_action)

        print(f"  [*] Generating Stage {sid:02d} ({time_label}: {stage_name})...")
        t0 = time.time()
        img_bytes = call_cloudflare_flux(
            account_id=account_id,
            api_token=api_token,
            model=model,
            prompt=full_prompt,
        )

        img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        target_w, target_h = 1080, 1920

        # Center-crop or resize to exact 9:16 (1080x1920)
        curr_w, curr_h = img.size
        target_ratio = target_w / target_h
        curr_ratio = curr_w / curr_h

        if abs(curr_ratio - target_ratio) > 0.01:
            if curr_ratio > target_ratio:
                new_w = int(curr_h * target_ratio)
                left = (curr_w - new_w) // 2
                img = img.crop((left, 0, left + new_w, curr_h))
            else:
                new_h = int(curr_w / target_ratio)
                top = (curr_h - new_h) // 2
                img = img.crop((0, top, curr_w, top + new_h))

        img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        img.save(out_path, format="PNG", quality=95)
        dt = time.time() - t0
        print(f"      Saved {out_path.name} ({dt:.2f}s)")

    md_path = export_prompts_markdown(project_dir, lifecycle_data)
    print(f"\n[✓] All keyframes generated successfully in {keyframes_dir}")
    print(f"[✓] I2V prompt guide exported to: {md_path}")


if __name__ == "__main__":
    main()
