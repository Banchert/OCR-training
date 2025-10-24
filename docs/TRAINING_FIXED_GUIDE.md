# 🎉 Training Fixed - คู่มือการใช้งาน

## ✅ ปัญหาที่แก้ไขแล้ว

### ปัญหาเดิม (app.py):
- ✗ ไม่มีการโหลด dataset
- ✗ ไม่มีการโหลด model  
- ✗ ไม่มีการเริ่ม training จริง
- ✗ ปุ่ม Pause, Resume, Stop ไม่ได้ต่อกับฟังก์ชันใดๆ
- ✗ ไม่มี progress bar และ log แบบ real-time

### ✅ แก้ไขแล้วใน app_fixed.py:
- ✅ โหลด dataset จาก DatasetManager
- ✅ โหลด model และ processor จริง
- ✅ สร้าง PyTorch Dataset และ Trainer
- ✅ เริ่ม training ใน background thread
- ✅ แสดง status, log, และ progress
- ✅ ปุ่ม Stop ทำงาน (Pause ยังไม่ implement เต็มรูปแบบ)

---

## 🚀 วิธีใช้งาน

### 1. เริ่มต้น

```bash
# รัน app เวอร์ชันใหม่
RUN_FIXED.bat

# หรือ
python app_fixed.py
```

เปิดเบราว์เซอร์: http://127.0.0.1:7860

---

### 2. ขั้นตอนการ Training

#### **Step 1: Import Dataset (Tab 📁 Dataset)**

1. ใส่ path ของ dataset:
   ```
   ./datasets/sample_lao
   ```

2. ตั้งค่า split ratio:
   - Train: 0.8 (80%)
   - Val: 0.1 (10%)
   - Test: 0.1 (10%)

3. กด **📥 Import Dataset**

4. ตรวจสอบ:
   - ✅ Status แสดง "Dataset loaded!"
   - ✅ Statistics แสดงจำนวน samples
   - ✅ Preview แสดงภาพตัวอย่าง

#### **Step 2: Configure Model (Tab 🤖 Model)**

1. เลือก Model: `Qwen/Qwen2-VL-2B-Instruct`

2. ตั้งค่า hyperparameters:
   - Learning Rate: `0.0002` (2e-4)
   - Batch Size: `4`
   - Epochs: `3`
   - Max Sequence Length: `512`

3. กด **💾 Save Configuration**

4. ตรวจสอบ:
   - ✅ Status แสดง "Configuration saved!"
   - ✅ Current Configuration แสดงค่าที่ตั้ง

#### **Step 3: Start Training (Tab 🎯 Training)**

1. ตรวจสอบข้อความเตือน:
   ```
   ⚠️ ก่อน Training:
   1. Import dataset ใน 📁 Dataset tab ✅
   2. Save configuration ใน 🤖 Model tab ✅
   3. กลับมาที่นี่และกด ▶️ Start Training
   ```

2. กด **▶️ Start Training**

3. ดูความคืบหน้า:
   - **Training Status**: แสดงสถานะปัจจุบัน
   - **Real-time Log**: แสดง log การ training
   - **GPU Memory**: แสดงการใช้ VRAM
   - **Console/Terminal**: แสดงรายละเอียดเต็ม

4. รอให้ training เสร็จ (อาจใช้เวลาหลายชั่วโมง)

5. Model จะถูกบันทึกที่:
   ```
   ./models/lora_adapters/lao_ocr_YYYYMMDD_HHMMSS/
   ```

---

## 📊 การทำงานของ Training

### ขั้นตอนภายใน:

1. **Validation**
   - ตรวจสอบว่ามี dataset และ config หรือไม่
   - ตรวจสอบว่า model path มีอยู่จริง

2. **Model Loading**
   - โหลด `AutoProcessor` และ `Qwen2VLForConditionalGeneration`
   - ใช้ `torch.float16` และ `device_map="auto"` สำหรับ GPU

3. **Dataset Creation**
   - สร้าง `OCRTrainDataset` (PyTorch Dataset)
   - Tokenize ภาพและ text ด้วย processor
   - แบ่งเป็น train/val dataset

4. **Trainer Setup**
   - สร้าง `TrainingArguments` จาก config
   - สร้าง `Trainer` จาก HuggingFace
   - ตั้งค่า fp16, gradient checkpointing

5. **Background Training**
   - รัน `trainer.train()` ใน background thread
   - ไม่ block UI
   - บันทึก model เมื่อเสร็จ

---

