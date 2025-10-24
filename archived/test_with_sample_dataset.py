"""
ทดสอบระบบกับ sample dataset จริง
"""

import sys
sys.path.append('.')

from src.dataset_manager import DatasetManager
from src.utils import setup_logging

def main():
    setup_logging()
    
    print("="*60)
    print("Testing with Sample Dataset")
    print("="*60)
    
    # สร้าง DatasetManager
    manager = DatasetManager()
    
    # โหลด dataset
    print("\n1. Loading dataset...")
    dataset_path = "./datasets/sample_lao"
    
    try:
        dataset = manager.load_dataset(dataset_path)
        print(f"✓ Loaded {len(dataset)} samples")
    except Exception as e:
        print(f"✗ Failed to load dataset: {e}")
        return
    
    # Validate dataset
    print("\n2. Validating dataset...")
    try:
        validation = manager.validate_dataset(dataset)
        
        has_issues = (len(validation.missing_images) > 0 or 
                     len(validation.missing_labels) > 0 or 
                     len(validation.corrupted_files) > 0)
        
        if not has_issues:
            print("✓ Dataset validation passed")
            print(f"  - Valid pairs: {validation.valid_pairs}")
            print(f"  - Total size: {validation.total_size_gb:.4f} GB")
        else:
            print("⚠ Dataset has issues:")
            print(f"  - Valid pairs: {validation.valid_pairs}")
            print(f"  - Missing images: {len(validation.missing_images)}")
            print(f"  - Missing labels: {len(validation.missing_labels)}")
            print(f"  - Corrupted files: {len(validation.corrupted_files)}")
    except Exception as e:
        print(f"✗ Validation failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Get statistics
    print("\n3. Getting statistics...")
    try:
        stats = manager.get_statistics(dataset)
        print("✓ Statistics:")
        print(f"  - Total samples: {stats['total_samples']}")
        print(f"  - Valid pairs: {stats['valid_pairs']}")
        print(f"  - Total size: {stats['total_size_gb']:.4f} GB")
        print(f"  - Avg text length: {stats['avg_text_length']:.1f} chars")
        print(f"  - Languages: {stats['languages']}")
    except Exception as e:
        print(f"✗ Failed to get statistics: {e}")
        return
    
    # Split dataset
    print("\n4. Splitting dataset...")
    try:
        train_data, val_data, test_data = manager.split_dataset(
            dataset,
            train_ratio=0.7,
            val_ratio=0.15,
            test_ratio=0.15
        )
        print("✓ Dataset split:")
        print(f"  - Train: {len(train_data)} samples")
        print(f"  - Val: {len(val_data)} samples")
        print(f"  - Test: {len(test_data)} samples")
    except Exception as e:
        print(f"✗ Failed to split dataset: {e}")
        return
    
    # Show samples
    print("\n5. Sample data:")
    for i, item in enumerate(dataset[:3]):
        print(f"\n  Sample {i+1}:")
        print(f"    Image: {item.image_path}")
        print(f"    Text: {item.text}")
        print(f"    Language: {item.language}")
    
    print("\n" + "="*60)
    print("✓ All tests passed!")
    print("="*60)
    print("\nNext steps:")
    print("1. Test with train_minimal.py")
    print("2. Test with UI (app.py)")
    print("3. Try actual training")


if __name__ == "__main__":
    main()
