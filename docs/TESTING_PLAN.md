# 🧪 แผนการทดสอบระบบ OCR Fine-tuning

## 📋 Overview

แผนการทดสอบครบวงจรสำหรับระบบ OCR Fine-tuning พร้อมแก้บัคที่อาจพบ

---

## 🎯 Phase 1: ทดสอบพื้นฐาน (Basic Testing)

### **Test 1.1: ระบบพื้นฐาน**

```batch
# ทดสอบ Python และ dependencies
python --version
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}')"
python -c "import gradio; print(f'Gradio: {gradio.__version__}')"
```

**Expected:**
- ✅ Python 3.10+
- ✅ PyTorch 2.0+
- ✅ CUDA available
- ✅ Gradio 4.0+

**Bugs to Watch:**
- ❌ CUDA not available → ติดตั้ง CUDA toolkit
- ❌ Import errors → ติดตั้ง dependencies

---

### **Test 1.2: GPU และ CUDA**

```batch
# ทดสอบ GPU
python utils\test_gpu_simple.py
nvidia-smi
```

**Expected:**
- ✅ RTX 4090 detected
- ✅ 24GB VRAM available
- ✅ CUDA 11.8+
- ✅ Driver version compatible

**Bugs to Watch:**
- ❌ GPU not detected → ตรวจสอบ driver
- ❌ CUDA version mismatch → อัพเดท CUDA
- ❌ Out of memory → ปิดโปรแกรมอื่น

---

### **Test 1.3: System Requirements**

```batch
# ทดสอบระบบ
python utils\check_system_status.py
```

**Expected:**
- ✅ 64GB RAM available
- ✅ 100GB+ disk space
- ✅ All checks pass

**Bugs to Watch:**
- ❌ Low RAM → ปิดโปรแกรมอื่น
- ❌ Low disk space → ลบไฟล์ไม่จำเป็น

---

## 🎯 Phase 2: ทดสอบ Optimizations

### **Test 2.1: Image Format Support**

```batch
# ทดสอบ JPEG/JPG/PNG support
python test_optimizations.py
```

**Test Cases:**
1. ✅ PNG files (.png, .PNG)
2. ✅ JPG files (.jpg, .JPG)
3. ✅ JPEG files (.jpeg, .JPEG)
4. ✅ Mixed formats in same dataset
5. ✅ Case-insensitive detection

**Expected:**
- ✅ All 6 test images detected
- ✅ All formats loaded correctly
- ✅ No errors

**Bugs to Watch:**
- ❌ Some formats not detected → ตรวจสอบ glob patterns
- ❌ Case sensitivity issues → ใช้ case-insensitive matching
- ❌ Corrupted images → ตรวจสอบไฟล์

**Fix:**
```python
# src/dataset_manager.py
# Already fixed in lines 121-142
image_files = (
    list(images_dir.glob('*.png')) + 
    list(images_dir.glob('*.jpg')) + 
    list(images_dir.glob('*.jpeg')) +
    list(images_dir.glob('*.PNG')) +
    list(images_dir.glob('*.JPG')) +
    list(images_dir.glob('*.JPEG'))
)
```

---

### **Test 2.2: GPU Performance**

```batch
# ทดสอบ GPU optimizations
python test_optimizations.py
```

**Test Cases:**
1. ✅ TF32 enabled
2. ✅ CUDNN benchmark enabled
3. ✅ Matrix operations speed
4. ✅ Memory allocation

**Expected:**
- ✅ TF32 working
- ✅ CUDNN benchmark working
- ✅ >1000 ops/sec
- ✅ Memory stable

**Bugs to Watch:**
- ❌ TF32 not available → GPU not supported
- ❌ Slow operations → CUDA not optimized
- ❌ Memory leaks → ตรวจสอบ cleanup

---

### **Test 2.3: DataLoader Workers**

```batch
# ทดสอบ parallel loading
python test_optimizations.py
```

**Test Cases:**
1. ✅ 0 workers (baseline)
2. ✅ 2 workers
3. ✅ 4 workers
4. ✅ Speed comparison

