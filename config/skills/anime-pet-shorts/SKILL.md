---
name: anime-pet-shorts
description: Create viral ~20–24 second vertical 9:16 2D Japanese anime comedy shorts starring pets vs everyday household "final bosses" (e.g. Netherland Dwarf rabbit vs vacuum cleaner). Automates Design Bible lock, 3-act Meta AI.app generation via native macOS bridge, 1fps/4fps contact-sheet frame audit, hard-cut FFmpeg assembly, FFprobe validation, and optional staging via fb-autopost MCP. Trigger on /anime-pet-shorts, "anime-pet-shorts", or requests to make a 2D anime pet battle/comedy Reel or Short.
---

# Anime Pet Shorts

Create snappy **~20–24 second vertical `9:16`** **2D Japanese anime cel-shaded** comedy Reels/Shorts where a cute pet treats an everyday household object as a shonen **final boss** — **zero on-screen text, zero voiceover**, pure visual storytelling built to loop and drive shares.

Proven baseline episode: `~/Movies/anime-pet-shorts/ep01-nd-rabbit-vs-vacuum/` (*Grey Netherland Dwarf rabbit vs matte-black crimson vacuum cleaner*, `22.46s`, `720×1280`, `24 fps`).

---

## Production Defaults

- **Format**: `720x1280` (`9:16` vertical), `24 fps`, progressive H.264 (`crf 18`, `yuv420p`, `+faststart`), stereo AAC `44.1 kHz` (`192k`).
- **Target Duration**: **20–24 seconds** total (10–12 snappy hard cuts, ~1.2–2.0s per beat).
- **Visual Style**: Pure **2D Japanese anime cel-shaded** with clean dark linework, smooth soft shading, and warm golden-hour sunlight streaming from a window on the left. **Strictly NO 3D, NO dappled polka-dot leaf shadows, NO on-screen text, NO subtitles, NO logos, NO watermarks.**
- **Story Language**: Visual-only (no dialogue/narration) so the clip travels across countries without subtitles.
- **Audio**: Short SFX / BGM energy matching the beats (no human speech). Always listen manually by ear before posting; optionally layer shonen BGM and punchier SFX in CapCut.
- **Project Root**: `~/Movies/anime-pet-shorts/<slug>/`

---

## Mandatory Design Bible Lock (Prevents v1 → v2 Drift)

Before sending any prompt to Meta AI, write a **Design Bible** in `storyboard.json` and repeat all four locks verbatim inside every act prompt:

1. **Character Lock (Anatomy + Negative Constraints)**: Describe unmistakable breed proportions AND explicitly forbid common AI drift.
   - Example (grey Netherland Dwarf rabbit): *"tiny ultra-cute chubby grey Netherland Dwarf rabbit with VERY SHORT tiny rounded ears (ears strictly shorter than half its head height — NOT long rabbit ears), extremely round compact potato-like body, oversized puffy round cheeks, flat cute snout, tiny pink nose, big glossy dark brown eyes, small round fluffy grey tail."*
2. **Boss Color Contrast**: Pick a boss palette that pops sharply against the pet's fur.
   - Grey rabbit → **matte-black canister vacuum with dark crimson trim and ONE round glowing red LED eye light**.
3. **Prop Lock**: Pin the exact colors of any prop that crosses acts.
   - Example: **WHITE electrical plug + BLACK power cord** across both Act 2 and Act 3.
4. **Lighting & Style Lock**: *"clean cel-shaded linework, smooth soft shading, warm golden hour sunlight streaming from a window on the left (STRICTLY NO dappled polka-dot leaf shadows anywhere)."*
5. **Species-Authentic Gags**: Swap generic dog/cat actions for recognizable pet habits:
   - Rabbit → foot **Thump!** before power-up, twisting **Binky** aura dash, biting **"Spicy Hay"** power plug.
   - Cat → arched-back crab puff, slap combo, knocking the plug/object off a table.

---

## 3-Act Structure (~10s Raw per Act → ~20–24s Final Cut)

Because `Meta AI.app` generates **~10 seconds per prompt**, always split each episode into **3 acts** (each holding 3–4 rapid cuts):

| Act | Raw Clip | Beats Inside Act | Function |
| :--- | :--- | :--- | :--- |
| **Act 1** | `videos/clip_01.mp4` (`10s`) | Boss dark low-angle red-eye hook → pet freezes on rug → frantic chase/leap → comedic fail/knockdown (e.g. striped pillow hit) | Hook, setup, escalation |
| **Act 2** | `videos/clip_02.mp4` (`10s`) | Shonen close-up (species habit + glowing golden eyes) → golden flame aura dash → **actual physical defeat action** (e.g. biting white plug out with sparks) → boss smokes & red LED dies | Turning point, climax, clever win |
| **Act 3** | `videos/clip_03.mp4` (`10s`) | Sunny victory pose holding the exact prop → human hand reverses it on an **empty** socket → slippers + boss red LED snaps ON → tight comedic shock close-up (teary eyes, buck teeth, trembling lines, sweat drop) | Fake victory, real-life twist, loopable punchline |

---

