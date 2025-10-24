# 📥 คู่มือดาวน์โหลดและทดสอบโมเดล

## 🚀 Quick Start

### Step 1: ดาวน์โหลดโมเดล

```bash
# ดาวน์โหลด Qwen2-VL-2B (แนะนำ!)
python download_model.py
```

**ใช้เวลา:** 10-30 นาที (ขึ้นกับความเร็วอินเทอร์เน็ต)
**ขนาด:** ~4 GB
**ต้องการ:** Disk space 10 GB+

### Step 2: ทดสอบโมเดล

```bash
# ทดสอบว่าโมเดลทำงานได้
python test_model.py --model ./models/Qwen_Qwen2-VL-2B-Instruct
```

### Step 3: เริ่ม Fine-tune

```bash
# Fine-tune สำหรับ Lao OCR
python train_lao_ocr.py \
  --dataset ./datasets/lao_ocr \
  --epochs 3
```

---

## 📋 รายละเอียด

### 1. ดาวน์โหลดโมเดล

#### Qwen2-VL-2B-Instruct (แนะนำ!)

```bash
python download_model.py
```

**ข้อมูล:**
- ขนาด: ~4 GB
- GPU: 12-16 GB VRAM
- เหมาะกับ: Development, Production (budget)
- CER หลัง fine-tune: 2-5%

#### Qwen2-VL-7B-Instruct (ความแม่นยำสูง)

```bash
python download_model.py --model Qwen/Qwen2-VL-7B-Instruct
```

**ข้อมูล:**
- ขนาด: ~14 GB
- GPU: 32 GB VRAM
- เหมาะกับ: Production (high accuracy)
- CER หลัง fine-tune: 1.5-3%

#### Qwen2-VL-72B-Instruct (Research)

```bash
python download_model.py --model Qwen/Qwen2-VL-72B-Instruct
```

**ข้อมูล:**
- ขนาด: ~140 GB
- GPU: 80+ GB VRAM (multiple GPUs)
- เหมาะกับ: Research only
- CER หลัง fine-tune: 1-2%

---

### 2. ทดสอบโมเดล

#### ทดสอบแบบง่าย

```bash
python test_model.py --model ./models/Qwen_Qwen2-VL-2B-Instruct
```

#### ทดสอบกับภาพ

```bash
python test_model.py \
  --model ./models/Qwen_Qwen2-VL-2B-Instruct \
  --image ./test_images/lao_text.jpg
```

---

### 3. โครงสร้างไฟล์หลังดาวน์โหลด

```
models/
└── Qwen_Qwen2-VL-2B-Instruct/
    ├── config.json                 ← Model configuration
    ├── model.safetensors          ← Model weights (4 GB)
    ├── model.safetensors.index.json
    ├── generation_config.json
    ├── preprocessor_config.json
    ├── tokenizer.json             ← Tokenizer
    ├── tokenizer_config.json
    ├── special_tokens_map.json
    └── vocab.json
```

---

## 🔧 Troubleshooting

### ปัญหา 1: ดาวน์โหลดช้า

**สาเหตุ:**
- อินเทอร์เน็ตช้า
- Hugging Face server ช้า

**วิธีแก้:**
1. รอให้ดาวน์โหลดเสร็จ (10-30 นาที)
2. ลองใหม่ในเวลาอื่น
3. ใช้ VPN (ถ้าจำเป็น)

### ปัญหา 2: Out of Disk Space

**สาเหตุ:**
- Disk space ไม่พอ

**วิธีแก้:**
1. ลบไฟล์ที่ไม่ใช้
2. ดาวน์โหลดไปที่ disk อื่น:
   ```bash
   python download_model.py --output D:/models
   ```

### ปัญหา 3: CUDA Out of Memory

**สาเหตุ:**
- GPU memory ไม่พอ

**วิธีแก้:**
1. ใช้โมเดลเล็กกว่า (2B แทน 7B)
2. ปิดโปรแกรมอื่นที่ใช้ GPU
3. ใช้ CPU (ช้ากว่า):
   ```python
   model = AutoModelForVision2Seq.from_pretrained(
       model_path,
       device_map="cpu"
   )
   ```

