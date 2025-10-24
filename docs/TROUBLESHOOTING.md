# 🔧 Troubleshooting Guide

คู่มือแก้ปัญหาที่พบบ่อย

---

## 🖼️ ปัญหาการ Upload ภาพ

### ❌ Error: upload_id=undefined (404)

**อาการ:**
```
Response {type: 'basic', url: 'http://127.0.0.1:7860/gradio_api/upload_progress?upload_id=undefined', redirected: false, status: 404, ok: false}
```

**สาเหตุ:**
- Gradio Image component มีปัญหากับ upload tracking
- Version ของ Gradio อาจไม่รองรับ

**วิธีแก้ไข:**

1. **Restart แอป:**
   ```bash
   # กด Ctrl+C ที่ terminal
   # รันใหม่
   python app.py
   ```

2. **Clear Browser Cache:**
   - กด Ctrl+Shift+Delete
   - เลือก "Cached images and files"
   - Clear data
   - Refresh หน้าเว็บ (F5)

3. **ใช้ Browser อื่น:**
   - ลอง Chrome, Firefox, หรือ Edge
   - บางครั้งปัญหาอยู่ที่ browser

4. **Update Gradio:**
   ```bash
   pip install --upgrade gradio
   ```

**หมายเหตุ:**
- Error นี้ไม่กระทบการทำงาน
- ภาพยังสามารถ upload ได้ปกติ
- เป็นแค่ warning จาก progress tracking

---

## 🤖 ปัญหาโมเดล

### ❌ Model not found

**อาการ:**
```
Error: Model not found at ./models/base_models/...
```

**วิธีแก้ไข:**

1. **ตรวจสอบว่ามีโมเดลหรือไม่:**
   ```bash
   python list_models.py
   ```

2. **ย้ายโมเดลจาก cache:**
   ```bash
   python auto_setup_models.py
   ```

3. **ดาวน์โหลดโมเดลใหม่:**
   ```bash
   python download_and_setup_model.py
   ```

### ❌ Fine-tuned model not found

**อาการ:**
- เลือก "Fine-tuned Model" แต่ไม่มีโมเดล

**วิธีแก้ไข:**

1. **ตรวจสอบว่า fine-tune แล้วหรือยัง:**
   ```bash
   ls models/lora_adapters/
   ```

2. **Fine-tune โมเดล:**
   ```bash
   python train_minimal.py --dataset ./datasets/sample_lao --epochs 3
   ```

3. **ใช้ Base Model แทน:**
   - เลือก "Base Model (โมเดลต้นฉบับ)"

---

## 🎮 ปัญหา GPU

### ❌ CUDA not available

**อาการ:**
```
⚠️ CUDA ไม่พร้อมใช้งาน
```

**วิธีแก้ไข:**

1. **ตรวจสอบ GPU:**
   ```bash
   nvidia-smi
   ```

2. **ติดตั้ง PyTorch with CUDA:**
   ```bash
   pip uninstall torch torchvision torchaudio
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

3. **Restart computer:**
   - บางครั้งต้อง restart เพื่อให้ CUDA ทำงาน

### ❌ Out of Memory (OOM)

**อาการ:**
```
RuntimeError: CUDA out of memory
```

**วิธีแก้ไข:**

1. **ลด batch size:**
   ```bash
   python train_minimal.py --batch_size 2
   ```

2. **เปิด gradient checkpointing:**
   ```bash
   python train_minimal.py --gradient_checkpointing
   ```

3. **ใช้ 4-bit quantization:**
   ```bash
   python train_minimal.py --load_in_4bit
   ```

4. **ล้าง GPU cache:**
   ```python
   import torch
   torch.cuda.empty_cache()
   ```

---

## 📁 ปัญหา Dataset

### ❌ Dataset not found

**อาการ:**
```
Error: Dataset path not found
```

**วิธีแก้ไข:**

1. **ตรวจสอบ path:**
   ```bash
   ls datasets/
   ```

2. **สร้าง sample dataset:**
   ```bash
   python create_sample_dataset.py --num_samples 100
   ```

3. **ใช้ absolute path:**
   ```bash
   python train_minimal.py --dataset G:/TRANINGMODEL/datasets/sample_lao
   ```

### ❌ Invalid dataset structure

**อาการ:**
```
Error: Missing images/ or labels/ folder
```

**วิธีแก้ไข:**

โครงสร้างที่ถูกต้อง:
```
datasets/your_dataset/
├── images/
│   ├── 001.png
│   ├── 002.png
│   └── ...
└── labels/
    ├── 001.txt
    ├── 002.txt
    └── ...
