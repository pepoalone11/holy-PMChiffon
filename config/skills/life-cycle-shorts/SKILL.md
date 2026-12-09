---
name: life-cycle-shorts
description: Create vertical 9:16 ultra-realistic nature timelapse loops of organism life cycles (plants, trees, fruits, animals, insects). Automates scientific research, keyframe generation, direct Meta AI execution via native macOS bridge, automated CDN video extraction, FFprobe validation, and publishing to YouTube Shorts and Facebook Reels (via Pagepilot MCP). Trigger on /life-cycle-shorts, "life-cycle-shorts", or requests to create a life cycle or growth timelapse short.
---

# Life Cycle Shorts

Create viral ~57–58 second vertical `9:16` seamless loop timelapse videos of plant, fruit, and organism life cycles, featuring **pure ASMR nature Foley sound design**, **automated Meta AI app bridge**, **direct CDN video extraction**, and **automated multi-channel publishing** (YouTube Shorts & Facebook Reels via Pagepilot MCP).

Inspired by top-performing botanical channels like `@SubhanAllahASMR` (*Journey of a Date*), this workflow uses **true temporal AI video motion**, **zero on-screen text/watermarks**, an **ant-farm terrarium cross-section hero shot**, and an **automated end-to-end macOS pipeline**.

---

## 📐 Production Defaults and Specifications

- **Format**: `720x1280` or `1080x1920` (`9:16` Vertical), `24–30 fps`, **56–58 seconds** (engineered specifically for YouTube Shorts <60s).
- **Visual Style**: Ultra-realistic 8K cinematic macro photography (BBC Planet Earth / National Geographic documentary aesthetic), shallow depth of field, creamy natural bokeh, volumetric sunbeams, moisture beads.
- **Overlays Policy**: **PURE CINEMA — ZERO ON-SCREEN TEXT, BADGES, DATES, OR WATERMARKS**. 100% clean footage.
- **Sound Design**: **100% PURE NATURE ASMR FOLEY ONLY** — strictly NO voiceover, NO human speech, NO AI narration, and NO background music. Crisp organic Foley: engine rumble, rain pouring, soil cracking, mandibles chewing wood, leaves rustling, wing buzzing, and sharp scissor clips.
- **Loop Architecture**: **Seamless Endless Loop** — the final closing frame precisely matches the initial opening frame to trigger continuous re-watching.
- **Default Publishing Target**: YouTube Shorts Channel `[3] Monarch Life Cycle` (via `upload_youtube.py` or Pagepilot `channel_id: 121`), and Facebook Reels Page `Monarch Life Cycle` (`channel_id: 108`) via **Pagepilot MCP** (always verify live IDs with `list_channels`).

---

## ⚡ Autonomous Execution Discipline (Must Complete Full Flow)

> [!IMPORTANT]
> **DO NOT STOP HALFWAY:** When triggered by `/life-cycle-shorts`, the agent must execute the complete end-to-end pipeline autonomously.
> Never stop at just writing prompts or generating static keyframes. The agent must:
> 1. Complete biological taxonomy and research.
> 2. Create the workspace and generate 7 keyframe references.
> 3. **Immediately bridge and inject** the Master Goal Directive into `Meta AI.app` using `meta_ai_bridge.py --send`.
> 4. Instruct the user to glance at Meta AI while the agent monitors for completion.
> 5. **Extract the direct CDN URL** and download the video via `meta_ai_bridge.py --download`.
> 6. Validate the stream with `ffprobe`.
> 7. Prepare the final YouTube Shorts publish command and/or stage a Facebook Reel draft via Pagepilot MCP (`create_drafts` by default; `publish`/`send_draft` only when explicitly asked to post).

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

### Step 3: Direct Meta AI Directive Injection (`meta_ai_bridge.py`)
Instead of manual copy-pasting, trigger Meta AI automatically using the native macOS Accessibility bridge:

```sh
python3 /Users/teerawat/.gemini/config/skills/life-cycle-shorts/scripts/meta_ai_bridge.py \
  --send "[GOAL DIRECTIVE: SEAMLESS 58S LIFE-CYCLE TIMELAPSE]

Act as an elite National Geographic / BBC Planet Earth documentary filmmaker and AI video director.
Your goal is to produce an ultra-realistic 58-second vertical 9:16 seamless loop timelapse video of: <SPECIES_NAME>.

Follow these strict production rules:
1. FORMAT: Vertical 9:16 (720x1280 or 1080x1920), 24-30 fps, total duration exactly 56-58 seconds.
2. CLEAN VISUALS: NO on-screen text, NO badges, NO day counters, NO logos, NO watermarks. Pure cinematic storytelling.
3. SEAMLESS LOOP: Shot 7 MUST naturally transition back into Shot 1.
4. SOUND DESIGN: 100% PURE NATURE ASMR FOLEY ONLY. Absolutely NO narration, NO voiceover, NO human speech, NO background music.
5. 7-SHOT PRODUCTION TIMELINE:
   <INSERT_7_ACT_TIMELINE>

Please generate the complete 58-second video clip sequence (or merge into one single seamless 57-58s video), adhering strictly to pure ASMR nature sounds, 9:16 vertical format, and zero text overlays."
```

