# 🐛 Bug Tracker - OCR Fine-tuning System

## 📋 Overview

ระบบติดตามและแก้ไขบัคสำหรับ OCR Fine-tuning System

---

## ✅ Fixed Bugs

### **Bug #1: DataCollator Incompatibility**
- **Status:** ✅ FIXED
- **Severity:** High
- **Date Found:** 2025-10-04
- **Date Fixed:** 2025-10-04

**Description:**
```
DataCollatorForSeq2Seq ไม่รองรับ vision data
pixel_values มี dimension ที่ไม่เท่ากัน
```

**Solution:**
```python
# Created custom VisionLanguageCollator
class SimpleVisionCollator:
    def __call__(self, batch):
        # Handle variable image dimensions
        # Keep pixel_values as list
        # Pad text sequences only
```

**Files Changed:**
- `app_fixed.py` (lines 493-517)

---

### **Bug #2: Windows Multiprocessing**
- **Status:** ✅ FIXED
- **Severity:** High
- **Date Found:** 2025-10-04
- **Date Fixed:** 2025-10-04

**Description:**
```
DataLoader workers crash on Windows
RuntimeError: DataLoader worker killed
```

**Solution:**
```python
# Set num_workers=0 for Windows
dataloader_num_workers=0
```

**Files Changed:**
- `app_fixed.py` (line 552)

---

### **Bug #3: torch_dtype Deprecation**
- **Status:** ✅ FIXED
- **Severity:** Low
- **Date Found:** 2025-10-04
- **Date Fixed:** 2025-10-04

**Description:**
```
FutureWarning: torch_dtype parameter deprecated
```

**Solution:**
```python
# Use dtype instead of torch_dtype
model = Qwen2VLForConditionalGeneration.from_pretrained(
    model_path,
    dtype=torch.float16,  # Changed from torch_dtype
)
```

**Files Changed:**
- `app_fixed.py` (line 469)
- `app_optimized.py` (line 469)

---

### **Bug #4: Missing JPEG Support**
- **Status:** ✅ FIXED
- **Severity:** Medium
- **Date Found:** 2025-10-05
- **Date Fixed:** 2025-10-05

**Description:**
```
Dataset manager ไม่รองรับ .jpeg และ case-insensitive
```

**Solution:**
```python
# Added all format variations
image_files = (
    list(images_dir.glob('*.png')) + 
    list(images_dir.glob('*.jpg')) + 
    list(images_dir.glob('*.jpeg')) +
    list(images_dir.glob('*.PNG')) +
    list(images_dir.glob('*.JPG')) +
    list(images_dir.glob('*.JPEG'))
)
```

**Files Changed:**
- `src/dataset_manager.py` (lines 121-142)

---

## ⚠️ Known Issues (Not Bugs)

### **Issue #1: Gradio Upload Warning**
- **Status:** ⚠️ KNOWN ISSUE
- **Severity:** Low (Cosmetic)
- **Impact:** None

**Description:**
```
Console warning:
stream.ts:223 Response {type: 'basic', url: 'http://127.0.0.1:7860/gradio_api/upload_progress?upload_id=undefined', redirected: false, status: 404, ok: false}
```

**Explanation:**
- This is a Gradio library bug
- Does NOT affect functionality
- Images upload successfully
- OCR works correctly
- **Can be safely ignored**

**Action:** None required (Gradio team issue)

---

### **Issue #2: Batch Size = 1 Requirement**
- **Status:** ⚠️ BY DESIGN
- **Severity:** N/A
- **Impact:** None

**Description:**
```
Qwen2-VL requires per_device_batch_size=1
Cannot use larger batch sizes
```

**Explanation:**
- Qwen2-VL has variable image dimensions
- Cannot batch images of different sizes
- Use gradient_accumulation to compensate
- **This is expected behavior**

**Workaround:**
```python
per_device_batch_size=1
gradient_accumulation_steps=24  # Effective batch size = 24
```

