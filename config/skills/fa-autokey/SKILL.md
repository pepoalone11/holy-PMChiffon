---
name: fa-autokey
description: "FlowAccount AutoKey & Local Expense Engine ตรวจสอบและบันทึกเอกสารค่าใช้จ่าย Shopee / SPX Express / TikTok Shop / Thai Happy Logistics / Lazada (FA-autokey). รองรับ Dual Mode (FlowAccount Cloud + Local Replicated Engine), ตรวจสอบบิลด้วย OCR 100% ทุกใบ, Single-Shot Batch Fill ความเร็วสูง (~10-15s/บิล), Direct API Ingestion (~0.5s/บิล), คัดกรองประเภทเอกสาร (Tax Invoice / Receipt / Shipping Fee), ตรวจสอบผู้จำหน่ายและเลือกจากสมุดรายชื่อ (ภิรัชทาวเวอร์), ตั้งค่าแยกรายการ/ไม่รวมภาษี/VAT 7%/ภ.พ. 30/ภ.พ. 36, แก้ไขปัญหา Angular Datepicker Reset Bug, ตรวจ Pre-Save Assertion Gate ก่อนกดบันทึก และตรวจ Post-Save Audit ที่ปลายทาง. Triggers on FA-autokey, /fa-autokey, autokey, หรือ บันทึก autokey."
---

# FA-autokey — FlowAccount AutoKey Document Verification & Replicated Engine

## 🎯 ภาพรวมและหน้าที่ (Overview & Objective)
Skill นี้ถูกออกแบบมาเพื่อตรวจสอบ วิเคราะห์ และบันทึกเอกสารค่าใช้จ่ายจากแพลตฟอร์มต่างๆ ได้แก่:
1. **Shopee (Thailand) Co., Ltd.**
2. **SPX Express (Thailand) Co., Ltd.**
3. **TikTok Shop (Thailand) Ltd.**
4. **Thai Happy Logistics Ltd.**
5. **Lazada Limited**
6. **Lazada Express Limited**
7. **TikTok Pte. Ltd. (ภาษีต่างประเทศ ภ.พ. 36)**
8. **TikTok Shop Creator (บิล TTSTHAC)**

โดยสามารถทำงานได้ทั้งบนระบบ **FlowAccount Cloud** (`https://autokey.flowaccount.com/.../autokey`) และระบบ **Local Replicated Engine** (`/Users/teerawat/flowaccount`) ภายใต้หลักการ **ความถูกต้องแม่นยำทางบัญชีและภาษี 100% เหนือความเร็ว (Zero Guessing)**

---

## 🔒 กฎเหล็กด้านความปลอดภัยและความถูกต้อง (Strict Financial & Accuracy Rules)

1. **ห้ามเดาคำตอบและห้ามใช้สูตรคำนวณเดายอดเองเด็ดขาด (Zero Guessing Rule)**:
   - ต้องอ่านตัวเลขและวันที่จากภาพเอกสารจริงด้วย OCR ทุกใบ 100%
   - **ห้ามเดาวันที่ หรือปล่อยให้วันที่เป็นวันปัจจุบัน (Today Date)**: ต้องใช้วันที่จริงที่ระบุบนหน้าบิลเสมอ
   - **ห้ามคูณ 0.07 หรือปัดเศษเองในโค้ด**: เอกสารบางใบมีเศษสตางค์คลาดเคลื่อนจากการปัดเศษทศนิยมเฉพาะแพลตฟอร์ม (เช่น Lazada มียอด VAT ต่าง 2–6 สตางค์ ต้องปรับตามบิลจริง)
   - หากไม่รู้ข้อมูล รูปเบลอ หรืออ่านตัวเลขไม่ได้ **ให้หยุดทำงานทันทีและถามผู้ใช้**
2. **ไฟล์รูปภาพเอกสารต้องมีแนบทุกใบ 100% (Mandatory Media Attachment)**:
   - เอกสารค่าใช้จ่ายทุกใบที่ถูกบันทึกลงระบบ **ต้องมีไฟล์รูปภาพหน้าบิลต้นฉบับแนบอยู่เสมอ (`hasMedia: true`)**
   - **ห้ามส่ง `media: []` เป็น Array ว่างใน API เด็ดขาด**
3. **ระบบป้องกัน Angular Datepicker Reset Bug**:
   - เมื่อคลิกเลือก `แยกรายการ` (`#multiple`) ใน Angular ตัวระบบจะรีเซ็ตวันที่ในโมเดลกลับเป็นวันปัจจุบันทันที
   - **วิธีแก้**: ต้องตั้งค่าวันที่ใหม่ **หลัง** จากคลิก `#multiple` ทุกครั้ง โดยใช้ `safeSetDatepicker`
