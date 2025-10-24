# 🔧 แก้ปัญหาโมเดลไฟล์ขาดหาย

**Error: Missing model-00001-of-00002.safetensors**

---

## ❌ ปัญหา

```
Error: No such file or directory: ./models/base_models/Qwen_Qwen2-VL-2B-Instruct\model-00001-of-00002.safetensors
```

**สาเหตุ:**
- โมเดลดาวน์โหลดไม่ครบ
- ขาดไฟล์ `model-00001-of-00002.safetensors`
- มีแค่ `model-00002-of-00002.safetensors`

---

## 🔧 วิธีแก้ไข

### วิธีที่ 1: ใช้ RUN.bat (แนะนำ)

```bash
RUN.bat → [6] Download Model
```

**ขั้นตอน:**
1. เปิด `RUN.bat`
2. เลือก `[6] Download Model`
3. เลือก `[1] Qwen2-VL-2B-Instruct`
4. รอดาวน์โหลด (~5-10 นาที)

### วิธีที่ 2: ย้ายจาก Cache

```bash
RUN.bat → [5] Move Models from Cache
```

**ถ้ามีใน cache:**
- จะย้ายไฟล์ที่ครบถ้วน
- เร็วกว่าดาวน์โหลดใหม่

### วิธีที่ 3: Manual Download

```bash
python download_and_setup_model.py
```

**เลือก:**
- `[1] Qwen2-VL-2B-Instruct`
- รอดาวน์โหลด

---

## 📊 ตรวจสอบไฟล์

### ไฟล์ที่ต้องมี

```
models/base_models/Qwen_Qwen2-VL-2B-Instruct/
├── config.json                    ✅ มี
├── tokenizer.json                 ✅ มี
├── model-00001-of-00002.safetensors ❌ ขาด
├── model-00002-of-00002.safetensors ✅ มี
├── model.safetensors.index.json   ✅ มี
└── ...
```

### คำสั่งตรวจสอบ

```bash
dir models\base_models\Qwen_Qwen2-VL-2B-Instruct
```

**ควรเห็น:**
- `model-00001-of-00002.safetensors` (~3.5 GB)
- `model-00002-of-00002.safetensors` (~429 MB)

---

## ⚡ Quick Fix

### ถ้าต้องการใช้งานด่วน

**ใช้โมเดลอื่นชั่วคราว:**

1. **ดาวน์โหลด Qwen2.5-VL-2B:**
   ```bash
   RUN.bat → [6] → [3] Qwen2.5-VL-2B-Instruct
   ```

2. **แก้ path ใน app:**
   - เปลี่ยนจาก `Qwen_Qwen2-VL-2B-Instruct`
   - เป็น `Qwen_Qwen2.5-VL-2B-Instruct`

### หรือรอดาวน์โหลดเสร็จ

**แนะนำ:**
- ใช้ `RUN.bat → [6]`
- เลือก `[1] Qwen2-VL-2B-Instruct`
- รอ ~5-10 นาที
- ได้โมเดลครบถ้วน

---

## 🌐 ปัญหาการดาวน์โหลด

### Authorization Error

```
401 Client Error: Unauthorized
```

**สาเหตุ:**
- HuggingFace token หมดอายุ
- หรือไม่มี token

**วิธีแก้:**
1. **ไม่ต้องใช้ token:**
   - โมเดล Qwen เป็น public
   - ไม่ต้อง login

2. **ตรวจสอบ internet:**
   - ลองเปิดเว็บอื่น
   - ตรวจสอบ firewall

### Connection Error

**วิธีแก้:**
1. **ลองใหม่:**
   - Internet อาจช้า
   - รันคำสั่งใหม่

2. **ใช้ VPN:**
   - ถ้า ISP บล็อก
   - เปลี่ยน DNS

---

## 📝 ขั้นตอนแนะนำ

### 1. ลองย้ายจาก Cache ก่อน

```bash
RUN.bat → [5] Move Models from Cache
```

**ถ้าสำเร็จ:**
- ✅ ได้โมเดลครบถ้วน
- ✅ ไม่ต้องดาวน์โหลด

### 2. ถ้าไม่สำเร็จ ดาวน์โหลดใหม่

```bash
RUN.bat → [6] Download Model
```

**เลือก:**
- `[1] Qwen2-VL-2B-Instruct`

**รอ:**
- ~5-10 นาที (ขึ้นกับ internet)

### 3. ตรวจสอบไฟล์

```bash
dir models\base_models\Qwen_Qwen2-VL-2B-Instruct
```

**ควรเห็น:**
- ✅ `model-00001-of-00002.safetensors`
- ✅ `model-00002-of-00002.safetensors`

### 4. ทดสอบ OCR

```bash
RUN.bat → [1] Start Application
```

**ทดสอบ:**
- Upload ภาพ
- Run OCR
- ดูผลลัพธ์

---

## ✅ หลังแก้ไขแล้ว

### สิ่งที่จะเห็น

**แทนที่จะเป็น:**
```
❌ Model files incomplete
Missing files
```

**จะเป็น:**
```
Loading model...
✅ Model loaded
ข้อความที่ตรวจจับได้จากภาพ
```

### Performance

**ครั้งแรก:**
- Loading: ~30-60 วินาที
- Inference: ~3 วินาที

**ครั้งต่อไป:**
- Inference: ~2-3 วินาที

---

## 🎯 สรุป

**ปัญหา:** ขาดไฟล์ `model-00001-of-00002.safetensors`

**วิธีแก้:**
1. `RUN.bat → [5]` (ลองก่อน)
2. `RUN.bat → [6]` (ถ้าไม่ได้)

**ผลลัพธ์:**
- ✅ โมเดลครบถ้วน
- ✅ OCR ทำงานได้
- ✅ พร้อมใช้งาน

**เริ่มแก้ไข:**
```bash
RUN.bat → [6]
```

---

**Made with ❤️ for Lao OCR**

**Status:** 🔧 Fixing Model Files  
**Time:** 2025-10-04 16:25  
**Next:** Download → Test → Fine-tune
