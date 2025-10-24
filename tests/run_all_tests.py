"""
Run all test suites
รัน tests ทั้งหมด
"""

import sys
import os
import subprocess

def run_test(test_file, test_name):
    """รัน test file เดียว"""
    print("\n" + "="*80)
    print(f"Running: {test_name}")
    print("="*80)
    
    try:
        result = subprocess.run(
            [sys.executable, test_file],
            capture_output=False,
            text=True
        )
        return result.returncode == 0
    except Exception as e:
        print(f"✗ Failed to run test: {e}")
        return False


def main():
    """รัน tests ทั้งหมด"""
    print("="*80)
    print("Running All Test Suites")
    print("="*80)
    
    tests = [
        ("tests/test_dataset_manager.py", "DatasetManager Tests"),
        ("tests/test_model_manager.py", "ModelManager Tests"),
        ("tests/test_training_manager.py", "TrainingManager Tests"),
        ("tests/test_test_manager.py", "TestManager Tests"),
    ]
    
    results = []
    for test_file, test_name in tests:
        if os.path.exists(test_file):
            success = run_test(test_file, test_name)
            results.append((test_name, success))
        else:
            print(f"\n⚠ Test file not found: {test_file}")
            results.append((test_name, False))
    
    # สรุปผลรวม
    print("\n" + "="*80)
    print("Overall Test Results")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} test suites passed")
    
    if passed == total:
        print("\n🎉 All test suites passed!")
        return True
    else:
        print(f"\n⚠ {total - passed} test suite(s) failed")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
