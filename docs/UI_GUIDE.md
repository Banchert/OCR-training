# 📖 UI User Guide - OCR Fine-tuning

## 🎯 Quick Start

### ขั้นตอนที่ 1: เตรียม Dataset (5 นาที)

#### วิธีที่ 1: ใช้ Sample Dataset (แนะนำสำหรับทดสอบ)
```bash
python create_sample_dataset.py --num_samples 20
```

#### วิธีที่ 2: ใช้ Dataset ของคุณเอง
จัดโครงสร้าง folder ดังนี้:
```
your_dataset/
├── images/
│   ├── image_001.png
│   ├── image_002.png
│   └── ...
└── labels/
    ├── image_001.txt  (ข้อความภาษาลาว)
    ├── image_002.txt
    └── ...
```

---

### ขั้นตอนที่ 2: เปิด UI (1 นาที)

```bash
python app.py
```

เปิด browser ไปที่: http://127.0.0.1:7860

---

### ขั้นตอนที่ 3: Import Dataset (2 นาที)

1. ไปที่ **📁 Dataset Tab**
2. ใส่ path: `./datasets/sample_lao`
3. คลิก **"📥 Import Dataset"**
4. รอสักครู่ จะเห็น:
   - ✅ Statistics (จำนวนภาพ, ขนาด)
   - 📸 Preview images
   - 📝 Sample labels
   - ✅ Validation status

---

### ขั้นตอนที่ 4: เลือกโมเดล (5-30 นาที)

1. ไปที่ **🤖 Model Tab**
2. เลือก model: `Qwen/Qwen2-VL-2B-Instruct`
3. คลิก **"⬇️ Download Model"** (ครั้งแรกเท่านั้น)
   - ⏰ ใช้เวลา ~20-30 นาที (ขึ้นกับ internet)
   - 💾 ขนาด ~4-5 GB
4. เลือก Preset: **"Balanced"** (แนะนำ)
5. คลิก **"💾 Save Configuration"**

---

### ขั้นตอนที่ 5: เริ่ม Training (30-60 นาที)

1. ไปที่ **🎯 Training Tab**
2. คลิก **"▶️ Start Training"**
3. ดู real-time metrics:
   - 📈 Training loss
   - ✅ Validation loss
   - 🔥 GPU utilization
   - ⏱️ ETA
4. รอจนเสร็จ (หรือคลิก "⏸️ Pause" ได้)

---

### ขั้นตอนที่ 6: ทดสอบโมเดล (2 นาที)

1. ไปที่ **🧪 Testing Tab**
2. อัพโหลดภาพทดสอบ
3. คลิก **"🔍 Run OCR"**
4. ดูผลลัพธ์:
   - 📝 Predicted text
   - 💯 Confidence score
   - ⏱️ Inference time

---

## 📁 Dataset Tab - คู่มือละเอียด

### ส่วนประกอบ

#### 1. Import Dataset
- **Dataset Path**: ใส่ path ของ dataset folder
- **Import Button**: คลิกเพื่อโหลด dataset
- **Help Button**: ดูคำแนะนำ

#### 2. Split Configuration
- **Train Ratio**: สัดส่วนสำหรับ training (แนะนำ: 70-80%)
- **Validation Ratio**: สัดส่วนสำหรับ validation (แนะนำ: 10-15%)
- **Test Ratio**: สัดส่วนสำหรับ testing (แนะนำ: 10-15%)
- **Data Augmentation**: เปิดเพื่อเพิ่มความหลากหลาย

#### 3. Dataset Statistics
แสดงข้อมูล:
- จำนวนภาพทั้งหมด
- จำนวน valid pairs
- ขนาดรวม (GB)
- ความยาวเฉลี่ยของ text
- ภาษาที่ตรวจพบ

#### 4. Dataset Preview
- แสดง 5 ภาพแรก
- แสดง labels ที่สอดคล้อง

#### 5. Validation Results
- ✅ สถานะการ validate
- ⚠️ ปัญหาที่พบ (ถ้ามี)

### Tips
- ✅ ตรวจสอบว่า images และ labels ชื่อตรงกัน
- ✅ ใช้ UTF-8 encoding สำหรับ text files
- ✅ ภาพควรมีความละเอียดพอสมควร (ไม่เล็กเกินไป)
- ✅ Text ควรชัดเจน อ่านง่าย

