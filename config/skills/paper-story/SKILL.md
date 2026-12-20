---
name: paper-story
description: Create vertical 9:16 English cartoon storytelling Shorts/Reels in the @PaperBillionsTV 2D paper-cutout style from a user's story. Supports dual generation engines - (1) Meta AI Native Bridge (generates true 8-Act temporal video motion with native Foley audio in ~30s per part with strict session isolation), and (2) Cloudflare Workers AI FLUX Schnell (generates 1080x1920 paper collage still frames with Ken Burns pan/zoom). Produces storyboard, Edge TTS voiceover, animated Shorts captions, final.mp4, and publishes to YouTube Shorts and Facebook Reels via fb-autopost MCP. Trigger on /paper-story, "paper-story", or requests to turn a story into a cartoon narrated short clip, publish to YouTube, or post to Facebook Reels.
---

# Paper Story

Turn a user's raw story (Thai or English) into one 45–60 second vertical `9:16` English cartoon Short in the signature `@PaperBillionsTV` 2D paper-cutout style.

## Defaults and output layout

- **Target format**: `1080x1920` (`9:16`), `30 fps`, ~45–60 seconds, 8 sequential acts/scenes.
- **Visual style**: 2D tactile layered paper-cutout and hand-drawn black-ink sketch collage on warm textured kraft paper background, subtle cut-paper drop shadows, muted documentary palette with amber/crimson/slate accents, zero embedded text or watermarks.
- **Dual Production Engines**:
  1. **Meta AI Video Engine (Default / Recommended)**: Generates true temporal AI video motion clips across sequential acts with native atmospheric Foley audio using macOS `Meta AI.app` native bridge + automated direct CDN extraction under **Strict Session Isolation**.
  2. **Cloudflare FLUX Engine (Alternative / Still Collage)**: Generates static 2D paper-cutout illustrations via Cloudflare Workers AI FLUX Schnell with smooth Ken Burns pan/zoom motion.
- **Voiceover**: Edge TTS `en-US-AndrewNeural` (alternatives: `en-US-BrianNeural`, `en-US-GuyNeural`, `en-US-AvaMultilingualNeural`). Built-in retry logic (3 attempts with exponential backoff) handles temporary network blips.
- **Captions**: Burned-in bold Shorts captions (2–3 word chunks with yellow active-word highlight `#FFE033`, drop shadow, and thick black stroke) plus `captions/subtitles.srt`.
- **Background audio / Foley**:
  - In **Meta AI Engine**: Voiceover is mixed prominently (volume=1.0) with Meta AI's native atmospheric Foley sound design (volume=0.35).
  - In **Cloudflare FLUX Engine**: Automatically picks the first audio file in `~/Movies/paper-story/_bgm/` if present, or uses `--bgm <path>`.
- **Output directory**: `~/Movies/paper-story/<slug>/`
  - `storyboard.json` (Includes scene/act breakdown, durations, prompts, engine type, and chat_title)
  - `metadata.txt` (3 title options, description, hashtags, and Facebook Reels copy)
  - `meta_ai_directive.txt` (When using Meta AI Engine)
  - `meta_ai_session.json` (Stores session isolation mapping and chat title in Meta AI)
  - `meta_clips/act_01.mp4` ... `act_08.mp4` (Raw act clips from Meta AI)
  - `scenes/scene_01.png` ... `scenes/scene_NN.png` (When using FLUX Engine)
  - `audio/act_01.mp3` ... `act_08.mp3`
  - `captions/subtitles.srt`
  - `captions/captions_concat.txt`
  - `final.mp4` (1080x1920, 30 fps, audio mixed)

---

## Phase 1: Storyboard and script draft (stop for approval)

When the user tells a story:

1. Convert the story into a tight 45–60 second English script (**115–140 words across 8 acts/scenes**, ~12–16 words per act):
   - Scene 1 (0–6s): Immediate high-stakes hook.
   - Middle scenes: Clear escalation, concrete details, turning point, and climax.
   - Final scene: Sharp payoff, twist, or haunting folklore conclusion.
   - *Pre-flight Timing Check*: Verify that each act's narration speech fits within its slot duration, leaving 0.4s–1.0s breath pause between acts.
2. Define a **Global Art Bible** and **Character/Prop Anchor** so every scene shares the same paper texture, ink line weight, and character look.
3. For EVERY scene, craft a rich **Visual Prompt** strictly adhering to this mandatory formula:

