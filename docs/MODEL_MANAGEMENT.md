# 📦 Model Management Guide

คู่มือการจัดการโมเดลสำหรับ OCR Fine-tuning System

---

## 📂 โครงสร้างโฟลเดอร์

```
models/
├── base_models/          # โมเดลต้นฉบับที่ดาวน์โหลดมา
│   ├── Qwen_Qwen2-VL-2B-Instruct/
│   ├── Qwen_Qwen2-VL-7B-Instruct/
│   └── Qwen_Qwen2.5-VL-2B-Instruct/
│
├── lora_adapters/        # LoRA adapters ที่ fine-tune แล้ว
│   ├── lao_ocr_v1/
│   │   ├── adapter_config.json
│   │   ├── adapter_model.safetensors
│   │   └── training_args.json
│   ├── lao_ocr_v2/
│   └── ...
│
├── merged_models/        # โมเดลที่ merge LoRA แล้ว
│   ├── qwen2-vl-2b-lao-ocr/
│   └── ...
│
├── quantized/           # โมเดลที่ quantize แล้ว
│   ├── qwen2-vl-2b-lao-ocr-q4.gguf
│   └── ...
│
└── checkpoints/         # Checkpoints ระหว่าง training
    ├── experiment_20250104_143000/
    │   ├── checkpoint-100/
    │   ├── checkpoint-200/
    │   └── checkpoint-300/
    └── ...
```

---

## 🚀 Quick Start

### 1. ตั้งค่าโครงสร้างโฟลเดอร์

```bash
python setup_models.py
```

สคริปต์นี้จะ:
- สร้างโครงสร้างโฟลเดอร์ทั้งหมด
- ตรวจสอบโมเดลที่มีอยู่
- จัดระเบียบโมเดลให้อยู่ในตำแหน่งที่ถูกต้อง

### 2. ดาวน์โหลดโมเดล

```bash
python download_and_setup_model.py
```

เลือกโมเดลที่ต้องการ:
- **Qwen2-VL-2B-Instruct** (แนะนำ) - 4-5 GB, GPU 8GB+
- **Qwen2-VL-7B-Instruct** - 14-15 GB, GPU 16GB+
- **Qwen2.5-VL-2B-Instruct** (ใหม่กว่า) - 4-5 GB, GPU 8GB+

### 3. ตรวจสอบสถานะ

```bash
python check_system_status.py
```

แสดงข้อมูล:
- Python และ GPU
- Dependencies ที่ติดตั้ง
- โมเดลที่มีอยู่
- Datasets
- Configuration

### 4. ดูรายการโมเดล

```bash
python list_models.py
```

---

## 📥 การดาวน์โหลดโมเดล

### วิธีที่ 1: ใช้สคริปต์ (แนะนำ)

```bash
python download_and_setup_model.py
```

**ข้อดี:**
- ตรวจสอบความพร้อมของระบบ
- เลือกโมเดลได้ง่าย
- ทดสอบโหลดโมเดลอัตโนมัติ
- จัดเก็บในตำแหน่งที่ถูกต้อง

### วิธีที่ 2: ดาวน์โหลดเฉพาะโมเดล

```bash
# Qwen2-VL-2B
python download_qwen2_2b.py

# Qwen2-VL-7B
python download_qwen2_7b.py
```

### วิธีที่ 3: ดาวน์โหลดด้วย Python

```python
from huggingface_hub import snapshot_download

model_name = "Qwen/Qwen2-VL-2B-Instruct"
save_path = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"

snapshot_download(
    repo_id=model_name,
    local_dir=save_path,
    local_dir_use_symlinks=False,
    resume_download=True
)
```

---

## 🎯 การ Fine-tune

### 1. เตรียม Dataset

```bash
# สร้าง sample dataset
python create_sample_dataset.py --num_samples 100

# หรือใช้ dataset ของคุณเอง
# โครงสร้าง:
# datasets/my_dataset/
# ├── images/
# │   ├── 001.png
# │   └── ...
# └── labels/
#     ├── 001.txt
#     └── ...
```

### 2. Fine-tune ด้วย LoRA

```bash
python train_minimal.py \
    --dataset ./datasets/sample_lao \
    --model Qwen/Qwen2-VL-2B-Instruct \
    --epochs 3 \
    --batch_size 4 \
    --learning_rate 2e-4 \
    --output_dir ./models/lora_adapters/lao_ocr_v1
```

