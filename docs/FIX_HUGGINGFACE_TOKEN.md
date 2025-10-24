# 🔑 แก้ไข HuggingFace Token Error

## ❌ Error ที่เจอ:

```
401 Client Error: Unauthorized for url: https://huggingface.co/Qwen/Qwen2-VL-2B-Instruct/...
Invalid credentials in Authorization header
```

---

## ✅ วิธีแก้ไข (3 วิธี)

### **วิธีที่ 1: ใช้ Local Model (แนะนำ)**

Model ถูกดาวน์โหลดไว้แล้วที่:
```
./models/Qwen2-VL-2B-Instruct/
```

**ตอนนี้ app_fixed.py จะใช้ local model อัตโนมัติ!**

ไม่ต้องทำอะไร - แค่ restart app:
```bash
python app_fixed.py
```

---

### **วิธีที่ 2: ตั้งค่า HuggingFace Token ใหม่**

#### **2.1 สร้าง Token ใหม่:**

1. ไปที่: https://huggingface.co/settings/tokens
2. กด **New token**
3. Name: `OCR_Training`
4. Type: **Read**
5. กด **Generate**
6. **Copy token** (เช่น `hf_xxxxxxxxxxxxx`)

#### **2.2 ตั้งค่า Token:**

**Windows (PowerShell):**
```powershell
$env:HF_TOKEN="hf_xxxxxxxxxxxxx"
python app_fixed.py
```

**Windows (Command Prompt):**
```cmd
set HF_TOKEN=hf_xxxxxxxxxxxxx
python app_fixed.py
```

**หรือสร้างไฟล์ `.env`:**
```bash
# สร้างไฟล์ .env
echo HF_TOKEN=hf_xxxxxxxxxxxxx > .env
```

---

### **วิธีที่ 3: Login ผ่าน CLI**

```bash
huggingface-cli login
```

แล้วใส่ token ที่ได้จาก https://huggingface.co/settings/tokens

---

## 🎯 ตรวจสอบว่า Local Model มีหรือไม่

```bash
dir models\Qwen2-VL-2B-Instruct
```

**ถ้ามี** จะเห็น:
```
config.json
model-00001-of-00002.safetensors
model-00002-of-00002.safetensors
tokenizer.json
...
```

**ถ้าไม่มี** ให้ดาวน์โหลด:
```bash
python download_qwen2_2b.py
```

---

## 🚀 วิธีใช้งาน Testing Tab

### **1. Restart App:**
```bash
python app_fixed.py
```

### **2. ไปที่ Tab 🧪 Testing**

### **3. Upload รูปภาพ**

### **4. เลือก Model:**
- **Base Model** → ใช้ local model อัตโนมัติ
- **Fine-tuned Model** → ระบุ path

### **5. กด 🔍 Run OCR**

---

## 📝 Log ที่ควรเห็น (ถูกต้อง)

```
2025-10-04 20:45:59,733 - OCR - INFO - Loading model from: ./models/Qwen2-VL-2B-Instruct
2025-10-04 20:46:00,123 - OCR - INFO - Using local model: ./models/Qwen2-VL-2B-Instruct
Loading checkpoint shards: 100%|████████| 2/2 [00:02<00:00,  1.26s/it]
✅ Model loaded successfully!
```

---

## 🎉 สรุป

**ตอนนี้ app_fixed.py แก้ไขแล้ว:**

✅ ใช้ local model อัตโนมัติ (ถ้ามี)  
✅ รองรับ HuggingFace token  
✅ Fallback ไป download (ถ้าจำเป็น)  

**แค่ restart app แล้วลองอีกครั้ง!** 🚀

---

## 💡 Tips

### **ถ้ายังเจอ Error:**

1. ตรวจสอบ local model:
```bash
dir models\Qwen2-VL-2B-Instruct
```

2. ถ้าไม่มี ให้ดาวน์โหลด:
```bash
python download_qwen2_2b.py
```

3. Restart app:
```bash
python app_fixed.py
```

### **ถ้าต้องการใช้ Token:**

```powershell
$env:HF_TOKEN="your_huggingface_token_here"
python app_fixed.py
```

---

Made with 🔑 for HuggingFace Authentication
