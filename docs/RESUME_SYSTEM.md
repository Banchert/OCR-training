# 🔄 ระบบ Auto Resume Training

## 📋 ภาพรวม

ระบบ Auto Resume ช่วยให้คุณสามารถทำงานต่อจากจุดที่ค้างไว้ได้อัตโนมัติ เมื่อ:
- 💻 คอมพิวเตอร์ปิดโดยไม่ตั้งใจ
- ⚡ ไฟดับ
- ❌ Training ล้มเหลว
- 🛑 หยุด Training ชั่วคราว

## ✨ Features

### 1. **Auto Save Checkpoints**
- บันทึก checkpoint อัตโนมัติทุก N steps
- เก็บ model state, optimizer state, และ metrics
- บันทึก random states เพื่อความสม่ำเสมอ

### 2. **Auto Detect Pending Training**
- ตรวจจับงานที่ค้างไว้เมื่อเปิดโปรแกรม
- แสดงแจ้งเตือนผ่าน Web UI
- แสดงความคืบหน้าและสถานะ

### 3. **One-Click Resume**
- กดปุ่มเดียวเพื่อทำงานต่อ
- โหลด checkpoint อัตโนมัติ
- ทำงานต่อจากจุดที่หยุดไว้

### 4. **Error Recovery**
- กู้คืนงานที่ล้มเหลว
- แสดง error message
- ให้เลือกว่าจะทำงานต่อหรือเริ่มใหม่

## 🚀 วิธีใช้งาน

### 1. เริ่มต้นใช้งาน

```bash
# รัน app ที่มีระบบ Resume
python app_with_resume.py
```

### 2. ทดสอบระบบ Resume

```bash
# ทดสอบระบบ Resume
python test_resume_system.py
```

### 3. เมื่อเปิดโปรแกรม

ถ้ามีงานที่ค้างไว้ จะเห็น:

```
⚠️ พบงาน Training ที่ค้างไว้!

Experiment: lao_ocr_training_v1
สถานะ: IN_PROGRESS
ความคืบหน้า: 25.0% (Epoch 1, Step 250/1000)
อัปเดตล่าสุด: 2025-10-05T19:30:00

คุณต้องการทำงานต่อจากจุดที่ค้างไว้หรือไม่?

[▶️ ทำงานต่อ (Resume)]  [🗑️ ลบและเริ่มใหม่]
```

### 4. กดปุ่ม Resume

- **▶️ ทำงานต่อ:** โหลด checkpoint และทำงานต่อ
- **🗑️ ลบและเริ่มใหม่:** ลบข้อมูลเก่าและเริ่มใหม่

## 📁 โครงสร้างไฟล์

```
TRANINGMODEL/
├── src/
│   └── resume_manager.py          # Resume Manager class
├── checkpoints/                    # Checkpoint files
│   ├── checkpoint_epoch1_step250.pt
│   └── checkpoint_best.pt
├── training_states/                # Training state files
│   ├── current_training.json      # Current state
│   └── lao_ocr_training_v1_state.json
├── app_with_resume.py             # App with Resume UI
└── test_resume_system.py          # Test script
```

## 🔧 การทำงานภายใน

### 1. บันทึกสถานะ (Save State)

```python
resume_manager.save_training_state(
    experiment_name="lao_ocr_v1",
    epoch=1,
    step=250,
    total_steps=1000,
    metrics={'train_loss': 0.45},
    config={'batch_size': 4},
    checkpoint_path="./checkpoints/checkpoint.pt"
)
```

### 2. ตรวจสอบงานค้าง (Check Pending)

```python
pending = resume_manager.check_pending_training()
if pending:
    print(f"Found: {pending['experiment_name']}")
    print(f"Progress: {pending['progress_percent']}%")
```

### 3. ดึงข้อมูล Resume (Get Info)

```python
info = resume_manager.get_resume_info()
if info['has_pending']:
    checkpoint_path = info['checkpoint_path']
    epoch = info['epoch']
    step = info['step']
```

### 4. ทำเครื่องหมายเสร็จสิ้น (Mark Complete)

```python
resume_manager.mark_training_completed("lao_ocr_v1")
```

### 5. ทำเครื่องหมายล้มเหลว (Mark Failed)

```python
resume_manager.mark_training_failed(
    "lao_ocr_v1",
    error_message="CUDA out of memory"
)
```

## 📊 Training State Format