---

## 🔍 Active Bugs

**No active bugs!** ✅

---

## ✅ Recently Fixed

### **Bug #5: FP16 Gradient Unscaling Error**
- **Status:** ✅ FIXED
- **Severity:** High
- **Date Found:** 2025-10-05 12:00
- **Date Fixed:** 2025-10-05 12:01

**Description:**
```
ValueError: Attempting to unscale FP16 gradients.
Training crashes at step 0
```

**Root Cause:**
- FP16 + gradient checkpointing conflict
- GradScaler incompatibility

**Solution:**
```python
# Changed from FP16 to BF16
bf16=True  # instead of fp16=True
gradient_checkpointing_kwargs={"use_reentrant": False}
```

**Files Changed:**
- `app_fixed.py` (lines 550, 558)
- `app_optimized.py` (lines 610, 619)

**Documentation:** See `BUG_FIX_FP16_GRADIENT.md`

---

### **Bug #6: Low GPU Utilization (Original Version)**
- **Status:** ✅ FIXED
- **Severity:** Medium
- **Date Found:** 2025-10-05
- **Date Fixed:** 2025-10-05

**Description:**
```
Original version: GPU utilization 75-85%
GPU has idle time waiting for data
```

**Solution:**
Fixed in `app_optimized.py` with parallel data loading

---

## 🐛 Bug Report Template

```markdown
### **Bug #X: [Title]**
- **Status:** 🆕 NEW / 🔄 IN PROGRESS / ✅ FIXED / ⚠️ KNOWN ISSUE
- **Severity:** Low / Medium / High / Critical
- **Date Found:** YYYY-MM-DD
- **Date Fixed:** YYYY-MM-DD (if fixed)
- **Reporter:** [Name]
- **Assigned To:** [Name]

**Description:**
[Detailed description of the bug]

**Steps to Reproduce:**
1. Step 1
2. Step 2
3. Step 3

**Expected Behavior:**
[What should happen]

**Actual Behavior:**
[What actually happens]

**Error Message:**
```
[Error message if any]
```

**Environment:**
- OS: Windows 11
- Python: 3.13.5
- PyTorch: 2.1.0
- CUDA: 11.8
- GPU: RTX 4090 D

**Solution:**
[How to fix]

**Files Changed:**
- file1.py (lines X-Y)
- file2.py (lines A-B)

**Testing:**
- [ ] Unit test added
- [ ] Integration test passed
- [ ] Regression test passed
```

---

## 📊 Bug Statistics

### **By Severity**
- Critical: 0
- High: 0 (3 fixed)
- Medium: 0 (3 fixed)
- Low: 0 (1 fixed)

### **By Status**
- New: 0
- In Progress: 0
- Fixed: 6
- Known Issues: 2

### **By Component**
- Dataset: 1 fixed
- Training: 4 fixed
- Model: 1 fixed
- UI: 0
- Optimization: 1 fixed

---

## 🔧 Common Fixes

### **Fix 1: Out of Memory**

**Symptoms:**
```
RuntimeError: CUDA out of memory
```

**Solution:**
```python
# Option 1: Increase gradient accumulation
gradient_accumulation_steps = 32

# Option 2: Disable image caching
cache_images = False

# Option 3: Reduce sequence length
max_seq_length = 256  # from 512
```

---

### **Fix 2: Workers Crash**

**Symptoms:**
```
RuntimeError: DataLoader worker (pid XXXX) is killed
```

**Solution:**
```python
# Disable workers on Windows
num_workers = 0
dataloader_pin_memory = False
```

---

### **Fix 3: Model Not Found**

**Symptoms:**
```
FileNotFoundError: Model not found at ./models/...
```

**Solution:**
```batch
# Download model
python utils\download_and_setup_model.py

# Or check path
dir models\base_models
```

---

### **Fix 4: Import Errors**

