---
name: altra-release-note
description: >-
  Step-by-step guide and workflow for preparing, auditing, and publishing AltraRich Release Notes
  from GitHub (AD1-Copilot/p8-altrarich-*) and Trello (AltraRich-Dev board JHFq63IG).
  Trigger on /altra-release-note, altra-release-note, /release-note, หรือ "ทำ release note / เขียน release note / สรุป release altrarich".
---

# Altra Release Note — คู่มือและขั้นตอนจัดทำ Release Note สำหรับทีม AltraRich

คู่มือแบบเริ่มจากศูนย์ (Zero-to-Published) สำหรับทีมหรือ AI Agent เพื่อรวบรวมข้อมูลจริงจาก **GitHub** และ **Trello**, ตรวจสอบความครบถ้วนก่อนปล่อยขึ้น Production, และสร้างการ์ดลง List **Release Note** บนบอร์ด **AltraRich-Dev** อย่างเป็นมาตรฐาน

---

## 🎯 เมื่อไรควรใช้ Skill นี้
- เมื่อกำลังจะปล่อยเวอร์ชันใหม่ (เช่น `v2.18.0`, `v2.18.1`) และต้องการสรุป Release Note
- เมื่อมีฟีเจอร์, Template ใหม่, การแก้บั๊ก, หรือ Security patch ที่เสร็จพร้อมขึ้น `main`
- Trigger: `/altra-release-note`, `altra-release-note`, `/release-note`, หรือ "ทำ release note altrarich"

---

## 🛑 กฎเหล็กก่อนเริ่ม (Non-Negotiable Rules)
1. **ห้ามเดาข้อมูลเด็ดขาด:** ทุกบรรทัดใน Release Note ต้องอ้างอิงจาก Commit, PR, Code, หรือ Trello Card ที่ตรวจสอบได้จริงเท่านั้น หากหาไม่เจอหรือข้อมูลไม่ตรงกันให้ระบุเป็น **"ข้อมูลที่ยังไม่พบ / ต้องยืนยัน"** และถามทีมก่อนเสมอ
2. **ตรวจ GitHub เฉพาะ `AD1-Copilot/p8-altrarich-*`:** ห้ามอ้างอิงหรือดึงโค้ดจาก repository อื่นที่ไม่ได้ขึ้นต้นด้วย `p8-altrarich`
3. **ห้าม Merge เข้า `main` หรือสร้าง Tag เอง:** การรวมโค้ดเข้า `main` และติด Tag Release เป็นหน้าที่ของทีม Release (`@MM-ad1-agent`) — Skill นี้อ่านข้อมูลและสร้างการ์ด Release Note บน Trello เท่านั้น
4. **ห้ามเปิดเผย Secret:** ห้าม `echo` ค่า Trello API Key / Token ออกหน้าจอหรือบันทึกลงไฟล์

---

## 🧰 Step 0: เตรียมเครื่องมือและสิทธิ์ (Pre-flight Check)

หากเพิ่งเริ่มทำครั้งแรก ให้เช็ก 2 อย่างนี้ก่อน:

### 1. สิทธิ์ GitHub CLI (`gh`)
Account ที่ใช้งานอยู่ต้องเข้าถึง Organization `AD1-Copilot` ได้:
```bash
gh auth status
gh api orgs/AD1-Copilot --jq .login   # ต้องได้ผลลัพธ์ "AD1-Copilot"
```
> ถ้าได้ `404` หรือ `not logged in` ให้รัน `gh auth login` ด้วย account ที่เป็นสมาชิก `AD1-Copilot` ก่อน

### 2. สิทธิ์ Trello (macOS Keychain)
ตรวจว่ามี API Key และ Token ของบอร์ด **AltraRich-Dev** (`JHFq63IG`) ใน Keychain แล้วหรือยัง:
```bash
KEY=$(security find-generic-password -a trello-altrarich -s trello-api -w 2>/dev/null)
TOKEN=$(security find-generic-password -a trello-altrarich -s trello-token -w 2>/dev/null)
test -n "$KEY" && test -n "$TOKEN" && echo "Trello OK" || echo "Missing Trello Keychain"
```
ถ้ายังไม่มี ให้เพิ่มครั้งเดียวด้วยคำสั่ง:
```bash
security add-generic-password -a trello-altrarich -s trello-api   -w '<TRELLO_API_KEY>' -U
security add-generic-password -a trello-altrarich -s trello-token -w '<TRELLO_TOKEN>'   -U
```
*(สร้าง Key/Token จากบัญชี Trello ที่เข้าบอร์ด `https://trello.com/b/JHFq63IG/altrarich-dev` ได้)*

---

