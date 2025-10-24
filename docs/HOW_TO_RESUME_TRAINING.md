# วิธีทำงานต่อจาก Checkpoint 20,000

## 🎯 สถานะปัจจุบัน

จากไฟล์ `training_states/current_training.json`:
- **Experiment:** lao_ocr_20251005_214543
- **Progress:** 87.19% (20,000/22,938 steps)
- **เหลืออีก:** 2,938 steps (~2 ชั่วโมง)
- **Checkpoint:** `models/lora_adapters/lao_ocr_20251005_214543/checkpoint-20000`

## ⚠️ ปัญหาที่พบ

การเทรนปัจจุบันเริ่มใหม่จาก step 0 แทนที่จะทำงานต่อจาก checkpoint 20,000 เนื่องจาก:
1. ไฟล์ `train_lao_ocr.py` ไม่รองรับ `resume_from_checkpoint`
2. `training_manager.py` ไม่มีการส่ง checkpoint path ไปยัง Trainer

## ✅ วิธีแก้ไข (ทำเสร็จแล้ว)

### 1. แก้ไข `src/training_manager.py`
เพิ่มการรองรับ `resume_from_checkpoint`:
- เพิ่ม parameter `resume_from_checkpoint` ใน `setup_training()`
- เพิ่มการเรียก `trainer.train(resume_from_checkpoint=...)` ใน `start_training()`

### 2. สร้างสคริปต์ `resume_from_checkpoint.py`
สคริปต์ใหม่ที่:
- ตรวจจับ checkpoint อัตโนมัติจาก `current_training.json`
- โหลด model และ dataset
- ทำงานต่อจาก checkpoint ที่ระบุ

## 🚀 วิธีใช้งาน

### วิธีที่ 1: ใช้ Batch File (แนะนำ)

```batch
RESUME_TRAINING.bat
```

### วิธีที่ 2: ใช้ Python Script โดยตรง

```bash
# Auto-detect checkpoint จาก current_training.json
python resume_from_checkpoint.py

# หรือระบุ checkpoint เอง
python resume_from_checkpoint.py --checkpoint ./models/lora_adapters/lao_ocr_20251005_214543/checkpoint-20000
```

### วิธีที่ 3: ระบุ Dataset เอง (ถ้า auto-detect ไม่ได้)

```bash
python resume_from_checkpoint.py --dataset ./datasets/sample_lao
```

## 📋 ขั้นตอนการทำงาน

สคริปต์จะทำงานตามลำดับ:

1. **ตรวจสอบ Pending Training**
   - อ่าน `current_training.json`
   - ตรวจสอบว่า checkpoint มีอยู่จริง
   - แสดงข้อมูล progress

2. **โหลด Dataset**
   - ใช้ `./datasets/sample_lao` (default)
   - Split เป็น train/val/test (80/10/10)

3. **โหลด Model**
   - โหลด Qwen2-VL-2B-Instruct
   - โหลด LoRA weights จาก checkpoint

4. **Setup Training**
   - สร้าง Trainer configuration
   - ตั้งค่า resume_from_checkpoint

5. **เริ่ม Training**
   - ทำงานต่อจาก step 20,000
   - เหลืออีก 2,938 steps
   - ประมาณการเวลา: ~2 ชั่วโมง

## 📊 ตรวจสอบสถานะ

ใช้สคริปต์ทดสอบ:

```bash
python test_resume_detection.py
```

จะแสดง:
- Experiment name
- Checkpoint path
- Progress percentage
- Current step / Total steps
- Metrics (loss, learning rate)
- Validation status

## 🔍 ตรวจสอบว่าทำงานต่อจริงหรือไม่

เมื่อเริ่ม training ให้ดู log:

### ✅ ถูกต้อง (Resume จาก checkpoint)
```
Resuming training from: models/lora_adapters/lao_ocr_20251005_214543/checkpoint-20000
{'loss': 0.22, 'grad_norm': 15.0, 'learning_rate': 2.999e-05, 'epoch': 0.87}
  87%|████████████████████████████████████▊      | 20001/22938 [...]
```

### ❌ ผิดพลาด (เริ่มใหม่)
```
Starting training from scratch
{'loss': 6.83, 'grad_norm': 104.5, 'learning_rate': 5.4e-07, 'epoch': 0.0}
  0%|                                            | 1/22938 [...]
```

สังเกต:
- Loss ต้องเริ่มที่ ~0.22 (ไม่ใช่ 6.83)
- Step ต้องเริ่มที่ 20,001 (ไม่ใช่ 1)
- Epoch ต้องเป็น ~0.87 (ไม่ใช่ 0.0)

## 🛠️ Troubleshooting

### ปัญหา: Dataset not found

```bash
python resume_from_checkpoint.py --dataset ./datasets/sample_lao
```

### ปัญหา: Checkpoint not found

ตรวจสอบว่า checkpoint มีอยู่จริง:
```bash
dir models\lora_adapters\lao_ocr_20251005_214543\checkpoint-20000
```

### ปัญหา: Out of memory

ลด batch size ในไฟล์ (ถ้าจำเป็น):
- แก้ไข `resume_from_checkpoint.py` บรรทัด ~245
- เปลี่ยน `batch_size = 1` เป็นค่าที่เล็กกว่า (แต่ 1 เป็นค่าต่ำสุดแล้ว)

## 📝 หมายเหตุ

1. **ไม่ต้องหยุดการเทรนปัจจุบัน** - ถ้ากำลังเทรนอยู่ ให้รอจนเสร็จก่อน
2. **Checkpoint 20,000 ยังคงอยู่** - ไม่ถูกลบหรือเขียนทับ
3. **Resume ได้หลายครั้ง** - ถ้าหยุดกลางคัน สามารถ resume ต่อได้อีก
4. **Auto-detection ทำงาน** - ระบบจะหา checkpoint ล่าสุดอัตโนมัติ

## 🎉 เมื่อเสร็จสมบูรณ์

Model ที่เทรนเสร็จจะอยู่ที่:
```
models/lora_adapters/lao_ocr_20251005_214543/
```

สามารถใช้งานได้ทันทีผ่าน:
- Gradio UI (app_stable.py)
- Python API (model_manager.py)
- Command line (test_ocr_inference.py)

## 📚 ไฟล์ที่เกี่ยวข้อง

- `resume_from_checkpoint.py` - สคริปต์หลักสำหรับ resume
- `src/training_manager.py` - Training manager (แก้ไขแล้ว)
- `src/resume_manager.py` - Resume detection system
- `training_states/current_training.json` - สถานะการเทรนปัจจุบัน
- `RESUME_TRAINING.bat` - Batch file สำหรับรัน resume
- `test_resume_detection.py` - ทดสอบการตรวจจับ checkpoint

## 💡 Tips

1. **ตรวจสอบก่อนรัน:** ใช้ `test_resume_detection.py` เพื่อดูสถานะ
2. **Monitor GPU:** ใช้ `nvidia-smi` เพื่อดู GPU utilization
3. **Check logs:** ดู log เพื่อยืนยันว่า resume ถูกต้อง
4. **Backup checkpoint:** สำรองข้อมูล checkpoint-20000 ก่อนรัน (optional)

---

**สร้างเมื่อ:** 2025-10-08  
**สถานะ:** ✅ พร้อมใช้งาน  
**ทดสอบแล้ว:** ระบบตรวจจับ checkpoint ทำงานถูกต้อง
