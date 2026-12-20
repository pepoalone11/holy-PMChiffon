---
name: stickman-equal-shorts
description: Create viral ~20–26s vertical 9:16 2D Stickman comedy Shorts/Reels comparing Full Accessory (left) vs Bare-Hand Trick / Normal Accessory (right) with an Equal Result punchline. Uses a Storyboard-first gate, 3-shot Meta AI app execution via native macOS bridge, 1fps frame inspection & clean trimming, FFmpeg multi-shot stitching, FFprobe validation, English captions (with Thai translation), and publishing to YouTube Shorts and Facebook Reels (via fb-autopost MCP). Trigger on /stickman-equal-shorts, stickman-equal-shorts, or requests to make a stickman comparison/trick short.
---

# Stickman Equal Shorts (Accessory vs. Bare-Hand Trick)

Create viral **20–26 second** vertical `9:16` 2D Stickman comedy Shorts & Reels built around one high-retention twist:

> **Left (Full Overkill Accessory) vs. Right (Bare-Hand Trick / Normal Item) → Equal Result.**

Instead of stuffing everything into a single rushed 10-second AI clip (which causes skipped actions, split-screen panels, and vanishing props), episodes use a **Storyboard-first, 3-Shot Cut Architecture** (`Wide → Solo Medium Trick → Wide`), generated sequentially in `Meta AI.app`, trimmed to glitch-free cut points via `1 fps` frame checks, and stitched cleanly with `ffmpeg`.

---

## 📐 Locked Series Specifications