```

---

## 🌐 ปัญหา Web UI

### ❌ Cannot access http://127.0.0.1:7860

**วิธีแก้ไข:**

1. **ตรวจสอบว่าแอปรันอยู่:**
   - ดูที่ terminal ว่ามี "Running on local URL: http://127.0.0.1:7860"

2. **ลอง port อื่น:**
   ```python
   # แก้ไขใน app.py
   demo.launch(server_port=7861)
   ```

3. **ปิด firewall:**
   - Windows Firewall อาจบล็อก

### ❌ UI ช้า

**วิธีแก้ไข:**

1. **ปิด tab อื่นๆ:**
   - ใช้แค่ tab ที่ต้องการ

2. **ลด batch size:**
   - ถ้าทำ batch inference

3. **Restart แอป:**
   ```bash
   # Ctrl+C แล้วรันใหม่
   python app.py
   ```

---

## 🐍 ปัญหา Python

### ❌ Module not found

**อาการ:**
```
ModuleNotFoundError: No module named 'xxx'
```

**วิธีแก้ไข:**

1. **ติดตั้ง dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **ตรวจสอบ virtual environment:**
   ```bash
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **ติดตั้ง package เฉพาะ:**
   ```bash
   pip install transformers torch gradio
   ```

### ❌ Python version incompatible

**อาการ:**
```
Python 3.7 is not supported
```

**วิธีแก้ไข:**

1. **ติดตั้ง Python 3.10+:**
   - ดาวน์โหลดจาก python.org
   - ติดตั้ง Python 3.10 หรือใหม่กว่า

2. **สร้าง virtual environment ใหม่:**
   ```bash
   python3.10 -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

---

## 💾 ปัญหาพื้นที่ดิสก์

### ❌ No space left on device

**วิธีแก้ไข:**

1. **ลบ cache:**
   ```bash
   # HuggingFace cache
   rm -rf ~/.cache/huggingface/
   
   # Pip cache
   pip cache purge
   ```

2. **ลบ checkpoints เก่า:**
   ```bash
   rm -rf models/checkpoints/old_experiment/
   ```

3. **ใช้ symbolic link:**
   - แทนการคัดลอกโมเดล

---

## 🔄 ปัญหา Training

### ❌ Training ช้ามาก

**วิธีแก้ไข:**

1. **เปิด GPU optimization:**
   ```bash
   python train_gpu_optimized.py --enable_amp
   ```

2. **เพิ่ม num_workers:**
   ```bash
   python train_gpu_optimized.py --num_workers 8
   ```

3. **ลด dataset size:**
   - ใช้ subset ของ dataset

### ❌ Loss ไม่ลด

**วิธีแก้ไข:**

1. **ลด learning rate:**
   ```bash
   python train_minimal.py --learning_rate 1e-4
   ```

2. **เพิ่ม epochs:**
   ```bash
   python train_minimal.py --epochs 10
   ```

3. **ตรวจสอบ dataset:**
   - Label ถูกต้องหรือไม่
   - มีความหลากหลายหรือไม่

---

## 📝 Quick Fixes

### ปัญหาทั่วไป:

```bash
# 1. Restart แอป
# Ctrl+C แล้วรันใหม่
python app.py

# 2. Clear cache
pip cache purge
rm -rf ~/.cache/huggingface/

# 3. Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# 4. Check GPU
python test_gpu_simple.py

# 5. Check system
python check_system_status.py
```

---

## 🆘 ยังแก้ไม่ได้?

### ขั้นตอนการ Debug:

1. **เก็บ error message:**
   - Copy error message ทั้งหมด
   - Screenshot ถ้าจำเป็น

2. **ตรวจสอบ logs:**
   ```bash
   # ดู logs
   cat logs/app.log
   ```

3. **ทดสอบแยกส่วน:**
   ```bash
   # ทดสอบ GPU
   python test_gpu_simple.py
   
   # ทดสอบโมเดล
   python list_models.py
   
   # ทดสอบ dataset
   python check_dataset.py
   ```

4. **ลอง minimal example:**
   ```bash
   # ใช้ sample dataset
   python create_sample_dataset.py --num_samples 10
   python train_minimal.py --dataset ./datasets/sample_lao --epochs 1
   ```

---

## 📚 เอกสารเพิ่มเติม

- [README.md](README.md) - คู่มือหลัก
- [SETUP_COMPLETE.md](SETUP_COMPLETE.md) - การติดตั้ง
- [GPU_OPTIMIZATION_GUIDE.md](GPU_OPTIMIZATION_GUIDE.md) - GPU optimization
- [TESTING_GUIDE.md](TESTING_GUIDE.md) - การทดสอบ
- [MODEL_MANAGEMENT.md](MODEL_MANAGEMENT.md) - การจัดการโมเดล

---

**Made with ❤️ for Lao OCR**

**Version:** 1.0.0  
**Last Updated:** 2025-10-04
