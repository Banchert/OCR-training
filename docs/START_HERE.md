# 🚀 เริ่มต้นใช้งาน - OCR Fine-tuning - Start Here (UPDATED - Clean Version)

**ไฟล์เดียวสำหรับทุกอย่าง!**

---
## 📖 Quick Start

### เปิดโปรแกรม

```bash
RUN.bat
```

**หรือ double-click ที่ไฟล์ `RUN.bat`**

---

## 🎯 เมนูหลัก

เมื่อเปิดโปรแกรม จะเห็นเมนู:

```
============================================================
  OCR Fine-tuning System
============================================================

  เลือกสิ่งที่ต้องการทำ:

  [1] เปิดแอปพลิเคชัน (Web UI)
  [2] ตรวจสอบสถานะระบบ
  [3] ทดสอบ GPU
  [4] ดูรายการโมเดล
  [5] ย้ายโมเดลจาก Cache
  [6] ดาวน์โหลดโมเดล
  [7] สร้าง Sample Dataset
  [8] Fine-tune โมเดล
  [9] ติดตั้ง Dependencies
  [0] ออก

============================================================

เลือก (0-9):
```

---

## 📋 คำอธิบายแต่ละเมนู

### [1] เปิดแอปพลิเคชัน (Web UI)

**ทำอะไร:**
- เปิด Web UI สำหรับใช้งานระบบ
- เปิดที่ http://127.0.0.1:7860

**เมื่อไหร่ใช้:**
- ✅ ต้องการใช้งานผ่าน Web UI
- ✅ ต้องการทดสอบโมเดล
- ✅ ต้องการจัดการ dataset

**วิธีใช้:**
1. กด `1` แล้ว Enter
2. รอแอปเปิด
3. เปิด browser ไปที่ http://127.0.0.1:7860
4. กด Ctrl+C เพื่อหยุด

---

### [2] ตรวจสอบสถานะระบบ

**ทำอะไร:**
- ตรวจสอบ Python, GPU, Disk space
- ตรวจสอบ Dependencies
- ตรวจสอบโมเดลและ datasets

**เมื่อไหร่ใช้:**
- ✅ ครั้งแรกที่ใช้งาน
- ✅ มีปัญหาการทำงาน
- ✅ ต้องการดูว่าพร้อมหรือไม่

**ผลลัพธ์:**
```
✅ Python 3.13.5
✅ CUDA 11.8
✅ GPU: RTX 4090 D (24 GB)
✅ Disk: 855 GB free
✅ ระบบพร้อมใช้งาน!
```

---

### [3] ทดสอบ GPU

**ทำอะไร:**
- ทดสอบ CUDA availability
- ทดสอบ Matrix multiplication
- ทดสอบ Mixed precision
- แสดงคำแนะนำตาม GPU

**เมื่อไหร่ใช้:**
- ✅ ต้องการดูว่า GPU ทำงานหรือไม่
- ✅ ต้องการดู GPU performance
- ✅ ต้องการคำแนะนำ settings

**ผลลัพธ์:**
```
✅ CUDA Available
✅ GPU: RTX 4090 D
✅ Matrix test: Fast
✅ Mixed precision: 2.5x speedup
💡 Recommended: batch_size=16
```

---

### [4] ดูรายการโมเดล

**ทำอะไร:**
- แสดงรายการโมเดลทั้งหมด
- แสดงขนาดและรายละเอียด
- แยกตาม Base, LoRA, Merged

**เมื่อไหร่ใช้:**
- ✅ ต้องการดูว่ามีโมเดลอะไรบ้าง
- ✅ ต้องการตรวจสอบโมเดลที่ดาวน์โหลด
- ✅ ต้องการดู fine-tuned models

**ผลลัพธ์:**
```
1️⃣  Base Models:
   ✅ Qwen_Qwen2-VL-2B-Instruct
      Size: 0.41 GB

2️⃣  LoRA Adapters:
   ✅ lao_ocr_v1
      Files: 15

3️⃣  Merged Models:
   ❌ ยังไม่มี
```

---

### [5] ย้ายโมเดลจาก Cache

**ทำอะไร:**
- ค้นหาโมเดลใน HuggingFace cache
- ย้ายมาที่ `models/base_models/`
- จัดระเบียบโมเดล

**เมื่อไหร่ใช้:**
- ✅ ดาวน์โหลดโมเดลแล้วแต่ไม่รู้อยู่ที่ไหน
- ✅ โมเดลอยู่ใน cache แต่ระบบหาไม่เจอ
- ✅ ต้องการจัดระเบียบโมเดล

**ผลลัพธ์:**
```
✅ พบ Qwen2-VL-2B-Instruct
📦 คัดลอกไปที่ models/base_models/
✅ เสร็จสิ้น!
```

---

### [6] ดาวน์โหลดโมเดล

**ทำอะไร:**
- ดาวน์โหลดโมเดลจาก HuggingFace
- เลือกได้ว่าจะดาวน์โหลดโมเดลไหน
- ทดสอบโหลดโมเดลอัตโนมัติ

**เมื่อไหร่ใช้:**
- ✅ ยังไม่มีโมเดล
- ✅ ต้องการโมเดลใหม่
- ✅ โมเดลเดิมเสีย