- **Format**: `720x1280` or `1080x1920` (`9:16` Vertical), `24 fps`, **~20–26 seconds** (`3` stitched shots, strictly `< 60s` for Shorts/Reels).
- **Visual Style**: Clean 2D Stickman cartoon animation—large round white heads with expressive meme-style faces, thin black stick limbs, solid-colored hoodies, vibrant flat-illustrated everyday backgrounds.
- **3-Shot Camera Architecture** *(solves Meta AI's 10s limit and action-skipping)*:
  - **Shot 1 (Wide Static — Problem & Overkill Gear)**: Both characters separated behind a table/counter. First `0–4s` MUST visually establish the **problem** so a cold viewer understands the goal immediately without text; `4–10s` shows Left equipping absurd gear while Right waits calmly.
  - **Shot 2 (Solo Medium on Right ONLY — The Trick)**: Only Right appears in frame. Removing Left and all gadgets guarantees Meta AI animates the **bare-hand trick + immediate result** cleanly without skipping it.
  - **Shot 3 (Wide Static — Equal Result Payoff)**: Left finishes exhausted with his gear; both hold/display the **exact same final result** side-by-side. Right chills/enjoys it; Left stares in deadpan disbelief.
- **Recurring Character Pair** *(locked across every shot for instant recognition)*:
  - **Left — Full Accessory Guy**: Orange hoodie, rectangular black glasses (keep glasses visible in Shot 1 & Shot 3; tools stay below chin/chest so they never block his face).
  - **Right — Bare-Hand Trick Guy**: Purple hoodie, no glasses, **100% bare hands** (no gloves, no gadgets) when doing a life-hack trick—or 1 basic everyday item in Type B disasters.
- **Anti-Glitch Prompt Guardrails**:
  - Explicitly forbid `camera cuts, split screen, top-and-bottom panels, comic strip grid` inside every shot.
  - Keep a wide arm's-length gap between Left and Right so arms never cross or merge.
  - Repeat identical setting details verbatim across all 3 shot prompts (same wall color, table, blank unbranded props).
- **Overlays & Sound Policy**:
  - **ZERO on-screen text, labels, numbers, logos, or watermarks** (even on bottles/jars/newspapers).
  - **100% cartoon SFX & comic Foley only**—strictly NO voiceover, NO speech, NO narration.
- **Metadata Language**: **English** viral title/caption/hashtags for global reach, paired with **Thai translation** for the user.

---

## 🎭 Episode Archetypes & Idea Bank

### Archetypes
- **Type A — Accessory vs. Bare-Hand Trick (Recommended Default)**: Both fail a clear everyday task at `0–3s` → Left deploys an absurd motorized/over-engineered setup → Right solves it in Shot 2 using a clever **bare-hand trick** → Shot 3 ends with identical results.
- **Type B — Mutual Disaster (Equal Fail)**: Left wears extreme protective gear while Right uses 1 cheap item → one simple visible hazard wrecks both equally → both stand separated with all gear still visibly ruined on-screen.

### Proven Idea Bank (Pick or Adapt)
1. **Stuck Ketchup Bottle** *(Type A — Trick)*: Both shake upside-down glass bottles over fries with zero drops. Left straps his bottle into a motorized shaker-drill; Right tilts the bottle 45° and taps the neck twice with his bare palm (`Shot 2`), pouring smoothly. Both end with identical ketchup-topped fries.
2. **Tight Jam Jar** *(Type A — Trick)*: Both strain twisting a sealed jar lid. Left uses rubber grip gloves + giant pipe wrench; Right flips/taps the jar with bare hands (`Shot 2`) and spins the lid off with two fingers. Both hold identical open jars with 2 lids on the table.
3. **Stubborn Snack Bag** *(Type A — Trick)*: Both pull a sealed chip bag seam and fail. Left puts on safety goggles and giant shears; Right pinches front & back center (`Shot 2`) to pop it open in 1 second. Both munch identical open chip bags.
4. **Rainy Walk** *(Type B — Visible Cause & Effect)*: Left wears yellow poncho, rain boots, and black umbrella; Right holds a blank folded newspaper. A car visibly speeds past behind them through a puddle (`Shot 2`), flipping Left's umbrella inside-out (poncho/boots/broken umbrella remain visible) and drenching both equally.
5. **Untying a Tight Plastic Bag Knot** *(Type A — Trick)*: Left attacks a knotted bag with utility knife and scissors; Right twists the loose tail tight and pushes it back through the knot (`Shot 2`). Both hold open bags with food inside.

---

## ⚡ Step-by-Step Autonomous Production Pipeline

### Step 1: Storyboard Gate (Mandatory Before Generating)
1. Confirm the episode topic and archetype (`A` Trick default or `B` Disaster).
2. Present a **3-Shot Storyboard Table** (`Shot`, `Time`, `Framing`, `Visual & Action`, `SFX`, `Cold-Viewer Purpose`) to the user and get approval before calling Meta AI.
   - Verify a **cold viewer** with zero context can identify the **problem** within the first `2–3s` of Shot 1.
3. If the user plans to publish to YouTube Shorts or Facebook Reels, check connected channels first via `fb-autopost:list_channels` (`{}`) (never guess when multiple pages/channels exist).

---

### Step 2: Create Episode Workspace & Shot Prompts
Create `~/Movies/stickman-equal-shorts/<slug>/` and `clips/`:
```sh
mkdir -p ~/Movies/stickman-equal-shorts/<slug>/clips
```

Save:
1. `episode.json` — slug, title, archetype, characters, and 3-shot plan (`duration_target_seconds`: `~20–26`).
2. `shot_01_prompt.txt`, `shot_02_prompt.txt`, `shot_03_prompt.txt` — self-contained 10s directives sharing identical setting/character anchors.
3. `metadata.txt` — formatted so `upload_youtube.py --metadata` parses `Chosen Title:`, `Description:`, and `Hashtags:` cleanly without bleeding Facebook/Thai notes into YouTube:

```text
Chosen Title:
<Short Punchy English Title (<= 70 chars)> #Shorts

Description:
<1-2 line English comedy hook matching the episode>

#Shorts #Stickman #StickmanComedy #LifeHack #FunnyAnimation

Hashtags:
Shorts, Stickman, StickmanComedy, LifeHack, Relatable, FunnyAnimation, ComedyReels

---
Facebook Reels Caption (English):
<Punchy 1-2 line English Facebook Reels caption + emojis + hashtags>

Thai Translation (คำแปลภาษาไทยสำหรับผู้ใช้):
- ชื่อคลิป: <คำแปลชื่อคลิปภาษาไทย>
- แคปชัน Facebook Reels: <คำแปลแคปชันภาษาไทย>
```

#### Shot Prompt Rules (Apply to `shot_01..03_prompt.txt`)
- Repeat the exact same setting description in all 3 prompts (wall color, furniture, blank unbranded props).
- **Shot 1 (Wide Static)**: Wide gap between Left and Right; `0–4s` both fail the task visibly; `4–10s` Left equips overkill gear while Right waits calmly.
- **Shot 2 (Medium Solo on Right ONLY)**: Explicitly state `ONLY the purple-hoodie stickman, NO other character in frame, 100% BARE HANDS ONLY`. Dedicate `0–4s` to the bare-hand trick action and `4–10s` to the clear result.
- **Shot 3 (Wide Static)**: Left finishes with his gear (`glasses pushed/visible` on Left); both display identical final results (`neither item vanishes`); Right enjoys calmly while Left stares in deadpan shock.

---

### Step 3: Sequential Meta AI Execution & 1fps Frame Inspection
Ensure `Meta AI.app` is open and logged in. Generate **one shot at a time** (`Shot 1 → Shot 2 → Shot 3`), checking `--get-url` before each submit so you never download a stale previous URL:

```sh
# Record current URL before sending, then submit prompt
python3 /Users/teerawat/.gemini/config/skills/life-cycle-shorts/scripts/meta_ai_bridge.py --get-url || true
python3 /Users/teerawat/.gemini/config/skills/life-cycle-shorts/scripts/meta_ai_bridge.py \
  --send-file ~/Movies/stickman-equal-shorts/<slug>/shot_01_prompt.txt
```

Wait ~75 seconds (Meta AI clips take ~60–90s to render), confirm `--get-url` changed, download to `clips/shot_0X.mp4`, and extract `1 fps` frames to inspect visually:

```sh
python3 /Users/teerawat/.gemini/config/skills/life-cycle-shorts/scripts/meta_ai_bridge.py \
  --download ~/Movies/stickman-equal-shorts/<slug>/clips/shot_01.mp4
mkdir -p ~/Movies/stickman-equal-shorts/<slug>/clips/_frames
/opt/homebrew/bin/ffmpeg -y -i ~/Movies/stickman-equal-shorts/<slug>/clips/shot_01.mp4 \
  -vf "fps=1" ~/Movies/stickman-equal-shorts/<slug>/clips/_frames/shot_01_%02d.jpg
```

**Mandatory Visual Inspection Gate (per shot)**:
- Check all extracted frames with `read_file` before moving to the next shot.
- Verify: **no split-screen panels**, **no garbled text**, **no crossed/merged arms**, **trick actually performed (Shot 2)**, **glasses & final props intact**.
- If frames `0–8s` are great and only `8.5–10s` drifts (e.g., glasses vanish at `9–10s`), record the clean trim point (`0 → 8.0s`) instead of re-generating. If the core action failed or was skipped, refine that shot's prompt and re-generate only that shot.

---

### Step 4: Stitch Clean Shots into `final.mp4` & Verify with FFprobe
Use `ffmpeg` to trim each verified shot to its cleanest end timestamp, normalize `720x1280` @ `24 fps` and `44100 Hz` stereo AAC, and concatenate cleanly:

```sh
/opt/homebrew/bin/ffmpeg -y \
  -i ~/Movies/stickman-equal-shorts/<slug>/clips/shot_01.mp4 \
  -i ~/Movies/stickman-equal-shorts/<slug>/clips/shot_02.mp4 \
  -i ~/Movies/stickman-equal-shorts/<slug>/clips/shot_03.mp4 \
  -filter_complex "\
[0:v]trim=0:<T1>,setpts=PTS-STARTPTS,fps=24,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280[v0]; \
[1:v]trim=0:<T2>,setpts=PTS-STARTPTS,fps=24,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280[v1]; \
[2:v]trim=0:<T3>,setpts=PTS-STARTPTS,fps=24,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280[v2]; \
[0:a]atrim=0:<T1>,asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo[a0]; \
[1:a]atrim=0:<T2>,asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo[a1]; \
[2:a]atrim=0:<T3>,asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo[a2]; \
[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[vout][aout]" \
  -map "[vout]" -map "[aout]" \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -preset slow \
  -c:a aac -b:a 192k -movflags +faststart \
  ~/Movies/stickman-equal-shorts/<slug>/final.mp4
```

Verify the final stitched output via `ffprobe`:
```sh
/opt/homebrew/bin/ffprobe -v error -show_format -show_streams \
  ~/Movies/stickman-equal-shorts/<slug>/final.mp4
```

Checklist:
- [ ] **Duration**: `~18s – 30s` (strictly `< 60s`)
- [ ] **Aspect Ratio**: `720x1280` (`9:16` vertical), `24 fps`
- [ ] **Audio & Video Streams**: Matching video & audio durations, valid `h264` + `aac`
- [ ] **Clean Cuts**: Trimmed before any late-frame artifact (`glasses/prop` drift)

---

### Step 5: Publish to YouTube Shorts & Facebook Reels (`fb-autopost` MCP)
1. **Check Connected Channels (`list_channels`)**:
   - Call `fb-autopost:list_channels` (`{}`) to list connected YouTube Channels (`platform == "youtube"`, e.g. `Stickman Equal`) and Facebook Pages (`platform == "facebook"`).
   - Never guess when multiple pages/channels exist; display `id`, `pageId`, and `pageName` and confirm the target(s) with the user.
2. **Upload Local `final.mp4` Once (`create_upload_url`)**:
   - Get file size in bytes: `stat -f%z ~/Movies/stickman-equal-shorts/<slug>/final.mp4`.
   - Call `fb-autopost:create_upload_url` with `{"mimeType": "video/mp4", "size": <bytes>}` to get `signedUrl` and `publicUrl`.
   - Upload the file bytes:
     ```sh
     curl -s -X PUT "<signedUrl>" \
       -H "Content-Type: video/mp4" \
       --data-binary @"~/Movies/stickman-equal-shorts/<slug>/final.mp4"
     ```
3. **Create Draft (Default) or Publish / Schedule (`create_post`)**:
   - Default to `action="draft"` unless the user explicitly asks to publish immediately (`action="publish_now"`) or schedule (`action="schedule"` with `scheduledAt` in ISO 8601 `+07:00`).
   - **YouTube Shorts**: Call `fb-autopost:create_post` with:
     - `postType`: `"reel"`
     - `mediaUrls`: `["<publicUrl>"]`
     - `targetPageIds`: `["<youtube_channel_id>"]`
     - `youtubeTitle`: `<Chosen Title from metadata.txt (<= 100 chars, includes #Shorts)>`
     - `youtubePrivacy`: `"public"` (or `"unlisted"` / `"private"` if requested)
     - `caption`: `<Description + Hashtags from metadata.txt>`
     - `action`: `"draft"` | `"publish_now"` | `"schedule"`
   - **Facebook Reels**: Call `fb-autopost:create_post` with:
     - `postType`: `"reel"`
     - `mediaUrls`: `["<publicUrl>"]`
     - `targetPageIds`: `["<facebook_page_id>"]`
     - `caption`: `<Facebook Reels Caption (English) from metadata.txt>`
     - `firstComment`: *(optional)*
     - `action`: `"draft"` | `"publish_now"` | `"schedule"`
   - *(Use `fb-autopost:update_post` to edit, `fb-autopost:publish_post` to publish an existing draft, `fb-autopost:list_posts` to inspect statuses, or `fb-autopost:delete_post` to remove a post.)*
4. **Record Result**: Append the `fb-autopost` post IDs and status for YouTube Shorts and Facebook Reels to `metadata.txt`.

5. **Final Delivery to User**:
   Always show:
   - Path to `final.mp4` (and individual `clips/shot_01..03.mp4`)
   - Verified `ffprobe` summary + per-shot trim/inspection notes
   - YouTube Shorts & Facebook Reels `fb-autopost` status / Post IDs
   - Copy-paste English Facebook Reels caption + hashtags
   - **Thai translation** of the YouTube title and Facebook Reels caption
