# ⚡ Quick Reference - Resume System

**อ้างอิงเร็ว สำหรับระบบ Resume Training**

---

## 🎯 สถานะ Training

| สถานะ | ไอคอน | ความหมาย | การแสดงผล |
|------|------|---------|-----------|
| **Completed** | ✅ | Training เสร็จสมบูรณ์ | พื้นหลังสีเขียว + แนะนำทางเลือก |
| **Incomplete** | ⚠️ | Training ถูกยกเลิก/หยุด | พื้นหลังสีส้ม + ปุ่ม Resume |
| **No Pending** | ℹ️ | ไม่มีงานค้าง | UI ปกติ |

---

## 🔄 Flow การทำงาน

```
เปิดโปรแกรม
    ↓
ตรวจสอบ checkpoint
    ↓
    ├─→ ไม่มี → UI ปกติ
    ├─→ Completed → แสดงผลลัพธ์ + ทางเลือก
    └─→ Incomplete → แสดงปุ่ม Resume
```

---

## 📋 ทางเลือกตามสถานะ

### ✅ Training เสร็จแล้ว

| ทางเลือก | วิธีทำ | เมื่อไหร่ควรใช้ |
|---------|--------|----------------|
| **Fine-tune ต่อ** | เลือกโมเดล + dataset ใหม่ | ต้องการปรับปรุงโมเดลต่อ |
| **ทดสอบโมเดล** | Tab Testing → อัพโหลดรูป | ต้องการดูผลลัพธ์ |
| **Export โมเดล** | Tab Export → เลือกรูปแบบ | ต้องการนำไปใช้งาน |
| **เริ่มใหม่** | ลบ checkpoint → เริ่มต้น | ต้องการเทรนโมเดลใหม่ |

### ⚠️ Training ถูกยกเลิก

| ทางเลือก | วิธีทำ | เมื่อไหร่ควรใช้ |
|---------|--------|----------------|
| **Resume** | คลิก "▶️ ทำงานต่อ" | ต้องการเทรนต่อ |
| **ลบและเริ่มใหม่** | คลิก "🗑️ ลบและเริ่มใหม่" | ต้องการเริ่มใหม่ทั้งหมด |

---

## 🔧 Model Selector

### ประเภทโมเดล

| ประเภท | ไอคอน | คำอธิบาย | ตัวอย่าง |
|-------|------|---------|---------|
| **Base Model** | 🆕 | โมเดลใหม่จาก HuggingFace | Qwen2-VL-2B |
| **Fine-tuned (Completed)** | ✅ | โมเดลที่เทรนเสร็จแล้ว | lao_ocr_v1 (1000/1000) |
| **Fine-tuned (Incomplete)** | ⚠️ | โมเดลที่เทรนยังไม่เสร็จ | lao_ocr_test (455/1000) |

### การเลือกโมเดล

```python
# ใน UI
1. ไปที่ Tab "Model"
2. คลิก Dropdown "Select Model"
3. เลือกโมเดล:
   - ⭐ Qwen2-VL-2B (แนะนำ) - โมเดลใหม่
   - ✅ lao_ocr_v1 - โมเดลที่เทรนแล้ว
```

---

## 💻 คำสั่ง CLI

### ทดสอบ Resume Manager
```bash
python -c "
from src.resume_manager import ResumeManager
rm = ResumeManager()
info = rm.get_resume_info()
print(info)
"
```

### ทดสอบ Model Selector
```bash
python src/model_selector.py
```

### เปิดโปรแกรม
```bash
python app_stable.py
```

---

## 🐛 Troubleshooting

### ปัญหา: แจ้งเตือนแม้ training เสร็จแล้ว

**สาเหตุ:** ระบบเก่ายังไม่ตรวจสอบสถานะ

**แก้ไข:**
```bash
# อัปเดตโค้ด
git pull origin main

# หรือ ลบ checkpoint เก่า
rm -rf training_states/current_training.json
```

