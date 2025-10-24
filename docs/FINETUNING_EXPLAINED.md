# 📚 Fine-tuning คืออะไร? และทำงานอย่างไร?

## 🎯 คำตอบสั้นๆ

**คำถาม:** Fine-tuning จะได้โมเดลใหม่หรือได้ adapter แยก?

**คำตอบ:** ขึ้นกับวิธีที่ใช้!

ระบบนี้ใช้ **LoRA (Low-Rank Adaptation)** ซึ่งจะได้:
- ✅ **Adapter เล็กๆ แยกออกมา** (~100-500 MB)
- ✅ **ใช้ร่วมกับโมเดลต้นฉบับ** (ไม่ต้องเก็บโมเดลใหม่ทั้งหมด)
- ✅ **ประหยัดพื้นที่** (ไม่ต้องเก็บโมเดล 4-5 GB ใหม่ทุกครั้ง)

---

## 📖 อธิบายแบบละเอียด

### 1. Fine-tuning แบบปกติ (Full Fine-tuning)

```
โมเดลต้นฉบับ (4 GB)
        ↓
    Fine-tune
        ↓
โมเดลใหม่ (4 GB)  ← ได้โมเดลใหม่ทั้งหมด
```

**ข้อดี:**
- ✅ ปรับได้ทุก parameter
- ✅ ผลลัพธ์ดีที่สุด

**ข้อเสีย:**
- ❌ ใช้ memory มาก (ต้องการ GPU 24GB+)
- ❌ ใช้เวลานาน
- ❌ เก็บโมเดลใหม่ทั้งหมด (4 GB ต่อครั้ง)

---

### 2. Fine-tuning แบบ LoRA (ที่เราใช้) ⭐

```
โมเดลต้นฉบับ (4 GB)  ← ไม่เปลี่ยน
        +
    LoRA Adapter (100 MB)  ← สร้างใหม่
        ↓
    ใช้งานร่วมกัน
```

**ข้อดี:**
- ✅ ใช้ memory น้อย (GPU 16GB ก็พอ)
- ✅ เร็วกว่า (2-5 เท่า)
- ✅ ประหยัดพื้นที่ (เก็บแค่ adapter 100 MB)
- ✅ สามารถมีหลาย adapters (ภาษาลาว, ไทย, อังกฤษ)

**ข้อเสีย:**
- 🟡 ผลลัพธ์อาจด้อยกว่าเล็กน้อย (แต่ส่วนใหญ่ดีพอ)

---

## 🔧 ขั้นตอนการทำงาน

### ขั้นตอนที่ 1: เตรียม Dataset

```
Dataset/
├── images/
│   ├── img001.png  ← ภาพภาษาลาว
│   ├── img002.png
│   └── ...
└── labels/
    ├── img001.txt  ← "ສະບາຍດີ"
    ├── img002.txt  ← "ຂອບໃຈ"
    └── ...
```

**สิ่งที่เกิดขึ้น:**
1. โหลดภาพและ labels
2. ตรวจสอบความถูกต้อง
3. แบ่งเป็น train/val/test (80/10/10)

---

### ขั้นตอนที่ 2: โหลดโมเดลต้นฉบับ

```python
# ดาวน์โหลดโมเดลต้นฉบับ (ครั้งแรกเท่านั้น)
model = load_model("Qwen/Qwen2-VL-2B-Instruct")
# ขนาด: ~4-5 GB
```

**โมเดลต้นฉบับ:**
- ✅ รู้จักภาษาหลายภาษา (อังกฤษ, จีน, ไทย, ฯลฯ)
- 🟡 แต่ไม่เก่งภาษาลาวมาก
- 🟡 อาจอ่านผิดบางคำ

---

### ขั้นตอนที่ 3: สร้าง LoRA Adapter

```python
# สร้าง LoRA adapter
adapter = create_lora_adapter(
    rank=16,      # ขนาดของ adapter
    alpha=32,     # scaling factor
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"]
)
```

