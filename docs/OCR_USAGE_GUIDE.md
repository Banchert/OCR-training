# 📚 คู่มือการใช้งานโมเดล OCR

## 🎯 โมเดลนี้ทำอะไรได้บ้าง?

โมเดล **Qwen2-VL-2B-Instruct** ที่เทรนแล้วสามารถทำงานได้หลากหลาย:

### 1. **OCR พื้นฐาน** (Text Extraction)
- อ่านข้อความจากภาพ
- รองรับหลายภาษา (ลาว, ไทย, อังกฤษ, จีน, ฯลฯ)
- รองรับหลาย font และ style

### 2. **OCR พร้อม Layout Understanding**
- เข้าใจโครงสร้างเอกสาร
- แยกหัวข้อ, ย่อหน้า, ตาราง
- รักษาลำดับการอ่าน

### 3. **Document Understanding**
- ตอบคำถามเกี่ยวกับเอกสาร
- สรุปเนื้อหา
- แยกข้อมูลสำคัญ (Named Entity Recognition)

### 4. **Structured Data Extraction**
- แยก metadata (ชื่อ, วันที่, ที่อยู่, ฯลฯ)
- แปลงเป็น JSON
- Form filling

### 5. **Multi-language OCR**
- อ่านภาษาลาวได้แม่นยำ (หลังเทรน)
- รองรับภาษาไทย, อังกฤษ
- Mixed language support

---

## 🚀 วิธีใช้งาน

### วิธีที่ 1: ใช้ผ่าน Python Script

#### 1.1 OCR พื้นฐาน

```python
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
from PIL import Image
import torch

# โหลดโมเดล
model_path = "./models/lora_adapters/lao_ocr_20251005_214543"  # โมเดลที่เทรนแล้ว
processor = AutoProcessor.from_pretrained(model_path, trust_remote_code=True)
model = Qwen2VLForConditionalGeneration.from_pretrained(
    model_path,
    torch_dtype=torch.float16,
    device_map="auto"
)

# เตรียมภาพ
image = Image.open("document.jpg")

# OCR
messages = [{
    "role": "user",
    "content": [
        {"type": "image", "image": "document.jpg"},
        {"type": "text", "text": "Extract all text from this image."}
    ]
}]

# Process
text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
image_inputs, video_inputs = processor.process_vision_info(messages)
inputs = processor(text=[text], images=image_inputs, videos=video_inputs, padding=True, return_tensors="pt")
inputs = inputs.to(model.device)

# Generate
with torch.no_grad():
    generated_ids = model.generate(**inputs, max_new_tokens=512)

# Decode
generated_ids_trimmed = [out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)]
output_text = processor.batch_decode(generated_ids_trimmed, skip_special_tokens=True)[0]

print(output_text)
```

#### 1.2 OCR พร้อม Metadata Extraction

```python
# สำหรับแยก metadata
messages = [{
    "role": "user",
    "content": [
        {"type": "image", "image": "id_card.jpg"},
        {"type": "text", "text": """Extract the following information from this ID card:
- Name
- ID Number
- Date of Birth
- Address
- Issue Date
- Expiry Date

Return as JSON format."""}
    ]
}]

# Process (เหมือนเดิม)
# ...

# Output จะเป็น JSON
# {
#   "name": "ນາງ ສົມຈິດ ວົງສະຫວັນ",
#   "id_number": "1234567890123",
#   "date_of_birth": "01/01/1990",
#   ...
# }
```

#### 1.3 Document Q&A

```python
messages = [{
    "role": "user",
    "content": [
        {"type": "image", "image": "contract.jpg"},
        {"type": "text", "text": "What is the contract start date and end date?"}
    ]
}]

# Process...
# Output: "The contract starts on January 1, 2024 and ends on December 31, 2024."
```

---

### วิธีที่ 2: ใช้ผ่าน Command Line

```bash
# OCR พื้นฐาน
python test_ocr_inference.py document.jpg

# ระบุโมเดลเอง
python test_ocr_inference.py document.jpg ./models/lora_adapters/lao_ocr_20251005_214543
```

---

### วิธีที่ 3: ใช้ผ่าน Gradio UI

```bash
# รัน UI
python app_stable.py

# เปิดเบราว์เซอร์ไปที่ http://127.0.0.1:7860
# Tab "Test" → อัพโหลดภาพ → กด "Run OCR"
```

---

## 📊 การใช้งานกับ Metadata

### ตัวอย่างที่ 1: ID Card / Passport