### ปัญหา: ไม่เห็นโมเดลที่ fine-tune

**สาเหตุ:** โมเดลไม่อยู่ใน `models/lora_adapters/`

**แก้ไข:**
```bash
# ตรวจสอบโฟลเดอร์
ls models/lora_adapters/

# ถ้าไม่มี ให้เทรนโมเดลก่อน
```

### ปัญหา: Resume ไม่ได้

**สาเหตุ:** Checkpoint ไม่ครบหรือเสียหาย

**แก้ไข:**
```bash
# ตรวจสอบ checkpoint
python -c "
from src.resume_manager import ResumeManager
rm = ResumeManager()
can_resume, msg = rm.validate_resume_capability('path/to/checkpoint')
print(f'Can resume: {can_resume}')
print(f'Message: {msg}')
"
```

---

## 📊 ตัวอย่าง Output

### Training Completed
```
✅ Training เสร็จสมบูรณ์แล้ว!

📊 ผลลัพธ์:
  - Experiment: lao_ocr_v1
  - Final Loss: 0.0234
  - Total Steps: 1000/1000
  - Model Path: ./models/lora_adapters/lao_ocr_v1/checkpoint-1000

🎯 ทางเลือกต่อไป:
  1. Fine-tune ต่อด้วย dataset ใหม่
  2. ทดสอบโมเดล
  3. Export โมเดล
  4. เริ่มโปรเจ็กต์ใหม่
```

### Training Incomplete
```
⚠️ พบงาน Training ที่ถูกยกเลิก!

📊 สถานะ: ⚠️ INCOMPLETE (ยังไม่เสร็จ)
📈 ความคืบหน้า: 45.5% (Step 455/1000)
⏳ เหลืออีก: 545 steps
📉 Current Loss: 0.1234

🤔 คุณต้องการทำงานต่อจากจุดที่ค้างไว้หรือไม่?

[▶️ ทำงานต่อ]  [🗑️ ลบและเริ่มใหม่]
```

---

## 🔑 Key Files

| ไฟล์ | หน้าที่ | ตำแหน่ง |
|-----|--------|---------|
| `resume_manager.py` | จัดการ Resume | `src/resume_manager.py` |
| `model_selector.py` | เลือกโมเดล | `src/model_selector.py` |
| `app_stable.py` | UI หลัก | `app_stable.py` |
| `current_training.json` | State ปัจจุบัน | `training_states/current_training.json` |
| `trainer_state.json` | State ของ Trainer | `checkpoints/*/trainer_state.json` |

---

## 🎨 UI Components

### Alert Box (Completed)
```html
<div style="background-color: #e8f5e9; border-left: 4px solid #4CAF50;">
  ✅ Training เสร็จสมบูรณ์แล้ว!
</div>
```

### Alert Box (Incomplete)
```html
<div style="background-color: #fff8e1; border-left: 4px solid #FF9800;">
  ⚠️ พบงาน Training ที่ถูกยกเลิก!
</div>
```

### Progress Bar
```html
<div style="background: #f0f0f0; height: 20px;">
  <div style="background: linear-gradient(90deg, #4CAF50, #45a049); width: 45.5%;">
    45.5%
  </div>
</div>
```

---

## 📱 Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Ctrl + R` | Refresh page |
| `Ctrl + Shift + R` | Hard refresh |
| `F5` | Reload |

---

## 🔗 Related Links

- [Full Documentation](RESUME_SYSTEM_IMPROVEMENTS.md)
- [Lao Version](SUMMARY_LAO.md)
- [Main README](README.md)
- [Troubleshooting Guide](docs/TROUBLESHOOTING.md)

---

## 📞 Support

**หากมีปัญหา:**
1. อ่าน [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)
2. ตรวจสอบ logs ใน `logs/`
3. ดู [BUG_TRACKER.md](docs/BUG_TRACKER.md)

---

**Last Updated:** 2025-10-08  
**Version:** 2.0
