# 🗑️ Files to Delete - ไฟล์ที่จะลบ

## ⚠️ คำเตือน

การรัน `DELETE_OLD_FILES.bat` จะลบและย้ายไฟล์ดังนี้:

---

## ❌ ไฟล์ที่จะลบ (DELETE)

### **Batch Files (6 files)**
- ❌ `RUN.bat` - เก่า ซับซ้อน
- ❌ `RUN_FIXED.bat` - เวอร์ชันเก่า
- ❌ `start_training_ui.bat` - Deprecated
- ❌ `start_optimized.bat` - UI เก่า
- ❌ `start_stable.bat` - ซ้ำกับ start.bat
- ❌ `cleanup_docs.bat` - ไม่จำเป็น

### **Python Apps (3 files)**
- ❌ `app.py` - เวอร์ชันแรก (เก่ามาก)
- ❌ `app_fixed.py` - เวอร์ชันเก่า
- ❌ `app_optimized.py` - เวอร์ชันเก่า

### **Markdown Files (60+ files) - ลบทันที!**
- ❌ ทุกไฟล์ .md ที่ไม่จำเป็น (ดูรายการด้านล่าง)

---

## 📦 ไฟล์ที่จะย้าย (MOVE to archive/)

### **Old Scripts (40+ files) → archive/old_scripts/**

**หมายเหตุ:** Markdown files จะถูก**ลบทันที** ไม่ได้ย้ายไป archive

#### **Download Scripts:**
- `auto_setup_models.py`
- `download_and_setup_model.py`
- `download_model.py`
- `download_model_safe.py`
- `download_no_auth.py`
- `download_qwen25_vl_2b.py`
- `download_qwen2_2b.py`
- `download_qwen2_7b.py`
- `download_qwen_alternative.py`
- `download_qwen_direct.py`
- `download_with_token.py`
- `force_clean_download.py`
- `git_clone_with_token.py`
- `simple_download.py`
- `solve_model_download.py`

#### **Fix Scripts:**
- `fix_download.py`
- `fix_flashattention.py`
- `fix_huggingface_auth.py`
- `fix_qwen_ocr.py`

#### **Test Scripts:**
- `test_app.py`
- `test_dataset_quick.py`
- `test_lao_support.py`
- `test_model.py`
- `test_ocr_fixed.py`
- `test_ocr_inference.py`
- `test_ocr_simple.py`
- `test_qwen_ocr.py`
- `test_system.py`
- `test_training_script.py`
- `test_with_sample_dataset.py`

#### **Other Scripts:**
- `compare_qwen_versions.py`
- `create_sample_dataset.py`
- `create_test_image.py`
- `demo_mode.py`
- `list_models.py`
- `merge_and_optimize.py`
- `model_verification.py`
- `move_cached_models.py`
- `paddle_ocr_demo.py`
- `qwen_ocr_working.py`
- `setup_models.py`
- `simple_qwen_test.py`
- `train_lao_ocr.ipynb`
- `train_lao_ocr_simple.py`
- `verify_model.py`

#### **Test Images:**
- `test_english.png`
- `test_image.png`
- `test_mixed.png`
- `test_numbers.png`
- `test_simple.png`
- `test_thai.png`

---

### **Old Documentation (60+ files) → archive/old_docs/**

#### **Setup & Installation:**
- `DEPLOYMENT_COMPLETE.md`
- `DOWNLOAD_FIX_STATUS.md`
- `DOWNLOAD_GUIDE.md`
- `DOWNLOAD_PROGRESS.md`
- `FINAL_SETUP_SUMMARY.md`
- `INSTALLATION_COMPLETE.md`
- `QWEN_DOWNLOAD_STATUS.md`
- `SETUP_COMPLETE.md`

#### **Status & Progress:**
- `CURRENT_STATUS.md`
- `CURRENT_TESTING_STATUS.md`
- `DEVELOPMENT_PROGRESS.md`
- `IMPLEMENTATION_STATUS.md`
- `STATUS.md`