**LoRA Adapter คืออะไร?**
- เป็น "ชั้นเพิ่มเติม" ที่ติดกับโมเดลต้นฉบับ
- มีขนาดเล็ก (~100-500 MB)
- เรียนรู้เฉพาะสิ่งที่ต่างจากโมเดลต้นฉบับ

**เปรียบเทียบ:**
```
โมเดลต้นฉบับ = ครูที่รู้หลายภาษา
LoRA Adapter = สมุดบันทึกเฉพาะภาษาลาว
```

---

### ขั้นตอนที่ 4: Training (Fine-tuning)

```python
# Training
for epoch in range(3):
    for batch in train_data:
        # 1. ส่งภาพเข้าโมเดล
        image = batch['image']
        label = batch['text']  # "ສະບາຍດີ"
        
        # 2. โมเดลทำนาย
        prediction = model(image)  # "ສະບາຍດ" (ผิด)
        
        # 3. คำนวณ loss (ความผิดพลาด)
        loss = calculate_loss(prediction, label)
        
        # 4. ปรับ LoRA adapter (ไม่ปรับโมเดลต้นฉบับ)
        update_lora_adapter(loss)
```

**สิ่งที่เกิดขึ้น:**
1. โมเดลต้นฉบับ: **ไม่เปลี่ยนแปลง** (freeze)
2. LoRA Adapter: **เรียนรู้** จากข้อมูลภาษาลาว
3. Adapter เรียนรู้ว่า:
   - ตัวอักษรลาวมีลักษณะอย่างไร
   - คำภาษาลาวเขียนอย่างไร
   - รูปแบบประโยคภาษาลาว

---

### ขั้นตอนที่ 5: บันทึกผลลัพธ์

```
models/
├── base_model/  ← โมเดลต้นฉบับ (4 GB) - ไม่เปลี่ยน
└── lao_adapter/  ← LoRA Adapter (100 MB) - ใหม่!
    ├── adapter_config.json
    ├── adapter_model.bin
    └── training_config.yaml
```

**ที่เก็บ:**
- โมเดลต้นฉบับ: `./models/Qwen_Qwen2-VL-2B-Instruct/` (4 GB)
- LoRA Adapter: `./models/finetuned/` (100 MB)

---

### ขั้นตอนที่ 6: ใช้งาน

```python
# โหลดโมเดลต้นฉบับ
base_model = load_model("Qwen/Qwen2-VL-2B-Instruct")

# โหลด LoRA adapter
adapter = load_adapter("./models/finetuned/")

# รวมกัน
model = merge(base_model, adapter)

# ใช้งาน
result = model.predict(image)  # "ສະບາຍດີ" ✓ ถูกต้อง!
```

---

## 🎨 เปรียบเทียบแบบง่าย

### Full Fine-tuning (แบบปกติ)
```
ครูคนเดิม (4 GB)
    ↓ เรียนภาษาลาวใหม่ทั้งหมด
ครูคนใหม่ (4 GB)  ← ต้องเก็บครูใหม่ทั้งคน
```

### LoRA Fine-tuning (ที่เราใช้)
```
ครูคนเดิม (4 GB)  ← ยังเป็นคนเดิม
    +
สมุดบันทึกภาษาลาว (100 MB)  ← เพิ่มแค่สมุด
    ↓
ครูใช้สมุดช่วยสอน  ← ใช้ร่วมกัน
```

---

## 📊 ตัวอย่างการใช้งาน

### สถานการณ์ที่ 1: Fine-tune ภาษาลาว

```
โมเดลต้นฉบับ (4 GB)
    +
Adapter ภาษาลาว (100 MB)
    ↓
ใช้อ่าน OCR ภาษาลาว ✓
```

### สถานการณ์ที่ 2: Fine-tune หลายภาษา

