# 📖 How to Use - OCR Fine-tuning System

**Simple Guide - One File for Everything!**

---

## ⚡ Quick Start

### Step 1: Run the Program

```bash
RUN.bat
```

Or **double-click `RUN.bat`**

### Step 2: Choose from Menu

```
============================================================
  OCR Fine-tuning System
============================================================

  Choose what to do:

  [1] Start Application (Web UI)
  [2] Check System Status
  [3] Test GPU
  [4] List Models
  [5] Move Models from Cache
  [6] Download Model
  [7] Create Sample Dataset
  [8] Fine-tune Model
  [9] Install Dependencies
  [0] Exit

============================================================

Choose (0-9):
```

---

## 📋 Menu Guide

### [1] Start Application

**What it does:**
- Starts the Web UI
- Opens at http://127.0.0.1:7860

**When to use:**
- ✅ Want to use Web interface
- ✅ Test models
- ✅ Manage datasets

### [2] Check System Status

**What it does:**
- Checks Python, GPU, Disk
- Checks dependencies
- Shows models and datasets

**When to use:**
- ✅ First time setup
- ✅ Having problems
- ✅ Want to verify everything is ready

### [3] Test GPU

**What it does:**
- Tests CUDA availability
- Benchmarks GPU performance
- Shows recommendations

**When to use:**
- ✅ Verify GPU is working
- ✅ Check GPU performance
- ✅ Get recommended settings

### [4] List Models

**What it does:**
- Shows all models
- Shows sizes and details
- Categorizes by type

**When to use:**
- ✅ Check what models you have
- ✅ Verify downloaded models
- ✅ See fine-tuned models

### [5] Move Models from Cache

**What it does:**
- Finds models in HuggingFace cache
- Moves to `models/base_models/`
- Organizes models

**When to use:**
- ✅ Downloaded model but can't find it
- ✅ Model in cache but system can't see it
- ✅ Want to organize models

### [6] Download Model

**What it does:**
- Downloads model from HuggingFace
- Choose which model to download
- Tests model automatically

**When to use:**
- ✅ Don't have model yet
- ✅ Want new model
- ✅ Old model corrupted

### [7] Create Sample Dataset

**What it does:**
- Creates sample dataset for testing
- Generates images and labels
- Saves to `datasets/sample_lao/`

**When to use:**
- ✅ Want to test system
- ✅ Don't have real dataset yet
- ✅ Learn dataset structure

### [8] Fine-tune Model

**What it does:**
- Fine-tunes model with your dataset
- Choose Basic or GPU Optimized mode
- Saves LoRA adapter

**When to use:**
- ✅ Have dataset ready
- ✅ Want to fine-tune model
- ✅ Improve model performance

**Modes:**
1. **Basic Training** - Simple, good for beginners
2. **GPU Optimized** - Fast, uses AMP and optimizations

### [9] Install Dependencies

**What it does:**
- Creates virtual environment
- Installs all packages
- Updates pip

**When to use:**
- ✅ First time setup
- ✅ Module errors
- ✅ Need to reinstall

---

## 🎯 First Time Setup

### Step 1: Install Dependencies

```
RUN.bat → [9]
```

Wait ~5-10 minutes

### Step 2: Check System

```
RUN.bat → [2]
```

Should see:
- ✅ Python 3.10+
- ✅ CUDA available
- ✅ GPU: RTX 4090 D (24 GB)

### Step 3: Get Model

```
RUN.bat → [5] Move from cache
```

Or

```
RUN.bat → [6] Download new
```

### Step 4: Create Dataset

```
RUN.bat → [7]
Number of samples: 100
```

### Step 5: Start App

```
RUN.bat → [1]
```

Open browser: http://127.0.0.1:7860

---

## 🎮 Using the Web UI

### Testing Tab:

1. **Choose Model:**
   - ⭕ Base Model (original)
   - ⭕ Fine-tuned Model (trained)

2. **Upload Image:**
   - Click "Select Image File"
   - Choose image
   - See preview

3. **Test:**
   - Click "🔍 Run OCR"
   - See results

### Results:

- **Predicted Text** - OCR output
- **Confidence** - Model confidence (0-1)
- **Inference Time** - Processing time (ms)
- **CER/WER** - Error rates (if ground truth provided)

---

## 💡 Tips

### Common Tasks:

**Start App:**
```
RUN.bat → [1]
```

**Check Everything:**
```
RUN.bat → [2] → [3] → [4]
```

**Fine-tune:**
```
RUN.bat → [8]
```

### Recommended Settings:

**RTX 4090 (24 GB):**
- Mode: [2] GPU Optimized
- Batch size: 16
- Epochs: 5

**RTX 3060 (12 GB):**
- Mode: [1] Basic
- Batch size: 4
- Epochs: 3

---

## 🆘 Troubleshooting

### No Model?
```
RUN.bat → [5] or [6]
```

### GPU Not Working?
```
RUN.bat → [3]
```

### Module Not Found?
```
RUN.bat → [9]
```

### Upload Error?
- Restart app (Ctrl+C then run again)
- Clear browser cache
- Try different browser

---

## ✅ Summary

**One File:** `RUN.bat`

**Does Everything:**
- ✅ Start app
- ✅ Check system
- ✅ Manage models
- ✅ Fine-tune
- ✅ Test

**Start Using:**
```
RUN.bat
```

---

**Made with ❤️ for Lao OCR**

**Version:** 2.0.0  
**Last Updated:** 2025-10-04  
**Status:** ✅ Ready to Use