**Expected:**
- ✅ 0 workers: ~45 images/sec
- ✅ 2 workers: ~90 images/sec (2x)
- ✅ 4 workers: ~150 images/sec (3x)

**Bugs to Watch:**
- ❌ Workers crash on Windows → Set num_workers=0
- ❌ No speed improvement → CPU bottleneck
- ❌ Memory errors → Reduce workers

**Fix:**
```python
# If workers cause issues
dataloader_num_workers=0  # Disable workers
```

---

### **Test 2.4: torch.compile**

```batch
# ทดสอบ torch.compile
python test_optimizations.py
```

**Test Cases:**
1. ✅ PyTorch version check
2. ✅ Compilation test
3. ✅ Inference test

**Expected:**
- ✅ PyTorch 2.0+
- ✅ Compilation succeeds
- ✅ Inference works

**Bugs to Watch:**
- ❌ PyTorch < 2.0 → อัพเดท PyTorch
- ❌ Compilation fails → Disable compile
- ❌ Slower than expected → GPU issue

**Fix:**
```python
# If compile not available
use_compile = False  # Disable in UI
```

---

## 🎯 Phase 3: ทดสอบ Dataset

### **Test 3.1: Dataset Import**

**Test Cases:**

#### **A. Flat Structure**
```
test_dataset/
├── img_001.jpg
├── img_001.txt
├── img_002.png
├── img_002.txt
```

**Steps:**
1. สร้าง test dataset
2. Import ใน UI
3. ตรวจสอบ statistics

**Expected:**
- ✅ All images detected
- ✅ All labels matched
- ✅ Preview shows correctly

#### **B. Folder Structure**
```
test_dataset/
├── images/
│   ├── img_001.jpg
│   └── img_002.png
└── labels/
    ├── img_001.txt
    └── img_002.txt
```

**Expected:**
- ✅ Both folders detected
- ✅ Pairs matched correctly

**Bugs to Watch:**
- ❌ Missing labels → ตรวจสอบชื่อไฟล์
- ❌ Empty labels → ตรวจสอบ encoding
- ❌ Wrong encoding → ใช้ UTF-8

**Fix:**
```python
# Ensure UTF-8 encoding
with open(label_path, 'r', encoding='utf-8') as f:
    text = f.read().strip()
```

---

### **Test 3.2: Language Detection**

**Test Cases:**
1. ✅ Lao text: "ສະບາຍດີ"
2. ✅ Thai text: "สวัสดี"
3. ✅ English text: "Hello"
4. ✅ Mixed text

**Expected:**
- ✅ Correct language detected
- ✅ Statistics show distribution

**Bugs to Watch:**
- ❌ Wrong language → ตรวจสอบ Unicode ranges
- ❌ Unknown language → เพิ่ม range

---

### **Test 3.3: Dataset Split**

**Test Cases:**
1. ✅ 80/10/10 split
2. ✅ 70/15/15 split
3. ✅ Custom split

**Expected:**
- ✅ Correct number of samples
- ✅ No overlap between sets
- ✅ Random but reproducible

**Bugs to Watch:**
- ❌ Wrong split → ตรวจสอบ calculation
- ❌ Overlap → ตรวจสอบ random seed

---

## 🎯 Phase 4: ทดสอบ Training

### **Test 4.1: Model Loading**

```batch
# ทดสอบ model loading
start_optimized.bat
```

**Test Cases:**
1. ✅ Model path exists
2. ✅ Model loads successfully
3. ✅ Processor loads
4. ✅ GPU memory allocated

**Expected:**
- ✅ Model loaded in 30-60 seconds
- ✅ 8-10GB VRAM used
- ✅ No errors

**Bugs to Watch:**
- ❌ Model not found → ดาวน์โหลด model
- ❌ Out of memory → ปิดโปรแกรมอื่น
- ❌ Loading timeout → ตรวจสอบ disk

**Fix:**
```python
# If model not found
python utils\download_and_setup_model.py
```

---

