"""
Final cleanup script - Move remaining files to proper locations
"""

import os
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).parent

def move_config_files():
    """Move JSON config files to configs/"""
    config_files = [
        'continue_with_new_dataset_config.json',
        'corrected_training_config.json',
        'emergency_fast_config.json',
        'fast_training_config.json',
        'optimized_training_config.json',
        'rtx4090_optimized_config.json',
    ]
    
    configs_dir = BASE_DIR / 'configs'
    print("📦 Moving config files to configs/...")
    
    for filename in config_files:
        src = BASE_DIR / filename
        if src.exists():
            dst = configs_dir / filename
            if not dst.exists():  # Don't overwrite if already exists
                shutil.move(str(src), str(dst))
                print(f"  ✓ Moved: {filename}")

def move_test_images():
    """Move test images to tests/"""
    test_images = [
        'simple_test.png',
        'test_english.png',
        'test_image.png',
        'test_mixed.png',
        'test_numbers.png',
        'test_simple.png',
        'test_thai.png',
    ]
    
    tests_dir = BASE_DIR / 'tests'
    print("\n📦 Moving test images to tests/...")
    
    for filename in test_images:
        src = BASE_DIR / filename
        if src.exists():
            dst = tests_dir / filename
            if not dst.exists():
                shutil.move(str(src), str(dst))
                print(f"  ✓ Moved: {filename}")

def move_temp_files():
    """Move temporary files to cache/"""
    temp_files = [
        'temp_gradio.png',
        'temp_upload.png',
    ]
    
    cache_dir = BASE_DIR / 'cache'
    print("\n📦 Moving temporary files to cache/...")
    
    for filename in temp_files:
        src = BASE_DIR / filename
        if src.exists():
            dst = cache_dir / filename
            if not dst.exists():
                shutil.move(str(src), str(dst))
                print(f"  ✓ Moved: {filename}")

def main():
    print("=" * 60)
    print("🧹 FINAL CLEANUP")
    print("=" * 60)
    
    move_config_files()
    move_test_images()
    move_temp_files()
    
    print("\n" + "=" * 60)
    print("✅ FINAL CLEANUP COMPLETE!")
    print("=" * 60)

if __name__ == "__main__":
    main()