#### **Guides & How-To:**
- `DATASET_HELP.md`
- `FINETUNING_EXPLAINED.md`
- `GPU_OPTIMIZATION_GUIDE.md`
- `HOW_TO_FINETUNE.md`
- `HOW_TO_RUN.md`
- `HOW_TO_USE.md`
- `HUGGINGFACE_TOKEN_GUIDE.md`
- `LAO_OCR_COMPLETE_GUIDE.md`
- `QUICK_START.md`
- `QUICK_START_TRAINING.md`
- `START_HERE.md`
- `TESTING_GUIDE.md`
- `TESTING_GUIDE_SUMMARY.md`
- `TRAINING_FIXED_GUIDE.md`
- `TROUBLESHOOTING.md`
- `UI_GUIDE.md`
- `UI_IMPROVEMENTS.md`

#### **Model Documentation:**
- `MODEL_CAPABILITIES_AND_OPTIMIZATION.md`
- `MODEL_COMPARISON_GUIDE.md`
- `MODEL_CUSTOMIZATION_METHODS.md`
- `MODEL_MANAGEMENT.md`
- `MODEL_MISSING_FIX.md`
- `MODEL_STATUS_FIX.md`
- `MULTI_MODEL_SUPPORT.md`
- `QWEN3_GUIDE.md`
- `QWEN_VERSIONS_GUIDE.md`
- `TYPHOON_MULTILINGUAL_GUIDE.md`

#### **README Variants:**
- `FINAL_README.md`
- `README_CLEANUP.md`
- `README_LAO.md`
- `README_OPTIMIZATIONS.md`
- `README_SIMPLE.md`
- `README_TRAINING_FIX.md`

#### **Summaries:**
- `CLEANUP_SUMMARY.md`
- `COMPLETE_SUMMARY.md`
- `FINAL_SUMMARY.md`
- `OPTIMIZATION_SUMMARY.md`
- `SUCCESS_SUMMARY.md`

#### **Plans & Implementation:**
- `CLEANUP_PLAN.md`
- `IMPLEMENTATION_PLAN.md`
- `NEXT_STEPS.md`

#### **Fixes & Solutions:**
- `FINAL_SOLUTION.md`
- `FIXED_TORCH_ERROR.md`
- `FIX_HUGGINGFACE_TOKEN.md`
- `UPLOAD_FIX_README.md`
- `WHAT_WAS_FIXED.md`

#### **Other:**
- `CHANGELOG_OPTIMIZATIONS.md`
- `DOCUMENTATION_INDEX.md`
- `FINETUNE_WITHOUT_MODEL.md`
- `INCREMENTAL_TRAINING.md`
- `OCR_READY.md`
- `OPTIMIZED_FEATURES.md`
- `PROJECT_STRUCTURE.md`
- `PROJECT_STRUCTURE_CLEAN.md`
- `QUICK_ANSWERS.md`
- `READY_TO_USE.md`
- `RESTART_APP.md`
- `RTX4090D_OPTIMIZED_SETTINGS.md`
- `SUCCESS.md`
- `TEST_NOW.md`
- `TEST_RESULTS.md`

---

## ✅ ไฟล์ที่เก็บไว้ (KEEP)

### **Main Application (1 file)**
- ✅ `app_stable.py` - เวอร์ชันล่าสุด

### **Launchers (3 files)**
- ✅ `start.bat` - Main launcher
- ✅ `MAIN.bat` - Menu launcher
- ✅ `compare_versions.bat` - Compare tool

### **Utilities (3 files)**
- ✅ `test_all.bat` - Test suite
- ✅ `cleanup_unused.bat` - Cleanup tool
- ✅ `fix_model.bat` - Model fix tool

### **Essential Documentation (15 files)**
- ✅ `README.md` - Main documentation
- ✅ `QUICK_START_GUIDE.md` - Quick start
- ✅ `STABLE_VERSION_FEATURES.md` - Features
- ✅ `BUG_TRACKER.md` - Bug tracking
- ✅ `TESTING_PLAN.md` - Testing plan
- ✅ `TESTING_SUMMARY.md` - Testing summary
- ✅ `PARALLEL_PROCESSING_GUIDE.md` - Parallel guide
- ✅ `PARALLEL_OPTIMIZATION_APPLIED.md` - Optimizations
- ✅ `FIX_LOSS_EXPLOSION.md` - Loss fix
- ✅ `FIX_OCR_NO_RESULT.md` - OCR fix
- ✅ `RESTART_TRAINING_GUIDE.md` - Restart guide
- ✅ `URGENT_BUG_FIX.md` - Bug fixes
- ✅ `FINAL_VERSION_GUIDE.md` - Final guide
- ✅ `UI_UPDATE_SUMMARY.md` - UI updates
- ✅ `GRADIO_WARNINGS_EXPLAINED.md` - Warnings
- ✅ `BATCH_FILES_GUIDE.md` - Batch guide
- ✅ `FILES_TO_DELETE.md` - This file
- ✅ `FINAL_CLEANUP_REPORT.md` - Cleanup report

