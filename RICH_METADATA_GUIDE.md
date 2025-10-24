# 📊 Rich Metadata Support Guide

**เวอร์ชัน:** 2.1  
**วันที่:** 8 ตุลาคม 2025

---

## 🎯 ภาพรวม

ระบบตอนนี้รองรับ **Rich Metadata** สำหรับ dataset แล้ว! คุณสามารถเพิ่มข้อมูลเมตาดาต้าเช่น font, style, test_mode, generated_at และอื่นๆ ได้

---

## 📁 โครงสร้าง Dataset ที่รองรับ

### รูปแบบที่ 1: โครงสร้างแบบแยกโฟลเดอร์ (แนะนำ)

```
your_dataset/
├── images/
│   ├── image_001.png
│   ├── image_002.png
│   └── ...
├── labels/
│   ├── image_001.txt
│   ├── image_002.txt
│   └── ...
└── metadata/
    ├── image_001.json
    ├── image_002.json
    └── ...
```

### รูปแบบที่ 2: โครงสร้างแบบ Flat

```
your_dataset/
├── image_001.png
├── image_001.txt
├── image_001.json
├── image_002.png
├── image_002.txt
├── image_002.json
└── ...
```

### รูปแบบที่ 3: Label แบบ JSON (ไม่ต้องมีไฟล์ metadata แยก)

```
your_dataset/
├── images/
│   ├── image_001.png
│   └── ...
└── labels/
    ├── image_001.txt  (เก็บ JSON ข้างใน)
    └── ...
```

---

## 📝 รูปแบบ Metadata

### รูปแบบมาตรฐาน (JSON)

```json
{
  "text": "ກະ",
  "font": "BaiHyar",
  "style": "clear",
  "test_mode": true,
  "generated_at": "2025-10-08T14:16:21.858Z"
}
```

### ฟิลด์ที่รองรับ

| ฟิลด์ | ประเภท | จำเป็น | คำอธิบาย |
|------|--------|--------|----------|
| `text` | string | ✅ | ข้อความที่ต้องการ OCR |
| `font` | string | ❌ | ชื่อ font ที่ใช้ |
| `style` | string | ❌ | สไตล์ (clear, blurry, noisy, etc.) |
| `test_mode` | boolean | ❌ | ใช้สำหรับทดสอบหรือไม่ |
| `generated_at` | string | ❌ | วันที่สร้าง (ISO 8601) |
| `*` | any | ❌ | ฟิลด์อื่นๆ ที่ต้องการเพิ่ม |

### ตัวอย่าง Metadata ขั้นสูง

```json
{
  "text": "ສະບາຍດີ",
  "font": "PhetsarathOT",
  "style": "clear",
  "test_mode": false,
  "generated_at": "2025-10-08T14:16:21.858Z",
  "language": "lao",
  "difficulty": "easy",
  "source": "synthetic",
  "augmentation": {
    "rotation": 0,
    "blur": false,
    "noise": false
  },
  "quality_score": 0.95,
  "tags": ["greeting", "common"]
}
```

---

## 🔧 การใช้งาน

### 1. โหลด Dataset พร้อม Metadata

```python
from src.dataset_manager import DatasetManager

# สร้าง DatasetManager
dm = DatasetManager()

# โหลด dataset (รองรับ metadata อัตโนมัติ)
items = dm.load_dataset("path/to/your_dataset")

# ตรวจสอบ metadata
for item in items[:5]:
    print(f"Text: {item.text}")
    print(f"Font: {item.font}")
    print(f"Style: {item.style}")
    print(f"Test Mode: {item.test_mode}")
    print(f"Generated At: {item.generated_at}")
    print(f"Full Metadata: {item.metadata}")
    print("-" * 50)
```

### 2. ดูสถิติ Metadata

```python
# ดูสถิติ metadata
metadata_stats = dm.get_metadata_statistics(items)

print(f"Total items: {metadata_stats['total_items']}")
print(f"Items with metadata: {metadata_stats['items_with_metadata']}")
print(f"Metadata coverage: {metadata_stats['metadata_coverage']:.1f}%")
print(f"\nFonts: {metadata_stats['fonts']}")
print(f"Styles: {metadata_stats['styles']}")
print(f"Test mode count: {metadata_stats['test_mode_count']}")
print(f"Metadata fields: {metadata_stats['metadata_fields']}")
```

**ตัวอย่าง Output:**
```
Total items: 1000
Items with metadata: 850
Metadata coverage: 85.0%

Fonts: {'BaiHyar': 400, 'PhetsarathOT': 300, 'Saysettha': 150}
Styles: {'clear': 600, 'blurry': 150, 'noisy': 100}
Test mode count: 100
Metadata fields: ['text', 'font', 'style', 'test_mode', 'generated_at', 'language', 'difficulty']
```