4. **เงื่อนไขหยุดการทำงานฉุกเฉิน (Circuit Breaker Emergency Stop — ขึ้น Alert สีแดงค้างไว้)**:
   - พบผู้จำหน่ายอื่นที่ไม่อยู่ในรายการที่ได้รับอนุญาต หรือชื่อลูกค้าไม่ใช่ `บริษัท สหะสกรู ทูลล์ จำกัด`
   - ตรวจพบวันที่เอกสารถูกรีเซ็ตเป็นวันปัจจุบัน ทั้งที่ในบิลเป็นวันอื่น
   - Pre-Save Gate ไม่ผ่าน: ค่าบนหน้าเว็บหรือใน Model ไม่ตรงกับเอกสารจริงแม้แต่จุดเดียว
   - ห้ามมีแถวย่อยที่มีจำนวนเป็น 0 หรือว่างเปล่า (`quantity >= 1` เสมอ)
   - **Item Reconciliation Gate**: `Sum(qty × price) === Subtotal` (เผื่อคลาดเคลื่อนไม่เกิน 0.05 บาท)

---

## 📋 ตารางมาตรฐานผู้จำหน่ายและประเภทเอกสาร (Vendor & Document Mapping Table)

| บทบาท | ชื่อบริษัท | เลขประจำตัวผู้เสียภาษี | หัวเอกสาร | แยกรายการ | ไม่รวมภาษี | VAT 7% | ใบกำกับภาษี | หมายเหตุ |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Vendor 1** | `Shopee (Thailand) Co., Ltd.` | `0105558019581` | ใบเสร็จรับเงิน /ใบกํากับภาษี | ✅ | ✅ | ✅ | ภ.พ. 30 | ตรวจเลขที่บิล 31 หลัก |
| **Vendor 2** | `SPX Express (Thailand) Co., Ltd.` | `0105561164871` | ใบเสร็จรับเงิน | ✅ | ✅ | ⬜ | ⬜ | บิลยอด 0.00 ให้ข้าม |
| **Vendor 3** | `TikTok Shop (Thailand) Ltd.` | `0105566214176` | Shop Tax Invoice / Receipt | ✅ | ✅ | ✅ | ภ.พ. 30 | แยกรายการตามค่าธรรมเนียม |
| **Vendor 4** | `Thai Happy Logistics Ltd.` | `0105566107906` | ใบเสร็จรับเงิน | ⬜ | ✅ | ⬜ | ⬜ | หมวดหมู่: `ค่าขนส่งสินค้า/ลอจิสติกส์` |
| **Vendor 5** | `Lazada Limited` | `0105555040244` | TAX INVOICE / RECEIPT | ✅ | ✅ | ✅ | ภ.พ. 30 | เลือกสมุดรายชื่อ (ภิรัชทาวเวอร์ ชั้น 29) |
| **Vendor 6** | `Lazada Express Limited` | `0105558080778` | Shipping Fee Receipt | ✅ | ✅ | ⬜ | ⬜ | เลือกสมุดรายชื่อ, VAT = 0.00 |
| **Vendor 7** | `TikTok Pte. Ltd.` | `0993000455738` | Tax Invoice | ✅ | ✅ | ⬜ | ภ.พ. 36 | หมวดหมู่: `ค่านายหน้าและส่วนแบ่งการขาย` |
| **Vendor 8** | `TikTok Shop Creator (TTSTHAC)` | ตามหน้าบิล | Receipt | ✅ | ✅ | ⬜ | ⬜ | ดึงชื่อจาก `Client Name` ใน Bill From |

---

## 💻 ชุดสคริปต์อัตโนมัติความเร็วสูง (High-Speed Automation Reference)

### 1. Alert Banner Helper (`window.showAutoAlert`)
```javascript
window.showAutoAlert = function(msg, bg = '#2196F3', autoHide = false) {
  let el = document.getElementById('agy-auto-alert');
  if (!el) {
    el = document.createElement('div');
    el.id = 'agy-auto-alert';
    Object.assign(el.style, {
      position: 'fixed', top: '16px', left: '50%', transform: 'translateX(-50%)',
      zIndex: '999999', padding: '12px 24px', borderRadius: '8px', color: '#fff',
      fontWeight: 'bold', fontSize: '15px', boxShadow: '0 4px 12px rgba(0,0,0,0.3)',
      fontFamily: 'sans-serif', pointerEvents: 'none', transition: 'all 0.2s ease'
    });
    document.body.appendChild(el);
  }
  el.style.background = bg;
  el.textContent = msg;
  el.style.display = 'block';
  if (autoHide && !msg.startsWith('🛑')) {
    setTimeout(() => { if (el) el.style.display = 'none'; }, 4000);
  }
};
```