### **Core Folders**
- ✅ `src/` - Core modules
- ✅ `utils/` - Utility scripts
- ✅ `training/` - Training scripts
- ✅ `models/` - Model files
- ✅ `datasets/` - Dataset files
- ✅ `configs/` - Configuration files
- ✅ `tests/` - Test files
- ✅ `logs/` - Log files

### **Configuration Files**
- ✅ `.env` - Environment variables
- ✅ `.env.example` - Example env
- ✅ `.gitignore` - Git ignore
- ✅ `requirements.txt` - Dependencies

### **Training Scripts (in training/)**
- ✅ `train_gpu_optimized.py`
- ✅ `train_lao_ocr.py`
- ✅ `train_minimal.py`

### **Utility Scripts (in utils/)**
- ✅ `check_system_status.py`
- ✅ `test_gpu_simple.py`
- ✅ `test_optimizations.py`
- ✅ `run_all_tests.py`

---

## 📊 Summary

### **จะลบ:**
- ❌ 6 batch files
- ❌ 3 app versions
- ❌ 60+ markdown files (ลบทันที!)
- 📦 40+ old scripts (ย้ายไป archive)

### **จะเก็บ:**
- ✅ 1 main app (app_stable.py)
- ✅ 6 launchers/tools
- ✅ 15+ essential docs
- ✅ Core folders (src/, utils/, training/)
- ✅ Configuration files

### **ผลลัพธ์:**
- Root directory: จาก 150+ files → 30 files
- เรียบร้อย ไม่สับสน
- เก็บเฉพาะสิ่งจำเป็น

---

## 🚀 วิธีใช้

### **ลบไฟล์เก่า:**

```batch
DELETE_OLD_FILES.bat
```

**จะถาม confirmation:**
```
Are you sure? Type 'YES' to confirm:
```

**พิมพ์:** `YES` (ตัวพิมพ์ใหญ่)

---

### **ผลลัพธ์:**

```
✅ Deleted old batch files
✅ Deleted old app versions
✅ Moved old scripts to archive\old_scripts\
✅ Moved old docs to archive\old_docs\

Kept files:
- app_stable.py (main app)
- start.bat (main launcher)
- MAIN.bat (menu launcher)
- Essential documentation
- Core folders

Archived:
- 40+ old scripts → archive\old_scripts\
- 60+ old docs → archive\old_docs\
```

---

## ⚠️ ก่อนลบ

### **Backup (ถ้าต้องการ):**

```batch
# สำรองทั้งโฟลเดอร์
xcopy /E /I /H TRANINGMODEL TRANINGMODEL_BACKUP
```

### **หรือ:**
- ไฟล์จะถูกย้ายไป `archive/` ไม่ได้ลบจริง
- สามารถกู้คืนได้

---

## ✅ Checklist

### **ก่อนรัน DELETE_OLD_FILES.bat:**

- [ ] อ่านเอกสารนี้แล้ว
- [ ] รู้ว่าจะลบอะไรบ้าง
- [ ] Backup แล้ว (ถ้าต้องการ)
- [ ] พร้อมลบ

### **หลังรัน:**

- [ ] ตรวจสอบ root directory
- [ ] ตรวจสอบ archive/ folder
- [ ] ทดสอบ start.bat
- [ ] ทดสอบ MAIN.bat

---

## 🎯 Quick Commands

```batch
# ลบไฟล์เก่า
DELETE_OLD_FILES.bat

# ทดสอบหลังลบ
MAIN.bat

# หรือ
start.bat
```

---

**พร้อมทำความสะอาดแล้ว! 🗑️✨**

---

**Created:** 2025-10-05 13:02  
**Status:** ✅ Ready to delete  
**Action:** Run DELETE_OLD_FILES.bat