```
โมเดลต้นฉบับ (4 GB)  ← ใช้ร่วมกัน
    +
Adapter ภาษาลาว (100 MB)
    หรือ
Adapter ภาษาไทย (100 MB)
    หรือ
Adapter ภาษาเขมร (100 MB)
    ↓
สลับ adapter ตามต้องการ
```

**ประหยัดพื้นที่:**
- Full Fine-tuning: 4 GB × 3 = 12 GB
- LoRA: 4 GB + (100 MB × 3) = 4.3 GB

---

## 🔍 ตัวอย่างโค้ดจริง

### 1. สร้าง LoRA Adapter

```python
from unsloth import FastLanguageModel

# โหลดโมเดลต้นฉบับ
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name="Qwen/Qwen2-VL-2B-Instruct",
    max_seq_length=512,
    load_in_4bit=True,  # ใช้ 4-bit เพื่อประหยัด memory
)

# เพิ่ม LoRA adapter
model = FastLanguageModel.get_peft_model(
    model,
    r=16,  # LoRA rank (ขนาดของ adapter)
    lora_alpha=32,  # scaling factor
    lora_dropout=0.05,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    use_gradient_checkpointing=True,
)

print(f"Trainable parameters: {model.get_nb_trainable_parameters()}")
# Output: ~1-2% ของโมเดลทั้งหมด
```

### 2. Training

```python
from transformers import Trainer, TrainingArguments

# ตั้งค่า training
training_args = TrainingArguments(
    output_dir="./models/lao_adapter",
    num_train_epochs=3,
    per_device_train_batch_size=4,
    learning_rate=2e-4,
    fp16=True,  # ใช้ mixed precision
)

# สร้าง trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
)

# เริ่ม training
trainer.train()

# บันทึก adapter
model.save_pretrained("./models/lao_adapter")
```

### 3. ใช้งาน

```python
# โหลดโมเดลต้นฉบับ
base_model, tokenizer = FastLanguageModel.from_pretrained(
    "Qwen/Qwen2-VL-2B-Instruct"
)

# โหลด LoRA adapter
from peft import PeftModel
model = PeftModel.from_pretrained(
    base_model,
    "./models/lao_adapter"
)

# ใช้งาน
image = load_image("lao_text.png")
result = model.predict(image)
print(result)  # "ສະບາຍດີ"
```

---

## 💾 การจัดเก็บไฟล์

### โครงสร้าง Folder

```
models/
├── Qwen_Qwen2-VL-2B-Instruct/  ← โมเดลต้นฉบับ (4 GB)
│   ├── config.json
│   ├── model.safetensors
│   └── tokenizer.json
│
└── lao_adapter/  ← LoRA Adapter (100 MB)
    ├── adapter_config.json  ← การตั้งค่า adapter
    ├── adapter_model.bin    ← weights ของ adapter
    └── training_config.yaml ← การตั้งค่า training
```

### ขนาดไฟล์

| ไฟล์ | ขนาด | คำอธิบาย |
|------|------|----------|
| โมเดลต้นฉบับ | 4-5 GB | ดาวน์โหลดครั้งเดียว |
| LoRA Adapter | 100-500 MB | สร้างใหม่ทุกครั้ง training |
| Checkpoint | 100-500 MB | บันทึกระหว่าง training |
| Training logs | 1-10 MB | บันทึก metrics |

---

## 🎯 สรุป

### คำถาม: Fine-tuning จะได้อะไร?

**คำตอบ:**

1. **โมเดลต้นฉบับ** (4 GB)
   - ✅ ไม่เปลี่ยนแปลง
   - ✅ ใช้ร่วมกันได้
   - ✅ ดาวน์โหลดครั้งเดียว

2. **LoRA Adapter** (100 MB)
   - ✅ สร้างใหม่จาก training
   - ✅ เฉพาะสำหรับภาษาลาว
   - ✅ ขนาดเล็ก ประหยัดพื้นที่

3. **ใช้งาน**
   - ✅ โหลดโมเดลต้นฉบับ
   - ✅ โหลด adapter
   - ✅ รวมกันแล้วใช้งาน