**Parameters:**
- `--dataset`: path ของ dataset
- `--model`: ชื่อโมเดล base
- `--epochs`: จำนวน epochs (แนะนำ 3-5)
- `--batch_size`: batch size (ขึ้นกับ VRAM)
- `--learning_rate`: learning rate (แนะนำ 1e-4 ถึง 5e-4)
- `--output_dir`: ที่เก็บ LoRA adapter

### 3. ใช้งาน LoRA Adapter

```python
from transformers import AutoProcessor, Qwen2VLForConditionalGeneration
from peft import PeftModel

# โหลด base model
base_model = Qwen2VLForConditionalGeneration.from_pretrained(
    "./models/base_models/Qwen_Qwen2-VL-2B-Instruct",
    torch_dtype=torch.float16,
    device_map="auto"
)

# โหลด LoRA adapter
model = PeftModel.from_pretrained(
    base_model,
    "./models/lora_adapters/lao_ocr_v1"
)

# ใช้งาน
processor = AutoProcessor.from_pretrained(
    "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
)
```

---

## 🔗 การ Merge LoRA

### Merge LoRA กับ Base Model

```bash
python merge_and_optimize.py \
    --base_model ./models/base_models/Qwen_Qwen2-VL-2B-Instruct \
    --lora_adapter ./models/lora_adapters/lao_ocr_v1 \
    --output_dir ./models/merged_models/qwen2-vl-2b-lao-ocr
```

**ข้อดี:**
- ไม่ต้องโหลด LoRA แยก
- Inference เร็วขึ้น
- ใช้ memory น้อยกว่า

**ข้อเสีย:**
- ใช้พื้นที่มากกว่า (เท่ากับ base model)
- ไม่สามารถสลับ adapter ได้

---

## 📊 การจัดการ Checkpoints

### Auto Checkpoint

ระหว่าง training จะมีการบันทึก checkpoint อัตโนมัติ:

```
models/checkpoints/experiment_20250104_143000/
├── checkpoint-100/
├── checkpoint-200/
└── checkpoint-300/
```

### Resume Training

```bash
python train_minimal.py \
    --dataset ./datasets/sample_lao \
    --resume_from ./models/checkpoints/experiment_20250104_143000/checkpoint-200
```

### ลบ Checkpoints เก่า

```python
from src.checkpoint_manager import CheckpointManager

manager = CheckpointManager(
    checkpoint_dir="./models/checkpoints",
    keep_last_n=3  # เก็บแค่ 3 checkpoint ล่าสุด
)

manager.cleanup_old_checkpoints()
```

---

## 🗜️ การ Quantization

### GGUF (สำหรับ llama.cpp, Ollama)

```bash
# ต้องติดตั้ง llama.cpp ก่อน
python -m llama_cpp.convert \
    ./models/merged_models/qwen2-vl-2b-lao-ocr \
    --outfile ./models/quantized/qwen2-vl-2b-lao-ocr-f16.gguf \
    --outtype f16

# Quantize เป็น Q4
python -m llama_cpp.quantize \
    ./models/quantized/qwen2-vl-2b-lao-ocr-f16.gguf \
    ./models/quantized/qwen2-vl-2b-lao-ocr-q4.gguf \
    Q4_K_M
```

### AWQ (4-bit quantization)

```python
from awq import AutoAWQForCausalLM
from transformers import AutoTokenizer

model_path = "./models/merged_models/qwen2-vl-2b-lao-ocr"
quant_path = "./models/quantized/qwen2-vl-2b-lao-ocr-awq"

model = AutoAWQForCausalLM.from_pretrained(model_path)
tokenizer = AutoTokenizer.from_pretrained(model_path)

# Quantize
model.quantize(tokenizer, quant_config={"zero_point": True, "q_group_size": 128})

# Save
model.save_quantized(quant_path)
tokenizer.save_pretrained(quant_path)
```

---

## 🧹 การจัดการพื้นที่

### ตรวจสอบขนาดโมเดล

```bash
python list_models.py
```

### ลบโมเดลที่ไม่ใช้