### ปัญหา 4: Authentication Error

**สาเหตุ:**
- ต้อง login Hugging Face

**วิธีแก้:**
```bash
# Install huggingface-cli
pip install huggingface-hub

# Login
huggingface-cli login

# ใส่ token จาก https://huggingface.co/settings/tokens
```

---

## 📊 ความต้องการระบบ

### Minimum (Qwen2-VL-2B)

```
CPU: Intel i5 / AMD Ryzen 5
RAM: 16 GB
GPU: NVIDIA RTX 3060 (12 GB VRAM)
Disk: 20 GB free space
OS: Windows 10/11, Linux, macOS
```

### Recommended (Qwen2-VL-2B)

```
CPU: Intel i7 / AMD Ryzen 7
RAM: 32 GB
GPU: NVIDIA RTX 3090 (24 GB VRAM)
Disk: 50 GB free space
OS: Windows 11, Linux (Ubuntu 22.04)
```

### High-end (Qwen2-VL-7B)

```
CPU: Intel i9 / AMD Ryzen 9
RAM: 64 GB
GPU: NVIDIA RTX 4090 (24 GB VRAM) or A100 (40 GB)
Disk: 100 GB free space
OS: Linux (Ubuntu 22.04)
```

---

## 🎯 Next Steps

### หลังดาวน์โหลดเสร็จ:

1. **ทดสอบโมเดล**
   ```bash
   python test_model.py --model ./models/Qwen_Qwen2-VL-2B-Instruct
   ```

2. **เตรียม Dataset**
   ```
   datasets/lao_ocr/
   ├── train/
   │   ├── image_001.jpg
   │   ├── image_001.txt
   │   └── ...
   └── test/
       └── ...
   ```

3. **Fine-tune**
   ```bash
   python train_lao_ocr.py \
     --dataset ./datasets/lao_ocr \
     --epochs 3
   ```

4. **ทดสอบผลลัพธ์**
   ```bash
   python test_with_sample_dataset.py \
     --model ./models/lao_adapter \
     --dataset ./datasets/lao_ocr/test
   ```

---

## 💡 Tips

### 1. ดาวน์โหลดครั้งเดียว

โมเดลจะถูกบันทึกไว้ที่ `./models/` ไม่ต้องดาวน์โหลดใหม่ทุกครั้ง

### 2. แชร์โมเดล

สามารถ copy โฟลเดอร์ `models/` ไปใช้ที่เครื่องอื่นได้

### 3. ใช้ Symbolic Link

ถ้าต้องการเก็บโมเดลที่อื่น:
```bash
# Windows
mklink /D models D:\my_models

# Linux/Mac
ln -s /path/to/my_models models
```

### 4. ตรวจสอบ GPU

```bash
# ตรวจสอบ GPU
nvidia-smi

# ตรวจสอบ CUDA
python -c "import torch; print(torch.cuda.is_available())"
```

---

## 📝 Summary

### คำสั่งสำคัญ:

```bash
# 1. ดาวน์โหลดโมเดล
python download_model.py

# 2. ทดสอบโมเดล
python test_model.py --model ./models/Qwen_Qwen2-VL-2B-Instruct

# 3. Fine-tune
python train_lao_ocr.py --dataset ./datasets/lao_ocr

# 4. ทดสอบผลลัพธ์
python test_with_sample_dataset.py --model ./models/lao_adapter
```

### ไฟล์ที่ได้:

```
โปรเจ็กต์/
├── models/
│   └── Qwen_Qwen2-VL-2B-Instruct/  (4 GB)
├── download_model.py               ← Script ดาวน์โหลด
├── test_model.py                   ← Script ทดสอบ
└── DOWNLOAD_GUIDE.md              ← คู่มือนี้
```

---

**พร้อมเริ่มต้นแล้ว!** 🚀

มีคำถามเพิ่มเติมไหมครับ? 😊