## 📋 Step 1: ตรวจสอบการ์ดบน Trello (`AltraRich-Dev`)

รวบรวมว่าเวอร์ชันล่าสุดคืออะไร และรอบนี้มีการ์ดใดบ้างที่พร้อมปล่อย:

```bash
KEY=$(security find-generic-password -a trello-altrarich -s trello-api -w)
TOKEN=$(security find-generic-password -a trello-altrarich -s trello-token -w)

# 1) ดู Release Note ล่าสุด 3 ใบ เพื่อดูเลขเวอร์ชันและรูปแบบล่าสุด
curl -s "https://api.trello.com/1/lists/688072fa1226130227b4dd0f/cards?fields=name,desc,shortUrl,dateLastActivity&key=$KEY&token=$TOKEN" | jq '.[0:3]'

# 2) ดูการ์ดที่รอขึ้น/เพิ่งเสร็จใน Done, Testing, Dev-Site
for pair in \
  "688072e872f8fc938d2aa7bc:Done" \
  "688072e4ee72291f97818d28:Testing" \
  "688072dec4744048f5c9399e:Dev-Site"; do
  id="${pair%%:*}"; name="${pair#*:}"
  echo "=== $name ==="
  curl -s "https://api.trello.com/1/lists/$id/cards?fields=id,name,shortUrl,dateLastActivity&key=$KEY&token=$TOKEN" \
    | jq -r '.[] | "\(.dateLastActivity) | \(.name) | \(.shortUrl)"'
done
```

**สิ่งที่ต้องเก็บจาก Trello:**
- เลขเวอร์ชันล่าสุดใน List `Release Note` (เพื่อคำนวณเวอร์ชันถัดไปใน Step 4)
- รายชื่อการ์ด, เลขการ์ด (เช่น `#674`, `#675`), URL การ์ด, และรายละเอียดใน Description / Comments / Checklist

> **อ้างอิง List IDs บนบอร์ด `JHFq63IG`:**
> `Backlog`: `688072c79b8b361c4fa1df16` | `Sprint`: `688072cf8a3d0b9c41e16d30` | `WIP`: `688072d2c4274c76f735200e` | `Dev-Site`: `688072dec4744048f5c9399e` | `Testing`: `688072e4ee72291f97818d28` | `Done`: `688072e872f8fc938d2aa7bc` | `Production`: `6957df78be1eed0ed700ed1e` | `Release Note`: `688072fa1226130227b4dd0f`

---

## 🔍 Step 2: ตรวจสอบโค้ดและ PR จริงบน GitHub (`p8-altrarich-*`)

ตรวจว่าในแต่ละฝั่งมี commit อะไรที่ **นำหน้า `main`** อยู่จริง (เพื่อไม่ให้ตกหล่น หรือใส่สิ่งที่ยังไม่เคย merge เข้าไป):

### 1. ค้นหา Repo ทั้งหมดที่ขึ้นต้นด้วย `p8-altrarich`
```bash
gh repo list AD1-Copilot --limit 100 --json name,defaultBranchRef \
  --jq '.[] | select(.name | startswith("p8-altrarich")) | "\(.name) (default: \(.defaultBranchRef.name))"'
```

### 2. ฝั่ง Backend (`AD1-Copilot/p8-altrarich-backend`)
> ⚠️ Default branch ของ Backend คือ **`development`** (ไม่ใช่ `dev`)

```bash
# ดู commits ที่อยู่ใน development แต่ยังไม่อยู่ใน main
gh api "repos/AD1-Copilot/p8-altrarich-backend/compare/main...development" \
  --jq '{ahead_by, commits: [.commits[] | "\(.sha[0:7]) | \(.commit.author.date) | \(.commit.message | split("\n")[0])"]}'

# ดู PR ที่เพิ่ง merge ล่าสุด
gh pr list -R AD1-Copilot/p8-altrarich-backend --state merged --limit 15 \
  --json number,title,mergedAt,url --jq '.[] | "#\(.number) | \(.mergedAt) | \(.title) | \(.url)"'

# ดู Release Tags ล่าสุด + version.service.ts
gh api "repos/AD1-Copilot/p8-altrarich-backend/tags?per_page=10" --jq '.[].name'
```
จุดสำคัญที่ควรเช็กใน Backend ถ้าเกี่ยวข้องกับงานรอบนี้:
- `src/models/version/version.service.ts` — มีการเพิ่มเลข version ใหม่แล้วหรือยัง
- `src/constants/template.enum.ts` & `src/models/template/template.service.ts` — กรณีมี Template ใหม่ ให้เช็ก `isActive` (`true` หรือ `false`)
- `ingress.production.yaml` — กรณีมีโดเมนใหม่หรือร้านใหม่

