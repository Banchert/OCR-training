# 🚀 Quick Start Guide - OCR Fine-tuning

## ⚡ 3-Step Quick Start

### **Step 1: Launch Application**

```batch
# Double-click this file:
start_training_ui.bat
```

### **Step 2: Import Dataset**

1. Go to **📁 Dataset** tab
2. Enter dataset path: `./datasets/sample_lao`
3. Click **"📥 Import Dataset"**
4. Verify statistics and preview

### **Step 3: Start Training**

1. Go to **🤖 Model** tab
2. Click **"💾 Save Configuration"**
3. Go to **🎯 Training** tab
4. Click **"▶️ Start Training"**

**Done!** Training will start in background.

---

## 📋 Prerequisites

### **System Requirements**

✅ Windows 10/11 (64-bit)  
✅ Python 3.10+ (3.13.5 recommended)  
✅ NVIDIA RTX 4090 D (24GB VRAM)  
✅ CUDA 11.8+  
✅ 64GB RAM  
✅ 100GB+ free disk space  

### **Check Your System**

```batch
# Run this to verify:
RUN.bat → Option 2 (Check System Status)
```

---

## 🎯 What Each Tab Does

### **📁 Dataset Tab**
- **Purpose:** Import and prepare your training data
- **Actions:**
  - Browse to dataset folder
  - Auto-detect images and labels
  - Split into train/val/test (80/10/10)
  - Preview samples

### **🤖 Model Tab**
- **Purpose:** Configure training parameters
- **Settings:**
  - Learning Rate: `2e-4` (default)
  - Batch Size: `1` (Qwen2-VL requirement)
  - Gradient Accumulation: `24` (effective batch=24)
  - Epochs: `3` (default)
  - Max Length: `512` tokens

### **🎯 Training Tab**
- **Purpose:** Monitor and control training
- **Features:**
  - Start/Pause/Stop buttons
  - Real-time loss display
  - GPU memory monitoring
  - Training logs
  - Progress tracking

### **🧪 Testing Tab**
- **Purpose:** Test OCR on images
- **Actions:**
  - Upload test image
  - Select model (base or fine-tuned)
  - Run OCR
  - View results

---

## 📁 Dataset Format

Your dataset should be in one of these formats:

### **Format 1: Separate Folders**
```
your_dataset/
├── images/
│   ├── img_001.png
│   ├── img_002.png
│   └── ...
└── labels/
    ├── img_001.txt
    ├── img_002.txt
    └── ...
```

### **Format 2: Flat Structure**
```
your_dataset/
├── img_001.png
├── img_001.txt
├── img_002.png
├── img_002.txt
└── ...
```

**Important:**
- Image formats: `.png`, `.jpg`
- Label format: `.txt` (UTF-8 encoding)
- Each image must have matching label file

---

## 🔧 Configuration

### **Default Settings (Optimized for RTX 4090D)**

```python
Learning Rate: 2e-4
Batch Size: 1 (per device)
Gradient Accumulation: 24
Effective Batch Size: 24
Epochs: 3
Max Sequence Length: 512
FP16: Enabled
Gradient Checkpointing: Enabled
Optimizer: AdamW (Fused)
LR Scheduler: Cosine
```

### **Modify Settings**

1. Go to **🤖 Model** tab
2. Adjust sliders/inputs
3. Click **"💾 Save Configuration"**

---

## 🎓 Training Tips

### **For Small Datasets (<1000 samples)**
- Epochs: 5-10
- Learning Rate: 1e-4
- Enable data augmentation

### **For Medium Datasets (1k-10k samples)**
- Epochs: 3-5
- Learning Rate: 2e-4 (default)
- Augmentation optional

### **For Large Datasets (>10k samples)**
- Epochs: 1-3
- Learning Rate: 2e-4 to 3e-4
- Disable augmentation