### **Test 4.2: Training Start**

**Test Cases:**
1. ✅ Dataset imported
2. ✅ Config saved
3. ✅ Training starts
4. ✅ No immediate errors

**Expected:**
- ✅ Training starts in 2-3 minutes
- ✅ First log appears
- ✅ GPU utilization increases

**Bugs to Watch:**
- ❌ Dataset not imported → Import first
- ❌ Config not saved → Save config
- ❌ Immediate crash → ตรวจสอบ logs

---

### **Test 4.3: Training Progress**

**Monitor:**
1. ✅ Samples/second
2. ✅ GPU utilization
3. ✅ GPU memory
4. ✅ Loss decreasing

**Expected (Optimized):**
- ✅ 180-250 samples/sec
- ✅ 90-98% GPU utilization
- ✅ 18-22GB VRAM
- ✅ Loss decreases over time

**Expected (Original):**
- ✅ 100-120 samples/sec
- ✅ 75-85% GPU utilization
- ✅ 18-20GB VRAM
- ✅ Loss decreases over time

**Bugs to Watch:**
- ❌ Low GPU util (<70%) → เพิ่ม workers
- ❌ Out of memory → ลด batch size
- ❌ Loss not decreasing → ตรวจสอบ learning rate
- ❌ Training stuck → ตรวจสอบ data loading

**Fix:**
```python
# If out of memory
gradient_accumulation_steps = 24  # Increase
per_device_batch_size = 1  # Already minimum

# If low GPU utilization
num_workers = 4  # Increase to 6-8
```

---

### **Test 4.4: Checkpointing**

**Test Cases:**
1. ✅ Checkpoints saved
2. ✅ Can resume training
3. ✅ Best model saved

**Expected:**
- ✅ Checkpoint every 1000 steps
- ✅ Files in output directory
- ✅ Can load checkpoint

**Bugs to Watch:**
- ❌ No checkpoints → ตรวจสอบ save_steps
- ❌ Can't resume → ตรวจสอบ path
- ❌ Corrupted checkpoint → Disk issue

---

## 🎯 Phase 5: ทดสอบ Inference

### **Test 5.1: OCR Testing**

**Test Cases:**

#### **A. Lao Text**
```
Image: Lao text image
Expected: Correct Lao text output
```

#### **B. Thai Text**
```
Image: Thai text image
Expected: Correct Thai text output
```

#### **C. English Text**
```
Image: English text image
Expected: Correct English text output
```

#### **D. Mixed Text**
```
Image: Mixed language image
Expected: All text detected
```

**Expected:**
- ✅ Text extracted correctly
- ✅ Reasonable accuracy
- ✅ Fast inference (30-50ms)

**Bugs to Watch:**
- ❌ Wrong text → Model needs training
- ❌ Empty output → ตรวจสอบ prompt
- ❌ Slow inference → GPU not used

---

### **Test 5.2: Fine-tuned Model**

**Test Cases:**
1. ✅ Load fine-tuned model
2. ✅ Better accuracy than base
3. ✅ Lao text improved

**Expected:**
- ✅ Model loads successfully
- ✅ Accuracy improved
- ✅ Lao text much better

**Bugs to Watch:**
- ❌ Model not found → ตรวจสอบ path
- ❌ No improvement → Training issue
- ❌ Worse than base → Overfitting

---

## 🎯 Phase 6: ทดสอบ UI

### **Test 6.1: Gradio Interface**

**Test Cases:**
1. ✅ All tabs load
2. ✅ All buttons work
3. ✅ No JavaScript errors
4. ✅ Responsive design

**Expected:**
- ✅ UI loads in 2-3 seconds
- ✅ All features accessible
- ✅ No console errors (except known Gradio warning)

**Known Issues:**
- ⚠️ **Gradio upload warning (404)** - ปกติ ไม่ต้องแก้
  ```
  stream.ts:223 Response {type: 'basic', url: 'http://127.0.0.1:7860/gradio_api/upload_progress?upload_id=undefined', redirected: false, status: 404, ok: false}
  ```
  **This is NOT an error!** Images upload successfully.