The script activates `Meta AI.app`, sets the text area value, and triggers the `Send` button. The user can switch to the Meta AI app window to view real-time generation.

---

### Step 4: Automated Direct CDN Video Extraction
When Meta AI completes the video generation, the player element displays the video URL. Extract the direct CDN link (`cdn.fbsbx.com` / `fbcdn.net`) and download instantly:

```sh
# 1. Retrieve direct CDN URL
CDN_URL=$(python3 /Users/teerawat/.gemini/config/skills/life-cycle-shorts/scripts/meta_ai_bridge.py --get-url)

# 2. Download via curl directly into the project directory
curl -L "$CDN_URL" -o ~/Movies/life-cycle-shorts/<slug>/<slug>_lifecycle_final_58s.mp4
```

---

### Step 5: Stream Health Verification via FFprobe
Validate stream health to ensure compliance before publishing:

```sh
/opt/homebrew/bin/ffprobe -show_format -show_streams ~/Movies/life-cycle-shorts/<slug>/<slug>_lifecycle_final_58s.mp4
```

Checklist:
- [x] **Duration**: 56.0s – 58.0s (strictly <60s for YouTube Shorts)
- [x] **Resolution**: `720x1280` or `1080x1920` (9:16 vertical aspect ratio)
- [x] **Framerate**: 24 fps or 30 fps (progressive)
- [x] **Audio**: Stereo AAC 44.1 kHz, 100% Pure Nature Foley (no human speech)

---

### Step 6: Multi-Channel YouTube Shorts Publishing
Publish directly using the dedicated multi-channel uploader:

```sh
/Users/teerawat/.gemini/config/skills/paper-story/.venv/bin/python \
  /Users/teerawat/.gemini/config/skills/paper-story/scripts/upload_youtube.py \
  --file ~/Movies/life-cycle-shorts/<slug>/<slug>_lifecycle_final_58s.mp4 \
  --title "<Hook_Title> #Shorts" \
  --desc "<Description>\n\n#Shorts #Lifecycle #NatureASMR" \
  --tags "Lifecycle,NatureASMR,Timelapse,Shorts,Satisfying,SeamlessLoop" \
  --channel 3 \
  --privacy public
```

#### Connected Channels:
- `[1] yuki-onno` (ID: `UCotRT4-iPyHgBNjbRjpg0Lg`, Pagepilot `channel_id: 119`)
- `[2] nashi-hoichi` (ID: `UCiBV6kIzE42zx-VXj9BqCQA`, Pagepilot `channel_id: 120`)
- `[3] Monarch Life Cycle` (ID: `UCd_BZpL3VwhEIFWIO4IAtDg`, Pagepilot `channel_id: 121`) *(Default)*

*(Alternative: You can also publish/draft YouTube Shorts directly via Pagepilot MCP using `channel_id: 121`.)*

---

### Step 7: Facebook Reels Publishing via Pagepilot MCP

Use the `pagepilot` MCP tools to upload the validated 9:16 `.mp4` and create a Reel draft (or publish when requested):

1. **Discover connected Facebook Pages** (call first):
   - Tool: `pagepilot:list_channels` (`{}`)
   - Known connected Facebook Pages (verify live IDs via `list_channels`):
     - `Monarch Life Cycle` (`id: 108`, Facebook Page `1489298830928958`) *(Default)*
     - `Nashi-hoichi` (`id: 65`, Facebook Page `1556233134229597`)
     - `Yuki-onno` (`id: 66`, Facebook Page `1458868487310981`)
     - `Zero Difference` (`id: 90`, Facebook Page `1360171610522626`)
2. **Request an upload slot & upload the local video** (upload links expire in 2 hours):
   - Tool: `pagepilot:create_upload` with `{"kind": "reel", "filename": "<slug>_lifecycle_final_58s.mp4"}`
   - Execute the returned `curl` command against `~/Movies/life-cycle-shorts/<slug>/<slug>_lifecycle_final_58s.mp4`.
   - Tool: `pagepilot:media_status` with `{"media_id": "<media_id>"}` to confirm status is `ready` (instead of `pending`).
   *(Alternative: if the video already has a public HTTPS or public Drive/Dropbox/OneDrive URL, use `pagepilot:import_media` or pass `media_url` directly.)*
3. **Create a Draft for Review (Default)** — prefer `create_drafts` unless the user explicitly asks to post immediately:
   - Tool: `pagepilot:create_drafts` with:
     ```json
     {
       "drafts": [
         {
           "channel_id": 108,
           "kind": "reel",
           "media_id": "<media_id>",
           "message": "<Hook_Title>\n\n#Reels #Lifecycle #NatureASMR",
           "planned_at": "2026-12-03T19:00:00+07:00"
         }
       ]
     }
     ```
   - `planned_at` is optional (ISO 8601 with `+07:00` offset; Facebook accepts 10 minutes to 30 days ahead).
4. **Publish / Schedule (Only when the user explicitly asks to post)**:
   - Either send an existing draft via `pagepilot:send_draft` (`{"id": <draft_id>, "now": true}` or omit `now` to use `planned_at`),
   - Or publish directly via `pagepilot:publish` (`channel_ids`, `kind: "reel"`, `media_id`, `message`, optional `scheduled_at`).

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