### 3. ฝั่ง Console (3 Apps)
Repos: `p8-altrarich-frontend`, `p8-altrarich-frontend-admin`, `p8-altrarich-frontend-audit` *(base branch: `dev`)*
```bash
for repo in p8-altrarich-frontend p8-altrarich-frontend-admin p8-altrarich-frontend-audit; do
  echo "=== $repo ==="
  gh api "repos/AD1-Copilot/$repo/compare/main...dev" \
    --jq '{ahead_by, commits: [.commits[] | "\(.sha[0:7]) | \(.commit.message | split("\n")[0])"]}'
  gh pr list -R "AD1-Copilot/$repo" --state merged --limit 10 \
    --json number,title,mergedAt,url --jq '.[] | "  PR #\(.number): \(.title) (\(.url))"'
done
```

### 4. ฝั่ง Player Templates (`p8-altrarich-master-template-v2-*-theme`)
```bash
for repo in $(gh repo list AD1-Copilot --limit 100 --json name --jq '.[] | select(.name | startswith("p8-altrarich-master-template-v2-") and endswith("-theme")) | .name'); do
  ahead=$(gh api "repos/AD1-Copilot/$repo/compare/main...dev" --jq '.ahead_by' 2>/dev/null)
  if [ "$ahead" != "0" ] && [ -n "$ahead" ]; then
    echo "=== $repo (ahead of main by $ahead commits) ==="
    gh api "repos/AD1-Copilot/$repo/compare/main...dev" \
      --jq '.commits[] | "  \(.sha[0:7]) | \(.commit.message | split("\n")[0])"'
  fi
done
```
> หากมีการแก้ไข Submodules กลาง (`p8-altrarich-master-template-v2-global-module-*`) ให้เช็ก PR/commit ใน global module เหล่านั้นประกอบด้วย

---

## ⚖️ Step 3: Cross-Check ช่องว่างและความเสี่ยง (Gap & Risk Audit)

ก่อนเขียนร่าง Release Note ให้เปรียบเทียบผลจาก Step 1 (Trello) และ Step 2 (GitHub) เสมอ:

| สิ่งที่ต้องตรวจ | ถ้าไม่ตรงกันให้ทำอย่างไร |
|---|---|
| การ์ดอยู่ `Done` แต่ **หา Repo/PR ใน GitHub ไม่เจอ** | แจ้งทีม/PO ชัดเจนว่าไม่พบ repo/PR ภายใต้ `p8-altrarich-*` และห้ามเขียนชื่อ repo เดาเอง |
| โค้ด merge เข้า `dev`/`development` แล้ว แต่ **การ์ดยังค้างอยู่ `Sprint` / `WIP`** | แจ้งให้ผู้รับผิดชอบตรวจสถานะการ์ด หรือถามว่าจะรวมเข้า Release รอบนี้หรือไม่ |
| Backend เพิ่ม Template ใหม่ แต่ตั้ง `isActive: false` | ต้องเขียนเตือนในหัวข้อ **Deployment Precautions** เสมอ |
| Backend `version.service.ts` ยังไม่มีเวอร์ชันใหม่ | เตือนทีม/Release ให้เพิ่มเลขเวอร์ชันก่อนติด Tag บน `main` |
| มีการเปลี่ยนภาพ/Assets, Domain, DB Schema, Env/Secret | ระบุขั้นตอน Post-Deploy เช่น Purge Cloudflare Cache, Run Migration, ตั้ง Secret, Reset 2FA |

---

## ✍️ Step 4: กำหนดเลข Version และเขียน Draft Release Note

### หลักการตั้งเลข Version (SemVer)
- **Patch (`vX.Y.Z+1`):** แก้บั๊กเล็ก, ปรับข้อความ/ภาพ/config, อัปเดต domain/ingress โดยไม่มีฟีเจอร์ใหญ่
- **Minor (`vX.Y+1.0`):** เพิ่ม Template ใหม่, เพิ่ม Payment/Game Gateway ใหม่, หรือเพิ่มฟีเจอร์ใหม่ให้ผู้เล่น/แอดมิน
- **Major (`vX+1.0.0`):** ปรับโครงสร้างระบบใหญ่หรือเปลี่ยน Architecture

> ⚠️ หาก User/PO ยังไม่ระบุเลขเวอร์ชันชัดเจน **ให้เสนอทางเลือกและถามยืนยันก่อนเสมอ**

### โครงสร้างมาตรฐาน Release Note ของ AltraRich

ใช้รูปแบบเดียวกับการ์ดใน List `Release Note`:

