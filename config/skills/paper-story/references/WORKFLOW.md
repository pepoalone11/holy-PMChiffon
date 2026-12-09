# Paper Story Production Workflow & Architecture

A complete guide for automated 9:16 vertical 2D paper-cutout cartoon Shorts/Reels creation in the `@PaperBillionsTV` style.

---

## 1. Pipeline Overview

```
[User Story (TH/EN)]
        │
        ▼
[Phase 1: Storyboard & Script Drafting]
  ├─ 115–150 words English script (8–12 scenes)
  ├─ 3 high-stakes title options + metadata
  ├─ Global Art Bible & Character Anchor definition
  └─ Stop for User Approval
        │ (Approved)
        ▼
[Phase 2: Automated Asset Generation & Assembly]
  ├─ Initialize ~/Movies/paper-story/<slug>/
  ├─ Dual-Engine Image Generation:
  │    ├─ Primary: Antigravity `image-generator` subagents
  │    └─ Fallback: `higgsfield` MCP (nano_banana_2_1) on 429 quota exhaustion
  ├─ Edge TTS with automatic 3x retry & word-timing extraction
  ├─ Ken Burns motion clips generation (zoompan in ffmpeg)
  ├─ Word-highlight Shorts caption rendering (Pillow + srt)
  ├─ Optional BGM mixing (~/Movies/paper-story/_bgm/)
  └─ Final video assembly (1080x1920, 30fps H.264/AAC MP4)
```

---

## 2. Global Art Bible & Style Guidelines

Every visual scene must adhere to these exact constraints to maintain continuity:

- **Format**: Vertical `9:16` aspect ratio (minimum `768x1376`, rendered up to `1080x1920`).
- **Texture**: Layered 2D torn-paper and cut-paper collage on warm textured kraft paper background with realistic paper edges and subtle drop shadows.
- **Linework**: Expressive black-ink sketch lines for characters and architectural details.
- **Palette**: Muted documentary tones (charcoal ink, kraft brown, slate blue, frost white) with restrained vibrant accents (crimson, amber lantern light, subtle gold).
- **Hard Constraints**: Absolutely **NO text, NO letters, NO numbers, NO watermarks, NO UI elements** embedded in the image.

---

## 3. Dual-Engine Image Generation Workflow

To prevent pipeline delays when generating 8–12 high-resolution scenes per short:

### Engine A: Antigravity Native `image-generator` Subagent
- **Use Case**: Default generation engine.
- **Mechanism**: Calls `invoke_subagent(TypeName="image-generator", Role="Scene N Artist", Prompt="...")`.
- **Reference**: Generate `scene_01.png` first; subsequent scenes reference `scene_01.png` for character and style consistency.
- **Quota Limit**: If the model (`gemini-3.1-flash-image`) responds with `429 RESOURCE_EXHAUSTED` / `QUOTA_EXHAUSTED`, do not halt or wait for hours. Immediately activate Engine B.

### Engine B: `higgsfield` MCP Fallback
- **Use Case**: Automatic fallback when Engine A hits quota limits.
- **Selected Model**: `nano_banana_2_1` (Google, 1.5 credits/image, supports up to 14 reference images).
- **Execution Steps**:
  1. **Upload Reference Anchors**:
     ```python
     # Call media_upload
     media = call_mcp_tool("higgsfield", "media_upload", {
         "files": [
             {"filename": "scene_01.png", "content_type": "image/png"},
             {"filename": "scene_05.png", "content_type": "image/png"}
         ]
     })
     # Run curl -X PUT --data-binary to presigned URLs
     # Confirm upload
     call_mcp_tool("higgsfield", "media_confirm", {"media_ids": [...], "type": "image"})
     ```
  2. **Batch Generation**:
     ```python
     call_mcp_tool("higgsfield", "generate_image_batch", {
         "context": "Generate remaining scenes matching reference style",
         "requests": [
             {
                 "index": 6,
                 "params": {
                     "model": "nano_banana_2_1",
                     "aspect_ratio": "9:16",
                     "resolution": "1k",
                     "prompt": "<Scene Prompt>",
                     "medias": [
                         {"role": "image_references", "value": "<ref_media_id_1>"},
                         {"role": "image_references", "value": "<ref_media_id_2>"}
                     ]
                 }
             }
         ]
     })
     ```
  3. **Poll & Download**:
     - Poll status using `jobs_wait(jobs=[...], timeout_seconds=15)`.
     - Download completed images via `curl -sSL "<result_url>" -o scenes/scene_NN.png`.
     - Validate dimensions using `sips -g pixelWidth -g pixelHeight`.
     - Display batch results using `show_generation_by_ids`.

---

## 4. Audio, Captions, and Video Assembly

Managed by `/Users/teerawat/.gemini/config/skills/paper-story/scripts/render_story.py`.

### Robust TTS Synthesis
- Uses `edge-tts` with voices such as `en-US-AndrewNeural` or `en-US-BrianNeural`.
- **Automatic Retry**: `_synthesize_tts_async` wraps streaming in a 3-attempt loop with exponential backoff (`asyncio.sleep(1.5 * attempt)`) to handle transient `edge_tts.exceptions.NoAudioReceived` or network drops seamlessly.
- **Timing Extraction**: Accurately extracts millisecond offsets from `WordBoundary` events (fallback to proportional splitting on `SentenceBoundary`).

### Motion Filters (Ken Burns Effect)
- Smooth camera movement calculated per scene duration:
  - `zoom_in`: subtle zoom into subject.
  - `zoom_out`: revealing wide shot.
  - `pan_left` / `pan_right`: horizontal scanning.
  - `pan_up`: dramatic upward reveal.

### Animated Shorts Captions
- Rendered in bold 2–3 word chunks centered horizontally in the lower third band.
- Active spoken word highlighted in bright yellow (`#FFE600`) with a black stroke for maximum contrast.
- Generates clean SRT file at `captions/subtitles.srt` alongside burned-in video captions.

### Background Music (BGM)
- Drop royalty-free tracks into `~/Movies/paper-story/_bgm/`.
- If present, `render_story.py` automatically loops, ducks, and mixes the track at volume `0.12` under the voiceover.

---

## 5. Execution Command

```sh
/Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
  /Users/teerawat/.gemini/config/skills/paper-story/scripts/render_story.py \
  --project ~/Movies/paper-story/<slug>
```

### Verification Checklist
- [ ] `final.mp4` exists with video stream `1080x1920`, `30 fps`, H.264.
- [ ] Audio stream exists with 48kHz stereo AAC.
- [ ] `metadata.txt` contains 3 title options, description, and relevant hashtags.
- [ ] `captions/subtitles.srt` is populated.
- [ ] Duration is between 45 and 60 seconds.
