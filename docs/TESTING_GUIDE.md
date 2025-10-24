# 🧪 Testing Guide - การทดสอบโมเดล

คู่มือการใช้งานหน้าทดสอบโมเดล OCR

---

## 📖 ภาพรวม

หน้า **Testing Tab** ใช้สำหรับ:
- ✅ ทดสอบโมเดลต้นฉบับ (Base Model)
- ✅ ทดสอบโมเดลที่ fine-tune แล้ว (Fine-tuned Model)
- ✅ เปรียบเทียบผลลัพธ์
- ✅ วัดประสิทธิภาพ (CER, WER)

---

## 🎯 การเลือกโมเดล

### 1. Base Model (โมเดลต้นฉบับ)

**คืออะไร:**
- โมเดลที่ดาวน์โหลดมาจาก HuggingFace
- ยังไม่ได้ fine-tune
- ใช้ทดสอบว่าโมเดลต้นฉบับทำงานอย่างไร

**ตำแหน่ง:**
```
./models/base_models/Qwen_Qwen2-VL-2B-Instruct/
```

**เมื่อไหร่ควรใช้:**
- ✅ ต้องการดูว่าโมเดลต้นฉบับทำงานอย่างไร
- ✅ ต้องการเปรียบเทียบกับโมเดลที่ fine-tune แล้ว
- ✅ ยังไม่ได้ fine-tune โมเดล

### 2. Fine-tuned Model (โมเดลที่ train แล้ว)

**คืออะไร:**
- โมเดลที่ผ่านการ fine-tune แล้ว
- ปรับแต่งเฉพาะสำหรับ dataset ของคุณ
- ควรให้ผลลัพธ์ดีกว่าโมเดลต้นฉบับ

**ตำแหน่ง:**
```
./models/lora_adapters/your_model_name/
```

**เมื่อไหร่ควรใช้:**
- ✅ หลังจาก fine-tune เสร็จแล้ว
- ✅ ต้องการดูว่า fine-tuning ได้ผลหรือไม่
- ✅ ต้องการใช้งานจริง

---

## 🖼️ การทดสอบภาพเดียว (Single Image Test)

### ขั้นตอน:

1. **เลือกโมเดล**
   - คลิก Radio button เลือก "Base Model" หรือ "Fine-tuned Model"
   - ดู Model Path ที่แสดง

2. **อัพโหลดภาพ**
   - คลิก "Upload Image"
   - เลือกภาพที่ต้องการทดสอบ
   - รองรับ: PNG, JPG, JPEG

3. **ใส่ Ground Truth (ถ้ามี)**
   - ใส่ข้อความที่ถูกต้องในช่อง "Ground Truth"
   - ระบบจะคำนวณ CER และ WER ให้

4. **คลิก "Run OCR"**
   - รอผลลัพธ์

### ผลลัพธ์ที่ได้:

| ข้อมูล | คำอธิบาย |
|--------|----------|
| **Predicted Text** | ข้อความที่โมเดลตรวจจับได้ |
| **Confidence Score** | ความมั่นใจของโมเดล (0-1) |
| **Inference Time** | เวลาที่ใช้ (milliseconds) |
| **CER** | Character Error Rate (ถ้ามี ground truth) |
| **WER** | Word Error Rate (ถ้ามี ground truth) |

---

## 📦 การทดสอบหลายภาพ (Batch Testing)

### ขั้นตอน:

1. **เตรียมโฟลเดอร์ภาพ**
   ```
   your_test_folder/
   ├── image1.png
   ├── image2.png
   ├── image3.png
   └── ...
   ```

2. **ใส่ Path**
   - ใส่ path ของโฟลเดอร์ในช่อง "Image Folder Path"
   - ตัวอย่าง: `./datasets/sample_lao/images`

3. **คลิก "Run Batch Inference"**
   - รอผลลัพธ์

### ผลลัพธ์:

ตารางแสดง:
- ชื่อไฟล์
- ข้อความที่ตรวจจับได้
- Confidence score
- Inference time

---

## 📊 การวัดประสิทธิภาพ

### CER (Character Error Rate)

**คืออะไร:**
- วัดความผิดพลาดระดับตัวอักษร
- ยิ่งต่ำยิ่งดี

**สูตร:**
```
CER = (Substitutions + Insertions + Deletions) / Total Characters
```

**ตัวอย่าง:**
```
Ground Truth: "สวัสดี"
Predicted:    "สวัสดิ"
CER = 1/6 = 0.167 (16.7%)
```

**เกณฑ์:**
- ✅ CER < 5%: ดีมาก
- ⚠️ CER 5-10%: พอใช้
- ❌ CER > 10%: ต้องปรับปรุง

### WER (Word Error Rate)

**คืออะไร:**
- วัดความผิดพลาดระดับคำ
- ยิ่งต่ำยิ่งดี

**สูตร:**
```
WER = (Substitutions + Insertions + Deletions) / Total Words
```

**ตัวอย่าง:**
```
Ground Truth: "สวัสดี ครับ"
Predicted:    "สวัสดิ ครับ"
WER = 1/2 = 0.5 (50%)
```

**เกณฑ์:**
- ✅ WER < 10%: ดีมาก
- ⚠️ WER 10-20%: พอใช้
- ❌ WER > 20%: ต้องปรับปรุง