```text
2D tactile paper-cutout and hand-drawn black ink sketch collage on warm textured kraft paper background, subtle cut-paper drop shadows, muted documentary palette with [crimson / warm amber lantern / slate blue / gold] accents. [Specific physical scene action, character pose, environment, and physical papercraft details]. Minimalist composition, clean silhouette, vertical 9:16 composition, photorealistic paper texture, no text, no words, no watermarks.
```
> [!IMPORTANT]
> The Visual Prompt MUST explicitly describe tangible physical objects, silhouettes, lighting, and layered paper planes. NEVER just repeat or summarize the narration sentence!

4. Present the draft clearly to the user:
   - **Title options (3)** in `@PaperBillionsTV` style (curiosity gap, high-stakes narrative) plus short description and hashtags.
   - **Project folder**: `~/Movies/paper-story/<slug>/`
   - **Narrator voice**: `en-US-AndrewNeural` (note rate or voice if customized).
   - **Full English script**.
   - **Scene table (8 scenes)** with columns: `Scene`, `Narration`, `Visual Prompt (2D Paper-Cutout)`, `Duration`, `Motion`.
   - **Engine choice**:
     - Option 1 (Default): Meta AI Video Engine (True video motion + native Foley audio).
     - Option 2: Cloudflare FLUX Engine (Static paper collage + Ken Burns zoompan).
5. **Stop and ask the user to confirm or request edits.** Do not generate video, images, or audio until the user approves.

---

## Phase 2: Production and video assembly

After the user approves the storyboard and script:

---

### Path A: Meta AI Video Generation Pipeline (Default / True Video Motion)

When using Meta AI Engine:

#### Step 1: Save Storyboard & Master Goal Directive
Create project directory and write `storyboard.json`, `metadata.txt`, and `meta_ai_directive.txt`:

```sh
mkdir -p ~/Movies/paper-story/<slug>/meta_clips ~/Movies/paper-story/<slug>/audio ~/Movies/paper-story/<slug>/captions
```

Write `meta_ai_directive.txt` structured as:
```text
[GOAL DIRECTIVE: VERTICAL 9:16 CINEMATIC STORYTELLING VIDEO - <TITLE>]

Act as an elite dark folklore storyteller and cinematic AI video director.
Your goal is to produce an atmospheric, haunting, vertical 9:16 narrative storytelling video about: <STORY_NAME>.

Follow these strict production rules:
1. FORMAT: Vertical 9:16 (1080x1920 or 720x1280), 24-30 fps, total duration ~50-58 seconds.
2. VISUAL AESTHETIC: 2D tactile layered paper-cutout and hand-drawn dark ink sketch collage on warm textured kraft paper, subtle cut-paper drop shadows, muted documentary palette with charcoal black, slate blue, warm amber lantern glow, and stark crimson accents. Pure visual storytelling—NO on-screen text, NO captions, NO subtitles, NO watermarks.
3. SOUND DESIGN / AUDIO: Rich atmospheric Foley and somber ambient score—distant cavern rumbles, creaking mine timbers, dripping water, solemn heavy boots thumping onto a wooden table, sobbing wind, and a chilling dark suspenseful undertone.
4. SCENE-BY-SCENE NARRATIVE TIMELINE:
- Act 1 (0:00-0:06 | 6s): <ACT_1_DESCRIPTION>
- Act 2 (0:06-0:13 | 7s): <ACT_2_DESCRIPTION>
...
- Act 8 (0:51-0:58 | 7s): <ACT_8_DESCRIPTION>

Please generate this complete atmospheric vertical 9:16 cinematic video sequence.
```

#### Step 2: Inject Directive into Meta AI.app (Strict Session Isolation)
> [!CRITICAL]
> **Strict Session Isolation Rule**: To prevent video clips and CDN URLs from different stories from getting mixed together, `meta_ai_bridge.py` automatically opens a fresh `New chat` session for each new story (`--new-chat` enabled by default), and extracts video URLs *strictly* from that active chat's message area (`Scroll Area 3`).
> - **Start New Isolated Story**:
>   ```sh
>   /Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
>     /Users/teerawat/.gemini/config/skills/paper-story/scripts/meta_ai_bridge.py \
>     --send-file ~/Movies/paper-story/<slug>/meta_ai_directive.txt \
>     --project ~/Movies/paper-story/<slug>
>   ```
> - **Continue / Follow-up within Existing Story Chat**:
>   ```sh
>   /Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
>     /Users/teerawat/.gemini/config/skills/paper-story/scripts/meta_ai_bridge.py \
>     --send "Yes, please generate Part 2 continuing with Act 3 and Act 4..." \
>     --continue-chat --chat "<chat_title_or_keyword>"
>   ```
> - **List All Story Sessions in Meta AI**:
>   ```sh
>   /Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
>     /Users/teerawat/.gemini/config/skills/paper-story/scripts/meta_ai_bridge.py \
>     --list-chats
>   ```
> - **Extract URLs for a Specific Story Only**:
>   ```sh
>   /Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
>     /Users/teerawat/.gemini/config/skills/paper-story/scripts/meta_ai_bridge.py \
>     --get-urls --chat "<chat_title_or_keyword>"
>   ```