**Bugs to Watch:**
- ❌ Tabs don't load → ตรวจสอบ Gradio version
- ❌ Buttons don't work → ตรวจสอบ event handlers
- ❌ Real errors → ตรวจสอบ console

---

### **Test 6.2: Dataset Tab**

**Test Cases:**
1. ✅ Browse folder works
2. ✅ Import works
3. ✅ Preview shows images
4. ✅ Statistics correct

**Bugs to Watch:**
- ❌ Can't browse → Permission issue
- ❌ Import fails → Path issue
- ❌ No preview → Image loading issue

---

### **Test 6.3: Model Tab**

**Test Cases:**
1. ✅ All sliders work
2. ✅ Config saves
3. ✅ Preview updates

**Bugs to Watch:**
- ❌ Sliders stuck → UI issue
- ❌ Config not saved → State issue

---

### **Test 6.4: Training Tab**

**Test Cases:**
1. ✅ Start button works
2. ✅ Status updates
3. ✅ Log updates
4. ✅ Progress shows

**Bugs to Watch:**
- ❌ Button doesn't work → Check validation
- ❌ No updates → Threading issue
- ❌ Stuck at 0% → Training not starting

---

### **Test 6.5: Testing Tab**

**Test Cases:**
1. ✅ Upload image works
2. ✅ OCR runs
3. ✅ Results show
4. ✅ Can test multiple images

**Bugs to Watch:**
- ❌ Upload fails → File size issue
- ❌ OCR fails → Model issue
- ❌ No results → Processing issue

---

## 🎯 Phase 7: ทดสอบ Performance

### **Test 7.1: Speed Benchmark**

**Test Cases:**
1. ✅ Original version speed
2. ✅ Optimized version speed
3. ✅ Compare results

**Expected:**
```
Original:  100-120 samples/sec
Optimized: 180-250 samples/sec
Speedup:   2.0-2.5x
```

**Bugs to Watch:**
- ❌ No speedup → Optimizations not working
- ❌ Slower → Configuration issue

---

### **Test 7.2: Memory Usage**

**Test Cases:**
1. ✅ VRAM usage stable
2. ✅ RAM usage reasonable
3. ✅ No memory leaks

**Expected:**
- ✅ VRAM: 18-22GB (stable)
- ✅ RAM: 20-30GB
- ✅ No growth over time

**Bugs to Watch:**
- ❌ VRAM increasing → Memory leak
- ❌ Out of memory → Reduce batch/cache
- ❌ RAM full → Disable caching

---

### **Test 7.3: GPU Utilization**

**Monitor:**
```batch
nvidia-smi -l 1
```

**Expected:**
- ✅ Original: 75-85%
- ✅ Optimized: 90-98%

**Bugs to Watch:**
- ❌ Low utilization → Increase workers
- ❌ Fluctuating → Data loading issue
- ❌ 100% but slow → CPU bottleneck

---

## 🎯 Phase 8: ทดสอบ Edge Cases

### **Test 8.1: Empty Dataset**

**Test Case:**
```
Empty folder
```

**Expected:**
- ✅ Error message shown
- ✅ No crash

---

### **Test 8.2: Corrupted Images**

**Test Case:**
```
Invalid image files
```

**Expected:**
- ✅ Skip corrupted files
- ✅ Warning shown
- ✅ Continue with valid files

---

### **Test 8.3: Missing Labels**

**Test Case:**
```
Images without labels
```

**Expected:**
- ✅ Warning for each missing label
- ✅ Skip those images
- ✅ Continue with paired files

---

### **Test 8.4: Large Images**

**Test Case:**
```
Very large images (>10MB)
```

**Expected:**
- ✅ Load successfully
- ✅ Resize if needed
- ✅ No memory issues

**Bugs to Watch:**
- ❌ Out of memory → Resize images
- ❌ Slow loading → Optimize loading

---

### **Test 8.5: Special Characters**

**Test Case:**
```
Filenames with special chars
Labels with special chars
```

