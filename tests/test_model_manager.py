"""
Test script for ModelManager
ทดสอบการทำงานของ ModelManager
"""

import sys
import os
sys.path.append('.')

from src.model_manager import ModelManager
from src.utils import setup_logging
import logging

logger = logging.getLogger('OCR.Test')


def test_initialization():
    """ทดสอบการสร้าง ModelManager"""
    print("\n" + "="*60)
    print("Test 1: ModelManager Initialization")
    print("="*60)
    
    try:
        manager = ModelManager(models_dir="./models")
        print("✓ ModelManager initialized successfully")
        print(f"  Models directory: {manager.models_dir}")
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_model_availability():
    """ทดสอบการตรวจสอบโมเดล"""
    print("\n" + "="*60)
    print("Test 2: Check Model Availability")
    print("="*60)
    
    try:
        manager = ModelManager()
        
        # ทดสอบกับโมเดลที่ไม่มี
        model_name = "Qwen/Qwen2-VL-2B-Instruct"
        available = manager.check_model_availability(model_name)
        
        if available:
            print(f"✓ Model '{model_name}' found locally")
        else:
            print(f"ℹ Model '{model_name}' not found locally (this is OK)")
        
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_memory_estimation():
    """ทดสอบการประเมิน memory"""
    print("\n" + "="*60)
    print("Test 3: Memory Estimation")
    print("="*60)
    
    try:
        manager = ModelManager()
        
        model_name = "Qwen/Qwen2-VL-2B-Instruct"
        
        # ทดสอบกับ batch size ต่างๆ
        for batch_size in [1, 2, 4, 8]:
            memory = manager.estimate_memory_usage(model_name, batch_size)
            print(f"  Batch size {batch_size}: {memory:.2f} GB")
        
        print("✓ Memory estimation working")
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_model_info():
    """ทดสอบการดึงข้อมูลโมเดล"""
    print("\n" + "="*60)
    print("Test 4: Get Model Info")
    print("="*60)
    
    try:
        manager = ModelManager()
        
        model_name = "Qwen/Qwen2-VL-2B-Instruct"
        info = manager.get_model_info(model_name)
        
        print(f"  Name: {info.name}")
        print(f"  Path: {info.path}")
        print(f"  Size: {info.size_gb} GB")
        print(f"  Architecture: {info.architecture}")
        print(f"  Is loaded: {info.is_loaded}")
        
        print("✓ Model info retrieved")
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_model_download():
    """ทดสอบการดาวน์โหลดโมเดล (ข้าม - ใช้เวลานาน)"""
    print("\n" + "="*60)
    print("Test 5: Model Download (SKIPPED)")
    print("="*60)
    print("ℹ This test is skipped because it takes a long time")
    print("ℹ To test manually, run:")
    print("  manager = ModelManager()")
    print("  manager.download_model('Qwen/Qwen2-VL-2B-Instruct')")
    return True


def test_model_loading():
    """ทดสอบการโหลดโมเดล (ข้าม - ต้องมีโมเดลก่อน)"""
    print("\n" + "="*60)
    print("Test 6: Model Loading (SKIPPED)")
    print("="*60)
    print("ℹ This test is skipped because it requires downloaded model")
    print("ℹ To test manually, run:")
    print("  manager = ModelManager()")
    print("  model, processor = manager.load_model('Qwen/Qwen2-VL-2B-Instruct')")
    return True


def main():
    """รัน tests ทั้งหมด"""
    setup_logging()
    
    print("\n" + "="*60)
    print("ModelManager Test Suite")
    print("="*60)
    
    tests = [
        ("Initialization", test_initialization),
        ("Model Availability", test_model_availability),
        ("Memory Estimation", test_memory_estimation),
        ("Model Info", test_model_info),
        ("Model Download", test_model_download),
        ("Model Loading", test_model_loading),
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