```python
def extract_id_card(image_path):
    messages = [{
        "role": "user",
        "content": [
            {"type": "image", "image": image_path},
            {"type": "text", "text": """Extract information from this Lao ID card:
            
Required fields:
- ຊື່ (Name)
- ນາມສະກຸນ (Surname)  
- ເລກບັດປະຈຳຕົວ (ID Number)
- ວັນເດືອນປີເກີດ (Date of Birth)
- ບ້ານ (Village)
- ເມືອງ (District)
- ແຂວງ (Province)
- ວັນອອກບັດ (Issue Date)
- ວັນໝົດອາຍຸ (Expiry Date)

Return as JSON with Lao keys."""}
        ]
    }]
    
    # Process...
    return json.loads(output_text)

# ใช้งาน
data = extract_id_card("lao_id.jpg")
print(data["ຊື່"])  # ชื่อ
print(data["ເລກບັດປະຈຳຕົວ"])  # เลขบัตร
```

### ตัวอย่างที่ 2: Invoice / Receipt

```python
def extract_invoice(image_path):
    messages = [{
        "role": "user",
        "content": [
            {"type": "image", "image": image_path},
            {"type": "text", "text": """Extract invoice information:

Required:
- invoice_number
- date
- vendor_name
- vendor_address
- items (list of {description, quantity, unit_price, total})
- subtotal
- tax
- total

Return as JSON."""}
        ]
    }]
    
    # Process...
    return json.loads(output_text)

# ใช้งาน
invoice = extract_invoice("invoice.jpg")
print(f"Total: {invoice['total']}")
for item in invoice['items']:
    print(f"- {item['description']}: {item['total']}")
```

### ตัวอย่างที่ 3: Form / Application

```python
def extract_application_form(image_path):
    messages = [{
        "role": "user",
        "content": [
            {"type": "image", "image": image_path},
            {"type": "text", "text": """Extract all filled information from this application form.

Include:
- All personal information fields
- All checkbox selections
- All signatures and dates
- Any handwritten notes

Return as structured JSON."""}
        ]
    }]
    
    # Process...
    return json.loads(output_text)
```

### ตัวอย่างที่ 4: Table Extraction

```python
def extract_table(image_path):
    messages = [{
        "role": "user",
        "content": [
            {"type": "image", "image": image_path},
            {"type": "text", "text": """Extract the table from this image.

Return as:
- headers: list of column names
- rows: list of lists (each row's values)

Format as JSON."""}
        ]
    }]
    
    # Process...
    data = json.loads(output_text)
    
    # แปลงเป็น pandas DataFrame
    import pandas as pd
    df = pd.DataFrame(data['rows'], columns=data['headers'])
    return df
```

---

## 🎨 Use Cases ที่น่าสนใจ

### 1. **Document Digitization**
```python
# แปลงเอกสารกระดาษเป็น digital
def digitize_document(image_path):
    messages = [{
        "role": "user",
        "content": [
            {"type": "image", "image": image_path},
            {"type": "text", "text": "Extract all text while preserving the document structure (headings, paragraphs, lists)."}
        ]
    }]
    # Returns formatted text with structure
```

### 2. **Automated Data Entry**
```python
# กรอกข้อมูลอัตโนมัติ
def auto_fill_form(id_card_image, form_template):
    # Extract from ID card
    id_data = extract_id_card(id_card_image)
    
    # Fill form
    form_template['name'] = id_data['ຊື່'] + ' ' + id_data['ນາມສະກຸນ']
    form_template['id_number'] = id_data['ເລກບັດປະຈຳຕົວ']
    # ...
    
    return form_template
```

### 3. **Document Verification**
```python
# ตรวจสอบความถูกต้องของเอกสาร
def verify_document(image_path, expected_data):
    extracted = extract_id_card(image_path)
    
    # Check
    if extracted['ເລກບັດປະຈຳຕົວ'] != expected_data['id_number']:
        return False, "ID number mismatch"
    
    # Check expiry
    from datetime import datetime
    expiry = datetime.strptime(extracted['ວັນໝົດອາຍຸ'], '%d/%m/%Y')
    if expiry < datetime.now():
        return False, "ID card expired"
    
    return True, "Valid"
```

### 4. **Multi-page Document Processing**
```python
# ประมวลผลเอกสารหลายหน้า
def process_multi_page(pdf_path):
    from pdf2image import convert_from_path
    
    # แปลง PDF เป็นภาพ
    images = convert_from_path(pdf_path)
    
    # OCR แต่ละหน้า
    results = []
    for i, image in enumerate(images):
        text = run_ocr(image)
        results.append({
            'page': i + 1,
            'text': text
        })
    
    return results
```

