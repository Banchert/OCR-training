# 🔑 HuggingFace Token Setup Guide

**แก้ปัญหา 401 Unauthorized ด้วย HuggingFace Token**

---

## ❌ ปัญหาที่พบ

```
401 Client Error: Unauthorized for url: https://huggingface.co/...
Invalid credentials in Authorization header
```

**สาเหตุ:** HuggingFace ต้องการ authentication สำหรับการดาวน์โหลดโมเดล

---

## 🔑 วิธีแก้: สร้าง HuggingFace Token

### ขั้นตอนที่ 1: สร้าง Account

1. **ไปที่:** https://huggingface.co/
2. **คลิก:** "Sign Up" (ถ้ายังไม่มี account)
3. **กรอกข้อมูล:**
   - Email
   - Username  
   - Password
4. **Verify email** ตามที่ได้รับ

### ขั้นตอนที่ 2: สร้าง Access Token

1. **Login** เข้า HuggingFace
2. **คลิก** รูปโปรไฟล์ (มุมขวาบน)
3. **เลือก** "Settings"
4. **คลิก** "Access Tokens" (ซ้ายมือ)
5. **คลิก** "New token"

### ขั้นตอนที่ 3: ตั้งค่า Token

**Token Settings:**
- **Name:** `OCR_Project` (หรือชื่ออื่นที่จำได้)
- **Type:** `Read` (เพียงพอสำหรับดาวน์โหลด)
- **Repositories:** `All` (หรือเลือกเฉพาะ)

**คลิก:** "Generate a token"

### ขั้นตอนที่ 4: Copy Token

1. **Copy token** ที่แสดงขึ้นมา
2. **เก็บไว้ปลอดภัย** (จะไม่แสดงอีก)
3. **Format:** `hf_xxxxxxxxxxxxxxxxxxxxxxxxxx`

---

## 🚀 วิธีใช้ Token

### Method 1: ใช้ผ่าน Script ✅ แนะนำ

**รันสคริปต์:**
```bash
.\venv\Scripts\python.exe fix_huggingface_auth.py
```

**เลือก:** `[1] Create HuggingFace token`

**Paste token** เมื่อถูกถาม

### Method 2: ตั้งค่าด้วยมือ

**Windows Command:**
```cmd
set HUGGINGFACE_HUB_TOKEN=hf_your_token_here
set HF_TOKEN=hf_your_token_here
```

**PowerShell:**
```powershell
$env:HUGGINGFACE_HUB_TOKEN="hf_your_token_here"
$env:HF_TOKEN="hf_your_token_here"
```

### Method 3: สร้าง .env File

**สร้างไฟล์:** `.env`

**เนื้อหา:**
```
HUGGINGFACE_HUB_TOKEN=hf_your_token_here
HF_TOKEN=hf_your_token_here
```

---

## 🧪 ทดสอบ Token

### ผ่าน Script

**สคริปต์จะทดสอบอัตโนมัติ:**
- ✅ Token ใช้งานได้
- ✅ เชื่อมต่อ HuggingFace ได้
- ✅ ดาวน์โหลดโมเดลได้

### ทดสอบด้วยมือ

```python
from huggingface_hub import HfApi

api = HfApi(token="hf_your_token_here")
user_info = api.whoami()
print(f"User: {user_info['name']}")
```

---

## 📥 ดาวน์โหลดโมเดล

### หลังตั้งค่า Token แล้ว

**รันสคริปต์:**
```bash
.\venv\Scripts\python.exe fix_huggingface_auth.py
```

**หรือใช้ RUN.bat:**
```bash
RUN.bat → [6] Download Model
```

**โมเดลที่จะดาวน์โหลด:**
- Qwen/Qwen2-VL-2B-Instruct
- Qwen/Qwen2.5-VL-2B-Instruct

**เวลาที่ใช้:** ~10-30 นาที

---

## 🔧 Troubleshooting

### Token ไม่ทำงาน

**ตรวจสอบ:**
1. **Format ถูกต้อง:** ต้องขึ้นต้นด้วย `hf_`
2. **Type เป็น Read:** ไม่ใช่ Write
3. **ไม่หมดอายุ:** ตรวจสอบ expiration
4. **Copy ครบ:** token ยาวประมาณ 37 ตัวอักษร

### ยังดาวน์โหลดไม่ได้

**ลองวิธีอื่น:**
1. **เปลี่ยน network:** ใช้ VPN
2. **ลองโมเดลอื่น:** Qwen2.5-VL แทน Qwen2-VL
3. **ใช้ alternative methods:** PaddleOCR

### Internet ช้า

**Tips:**
- ใช้เวลากลางคืน (traffic น้อย)
- ปิดโปรแกรมอื่นที่ใช้ internet
- ใช้ ethernet แทน WiFi

---

## 🎯 หลังได้โมเดลแล้ว

### ทดสอบ OCR

1. **เปิดแอป:**
   ```bash
   RUN.bat → [1] Start Application
   ```

2. **ไปที่ Testing Tab:**
   http://127.0.0.1:7860

3. **เลือกโมเดล:**
   - Qwen2-VL-2B (Original)
   - Qwen2.5-VL-2B (Newer)

4. **Upload ภาพ → Run OCR**

### Fine-tuning

1. **เตรียม Dataset:**
   - ภาพลาว + ground truth
   - จัดโครงสร้าง

2. **เริ่ม Fine-tuning:**
   ```bash
   RUN.bat → [8] Fine-tune Model
   ```

---

## 📊 เปรียบเทียบทางเลือก

### HuggingFace Token vs Alternatives

| Method | Setup Time | Success Rate | Model Quality |
|--------|------------|--------------|---------------|
| **HuggingFace Token** | 5 นาที | ✅ 95% | ✅ Excellent |
| **PaddleOCR** | 2 นาที | ✅ 100% | 🟡 Good |
| **Manual Download** | 30 นาที | 🟡 50% | ✅ Excellent |
| **Alternative Models** | 10 นาที | 🟡 70% | 🟡 Varies |

### แนะนำ

**สำหรับ Production:** HuggingFace Token + Qwen2.5-VL
**สำหรับ Testing:** PaddleOCR
**สำหรับ Fine-tuning:** ต้องมี Qwen models

---

## ✅ สรุป

**ปัญหา:** 401 Unauthorized
**วิธีแก้:** สร้าง HuggingFace Token

**ขั้นตอน:**
1. ✅ สร้าง account ที่ huggingface.co
2. ✅ สร้าง access token (Read permission)
3. ✅ รันสคริปต์: `fix_huggingface_auth.py`
4. ✅ Paste token
5. ✅ รอดาวน์โหลดโมเดล (~10-30 นาที)
6. ✅ ทดสอบ OCR

**หลังเสร็จ:**
- ✅ OCR จริงใช้งานได้
- ✅ Fine-tuning ได้
- ✅ ระบบสมบูรณ์

**เริ่มสร้าง Token เลย:** https://huggingface.co/settings/tokens

---

**Made with ❤️ for Lao OCR**

**Status:** 🔑 Token Setup Required  
**Goal:** Download Models → Real OCR → Fine-tuning  
**ETA:** ~30-45 minutes total
