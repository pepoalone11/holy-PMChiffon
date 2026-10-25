---
name: fa-expense-record
description: "FlowAccount บันทึกชำระเงินค่าใช้จ่าย (FA-บันทึกค่าใช้จ่าย). รองรับ Dual Mode (FlowAccount Cloud + Local Replicated Engine), ดำเนินการตรวจสอบบิล SPX Express/Shopee/Lazada/TikTok, คัดกรอง Username/Seller ID (sahatool -> SAHATOOLS. (Shopee), anucha070838 -> AB (Shopee), Lazada -> LAZADA, TikTok -> TikTok Shop), รัน Batch Payment Macro ความเร็วสูงพร้อม On-Screen Alert และ Circuit Breaker ตัดวงจรฉุกเฉิน. Triggers on FA-บันทึกค่าใช้จ่าย, /fa-expense, บันทึกค่าใช้จ่าย, หรือ flowaccount ค่าใช้จ่าย."
---

# FA-บันทึกค่าใช้จ่าย — FlowAccount Expense Payment Automation & Replicated Engine

## 🎯 ภาพรวมและหน้าที่ (Overview & Objective)
Skill นี้ถูกออกแบบมาเพื่อจัดการและบันทึกชำระเงินเอกสารค่าใช้จ่าย (**Expenses**) ที่ผ่านการอนุมัติแล้ว โดยตรวจสอบความถูกต้องของใบเสร็จแนบ (Receipt Attachment) ก่อนบันทึกชำระเงินเสมอ เพื่อความแม่นยำทางบัญชีและการเงินสูงสุด 100% รองรับทั้งระบบ **FlowAccount Cloud Advance** (`https://advance.flowaccount.com/.../expenses`) และ **Local Replicated Engine** (`/Users/teerawat/flowaccount`)

---

## 🔒 กฎเหล็กด้านความปลอดภัยและการเงิน (Strict Financial Safety Rules)

1. **ห้ามเดาคำตอบเด็ดขาด (Zero Guessing Rule)**:
   - หากตรวจไม่พบข้อมูล หรือไม่มั่นใจในตัวเลข/Username/Seller **ห้ามทำการบันทึกชำระเงินเด็ดขาด**
   - ตอบตามตรงว่าไม่รู้ และหยุดเพื่อสอบถามผู้ใช้
2. **เงื่อนไขหยุดการทำงานฉุกเฉิน (Circuit Breaker Emergency Stop — ขึ้น Alert สีแดงค้างไว้)**:
   - ตรวจพบ Username อื่นที่ **ไม่อยู่ใน Mapping Table** ➔ **หยุดทำงานทันที**
   - ไม่มีรูปใบเสร็จแนบในระบบ (Empty Thumbnail / No Attachment) ➔ **หยุดทำงานทันที**
   - รูปภาพเสียหาย โหลดไม่ขึ้น หรือตัวอักษรเบลอจน OCR อ่าน Username ไม่ได้ ➔ **หยุดทำงานทันที**
   - เลขที่เอกสารใน Modal ไม่ตรงกับ Serial Number ที่กำลังประมวลผล ➔ **หยุดทำงานทันที**
3. **การแสดงสถานะสดบนหน้าจอ (Live On-Screen Alert Banner)**:
   - กำลังบันทึกชำระเงิน: แสดง Alert สีฟ้า (`#2196F3`)
   - บันทึกชำระสำเร็จ: แสดง Alert สีเขียว (`#4CAF50`)
   - พบข้อผิดพลาดหรือตัดวงจร: แสดง Alert สีแดง (`#F44336`) ค้างไว้บนหน้าจอ

---

## 📋 ตารางคู่บัญชีชำระเงิน (Account & Channel Mapping Table)