### 3. กรอง Dataset ตาม Metadata

```python
# กรองเฉพาะ font ที่ต้องการ
baihyar_items = [item for item in items if item.font == 'BaiHyar']
print(f"BaiHyar font: {len(baihyar_items)} items")

# กรองเฉพาะ style ที่ต้องการ
clear_items = [item for item in items if item.style == 'clear']
print(f"Clear style: {len(clear_items)} items")

# กรองเฉพาะที่ไม่ใช่ test mode
training_items = [item for item in items if not item.test_mode]
print(f"Training items: {len(training_items)} items")

# กรองตามหลายเงื่อนไข
filtered_items = [
    item for item in items 
    if item.font == 'BaiHyar' 
    and item.style == 'clear' 
    and not item.test_mode
]
print(f"Filtered items: {len(filtered_items)} items")
```

### 4. ใช้ Metadata ใน Training

```python
# แยก train/val/test โดยไม่รวม test_mode
training_items = [item for item in items if not item.test_mode]
test_items = [item for item in items if item.test_mode]

# Split training items
train_items, val_items, _ = dm.split_dataset(
    training_items,
    train_ratio=0.8,
    val_ratio=0.2,
    test_ratio=0.0
)

print(f"Train: {len(train_items)}")
print(f"Val: {len(val_items)}")
print(f"Test: {len(test_items)}")
```

---

## 🎨 การสร้าง Dataset พร้อม Metadata

### ตัวอย่าง Script สร้าง Dataset

```python
import json
from pathlib import Path
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont

def create_sample_with_metadata(
    text: str,
    font_name: str,
    style: str,
    output_dir: Path,
    index: int
):
    """สร้างตัวอย่าง dataset พร้อม metadata"""
    
    # สร้างรูปภาพ
    img = Image.new('RGB', (200, 100), color='white')
    draw = ImageDraw.Draw(img)
    
    # วาดข้อความ (ใช้ font ที่มี)
    try:
        font = ImageFont.truetype(f"fonts/{font_name}.ttf", 40)
    except:
        font = ImageFont.load_default()
    
    draw.text((10, 30), text, fill='black', font=font)
    
    # บันทึกรูปภาพ
    image_path = output_dir / 'images' / f'sample_{index:04d}.png'
    img.save(image_path)
    
    # สร้าง label
    label_path = output_dir / 'labels' / f'sample_{index:04d}.txt'
    with open(label_path, 'w', encoding='utf-8') as f:
        f.write(text)
    
    # สร้าง metadata
    metadata = {
        'text': text,
        'font': font_name,
        'style': style,
        'test_mode': False,
        'generated_at': datetime.now().isoformat(),
        'language': 'lao',
        'difficulty': 'easy'
    }
    
    metadata_path = output_dir / 'metadata' / f'sample_{index:04d}.json'
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    print(f"Created sample {index}: {text} ({font_name}, {style})")

# สร้าง dataset
output_dir = Path('my_dataset')
(output_dir / 'images').mkdir(parents=True, exist_ok=True)
(output_dir / 'labels').mkdir(parents=True, exist_ok=True)
(output_dir / 'metadata').mkdir(parents=True, exist_ok=True)

# สร้างตัวอย่าง
texts = ['ກະ', 'ຂະ', 'ຄະ', 'ງະ', 'ຈະ']
fonts = ['BaiHyar', 'PhetsarathOT', 'Saysettha']
styles = ['clear', 'blurry', 'noisy']

index = 0
for text in texts:
    for font in fonts:
        for style in styles:
            create_sample_with_metadata(text, font, style, output_dir, index)
            index += 1

print(f"\nCreated {index} samples with metadata!")
```

---

## 📊 ตัวอย่างการใช้งานใน UI

### แสดง Metadata Statistics ใน Gradio

```python
import gradio as gr
from src.dataset_manager import DatasetManager

def load_dataset_with_stats(dataset_path):
    """โหลด dataset และแสดงสถิติ metadata"""
    dm = DatasetManager()
    items = dm.load_dataset(dataset_path)
    
    # ดูสถิติทั่วไป
    stats = dm.get_statistics(items)
    
    # ดูสถิติ metadata
    metadata_stats = dm.get_metadata_statistics(items)
    
    # สร้างรายงาน
    report = f"""
📊 Dataset Statistics

**General:**
- Total samples: {stats['total_samples']}
- Total size: {stats['total_size_gb']:.2f} GB
- Avg text length: {stats['avg_text_length']:.1f} chars
- Languages: {stats['languages']}

**Metadata:**
- Items with metadata: {metadata_stats['items_with_metadata']} ({metadata_stats['metadata_coverage']:.1f}%)
- Fonts: {metadata_stats['fonts']}
- Styles: {metadata_stats['styles']}
- Test mode items: {metadata_stats['test_mode_count']}
- Metadata fields: {', '.join(metadata_stats['metadata_fields'])}
"""
    
    return report, items

# Gradio UI
with gr.Blocks() as demo:
    gr.Markdown("# Dataset Loader with Rich Metadata")
    
    with gr.Row():
        dataset_path = gr.Textbox(label="Dataset Path")
        load_btn = gr.Button("Load Dataset")
    
    stats_output = gr.Markdown()
    
    load_btn.click(
        fn=load_dataset_with_stats,
        inputs=[dataset_path],
        outputs=[stats_output]
    )

demo.launch()
```