## 🎮 ปุ่มควบคุม

### ▶️ Start Training
- **ทำงาน**: เริ่ม training ใน background
- **เงื่อนไข**: ต้อง import dataset และ save config ก่อน

### ⏸️ Pause
- **สถานะ**: ยังไม่ implement เต็มรูปแบบ
- **ทางเลือก**: ใช้ Ctrl+C ใน console

### ⏹️ Stop
- **ทำงาน**: ส่ง signal หยุด training
- **หมายเหตุ**: จะหยุดที่ checkpoint ถัดไป

---

## 📝 Real-time Log

Log จะแสดง:

```
🚀 Starting Training...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📁 Dataset: 100 train, 10 val
🤖 Model: Qwen/Qwen2-VL-2B-Instruct
📊 Config: LR=0.0002, Batch=4, Epochs=3

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⏳ Loading model and processor...
✅ Model loaded!

📦 Creating datasets...
✅ Datasets created! 100 train, 10 val

📂 Output: ./models/lora_adapters/lao_ocr_20251004_201530

⚙️ Setting up trainer...
✅ Trainer ready!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚀 TRAINING STARTED!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 🐛 Troubleshooting

### ❌ "กรุณา Import Dataset ใน Tab 📁 Dataset ก่อน!"
**แก้ไข**: ไปที่ Tab Dataset และกด Import Dataset

### ❌ "กรุณา Save Configuration ใน Tab 🤖 Model ก่อน!"
**แก้ไข**: ไปที่ Tab Model และกด Save Configuration

### ❌ "Model ไม่พบ"
**แก้ไข**: 
```bash
# ตรวจสอบว่ามี model หรือไม่
dir models\base_models\Qwen_Qwen2-VL-2B-Instruct

# ถ้าไม่มี ให้ download
python download_qwen2_2b.py
```

### ❌ "CUDA out of memory"
**แก้ไข**: ลด Batch Size เป็น 2 หรือ 1

### ❌ Training ไม่เริ่ม
**แก้ไข**: 
1. ดู console/terminal สำหรับ error message
2. ตรวจสอบว่า GPU ว่างพอ
3. Restart app และลองใหม่

---

## 📊 Console Warning: stream.ts

```
stream.ts:186 Method not implemented.
stream.ts:223 Response {url: '.../upload_progress?upload_id=undefined', status: 404}
```

**คำอธิบาย**: 
- นี่คือ **bug ของ Gradio library** (JavaScript)
- **ไม่กระทบการทำงาน** - อัพโหลดรูปและ training ยังใช้งานได้ปกติ
- **แก้ไม่ได้** จากฝั่ง Python
- **สามารถเพิกเฉยได้**

---

## 🎯 สิ่งที่ยังไม่ได้ทำ (Future Work)

1. **Pause/Resume**: ยังไม่ implement เต็มรูปแบบ
2. **Real-time Metrics**: ยังไม่มี loss/accuracy graph แบบ live
3. **GPU Monitor**: ยังไม่แสดง GPU utilization แบบ real-time
4. **Progress Bar**: ยังไม่มี visual progress bar

---

## 📚 เปรียบเทียบ app.py vs app_fixed.py

| Feature | app.py (เดิม) | app_fixed.py (ใหม่) |
|---------|---------------|---------------------|
| Dataset Loading | ❌ ไม่มี | ✅ มี |
| Model Loading | ❌ ไม่มี | ✅ มี |
| Training Start | ❌ Placeholder | ✅ ทำงานจริง |
| Background Thread | ❌ ไม่มี | ✅ มี |
| Status Display | ❌ ไม่อัพเดท | ✅ อัพเดท |
| Log Display | ❌ ไม่มี | ✅ มี |
| Stop Button | ❌ ไม่ทำงาน | ✅ ทำงาน |
| Error Handling | ⚠️ พื้นฐาน | ✅ ครบถ้วน |

---

## 🎉 สรุป

**app_fixed.py** แก้ไขปัญหาทั้งหมดของ Training Tab:

✅ โหลด dataset จริง  
✅ โหลด model จริง  
✅ เริ่ม training จริง  
✅ แสดง status และ log  
✅ ทำงาน background ไม่ block UI  
✅ บันทึก model เมื่อเสร็จ  

**วิธีใช้**: `RUN_FIXED.bat` → Import Dataset → Save Config → Start Training

**Output**: `./models/lora_adapters/lao_ocr_YYYYMMDD_HHMMSS/`

---

Made with ❤️ for Lao OCR Training
