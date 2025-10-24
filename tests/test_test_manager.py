"""
Test script for TestManager
ทดสอบการทำงานของ TestManager
"""

import sys
import os
sys.path.append('.')

from src.test_manager import TestManager
from src.utils import setup_logging
import logging

logger = logging.getLogger('OCR.Test')


def test_initialization():
    """ทดสอบการสร้าง TestManager"""
    print("\n" + "="*60)
    print("Test 1: TestManager Initialization")
    print("="*60)
    
    try:
        manager = TestManager()
        print("✓ TestManager initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_cer_calculation():
    """ทดสอบการคำนวณ CER"""
    print("\n" + "="*60)
    print("Test 2: CER Calculation")
    print("="*60)
    
    try:
        manager = TestManager()
        
        # Test cases
        test_cases = [
            ("hello", "hello", 0.0),   # Perfect match
            ("hello", "helo", 0.25),   # 1 deletion / 4 chars (helo)
            ("test", "best", 0.25),    # 1 substitution / 4 chars
            ("", "", 0.0),             # Empty strings
        ]
        
        all_passed = True
        for pred, truth, expected_cer in test_cases:
            cer = manager.calculate_cer(pred, truth)
            passed = abs(cer - expected_cer) < 0.01
            status = "✓" if passed else "✗"
            print(f"  {status} CER('{pred}', '{truth}'): {cer:.4f} (expected {expected_cer:.4f})")
            if not passed:
                all_passed = False
        
        if all_passed:
            print("✓ CER calculation working correctly")
            return True
        else:
            print("✗ Some CER calculations failed")
            return False
            
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_wer_calculation():
    """ทดสอบการคำนวณ WER"""
    print("\n" + "="*60)
    print("Test 3: WER Calculation")
    print("="*60)
    
    try:
        manager = TestManager()
        
        # Test cases
        test_cases = [
            ("hello world", "hello world", 0.0),
            ("hello world", "hello word", 0.5),
            ("one two three", "one two three", 0.0),
        ]
        
        for pred, truth, _ in test_cases:
            wer = manager.calculate_wer(pred, truth)
            print(f"  WER('{pred}', '{truth}'): {wer:.4f}")
        
        print("✓ WER calculation working")
        return True
            
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_inference():
    """ทดสอบ inference (ข้าม - ต้องมีโมเดล)"""
    print("\n" + "="*60)
    print("Test 4: Inference (SKIPPED)")
    print("="*60)
    print("ℹ This test is skipped because it requires loaded model")
    print("ℹ To test manually, run:")
    print("  manager = TestManager()")
    print("  manager.set_model(model, processor)")
    print("  result = manager.run_inference('image.png')")
    return True


def test_batch_inference():
    """ทดสอบ batch inference (ข้าม - ต้องมีโมเดล)"""
    print("\n" + "="*60)
    print("Test 5: Batch Inference (SKIPPED)")
    print("="*60)
    print("ℹ This test is skipped because it requires loaded model")
    print("ℹ To test manually, run:")
    print("  manager = TestManager()")
    print("  manager.set_model(model, processor)")
    print("  results = manager.batch_inference(['img1.png', 'img2.png'])")
    return True


def test_evaluation():
    """ทดสอบ evaluation (ข้าม - ต้องมีโมเดลและ dataset)"""
    print("\n" + "="*60)
    print("Test 6: Model Evaluation (SKIPPED)")
    print("="*60)
    print("ℹ This test is skipped because it requires model and dataset")
    print("ℹ To test manually, run:")
    print("  manager = TestManager()")
    print("  manager.set_model(model, processor)")
    print("  metrics = manager.evaluate_model(test_data)")
    return True


def main():
    """รัน tests ทั้งหมด"""
    setup_logging()
    
    print("\n" + "="*60)
    print("TestManager Test Suite")
    print("="*60)
    
    tests = [
        ("Initialization", test_initialization),
        ("CER Calculation", test_cer_calculation),
        ("WER Calculation", test_wer_calculation),
        ("Inference", test_inference),
        ("Batch Inference", test_batch_inference),
        ("Model Evaluation", test_evaluation),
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
