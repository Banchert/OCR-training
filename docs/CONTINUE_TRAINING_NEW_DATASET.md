# 🔄 วิธีเทรนต่อด้วย Dataset ใหม่

## 🎯 สถานการณ์

คุณมี:
- ✅ โมเดลที่เทรนแล้ว: `checkpoint-20000` (87% complete)
- ✅ Dataset ใหม่ที่ต้องการเทรนเพิ่ม

คุณต้องการ:
- เทรนต่อจากโมเดลที่มี แทนที่จะเริ่มใหม่
- ใช้ dataset ใหม่

---

## ✅ วิธีที่ 1: ใช้ Gradio UI (ง่ายที่สุด)

### ขั้นตอน:

#### 1. เปิด UI
```bash
START.bat
```

#### 2. Import Dataset ใหม่
- ไปที่ Tab **"Dataset"**
- ใส่ path ของ dataset ใหม่: `./datasets/your_new_dataset`
- กด **"Import Dataset"**
- ตรวจสอบว่าโหลดสำเร็จ

#### 3. เปลี่ยน Base Model
- ไปที่ Tab **"Model Config"**
- ในช่อง **"Base Model"** เปลี่ยนเป็น:
  ```
  ./models/lora_adapters/lao_ocr_20251005_214543/checkpoint-20000
  ```

#### 4. ปรับ Learning Rate (สำคัญ!)
- เนื่องจากโมเดลเทรนมาแล้ว ควรใช้ LR ต่ำกว่า
- แนะนำ: `1e-5` (0.00001)
- เดิม: `2e-5` (0.00002)

#### 5. ปรับการตั้งค่าอื่นๆ (Optional)
- **Gradient Accumulation:** 96 (สำหรับ RTX 4090)
- **Num Workers:** 12
- **Gradient Checkpointing:** ปิด (False)
- **Num Epochs:** 1-2 (ไม่ต้องเยอะ)

#### 6. Save Config
- กด **"Save Config"**

#### 7. Start Training
- ไปที่ Tab **"Training"**
- กด **"Start Training"**

---

## ✅ วิธีที่ 2: ใช้ Config File

### ขั้นตอน:

#### 1. Copy Config
```bash
copy continue_with_new_dataset_config.json optimized_training_config.json
```

#### 2. รัน UI
```bash
START.bat
```

#### 3. Import Dataset
- Tab "Dataset" → Import dataset ใหม่

#### 4. Start Training
- Tab "Training" → Start Training
- ระบบจะใช้ config ที่เตรียมไว้

---

## ✅ วิธีที่ 3: ใช้ Python Script

สร้างสคริปต์เอง:

```python
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor, TrainingArguments, Trainer
from peft import LoraConfig, get_peft_model
import torch

# 1. โหลดโมเดลที่เทรนแล้ว
base_model_path = "./models/lora_adapters/lao_ocr_20251005_214543/checkpoint-20000"

print("Loading model from checkpoint...")
model = Qwen2VLForConditionalGeneration.from_pretrained(
    base_model_path,
    torch_dtype=torch.bfloat16,
    device_map="auto"
)

processor = AutoProcessor.from_pretrained(base_model_path)

# 2. โหลด dataset ใหม่
from src.dataset_manager import DatasetManager

dataset_manager = DatasetManager()
new_dataset = dataset_manager.load_dataset("./datasets/your_new_dataset")

train_data, val_data, test_data = dataset_manager.split_dataset(
    new_dataset, 0.8, 0.1, 0.1
)

# 3. เตรียม dataset สำหรับเทรน
from app_stable import OCRTrainDatasetOptimized, OptimizedVisionCollator

train_dataset = OCRTrainDatasetOptimized(train_data, processor)
val_dataset = OCRTrainDatasetOptimized(val_data, processor)
data_collator = OptimizedVisionCollator(processor)

# 4. Setup training arguments
output_dir = "./models/lora_adapters/lao_ocr_continued_" + datetime.now().strftime("%Y%m%d_%H%M%S")

training_args = TrainingArguments(
    output_dir=output_dir,
    num_train_epochs=1,
    per_device_train_batch_size=1,
    per_device_eval_batch_size=1,
    gradient_accumulation_steps=96,
    learning_rate=1e-5,  # ต่ำกว่าเดิม
    warmup_steps=100,
    logging_steps=10,
    eval_steps=2000,
    save_steps=1000,
    eval_strategy="steps",
    save_strategy="steps",
    load_best_model_at_end=False,
    bf16=True,
    gradient_checkpointing=False,
    dataloader_num_workers=12,
    dataloader_pin_memory=True,
    dataloader_prefetch_factor=8,
    optim="adamw_torch_fused",
    lr_scheduler_type="cosine",
    report_to="none",
    remove_unused_columns=False,
)

# 5. Create trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
    processing_class=processor,
    data_collator=data_collator,
)

# 6. Train
print("Starting training with new dataset...")
trainer.train()

# 7. Save
model.save_pretrained(output_dir)
processor.save_pretrained(output_dir)
print(f"✅ Model saved to: {output_dir}")
```

---

## ⚙️ การตั้งค่าที่แนะนำ

### สำหรับ Continue Training:

| Parameter | ค่าที่แนะนำ | เหตุผล |
|-----------|------------|--------|
| **Learning Rate** | `1e-5` | ต่ำกว่าเดิม (โมเดลเทรนมาแล้ว) |
| **Num Epochs** | `1-2` | ไม่ต้องเยอะ |
| **Warmup Steps** | `100-200` | น้อยกว่าเดิม |
| **LR Scheduler** | `cosine` | ลด LR ค่อยๆ |
| **Gradient Accum** | `96` | สำหรับ RTX 4090 |
| **Save Steps** | `1000` | บันทึกบ่อย |

