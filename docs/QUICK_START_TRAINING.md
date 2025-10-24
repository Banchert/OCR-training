# 🚀 Quick Start - Training ที่ทำงานได้จริง!

## ⚡ เริ่มต้นด่วน (3 ขั้นตอน)

### 1️⃣ รัน App ใหม่

```bash
# Double-click หรือรันใน terminal
RUN_FIXED.bat
```

เปิดเบราว์เซอร์: **http://127.0.0.1:7860**

---

### 2️⃣ เตรียม Dataset

**Tab 📁 Dataset:**

1. ใส่ path:
   ```
   ./datasets/sample_lao
   ```

2. ตั้งค่า split:
   - Train: `0.8`
   - Val: `0.1`
   - Test: `0.1`

3. กด **📥 Import Dataset**

4. ✅ ตรวจสอบ Status แสดง "Dataset loaded!"

---

### 3️⃣ ตั้งค่า Model

**Tab 🤖 Model:**

1. Model: `Qwen/Qwen2-VL-2B-Instruct`

2. Parameters:
   - Learning Rate: `0.0002`
   - Batch Size: `4`
   - Epochs: `3`

3. กด **💾 Save Configuration**

4. ✅ ตรวจสอบ Status แสดง "Configuration saved!"

---

### 4️⃣ เริ่ม Training

**Tab 🎯 Training:**

1. กด **▶️ Start Training**

2. ดู Log:
   ```
   🚀 Starting Training...
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   
   📁 Dataset: 100 train, 10 val
   🤖 Model: Qwen/Qwen2-VL-2B-Instruct
   📊 Config: LR=0.0002, Batch=4, Epochs=3
   
   ✅ Model loaded!
   ✅ Datasets created!
   ✅ Trainer ready!
   
   🚀 TRAINING STARTED!
   ```

3. ✅ Training ทำงานใน background!

4. Model จะบันทึกที่:
   ```
   ./models/lora_adapters/lao_ocr_YYYYMMDD_HHMMSS/
   ```

---

## 📊 ดูความคืบหน้า

### ใน UI:
- **Training Status**: สถานะปัจจุบัน
- **Real-time Log**: Log การ training
- **GPU Memory**: การใช้ VRAM

### ใน Console/Terminal:
- รายละเอียดเต็มของ training
- Loss, accuracy, steps
- GPU metrics

---

## 🛑 หยุด Training

กด **⏹️ Stop** ใน UI

หรือ **Ctrl+C** ใน console

---

## ❌ แก้ปัญหา

### "กรุณา Import Dataset"
→ ไปที่ Tab Dataset กด Import

### "กรุณา Save Configuration"
→ ไปที่ Tab Model กด Save

### "Model ไม่พบ"
→ รัน: `python download_qwen2_2b.py`

### "CUDA out of memory"
→ ลด Batch Size เป็น 2 หรือ 1

---

## 🎯 สิ่งที่แก้ไขแล้ว

✅ โหลด dataset จริง  
✅ โหลด model จริง  
✅ เริ่ม training จริง  
✅ แสดง progress และ log  
✅ ทำงาน background ไม่ block UI  
✅ บันทึก model อัตโนมัติ  

---

## 📝 Console Warning (ไม่ต้องกังวล)

```
stream.ts:223 Response {url: '.../upload_progress?upload_id=undefined', status: 404}
```

**คำอธิบาย**: Bug ของ Gradio library (JavaScript)  
**ผลกระทบ**: ไม่มี - ระบบทำงานปกติ  
**การแก้ไข**: ไม่จำเป็น - สามารถเพิกเฉยได้  

---

## 🎉 เสร็จแล้ว!

**app_fixed.py** แก้ไขปัญหาทั้งหมดของ Training Tab

ใช้งาน: `RUN_FIXED.bat` → 3 ขั้นตอน → Training ทำงาน! 🚀
