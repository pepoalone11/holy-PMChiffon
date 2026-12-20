---
name: life-cycle-shorts
description: Create vertical 9:16 ultra-realistic nature timelapse loops of organism life cycles (plants, trees, fruits, animals, insects). Automates scientific research, keyframe generation, direct Meta AI execution via native macOS bridge, automated CDN video extraction, FFprobe validation, and publishing to YouTube Shorts and Facebook Reels (via fb-autopost MCP). Trigger on /life-cycle-shorts, "life-cycle-shorts", or requests to create a life cycle or growth timelapse short.
---

# Life Cycle Shorts

Create viral ~57–58 second vertical `9:16` seamless loop timelapse videos of plant, fruit, and organism life cycles, featuring **pure ASMR nature Foley sound design**, **automated Meta AI app bridge**, **direct CDN video extraction**, and **automated multi-channel publishing** (YouTube Shorts & Facebook Reels via `fb-autopost` MCP).

Inspired by top-performing botanical channels like `@SubhanAllahASMR` (*Journey of a Date*), this workflow uses **true temporal AI video motion**, **zero on-screen text/watermarks**, an **ant-farm terrarium cross-section hero shot**, and an **automated end-to-end macOS pipeline**.

---

## 📐 Production Defaults and Specifications

- **Format**: `720x1280` or `1080x1920` (`9:16` Vertical), `24–30 fps`, **56–58 seconds** (engineered specifically for YouTube Shorts <60s).
- **Visual Style**: Ultra-realistic 8K cinematic macro photography (BBC Planet Earth / National Geographic documentary aesthetic), shallow depth of field, creamy natural bokeh, volumetric sunbeams, moisture beads.
- **Overlays Policy**: **PURE CINEMA — ZERO ON-SCREEN TEXT, BADGES, DATES, OR WATERMARKS**. 100% clean footage.
- **Sound Design**: **100% PURE NATURE ASMR FOLEY ONLY** — strictly NO voiceover, NO human speech, NO AI narration, and NO background music. Crisp organic Foley: engine rumble, rain pouring, soil cracking, mandibles chewing wood, leaves rustling, wing buzzing, and sharp scissor clips.
- **Loop Architecture**: **Seamless Endless Loop** — the final closing frame precisely matches the initial opening frame to trigger continuous re-watching.
- **Default Publishing Target**: YouTube Shorts & Facebook Reels via **`fb-autopost` MCP** (always verify live `id` / `pageId` via `fb-autopost:list_channels`). Default Facebook Page: `Monarch Life Cycle` (`pageId: 1489298830928958`).

---

## ⚡ Autonomous Execution Discipline (Must Complete Full Flow)

> [!IMPORTANT]
> **DO NOT STOP HALFWAY:** When triggered by `/life-cycle-shorts`, the agent must execute the complete end-to-end pipeline autonomously.
> Never stop at just writing prompts or generating static keyframes. The agent must:
> 1. Complete biological taxonomy and research.
> 2. Create the workspace and generate 7 keyframe references.
> 3. **Generate all 7 separate 10s clips via `Meta AI.app` and assemble into ~57s** using `produce_7clips_meta_ai.py --project ~/Movies/life-cycle-shorts/<slug>` (since Meta AI generates ~10s per prompt, never rely on a single prompt to produce 58s).
> 4. Instruct the user to glance at Meta AI while the script sequentially generates `clip_01.mp4`–`clip_07.mp4` and stitches them via `ffmpeg` crossfade.
> 5. **Validate the assembled stream with `ffprobe` (Hard Gate: duration MUST be 55.0s–59.5s)** — never proceed to publishing with a 10s single clip.
> 6. Stage a YouTube Shorts and/or Facebook Reel draft via `fb-autopost` MCP (`action="draft"` by default; `action="publish_now"`/`"schedule"` only when explicitly asked to post).

---

## 🎬 Proven 7-Act Storyboard Architecture (57–58s Total)

