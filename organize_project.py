"""
Script to organize the project structure
- Move documentation files to docs/
- Move archived/old files to archived/
- Move test files to tests/
- Move utility scripts to scripts/
- Remove empty files
"""

import os
import shutil
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Create organized folders
FOLDERS = {
    'docs': BASE_DIR / 'docs',
    'archived': BASE_DIR / 'archived',
    'scripts': BASE_DIR / 'scripts',
    'tests': BASE_DIR / 'tests',
}

# Files to delete (empty or unused)
FILES_TO_DELETE = [
    'train_lao_ocr.ipynb',  # Empty notebook
    'INSTALLATION_COMPLETE.md',  # Empty file
]

# Documentation files to move to docs/
DOC_FILES = [
    'BATCH_FILES_GUIDE.md',
    'BUG_FIX_FP16_GRADIENT.md',
    'BUG_TRACKER.md',
    'CHANGELOG_OPTIMIZATIONS.md',
    'CLEANUP_PLAN.md',
    'CLEANUP_SUMMARY.md',
    'COMPLETE_SUMMARY.md',
    'CONTINUE_TRAINING_NEW_DATASET.md',
    'CURRENT_STATUS.md',
    'CURRENT_TESTING_STATUS.md',
    'DATASET_HELP.md',
    'DEPLOYMENT_COMPLETE.md',
    'DEVELOPMENT_PROGRESS.md',
    'DOCUMENTATION_INDEX.md',
    'DOWNLOAD_FIX_STATUS.md',
    'DOWNLOAD_GUIDE.md',
    'DOWNLOAD_PROGRESS.md',
    'FILES_TO_DELETE.md',
    'FINAL_CLEANUP_REPORT.md',
    'FINAL_README.md',
    'FINAL_SETUP_SUMMARY.md',
    'FINAL_SOLUTION.md',
    'FINAL_SUMMARY.md',
    'FINAL_VERSION_GUIDE.md',
    'FINETUNE_WITHOUT_MODEL.md',
    'FINETUNING_EXPLAINED.md',
    'FIXED_TORCH_ERROR.md',
    'FIX_HUGGINGFACE_TOKEN.md',
    'FIX_LOSS_EXPLOSION.md',
    'FIX_OCR_COORDINATES.md',
    'FIX_OCR_NO_RESULT.md',
    'GPU_OPTIMIZATION_GUIDE.md',
    'GRADIO_WARNINGS_EXPLAINED.md',
    'HOW_TO_FINETUNE.md',
    'HOW_TO_RESUME_TRAINING.md',
    'HOW_TO_RUN.md',
    'HOW_TO_USE.md',
    'HOW_TO_USE.txt',
    'HUGGINGFACE_TOKEN_GUIDE.md',
    'IMPLEMENTATION_PLAN.md',
    'IMPLEMENTATION_STATUS.md',
    'INCREMENTAL_TRAINING.md',
    'LAO_OCR_COMPLETE_GUIDE.md',
    'MODEL_CAPABILITIES_AND_OPTIMIZATION.md',
    'MODEL_COMPARISON_GUIDE.md',
    'MODEL_CUSTOMIZATION_METHODS.md',
    'MODEL_MANAGEMENT.md',
    'MODEL_MISSING_FIX.md',
    'MODEL_STATUS_FIX.md',
    'MULTI_MODEL_SUPPORT.md',
    'NEXT_STEPS.md',
    'OCR_READY.md',
    'OCR_USAGE_GUIDE.md',
    'OPTIMIZATION_SUMMARY.md',
    'OPTIMIZED_FEATURES.md',
    'PARALLEL_OPTIMIZATION_APPLIED.md',
    'PARALLEL_PROCESSING_GUIDE.md',
    'PROJECT_STRUCTURE.md',
    'PROJECT_STRUCTURE_CLEAN.md',
    'QUICK_ANSWERS.md',
    'QUICK_START.md',
    'QUICK_START_GUIDE.md',
    'QUICK_START_OCR.md',
    'QUICK_START_TRAINING.md',
    'QWEN3_GUIDE.md',
    'QWEN_DOWNLOAD_STATUS.md',
    'QWEN_VERSIONS_GUIDE.md',
    'README_AUTO_RESUME.md',
    'README_CLEANUP.md',
    'README_LAO.md',
    'README_OPTIMIZATIONS.md',
    'README_SIMPLE.md',
    'README_TRAINING_FIX.md',
    'READY_TO_USE.md',
    'RESTART_APP.md',
    'RESTART_TRAINING_GUIDE.md',
    'RESUME_SUMMARY.md',
    'RESUME_SYSTEM.md',
    'RTX4090D_OPTIMIZED_SETTINGS.md',
    'RTX4090_OPTIMIZATION.md',
    'SETUP_COMPLETE.md',
    'SPEED_OPTIMIZATION_GUIDE.md',
    'STABLE_VERSION_FEATURES.md',
    'START_HERE.md',
    'STATUS.md',
    'SUCCESS.md',
    'SUCCESS_SUMMARY.md',
    'TESTING_GUIDE.md',
    'TESTING_GUIDE_SUMMARY.md',
    'TESTING_PLAN.md',
    'TESTING_SUMMARY.md',
    'TEST_NOW.md',
    'TEST_RESULTS.md',
    'TRAINING_FIXED_GUIDE.md',
    'TROUBLESHOOTING.md',
    'TYPHOON_MULTILINGUAL_GUIDE.md',
    'UI_GUIDE.md',
    'UI_IMPROVEMENTS.md',
    'UI_UPDATE_SUMMARY.md',
    'UPLOAD_FIX_README.md',
    'URGENT_BUG_FIX.md',
    'WHAT_WAS_FIXED.md',
    'test_report_20251005_131735.md',
]

