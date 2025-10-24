# 🧹 Project Cleanup Plan

## 📊 Analysis Summary

### ✅ **ACTIVE FILES** (Currently Used)

#### **Main Application**
- `app_fixed.py` ✅ **PRIMARY APP** - Fixed version with working training
- `start_training_ui.bat` ✅ - Launcher for app_fixed.py
- `RUN_FIXED.bat` ✅ - Alternative launcher

#### **Core Modules (src/)**
- `src/dataset_manager.py` ✅
- `src/model_manager.py` ✅
- `src/training_manager.py` ✅
- `src/test_manager.py` ✅
- `src/gpu_monitor.py` ✅
- `src/checkpoint_manager.py` ✅
- `src/lao_support.py` ✅
- `src/utils.py` ✅
- `src/__init__.py` ✅

#### **Configuration**
- `.env` ✅
- `requirements.txt` ✅
- `configs/` ✅

#### **Utilities (Keep)**
- `RUN.bat` ✅ - Menu system for various tasks
- `check_system_status.py` ✅
- `test_gpu_simple.py` ✅
- `list_models.py` ✅
- `auto_setup_models.py` ✅
- `download_and_setup_model.py` ✅
- `create_sample_dataset.py` ✅

#### **Training Scripts (Keep)**
- `train_minimal.py` ✅
- `train_gpu_optimized.py` ✅
- `train_lao_ocr.py` ✅

#### **Tests (Keep)**
- `tests/` folder ✅

---

### ❌ **OBSOLETE FILES** (To Remove/Archive)

#### **Duplicate/Old Apps**
- `app.py` ❌ - Old version (replaced by app_fixed.py)
- `demo_mode.py` ❌
- `paddle_ocr_demo.py` ❌
- `qwen_ocr_working.py` ❌

#### **Old Download Scripts** (Duplicates)
- `download_model.py` ❌
- `download_model_safe.py` ❌
- `download_no_auth.py` ❌
- `download_qwen2_2b.py` ❌
- `download_qwen2_7b.py` ❌
- `download_qwen25_vl_2b.py` ❌
- `download_qwen_alternative.py` ❌
- `download_qwen_direct.py` ❌
- `download_with_token.py` ❌
- `git_clone_with_token.py` ❌
- `force_clean_download.py` ❌
- `solve_model_download.py` ❌
- `simple_download.py` ❌

#### **Old Fix Scripts**
- `fix_download.py` ❌
- `fix_flashattention.py` ❌
- `fix_huggingface_auth.py` ❌
- `fix_qwen_ocr.py` ❌
- `fix_model.bat` ❌

#### **Old Test Scripts**
- `test_app.py` ❌
- `test_dataset_quick.py` ❌
- `test_lao_support.py` ❌
- `test_model.py` ❌
- `test_ocr_fixed.py` ❌
- `test_ocr_inference.py` ❌
- `test_ocr_simple.py` ❌
- `test_qwen_ocr.py` ❌
- `test_system.py` ❌
- `test_training_script.py` ❌
- `test_with_sample_dataset.py` ❌
- `simple_qwen_test.py` ❌

#### **Old Training Scripts**
- `train_lao_ocr_simple.py` ❌
- `setup_models.py` ❌

#### **Utility Scripts (Obsolete)**
- `compare_qwen_versions.py` ❌
- `check_dataset.py` ❌ (functionality in app)
- `create_test_image.py` ❌
- `merge_and_optimize.py` ❌
- `model_verification.py` ❌
- `verify_model.py` ❌
- `move_cached_models.py` ❌

---

### 📚 **DOCUMENTATION FILES** (To Consolidate)

#### **Keep (Essential)**
- `README.md` ✅ - Main documentation
- `HOW_TO_RUN.md` ✅ - Quick start guide
- `RTX4090D_OPTIMIZED_SETTINGS.md` ✅ - GPU optimization guide