### **Memory Issues?**
- Already using batch_size=1 (minimum)
- Reduce max_seq_length: 512 → 256
- Enable gradient_checkpointing (already on)

---

## 🐛 Common Issues & Solutions

### **Issue 1: Model Not Found**

**Error:** `❌ Model ไม่พบ: ./models/base_models/...`

**Solution:**
```batch
# Download model first:
RUN.bat → Option 6 (Download Model)
# Or:
python utils\download_and_setup_model.py
```

### **Issue 2: Dataset Import Fails**

**Error:** `❌ No data found in dataset!`

**Solutions:**
- Check folder structure (see Dataset Format above)
- Verify file extensions (.png, .jpg, .txt)
- Ensure labels are UTF-8 encoded
- Check file permissions

### **Issue 3: CUDA Out of Memory**

**Error:** `CUDA out of memory`

**Solutions:**
- Already using minimum batch_size=1
- Reduce max_seq_length: 512 → 256
- Close other GPU applications
- Restart Python

### **Issue 4: Gradio Upload Warning (404)**

**Warning:** `upload_progress?upload_id=undefined 404`

**Solution:**
- **Ignore it!** This is a known Gradio bug
- Doesn't affect functionality
- Images upload successfully
- OCR works correctly

### **Issue 5: Training Stuck at 0%**

**Problem:** Training doesn't start

**Solutions:**
1. Check if dataset is imported (Tab 📁)
2. Check if config is saved (Tab 🤖)
3. Check if model is downloaded
4. Look at console/terminal for errors

---

## 📊 Expected Performance

### **Training Speed (RTX 4090D)**
- **Samples/second:** 100-150
- **GPU Utilization:** 85-95%
- **Memory Usage:** 18-22GB
- **10k samples, 3 epochs:** ~30-45 minutes

### **Inference Speed**
- **Per image:** 30-50ms
- **Batch (10 images):** 200-300ms

---

## 🎯 After Training

### **1. Find Your Model**

Trained models are saved to:
```
./models/lora_adapters/lao_ocr_YYYYMMDD_HHMMSS/
```

### **2. Test Your Model**

1. Go to **🧪 Testing** tab
2. Select **"Fine-tuned Model"**
3. Enter model path (from above)
4. Upload test image
5. Click **"🔍 Run OCR"**

### **3. Use Your Model**

```python
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor

model_path = "./models/lora_adapters/lao_ocr_20251005_101830"
processor = AutoProcessor.from_pretrained(model_path)
model = Qwen2VLForConditionalGeneration.from_pretrained(model_path)

# Use for OCR...
```

---

## 🔄 Alternative Launchers

### **Method 1: Quick Launcher (Recommended)**
```batch
start_training_ui.bat
```

### **Method 2: Fixed Launcher**
```batch
RUN_FIXED.bat
```

### **Method 3: Menu System**
```batch
RUN.bat
```

### **Method 4: Direct Python**
```batch
python app_fixed.py
```

---

## 📚 Additional Documentation

- **Full Documentation:** `README.md`
- **Project Structure:** `PROJECT_STRUCTURE_CLEAN.md`
- **GPU Optimization:** `RTX4090D_OPTIMIZED_SETTINGS.md`
- **How to Run:** `HOW_TO_RUN.md`

---

## 🆘 Need Help?

1. **Check System:** `RUN.bat` → Option 2
2. **Test GPU:** `RUN.bat` → Option 3
3. **List Models:** `RUN.bat` → Option 4
4. **View Logs:** Check `logs/app.log`

---

## ✅ Checklist Before Training

- [ ] System requirements met (GPU, CUDA, RAM)
- [ ] Model downloaded (Qwen2-VL-2B-Instruct)
- [ ] Dataset prepared (images + labels)
- [ ] Dataset imported successfully
- [ ] Configuration saved
- [ ] Enough disk space (>50GB free)

**All checked?** → Click **"▶️ Start Training"**!

---

**Happy Training! 🎉**