---

## 🤖 Model Tab - คู่มือละเอียด

### ส่วนประกอบ

#### 1. Model Selection
- **Base Model**: เลือกโมเดลที่ต้องการ fine-tune
- **Download Button**: ดาวน์โหลดโมเดล (ครั้งแรก)
- **Check Status**: ตรวจสอบว่ามีโมเดลในเครื่องหรือไม่

#### 2. Configuration Preset
เลือก preset ที่เหมาะกับคุณ:

**Beginner** (เหมาะสำหรับผู้เริ่มต้น)
- Learning rate: 1e-4 (ช้าแต่ปลอดภัย)
- Batch size: 2 (ใช้ memory น้อย)
- Epochs: 5 (train นานขึ้น)

**Balanced** (แนะนำ) ⭐
- Learning rate: 2e-4 (สมดุล)
- Batch size: 4 (พอดี)
- Epochs: 3 (เหมาะสม)

**Advanced** (สำหรับผู้เชี่ยวชาญ)
- Learning rate: 5e-4 (เร็ว)
- Batch size: 8 (ใช้ memory มาก)
- Epochs: 2 (train เร็ว)

#### 3. Training Parameters
- **Learning Rate**: ความเร็วในการเรียนรู้
  - เล็ก (1e-5): ช้าแต่แม่นยำ
  - กลาง (2e-4): สมดุล ⭐
  - ใหญ่ (5e-4): เร็วแต่อาจไม่เสถียร

- **Batch Size**: จำนวนภาพต่อ batch
  - เล็ก (1-2): ใช้ memory น้อย
  - กลาง (4): สมดุล ⭐
  - ใหญ่ (8-16): เร็วแต่ใช้ memory มาก

- **Epochs**: จำนวนรอบการ training
  - น้อย (1-2): เร็วแต่อาจไม่ดีพอ
  - กลาง (3-5): เหมาะสม ⭐
  - มาก (10+): ช้าและอาจ overfit

#### 4. LoRA Configuration
- **LoRA Rank**: ขนาดของ adapter (แนะนำ: 16)
- **LoRA Alpha**: scaling factor (แนะนำ: 32)

### Tips
- ✅ เริ่มจาก "Balanced" preset
- ✅ ถ้า GPU memory ไม่พอ ลด batch size
- ✅ ถ้า training loss ไม่ลง ลด learning rate
- ✅ ใช้ "Suggest Hyperparameters" เพื่อให้ระบบแนะนำ

---

## 🎯 Training Tab - คู่มือละเอียด

### ส่วนประกอบ

#### 1. Training Controls
- **▶️ Start Training**: เริ่ม training
- **⏸️ Pause**: หยุดชั่วคราว
- **▶️ Resume**: เริ่มต่อ
- **⏹️ Stop**: หยุดและบันทึก

#### 2. Training Status
แสดงสถานะปัจจุบัน:
- Ready / Training / Paused / Completed

#### 3. Current Metrics
- **Epoch**: รอบปัจจุบัน (เช่น 2/3)
- **Step**: ขั้นตอนปัจจุบัน
- **Training Loss**: loss ของ training set
- **Validation Loss**: loss ของ validation set
- **Learning Rate**: learning rate ปัจจุบัน
- **ETA**: เวลาโดยประมาณที่เหลือ

#### 4. GPU Metrics
- **GPU Utilization**: การใช้งาน GPU (%)
- **GPU Memory**: memory ที่ใช้ / ทั้งหมด
- **Temperature**: อุณหภูมิ GPU (°C)

#### 5. Training Curves
กราฟแสดง:
- Training loss (สีน้ำเงิน)
- Validation loss (สีส้ม)

#### 6. Training Log
แสดง log messages แบบ real-time

### Tips
- ✅ ดู validation loss ถ้าเพิ่มขึ้น = overfitting
- ✅ ดู GPU utilization ควรอยู่ที่ 80-95%
- ✅ ถ้า GPU util ต่ำ = เพิ่ม batch size
- ✅ ถ้า temperature สูง (>85°C) = ระวัง

---

## 🧪 Testing Tab - คู่มือละเอียด

### ส่วนประกอบ

