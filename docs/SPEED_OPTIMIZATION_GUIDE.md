# 🚀 คู่มือเพิ่มความเร็วการ Fine-tune

## 📊 สถานะปัจจุบัน

### การตั้งค่าปัจจุบัน:
- **Batch Size:** 1 (ต่ำมาก)
- **Gradient Accumulation:** 24-32 (ปานกลาง)
- **Gradient Checkpointing:** เปิด (ช้า แต่ประหยัด memory)
- **BF16:** เปิด (ดี)
- **Optimizer:** adamw_torch_fused (ดี)
- **DataLoader Workers:** 0 (ช้า)

### ความเร็วปัจจุบัน:
- ~0.4-0.5 it/s
- ~2.2 วินาที/step
- เหลืออีก ~2 ชั่วโมง

---

## 🎯 วิธีเพิ่มความเร็ว

### 1. **เพิ่ม Batch Size** (ผลกระทบสูงสุด)

**ปัญหา:** Qwen2-VL ใช้ batch_size=1 เท่านั้น (ตาม code)

**แก้ไข:**
- ไม่สามารถเพิ่ม batch size ได้โดยตรง
- แต่เพิ่ม `gradient_accumulation_steps` แทน

**ผลลัพธ์:**
- Effective batch size = 1 × gradient_accumulation_steps
- ยิ่งสูงยิ่งเร็ว (แต่ใช้ memory มากขึ้น)

---

### 2. **เพิ่ม Gradient Accumulation Steps**

**ปัจจุบัน:** 24-32 steps  
**แนะนำ:** 48-64 steps

**วิธีแก้:**
```python
gradient_accumulation_steps=64  # เพิ่มจาก 24 เป็น 64
```

**ผลลัพธ์:**
- เร็วขึ้น 1.5-2 เท่า
- ใช้ memory เพิ่มเล็กน้อย
- Training จะ stable มากขึ้น

---

### 3. **ปิด Gradient Checkpointing** (ถ้า Memory พอ)

**ปัจจุบัน:** เปิดอยู่ (ช้า แต่ประหยัด memory)

**วิธีแก้:**
```python
gradient_checkpointing=False  # ปิด
```

**ผลลัพธ์:**
- เร็วขึ้น 30-40%
- ใช้ memory เพิ่ม ~4-6 GB
- RTX 4090D (24GB) น่าจะพอ

**⚠️ คำเตือน:** ถ้า Out of Memory ให้เปิดกลับ

---

### 4. **เพิ่ม DataLoader Workers**

**ปัจจุบัน:** 0 workers (ช้า)  
**แนะนำ:** 4-8 workers

**วิธีแก้:**
```python
dataloader_num_workers=4  # เพิ่มจาก 0
dataloader_pin_memory=True
dataloader_prefetch_factor=4
```

**ผลลัพธ์:**
- เร็วขึ้น 20-30%
- CPU ทำงานหนักขึ้น
- ลด GPU idle time

---

### 5. **ลด Evaluation Frequency**

**ปัจจุบัน:** eval ทุก 500 steps  
**แนะนำ:** eval ทุก 1000-2000 steps

**วิธีแก้:**
```python
eval_steps=2000  # เพิ่มจาก 500
save_steps=1000  # คงเดิม
```

**ผลลัพธ์:**
- เร็วขึ้น 10-15%
- ลดเวลาที่ใช้ evaluate

---

### 6. **ใช้ torch.compile() (Python 3.11+)**

**วิธีแก้:**
```python
import torch
model = torch.compile(model, mode="reduce-overhead")
```

**ผลลัพธ์:**
- เร็วขึ้น 20-30% (ครั้งแรกจะช้า)
- ต้องใช้ Python 3.11+
- คุณใช้ Python 3.13 ✅

---

### 7. **ปรับ Learning Rate Schedule**

**ปัจจุบัน:** Cosine with warmup  
**แนะนำ:** Constant (ถ้า resume)

**วิธีแก้:**
```python
lr_scheduler_type="constant"  # เปลี่ยนจาก cosine
warmup_steps=0  # ไม่ต้อง warmup เพราะ resume
```

**ผลลัพธ์:**
- ประหยัดเวลา warmup
- เหมาะกับการ resume

---

## 🔧 การใช้งาน

### วิธีที่ 1: แก้ไข Config ใน UI

1. เปิด Gradio UI
2. ไปที่ Tab "Model Config"
3. ปรับค่า:
   - **Gradient Accumulation:** 64
   - **Num Workers:** 4
4. Save Config

### วิธีที่ 2: สร้าง Optimized Config File

สร้างไฟล์ `optimized_training_config.json`:

```json
{
  "learning_rate": 2e-5,
  "batch_size": 1,
  "gradient_accumulation_steps": 64,
  "num_epochs": 1,
  "max_seq_length": 512,
  "num_workers": 4,
  "use_compile": true,
  "cache_images": true,
  "gradient_checkpointing": false
}
```

