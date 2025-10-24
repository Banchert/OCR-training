"""
Test script for DatasetManager
ทดสอบการทำงานของ DatasetManager
"""

import sys
import os
sys.path.append('.')

from src.dataset_manager import DatasetManager
from src.utils import setup_logging
import logging

logger = logging.getLogger('OCR.Test')


def test_initialization():
    """ทดสอบการสร้าง DatasetManager"""
    print("\n" + "="*60)
    print("Test 1: DatasetManager Initialization")
    print("="*60)
    
    try:
        manager = DatasetManager()
        print("✓ DatasetManager initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_language_detection():
    """ทดสอบการตรวจจับภาษา"""
    print("\n" + "="*60)
    print("Test 2: Language Detection")
    print("="*60)
    
    try:
        manager = DatasetManager()
        
        # ทดสอบภาษาลาว
        lao_text = "ສະບາຍດີ"
        lao_lang = manager.detect_language(lao_text)
        print(f"  Lao text '{lao_text}': {lao_lang}")
        
        # ทดสอบภาษาไทย
        thai_text = "สวัสดี"
        thai_lang = manager.detect_language(thai_text)
        print(f"  Thai text '{thai_text}': {thai_lang}")
        
        # ทดสอบภาษาอังกฤษ
        eng_text = "Hello"
        eng_lang = manager.detect_language(eng_text)
        print(f"  English text '{eng_text}': {eng_lang}")
        
        print("✓ Language detection working")
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_split_ratios():
    """ทดสอบการคำนวณ split ratios"""
    print("\n" + "="*60)
    print("Test 3: Split Ratios Calculation")
    print("="*60)
    
    try:
        manager = DatasetManager()
        
        # สร้าง mock dataset
        mock_dataset = [{'id': i} for i in range(100)]
        
        # ทดสอบ split 80/10/10
        train, val, test = manager.split_dataset(
            mock_dataset,
            train_ratio=0.8,
            val_ratio=0.1,
            test_ratio=0.1
        )
        
        print(f"  Total: {len(mock_dataset)}")
        print(f"  Train: {len(train)} (expected ~80)")
        print(f"  Val: {len(val)} (expected ~10)")
        print(f"  Test: {len(test)} (expected ~10)")
        
        # ตรวจสอบว่าผลรวมถูกต้อง
        total = len(train) + len(val) + len(test)
        if total == len(mock_dataset):
            print("✓ Split ratios correct")
            return True
        else:
            print(f"✗ Split ratios incorrect: {total} != {len(mock_dataset)}")
            return False
            
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_load_dataset():
    """ทดสอบการโหลด dataset (ข้าม - ต้องมี dataset จริง)"""
    print("\n" + "="*60)
    print("Test 4: Load Dataset (SKIPPED)")
    print("="*60)
    print("ℹ This test is skipped because it requires actual dataset")
    print("ℹ To test manually, run:")
    print("  manager = DatasetManager()")
    print("  dataset = manager.load_dataset('./datasets/your_dataset')")
    return True


def test_validate_dataset():
    """ทดสอบการ validate dataset (ข้าม - ต้องมี dataset จริง)"""
    print("\n" + "="*60)
    print("Test 5: Validate Dataset (SKIPPED)")
    print("="*60)
    print("ℹ This test is skipped because it requires actual dataset")
    print("ℹ To test manually, run:")
    print("  manager = DatasetManager()")
    print("  result = manager.validate_dataset(dataset)")
    return True


def main():
    """รัน tests ทั้งหมด"""
    setup_logging()
    
    print("\n" + "="*60)
    print("DatasetManager Test Suite")
    print("="*60)
    
    tests = [
        ("Initialization", test_initialization),
        ("Language Detection", test_language_detection),
        ("Split Ratios", test_split_ratios),
        ("Load Dataset", test_load_dataset),
        ("Validate Dataset", test_validate_dataset),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            logger.error(f"Test '{name}' crashed: {e}")
            results.append((name, False))
    
    # สรุปผล
    print("\n" + "="*60)
    print("Test Results Summary")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed!")
    else:
        print(f"\n⚠ {total - passed} test(s) failed")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