### Table A: Botanical / Plant / Fruit Life Cycles
| Act | Timeline | Duration | Scene Name | Key Action & Visual Anchor | Sound Design (Pure ASMR Foley) |
| :---: | :---: | :---: | :--- | :--- | :--- |
| **1** | 0:00–0:05 | 5s | **The Inciting Hook** | Vintage pickup truck on dusty dirt road; ripe fruit teeters and falls from tailgate with a soft puff of dust as truck recedes. | Low engine rumble + dirt road tire crunch + soft ground thud. |
| **2** | 0:05–0:12 | 7s | **Anchor & Storm** | Locked-off ground-level macro: fruit rests on damp earth; tropical storm clouds gather, heavy raindrops hammer the skin. | Wind gust + heavy rain patter on peel + distant thunder. |
| **3** | 0:12–0:22 | 10s | **Rain Dissolution** | Rainwater floods around fruit; pulp dissolves into nutrient-rich mud, washing away to reveal fibrous woody seed husk. | Water trickling + mud squelching + organic decomposition. |
| **4** | 0:22–0:34 | 12s | **Terrarium Cross-Section ★** | **HERO SHOT:** Ant-farm soil profile. Seed husk splits; white taproot dives deep into soil while shoot pushes up into sun. | Subterranean low ambient + delicate organic soil/root cracking. |
| **5** | 0:34–0:44 | 10s | **Vertical Growth** | Botanical timelapse: rapid day/night cycles; slender sapling thickens into sturdy woody trunk with dense rounded canopy. | Upward wind rush + rustling foliage + sunny orchard birds. |
| **6** | 0:44–0:52 | 8s | **Blossoms & Fruitlets** | Inflorescence panicles bloom densely; petals shed in a golden shower, leaving small green fruitlets that swell rapidly. | Floral breeze + delicate petal flutter + pollinator insects. |
| **7** | 0:52–0:58 | 6s | **Ripening & Loop ★** | Hero fruit ripens to peak color with glistening dew; farmer clips stem with shears and places it into wooden crate on truck. | Crisp scissor snip *snip* + soft crate placement **(Loops to Act 1)**. |

### Table B: Animal / Insect / Arthropod Life Cycles
| Act | Timeline | Duration | Scene Name | Key Action & Visual Anchor | Sound Design (Pure ASMR Foley) |
| :---: | :---: | :---: | :--- | :--- | :--- |
| **1** | 0:00–0:05 | 5s | **The Inciting Hook (Canopy Duel)** | Two armored titans clash horns/mandibles on a mossy branch in morning mist; victor levers rival off into the abyss. | Chitin horn clatter *clack-crunch* + claw scratches + wind whoosh. |
| **2** | 0:05–0:12 | 7s | **Monsoon Descent & Burrowing** | Tropical deluge hammers tree canopy; fertilized female crawls into damp forest floor and burrows into decaying wood mulch. | Rainstorm *shhh-patter* + splashing puddles + wet mud squelching. |
| **3** | 0:12–0:22 | 10s | **Subterranean Pearl & Hatching** | Mother deposits solitary creamy pearl egg in white-rot wood; egg absorbs moisture, swells, and cracks open as grub emerges. | Water droplets on wood + delicate shell crack *tick* + wood nibbling. |
| **4** | 0:22–0:34 | 12s | **Terrarium Cross-Section ★** | **HERO SHOT:** Ant-farm profile: massive white C-shaped grub tunnels and pulverizes decaying wood with rippling muscles. | Hyper-crisp organic wood pulverizing (Deep ASMR crunch). |
| **5** | 0:34–0:44 | 10s | **The Earthen Pupal Vault** | Inside cavernous oval cell, grub sheds skin to reveal glowing amber pupa with colossal sculpted horns forming. | Earthen acoustic rumble + shedding skin crinkle + subterranean calm. |
| **6** | 0:44–0:52 | 8s | **Eclosion & Hardening** | Pupal skin splits; soft adult emerges, pumping hemolymph as soft elytra dry into hardened polished armor. | Dry pupal shell fracture *crack* + wing flutter + leg joints flexing. |
| **7** | 0:52–0:58 | 6s | **Canopy Ascent & Infinite Loop ★** | Titan burrows up to sunrise, takes flight, lands on mossy branch, and locks horns with rival **(Exact loop into Act 1)**. | Heavy wing buzz *whirrr* + claw grip on bark + horn clash **(Loops)**. |