**Expected:**
- ✅ Handle correctly
- ✅ UTF-8 encoding works

---

## 🎯 Phase 9: ทดสอบ Stability

### **Test 9.1: Long Training**

**Test Case:**
```
Train for 3+ epochs
Monitor for issues
```

**Expected:**
- ✅ No crashes
- ✅ Memory stable
- ✅ Checkpoints saved

**Bugs to Watch:**
- ❌ Crash after X hours → Memory leak
- ❌ Slow down over time → Cleanup issue

---

### **Test 9.2: Multiple Runs**

**Test Case:**
```
Run training 3 times
Check consistency
```

**Expected:**
- ✅ All runs complete
- ✅ Similar results
- ✅ No degradation

---

### **Test 9.3: Restart After Crash**

**Test Case:**
```
Simulate crash
Restart training
```

**Expected:**
- ✅ Can resume from checkpoint
- ✅ No data loss

---

## 🐛 Bug Tracking

### **Known Bugs**

| Bug | Severity | Status | Fix |
|-----|----------|--------|-----|
| Gradio upload warning | Low | Known | Ignore (Gradio bug) |
| Windows workers crash | Medium | Fixed | num_workers=0 |
| torch_dtype warning | Low | Fixed | Use dtype parameter |

### **Potential Bugs**

| Bug | Likelihood | Impact | Prevention |
|-----|------------|--------|------------|
| Out of memory | Medium | High | Monitor VRAM |
| Data loading slow | Low | Medium | Use workers |
| Training stuck | Low | High | Monitor progress |
| Checkpoint corrupt | Low | High | Verify saves |

---

## 📊 Test Results Template

```markdown
## Test Run: [Date/Time]

### Configuration
- Version: Original / Optimized
- Dataset: [size]
- Workers: [number]
- Compile: Yes / No
- Cache: Yes / No

### Results
- ✅ / ❌ All tests passed
- Speed: [samples/sec]
- GPU Util: [%]
- Memory: [GB]
- Issues: [list]

### Performance
- Training time: [minutes]
- Final loss: [value]
- Accuracy: [%]

### Bugs Found
1. [Bug description]
   - Severity: Low / Medium / High
   - Fix: [solution]
```

---

## 🔧 Quick Fixes

### **Fix 1: Out of Memory**
```python
# Reduce memory usage
gradient_accumulation_steps = 32  # Increase
cache_images = False  # Disable
```

### **Fix 2: Low GPU Utilization**
```python
# Increase parallelism
num_workers = 6  # Increase
dataloader_prefetch_factor = 4  # Increase
```

### **Fix 3: Training Stuck**
```python
# Check data loading
num_workers = 0  # Disable workers
# Check logs for errors
```

### **Fix 4: Workers Crash**
```python
# Windows compatibility
num_workers = 0  # Disable
dataloader_pin_memory = False  # Disable
```

### **Fix 5: Slow Inference**
```python
# Optimize inference
model.eval()  # Ensure eval mode
torch.cuda.empty_cache()  # Clear cache
```

---

## 📞 Testing Checklist

### **Before Testing**
- [ ] System requirements met
- [ ] GPU working
- [ ] Model downloaded
- [ ] Dataset prepared

### **During Testing**
- [ ] Monitor GPU utilization
- [ ] Monitor memory usage
- [ ] Check logs for errors
- [ ] Record performance metrics

### **After Testing**
- [ ] Document results
- [ ] Report bugs
- [ ] Suggest improvements
- [ ] Update documentation

---

## 🎯 Success Criteria

### **Minimum Requirements**
- ✅ All basic tests pass
- ✅ Training completes
- ✅ Inference works
- ✅ No critical bugs

### **Optimal Performance**
- ✅ 180+ samples/sec (optimized)
- ✅ 90%+ GPU utilization
- ✅ Stable memory usage
- ✅ No crashes

---

**พร้อมทดสอบแล้ว! 🚀**

```batch
# เริ่มทดสอบ
python test_optimizations.py
start_optimized.bat
```
