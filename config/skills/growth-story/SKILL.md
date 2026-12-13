---
name: growth-story
description: Plan and produce Daily Thai Stealth Seeding content packs and 9:16 Meta AI video Reels (<60s, 4 scenes) for Growth Baby in Weekly Batch mode, scheduled daily at 19:30 (+07:00) via fb-autopost MCP. Trigger on /growth-story, "growth-story", or Growth Baby content/Reel production requests.
---

# Growth Story

Produce **Daily** Thai Stealth Seeding content packs and vertical `9:16` Reels (`< 60s`) for **Growth Baby** using **Weekly Batch Production (Mode A)** and **Auto-Schedule at 19:30 ICT (`+07:00`)** via `fb-autopost` MCP.

## Project Separation

- **Skill**: `~/.gemini/config/skills/growth-story/` (reuses `.venv`, `meta_ai_bridge.py`, and `upload_facebook.py` via symlink from `paper-story`).
- **Text & Content Tracker**: `/Users/teerawat/Growth/growth-baby-content/`
  - `pain-points-log.md` (prevents repeating daily parenting Pain Points across the 7-day schedule).
  - `weeks/week-XX/<date-or-day>-<slug>.md` (Facebook Caption + `#hashtags`, Comment Reply, 4-Scene Storyboard, Meta AI Directives).
- **Heavy Video Artifacts**: `~/Movies/growth-baby-content/<slug>/`
  - `storyboard.json`, `meta_ai_directive_part1.txt`, `meta_ai_directive_part2.txt`, `meta_clips/`, `overlays/`, `final.mp4`, `metadata.txt`.

## Production Defaults

- **Cadence**: **Daily (7 days/week)**, scheduled at **`19:30:00+07:00`** (`Asia/Bangkok`).
- **Production Mode**: **Weekly Batch (Mode A)** — draft and render 3–7 upcoming days in a batch, pause for user audio/visual review, then batch-schedule verified episodes to `fb-autopost`.
- **Format**: `1080x1920` (`9:16`), `30 fps`, **4 scenes**, ~20–24 seconds (strictly `< 60s`).
- **Visual Style**: Warm 3D Pixar-style animation featuring consistent Asian mother and child characters (`Warm white #F8F9F7`, `Sage Green #6CA248`, `Teal Blue #358399`), zero embedded text or watermarks inside Meta AI output.
- **Audio Modes**:
  - `overlay` (Default — **Meta AI Native Thai Female Voice** — *Note for Week 02+*: generating Part 1 and Part 2 separately in Meta AI often produces two noticeably different female voices inside one Reel; before Week 02, switch to unified single-voice narration, human voiceover, or SFX/BGM + Thai text cards instead of split Meta AI narration): Meta AI generates a warm, friendly Thai female narrator voiceover directly in the video clips, combined with Thai story cards (`SukhumvitSet.ttc`) and optional soft BGM (`~/Movies/growth-baby-content/_bgm/`). Never stretch/slow audio (`speed_factor = 1.0`) when using Meta AI voice; split raw clips cleanly at detected silence/scene cuts (`silencedetect` / `gt(scene,0.25)`).
  - `tts` (Fallback): Edge TTS `th-TH-NiwatNeural` + Thai story cards.
- **Stealth Seeding Copy Rules**:
  1. **Facebook Main Post**: Warm mom-to-mom storytelling tone ("แม่ๆ ขาาา", "เจ้าตัวแสบ", "ใจฟู"), humorous and relatable, **no hard selling, no links**, plus relevant `#hashtags` (`#GrowthBaby #ReelsTH` optional when posting on Page Reels).
  2. **Comment Reply (`firstComment`)**: Natural sharing opener (e.g., "แชร์วิธีที่บ้านใช้จริงไว้ตรงนี้นะคะแม่ๆ เผื่อเอาไปปรับใช้กันค่า ✨" — avoid fake "ตอบไม่ทันเลย" or "ทักมาถามเต็มอินบ็อกซ์") explaining simple star-quest mechanics inside family **LINE group** (no extra app needed), attaching `https://www.growth-baby.online/` and noting **7-day free trial with no credit card required**. Vary kid-chosen rewards naturally across episodes—including **ขนม (favorite snacks/treats), ของเล่นชิ้นเล็ก (small toys), เวลาเล่นโทรศัพท์/แท็บเล็ต (extra phone time), เล่นเกม (game time)** as well as family activities.

## Phase 1: Weekly Batch Draft & Approval (Stop Before Rendering)

1. Check `/Users/teerawat/Growth/growth-baby-content/pain-points-log.md` and pick 7 distinct daily Pain Points (never repeating recent topics).
2. Draft each day's markdown pack under `weeks/week-XX/` with Caption + `#hashtags`, `firstComment`, 4-Scene Storyboard, and 2 Meta AI Video Directives (with Thai female voiceover lines).
3. **Stop and ask the user to approve or edit** before calling `Meta AI.app`.

## Phase 2: Batch Meta AI Generation & Reel Assembly

For each approved `<slug>`:

1. Create `~/Movies/growth-baby-content/<slug>/meta_clips/` and write `storyboard.json` + `meta_ai_directive_part1.txt` + `meta_ai_directive_part2.txt`.
2. Send Part 1 (`--new-chat`), download `meta_clips/raw_part1.mp4`, then send Part 2 in the **same chat** (`--continue-chat`) and download `meta_clips/raw_part2.mp4`.
3. Render `final.mp4` (`render_growth_reel.py` auto-detects scene cuts/silence pauses on `raw_part1.mp4` + `raw_part2.mp4`, splits `act_01.mp4`..`act_04.mp4`, and keeps `1.0x` audio speed):
   ```sh
   /Users/teerawat/.gemini/config/skills/growth-story/.venv/bin/python \
     /Users/teerawat/.gemini/config/skills/growth-story/scripts/render_growth_reel.py \
     --project ~/Movies/growth-baby-content/<slug> --mode overlay
   ```
4. Verify `final.mp4` with `ffprobe` (`1080x1920`, `<60s`, audio present), write `metadata.txt`, and pause so the user can quickly review the batch videos before scheduling.

## Phase 3: Batch Schedule via `fb-autopost` MCP (`19:30+07:00`)

Once the user approves the rendered videos:

1. Call `list_channels` on `fb-autopost` MCP to confirm the active `Growth Baby` page (`pageId: 1352256757969013`).
2. For each approved video, call `create_upload_url(mimeType="video/mp4", size=<bytes>)` and `PUT` `final.mp4` to `signedUrl`.
3. Call `create_post` with `postType="reel"`, `mediaUrls=[publicUrl]`, `targetPageIds`, `caption`, `firstComment`, `action="schedule"`, and `scheduledAt="<YYYY-MM-DD>T19:30:00+07:00"`.
4. Note on cron timing: `fb-autopost/vercel.json` runs Vercel's built-in cron at `0 0 * * *` UTC (`07:00+07:00`). To publish at `19:30+07:00` on schedule, ensure an external cron (GitHub Actions / macOS `launchd` / cron service) triggers `GET /api/cron/publish` with `Authorization: Bearer <CRON_SECRET>` at `19:31+07:00` (`12:31 UTC`).
5. Update `pain-points-log.md` and `metadata.txt` with scheduled post IDs.