---

## 🛠️ Step-by-Step Production Workflow (Fully Automated Pipeline)

### Step 1: Scientific Research & Subject Identification
1. If the user provides an image or name, **NEVER GUESS**. Verify exact scientific taxonomy:
   - Order, Family, Subfamily, Genus, Species, and Thai common names.
   - Distinctive morphology (horns, coloration, hygrochromic effects, sizes, life stage durations).
2. Check if the subject is botanical (Table A) or animal/insect (Table B) and adapt the 7 acts accordingly.

---

### Step 2: Project Workspace & Keyframe Generation
1. Initialize the project directory:
   ```sh
   mkdir -p ~/Movies/life-cycle-shorts/<slug>/keyframes ~/Movies/life-cycle-shorts/<slug>/videos
   ```
2. Save `lifecycle.json`, `prompts.md`, and `metadata.txt`.
3. Generate 7 high-res 9:16 keyframes (`stage_01.png` to `stage_07.png`) using Cloudflare FLUX (`generate_keyframes.py`) or parallel `image-generator` subagents.

---

### Step 3 & 4: Sequential 7-Clip Meta AI Generation & Assembly (`produce_7clips_meta_ai.py`)

> [!IMPORTANT]
> **Meta AI generates ~10 seconds per prompt.** Sending a single 58s Master Goal Directive produces only one ~10s clip. Always generate all **7 separate 10s clips** (`videos/clip_01.mp4` .. `videos/clip_07.mp4`) and assemble them with `ffmpeg` (`0.5s` video/audio crossfade, `720x1280`, `24 fps`, `44.1 kHz stereo`) into `<slug>_lifecycle_final_58s.mp4` (`~56.85s`).

Run the shared producer script (it reads `lifecycle.json`, skips already-downloaded clips, records existing Meta AI URLs to avoid duplicates, and assembles automatically):

```sh
python3 /Users/teerawat/.gemini/config/skills/life-cycle-shorts/scripts/produce_7clips_meta_ai.py \
  --project ~/Movies/life-cycle-shorts/<slug>
```

*(If `videos/clip_01.mp4`–`clip_07.mp4` already exist and you only want to re-assemble, pass `--assemble-only`. You can also use `meta_ai_bridge.py --send / --get-url / --download` directly for single-clip debugging.)*

---

### Step 5: Stream Health Verification via FFprobe (Hard Duration Gate)
Validate stream health to ensure compliance before publishing:

```sh
/opt/homebrew/bin/ffprobe -show_format -show_streams ~/Movies/life-cycle-shorts/<slug>/<slug>_lifecycle_final_58s.mp4
```

Checklist (**MUST pass before Step 6/7**):
- [x] **Duration**: `55.0s – 59.5s` (strictly `<60s` for YouTube Shorts; **abort if `<55s`**)
- [x] **Resolution**: `720x1280` or `1080x1920` (9:16 vertical aspect ratio)
- [x] **Framerate**: `24 fps` or `30 fps` (progressive)
- [x] **Audio**: Stereo AAC `44.1 kHz`, 100% Pure Nature Foley (no human speech)

---

### Step 6: Upload & Publish to YouTube Shorts and Facebook Reels (`fb-autopost` MCP)

Use the `fb-autopost` MCP tools to upload the validated `9:16` `.mp4` once and create a draft (default) or publish/schedule to YouTube Shorts and/or Facebook Reels:

