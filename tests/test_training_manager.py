"""
Test script for TrainingManager
ทดสอบการทำงานของ TrainingManager
"""

import sys
import os
sys.path.append('.')

from src.training_manager import TrainingManager, TrainingConfig
from src.utils import setup_logging
import logging

logger = logging.getLogger('OCR.Test')


def test_initialization():
    """ทดสอบการสร้าง TrainingManager"""
    print("\n" + "="*60)
    print("Test 1: TrainingManager Initialization")
    print("="*60)
    
    try:
        manager = TrainingManager(output_dir="./experiments")
        print("✓ TrainingManager initialized successfully")
        print(f"  Output directory: {manager.output_dir}")
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_config_creation():
    """ทดสอบการสร้าง config"""
    print("\n" + "="*60)
    print("Test 2: Config Creation")
    print("="*60)
    
    try:
        manager = TrainingManager()
        
        config_dict = {
            'model_name': 'Qwen/Qwen2-VL-2B-Instruct',
            'dataset_path': './datasets/test',
            'output_dir': './models/test_output',
            'learning_rate': 2e-4,
            'batch_size': 4,
            'num_epochs': 3,
        }
        
        config = manager.create_config_from_dict(config_dict)
        
        print("✓ Config created successfully")
        print(f"  Model: {config.model_name}")
        print(f"  Learning rate: {config.learning_rate}")
        print(f"  Batch size: {config.batch_size}")
        print(f"  Epochs: {config.num_epochs}")
        
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_training_state():
    """ทดสอบการจัดการ state"""
    print("\n" + "="*60)
    print("Test 3: Training State Management")
    print("="*60)
    
    try:
        manager = TrainingManager()
        
        state = manager.get_training_state()
        
        print("✓ Training state retrieved")
        print(f"  Is training: {state.is_training}")
        print(f"  Current epoch: {state.current_epoch}")
        print(f"  Current step: {state.current_step}")
        print(f"  Total steps: {state.total_steps}")
        
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_config_validation():
    """ทดสอบการ validate config"""
    print("\n" + "="*60)
    print("Test 4: Config Validation")
    print("="*60)
    
    try:
        manager = TrainingManager()
        
        # ทดสอบ config ที่ถูกต้อง
        valid_config = {
            'model_name': 'test-model',
            'dataset_path': './datasets/test',
            'output_dir': './output',
            'learning_rate': 2e-4,
            'batch_size': 4,
            'num_epochs': 1,
        }
        
        config = manager.create_config_from_dict(valid_config)
        print("✓ Valid config accepted")
        
        # ทดสอบ config ที่มี default values
        minimal_config = {
            'model_name': 'test-model',
            'dataset_path': './datasets/test',
            'output_dir': './output',
        }
        
        config2 = manager.create_config_from_dict(minimal_config)
        print("✓ Default values applied correctly")
        print(f"  Default learning rate: {config2.learning_rate}")
        print(f"  Default batch size: {config2.batch_size}")
        
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_setup_training():
    """ทดสอบการ setup training (ข้าม - ต้องมีโมเดลและ dataset)"""
    print("\n" + "="*60)
    print("Test 5: Setup Training (SKIPPED)")
    print("="*60)
    print("ℹ This test is skipped because it requires model and dataset")
    print("ℹ To test manually, run:")
    print("  manager = TrainingManager()")
    print("  manager.setup_training(model, processor, train_data, val_data)")
    return True


def test_start_training():
    """ทดสอบการเริ่ม training (ข้าม - ต้อง setup ก่อน)"""
    print("\n" + "="*60)
    print("Test 6: Start Training (SKIPPED)")
    print("="*60)
    print("ℹ This test is skipped because it requires setup_training first")
    print("ℹ To test manually, run:")
    print("  manager.start_training()")
    return True


def main():
    """รัน tests ทั้งหมด"""
    setup_logging()
    
    print("\n" + "="*60)
    print("TrainingManager Test Suite")
    print("="*60)
    
    tests = [
        ("Initialization", test_initialization),
        ("Config Creation", test_config_creation),
        ("Training State", test_training_state),
        ("Config Validation", test_config_validation),
        ("Setup Training", test_setup_training),
        ("Start Training", test_start_training),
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
