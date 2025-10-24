# 📚 Incremental Training - การ Fine-tune ทีละส่วน

## 🎯 คำตอบสั้นๆ

**คำถาม:** Dataset 1000GB สามารถ fine-tune ทีละ 10GB ได้ไหม? โมเดลจะใหญ่ขึ้นไหม?

**คำตอบ:**

### ✅ ได้! สามารถ fine-tune ทีละส่วนได้

### ✅ โมเดล (LoRA Adapter) จะ**ไม่ใหญ่ขึ้น**!
- Adapter ยังคงขนาด **~100-500 MB**
- ไม่ว่าจะ train ด้วย dataset 10GB หรือ 1000GB
- ขนาดขึ้นกับ **LoRA rank** ไม่ใช่ขนาด dataset

---

## 📖 อธิบายแบบละเอียด

### 1. ทำไมโมเดลไม่ใหญ่ขึ้น?

#### LoRA Adapter มีขนาดคงที่

```python
# LoRA Adapter ขนาดขึ้นกับ rank ไม่ใช่ dataset
adapter = create_lora_adapter(
    rank=16,  # ← นี่กำหนดขนาด
    alpha=32,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"]
)

# ขนาด adapter = rank × จำนวน target modules × dimension
# ประมาณ: 16 × 4 × 2048 = ~130 MB
```

**ไม่ว่าจะ train ด้วย:**
- 10 GB dataset → Adapter = 130 MB
- 100 GB dataset → Adapter = 130 MB
- 1000 GB dataset → Adapter = 130 MB

**ขนาดเท่าเดิม!** ✅

---

### 2. Incremental Training (การ train ทีละส่วน)

#### วิธีที่ 1: Continue Training (แนะนำ) ⭐

```python
# Round 1: Train ด้วย dataset 10GB แรก
train(
    dataset="dataset_part1_10GB",
    output="./models/adapter_v1"
)
# ได้: adapter_v1 (100 MB)

# Round 2: Train ต่อด้วย dataset 10GB ถัดไป
train(
    dataset="dataset_part2_10GB",
    checkpoint="./models/adapter_v1",  # ← โหลด checkpoint เดิม
    output="./models/adapter_v2"
)
# ได้: adapter_v2 (100 MB) - ขนาดเท่าเดิม!

# Round 3: Train ต่อด้วย dataset 10GB ถัดไป
train(
    dataset="dataset_part3_10GB",
    checkpoint="./models/adapter_v2",
    output="./models/adapter_v3"
)
# ได้: adapter_v3 (100 MB) - ยังขนาดเท่าเดิม!
```

**ผลลัพธ์:**
- ✅ Adapter ขนาดเท่าเดิม (100 MB)
- ✅ เรียนรู้จาก dataset ทั้งหมด
- ✅ ไม่ต้องโหลด dataset ทั้งหมดพร้อมกัน

---

#### วิธีที่ 2: Data Streaming (สำหรับ dataset ใหญ่มาก)

```python
from datasets import load_dataset

# โหลด dataset แบบ streaming (ไม่โหลดทั้งหมด)
dataset = load_dataset(
    "your_dataset",
    streaming=True  # ← โหลดทีละส่วน
)

# Train แบบ streaming
trainer = Trainer(
    model=model,
    train_dataset=dataset,
    # ระบบจะโหลดข้อมูลทีละ batch
)

trainer.train()
```

**ข้อดี:**
- ✅ ไม่ต้องโหลด dataset ทั้งหมดเข้า RAM
- ✅ ประหยัด memory
- ✅ เหมาะกับ dataset ขนาดใหญ่มาก

---

### 3. ตัวอย่างการใช้งานจริง

#### สถานการณ์: Dataset 1000GB

```
Dataset ทั้งหมด: 1000GB (1 ล้านภาพ)
แบ่งเป็น: 100 ส่วน × 10GB (10,000 ภาพต่อส่วน)
```

#### แผนการ Training:

```python
# เตรียม dataset
datasets = [
    "dataset_part_001",  # 10GB
    "dataset_part_002",  # 10GB
    ...
    "dataset_part_100",  # 10GB
]

# Training loop
checkpoint = None
for i, dataset_part in enumerate(datasets):
    print(f"Training round {i+1}/100")
    
    # Train ด้วย dataset ส่วนนี้
    train(
        dataset=dataset_part,
        checkpoint=checkpoint,  # โหลด checkpoint จากรอบก่อน
        output=f"./models/adapter_v{i+1}"
    )
    
    # บันทึก checkpoint สำหรับรอบถัดไป
    checkpoint = f"./models/adapter_v{i+1}"
    
    print(f"✓ Round {i+1} complete")
    print(f"  Adapter size: ~100 MB (ไม่เปลี่ยน)")

# ผลลัพธ์สุดท้าย
print("Training complete!")
print(f"Final adapter: ./models/adapter_v100")
print(f"Size: ~100 MB (ยังคงขนาดเท่าเดิม!)")
```

---

### 4. ขนาด Adapter vs Dataset Size

#### ตารางเปรียบเทียบ:

| Dataset Size | Adapter Size | คำอธิบาย |
|--------------|--------------|----------|
| 1 GB | 100 MB | ขนาดพื้นฐาน |
| 10 GB | 100 MB | ไม่เปลี่ยน ✓ |
| 100 GB | 100 MB | ไม่เปลี่ยน ✓ |
| 1000 GB | 100 MB | ไม่เปลี่ยน ✓ |
| 10000 GB | 100 MB | ยังไม่เปลี่ยน ✓ |

**สรุป:** ขนาด adapter **ไม่ขึ้นกับ** ขนาด dataset!

---

### 5. สิ่งที่กำหนดขนาด Adapter

#### ปัจจัยที่มีผล:

```python
# 1. LoRA Rank (สำคัญที่สุด)
rank = 16  # ← ยิ่งมากยิ่งใหญ่

# ขนาด adapter:
# rank=8  → ~50 MB
# rank=16 → ~100 MB (แนะนำ)
# rank=32 → ~200 MB
# rank=64 → ~400 MB

# 2. Target Modules
target_modules = [
    "q_proj",    # Query projection
    "k_proj",    # Key projection
    "v_proj",    # Value projection
    "o_proj",    # Output projection
]
# ยิ่งมาก modules ยิ่งใหญ่

# 3. Model Size
# โมเดลใหญ่ → adapter ใหญ่
# Qwen2-VL-2B → adapter ~100 MB
# Qwen2-VL-7B → adapter ~300 MB
```

**ไม่ขึ้นกับ:**
- ❌ ขนาด dataset
- ❌ จำนวนภาพ
- ❌ จำนวน epochs
- ❌ batch size

---

## 🔧 วิธีการ Train ทีละส่วน

### วิธีที่ 1: Manual Splitting (แบบแบ่งเอง)

```bash
# แบ่ง dataset
dataset/
├── part_001/  # 10GB
│   ├── images/
│   └── labels/
├── part_002/  # 10GB
│   ├── images/
│   └── labels/
...
└── part_100/  # 10GB
    ├── images/
    └── labels/

# Train ทีละส่วน
python train_minimal.py --dataset dataset/part_001 --output models/adapter_v1
python train_minimal.py --dataset dataset/part_002 --checkpoint models/adapter_v1 --output models/adapter_v2
python train_minimal.py --dataset dataset/part_003 --checkpoint models/adapter_v2 --output models/adapter_v3
...
```

---

### วิธีที่ 2: Automatic Incremental Training