#### Step 3: Multi-Part Generation & Clip Preparation
Because Meta AI renders in 10-second passes:
1. Submit Part 1 (Directive covers Acts 1–2).
2. Follow-up for Part 2 (Acts 3–4), Part 3 (Acts 5–6), and Part 4 (Acts 7–8).
3. Download the 4 raw 10-second clips (`raw_part1.mp4` ... `raw_part4.mp4`) and split/scale each into two act clips in `meta_clips/act_01.mp4` through `act_08.mp4` using ffmpeg `trim`/`atrim` + `setpts`/`atempo` (e.g., slowing 5s to 6.0s uses `trim=start=0:end=5,setpts=1.2*(PTS-STARTPTS)` and `atrim=start=0:end=5,asetpts=PTS-STARTPTS,atempo=0.833333`; slowing 5s to 6.5s uses `1.3*(PTS-STARTPTS)` and `atempo=0.769231`). Avoid placing `-t 5` after `-i`, which truncates slowed output at 5s.

#### Step 4: Automated Assembly (`render_meta_story.py`)
Run the all-in-one assembly pipeline (pass `--rate` matching `storyboard.json`, e.g., `--rate "+10%"`):

```sh
/Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
  /Users/teerawat/.gemini/config/skills/paper-story/scripts/render_meta_story.py \
  --project ~/Movies/paper-story/<slug> \
  --rate "+10%"
```

**What `render_meta_story.py` does automatically:**
1. Checks for all 8 Act video clips; if missing, inspects Meta AI.app active session, extracts direct CDN URLs (`scontent.xx.fbcdn.net`), and downloads them into `meta_clips/act_01.mp4` ... `act_08.mp4`.
2. Trims each Act clip to its exact storyboard duration and concatenates into `meta_ai_assembled.mp4`.
3. Synthesizes Edge TTS (`en-US-AndrewNeural`) for each Act with word-boundary timestamps shifted by Act start offsets.
4. Groups words into 2–3 word chunks and generates animated transparent PNG caption cards (with active-word yellow highlight `#FFE033`, drop shadow, and thick black outline) plus `captions/subtitles.srt`.
5. Mixes voiceover audio (volume=1.0) with Meta AI's native Foley audio (volume=0.35) into 48kHz stereo AAC.
6. Upscales video to crisp `1080x1920` (30 fps), burns the animated caption band at `y=1220`, and exports `final.mp4`.

---

### Path B: Cloudflare FLUX Engine (Alternative / Still Paper Collage)

When using Cloudflare FLUX Engine:

#### Step 1: Automated Image Generation (Cloudflare Workers AI FLUX)
```sh
/Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
  /Users/teerawat/.gemini/config/skills/paper-story/scripts/generate_images.py \
  --project ~/Movies/paper-story/<slug>
```
- Reads credentials from `~/.gemini/config/skills/paper-story/.env`.
- Auto-crops and upscales to `1080x1920` PNGs in `scenes/scene_01.png` ... `scene_NN.png`.

#### Step 2: Render Video with Ken Burns Motion
```sh
/Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
  /Users/teerawat/.gemini/config/skills/paper-story/scripts/render_story.py \
  --project ~/Movies/paper-story/<slug>
```
- Synthesizes Edge TTS, generates Ken Burns pan/zoom, overlays captions, and renders `final.mp4`.

---

### Step 5: Verification & Final Report

Verify that `~/Movies/paper-story/<slug>/final.mp4` exists, probe its streams (`1080x1920`, `30 fps`, audio present), and report to the user:
- Path to `final.mp4`
- Metadata path (`metadata.txt`)
- Subtitle file (`captions/subtitles.srt`)
- Duration and scene count

---

## Phase 3: Automated YouTube Shorts & Facebook Reels Publishing (`fb-autopost` MCP)

Once the video is rendered, upload `final.mp4` once and publish/draft to YouTube Shorts and/or Facebook Reels using the **`fb-autopost` MCP server** (`call_mcp_tool`, `ServerName="fb-autopost"`).