1. **Discover connected channels & pages** (call first):
   - Tool: `fb-autopost:list_channels` (`{}`)
   - Returns both Facebook Pages (`platform == "facebook"`, e.g. `Monarch Life Cycle` `pageId: 1489298830928958`, `Nashi-hoichi` `pageId: 1556233134229597`, `Zero Difference` `pageId: 1360171610522626`) and YouTube Channels (`platform == "youtube"`).
   - Never guess when multiple channels/pages exist — display `id`, `pageId`, and `pageName` and confirm with the user.
2. **Request a signed upload URL & upload the local video**:
   - Get file size in bytes: `stat -f%z ~/Movies/life-cycle-shorts/<slug>/<slug>_lifecycle_final_58s.mp4`.
   - Call `fb-autopost:create_upload_url` with `{"mimeType": "video/mp4", "size": <bytes>}` to obtain `signedUrl` and `publicUrl`.
   - Upload the file bytes:
     ```sh
     curl -s -X PUT "<signedUrl>" \
       -H "Content-Type: video/mp4" \
       --data-binary @"~/Movies/life-cycle-shorts/<slug>/<slug>_lifecycle_final_58s.mp4"
     ```
3. **Create a Draft (Default) or Publish / Schedule (`fb-autopost:create_post`)**:
   - Prefer `action="draft"` unless the user explicitly asks to publish immediately (`action="publish_now"`) or schedule (`action="schedule"` with `scheduledAt` in ISO 8601 `+07:00`).
   - **YouTube Shorts**:
     ```json
     {
       "postType": "reel",
       "mediaUrls": ["<publicUrl>"],
       "targetPageIds": ["<youtube_channel_id>"],
       "youtubeTitle": "<Hook_Title> #Shorts",
       "youtubePrivacy": "public",
       "caption": "<Description>\n\n#Shorts #Lifecycle #NatureASMR",
       "action": "draft"
     }
     ```
   - **Facebook Reels**:
     ```json
     {
       "postType": "reel",
       "mediaUrls": ["<publicUrl>"],
       "targetPageIds": ["<facebook_page_id>"],
       "caption": "<Hook_Title>\n\n#Reels #Lifecycle #NatureASMR",
       "action": "draft"
     }
     ```
   - *(Use `fb-autopost:update_post` to edit, `fb-autopost:publish_post` (`{"postId": "..."}`) to publish an existing draft, `fb-autopost:list_posts` to inspect queue/published/failed posts, or `fb-autopost:delete_post` to remove a post.)*
   - *(Legacy fallback if a YouTube channel is not yet connected in `fb-autopost`: `/Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python /Users/teerawat/.gemini/config/skills/paper-story/scripts/upload_youtube.py`.)*

---

## 🔥 Viral English Hook Playbook

Select titles based on the desired algorithmic trigger:

### 1. Mind-Bender Loop (Targets >120% Average Percentage Viewed)
* `"Wait till the end... it never actually ends 🪲🔁 #Shorts"`
* `"You won’t realize when the video loops... 🪲🤯 #Shorts"`
* `"The loop is so clean you’ll watch it twice 🪲✨ #Shorts"`
* `"Did you notice who he fights at 0:57? (Watch till the end) 🪲 #Shorts"`

### 2. Curiosity Gap (High Click-Through Rate)
* `"The 2-year underground secret of the world’s longest beetle... 🪲🪵 #Shorts"`
* `"This is what happens when a creature vanishes underground... 🪲🌧️ #Shorts"`
* `"From a tiny underground pearl to an 18cm titan 🪲✨ #Shorts"`

### 3. Watch-Time Booster (Anchors attention at Act 4 Hero Shot)
* `"Don’t blink at 0:24... underground terrarium cross-section 🤯🌱 #Shorts"`
* `"The most satisfying moment is at 0:24 🪲🪵 #Shorts"`
* `"Watch the color change at 0:48... wet black to golden yellow 🪲✨ #Shorts"`

### 4. Pure ASMR & Satisfying
* `"Journey of a Hercules Beetle 🪲🎧 (Pure Nature ASMR - No Voice) #Shorts"`
* `"58 Seconds of Pure Organism Metamorphosis 🪲🌿 (Wear Headphones) #Shorts"`
