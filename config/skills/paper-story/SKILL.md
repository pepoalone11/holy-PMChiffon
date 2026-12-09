---
name: paper-story
description: Create vertical 9:16 English cartoon storytelling Shorts/Reels in the @PaperBillionsTV 2D paper-cutout style from a user's story. Supports dual generation engines - (1) Meta AI Native Bridge (generates true 8-Act temporal video motion with native Foley audio in ~30s per part with strict session isolation), and (2) Cloudflare Workers AI FLUX Schnell (generates 1080x1920 paper collage still frames with Ken Burns pan/zoom). Produces storyboard, Edge TTS voiceover, animated Shorts captions, final.mp4, and publishes to YouTube Shorts (Pagepilot MCP or API) and Facebook Reels (Pagepilot MCP). Trigger on /paper-story, "paper-story", or requests to turn a story into a cartoon narrated short clip, publish to YouTube, or post to Facebook Reels.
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

## Phase 3: Automated YouTube Shorts Publishing (Pagepilot MCP or YouTube Data API v3)

Once the video is rendered, publish to YouTube Shorts via **Pagepilot MCP** (for unified queue/draft/scheduling alongside Facebook) or **`upload_youtube.py`** (when needing explicit `--privacy` control such as `unlisted`/`private` or YouTube API tags).

### Step 1: Craft High-Hook Title & Description Options
Before uploading, propose 2–3 hook-driven title and description options tailored for YouTube Shorts algorithms:
- **Curiosity Gap / High Stakes**: E.g. *"Her Ghost Refused to Pass On Until the Monk Opened Her Secret Drawer #Shorts"*
- **Formatted Description**: Gripping opening lines, story summary, community engagement question ("Drop a 🕯️...", "Would you have stayed silent? 👇"), and relevant trending hashtags.
- Ask user for approval of chosen Title, Description, Publishing method (Pagepilot MCP vs `upload_youtube.py`), and Privacy status (`public`, `unlisted`, or `private` if using `upload_youtube.py`).

### Step 2: Channel Selection (Multi-Channel Support)
> [!IMPORTANT]
> When multiple YouTube channels are connected (in Pagepilot `list_channels` or `channels.json`), you **MUST NOT guess** the destination channel. Always display the available channels (`id` and `name`) and ask the user which channel they wish to post to.

#### Option A: Publish via Pagepilot MCP
1. Call `list_channels` and filter for `platform == "youtube"` to get the target `channel_id`.
2. Upload `final.mp4` using `create_upload(kind="reel", filename="final.mp4")`, run the returned `curl` command, and poll `media_status` until `"ready"`.
3. Call `create_drafts` (default for review) or `publish` (only when asked to post/schedule now) with `kind="reel"` and `message` formatted with the **Title on line 1** (including `#Shorts`) followed by `\n` and **Description + Hashtags**:
   ```python
   call_mcp_tool(
       ServerName="pagepilot",
       ToolName="create_drafts",  # or "publish" when explicitly asked to post/schedule
       Arguments={
           "drafts": [
               {
                   "channel_id": <youtube_channel_id>,
                   "kind": "reel",
                   "media_id": "<media_id>",
                   "message": "<chosen_title>\n<description_and_hashtags>",
               }
           ]
       }
   )
   ```
4. Record the Pagepilot Post ID and `externalId` (YouTube Video ID -> `https://www.youtube.com/shorts/<externalId>`) in `~/Movies/paper-story/<slug>/metadata.txt`.

#### Option B: Upload via YouTube Data API v3 (`upload_youtube.py`)
Check registered channels:
```sh
/Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
  /Users/teerawat/.gemini/config/skills/paper-story/scripts/upload_youtube.py \
  --list-channels
```

Connect a new channel:
```sh
/Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
  /Users/teerawat/.gemini/config/skills/paper-story/scripts/upload_youtube.py \
  --add-channel
```

Run the automated upload script specifying the project directory and target channel:

```sh
/Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
  /Users/teerawat/.gemini/config/skills/paper-story/scripts/upload_youtube.py \
  --project ~/Movies/paper-story/<slug> \
  --channel <1 หรือ 2 หรือ "channel_name"> \
  --privacy public
```

---

## Phase 4: Automated Facebook Reels Publishing (Pagepilot MCP)