### Step 1: Craft High-Hook Title & Description Options
Before uploading, propose 2–3 hook-driven title and description options tailored for YouTube Shorts algorithms:
- **Curiosity Gap / High Stakes**: E.g. *"Her Ghost Refused to Pass On Until the Monk Opened Her Secret Drawer #Shorts"*
- **Formatted Description**: Gripping opening lines, story summary, community engagement question ("Drop a 🕯️...", "Would you have stayed silent? 👇"), and relevant trending hashtags.
- Ask user for approval of chosen Title, Description, target channel(s)/page(s), and action (`draft`, `schedule`, or `publish_now`) + YouTube privacy status (`public`, `unlisted`, or `private`).

### Step 2: Check Connected Channels & Pages (`list_channels`)
> [!IMPORTANT]
> `fb-autopost:list_channels` returns both Facebook Pages (`platform == "facebook"`) and YouTube Channels (`platform == "youtube"`). When multiple channels or pages exist, **NEVER guess** the destination. Display the available `id`, `pageId`, and `pageName` and ask the user which destination(s) to post or draft to.

```python
call_mcp_tool(ServerName="fb-autopost", ToolName="list_channels", Arguments={})
```

### Step 3: Upload Local `final.mp4` Once (`create_upload_url`)
1. Get the local file size in bytes:
   ```sh
   stat -f%z ~/Movies/paper-story/<slug>/final.mp4
   ```
2. Request a signed Supabase Storage upload URL:
   ```python
   call_mcp_tool(
       ServerName="fb-autopost",
       ToolName="create_upload_url",
       Arguments={"mimeType": "video/mp4", "size": <bytes>}
   )
   ```
   This returns `signedUrl` and `publicUrl`.
3. Upload `final.mp4` via `PUT`:
   ```sh
   curl -s -X PUT "<signedUrl>" \
     -H "Content-Type: video/mp4" \
     --data-binary @"~/Movies/paper-story/<slug>/final.mp4"
   ```

### Step 4: Create Draft (Default) or Publish / Schedule (`create_post`)
Default to `action="draft"` unless the user explicitly asks to publish immediately (`action="publish_now"`) or schedule (`action="schedule"` with `scheduledAt` in ISO 8601 `+07:00`).

- **YouTube Shorts**:
  ```python
  call_mcp_tool(
      ServerName="fb-autopost",
      ToolName="create_post",
      Arguments={
          "postType": "reel",
          "mediaUrls": ["<publicUrl>"],
          "targetPageIds": ["<youtube_channel_id>"],
          "youtubeTitle": "<chosen_title_max_100_chars>",
          "youtubePrivacy": "public",  # "public" | "unlisted" | "private"
          "caption": "<description_and_hashtags>",
          "action": "draft",  # or "publish_now" / "schedule"
          # "scheduledAt": "2026-11-27T19:00:00+07:00",
      }
  )
  ```
- **Facebook Reels**: Read `~/Movies/paper-story/<slug>/metadata.txt` and extract `Facebook Reels` -> `Caption (Copy & Paste)` as `caption` (fall back to title + description + `#Reels #ReelsFB` if absent):
  ```python
  call_mcp_tool(
      ServerName="fb-autopost",
      ToolName="create_post",
      Arguments={
          "postType": "reel",
          "mediaUrls": ["<publicUrl>"],
          "targetPageIds": ["<facebook_page_id>"],
          "caption": "<caption_text>",
          # "firstComment": "<optional_first_comment>",
          "action": "draft",  # or "publish_now" / "schedule"
          # "scheduledAt": "2026-11-27T19:00:00+07:00",
      }
  )
  ```
  *(Use `fb-autopost:update_post` to edit, `fb-autopost:publish_post` to publish an existing draft, `fb-autopost:list_posts` to inspect queue/published/failed posts, `fb-autopost:retry_comment` to retry a failed first comment, or `fb-autopost:delete_post` to remove a post.)*
- **Record Upload Result**: Append the `fb-autopost` Post IDs and status for YouTube Shorts and Facebook Reels to `~/Movies/paper-story/<slug>/metadata.txt`.

### Legacy Fallbacks (Only if `fb-autopost` MCP is unavailable or channel is not connected)
- **YouTube Data API v3 (`upload_youtube.py`)**:
  ```sh
  /Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
    /Users/teerawat/.gemini/config/skills/paper-story/scripts/upload_youtube.py \
    --project ~/Movies/paper-story/<slug> \
    --channel <1 หรือ 2 หรือ "channel_name"> \
    --privacy public
  ```
- **Direct Meta Graph API (`upload_facebook.py`)**:
  ```sh
  /Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
    /Users/teerawat/.gemini/config/skills/paper-story/scripts/upload_facebook.py \
    --project ~/Movies/paper-story/<slug> \
    --page <page_name_or_id>
  ```