### 5. **Batch Processing**
```python
# ประมวลผลหลายไฟล์
def batch_ocr(image_folder):
    from pathlib import Path
    import json
    
    results = []
    
    for image_path in Path(image_folder).glob('*.jpg'):
        try:
            data = extract_id_card(str(image_path))
            results.append({
                'file': image_path.name,
                'data': data,
                'status': 'success'
            })
        except Exception as e:
            results.append({
                'file': image_path.name,
                'error': str(e),
                'status': 'failed'
            })
    
    # Save results
    with open('batch_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    return results
```

---

## 🔧 Advanced Usage

### 1. **Custom Prompts**

```python
# สำหรับภาษาลาว
prompt_lao = "ອ່ານຂໍ້ຄວາມທັງໝົດຈາກຮູບນີ້. ສົ່ງຄືນພຽງແຕ່ຂໍ້ຄວາມເທົ່ານັ້ນ."

# สำหรับ layout preservation
prompt_layout = "Extract text while preserving the exact layout and formatting."

# สำหรับ selective extraction
prompt_selective = "Extract only the names and phone numbers from this document."
```

### 2. **Fine-tuning for Specific Domain**

```python
# ถ้าต้องการเทรนเพิ่มสำหรับ domain เฉพาะ
# เช่น medical records, legal documents

# 1. เตรียม dataset
# 2. รัน training ผ่าน UI
# 3. ใช้โมเดลใหม่
```

### 3. **Post-processing**

```python
def post_process_ocr(text):
    # Clean up
    text = text.strip()
    
    # Fix common OCR errors
    text = text.replace('0', 'O')  # ถ้าเป็นตัวอักษร
    text = text.replace('l', '1')  # ถ้าเป็นตัวเลข
    
    # Validate format
    import re
    if re.match(r'\d{13}', text):  # ID number
        return text
    
    return text
```

### 4. **Integration with Database**

```python
import sqlite3

def save_to_database(extracted_data):
    conn = sqlite3.connect('ocr_results.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO id_cards (name, id_number, dob, address, issue_date, expiry_date)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        extracted_data['ຊື່'],
        extracted_data['ເລກບັດປະຈຳຕົວ'],
        extracted_data['ວັນເດືອນປີເກີດ'],
        extracted_data['ບ້ານ'] + ', ' + extracted_data['ເມືອງ'],
        extracted_data['ວັນອອກບັດ'],
        extracted_data['ວັນໝົດອາຍຸ']
    ))
    
    conn.commit()
    conn.close()
```

---

## 📈 Performance Tips

### 1. **Batch Processing**
```python
# ประมวลผลหลายภาพพร้อมกัน
def batch_inference(image_paths):
    # Prepare all inputs
    all_inputs = []
    for path in image_paths:
        # ... prepare inputs
        all_inputs.append(inputs)
    
    # Batch generate
    with torch.no_grad():
        outputs = model.generate(**batch_inputs)
    
    return outputs
```

### 2. **GPU Optimization**
```python
# ใช้ FP16 สำหรับความเร็ว
model = model.half()  # FP16

# ใช้ torch.compile (Python 3.11+)
model = torch.compile(model)
```

### 3. **Caching**
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def ocr_with_cache(image_hash):
    # OCR...
    return result
```

---

## 🎯 สรุปการใช้งาน

### โมเดลนี้เหมาะกับ:

✅ **OCR ภาษาลาว** - แม่นยำสูงหลังเทรน  
✅ **Document Understanding** - เข้าใจโครงสร้างเอกสาร  
✅ **Metadata Extraction** - แยกข้อมูลเป็น JSON  
✅ **Multi-language** - รองรับหลายภาษา  
✅ **Form Processing** - ประมวลผลแบบฟอร์ม  
✅ **Table Extraction** - แยกตาราง  
✅ **Q&A** - ตอบคำถามเกี่ยวกับเอกสาร  

### ไม่เหมาะกับ:

❌ **Handwriting OCR** - ต้องเทรนเพิ่ม  
❌ **Low quality images** - ต้องปรับปรุงภาพก่อน  
❌ **Real-time video** - ช้าเกินไป  

---

## 📚 ตัวอย่างเพิ่มเติม

ดูตัวอย่างเพิ่มเติมได้ที่:
- `test_ocr_inference.py` - OCR พื้นฐาน
- `examples/` - ตัวอย่างการใช้งานต่างๆ
- `app_stable.py` - Gradio UI

---

**สร้างเมื่อ:** 2025-10-08  
**โมเดล:** Qwen2-VL-2B-Instruct (Fine-tuned for Lao OCR)  
**GPU:** RTX 4090 24GB
