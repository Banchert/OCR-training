# ⚡ RTX 4090D + 64GB RAM - Optimized Settings

## 🎯 ค่าเริ่มต้นที่ตั้งไว้แล้ว

### **Tab 🤖 Model - Default Configuration:**

```yaml
Model: Qwen/Qwen2-VL-2B-Instruct
Learning Rate: 0.0002 (2e-4)
Batch Size: 12 (per GPU)
Epochs: 3
Max Sequence Length: 512
Gradient Accumulation Steps: 2
DataLoader Workers: 8
```

### **Effective Batch Size:**
```
12 (per device) × 2 (gradient accumulation) = 24
```

---

## 🚀 การปรับปรุงที่ทำ

### **1. Parallel Data Loading**
```python
dataloader_num_workers=8          # ใช้ 8 CPU cores โหลดข้อมูลแบบ parallel
dataloader_pin_memory=True        # ใช้ pinned memory สำหรับ GPU transfer เร็วขึ้น
dataloader_prefetch_factor=2      # Prefetch 2 batches ล่วงหน้า
```

**ผลลัพธ์:** GPU ไม่ต้องรอ data loading, utilization สูงขึ้น

---

### **2. Optimized Optimizer**
```python
optim="adamw_torch_fused"         # Fused AdamW สำหรับ CUDA (เร็วกว่า 20-30%)
lr_scheduler_type="cosine"        # Cosine annealing schedule
warmup_ratio=0.1                  # Warmup 10% ของ total steps
```

**ผลลัพธ์:** Training เร็วขึ้น, convergence ดีขึ้น

---

### **3. Gradient Accumulation**
```python
gradient_accumulation_steps=2     # Accumulate gradients 2 steps
```

**ผลลัพธ์:** 
- Effective batch size = 12 × 2 = **24**
- ใช้ VRAM น้อยกว่าการใช้ batch size 24 โดยตรง
- Gradient มี stability มากขึ้น

---

### **4. Memory Optimization**
```python
fp16=True                         # Mixed precision training (ประหยัด VRAM 50%)
gradient_checkpointing=True       # Trade compute for memory
max_grad_norm=1.0                 # Gradient clipping
```

**ผลลัพธ์:** 
- ใช้ VRAM ประมาณ **12-16 GB** (จาก 24 GB)
- เหลือ VRAM สำหรับ batch size ใหญ่ขึ้น

---

## 📊 ประมาณการ Training Time

### **Dataset: 91,750 samples**

```
Steps per epoch = 91,750 / (12 × 2) = 3,823 steps
Total steps (3 epochs) = 11,469 steps

RTX 4090D: ~1.5-2 วินาที/step
= 17,203 - 22,938 วินาที
= 4.8 - 6.4 ชั่วโมง
```

### **เปรียบเทียบ:**

| Configuration | Time/Epoch | Total (3 epochs) |
|---------------|------------|------------------|
| Batch 4, No Parallel | ~8 hours | ~24 hours |
| **Batch 12, Parallel (ค่าเริ่มต้น)** | **~2 hours** | **~6 hours** |
| Batch 16, Parallel | ~1.5 hours | ~4.5 hours |

---

## ⚙️ การตั้งค่าแบบต่างๆ

### **🎯 Balanced (Default) - แนะนำ**
```yaml
Batch Size: 12
Gradient Accumulation: 2
Workers: 8
Epochs: 3
```
- **Effective Batch:** 24
- **VRAM:** ~14 GB
- **Time:** ~6 hours
- **Quality:** ⭐⭐⭐⭐⭐

---

### **⚡ Fast Training**
```yaml
Batch Size: 16
Gradient Accumulation: 1
Workers: 12
Epochs: 2
```
- **Effective Batch:** 16
- **VRAM:** ~18 GB
- **Time:** ~3 hours
- **Quality:** ⭐⭐⭐⭐

---

### **🏆 Maximum Quality**
```yaml
Batch Size: 8
Gradient Accumulation: 4
Workers: 8
Epochs: 5
Learning Rate: 0.0001
```
- **Effective Batch:** 32
- **VRAM:** ~12 GB
- **Time:** ~12 hours
- **Quality:** ⭐⭐⭐⭐⭐⭐

