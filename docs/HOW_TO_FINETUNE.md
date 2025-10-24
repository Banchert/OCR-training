# 🚀 วิธี Fine-tune Typhoon OCR สำหรับภาษาลาว

## ວິທີການ Fine-tune OCR ສຳລັບພາສາລາວ

---

## ขั้นตอนที่ 1: เตรียม Dataset

### โครงสร้าง Dataset ที่ต้องการ:

```
your_dataset/
├── images/
│   ├── 001.png
│   ├── 002.png
│   ├── 003.png
│   └── ...
└── labels/
    ├── 001.txt  (ຂໍ້ຄວາມພາສາລາວ)
    ├── 002.txt
    ├── 003.txt
    └── ...
```

### สิ่งสำคัญ:
- ✅ ชื่อไฟล์ภาพและ label ต้องตรงกัน (เช่น `001.png` กับ `001.txt`)
- ✅ ไฟล์ label ต้องเป็น UTF-8 encoding
- ✅ แต่ละไฟล์ label มีข้อความภาษาลาว
- ✅ ควรมีอย่างน้อย 500-1000 ภาพ (ยิ่งมากยิ่งดี)

### ตัวอย่าง:

**001.txt:**
```
ສະບາຍດີ
```

**002.txt:**
```
ຂໍຂອບໃຈ
```

---

## ขั้นตอนที่ 2: แก้ไข Script

เปิดไฟล์ `train_lao_ocr_simple.py` และแก้ไขบรรทัดนี้:

```python
# ===== ປັບແຕ່ງຕົວແປເຫຼົ່ານີ້ =====
DATASET_PATH = "path/to/your/dataset"  # ປ່ຽນເປັນ path ຂອງທ່ານ
```

**ตัวอย่าง:**
```python
DATASET_PATH = "G:/my_lao_dataset"
# หรือ
DATASET_PATH = "./datasets/lao_ocr_data"
```

### ตัวเลือกอื่นๆ ที่ปรับได้:

```python
BATCH_SIZE = 4      # ถ้า GPU memory ไม่พอ ลดเป็น 2 หรือ 1
NUM_EPOCHS = 3      # จำนวนรอบการ training (เพิ่มถ้าต้องการ)
LEARNING_RATE = 2e-4  # ความเร็วในการเรียนรู้
```

---

## ขั้นตอนที่ 3: รัน Script

### วิธีที่ 1: ใช้ Command Line

```batch
python train_lao_ocr_simple.py
```

### วิธีที่ 2: ใช้ VS Code

1. เปิดไฟล์ `train_lao_ocr_simple.py`
2. กด F5 หรือคลิก "Run"

---

## ขั้นตอนที่ 4: รอ Training เสร็จ

### สิ่งที่จะเห็น:

```
🚀 Typhoon OCR Fine-tuning for Lao Language
============================================================

📋 Configuration:
   Dataset: G:/my_lao_dataset
   Model: Qwen/Qwen2-VL-2B-Instruct
   ...

🔍 Checking system...
   Python: 3.13.5
   PyTorch: 2.x.x
   CUDA available: True
   GPU: NVIDIA GeForce RTX 4090 D
   VRAM: 24.0 GB

📁 Loading dataset...
   Found 1000 images
   ✅ Loaded 950 valid pairs

📊 Dataset split:
   Train: 760 samples
   Validation: 95 samples
   Test: 95 samples

📥 Loading model...
   ✅ Processor loaded
   ✅ Model loaded

Start training now? (y/n): y

🚀 Starting training...
   Epoch 1/3: [████████████████████] 100%
   Epoch 2/3: [████████████████████] 100%
   Epoch 3/3: [████████████████████] 100%

✅ Training complete!
💾 Model saved to: ./models/lao-ocr-finetuned

🧪 Testing model...
   Example 1:
      Image: 001.png
      Ground truth: ສະບາຍດີ
      Predicted: ສະບາຍດີ

🎉 All done! Your model is ready to use!
```

### ระยะเวลา:
- **Dataset เล็ก (500 ภาพ):** ~1-2 ชั่วโมง
- **Dataset กลาง (1000-5000 ภาพ):** ~3-6 ชั่วโมง
- **Dataset ใหญ่ (>5000 ภาพ):** ~8-12 ชั่วโมง

---

## ขั้นตอนที่ 5: ใช้งาน Model

### วิธีที่ 1: ใช้ใน Python

```python
from transformers import AutoProcessor, AutoModelForVision2Seq
from PIL import Image
import torch

# โหลด model
processor = AutoProcessor.from_pretrained('./models/lao-ocr-finetuned')
model = AutoModelForVision2Seq.from_pretrained('./models/lao-ocr-finetuned')
model = model.to('cuda')  # ใช้ GPU

# อ่านภาพ
image = Image.open('test_image.png').convert('RGB')

# รัน OCR
inputs = processor(images=image, return_tensors="pt").to('cuda')
with torch.no_grad():
    outputs = model.generate(**inputs, max_length=512)

# แสดงผล
text = processor.decode(outputs[0], skip_special_tokens=True)
print(f"ຂໍ້ຄວາມ: {text}")
```