---

## 🔄 Workflow สมบูรณ์

```
1. เตรียม Dataset
   ↓
2. ดาวน์โหลดโมเดลต้นฉบับ (ครั้งแรก)
   ↓
3. สร้าง LoRA Adapter
   ↓
4. Training (Fine-tune)
   - โมเดลต้นฉบับ: freeze (ไม่เปลี่ยน)
   - LoRA Adapter: train (เรียนรู้)
   ↓
5. บันทึก Adapter
   - โมเดลต้นฉบับ: ยังอยู่ที่เดิม
   - Adapter: บันทึกใหม่
   ↓
6. ใช้งาน
   - โหลดโมเดลต้นฉบับ
   - โหลด Adapter
   - รวมกันใช้งาน
```

---

## 💡 ข้อดีของ LoRA

### 1. ประหยัดพื้นที่
```
Full Fine-tuning:
- โมเดล 1: 4 GB
- โมเดล 2: 4 GB
- โมเดล 3: 4 GB
Total: 12 GB

LoRA:
- โมเดลต้นฉบับ: 4 GB
- Adapter 1: 100 MB
- Adapter 2: 100 MB
- Adapter 3: 100 MB
Total: 4.3 GB
```

### 2. ประหยัด Memory
```
Full Fine-tuning: ต้องการ GPU 24GB+
LoRA: ต้องการ GPU 16GB (หรือ 12GB ถ้าใช้ 4-bit)
```

### 3. เร็วกว่า
```
Full Fine-tuning: 100 images = 30-60 นาที
LoRA: 100 images = 10-20 นาที (เร็วกว่า 2-3 เท่า)
```

### 4. ยืดหยุ่น
```
- สามารถมีหลาย adapters
- สลับ adapter ได้ตามต้องการ
- แชร์โมเดลต้นฉบับได้
```

---

## 🤔 คำถามที่พบบ่อย

### Q: ต้องเก็บโมเดลต้นฉบับไว้ตลอดหรือไม่?
**A:** ใช่ ต้องเก็บไว้ เพราะ adapter ต้องใช้ร่วมกับโมเดลต้นฉบับ

### Q: สามารถรวม adapter เข้ากับโมเดลต้นฉบับได้หรือไม่?
**A:** ได้! สามารถ merge ได้:
```python
merged_model = merge_adapter(base_model, adapter)
merged_model.save_pretrained("./models/merged")
```
แต่จะได้โมเดลใหม่ขนาด 4 GB

### Q: Adapter ใช้กับโมเดลอื่นได้หรือไม่?
**A:** ไม่ได้ adapter ทำงานได้เฉพาะกับโมเดลต้นฉบับที่ train มาเท่านั้น

### Q: ถ้าต้องการผลลัพธ์ดีที่สุด ควรใช้วิธีไหน?
**A:** 
- **LoRA**: เร็ว ประหยัด ผลลัพธ์ดี (แนะนำ) ⭐
- **Full Fine-tuning**: ช้า ใช้ทรัพยากรมาก ผลลัพธ์ดีที่สุด

### Q: LoRA rank ควรตั้งเท่าไหร่?
**A:**
- **rank=8**: เล็กมาก ประหยัด แต่อาจไม่ดีพอ
- **rank=16**: สมดุล (แนะนำ) ⭐
- **rank=32**: ใหญ่ ผลลัพธ์ดีกว่า แต่ใช้ memory มากขึ้น

---

## 📚 อ้างอิง

### Papers:
- LoRA: Low-Rank Adaptation of Large Language Models (2021)
- QLoRA: Efficient Finetuning of Quantized LLMs (2023)

### Tools:
- Unsloth: https://github.com/unslothai/unsloth
- PEFT: https://github.com/huggingface/peft
- Transformers: https://github.com/huggingface/transformers

---

**Made with ❤️ for Lao OCR**