| Username ในบิล | Seller ID ในบิล | ประเภทใบเสร็จ | ช่องทางชำระเงิน (Dropdown 1) | ประเภท (Dropdown 2) | ช่องทางชำระ (Dropdown 3) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`sahatool`** | `1251449255` | SPX Express / Shopee | **ช่องทางอื่นๆ** | **ร้านค้าออนไลน์ (Online shop/E-Commerce)** | **`SAHATOOLS. (Shopee)`** |
| **`anucha070838`** | `31650165` | SPX Express / Shopee | **ช่องทางอื่นๆ** | **ร้านค้าออนไลน์ (Online shop/E-Commerce)** | **`AB (Shopee)`** |
| **`Lazada`** (หรือ Lazada Limited) | - | Lazada Tax Invoice | **ช่องทางอื่นๆ** | **ร้านค้าออนไลน์ (Online shop/E-Commerce)** | **`LAZADA`** |
| **`TikTok Shop`** (TikTok Shop Ltd.) | - | TikTok Shop Tax Invoice / Receipt | **ช่องทางอื่นๆ** | **ร้านค้าออนไลน์ (Online shop/E-Commerce)** | **`TikTok Shop`** |
| **`Thai Happy Logistics`** | - | Thai Happy Logistics Receipt | **ช่องทางอื่นๆ** | **ร้านค้าออนไลน์ (Online shop/E-Commerce)** | **`TikTok Shop`** |
| *อื่นๆ หรือไม่พบบิล* | *ไม่ตรง* | - | 🛑 **ห้ามบันทึก** | 🛑 **หยุดทำงานทันที** | 🛑 **แจ้งผู้ใช้เพื่อขอคำยืนยัน** |

---

## 💻 ชุดสคริปต์อัตโนมัติ (Automation Scripts Reference)

### 1. Alert Banner Helper (`window.showAutoAlert`)
```javascript
window.showAutoAlert = function(msg, color = '#2196F3') {
  let box = document.getElementById('auto-alert-box');
  if (!box) {
    box = document.createElement('div');
    box.id = 'auto-alert-box';
    box.style.cssText = 'position:fixed; top:20px; left:50%; transform:translateX(-50%); z-index:999999; padding:12px 24px; border-radius:8px; font-weight:bold; font-size:16px; color:#fff; box-shadow:0 4px 12px rgba(0,0,0,0.3); transition:all 0.3s ease; pointer-events:none; font-family:sans-serif;';
    document.body.appendChild(box);
  }
  box.innerText = msg;
  box.style.backgroundColor = color;
  box.style.display = 'block';
  if (!msg.startsWith('🛑')) setTimeout(() => { box.style.display = 'none'; }, 4000);
};
```

