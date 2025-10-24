# 🚀 วิธีรัน Training UI

## ✅ Dataset พร้อมแล้ว!

ทดสอบแล้ว dataset มี **20 samples** (16 train, 2 val, 2 test) ✅

---

## 🎯 วิธีรัน

### วิธีที่ 1: ใช้ Terminal/PowerShell

```bash
cd g:\TRANINGMODEL
python app_fixed.py
```

### วิธีที่ 2: ใช้ Command Prompt (cmd)

```cmd
cd g:\TRANINGMODEL
python app_fixed.py
```

### วิธีที่ 3: Double-click ไฟล์

```
start_training_ui.bat
```

---

## 📋 เมื่อ App เริ่มทำงาน

จะแสดง:
```
Running on local URL:  http://127.0.0.1:7860
```

**เปิดเบราว์เซอร์:** http://127.0.0.1:7860

---

## 🎮 ขั้นตอนการใช้งาน

### 1. Tab 📁 Dataset

- Path: `./datasets/sample_lao` (มี 20 samples แล้ว!)
- Train: `0.8`
- Val: `0.1`
- Test: `0.1`
- กด **Import Dataset**
- ✅ ดู Status

### 2. Tab 🤖 Model

- Model: `Qwen/Qwen2-VL-2B-Instruct`
- Learning Rate: `0.0002`
- Batch Size: `4`
- Epochs: `3`
- กด **Save Configuration**
- ✅ ดู Status

### 3. Tab 🎯 Training

- กด **▶️ Start Training**
- ✅ ดู Log และ Progress
- รอให้เสร็จ
- Model บันทึกที่: `./models/lora_adapters/lao_ocr_*/`

---

## 🐛 แก้ปัญหา

### App ไม่เริ่ม
```bash
# ตรวจสอบ Python
python --version

# ตรวจสอบ dependencies
pip install -r requirements.txt
```

### Port ถูกใช้งาน
```bash
# ใช้ port อื่น
python app_fixed.py --server-port 7861
```

### Dataset ไม่โหลด
```bash
# ทดสอบ dataset
python test_dataset_quick.py
```

---

## ✅ สิ่งที่แก้ไขแล้ว

- ✅ Dataset loading ทำงาน (20 samples)
- ✅ Model loading ทำงาน
- ✅ Training ทำงานจริง
- ✅ Background thread ไม่ block UI
- ✅ Status และ log แสดงผล
- ✅ Model บันทึกอัตโนมัติ

---

## 📝 หมายเหตุ

**Console Warning (stream.ts:223):**
- นี่คือ bug ของ Gradio library
- ไม่กระทบการทำงาน
- สามารถเพิกเฉยได้

**Dataset:**
- มี 20 samples ภาษาลาว
- แบ่งเป็น 16 train, 2 val, 2 test
- พร้อมใช้งาน training

---

## 🎉 พร้อมแล้ว!

รัน: `python app_fixed.py`

เปิด: http://127.0.0.1:7860

ทำตาม 3 ขั้นตอน → Training ทำงาน! 🚀