```json
{
  "experiment_name": "lao_ocr_training_v1",
  "status": "in_progress",
  "epoch": 1,
  "step": 250,
  "total_steps": 1000,
  "progress_percent": 25.0,
  "metrics": {
    "train_loss": 0.45,
    "eval_loss": 0.50,
    "learning_rate": 0.0002
  },
  "config": {
    "model_name": "Qwen2-VL-2B-Instruct",
    "batch_size": 4,
    "num_epochs": 3
  },
  "checkpoint_path": "./checkpoints/checkpoint_epoch1_step250.pt",
  "last_updated": "2025-10-05T19:30:00",
  "can_resume": true
}
```

## 🎯 Integration กับ Training Script

### ตัวอย่างการใช้งานใน Training Loop:

```python
from src.resume_manager import ResumeManager
from src.checkpoint_manager import CheckpointManager

resume_manager = ResumeManager()
checkpoint_manager = CheckpointManager()

# ตรวจสอบว่ามี pending training หรือไม่
resume_info = resume_manager.get_resume_info()

if resume_info['has_pending']:
    # Resume from checkpoint
    checkpoint_path = resume_info['checkpoint_path']
    epoch, step, metrics = checkpoint_manager.restore_checkpoint(
        checkpoint_path, model, optimizer, scheduler
    )
    start_epoch = epoch
    start_step = step
else:
    # Start from scratch
    start_epoch = 0
    start_step = 0

# Training loop
for epoch in range(start_epoch, num_epochs):
    for step, batch in enumerate(train_dataloader, start=start_step):
        # Training step
        loss = train_step(batch)
        
        # Save checkpoint every N steps
        if step % save_steps == 0:
            checkpoint_path = checkpoint_manager.save_checkpoint(
                model, optimizer, scheduler,
                epoch, step, metrics, config
            )
            
            # Save training state
            resume_manager.save_training_state(
                experiment_name="lao_ocr_v1",
                epoch=epoch,
                step=step,
                total_steps=total_steps,
                metrics=metrics,
                config=config,
                checkpoint_path=checkpoint_path
            )

# Mark as completed
resume_manager.mark_training_completed("lao_ocr_v1")
```

## 🛠️ API Reference

### ResumeManager

#### Methods:

- **`save_training_state()`** - บันทึกสถานะการ training
- **`mark_training_completed()`** - ทำเครื่องหมายว่าเสร็จสมบูรณ์
- **`mark_training_failed()`** - ทำเครื่องหมายว่าล้มเหลว
- **`check_pending_training()`** - ตรวจสอบงานที่ค้างไว้
- **`get_resume_info()`** - ดึงข้อมูล resume
- **`clear_pending_training()`** - ลบข้อมูล pending
- **`get_all_training_history()`** - ดึงประวัติทั้งหมด
- **`validate_resume_capability()`** - ตรวจสอบว่า resume ได้หรือไม่

## 📝 สถานะที่เป็นไปได้

- **`in_progress`** - กำลัง training อยู่
- **`completed`** - เสร็จสมบูรณ์แล้ว
- **`failed`** - ล้มเหลว (สามารถ resume ได้)

## 🔍 Troubleshooting

### ปัญหา: ไม่พบ checkpoint

```python
# ตรวจสอบว่า checkpoint มีอยู่จริง
can_resume, message = resume_manager.validate_resume_capability(checkpoint_path)
if not can_resume:
    print(f"Cannot resume: {message}")
```

### ปัญหา: ต้องการเริ่มใหม่

```python
# ลบข้อมูล pending
resume_manager.clear_pending_training()
```

### ปัญหา: ต้องการดูประวัติ

```python
# ดูประวัติทั้งหมด
history = resume_manager.get_all_training_history()
for record in history:
    print(f"{record['experiment_name']}: {record['status']}")
```

## 🎉 ข้อดีของระบบ Resume

1. **ประหยัดเวลา** - ไม่ต้อง train ใหม่ตั้งแต่ต้น
2. **ประหยัดพลังงาน** - ไม่เสีย GPU time
3. **ปลอดภัย** - กู้คืนได้เมื่อเกิดปัญหา
4. **สะดวก** - กดปุ่มเดียวทำงานต่อได้
5. **ติดตามได้** - เห็นประวัติการ training

## 📞 Support

หากมีปัญหาหรือข้อสงสัย:
1. ดู logs ใน `./logs/`
2. ตรวจสอบ training states ใน `./training_states/`
3. ทดสอบด้วย `test_resume_system.py`