---

## 🔍 Backward Compatibility

ระบบยังคงรองรับ dataset แบบเก่า (ไม่มี metadata) ได้เหมือนเดิม:

```
your_dataset/
├── images/
│   ├── image_001.png
│   └── ...
└── labels/
    ├── image_001.txt  (plain text)
    └── ...
```

ระบบจะ:
- ✅ โหลด dataset ได้ปกติ
- ✅ ฟิลด์ metadata จะเป็น `None`
- ✅ ไม่มี error หรือ warning

---

## 🧪 การทดสอบ

### Test Case 1: Dataset พร้อม Metadata

```python
def test_rich_metadata():
    dm = DatasetManager()
    items = dm.load_dataset("test_dataset_with_metadata")
    
    # ตรวจสอบว่าโหลด metadata ได้
    assert items[0].metadata is not None
    assert items[0].font == "BaiHyar"
    assert items[0].style == "clear"
    assert items[0].test_mode == True
    
    # ตรวจสอบสถิติ
    stats = dm.get_metadata_statistics(items)
    assert stats['items_with_metadata'] > 0
    assert 'BaiHyar' in stats['fonts']
    
    print("✅ Rich metadata test passed!")
```

### Test Case 2: Dataset แบบเก่า (ไม่มี Metadata)

```python
def test_backward_compatibility():
    dm = DatasetManager()
    items = dm.load_dataset("old_dataset_without_metadata")
    
    # ตรวจสอบว่าโหลดได้ปกติ
    assert len(items) > 0
    assert items[0].text != ""
    
    # Metadata ควรเป็น None
    assert items[0].metadata is None
    assert items[0].font is None
    assert items[0].style is None
    
    print("✅ Backward compatibility test passed!")
```

---

## 📝 Best Practices

### 1. ตั้งชื่อไฟล์ให้ตรงกัน
```
image_001.png → image_001.txt → image_001.json
```

### 2. ใช้ UTF-8 Encoding
```python
with open(file_path, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False)
```

### 3. Validate Metadata
```python
def validate_metadata(metadata: dict) -> bool:
    required_fields = ['text']
    return all(field in metadata for field in required_fields)
```

### 4. ใช้ ISO 8601 สำหรับวันที่
```python
from datetime import datetime
generated_at = datetime.now().isoformat()
# "2025-10-08T14:16:21.858Z"
```

### 5. เก็บ Metadata แยกไฟล์
- ✅ ง่ายต่อการจัดการ
- ✅ แก้ไขได้โดยไม่กระทบ label
- ✅ รองรับ version control ได้ดี

---

## 🚀 ตัวอย่างการใช้งานจริง

### สร้าง Dataset สำหรับ Multi-Font Training

```python
# สร้าง dataset ที่มีหลาย font
fonts = ['BaiHyar', 'PhetsarathOT', 'Saysettha', 'DokChampa']
texts = ['ກະ', 'ຂະ', 'ຄະ', 'ງະ', 'ຈະ']

for font in fonts:
    for text in texts:
        create_sample_with_metadata(
            text=text,
            font_name=font,
            style='clear',
            output_dir=Path('multi_font_dataset'),
            index=...
        )

# โหลดและกรอง
dm = DatasetManager()
items = dm.load_dataset('multi_font_dataset')

# เทรนแยกตาม font
for font in fonts:
    font_items = [item for item in items if item.font == font]
    print(f"Training {font}: {len(font_items)} samples")
    # train_model(font_items, model_name=f"ocr_{font}")
```

---

## 📚 เอกสารเพิ่มเติม

- [Dataset Manager API](docs/DATASET_MANAGER.md)
- [Training Guide](docs/HOW_TO_FINETUNE.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)

---

**สรุป:** ระบบตอนนี้รองรับ Rich Metadata แล้ว! คุณสามารถเพิ่มข้อมูลเมตาดาต้าเพื่อจัดการ dataset ได้ดีขึ้น 🎉