**ตัวเลือก:**
```
1. Qwen2-VL-2B-Instruct (แนะนำ) - 4-5 GB
2. Qwen2-VL-7B-Instruct - 14-15 GB
3. Qwen2.5-VL-2B-Instruct - 4-5 GB
```

---

### [7] สร้าง Sample Dataset

**ทำอะไร:**
- สร้าง dataset ตัวอย่างสำหรับทดสอบ
- สร้างภาพและ labels
- บันทึกที่ `datasets/sample_lao/`

**เมื่อไหร่ใช้:**
- ✅ ต้องการทดสอบระบบ
- ✅ ยังไม่มี dataset จริง
- ✅ ต้องการเรียนรู้โครงสร้าง dataset

**ตัวอย่าง:**
```
จำนวน samples: 100
✅ สร้าง 100 ภาพ
✅ สร้าง 100 labels
✅ บันทึกที่ datasets/sample_lao/
```

---

### [8] Fine-tune โมเดล

**ทำอะไร:**
- Fine-tune โมเดลด้วย dataset ของคุณ
- เลือกได้ว่าจะใช้โหมดไหน
- บันทึก LoRA adapter

**เมื่อไหร่ใช้:**
- ✅ มี dataset พร้อมแล้ว
- ✅ ต้องการ fine-tune โมเดล
- ✅ ต้องการปรับปรุงโมเดล

**โหมด:**
1. **Basic Training** - ง่าย, เหมาะสำหรับเริ่มต้น
2. **GPU Optimized** - เร็ว, ใช้ AMP และ optimization

**ตัวอย่าง:**
```
Dataset: ./datasets/sample_lao
Epochs: 3
Batch size: 4
✅ Training เสร็จสิ้น!
```

---

### [9] ติดตั้ง Dependencies

**ทำอะไร:**
- สร้าง virtual environment
- ติดตั้ง packages ทั้งหมด
- อัพเดท pip

**เมื่อไหร่ใช้:**
- ✅ ครั้งแรกที่ใช้งาน
- ✅ มี error เกี่ยวกับ module
- ✅ ต้องการ reinstall

**ผลลัพธ์:**
```
✅ Virtual environment created
✅ Installing dependencies...
✅ Installation complete!
```

---

## 🎯 Workflow แนะนำ

### สำหรับผู้เริ่มต้น:

```
1. RUN.bat → [9] ติดตั้ง Dependencies
2. RUN.bat → [2] ตรวจสอบสถานะระบบ
3. RUN.bat → [5] ย้ายโมเดลจาก Cache
   (หรือ [6] ดาวน์โหลดโมเดล ถ้ายังไม่มี)
4. RUN.bat → [7] สร้าง Sample Dataset
5. RUN.bat → [1] เปิดแอปพลิเคชัน
   → ทดสอบใน Web UI
```

### สำหรับ Fine-tuning:

```
1. เตรียม dataset ของคุณ
2. RUN.bat → [8] Fine-tune โมเดล
3. RUN.bat → [1] เปิดแอปพลิเคชัน
   → ทดสอบโมเดลที่ fine-tune แล้ว
```

---

## 💡 Tips

### ใช้งานบ่อย:

**เปิดแอป:**
```
RUN.bat → [1]
```

**ทดสอบโมเดล:**
```
RUN.bat → [1] → เปิด browser → Tab Testing
```

**Fine-tune:**
```
RUN.bat → [8] → เลือกโหมด → ใส่ parameters
```

### Shortcuts:

**ตรวจสอบทุกอย่าง:**
```
RUN.bat → [2] → [3] → [4]
```

**Setup ครั้งแรก:**
```
RUN.bat → [9] → [5] → [7]
```

---

## 🆘 ปัญหาที่พบบ่อย

### ไม่มีโมเดล
```
RUN.bat → [5] หรือ [6]
```

### GPU ไม่ทำงาน
```
RUN.bat → [3] → ดูคำแนะนำ
```

### Module not found
```
RUN.bat → [9]
```

### ต้องการ dataset
```
RUN.bat → [7]
```

---

## 📚 เอกสารเพิ่มเติม

- **README.md** - คู่มือหลัก
- **SETUP_COMPLETE.md** - การติดตั้ง
- **GPU_OPTIMIZATION_GUIDE.md** - GPU optimization
- **TESTING_GUIDE.md** - การทดสอบ
- **TROUBLESHOOTING.md** - แก้ปัญหา

---

## ✅ Checklist

ก่อนเริ่มใช้งาน:

- [ ] รัน `RUN.bat → [9]` ติดตั้ง dependencies
- [ ] รัน `RUN.bat → [2]` ตรวจสอบระบบ
- [ ] รัน `RUN.bat → [5]` ย้ายโมเดล (หรือ [6] ดาวน์โหลด)
- [ ] รัน `RUN.bat → [7]` สร้าง sample dataset
- [ ] รัน `RUN.bat → [1]` เปิดแอป

พร้อมใช้งาน!

---

**Made with ❤️ for Lao OCR**

**Version:** 2.0.0 (Unified)  
**Last Updated:** 2025-10-04  
**Status:** ✅ Ready to Use
