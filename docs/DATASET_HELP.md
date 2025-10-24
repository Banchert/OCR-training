# 📁 คู่มือแก้ปัญหา Dataset

## ปัญหา: "เพิ่มดาต้าไม่ได้"

มีหลายสาเหตุที่เป็นไปได้ ลองตรวจสอบตามนี้:

---

## 🔍 วิธีตรวจสอบ Dataset

### ขั้นตอนที่ 1: รัน Script ตรวจสอบ

```batch
python check_dataset.py
```

Script นี้จะตรวจสอบ:
- ✅ Path มีอยู่หรือไม่
- ✅ โครงสร้าง folder ถูกต้องหรือไม่
- ✅ มีไฟล์ภาพและ label หรือไม่
- ✅ ไฟล์จับคู่กันหรือไม่
- ✅ Encoding ถูกต้องหรือไม่
- ✅ ภาพเสียหายหรือไม่

---

## 🎨 วิธีสร้าง Dataset ตัวอย่าง

ถ้าคุณยังไม่มี dataset หรือต้องการทดสอบก่อน:

```batch
python create_sample_dataset.py
```

Script นี้จะสร้าง dataset ตัวอย่าง 10 ภาพให้คุณทดสอบ

---

## ❌ ปัญหาที่พบบ่อย

### ปัญหา 1: ไม่พบ Path

```
❌ Error: Dataset path not found
```

**สาเหตุ:**
- Path ผิด
- ยังไม่แตก ZIP
- ใช้ relative path ผิด

**วิธีแก้:**
```python
# ❌ ผิด
DATASET_PATH = "my_dataset"

# ✅ ถูก (absolute path)
DATASET_PATH = "G:/my_dataset"

# ✅ ถูก (relative path)
DATASET_PATH = "./datasets/my_dataset"
```

---

### ปัญหา 2: โครงสร้าง Folder ผิด

```
❌ Error: Missing images/ or labels/ folder
```

**โครงสร้างที่ผิด:**
```
my_dataset/
├── 001.png
├── 001.txt
├── 002.png
└── 002.txt
```

**โครงสร้างที่ถูก:**
```
my_dataset/
├── images/
│   ├── 001.png
│   ├── 002.png
│   └── ...
└── labels/
    ├── 001.txt
    ├── 002.txt
    └── ...
```

**วิธีแก้:**
1. สร้าง folder `images/` และ `labels/`
2. ย้ายไฟล์ .png/.jpg ไปใน `images/`
3. ย้ายไฟล์ .txt ไปใน `labels/`

---

### ปัญหา 3: ชื่อไฟล์ไม่ตรงกัน

```
⚠️ Missing labels for 100 images
```

**ตัวอย่างที่ผิด:**
```
images/001.png  ↔  labels/1.txt     ❌ ชื่อไม่ตรง
images/002.png  ↔  labels/002.TXT   ❌ นามสกุลต้องเป็นตัวเล็ก
images/003.png  ↔  labels/003.text  ❌ ต้องเป็น .txt
```

**ตัวอย่างที่ถูก:**
```
images/001.png  ↔  labels/001.txt   ✅
images/002.png  ↔  labels/002.txt   ✅
images/003.png  ↔  labels/003.txt   ✅
```

**วิธีแก้:**
- ตรวจสอบชื่อไฟล์ให้ตรงกัน
- ใช้ตัวเลข 3 หลัก (001, 002, 003)
- นามสกุลต้องเป็นตัวเล็ก (.txt ไม่ใช่ .TXT)

---

### ปัญหา 4: Encoding ผิด

```
❌ UnicodeDecodeError
```

**สาเหตุ:**
- ไฟล์ .txt ไม่ได้เป็น UTF-8 encoding

**วิธีแก้:**

**ใน Notepad:**
1. เปิดไฟล์ .txt
2. File → Save As
3. เลือก Encoding: UTF-8
4. Save

**ใน VS Code:**
1. เปิดไฟล์ .txt
2. ดูมุมขวาล่าง จะเห็น encoding
3. คลิกที่ encoding
4. เลือก "Save with Encoding"
5. เลือก UTF-8

---

### ปัญหา 5: Label ว่างเปล่า

```
⚠️ Empty labels: 50 files
```

**สาเหตุ:**
- ไฟล์ .txt ไม่มีข้อความ

**วิธีแก้:**
- เปิดไฟล์ .txt และใส่ข้อความภาษาลาว
- ลบไฟล์ที่ว่างออก

---

### ปัญหา 6: ภาพเสียหาย

```
❌ Corrupted images: 10 files
```

**สาเหตุ:**
- ไฟล์ภาพเสียหาย
- ดาวน์โหลดไม่สมบูรณ์

**วิธีแก้:**
- ลบไฟล์ที่เสียหาย
- ดาวน์โหลดใหม่
- ตรวจสอบว่าเปิดภาพได้หรือไม่

---

## 📝 Checklist ก่อนใช้งาน

- [ ] แตก ZIP แล้ว
- [ ] มี folder `images/` และ `labels/`
- [ ] ไฟล์ภาพอยู่ใน `images/`
- [ ] ไฟล์ label อยู่ใน `labels/`
- [ ] ชื่อไฟล์ตรงกัน (001.png ↔ 001.txt)
- [ ] ไฟล์ .txt เป็น UTF-8 encoding
- [ ] ไฟล์ .txt มีข้อความภาษาลาว
- [ ] ภาพเปิดได้ปกติ

---

## 🛠️ เครื่องมือช่วยเหลือ

### 1. ตรวจสอบ Dataset
```batch
python check_dataset.py
```

### 2. สร้าง Dataset ตัวอย่าง
```batch
python create_sample_dataset.py
```

### 3. ทดสอบระบบ
```batch
python test_system.py
```

---

## 💡 Tips

### Tip 1: ใช้ Absolute Path
```python
# แนะนำ
DATASET_PATH = "G:/my_lao_dataset"
```

### Tip 2: ตรวจสอบด้วย File Explorer
1. เปิด folder dataset
2. ตรวจสอบว่ามี `images/` และ `labels/`
3. เปิดดูไฟล์ 2-3 ไฟล์
4. ตรวจสอบชื่อไฟล์

### Tip 3: เริ่มจาก Dataset เล็กๆ
- ลองใช้ 10-20 ภาพก่อน
- ถ้าทำงานได้ ค่อยเพิ่มเป็น 100-1000 ภาพ

### Tip 4: ตั้งชื่อไฟล์แบบเป็นระบบ
```
001.png, 002.png, 003.png, ...
001.txt, 002.txt, 003.txt, ...
```

---

## 🚀 ขั้นตอนแนะนำ

### สำหรับผู้เริ่มต้น:

1. **สร้าง Dataset ตัวอย่าง**
   ```batch
   python create_sample_dataset.py
   ```

2. **ตรวจสอบ Dataset**
   ```batch
   python check_dataset.py
   ```

3. **ทดสอบ Training**
   ```batch
   python train_lao_ocr_simple.py
   ```

### สำหรับผู้ที่มี Dataset แล้ว:

1. **ตรวจสอบ Dataset**
   ```batch
   python check_dataset.py
   ```

2. **แก้ไขปัญหาที่พบ**

3. **เริ่ม Training**
   ```batch
   python train_lao_ocr_simple.py
   ```

---

## 📞 ยังมีปัญหา?

ถ้ายังแก้ไม่ได้:

1. รัน `python check_dataset.py`
2. Copy ผลลัพธ์ที่ได้
3. ส่งให้ผมดู
4. ผมจะช่วยแก้ไขให้

---

**ໂຊກດີ! (Good luck!)** 🚀