## End-to-End Automated Workflow

### Step 1: Initialize Project Workspace
```sh
mkdir -p ~/Movies/anime-pet-shorts/<slug>/keyframes ~/Movies/anime-pet-shorts/<slug>/videos ~/Movies/anime-pet-shorts/<slug>/sheets
```
Save `storyboard.json` (acts + `cuts` list), `prompts.md`, and `metadata.txt` inside the project folder. Copy any user character reference photo into `keyframes/`.

### Step 2: Generate 3 Acts in `Meta AI.app` + Extract 1 fps Contact Sheets
Run the standalone producer script (reuses bundled `meta_ai_bridge.py` via native macOS `AXUIElement`, ignores previously existing Meta AI video URLs to prevent duplicates, downloads `videos/clip_01.mp4`–`clip_03.mp4`, and writes `sheets/clip_0X_sheet.jpg` at 1 fps):

```sh
python3 /Users/teerawat/.gemini/config/skills/anime-pet-shorts/scripts/produce_anime_pet.py \
  --project ~/Movies/anime-pet-shorts/<slug>
```

*(Ensure `Meta AI.app` is open and logged in on macOS. You can also pass `--sheets-only` to regenerate contact sheets.)*

### Step 3: Mandatory Frame Audit (1 fps + 4 fps Zoom on Suspect Transitions)
**NEVER assemble blindly.** Visually inspect every `sheets/clip_0X_sheet.jpg`:
- Check ear/body proportions, prop colors (e.g. white plug + black cord), and lighting consistency across all 3 acts.
- Whenever a fast action or transition looks suspicious (e.g. a plug magically changing color or appearing plugged in before the hand arrives), zoom in at **4 fps**:
  ```sh
  python3 /Users/teerawat/.gemini/config/skills/anime-pet-shorts/scripts/produce_anime_pet.py \
    --project ~/Movies/anime-pet-shorts/<slug> \
    --zoom clip_02.mp4 --ss 5.0 --dur 3.0 --fps 4
  ```
- Re-roll only the specific act clip if a major flaw breaks the story (delete or move the bad clip out of `videos/` and re-run Step 2).
- Update `"cuts"` in `storyboard.json` to trim out static holds and micro-glitches (target **20–24s** total, **hard cuts** with short `30–50ms` audio fades).

### Step 4: Hard-Cut Assembly + FFprobe & Final Sheet Verification
```sh
python3 /Users/teerawat/.gemini/config/skills/anime-pet-shorts/scripts/produce_anime_pet.py \
  --project ~/Movies/anime-pet-shorts/<slug> \
  --assemble-only
```
Checklist before delivery:
- [ ] `ffprobe` confirms `720x1280`, `24 fps`, `h264`, `aac` stereo `44100 Hz`.
- [ ] Duration is **18.0s–26.0s** (sweet spot **20–23s**).
- [ ] Visually inspect `sheets/final_sheet.jpg` across all cuts and verify the comedic ending hold lands cleanly.

### Step 5: Audio Review & Optional Publishing
- Ask the user to listen to the audio track by ear (since visual frame audit cannot hear audio quality). Optionally suggest layering shonen BGM + crisp SFX in CapCut.
- Only publish/draft when requested: use `fb-autopost` MCP (`list_channels` → `create_upload_url` → `curl PUT` → `create_post` with `action="draft"` by default). Never guess channel IDs.

---

## `storyboard.json` Schema

```json
{
  "slug": "ep01-nd-rabbit-vs-vacuum",
  "title": "Grey ND Rabbit vs Vacuum Final Boss",
  "output_name": "ep01_final.mp4",
  "design_bible": {
    "style": "2D Japanese anime style, clean cel-shaded linework...",
    "character": "tiny ultra-cute chubby grey Netherland Dwarf rabbit...",
    "boss": "glossy matte-black canister vacuum cleaner...",
    "props": "WHITE electrical plug with BLACK power cord",
    "setting": "cozy sunlit living room..."
  },
  "acts": [
    { "id": 1, "name": "Hook & Chase", "prompt": "..." },
    { "id": 2, "name": "Power-Up & Plug Pull", "prompt": "..." },
    { "id": 3, "name": "Victory, Twist & Shock", "prompt": "..." }
  ],
  "cuts": [
    { "clip": "clip_01.mp4", "start": 0.30, "end": 1.80, "note": "Boss red eye hook" }
  ]
}
```

---

## Episode Idea Bank (Swap Boss & Gag, Keep Design Bible)
- **Ep 02**: Grey ND Rabbit vs **Hair Dryer** (blasted fur turns into giant puffball → unplugs → owner plugs back in)
- **Ep 03**: Grey ND Rabbit vs **Robot Vacuum** (jumps on top to ride it like a rodeo → flips switch off → scheduled timer restarts it)
- **Ep 04**: Grey ND Rabbit vs **Treat Bag Crinkle** (stealth ninja dash → steals bag → empties onto floor → human lifts empty bag)
- **Ep 05**: Grey ND Rabbit vs **Spray Bottle** (Neo matrix dodge → knocks bottle off shelf → owner pulls out backup bottle)