```python
# incremental_train.py
import os
from pathlib import Path

def incremental_training(
    dataset_parts,
    output_dir="./models",
    epochs_per_part=1
):
    """
    Train ทีละส่วนอัตโนมัติ
    
    Args:
        dataset_parts: list ของ dataset paths
        output_dir: โฟลเดอร์เก็บ adapters
        epochs_per_part: จำนวน epochs ต่อส่วน
    """
    checkpoint = None
    
    for i, dataset_part in enumerate(dataset_parts):
        print(f"\n{'='*60}")
        print(f"Training Round {i+1}/{len(dataset_parts)}")
        print(f"Dataset: {dataset_part}")
        print(f"{'='*60}\n")
        
        # ตั้งค่า output
        output_path = Path(output_dir) / f"adapter_v{i+1}"
        
        # Train
        train(
            dataset=dataset_part,
            checkpoint=checkpoint,
            output=output_path,
            epochs=epochs_per_part
        )
        
        # อัพเดท checkpoint
        checkpoint = output_path
        
        # แสดงผล
        adapter_size = get_folder_size(output_path)
        print(f"\n✓ Round {i+1} complete!")
        print(f"  Adapter saved: {output_path}")
        print(f"  Adapter size: {adapter_size:.2f} MB")
        print(f"  Progress: {i+1}/{len(dataset_parts)} ({(i+1)/len(dataset_parts)*100:.1f}%)")
    
    print(f"\n{'='*60}")
    print("Training Complete!")
    print(f"{'='*60}")
    print(f"Final adapter: {checkpoint}")
    print(f"Total rounds: {len(dataset_parts)}")

# ใช้งาน
dataset_parts = [
    "./dataset/part_001",
    "./dataset/part_002",
    "./dataset/part_003",
    # ... เพิ่มได้เรื่อยๆ
]

incremental_training(dataset_parts)
```

---

### วิธีที่ 3: Data Streaming (แนะนำสำหรับ dataset ใหญ่มาก)

```python
from datasets import load_dataset
from torch.utils.data import DataLoader

# โหลด dataset แบบ streaming
dataset = load_dataset(
    "imagefolder",
    data_dir="./dataset_1000GB",
    streaming=True,  # ← ไม่โหลดทั้งหมด
    split="train"
)

# สร้าง dataloader
dataloader = DataLoader(
    dataset,
    batch_size=4,
    # ระบบจะโหลดทีละ batch
)

# Train
for epoch in range(3):
    for batch in dataloader:
        # Train ทีละ batch
        # ไม่ต้องโหลดทั้งหมดเข้า memory
        train_step(batch)
```

**ข้อดี:**
- ✅ ไม่ต้องแบ่ง dataset เอง
- ✅ ประหยัด memory
- ✅ โหลดข้อมูลทีละส่วนอัตโนมัติ

---

## 💡 Best Practices

### 1. แบ่ง Dataset อย่างไร?

```python
# แนะนำ: แบ่งตามขนาดที่จัดการได้
# ขึ้นกับ RAM และ disk space

# ถ้ามี RAM 32GB:
part_size = "10-20 GB"  # ✓ เหมาะสม

# ถ้ามี RAM 64GB:
part_size = "20-50 GB"  # ✓ เหมาะสม

# ถ้ามี RAM 128GB:
part_size = "50-100 GB"  # ✓ เหมาะสม
```

### 2. จำนวน Epochs ต่อส่วน?

```python
# แนะนำ: 1 epoch ต่อส่วน
epochs_per_part = 1

# เหตุผล:
# - ถ้า train หลายรอบ จะเห็น dataset ทั้งหมดหลายครั้ง
# - Round 1: part 1 (1 epoch)
# - Round 2: part 2 (1 epoch)
# - ...
# - Round 100: part 100 (1 epoch)
# = รวม 100 rounds = เห็น dataset ทั้งหมด 1 ครั้ง

# ถ้าต้องการเห็น dataset หลายครั้ง:
# - วน loop ทั้งหมดอีกรอบ
# - หรือเพิ่ม epochs_per_part
```

### 3. บันทึก Checkpoint

```python
# บันทึกทุกรอบ
save_checkpoint_every_round = True

# เก็บแค่ checkpoint ล่าสุด (ประหยัดพื้นที่)
keep_only_latest = True

# หรือเก็บทุก checkpoint (ใช้พื้นที่มาก)
keep_all_checkpoints = False
```

### 4. Monitoring

```python
# ติดตาม metrics
metrics = {
    'round': i,
    'dataset_part': dataset_part,
    'train_loss': loss,
    'val_loss': val_loss,
    'adapter_size': adapter_size,
    'time_taken': time_taken
}

# บันทึกลง log
save_metrics(metrics)
```