#### 1. Single Image Test
ทดสอบภาพเดียว:
1. อัพโหลดภาพ
2. คลิก "Run OCR"
3. ดูผลลัพธ์:
   - Predicted text
   - Confidence (0-1)
   - Inference time (ms)

#### 2. Batch Testing
ทดสอบหลายภาพ:
1. ใส่ path ของ folder
2. คลิก "Run Batch Inference"
3. ดูผลลัพธ์ในตาราง

#### 3. Model Comparison
เปรียบเทียบ 2 โมเดล:
1. เลือก Model 1 (base)
2. เลือก Model 2 (fine-tuned)
3. คลิก "Compare Models"
4. ดูผลการเปรียบเทียบ:
   - CER (Character Error Rate)
   - WER (Word Error Rate)
   - Accuracy
   - Inference time

### Tips
- ✅ ทดสอบกับภาพที่ไม่เคยเห็น (test set)
- ✅ Confidence สูง (>0.9) = มั่นใจ
- ✅ Confidence ต่ำ (<0.5) = ไม่แน่ใจ
- ✅ CER ต่ำ (<0.1) = ดีมาก

---

## 📊 Experiments Tab - คู่มือละเอียด

### ส่วนประกอบ

#### 1. Experiments List
แสดงรายการ experiments ทั้งหมด:
- Experiment ID
- Date/Time
- Configuration
- Final metrics

#### 2. Experiment Details
แสดงรายละเอียด:
- Configuration ที่ใช้
- Metrics ทุก epoch
- Training time
- Best checkpoint

#### 3. Comparison
เปรียบเทียบหลาย experiments:
- กราฟ loss curves
- ตารางเปรียบเทียบ metrics
- Highlight best configuration

### Tips
- ✅ บันทึก experiments ทุกครั้ง
- ✅ เปรียบเทียบเพื่อหา configuration ที่ดีที่สุด
- ✅ Export results เป็น CSV/JSON

---

## ❓ FAQ

### Q: โปรแกรมเปิดไม่ได้?
**A:** ตรวจสอบ:
1. Python version (>=3.10)
2. Dependencies ติดตั้งครบ: `pip install -r requirements.txt`
3. Port 7860 ว่างหรือไม่

### Q: Import dataset ไม่ได้?
**A:** ตรวจสอบ:
1. โครงสร้าง folder ถูกต้อง
2. ชื่อไฟล์ images และ labels ตรงกัน
3. Text files เป็น UTF-8 encoding

### Q: Download model ช้า?
**A:** 
- โมเดลมีขนาด ~4-5 GB
- ใช้เวลา 20-30 นาที (ขึ้นกับ internet)
- ดาวน์โหลดครั้งเดียว ครั้งต่อไปใช้ของเดิม

### Q: Training ช้า?
**A:** ขึ้นกับ:
- ขนาด dataset
- Batch size
- GPU ที่ใช้
- ประมาณ: 100 images, 1 epoch = 5-10 นาที (RTX 4090)

### Q: GPU memory ไม่พอ?
**A:** ลด:
1. Batch size (4 → 2 → 1)
2. Max sequence length (512 → 256)
3. ใช้ 4-bit quantization

### Q: Validation loss เพิ่มขึ้น?
**A:** Overfitting! แก้โดย:
1. ลด learning rate
2. เพิ่ม data augmentation
3. ลด epochs
4. Early stopping

---

## 🎨 UI Customization

### เปลี่ยนธีม
แก้ไขใน `app.py`:
```python
theme=gr.themes.Soft()  # หรือ Base(), Monochrome()
```

### เปลี่ยนสี
แก้ไข CSS ใน `app.py`:
```css
.instruction-box {
    background-color: #f0f7ff;  # เปลี่ยนสีพื้นหลัง
    border-left: 4px solid #2196F3;  # เปลี่ยนสีขอบ
}
```

### เปลี่ยน Port
```bash
set GRADIO_SERVER_PORT=8080
python app.py
```

---

## 📞 ต้องการความช่วยเหลือ?

1. ดู documentation: `README.md`
2. ดู troubleshooting: `TROUBLESHOOTING.md`
3. รัน tests: `python tests/run_all_tests.py`
4. ตรวจสอบ logs: `logs/app.log`

---

**Made with ❤️ for Lao OCR**