# Old/archived Python files to move to archived/
ARCHIVED_FILES = [
    'app_fixed.py',
    'app_optimized.py',
    'app_with_resume.py',
    'auto_setup_models.py',
    'calculate_eta.py',
    'check_checkpoint.py',
    'check_dataset.py',
    'cleanup_checkpoints.py',
    'compare_qwen_versions.py',
    'comprehensive_test.py',
    'create_real_resume_state.py',
    'create_sample_dataset.py',
    'create_test_image.py',
    'create_test_resume.py',
    'demo_mode.py',
    'detailed_test.py',
    'download_and_setup_model.py',
    'download_model.py',
    'download_model_safe.py',
    'download_no_auth.py',
    'download_qwen25_vl_2b.py',
    'download_qwen2_2b.py',
    'download_qwen2_7b.py',
    'download_qwen_alternative.py',
    'download_qwen_direct.py',
    'download_with_token.py',
    'find_best_checkpoint.py',
    'fix_download.py',
    'fix_flashattention.py',
    'fix_huggingface_auth.py',
    'fix_qwen_ocr.py',
    'fix_slow_training.py',
    'fix_total_steps.py',
    'force_clean_download.py',
    'git_clone_with_token.py',
    'list_models.py',
    'merge_and_optimize.py',
    'model_verification.py',
    'move_cached_models.py',
    'ocr_with_metadata.py',
    'optimize_training.py',
    'paddle_ocr_demo.py',
    'qwen_ocr_working.py',
    'restart_optimized_training.py',
    'resume_from_checkpoint.py',
    'resume_training.py',
    'run_all_tests.py',
    'setup_models.py',
    'simple_download.py',
    'simple_qwen_test.py',
    'solve_model_download.py',
    'start_resume_training.py',
    'suppress_warnings.py',
    'test_app.py',
    'test_auto_detection.py',
    'test_dataset_quick.py',
    'test_gpu.py',
    'test_gpu_simple.py',
    'test_lao_support.py',
    'test_model.py',
    'test_ocr_fixed.py',
    'test_ocr_inference.py',
    'test_ocr_simple.py',
    'test_optimizations.py',
    'test_performance.py',
    'test_qwen_ocr.py',
    'test_resume_alert.py',
    'test_resume_detection.py',
    'test_resume_ready.py',
    'test_resume_system.py',
    'test_rtx4090_speed.py',
    'test_system.py',
    'test_training_script.py',
    'test_with_sample_dataset.py',
    'train_gpu_optimized.py',
    'train_lao_ocr_simple.py',
    'verify_model.py',
]

# Utility scripts to keep in scripts/
SCRIPT_FILES = [
    # Keep these in scripts for easy access
]

def create_folders():
    """Create organized folder structure"""
    for name, path in FOLDERS.items():
        path.mkdir(exist_ok=True)
        print(f"✓ Created/verified folder: {name}/")

def delete_files():
    """Delete empty or unused files"""
    print("\n🗑️  Deleting unused files...")
    for filename in FILES_TO_DELETE:
        file_path = BASE_DIR / filename
        if file_path.exists():
            file_path.unlink()
            print(f"  ✓ Deleted: {filename}")