---

## 📊 ตัวอย่างผลลัพธ์

### Training 1000GB Dataset (100 rounds × 10GB)

```
Round 1/100:
  Dataset: part_001 (10GB, 10,000 images)
  Training... ✓
  Adapter: adapter_v1 (100 MB)
  Time: 30 minutes

Round 2/100:
  Dataset: part_002 (10GB, 10,000 images)
  Training... ✓
  Adapter: adapter_v2 (100 MB)  ← ยังขนาดเท่าเดิม!
  Time: 30 minutes

...

Round 100/100:
  Dataset: part_100 (10GB, 10,000 images)
  Training... ✓
  Adapter: adapter_v100 (100 MB)  ← ยังขนาดเท่าเดิม!
  Time: 30 minutes

Total:
  Dataset: 1000GB (1,000,000 images)
  Final Adapter: 100 MB  ← ไม่ใหญ่ขึ้น!
  Total Time: 50 hours (100 rounds × 30 min)
```

---

## 🎯 สรุป

### คำถาม: Dataset 1000GB สามารถ fine-tune ทีละ 10GB ได้ไหม?

**คำตอบ:** ✅ **ได้!**

### คำถาม: โมเดลจะใหญ่ขึ้นไหม?

**คำตอบ:** ❌ **ไม่ใหญ่ขึ้น!**

### เหตุผล:

1. **LoRA Adapter มีขนาดคงที่**
   - ขึ้นกับ rank ไม่ใช่ dataset size
   - rank=16 → ~100 MB
   - ไม่ว่า dataset จะ 10GB หรือ 1000GB

2. **Continue Training**
   - Train ทีละส่วน
   - โหลด checkpoint จากรอบก่อน
   - Adapter ยังขนาดเท่าเดิม

3. **Data Streaming**
   - โหลดข้อมูลทีละส่วน
   - ไม่ต้องโหลดทั้งหมด
   - ประหยัด memory

---

## 💾 การจัดเก็บ

### ถ้าเก็บทุก Checkpoint:

```
models/
├── adapter_v1/    (100 MB)
├── adapter_v2/    (100 MB)
├── adapter_v3/    (100 MB)
...
└── adapter_v100/  (100 MB)

Total: 100 × 100 MB = 10 GB
```

### ถ้าเก็บแค่ล่าสุด (แนะนำ):

```
models/
└── adapter_latest/  (100 MB)

Total: 100 MB
```

---

## 🚀 วิธีใช้งาน

### 1. แบ่ง Dataset

```bash
python split_dataset.py --input dataset_1000GB --output dataset_parts --size 10GB
```

### 2. Train ทีละส่วน

```bash
python incremental_train.py --dataset_dir dataset_parts --output models/lao_adapter
```

### 3. ใช้งาน

```python
# โหลด adapter ตัวสุดท้าย
model = load_model_with_adapter("models/lao_adapter/adapter_v100")

# ใช้งาน
result = model.predict(image)
```

---

## 🤔 คำถามที่พบบ่อย

### Q: ต้อง train ตามลำดับหรือไม่?
**A:** ไม่จำเป็น แต่แนะนำให้ train ตามลำดับเพื่อความสม่ำเสมอ

### Q: สามารถ train แบบ parallel ได้ไหม?
**A:** ไม่ได้ ต้อง train ทีละส่วนตามลำดับ เพราะต้องโหลด checkpoint จากรอบก่อน

### Q: ถ้า train ครึ่งทางแล้วหยุด จะเริ่มต่อได้ไหม?
**A:** ได้! โหลด checkpoint ล่าสุดแล้ว train ต่อ

### Q: ผลลัพธ์จะดีเท่า train ทั้งหมดพร้อมกันไหม?
**A:** ใกล้เคียงมาก บางครั้งอาจดีกว่าด้วยซ้ำ (เพราะเห็นข้อมูลหลากหลาย)

### Q: ควร shuffle dataset ก่อนแบ่งไหม?
**A:** ✅ ควร! เพื่อให้แต่ละส่วนมีความหลากหลาย

---

**Made with ❤️ for Lao OCR**
