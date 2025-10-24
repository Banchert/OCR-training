"""
ตรวจสอบและแก้ไขปัญหา Dataset
Check and fix dataset issues
"""

import os
import sys
from pathlib import Path
from PIL import Image

print("=" * 70)
print("🔍 ตรวจสอบ Dataset / Check Dataset")
print("=" * 70)
print()

# ขอ path จากผู้ใช้
print("📁 กรุณาใส่ path ของ dataset:")
print("   ตัวอย่าง: G:/my_dataset")
print("   หรือ: ./datasets/lao_ocr")
print()

dataset_path = input("Dataset path: ").strip()

if not dataset_path:
    print("❌ ไม่ได้ใส่ path!")
    sys.exit(1)

dataset_path = Path(dataset_path)

print()
print("=" * 70)
print("📊 ผลการตรวจสอบ")
print("=" * 70)
print()

# ตรวจสอบ 1: Path มีอยู่หรือไม่
print("1. ตรวจสอบ path...")
if not dataset_path.exists():
    print(f"   ❌ ไม่พบ path: {dataset_path}")
    print()
    print("   💡 วิธีแก้:")
    print("   - ตรวจสอบว่า path ถูกต้องหรือไม่")
    print("   - ตรวจสอบว่าแตก ZIP แล้วหรือยัง")
    print("   - ลองใช้ path แบบเต็ม เช่น G:/my_dataset")
    sys.exit(1)
else:
    print(f"   ✅ พบ path: {dataset_path}")

# ตรวจสอบ 2: โครงสร้าง folder
print()
print("2. ตรวจสอบโครงสร้าง folder...")

images_dir = dataset_path / 'images'
labels_dir = dataset_path / 'labels'

has_images_folder = images_dir.exists()
has_labels_folder = labels_dir.exists()

if not has_images_folder and not has_labels_folder:
    print("   ❌ ไม่พบ images/ และ labels/ folders")
    print()
    print("   💡 โครงสร้างที่ถูกต้อง:")
    print("   your_dataset/")
    print("   ├── images/")
    print("   │   ├── 001.png")
    print("   │   └── ...")
    print("   └── labels/")
    print("       ├── 001.txt")
    print("       └── ...")
    print()
    print("   📁 ไฟล์ที่พบใน folder นี้:")
    for item in dataset_path.iterdir():
        print(f"      - {item.name}")
    sys.exit(1)

if not has_images_folder:
    print("   ❌ ไม่พบ images/ folder")
    sys.exit(1)

if not has_labels_folder:
    print("   ❌ ไม่พบ labels/ folder")
    sys.exit(1)

print("   ✅ พบ images/ folder")
print("   ✅ พบ labels/ folder")

# ตรวจสอบ 3: นับไฟล์
print()
print("3. ตรวจสอบไฟล์...")

image_files = list(images_dir.glob('*.png')) + list(images_dir.glob('*.jpg')) + list(images_dir.glob('*.jpeg'))
label_files = list(labels_dir.glob('*.txt'))

print(f"   📷 ภาพ: {len(image_files)} ไฟล์")
print(f"   📝 Labels: {len(label_files)} ไฟล์")

if len(image_files) == 0:
    print()
    print("   ❌ ไม่พบไฟล์ภาพใน images/ folder!")
    print()
    print("   💡 วิธีแก้:")
    print("   - ตรวจสอบว่าไฟล์เป็น .png, .jpg, หรือ .jpeg")
    print("   - ตรวจสอบว่าไฟล์อยู่ใน images/ folder จริง")
    sys.exit(1)

if len(label_files) == 0:
    print()
    print("   ❌ ไม่พบไฟล์ label ใน labels/ folder!")
    print()
    print("   💡 วิธีแก้:")
    print("   - ตรวจสอบว่าไฟล์เป็น .txt")
    print("   - ตรวจสอบว่าไฟล์อยู่ใน labels/ folder จริง")
    sys.exit(1)

# ตรวจสอบ 4: จับคู่ไฟล์
print()
print("4. ตรวจสอบการจับคู่ไฟล์...")

matched = 0
missing_labels = []
missing_images = []

for img_path in image_files:
    label_path = labels_dir / f"{img_path.stem}.txt"
    if label_path.exists():
        matched += 1
    else:
        missing_labels.append(img_path.name)