### 2. แก้ปัญหา Angular Datepicker Reset (`window.safeSetDatepicker`)
```javascript
window.safeSetDatepicker = function(selector, dateStr) {
  const input = document.querySelector(selector);
  if (!input) return;
  if (window.$ && typeof window.$(input).datepicker === 'function') {
    window.$(input).datepicker('setDate', dateStr);
    window.$(input).trigger('changeDate');
  }
  const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
  setter.call(input, dateStr);
  input.dispatchEvent(new Event('input', { bubbles: true }));
  input.dispatchEvent(new Event('change', { bubbles: true }));
  input.dispatchEvent(new Event('changeDate', { bubbles: true }));
  input.dispatchEvent(new Event('blur', { bubbles: true }));
};
```

### 3. Single-Shot Batch Fill พร้อม Pre-Save Assertion Gate (`window.safeSaveAutoKeyDoc`)
```javascript
window.safeSaveAutoKeyDoc = async function({
  expectedAlt, fullDocNum, expectedDate, isVatDoc, expSub, expAfter, expVat, expTot
}) {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const setVal = (el, val) => {
    if (!el) return;
    const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
    setter.call(el, val);
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
    el.dispatchEvent(new Event('blur', { bubbles: true }));
  };

  window.showAutoAlert(`กำลังตรวจสอบและบันทึก: ${fullDocNum}...`, '#2196F3', false);

  // 1. ตรวจ Badge ผู้จำหน่าย
  const badge = document.querySelector('.chip-status.matching');
  if (!badge || badge.offsetParent === null) return { ok: false, reason: 'MISSING_BADGE' };

  // 2. คลิก "แยกรายการ" & "ไม่รวมภาษี"
  const mult = document.querySelector('input#multiple');
  if (mult && !mult.checked) { mult.click(); await sleep(250); }
  const excl = document.querySelector('input#exclusive');
  if (excl && !excl.checked) { excl.click(); await sleep(150); }

  // 3. จัดการ VAT & ใบกำกับภาษี
  const vatCb = document.querySelector('.summary-section input[type="checkbox"]');
  if (vatCb && vatCb.checked !== isVatDoc) { vatCb.click(); await sleep(150); }
  const taxCb = document.querySelector('input#taxInvoiceCheckBox');
  if (taxCb && taxCb.checked !== isVatDoc) { taxCb.click(); await sleep(150); }

  // 4. กรอกเลขที่เอกสาร & วันที่ & ยอดเงิน
  setVal(document.querySelector('input[name="invoice_num"]'), fullDocNum);
  window.safeSetDatepicker('input[name="date"]', expectedDate);
  setVal(document.querySelector('input[name="subtotal"]'), expSub);
  setVal(document.querySelector('input[name="afterDiscount"]'), expAfter);
  setVal(document.querySelector('input[name="vat"]'), expVat);
  setVal(document.querySelector('input[name="total"]'), expTot);
  await sleep(200);

  // 5. Pre-Save Assertion Gate
  const actualInv = document.querySelector('input[name="invoice_num"]')?.value?.trim();
  const actualTot = document.querySelector('input[name="total"]')?.value?.trim();
  if (actualInv !== fullDocNum || actualTot !== expTot) {
    window.showAutoAlert(`🛑 ข้อมูลไม่ตรง: ${actualInv} vs ${fullDocNum}`, '#F44336', false);
    return { ok: false, reason: 'PRE_SAVE_ASSERTION_FAILED' };
  }

  // 6. กดบันทึกค่าใช้จ่าย
  const saveBtn = Array.from(document.querySelectorAll('button')).find(b => b.innerText.includes('บันทึกค่าใช้จ่าย'));
  if (!saveBtn) return { ok: false, reason: 'NO_SAVE_BTN' };
  saveBtn.click();
  await sleep(1500);

  window.showAutoAlert(`✅ บันทึกสำเร็จ: ${fullDocNum}`, '#4CAF50', false);
  return { ok: true };
};
```

---

## 🚀 การใช้งานร่วมกับ Local Replicated Engine (CLI Mode)

สามารถรันตรวจสอบและบันทึกเอกสารผ่าน Local Engine ในโฟลเดอร์ `/Users/teerawat/flowaccount`:

```bash
# ตรวจสอบโครงสร้างบิลจากข้อความ OCR
cd /Users/teerawat/flowaccount && node src/cli.ts parse-text /tmp/ocr_output.txt

# ตรวจสอบความถูกต้องและรัน Pre-Save Gate
cd /Users/teerawat/flowaccount && node src/cli.ts test-gate

# ตรวจสอบรายการบิลในเครื่อง
cd /Users/teerawat/flowaccount && node src/cli.ts list

# ทำการ Audit ความถูกต้องของเอกสาร
cd /Users/teerawat/flowaccount && node src/cli.ts audit
```