```markdown
# 🚀 Release Notes

V.<VERSION> <DD/MM/YYYY>

🌟 **New Features**

- **[Player | Console | Super Admin | BE] <ชื่อฟีเจอร์> (#<เลขการ์ด>, PR #<เลขPR>):** <อธิบายสั้นกระชับว่าเพิ่มอะไร ใช้ทำอะไร>

🔄 **Enhancements & UX Improvements**

- **[<Scope>] <สิ่งที่ปรับปรุง> (#<เลขการ์ด>, PR #<เลขPR>):** <อธิบายผลลัพธ์ที่ผู้ใช้/แอดมินได้รับ>

🐞 **Bug Fixes & Security Optimizations**

- **[<Scope>] <ปัญหาที่แก้> (#<เลขการ์ด>, PR #<เลขPR>):** <อธิบายสาเหตุและผลหลังแก้>

📦 **Repositories & Branch Targets (v<VERSION>)**

1. **Backend (`AD1-Copilot/p8-altrarich-backend`):** `development` ➔ `main` *(<N> commits: PR #...)*
2. **Console (`AD1-Copilot/p8-altrarich-frontend[-admin|-audit]`):** `dev` ➔ `main` *(<N> commits)*
3. **Player Themes (`AD1-Copilot/p8-altrarich-master-template-v2-<theme>-theme`):** `dev` ➔ `main` *(<N> commits)*

⚠️ **Deployment Precautions & Post-Deploy Actions**

1. **<หัวข้อข้อควรระวัง>:** <ขั้นตอนที่ต้องทำก่อน/หลัง Deploy จริง เช่น Activation flag, `version.service.ts`, Migration, Secrets, Cache Purge>
```

*(หัวข้อใดไม่มีรายการในรอบนั้น เช่น รอบนี้ไม่มี Bug Fix สามารถตัดหัวข้อนั้นออกได้ ไม่ต้องใส่บรรทัดว่าง)*

---

## 🚦 Step 5: Confirmation Gate (จุดตรวจก่อนบันทึกลง Trello)

ก่อนสร้างการ์ดจริงลง Trello ต้องแสดงให้ PO / ผู้สั่งตรวจสอบก่อนเสมอ:
1. **Draft Release Note ฉบับเต็ม** (พร้อมเลขเวอร์ชันและวันที่)
2. **รายการลิงก์สำหรับ Checklist** (Trello Card URLs + GitHub PR URLs ที่เกี่ยวข้องทั้งหมด)
3. **รายการ Gaps / ข้อสงสัย** ที่ตรวจสอบไม่พบใน GitHub หรือสถานะการ์ดที่ไม่ตรงกัน

รอคำยืนยันจากผู้สั่ง (เช่น "โอเค เพิ่มลง Trello ได้เลย") ก่อนทำ Step 6

---

## 🚀 Step 6: สร้างการ์ด Release Note บน Trello และตรวจสอบกลับ

เมื่อผู้สั่งอนุมัติแล้ว ให้สร้างการ์ดชื่อ `Release version <VERSION>` ที่ตำแหน่งบนสุด (`pos=top`) ของ List **Release Note** (`688072fa1226130227b4dd0f`) พร้อม Checklist รวมลิงก์การ์ดและ PR ที่เกี่ยวข้อง:

```bash
KEY=$(security find-generic-password -a trello-altrarich -s trello-api -w)
TOKEN=$(security find-generic-password -a trello-altrarich -s trello-token -w)

# แนะนำให้สร้างผ่าน Node/JSON file ชั่วคราวเพื่อเลี่ยงปัญหา shell escaping ของ Markdown
# 1) POST https://api.trello.com/1/cards?key=$KEY&token=$TOKEN
#    body: { "idList": "688072fa1226130227b4dd0f", "name": "Release version <VERSION>", "desc": "<MARKDOWN>", "pos": "top" }
# 2) POST https://api.trello.com/1/cards/<CARD_ID>/checklists?key=$KEY&token=$TOKEN
#    body: { "name": "Checklist" }
# 3) POST https://api.trello.com/1/checklists/<CHECKLIST_ID>/checkItems?key=$KEY&token=$TOKEN
#    body: { "name": "<TRELLO_CARD_URL หรือ GITHUB_PR_URL>" }
```

### Verification (บังคับทำหลังสร้างการ์ด)
ดึงข้อมูลการ์ดที่เพิ่งสร้างกลับมาเช็กว่า:
- `idList` เป็น `688072fa1226130227b4dd0f` (`Release Note`)
- `name` ตรงรูปแบบ `Release version <VERSION>`
- `checkItems` ครบทุกการ์ดและทุก PR
- ส่งลิงก์ `shortUrl` ของการ์ด Release Note ให้ทีมนำไปใช้งานต่อได้ทันที