```bash
# ลบ checkpoints เก่า
rm -rf models/checkpoints/experiment_old/

# ลบ base model ที่ไม่ใช้
rm -rf models/base_models/Qwen_Qwen2-VL-7B-Instruct/

# เก็บแค่ merged model
rm -rf models/base_models/
rm -rf models/lora_adapters/
```

### แนะนำการจัดเก็บ

**สำหรับ Development:**
```
✅ เก็บ: base_models, lora_adapters, checkpoints (3 ล่าสุด)
❌ ลบ: merged_models, quantized, checkpoints เก่า
```

**สำหรับ Production:**
```
✅ เก็บ: merged_models หรือ quantized
❌ ลบ: base_models, lora_adapters, checkpoints
```

---

## 🔄 Workflow แนะนำ

### 1. Development Workflow

```bash
# 1. Setup
python setup_models.py
python download_and_setup_model.py

# 2. Prepare dataset
python create_sample_dataset.py --num_samples 100

# 3. Fine-tune
python train_minimal.py --dataset ./datasets/sample_lao --epochs 3

# 4. Test
python app.py

# 5. Iterate
# แก้ไข dataset หรือ hyperparameters
# Fine-tune ใหม่
```

### 2. Production Workflow

```bash
# 1. Fine-tune บน development
python train_minimal.py --dataset ./datasets/production --epochs 5

# 2. Merge LoRA
python merge_and_optimize.py \
    --lora_adapter ./models/lora_adapters/lao_ocr_final

# 3. (Optional) Quantize
# สำหรับ deployment บน edge devices

# 4. Deploy
# คัดลอก merged_model ไปยัง production server
```

---

## 📝 Best Practices

### 1. การตั้งชื่อ

**LoRA Adapters:**
```
lao_ocr_v1              # เวอร์ชัน
lao_ocr_20250104        # วันที่
lao_ocr_handwritten     # ประเภท
lao_ocr_v1_epoch5       # รายละเอียด
```

**Merged Models:**
```
qwen2-vl-2b-lao-ocr
qwen2-vl-2b-lao-handwritten
qwen2-vl-7b-lao-ocr-v2
```

### 2. Version Control

```bash
# เก็บ config ของแต่ละ experiment
models/lora_adapters/lao_ocr_v1/
├── adapter_config.json
├── adapter_model.safetensors
├── training_args.json
└── README.md  # บันทึกรายละเอียด
```

### 3. Backup

```bash
# Backup LoRA adapters (ขนาดเล็ก ~10-100 MB)
tar -czf lora_backup.tar.gz models/lora_adapters/

# Backup merged models (ขนาดใหญ่ ~4-15 GB)
# ใช้ cloud storage หรือ external drive
```

---

## 🆘 Troubleshooting

### โมเดลดาวน์โหลดไม่สำเร็จ

```bash
# ตรวจสอบ internet
ping huggingface.co

# ตรวจสอบพื้นที่
df -h

# ดาวน์โหลดต่อ (resume)
python download_and_setup_model.py
```

### Out of Memory

```bash
# ลด batch size
python train_minimal.py --batch_size 2

# ใช้ gradient checkpointing
python train_minimal.py --gradient_checkpointing

# ใช้ 4-bit quantization
python train_minimal.py --load_in_4bit
```

### โมเดลโหลดไม่ได้

```python
# ตรวจสอบว่ามีไฟล์ครบ
import os
from pathlib import Path

model_path = Path("./models/base_models/Qwen_Qwen2-VL-2B-Instruct")

required_files = [
    "config.json",
    "model.safetensors",  # หรือ pytorch_model.bin
    "tokenizer.json",
    "tokenizer_config.json"
]

for file in required_files:
    file_path = model_path / file
    if file_path.exists():
        print(f"✅ {file}")
    else:
        print(f"❌ {file} - ไม่พบ")
```

---

## 📚 เอกสารเพิ่มเติม

- [README.md](README.md) - คู่มือหลัก
- [HOW_TO_FINETUNE.md](HOW_TO_FINETUNE.md) - วิธี fine-tune
- [QUICK_START.md](QUICK_START.md) - เริ่มต้นอย่างรวดเร็ว
- [QWEN_VERSIONS_GUIDE.md](QWEN_VERSIONS_GUIDE.md) - เปรียบเทียบโมเดล Qwen

---

**Made with ❤️ for Lao OCR**