---

## 🔄 การเปรียบเทียบโมเดล

### วิธีเปรียบเทียบ:

1. **ทดสอบด้วย Base Model**
   - เลือก "Base Model"
   - อัพโหลดภาพ
   - ใส่ Ground Truth
   - บันทึกผลลัพธ์

2. **ทดสอบด้วย Fine-tuned Model**
   - เลือก "Fine-tuned Model"
   - ใช้ภาพเดียวกัน
   - ใช้ Ground Truth เดียวกัน
   - บันทึกผลลัพธ์

3. **เปรียบเทียบ**
   - เปรียบเทียบ CER
   - เปรียบเทียบ WER
   - เปรียบเทียบ Confidence
   - เปรียบเทียบ Inference Time

### ตัวอย่างผลลัพธ์:

| Metric | Base Model | Fine-tuned | Improvement |
|--------|------------|------------|-------------|
| CER | 15.2% | 3.8% | ✅ 75% better |
| WER | 25.0% | 8.5% | ✅ 66% better |
| Confidence | 0.82 | 0.94 | ✅ 15% better |
| Time (ms) | 45 | 42 | ✅ 7% faster |

---

## 💡 Tips & Best Practices

### 1. การเตรียมภาพทดสอบ

✅ **ควรทำ:**
- ใช้ภาพที่คล้ายกับ production
- ใช้ภาพที่มี ground truth
- ทดสอบหลายแบบ (ชัด, เบลอ, มุมต่างๆ)

❌ **ไม่ควรทำ:**
- ใช้ภาพจาก training set
- ใช้ภาพที่ง่ายเกินไป
- ทดสอบแค่ภาพเดียว

### 2. การวัดประสิทธิภาพ

✅ **ควรทำ:**
- ทดสอบอย่างน้อย 50-100 ภาพ
- ใช้ภาพที่หลากหลาย
- บันทึกผลลัพธ์เพื่อเปรียบเทียบ

❌ **ไม่ควรทำ:**
- ดูแค่ CER/WER เฉลี่ย
- ไม่ดูภาพที่ผิดพลาด
- ไม่วิเคราะห์ว่าผิดพลาดที่ไหน

### 3. การปรับปรุงโมเดล

**ถ้า CER/WER สูง:**
1. ตรวจสอบ dataset
   - มี label ถูกต้องหรือไม่
   - มีภาพเพียงพอหรือไม่
   - มีความหลากหลายหรือไม่

2. ปรับ hyperparameters
   - เพิ่ม epochs
   - ลด learning rate
   - เพิ่ม data augmentation

3. Fine-tune ใหม่
   - ใช้ dataset ที่ดีกว่า
   - Train นานขึ้น
   - ใช้ model ใหญ่กว่า

---

## 🐛 Troubleshooting

### ปัญหา: Upload ภาพไม่ได้

**สาเหตุ:**
- ไฟล์ใหญ่เกินไป
- Format ไม่รองรับ

**แก้ไข:**
- ลดขนาดภาพ (< 5 MB)
- แปลงเป็น PNG หรือ JPG
- ตรวจสอบว่าไฟล์ไม่เสีย

### ปัญหา: โมเดลไม่พบ

**สาเหตุ:**
- ยังไม่ได้ดาวน์โหลด base model
- ยังไม่ได้ fine-tune

**แก้ไข:**
```bash
# ดาวน์โหลด base model
python auto_setup_models.py

# Fine-tune
python train_minimal.py --dataset ./datasets/sample_lao
```

### ปัญหา: Inference ช้า

**สาเหตุ:**
- GPU ไม่ทำงาน
- Batch size เล็กเกินไป

**แก้ไข:**
```bash
# ตรวจสอบ GPU
python test_gpu_simple.py

# ใช้ GPU optimization
python train_gpu_optimized.py --enable_amp
```

---

## 📝 Checklist

ก่อนทดสอบ:

- [ ] เลือกโมเดลที่ถูกต้อง (Base หรือ Fine-tuned)
- [ ] เตรียมภาพทดสอบ
- [ ] เตรียม Ground Truth (ถ้ามี)
- [ ] ตรวจสอบว่าโมเดลโหลดได้

หลังทดสอบ:

- [ ] บันทึกผลลัพธ์
- [ ] วิเคราะห์ CER/WER
- [ ] ดูภาพที่ผิดพลาด
- [ ] วางแผนปรับปรุง

---

## 🎯 ตัวอย่างการใช้งาน

### Scenario 1: ทดสอบโมเดลต้นฉบับ

```
1. เลือก: Base Model
2. อัพโหลด: test_image.png
3. Ground Truth: "ສະບາຍດີ" (ภาษาลาว)
4. คลิก: Run OCR
5. ผลลัพธ์:
   - Predicted: "ສະບາຍດີ"
   - CER: 0%
   - Confidence: 0.92
```

### Scenario 2: เปรียบเทียบโมเดล

```
Base Model:
- CER: 12.5%
- WER: 18.2%
- Time: 48ms

Fine-tuned Model:
- CER: 2.8%
- WER: 5.1%
- Time: 45ms

Improvement: ✅ 77% better CER!
```

---

**Made with ❤️ for Lao OCR**

**Version:** 1.0.0  
**Last Updated:** 2025-10-04