---

### **💾 Memory Constrained (ถ้า VRAM ไม่พอ)**
```yaml
Batch Size: 4
Gradient Accumulation: 4
Workers: 4
Max Seq Length: 256
```
- **Effective Batch:** 16
- **VRAM:** ~8 GB
- **Time:** ~8 hours

---

## 🔧 Advanced Optimizations

### **1. ใช้ Dataset Subset สำหรับ Quick Test**
```python
# ใน app_fixed.py, แก้ import_dataset_handler:
train_data = train_data[:10000]  # ใช้แค่ 10k samples
val_data = val_data[:1000]       # ใช้แค่ 1k samples
```

**ผลลัพธ์:** Training เสร็จใน ~30 นาที (สำหรับทดสอบ)

---

### **2. Enable TF32 (Tensor Float 32)**
```python
# เพิ่มใน app_fixed.py ก่อน training:
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True
```

**ผลลัพธ์:** เร็วขึ้น 10-20% บน RTX 4090

---

### **3. Compile Model (PyTorch 2.0+)**
```python
# เพิ่มหลัง model loading:
model = torch.compile(model, mode="reduce-overhead")
```

**ผลลัพธ์:** เร็วขึ้น 20-30% (แต่ compile ครั้งแรกช้า)

---

## 📈 Monitoring Training

### **ใน Console จะเห็น:**
```
Step 10/11469 | Loss: 2.345 | LR: 0.00020 | GPU: 14.2GB/24GB
Step 20/11469 | Loss: 2.123 | LR: 0.00020 | GPU: 14.2GB/24GB
...
```

### **GPU Utilization ที่ดี:**
- **GPU Util:** 95-100%
- **Memory:** 12-16 GB / 24 GB
- **Power:** 400-450W

### **ถ้า GPU Util ต่ำ (<80%):**
- เพิ่ม `num_workers`
- เพิ่ม `batch_size`
- เพิ่ม `prefetch_factor`

---

## 🎯 Quick Start

### **1. รัน App:**
```bash
python app_fixed.py
```

### **2. Tab Dataset:**
- Path: `./datasets/sample_lao`
- กด **Import Dataset**
- ✅ ตรวจสอบ: 91,750 train samples

### **3. Tab Model:**
- **ใช้ค่าเริ่มต้นที่ตั้งไว้แล้ว!**
- กด **Save Configuration**
- ✅ ตรวจสอบ: Effective Batch Size = 24

### **4. Tab Training:**
- กด **Start Training**
- ✅ รอ ~6 ชั่วโมง

---

## 💡 Tips

### **ลด Training Time:**
1. เพิ่ม batch size เป็น 16
2. ลด epochs เหลือ 2
3. ใช้ subset ของ dataset

### **เพิ่ม Quality:**
1. ลด learning rate เป็น 0.0001
2. เพิ่ม epochs เป็น 5
3. เพิ่ม gradient accumulation เป็น 4

### **แก้ CUDA OOM:**
1. ลด batch size เป็น 8 หรือ 4
2. ลด max_seq_length เป็น 256
3. ลด num_workers เป็น 4

---

## 📊 Expected Results

### **After 3 Epochs:**
- **Training Loss:** ~0.5-1.0
- **Validation Loss:** ~0.6-1.2
- **CER (Character Error Rate):** <5% (สำหรับ Lao text)
- **Model Size:** ~4.5 GB

---

## 🎉 สรุป

**ค่าเริ่มต้นที่ตั้งไว้แล้วเหมาะสมกับ RTX 4090D + 64GB RAM:**

✅ Batch Size: 12  
✅ Gradient Accumulation: 2  
✅ Workers: 8  
✅ Parallel Data Loading  
✅ Fused Optimizer  
✅ Mixed Precision (FP16)  

**แค่กด Save Configuration แล้ว Start Training!** 🚀

---

Made with ⚡ for RTX 4090D