Publish, schedule, or queue the rendered `final.mp4` to Facebook Reels using the `pagepilot` MCP server (`call_mcp_tool`, `ServerName="pagepilot"`).

> [!IMPORTANT]
> **Multi-Page Selection**: `list_channels` returns both Facebook Pages (`platform == "facebook"`) and YouTube channels (`platform == "youtube"`). Filter for `platform == "facebook"`, and when multiple Facebook Pages are returned, **NEVER guess** the destination page. Display the available pages (`id` and `name`) and ask the user which page to post or draft to.

### Step 1: Check Connected Facebook Pages
Call `list_channels` first and filter for `platform == "facebook"` to verify available Facebook Pages and obtain their `channel_id`:
```python
call_mcp_tool(ServerName="pagepilot", ToolName="list_channels", Arguments={})
```

### Step 2: Upload Local `final.mp4`
1. Request an upload slot for a Reel (links last 2 hours):
   ```python
   call_mcp_tool(
       ServerName="pagepilot",
       ToolName="create_upload",
       Arguments={"kind": "reel", "filename": "final.mp4"}
   )
   ```
   This returns `media_id`, an `upload_page` link, and a `curl` command.
2. Run the returned `curl` command via `run_command`, replacing `FILE` with `~/Movies/paper-story/<slug>/final.mp4`.
3. Poll `media_status` until `status` is `"ready"`:
   ```python
   call_mcp_tool(
       ServerName="pagepilot",
       ToolName="media_status",
       Arguments={"media_id": "<media_id>"}
   )
   ```
   *(If the video is already hosted at a public `http(s)` or Google Drive / Dropbox / OneDrive share link, you can either pass `media_url` directly or import it first via `import_media` with `{"kind": "reel", "url": "<public_url>"}`.)*

### Step 3: Create Draft (Default) or Publish / Schedule
Read `~/Movies/paper-story/<slug>/metadata.txt` and extract the `Facebook Reels` -> `Caption (Copy & Paste)` block as `message` (fall back to title + description + `#Reels #ReelsFB` if absent).

- **Preferred (Draft for Review in Pagepilot Queue)** — use `create_drafts` unless the user explicitly asks to publish immediately or schedule directly:
  ```python
  call_mcp_tool(
      ServerName="pagepilot",
      ToolName="create_drafts",
      Arguments={
          "drafts": [
              {
                  "channel_id": <channel_id>,
                  "kind": "reel",
                  "media_id": "<media_id>",
                  "message": "<caption_text>",
                  # Optional ISO 8601 (+07:00, Asia/Bangkok), 10 min to 30 days ahead:
                  # "planned_at": "2026-11-27T19:00:00+07:00"
              }
          ]
      }
  )
  ```
  *(Use `update_draft` to edit before sending, `send_draft` to send a draft, `list_posts` to inspect queue/published/failed posts, or `delete_post` to remove a post.)*
- **Direct Publish / Schedule** — call `publish` **only** when the user explicitly requests posting/scheduling now:
  ```python
  call_mcp_tool(
      ServerName="pagepilot",
      ToolName="publish",
      Arguments={
          "channel_ids": [<channel_id>],
          "kind": "reel",
          "media_id": "<media_id>",
          "message": "<caption_text>",
          # Optional ISO 8601 (+07:00, Asia/Bangkok), 10 min to 30 days ahead:
          # "scheduled_at": "2026-11-27T19:00:00+07:00"
      }
  )
  ```
- **Record Upload Result**: Append the YouTube Shorts URL/Video ID and Pagepilot Post ID/`externalId` to `~/Movies/paper-story/<slug>/metadata.txt`.

### Alternative: Direct Meta Graph API Script (Legacy Fallback)
If `pagepilot` MCP is unavailable and you have configured `facebook_pages.json` or `.env` (`FB_PAGE_ID` & `FB_PAGE_ACCESS_TOKEN`), you can fall back to `upload_facebook.py`:
```sh
/Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
  /Users/teerawat/.gemini/config/skills/paper-story/scripts/upload_facebook.py \
  --list-pages
/Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
  /Users/teerawat/.gemini/config/skills/paper-story/scripts/upload_facebook.py \
  --project ~/Movies/paper-story/<slug> \
  --page <page_name_or_id>
```