### เปรียบเทียบกับ Training จากศูนย์:

| Parameter | จากศูนย์ | Continue |
|-----------|---------|----------|
| Learning Rate | `2e-5` | `1e-5` ⬇️ |
| Num Epochs | `3-5` | `1-2` ⬇️ |
| Warmup Steps | `500` | `100` ⬇️ |

---

## 🎯 ข้อควรระวัง

### 1. **Learning Rate**
⚠️ **สำคัญมาก!** ต้องใช้ LR ต่ำกว่าเดิม

```python
# ❌ ผิด - LR สูงเกิน
learning_rate=2e-5  # เหมือนเทรนใหม่

# ✅ ถูก - LR ต่ำลง
learning_rate=1e-5  # หรือ 5e-6
```

**เหตุผล:** โมเดลเทรนมาแล้ว ถ้าใช้ LR สูงจะทำลาย knowledge เดิม

### 2. **Num Epochs**
⚠️ ไม่ต้องเทรนเยอะ

```python
# ❌ ผิด - เทรนเยอะเกิน
num_epochs=5  # จะ overfit

# ✅ ถูก
num_epochs=1  # หรือ 2
```

### 3. **Dataset Size**
ถ้า dataset ใหม่เล็ก:
- ลด LR เพิ่ม: `5e-6`
- ลด epochs: `1`
- เพิ่ม regularization

ถ้า dataset ใหม่ใหญ่:
- ใช้ LR ปกติ: `1e-5`
- เพิ่ม epochs: `2-3`

### 4. **Monitor Loss**
ดู loss ว่า:
- ✅ ลดลงเรื่อยๆ → ดี
- ⚠️ กระโดดขึ้นลง → ลด LR
- ❌ เพิ่มขึ้น → หยุดทันที

---

## 📊 ตัวอย่าง Use Case

### Case 1: เพิ่ม Domain เฉพาะ

**สถานการณ์:** เทรนด้วยเอกสารทั่วไป แต่ต้องการเพิ่มความแม่นยำสำหรับ medical documents

```python
# ใช้โมเดลเดิม
base_model = "checkpoint-20000"

# Dataset ใหม่: medical documents
new_dataset = "./datasets/medical_lao"

# ตั้งค่า
learning_rate = 1e-5
num_epochs = 2
```

### Case 2: เพิ่มภาษาใหม่

**สถานการณ์:** เทรนด้วยภาษาลาว ต้องการเพิ่มภาษาเขมร

```python
base_model = "checkpoint-20000"
new_dataset = "./datasets/khmer_ocr"

learning_rate = 1e-5
num_epochs = 3  # เพิ่มหน่อยเพราะภาษาใหม่
```

### Case 3: Fine-tune สำหรับ Handwriting

**สถานการณ์:** เทรนด้วย printed text ต้องการเพิ่ม handwriting

```python
base_model = "checkpoint-20000"
new_dataset = "./datasets/lao_handwriting"

learning_rate = 5e-6  # ต่ำกว่าเพราะ domain ต่างมาก
num_epochs = 5  # เพิ่มเพราะยาก
```

---

## 🔍 การตรวจสอบผลลัพธ์

### 1. เปรียบเทียบ Before/After

```python
# Test ด้วยโมเดลเดิม
result_old = ocr_with_old_model("test.jpg")

# Test ด้วยโมเดลใหม่
result_new = ocr_with_new_model("test.jpg")

# เปรียบเทียบ
print(f"Old: {result_old}")
print(f"New: {result_new}")
```

### 2. ดู Metrics

```python
# ดู eval loss
# ควรต่ำกว่าโมเดลเดิม

# Old model: eval_loss = 0.1232
# New model: eval_loss = 0.0950  ✅ ดีขึ้น
```

### 3. Test กับ Dataset ใหม่

```python
# ทดสอบกับ test set ของ dataset ใหม่
accuracy_new = evaluate_on_new_dataset(model, test_data)
print(f"Accuracy on new dataset: {accuracy_new:.2%}")
```

---

## 💡 Tips

1. **Backup โมเดลเดิม**
   ```bash
   # สำรองก่อนเทรน
   copy checkpoint-20000 checkpoint-20000-backup
   ```

2. **เริ่มด้วย LR ต่ำ**
   - ถ้าไม่แน่ใจ ใช้ `5e-6` ก่อน
   - ค่อยเพิ่มถ้าจำเป็น

3. **Monitor อย่างใกล้ชิด**
   - ดู loss ทุก 10 steps
   - ถ้าแย่ หยุดทันที

4. **Test บ่อยๆ**
   - ทดสอบทุก 500 steps
   - เปรียบเทียบกับโมเดลเดิม

---

## 📝 สรุป

### ✅ ใช่! คุณสามารถ:

1. **ใช้ checkpoint-20000 เป็น base model**
   - ไม่ต้องเริ่มใหม่จาก Qwen2-VL-2B-Instruct

2. **เทรนต่อด้วย dataset ใหม่**
   - แค่ import dataset ใหม่
   - เปลี่ยน base model path

3. **ใช้ผ่าน UI ได้เลย**
   - Tab "Model Config" → เปลี่ยน Base Model
   - Tab "Dataset" → Import dataset ใหม่
   - Tab "Training" → Start Training

### ⚠️ อย่าลืม:
- ลด Learning Rate (1e-5)
- ลด Num Epochs (1-2)
- Monitor loss อย่างใกล้ชิด

---

**พร้อมเทรนต่อแล้ว!** 🚀
