# 🚀 OCR Fine-tuning - คู่มือฉบับย่อ

**ใช้งานง่าย เพียง 1 ไฟล์!**

---

## ⚡ Quick Start (3 ขั้นตอน)

### 1. เปิดโปรแกรม

```bash
RUN.bat
```

หรือ **double-click ที่ `RUN.bat`**

### 2. เลือกเมนู

```
[1] เปิดแอปพลิเคชัน      ← เริ่มใช้งาน
[2] ตรวจสอบสถานะระบบ     ← ดูว่าพร้อมหรือไม่
[3] ทดสอบ GPU            ← ทดสอบ GPU
[4] ดูรายการโมเดล        ← ดูโมเดลที่มี
[5] ย้ายโมเดลจาก Cache   ← ย้ายโมเดล
[6] ดาวน์โหลดโมเดล       ← ดาวน์โหลดใหม่
[7] สร้าง Sample Dataset ← สร้าง dataset ทดสอบ
[8] Fine-tune โมเดล      ← เริ่ม training
[9] ติดตั้ง Dependencies ← ติดตั้งครั้งแรก
```

### 3. เริ่มใช้งาน!

---

## 🎯 การใช้งานครั้งแรก

### ขั้นตอนที่ 1: ติดตั้ง

```bash
RUN.bat → [9] ติดตั้ง Dependencies
```

รอจนเสร็จ (~5-10 นาที)

### ขั้นตอนที่ 2: ตรวจสอบ

```bash
RUN.bat → [2] ตรวจสอบสถานะระบบ
```

ควรเห็น:
- ✅ Python 3.10+
- ✅ CUDA available
- ✅ GPU detected

### ขั้นตอนที่ 3: เตรียมโมเดล

```bash
RUN.bat → [5] ย้ายโมเดลจาก Cache
```

หรือ

```bash
RUN.bat → [6] ดาวน์โหลดโมเดล
```

### ขั้นตอนที่ 4: เปิดแอป

```bash
RUN.bat → [1] เปิดแอปพลิเคชัน
```

เปิด browser: http://127.0.0.1:7860

---

## 🎮 การใช้งาน Web UI

### Tab ต่างๆ:

1. **🧪 Testing** - ทดสอบโมเดล
   - เลือก Base Model หรือ Fine-tuned Model
   - อัพโหลดภาพ
   - ดูผลลัพธ์

2. **📁 Dataset** - จัดการ dataset
   - นำเข้า dataset
   - ตรวจสอบข้อมูล

3. **🤖 Model** - จัดการโมเดล
   - ดูรายการโมเดล
   - ดาวน์โหลดโมเดล

4. **🎯 Training** - Fine-tune
   - ตั้งค่า training
   - เริ่ม fine-tune
   - ดู progress

---

## 📝 Workflow แนะนำ

### สำหรับผู้เริ่มต้น:

```
1. RUN.bat → [9] ติดตั้ง
2. RUN.bat → [5] ย้ายโมเดล
3. RUN.bat → [7] สร้าง Dataset (100 samples)
4. RUN.bat → [1] เปิดแอป
5. ทดสอบใน Web UI
```

### สำหรับ Fine-tuning:

```
1. เตรียม dataset ของคุณ
2. RUN.bat → [8] Fine-tune
3. เลือกโหมด: [1] Basic หรือ [2] GPU Optimized
4. ใส่ parameters
5. รอ training เสร็จ
6. RUN.bat → [1] เปิดแอป
7. ทดสอบโมเดลใหม่
```

---

## 🆘 ปัญหาที่พบบ่อย

### ไม่มีโมเดล?
```
RUN.bat → [5] หรือ [6]
```

### GPU ไม่ทำงาน?
```
RUN.bat → [3] ทดสอบ GPU
```

### Module not found?
```
RUN.bat → [9] ติดตั้ง Dependencies
```

### Upload ภาพไม่ได้?
- Restart แอป (Ctrl+C แล้วรันใหม่)
- Clear browser cache
- ลอง browser อื่น

---

## 💡 Tips

### ใช้งานบ่อย:

**เปิดแอป:**
```
RUN.bat → [1]
```

**ดูสถานะ:**
```
RUN.bat → [2]
```

**Fine-tune:**
```
RUN.bat → [8]
```

### Shortcuts:

**ตรวจสอบทุกอย่าง:**
```
RUN.bat → [2] → [3] → [4]
```

**Setup ครั้งแรก:**
```
RUN.bat → [9] → [5] → [7] → [1]
```

---

## 📊 GPU Settings

### RTX 4090 (24 GB):
- Batch size: 16
- Epochs: 5
- Mode: GPU Optimized

### RTX 3060 (12 GB):
- Batch size: 4
- Epochs: 3
- Mode: Basic

---

## ✅ สรุป

**ไฟล์เดียวสำหรับทุกอย่าง:** `RUN.bat`

**ทำได้ทั้งหมด:**
- ✅ เปิดแอป
- ✅ ตรวจสอบระบบ
- ✅ จัดการโมเดล
- ✅ Fine-tune
- ✅ ทดสอบ

**เริ่มใช้งาน:**
```
RUN.bat
```

---

**Made with ❤️ for Lao OCR**

**Version:** 2.0.0  
**Last Updated:** 2025-10-04