### วิธีที่ 3: แก้ไข Code โดยตรง

แก้ไข `app_stable.py` บรรทัด 951-978:

```python
training_args = TrainingArguments(
    output_dir=output_dir,
    num_train_epochs=config['num_epochs'],
    per_device_train_batch_size=1,
    per_device_eval_batch_size=1,
    gradient_accumulation_steps=64,  # เพิ่มจาก 24
    learning_rate=config['learning_rate'],
    warmup_steps=0,  # ลดจาก 500 (เพราะ resume)
    logging_steps=10,
    eval_steps=2000,  # เพิ่มจาก 500
    save_steps=1000,
    eval_strategy="steps",
    save_strategy="steps",
    load_best_model_at_end=False,  # ปิดเพื่อความเร็ว
    bf16=True,
    gradient_checkpointing=False,  # ปิดถ้า memory พอ
    dataloader_num_workers=4,  # เพิ่มจาก 0
    dataloader_pin_memory=True,
    dataloader_prefetch_factor=4,
    optim="adamw_torch_fused",
    lr_scheduler_type="constant",  # เปลี่ยนจาก cosine
    max_grad_norm=1.0,
    gradient_checkpointing_kwargs={"use_reentrant": False},
    report_to="none",
    remove_unused_columns=False,
    ddp_find_unused_parameters=False,
)
```

---

## 📈 ผลลัพธ์ที่คาดหวัง

### ก่อนปรับแต่ง:
- Speed: 0.4-0.5 it/s
- Time per step: ~2.2 วินาที
- Remaining: ~2 ชั่วโมง

### หลังปรับแต่ง (แนะนำ):
- Speed: 0.8-1.2 it/s (เพิ่ม 2-2.5 เท่า)
- Time per step: ~0.8-1.2 วินาที
- Remaining: ~45-60 นาที

### หลังปรับแต่ง (สูงสุด):
- Speed: 1.5-2.0 it/s (เพิ่ม 3-4 เท่า)
- Time per step: ~0.5-0.7 วินาที
- Remaining: ~25-35 นาที

---

## ⚠️ ข้อควรระวัง

### 1. Out of Memory
ถ้าเกิด OOM:
- ลด gradient_accumulation_steps
- เปิด gradient_checkpointing กลับ
- ลด num_workers

### 2. Training Unstable
ถ้า loss กระโดด:
- ลด learning_rate
- เพิ่ม gradient_accumulation_steps
- ใช้ cosine scheduler กลับ

### 3. GPU Temperature
ถ้าร้อนเกิน 80°C:
- ลด num_workers
- เพิ่มการระบายอากาศ
- ตรวจสอบ fan

---

## 🎯 คำแนะนำสำหรับคุณ

### สำหรับ Training ปัจจุบัน (กำลังรันอยู่):
**ไม่แนะนำให้หยุด** - ให้รอจนเสร็จ (~1.5 ชั่วโมงเหลือ)

### สำหรับ Training ครั้งต่อไป:
1. ใช้ config ที่ optimize แล้ว
2. เริ่มด้วย gradient_accumulation=64
3. ถ้า memory พอ ปิด gradient_checkpointing
4. เพิ่ม num_workers=4

### การทดสอบ:
1. ทดสอบกับ dataset เล็กๆ ก่อน
2. Monitor GPU memory
3. ตรวจสอบ loss ว่า stable
4. ถ้าโอเค ค่อยใช้กับ full dataset

---

## 📊 สรุปการเปรียบเทียบ

| การตั้งค่า | ปัจจุบัน | แนะนำ | สูงสุด |
|-----------|---------|-------|--------|
| Gradient Accum | 24 | 64 | 64 |
| Gradient Checkpoint | ✅ | ❌ | ❌ |
| Num Workers | 0 | 4 | 8 |
| Eval Steps | 500 | 2000 | 2000 |
| Compile | ❌ | ✅ | ✅ |
| Speed (it/s) | 0.4-0.5 | 0.8-1.2 | 1.5-2.0 |
| Time Remaining | 2 ชม. | 45-60 นาที | 25-35 นาที |
| Memory Usage | 18 GB | 22 GB | 23 GB |

---

## 💡 Tips เพิ่มเติม

1. **Monitor GPU:** ใช้ `nvidia-smi -l 1` เพื่อดู utilization
2. **Check Loss:** ดูว่า loss ลดลงเรื่อยๆ
3. **Temperature:** ควรต่ำกว่า 80°C
4. **Backup:** สำรองข้อมูล checkpoint ก่อนทดลอง

---

**สร้างเมื่อ:** 2025-10-08 12:05  
**สำหรับ:** RTX 4090D 24GB  
**Model:** Qwen2-VL-2B-Instruct