def move_files(file_list, destination_folder, category_name):
    """Move files to destination folder"""
    print(f"\n📦 Moving {category_name}...")
    moved_count = 0
    for filename in file_list:
        src = BASE_DIR / filename
        if src.exists() and src.is_file():
            dst = destination_folder / filename
            shutil.move(str(src), str(dst))
            moved_count += 1
            print(f"  ✓ Moved: {filename}")
    print(f"  Total moved: {moved_count} files")

def create_docs_index():
    """Create an index file in docs folder"""
    index_content = """# Documentation Index

This folder contains all project documentation organized by category.

## Quick Start
- [START_HERE.md](START_HERE.md) - Begin here for setup instructions
- [QUICK_START.md](QUICK_START.md) - Quick start guide
- [HOW_TO_USE.md](HOW_TO_USE.md) - Usage instructions

## Training Guides
- [HOW_TO_FINETUNE.md](HOW_TO_FINETUNE.md) - Fine-tuning guide
- [HOW_TO_RESUME_TRAINING.md](HOW_TO_RESUME_TRAINING.md) - Resume training
- [TRAINING_FIXED_GUIDE.md](TRAINING_FIXED_GUIDE.md) - Training fixes

## OCR Guides
- [LAO_OCR_COMPLETE_GUIDE.md](LAO_OCR_COMPLETE_GUIDE.md) - Complete OCR guide
- [OCR_USAGE_GUIDE.md](OCR_USAGE_GUIDE.md) - OCR usage
- [QUICK_START_OCR.md](QUICK_START_OCR.md) - Quick OCR start

## Model Guides
- [MODEL_COMPARISON_GUIDE.md](MODEL_COMPARISON_GUIDE.md) - Model comparison
- [MODEL_CUSTOMIZATION_METHODS.md](MODEL_CUSTOMIZATION_METHODS.md) - Customization
- [QWEN_VERSIONS_GUIDE.md](QWEN_VERSIONS_GUIDE.md) - Qwen versions

## Optimization
- [GPU_OPTIMIZATION_GUIDE.md](GPU_OPTIMIZATION_GUIDE.md) - GPU optimization
- [RTX4090_OPTIMIZATION.md](RTX4090_OPTIMIZATION.md) - RTX 4090 specific
- [SPEED_OPTIMIZATION_GUIDE.md](SPEED_OPTIMIZATION_GUIDE.md) - Speed optimization

## Troubleshooting
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Common issues
- [BUG_TRACKER.md](BUG_TRACKER.md) - Known bugs

## Project Status
- [CURRENT_STATUS.md](CURRENT_STATUS.md) - Current status
- [DEVELOPMENT_PROGRESS.md](DEVELOPMENT_PROGRESS.md) - Development progress
"""
    
    index_path = FOLDERS['docs'] / 'INDEX.md'
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(index_content)
    print(f"\n✓ Created documentation index: docs/INDEX.md")

def main():
    print("=" * 60)
    print("🧹 PROJECT ORGANIZATION SCRIPT")
    print("=" * 60)
    
    # Step 1: Create folders
    create_folders()
    
    # Step 2: Delete unused files
    delete_files()
    
    # Step 3: Move documentation files
    move_files(DOC_FILES, FOLDERS['docs'], "documentation files")
    
    # Step 4: Move archived files
    move_files(ARCHIVED_FILES, FOLDERS['archived'], "archived Python files")
    
    # Step 5: Create documentation index
    create_docs_index()
    
    print("\n" + "=" * 60)
    print("✅ PROJECT ORGANIZATION COMPLETE!")
    print("=" * 60)
    print("\nNew structure:")
    print("  📁 docs/        - All documentation files")
    print("  📁 archived/    - Old/unused Python scripts")
    print("  📁 scripts/     - Utility scripts")
    print("  📁 tests/       - Test files")
    print("  📁 src/         - Source code")
    print("  📁 configs/     - Configuration files")
    print("\nMain files kept in root:")
    print("  - app.py (main application)")
    print("  - app_stable.py (stable version)")
    print("  - train_lao_ocr.py (training script)")
    print("  - README.md (main readme)")
    print("  - requirements.txt")
    print("  - .env, .env.example")
    print("  - Batch files (.bat)")

if __name__ == "__main__":
    main()
