# 🔧 Fix: OCR Returns Coordinates Instead of Text

## ❌ ปัญหา

**OCR ได้พิกัดแทนข้อความ:**
```
OCR Result: (231,90),(904,915)
```

**ควรได้:**
```
OCR Result: สวัสดีครับ ยินดีต้อนรับ...
```

---

## 🔍 สาเหตุ

### **1. Base Model Behavior**
- Qwen2-VL-2B-Instruct เป็น **general vision-language model**
- ไม่ได้ fine-tune เฉพาะสำหรับ OCR
- Default behavior อาจเป็น object detection/localization

### **2. Prompt ไม่เพียงพอ**
- Model ตีความว่าต้องการ bounding box
- ไม่เข้าใจว่าต้องการ text transcription

---

## ✅ วิธีแก้

### **Solution 1: ปรับ Prompt (ทำแล้ว)**

**Prompt ใหม่:**
```python
"What text do you see in this image? Please write out all the text."
```

**ทดสอบ:**
1. Restart app
2. Upload รูปใหม่
3. Run OCR

---

### **Solution 2: ใช้ Fine-tuned Model (แนะนำ!)**

**ทำไมต้อง Fine-tune:**
- Base model ไม่เชี่ยวชาญ OCR
- Fine-tuned model จะได้ text ตรงๆ
- เหมาะสำหรับ Lao/Thai/English

**วิธี Fine-tune:**
```batch
# 1. Import dataset (ทำแล้ว - 91,750 samples)
# 2. Configure training
#    - Learning Rate: 1e-5
#    - Epochs: 3
#    - Gradient Accum: 24
# 3. Start training
# 4. รอ 6-7 ชั่วโมง
# 5. ได้ fine-tuned model ที่ทำ OCR ได้ดี!
```

---

### **Solution 3: เพิ่ม Post-processing**

**ถ้า Base Model ยังได้พิกัด:**

```python
# ใน app_stable.py
def extract_text_from_result(result):
    """Extract actual text from model output"""
    
    # ถ้าเป็นพิกัด - ลอง parse หา text
    if '(' in result and ')' in result:
        # Model อาจใส่ text หลังพิกัด
        parts = result.split(')')
        if len(parts) > 1:
            text = parts[-1].strip()
            if text:
                return text
    
    # ถ้าไม่ใช่พิกัด - return ตรงๆ
    return result
```

---

### **Solution 4: ลอง Prompt อื่นๆ**

**Prompts ที่ลองได้:**

```python
# Option 1: Very simple
"Read the text in this image."

# Option 2: Explicit
"Please transcribe all visible text from this image."

# Option 3: Question format
"What does the text say in this image?"

# Option 4: Instruction
"List all text content visible in this image."

# Option 5: OCR specific
"Perform OCR on this image and output the text."
```

---

## 🎯 แนะนำ

### **ระยะสั้น (ตอนนี้):**

1. **ลอง Prompt ใหม่** (แก้แล้ว)
   ```
   "What text do you see in this image? Please write out all the text."
   ```

2. **Restart & Test**
   ```batch
   # Ctrl+C
   start.bat
   # Upload → Run OCR
   ```

3. **ถ้ายังได้พิกัด** → ลอง prompt อื่น

---

### **ระยะยาว (แนะนำ!):**

**Fine-tune Model สำหรับ OCR:**

```batch
# Tab 🎯 Training
1. Import dataset (91,750 samples) ✅
2. Configure:
   - LR: 1e-5
   - Epochs: 3
   - Workers: 6
3. Start Training
4. รอ 6-7 ชั่วโมง
5. ได้ model ที่ทำ OCR ได้ดี!
```

**ผลลัพธ์หลัง Fine-tune:**
- ✅ ได้ text ตรงๆ ไม่ใช่พิกัด
- ✅ อ่าน Lao/Thai/English ได้ดี
- ✅ Accuracy สูงขึ้น

---

## 🔬 ทดสอบ Prompts

### **Test Different Prompts:**

```python
# ใน Testing tab, ลองเปลี่ยน prompt:

# 1. Simple
"Read the text."

# 2. Direct
"What text is in this image?"

# 3. Explicit
"Transcribe all text you see."

# 4. OCR specific
"OCR: Extract text from image."
```

---

## 📊 Comparison

### **Base Model vs Fine-tuned:**

| Aspect | Base Model | Fine-tuned |
|--------|------------|------------|
| **Output** | Coordinates | Text |
| **Accuracy** | Low | High |
| **Languages** | General | Lao/Thai/Eng |
| **Speed** | Fast | Fast |
| **Use Case** | General VL | OCR specific |

---

## 🚀 Next Steps

### **Option A: ลอง Prompt อื่น (Quick)**

1. Restart app
2. Test new prompt
3. ถ้าได้ text → ดี!
4. ถ้ายังได้พิกัด → ไป Option B

### **Option B: Fine-tune Model (Recommended)**

1. Tab 🎯 Training
2. Import dataset (ทำแล้ว)
3. Configure (LR=1e-5)
4. Start training
5. รอ 6-7 ชั่วโมง
6. Test fine-tuned model
7. ควรได้ text ถูกต้อง!

---

## 💡 ทำไมได้พิกัด?

### **Qwen2-VL Base Model:**
- ออกแบบมาเป็น **general vision-language model**
- สามารถทำหลายงาน:
  - Object detection → ได้พิกัด
  - OCR → ได้ text
  - VQA → ได้คำตอบ
  - Captioning → ได้คำบรรยาย

- **Default behavior** อาจเป็น object detection
- ต้อง **fine-tune** เพื่อเฉพาะเจาะจง OCR

---

## ✅ Summary

### **ปัญหา:**
- ❌ OCR ได้พิกัด (231,90),(904,915)
- ❌ ไม่ได้ text

### **สาเหตุ:**
- Base model behavior
- Prompt ไม่ชัดเจนพอ
- ยังไม่ fine-tune

### **วิธีแก้:**
1. ✅ ลอง prompt ใหม่ (แก้แล้ว)
2. ⏳ Restart & test
3. 🎯 Fine-tune model (แนะนำ!)

### **Action:**
```batch
# Quick fix
start.bat
# Upload → Run OCR

# Long-term fix
# Tab Training → Start training
# รอ 6-7 ชั่วโมง → ได้ OCR model ที่ดี!
```

---

**ลอง restart & test ก่อน! ถ้ายังไม่ได้ → Fine-tune! 🚀**

---

**Created:** 2025-10-05 13:16  
**Status:** Testing new prompt  
**Next:** Fine-tune for better OCR