for label_path in label_files:
    img_png = images_dir / f"{label_path.stem}.png"
    img_jpg = images_dir / f"{label_path.stem}.jpg"
    img_jpeg = images_dir / f"{label_path.stem}.jpeg"
    
    if not (img_png.exists() or img_jpg.exists() or img_jpeg.exists()):
        missing_images.append(label_path.name)

print(f"   ✅ จับคู่ได้: {matched} คู่")

if missing_labels:
    print(f"   ⚠️ ภาพที่ไม่มี label: {len(missing_labels)} ไฟล์")
    if len(missing_labels) <= 10:
        for name in missing_labels:
            print(f"      - {name}")

if missing_images:
    print(f"   ⚠️ Label ที่ไม่มีภาพ: {len(missing_images)} ไฟล์")
    if len(missing_images) <= 10:
        for name in missing_images:
            print(f"      - {name}")

# ตรวจสอบ 5: ตรวจสอบเนื้อหา label
print()
print("5. ตรวจสอบเนื้อหา label...")

empty_labels = []
encoding_errors = []
sample_texts = []

for label_path in label_files[:100]:  # ตรวจสอบ 100 ไฟล์แรก
    try:
        with open(label_path, 'r', encoding='utf-8') as f:
            text = f.read().strip()
        
        if not text:
            empty_labels.append(label_path.name)
        elif len(sample_texts) < 3:
            sample_texts.append((label_path.name, text))
    except UnicodeDecodeError:
        encoding_errors.append(label_path.name)

if empty_labels:
    print(f"   ⚠️ Label ว่างเปล่า: {len(empty_labels)} ไฟล์")
    if len(empty_labels) <= 5:
        for name in empty_labels:
            print(f"      - {name}")

if encoding_errors:
    print(f"   ❌ ปัญหา encoding: {len(encoding_errors)} ไฟล์")
    print("   💡 ไฟล์ต้องเป็น UTF-8 encoding")
    if len(encoding_errors) <= 5:
        for name in encoding_errors:
            print(f"      - {name}")

if sample_texts:
    print()
    print("   📝 ตัวอย่าง label:")
    for name, text in sample_texts:
        print(f"      {name}: {text[:50]}...")

# ตรวจสอบ 6: ตรวจสอบภาพ
print()
print("6. ตรวจสอบภาพ...")

corrupted = []
for img_path in image_files[:100]:  # ตรวจสอบ 100 ไฟล์แรก
    try:
        img = Image.open(img_path)
        img.verify()
    except Exception:
        corrupted.append(img_path.name)

if corrupted:
    print(f"   ❌ ภาพเสียหาย: {len(corrupted)} ไฟล์")
    if len(corrupted) <= 5:
        for name in corrupted:
            print(f"      - {name}")
else:
    print("   ✅ ภาพทั้งหมดปกติ")

# สรุป
print()
print("=" * 70)
print("📊 สรุป")
print("=" * 70)
print()

if matched > 0 and not encoding_errors and not corrupted:
    print("✅ Dataset พร้อมใช้งาน!")
    print()
    print(f"📊 สถิติ:")
    print(f"   - ภาพทั้งหมด: {len(image_files)}")
    print(f"   - Label ทั้งหมด: {len(label_files)}")
    print(f"   - จับคู่ได้: {matched} คู่")
    print()
    print("🚀 ขั้นตอนต่อไป:")
    print(f"   1. แก้ไข train_lao_ocr_simple.py")
    print(f"   2. เปลี่ยน DATASET_PATH = \"{dataset_path}\"")
    print(f"   3. รัน: python train_lao_ocr_simple.py")
else:
    print("⚠️ Dataset มีปัญหา กรุณาแก้ไขก่อนใช้งาน")
    print()
    print("💡 ปัญหาที่พบ:")
    if len(missing_labels) > 0:
        print(f"   - ภาพที่ไม่มี label: {len(missing_labels)} ไฟล์")
    if len(missing_images) > 0:
        print(f"   - Label ที่ไม่มีภาพ: {len(missing_images)} ไฟล์")
    if len(empty_labels) > 0:
        print(f"   - Label ว่างเปล่า: {len(empty_labels)} ไฟล์")
    if len(encoding_errors) > 0:
        print(f"   - ปัญหา encoding: {len(encoding_errors)} ไฟล์")
    if len(corrupted) > 0:
        print(f"   - ภาพเสียหาย: {len(corrupted)} ไฟล์")

print()
