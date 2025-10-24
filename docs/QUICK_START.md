# 🚀 Quick Start Guide

## ติดตั้งและเริ่มใช้งานใน 5 นาที!

### ขั้นตอนที่ 1: ติดตั้งระบบ

```batch
# 1. เปิด Command Prompt ในโฟลเดอร์โปรเจค
# 2. รันคำสั่งติดตั้ง
setup.bat
```

**รอสักครู่...** (5-10 นาที) ระบบจะติดตั้ง:
- Python virtual environment
- PyTorch with CUDA
- Unsloth และ dependencies ทั้งหมด

### ขั้นตอนที่ 2: ตั้งค่า Environment

```batch
# 1. Copy template
copy .env.example .env

# 2. แก้ไขไฟล์ .env
notepad .env
```

**เพิ่ม Hugging Face Token:**
```env
HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxxx
```

ดาวน์โหลด token ได้ที่: https://huggingface.co/settings/tokens

### ขั้นตอนที่ 3: เตรียม Dataset

**โครงสร้าง Dataset:**
```
my_lao_dataset/
├── images/
│   ├── 001.png
│   ├── 002.png
│   └── ...
└── labels/
    ├── 001.txt  (ข้อความภาษาลาว)
    ├── 002.txt
    └── ...
```

**หมายเหตุ:** 
- ไฟล์ภาพและ label ต้องชื่อตรงกัน
- Label ต้องเป็น UTF-8 encoding
- ถ้ามี ZIP ให้แตกไฟล์ก่อน

### ขั้นตอนที่ 4: ทดสอบระบบ

```batch
python test_system.py
```

**ผลลัพธ์ที่ควรเห็น:**
```
✓ PASS | python_version      | Python 3.10.x
✓ PASS | cuda_available      | CUDA 11.8 - NVIDIA GeForce RTX 4090
✓ PASS | gpu_memory          | 24.0GB VRAM available
✓ PASS | disk_space          | 150.5GB free
```

### ขั้นตอนที่ 5: เริ่มใช้งาน!

```batch
run.bat
```

**เปิด browser ไปที่:** http://127.0.0.1:7860

---

## 📖 การใช้งานพื้นฐาน

### 1. Import Dataset (Tab: Dataset)

1. คลิก **"Browse Folder"** → เลือกโฟลเดอร์ dataset
2. คลิก **"Import Dataset"**
3. ตรวจสอบ statistics:
   - จำนวนภาพทั้งหมด
   - Valid pairs
   - ภาษาที่ตรวจพบ
4. ตั้งค่า split ratio (แนะนำ: 80/10/10)

### 2. เลือก Model (Tab: Model)

1. เลือก **Preset: "Balanced"** (แนะนำสำหรับเริ่มต้น)
2. คลิก **"Suggest Hyperparameters"** (ระบบจะแนะนำค่าที่เหมาะสม)
3. คลิก **"Save Configuration"**

**Preset แนะนำ:**
- **Beginner:** Dataset เล็ก (<1000 ภาพ), ปลอดภัย
- **Balanced:** Dataset กลาง (1000-10000 ภาพ), สมดุล ⭐ แนะนำ
- **Advanced:** Dataset ใหญ่ (>10000 ภาพ), เร็วสุด

### 3. เริ่ม Training (Tab: Training)

1. คลิก **"▶️ Start Training"**
2. ยืนยัน configuration
3. ติดตามความคืบหน้า:
   - Training/Validation loss (ควรลดลงเรื่อยๆ)
   - GPU utilization (ควรอยู่ที่ 85-95%)
   - ETA (เวลาโดยประมาณที่เหลือ)

**ระหว่าง Training:**
- ⏸️ **Pause:** หยุดชั่วคราว (บันทึก checkpoint)
- ▶️ **Resume:** เริ่มต่อจากที่หยุด
- ⏹️ **Stop:** หยุดและบันทึก

### 4. ทดสอบ Model (Tab: Testing)

1. อัพโหลดภาพทดสอบ
2. คลิก **"🔍 Run OCR"**
3. ดูผลลัพธ์:
   - ข้อความที่อ่านได้
   - Confidence score
   - เวลาที่ใช้