#### **Archive (Historical/Duplicate)**
- `COMPLETE_SUMMARY.md` ❌
- `CURRENT_STATUS.md` ❌
- `CURRENT_TESTING_STATUS.md` ❌
- `DATASET_HELP.md` ❌
- `DEPLOYMENT_COMPLETE.md` ❌
- `DEVELOPMENT_PROGRESS.md` ❌
- `DOWNLOAD_FIX_STATUS.md` ❌
- `DOWNLOAD_GUIDE.md` ❌
- `DOWNLOAD_PROGRESS.md` ❌
- `FINAL_README.md` ❌
- `FINAL_SETUP_SUMMARY.md` ❌
- `FINAL_SOLUTION.md` ❌
- `FINAL_SUMMARY.md` ❌
- `FINETUNE_WITHOUT_MODEL.md` ❌
- `FINETUNING_EXPLAINED.md` ❌
- `FIXED_TORCH_ERROR.md` ❌
- `FIX_HUGGINGFACE_TOKEN.md` ❌
- `GPU_OPTIMIZATION_GUIDE.md` ❌ (duplicate of RTX4090D_OPTIMIZED_SETTINGS.md)
- `HOW_TO_FINETUNE.md` ❌
- `HOW_TO_USE.md` ❌
- `HUGGINGFACE_TOKEN_GUIDE.md` ❌
- `IMPLEMENTATION_PLAN.md` ❌
- `IMPLEMENTATION_STATUS.md` ❌
- `INCREMENTAL_TRAINING.md` ❌
- `INSTALLATION_COMPLETE.md` ❌
- `LAO_OCR_COMPLETE_GUIDE.md` ❌
- `MODEL_CAPABILITIES_AND_OPTIMIZATION.md` ❌
- `MODEL_COMPARISON_GUIDE.md` ❌
- `MODEL_CUSTOMIZATION_METHODS.md` ❌
- `MODEL_MANAGEMENT.md` ❌
- `MODEL_MISSING_FIX.md` ❌
- `MODEL_STATUS_FIX.md` ❌
- `MULTI_MODEL_SUPPORT.md` ❌
- `OCR_READY.md` ❌
- `PROJECT_STRUCTURE.md` ❌
- `QUICK_ANSWERS.md` ❌
- `QUICK_START.md` ❌
- `QUICK_START_TRAINING.md` ❌
- `QWEN3_GUIDE.md` ❌
- `QWEN_DOWNLOAD_STATUS.md` ❌
- `QWEN_VERSIONS_GUIDE.md` ❌
- `README_LAO.md` ❌
- `README_SIMPLE.md` ❌
- `README_TRAINING_FIX.md` ❌
- `READY_TO_USE.md` ❌
- `RESTART_APP.md` ❌
- `SETUP_COMPLETE.md` ❌
- `START_HERE.md` ❌
- `STATUS.md` ❌
- `SUCCESS.md` ❌
- `SUCCESS_SUMMARY.md` ❌
- `TESTING_GUIDE.md` ❌
- `TESTING_GUIDE_SUMMARY.md` ❌
- `TEST_NOW.md` ❌
- `TEST_RESULTS.md` ❌
- `TRAINING_FIXED_GUIDE.md` ❌
- `TROUBLESHOOTING.md` ❌
- `TYPHOON_MULTILINGUAL_GUIDE.md` ❌
- `UI_GUIDE.md` ❌
- `UI_IMPROVEMENTS.md` ❌
- `UPLOAD_FIX_README.md` ❌
- `WHAT_WAS_FIXED.md` ❌

---

## 🎯 Cleanup Actions

### **Step 1: Create Archive Folders**
```
archive/
├── old_scripts/          # Old Python scripts
├── old_docs/            # Old documentation
├── old_download_tools/  # Old download scripts
└── old_tests/           # Old test scripts
```

### **Step 2: Move Files to Archive**
- Move all ❌ marked files to appropriate archive folders
- Keep folder structure organized

### **Step 3: Update Main Files**
- Update `README.md` with clean structure
- Update `RUN.bat` to remove references to deleted files
- Create `QUICK_START.md` with essential info only

### **Step 4: Final Structure**
```
TRANINGMODEL/
├── app_fixed.py                    # Main application
├── start_training_ui.bat          # Quick launcher
├── RUN_FIXED.bat                  # Alternative launcher
├── RUN.bat                        # Menu system
├── requirements.txt               # Dependencies
├── .env                           # Configuration
├── README.md                      # Main docs
├── HOW_TO_RUN.md                 # Quick start
├── RTX4090D_OPTIMIZED_SETTINGS.md # GPU guide
│
├── src/                           # Core modules
│   ├── dataset_manager.py
│   ├── model_manager.py
│   ├── training_manager.py
│   ├── test_manager.py
│   ├── gpu_monitor.py
│   ├── checkpoint_manager.py
│   ├── lao_support.py
│   └── utils.py
│
├── configs/                       # Configuration files
├── datasets/                      # Training data
├── models/                        # Saved models
├── logs/                          # Log files
├── cache/                         # Cache files
├── tests/                         # Unit tests
│
├── utils/                         # Utility scripts
│   ├── check_system_status.py
│   ├── test_gpu_simple.py
│   ├── list_models.py
│   ├── auto_setup_models.py
│   ├── download_and_setup_model.py
│   └── create_sample_dataset.py
│
├── training/                      # Training scripts
│   ├── train_minimal.py
│   ├── train_gpu_optimized.py
│   └── train_lao_ocr.py
│
└── archive/                       # Old/unused files
    ├── old_scripts/
    ├── old_docs/
    ├── old_download_tools/
    └── old_tests/
```

---

## 📝 Estimated Cleanup Results

- **Files to Archive:** ~80+ files
- **Disk Space Saved:** ~50-100 MB
- **Clarity Improvement:** 90%
- **Maintenance Ease:** Much better

---

## ⚠️ Important Notes

1. **DO NOT DELETE** - Move to archive instead (for safety)
2. **Test After Cleanup** - Run `python app_fixed.py` to verify
3. **Backup First** - Create backup before major changes
4. **Update Imports** - Check if any imports need updating