### 2. บันทึกชำระเงินรายใบ (`window.processExpensePayment`)
```javascript
window.processExpensePayment = async function(expectedSerial, channelName) {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  
  // 1. ค้นหาแถวในตาราง
  const rows = Array.from(document.querySelectorAll('datatable-body-row'));
  const row = rows.find(r => r.innerText.includes(expectedSerial));
  if (!row) return { success: false, error: 'Row not found: ' + expectedSerial };
  
  if (window.showAutoAlert) {
    window.showAutoAlert('กำลังบันทึกชำระเงิน ' + expectedSerial + ' (' + channelName + ')...', '#2196F3');
  }
  
  // 2. เปิด Dropdown Actions
  const arrow = row.querySelector('[data-test="action-dropdown-arrow"]') || row.querySelector('.dropdown-toggle');
  if (!arrow) return { success: false, error: 'Dropdown arrow not found' };
  arrow.click();
  await sleep(400);
  
  // 3. คลิก receiptPayment
  const payOption = row.querySelector('[data-testid="receiptPayment"]') ||
                    Array.from(document.querySelectorAll('.dropdown-menu.show li, .status-dropdown-menu li'))
                         .find(el => el.innerText && el.innerText.includes('ชำระเงิน'));
  if (!payOption) return { success: false, error: 'receiptPayment option not found' };
  payOption.click();
  await sleep(1500);
  
  // 4. ตรวจสอบ Modal
  const modal = document.querySelector('.payment-modal.show') || document.querySelector('.payment-modal');
  if (!modal) return { success: false, error: 'Payment modal not found' };
  if (!modal.innerText.includes(expectedSerial)) {
    return { success: false, error: 'Modal serial mismatch: ' + expectedSerial };
  }
  
  // 5. เลือก "ช่องทางอื่นๆ"
  const dd0 = modal.querySelector('.mpc-row__method');
  if (!dd0 || !dd0.shadowRoot) return { success: false, error: 'dd0 method shadowRoot missing' };
  const trig0 = dd0.shadowRoot.querySelector('.p-dropdown-trigger') || dd0.shadowRoot.querySelector('.p-dropdown');
  trig0.click();
  await sleep(400);
  const item0 = Array.from(dd0.shadowRoot.querySelectorAll('.p-dropdown-item, li')).find(el => el.innerText && el.innerText.includes('ช่องทางอื่นๆ'));
  if (!item0) return { success: false, error: 'ช่องทางอื่นๆ not found' };
  item0.click();
  await sleep(700);
  
  // 6. เลือก "ร้านค้าออนไลน์ (Online shop/E-Commerce)"
  const mpcHeader = modal.querySelector('.mpc-row__header');
  const mpcRow = mpcHeader.parentElement;
  let dropdowns = Array.from(mpcRow.querySelectorAll('flowaccount-fa-dropdown'));
  const dd1 = dropdowns[1];
  if (!dd1 || !dd1.shadowRoot) return { success: false, error: 'dd1 type shadowRoot missing' };
  const trig1 = dd1.shadowRoot.querySelector('.p-dropdown-trigger') || dd1.shadowRoot.querySelector('.p-dropdown');
  trig1.click();
  await sleep(400);
  const item1 = Array.from(dd1.shadowRoot.querySelectorAll('.p-dropdown-item, li')).find(el => el.innerText && el.innerText.includes('ร้านค้าออนไลน์'));
  if (!item1) return { success: false, error: 'ร้านค้าออนไลน์ not found' };
  item1.click();
  await sleep(700);
  
  // 7. เลือก Target Channel (เช่น 'SAHATOOLS. (Shopee)' หรือ 'AB (Shopee)')
  dropdowns = Array.from(mpcRow.querySelectorAll('flowaccount-fa-dropdown'));
  const dd2 = dropdowns[2];
  if (!dd2 || !dd2.shadowRoot) return { success: false, error: 'dd2 channel shadowRoot missing' };
  const trig2 = dd2.shadowRoot.querySelector('.p-dropdown-trigger') || dd2.shadowRoot.querySelector('.p-dropdown');
  trig2.click();
  await sleep(400);
  const item2 = Array.from(dd2.shadowRoot.querySelectorAll('.p-dropdown-item, li')).find(el => el.innerText && el.innerText.includes(channelName));
  if (!item2) return { success: false, error: 'Channel ' + channelName + ' not found' };
  item2.click();
  await sleep(600);
  
  // 8. กดปุ่มบันทึก
  const saveBtn = document.querySelector('#add-payment-btn');
  if (!saveBtn) return { success: false, error: '#add-payment-btn not found' };
  saveBtn.click();
  
  await sleep(2000);
  if (window.showAutoAlert) {
    window.showAutoAlert('✅ บันทึกชำระเงิน ' + expectedSerial + ' สำเร็จแล้ว', '#4CAF50');
  }
  return { success: true, serial: expectedSerial };
};
```

### 3. Smart In-Browser Batch Payment Macro (`window.runExpensePaymentBatch`)
```javascript
window.runExpensePaymentBatch = async function(paymentPlanList) {
  // paymentPlanList = [ { serial: 'EXP003126', channel: 'SAHATOOLS. (Shopee)' }, ... ]
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const results = [];
  
  for (let i = 0; i < paymentPlanList.length; i++) {
    const item = paymentPlanList[i];
    if (window.showAutoAlert) {
      window.showAutoAlert(`[${i+1}/${paymentPlanList.length}] กำลังบันทึกชำระเงิน ${item.serial} (${item.channel})...`, '#2196F3');
    }
    
    const res = await window.processExpensePayment(item.serial, item.channel);
    results.push(res);
    if (!res.success) {
      if (window.showAutoAlert) {
        window.showAutoAlert(`🛑 ตัดวงจรฉุกเฉิน: เกิดข้อผิดพลาดที่ ${item.serial} (${res.error})`, '#F44336');
      }
      break;
    }
    await sleep(1500);
  }
  return results;
};
```

---

## 🚀 การใช้งานร่วมกับ Local Replicated Engine (CLI Mode)

สามารถบันทึกชำระเงินและตัดยอดบัญชีในระบบ Local Engine:

```bash
# บันทึกชำระเงินเอกสาร EXP003126 เข้าช่องทาง SAHATOOLS. (Shopee)
cd /Users/teerawat/flowaccount && node src/cli.ts pay EXP003126 "SAHATOOLS. (Shopee)"

# ตรวจสอบรายการและสถานะหลังชำระเงิน
cd /Users/teerawat/flowaccount && node src/cli.ts list
```