**Symptoms:**
```
ModuleNotFoundError: No module named 'src'
```

**Solution:**
```python
# Add to sys.path
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
```

---

### **Fix 5: Training Stuck**

**Symptoms:**
```
Training stuck at 0%
No progress for 5+ minutes
```

**Solution:**
```python
# Check data loading
num_workers = 0  # Disable workers
# Check logs for errors
# Restart training
```

---

### **Fix 6: Low GPU Utilization**

**Symptoms:**
```
GPU utilization < 80%
Slow training speed
```

**Solution:**
```python
# Use optimized version
start_optimized.bat

# Or increase workers
num_workers = 4
dataloader_prefetch_factor = 2

# Enable optimizations
torch.backends.cudnn.benchmark = True
```

---

### **Fix 7: Slow Inference**

**Symptoms:**
```
Inference takes > 1 second per image
```

**Solution:**
```python
# Ensure eval mode
model.eval()

# Clear cache
torch.cuda.empty_cache()

# Use FP16
model = model.half()

# Batch inference if possible
```

---

### **Fix 8: Corrupted Checkpoint**

**Symptoms:**
```
RuntimeError: Error loading checkpoint
```

**Solution:**
```python
# Delete corrupted checkpoint
# Restart from previous checkpoint
# Or restart training from scratch
```

---

## 🧪 Testing Procedures

### **Before Reporting Bug**

1. **Reproduce:** Can you reproduce it consistently?
2. **Isolate:** Is it specific to your setup?
3. **Check Logs:** What do the logs say?
4. **Search:** Has this been reported before?

### **When Reporting Bug**

1. **Clear Title:** Describe the issue briefly
2. **Steps:** How to reproduce
3. **Expected vs Actual:** What should vs does happen
4. **Environment:** OS, Python, GPU, etc.
5. **Logs:** Include relevant error messages
6. **Screenshots:** If UI issue

### **After Fix**

1. **Test:** Verify fix works
2. **Document:** Update this file
3. **Regression:** Ensure no new bugs
4. **Close:** Mark as fixed

---

## 📞 Bug Reporting

### **How to Report**

1. **Check existing bugs** in this file
2. **Gather information** (logs, screenshots)
3. **Create issue** using template above
4. **Add to this file** under "Active Bugs"

### **Priority Levels**

- **Critical:** System unusable, data loss
- **High:** Major feature broken
- **Medium:** Feature partially broken
- **Low:** Minor issue, workaround exists

### **Response Time**

- Critical: Immediate
- High: 24 hours
- Medium: 1 week
- Low: Best effort

---

## 📚 Resources

### **Debugging Tools**

```batch
# Check system
python utils\check_system_status.py

# Test GPU
python utils\test_gpu_simple.py

# Monitor GPU
nvidia-smi -l 1

# Check logs
type logs\app.log

# Run all tests
python run_all_tests.py
```

### **Useful Commands**

```batch
# Clear GPU memory
python -c "import torch; torch.cuda.empty_cache()"

# Check CUDA
python -c "import torch; print(torch.cuda.is_available())"

# Check versions
python -c "import torch; print(torch.__version__)"
python -c "import transformers; print(transformers.__version__)"
```

---

## 🎯 Prevention

### **Best Practices**

1. **Test Before Deploy:** Run `python run_all_tests.py`
2. **Monitor Resources:** Watch GPU/RAM usage
3. **Check Logs:** Review logs regularly
4. **Backup:** Save checkpoints frequently
5. **Document:** Update docs when changing code

### **Code Review Checklist**

- [ ] No hardcoded paths
- [ ] Error handling added
- [ ] Logging added
- [ ] Tests updated
- [ ] Documentation updated
- [ ] No memory leaks
- [ ] GPU optimized

---

**Last Updated:** 2025-10-05 12:01  
**Total Bugs Fixed:** 6  
**Active Bugs:** 0  
**Known Issues:** 2
