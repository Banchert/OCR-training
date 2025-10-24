"""
Quick Dataset Test
ทดสอบว่า dataset โหลดได้หรือไม่
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.dataset_manager import DatasetManager

print("=" * 60)
print("  Quick Dataset Test")
print("=" * 60)
print()

# Test dataset path
dataset_path = "./datasets/sample_lao"

print(f"📁 Dataset path: {dataset_path}")
print()

# Load dataset
manager = DatasetManager()

try:
    print("⏳ Loading dataset...")
    dataset = manager.load_dataset(dataset_path)
    
    print(f"✅ Loaded {len(dataset)} items")
    print()
    
    # Show first 3 items
    print("📝 First 3 items:")
    for i, item in enumerate(dataset[:3]):
        print(f"\n{i+1}. Image: {Path(item.image_path).name}")
        print(f"   Text: {item.text[:60]}...")
        print(f"   Language: {item.language}")
    
    print()
    
    # Split dataset
    print("📊 Splitting dataset (80/10/10)...")
    train_data, val_data, test_data = manager.split_dataset(dataset, 0.8, 0.1, 0.1)
    
    print(f"✅ Train: {len(train_data)} samples")
    print(f"✅ Val: {len(val_data)} samples")
    print(f"✅ Test: {len(test_data)} samples")
    print()
    
    # Statistics
    print("📈 Statistics:")
    stats = manager.get_statistics(dataset)
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print()
    print("=" * 60)
    print("✅ Dataset test passed!")
    print("=" * 60)
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