### วิธีที่ 2: ใช้ผ่าน UI (ต้อง implement ก่อน)

```batch
python app.py
```

จากนั้นเปิด http://127.0.0.1:7860

---

## 🐛 แก้ปัญหา

### ปัญหา 1: GPU Out of Memory

```
RuntimeError: CUDA out of memory
```

**แก้ไข:**
```python
BATCH_SIZE = 2  # หรือ 1
```

### ปัญหา 2: Dataset ไม่พบ

```
❌ Error: Dataset path not found
```

**แก้ไข:**
1. ตรวจสอบว่า path ถูกต้อง
2. ตรวจสอบว่าแตก ZIP แล้ว
3. ตรวจสอบว่ามี `images/` และ `labels/` folders

### ปัญหา 3: Missing Labels

```
⚠️ Missing labels for 100 images
```

**แก้ไข:**
- ตรวจสอบว่าทุกภาพมีไฟล์ .txt ที่ชื่อตรงกัน
- ตรวจสอบ encoding ของไฟล์ (ต้องเป็น UTF-8)

### ปัญหา 4: Training ช้ามาก

**ตรวจสอบ:**
- GPU utilization ควรอยู่ที่ 80-95%
- ถ้าต่ำกว่า 50% อาจมีปัญหา bottleneck

**แก้ไข:**
- เพิ่ม `BATCH_SIZE` ถ้า GPU memory เหลือเยอะ
- ตรวจสอบว่าใช้ GPU จริง (ไม่ใช่ CPU)

### ปัญหา 5: Model ไม่ดีขึ้น

**สาเหตุที่เป็นไปได้:**
- Dataset มีคุณภาพต่ำ (ภาพเบลอ, label ผิด)
- Dataset เล็กเกินไป (<500 ภาพ)
- Training ไม่นานพอ (ลอง 5-10 epochs)

**แก้ไข:**
```python
NUM_EPOCHS = 5  # เพิ่มจาก 3 เป็น 5
LEARNING_RATE = 1e-4  # ลด learning rate
```

---

## 📊 ประเมินผล

### ตัวชี้วัดที่ดี:

- **Training Loss:** ควรลดลงเรื่อยๆ
- **Validation Loss:** ควรลดลงและไม่เพิ่มขึ้น
- **Character Error Rate (CER):** ควรต่ำกว่า 10%

### ตัวอย่างผลลัพธ์ที่ดี:

```
Epoch 1: train_loss=0.850, val_loss=0.720
Epoch 2: train_loss=0.450, val_loss=0.380
Epoch 3: train_loss=0.250, val_loss=0.220  ← ดี!
```

### ตัวอย่างผลลัพธ์ที่มี Overfitting:

```
Epoch 1: train_loss=0.850, val_loss=0.720
Epoch 2: train_loss=0.450, val_loss=0.380
Epoch 3: train_loss=0.150, val_loss=0.450  ← val_loss เพิ่มขึ้น!
```

**แก้ไข:** หยุด training หรือเพิ่ม data augmentation

---

## 💡 Tips สำหรับผลลัพธ์ที่ดี

### 1. Dataset Quality
- ✅ ภาพคมชัด ไม่เบลอ
- ✅ ข้อความชัดเจน อ่านง่าย
- ✅ Label ถูกต้อง 100%
- ✅ หลากหลาย (ฟอนต์ต่างๆ, ขนาดต่างๆ)

### 2. Dataset Size
- **เล็ก (<500):** ใช้ epochs มากขึ้น (5-10)
- **กลาง (500-5000):** ใช้ 3-5 epochs
- **ใหญ่ (>5000):** ใช้ 2-3 epochs

### 3. Hyperparameters
- **Learning rate สูง (5e-4):** เรียนเร็ว แต่อาจไม่เสถียร
- **Learning rate กลาง (2e-4):** สมดุล (แนะนำ)
- **Learning rate ต่ำ (1e-4):** เรียนช้า แต่เสถียร

### 4. Monitoring
- ดู loss ทุก epoch
- ถ้า loss ไม่ลดลง → ลอง learning rate สูงขึ้น
- ถ้า loss กระโดด → ลอง learning rate ต่ำลง

---

## 🎯 Next Steps

หลังจาก fine-tune เสร็จแล้ว:

1. **ทดสอบกับภาพจริง** - ลองกับภาพที่ไม่เคยเห็น
2. **ประเมินผล** - คำนวณ CER/WER
3. **ปรับปรุง** - ถ้าผลไม่ดี ลอง:
   - เพิ่ม dataset
   - เพิ่ม epochs
   - ปรับ hyperparameters
4. **Deploy** - นำไปใช้งานจริง

---

## 📞 ต้องการความช่วยเหลือ?

ถ้ามีปัญหา:
1. อ่าน error message ให้ดี
2. ดูในส่วน "แก้ปัญหา" ข้างบน
3. ตรวจสอบ dataset
4. ลองปรับ BATCH_SIZE

---

**ໂຊກດີ! (Good luck!)** 🚀