**ทดสอบหลายภาพ:**
1. ใส่ path ของโฟลเดอร์ภาพ
2. คลิก **"📦 Run Batch Inference"**
3. ผลลัพธ์จะถูกบันทึกเป็น CSV/JSON

### 5. ดู Experiments (Tab: Experiments)

1. ดูรายการ training runs ทั้งหมด
2. เปรียบเทียบผลลัพธ์
3. เลือก model ที่ดีที่สุด

---

## ⚡ Tips สำหรับผลลัพธ์ที่ดี

### Dataset Quality
✅ **ควรมี:**
- ภาพคมชัด ไม่เบลอ
- ข้อความชัดเจน อ่านง่าย
- Label ถูกต้อง 100%
- อย่างน้อย 500-1000 ภาพ

❌ **หลีกเลี่ยง:**
- ภาพเบลอ หรือมืดเกินไป
- Label ผิด หรือไม่ตรงกับภาพ
- ภาพซ้ำกัน

### Training Tips
- **Dataset เล็ก (<1000):** ใช้ Beginner preset + เปิด augmentation
- **Dataset กลาง (1000-10000):** ใช้ Balanced preset
- **Dataset ใหญ่ (>10000):** ใช้ Advanced preset

### Monitoring
- **Loss ลดลงเรื่อยๆ:** ✅ ดี! Model กำลัง learn
- **Loss ไม่ลดลง:** ⚠️ ลอง learning rate ต่ำกว่า
- **Validation loss เพิ่มขึ้น:** ⚠️ Overfitting! หยุด training หรือเพิ่ม augmentation

---

## 🐛 แก้ปัญหาเบื้องต้น

### ปัญหา: CUDA Out of Memory
```
RuntimeError: CUDA out of memory
```
**แก้ไข:**
1. ลด batch_size (8 → 4 → 2)
2. ลด max_seq_length (512 → 256)
3. ปิดโปรแกรมอื่นที่ใช้ GPU

### ปัญหา: Training ช้า
**ตรวจสอบ:**
- GPU utilization ควรอยู่ที่ 85-95%
- ถ้าต่ำกว่า 70% → เพิ่ม batch_size
- ตรวจสอบว่าใช้ Unsloth (ควรเร็วกว่าปกติ 2-5 เท่า)

### ปัญหา: Loss เป็น NaN
```
Training loss: nan
```
**แก้ไข:**
1. ลด learning_rate (2e-4 → 1e-4)
2. ตรวจสอบ dataset มี outliers หรือไม่
3. เพิ่ม gradient clipping

### ปัญหา: Model ไม่ดีขึ้น
**ตรวจสอบ:**
- Dataset มีคุณภาพดีหรือไม่?
- Label ถูกต้องหรือไม่?
- Training นานพอหรือยัง? (ควร 3-5 epochs)
- Validation loss ลดลงหรือไม่?

---

## 📊 ตัวอย่างผลลัพธ์ที่คาดหวัง

**RTX 4090 Performance:**
```
Training Speed:    120 samples/second
GPU Utilization:   92%
Memory Usage:      20.5 / 24 GB
Inference Time:    35ms per image
Training Time:     35 minutes (10k samples, 3 epochs)
```

**Model Performance:**
```
Base Model CER:        25.3%
Fine-tuned Model CER:  8.7%
Improvement:           65% better! 🎉
```

---

## 🎯 Next Steps

หลังจาก fine-tune เสร็จแล้ว:

1. **Export Model:**
   - Tab Testing → Export Model
   - เลือก format (HuggingFace/GGUF/ONNX)

2. **Deploy to Production:**
   - ใช้ REST API server
   - รัน: `python api_server.py`

3. **Share Your Model:**
   - อัพโหลดไปยัง Hugging Face Hub
   - แชร์กับชุมชน!

---

## 📞 ต้องการความช่วยเหลือ?

- 📖 อ่าน [README.md](README.md) สำหรับรายละเอียดเพิ่มเติม
- 🔍 ดู [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) สำหรับโครงสร้างโปรเจค
- 🐛 เจอ bug? สร้าง issue บน GitHub
- 💬 ถาม community บน Discord/Forum

---

**Happy Training! 🚀**
