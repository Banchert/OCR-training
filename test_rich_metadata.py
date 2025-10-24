"""
Test script for Rich Metadata support
ทดสอบการรองรับ Rich Metadata ใน Dataset
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.dataset_manager import DatasetManager
from src.utils import setup_logging

# Setup logging
setup_logging()

def create_test_dataset_with_metadata():
    """สร้าง test dataset พร้อม metadata"""
    print("=" * 60)
    print("สร้าง Test Dataset พร้อม Rich Metadata")
    print("=" * 60)
    
    # สร้างโฟลเดอร์
    test_dir = Path("test_dataset_metadata")
    (test_dir / "images").mkdir(parents=True, exist_ok=True)
    (test_dir / "labels").mkdir(parents=True, exist_ok=True)
    (test_dir / "metadata").mkdir(parents=True, exist_ok=True)
    
    # ข้อมูลตัวอย่าง
    samples = [
        {
            "text": "ກະ",
            "font": "BaiHyar",
            "style": "clear",
            "test_mode": False
        },
        {
            "text": "ຂະ",
            "font": "PhetsarathOT",
            "style": "blurry",
            "test_mode": False
        },
        {
            "text": "ຄະ",
            "font": "Saysettha",
            "style": "noisy",
            "test_mode": True
        },
        {
            "text": "ງະ",
            "font": "BaiHyar",
            "style": "clear",
            "test_mode": False
        },
        {
            "text": "ຈະ",
            "font": "PhetsarathOT",
            "style": "clear",
            "test_mode": True
        }
    ]
    
    # สร้างไฟล์
    for i, sample in enumerate(samples):
        # สร้างรูปภาพ (dummy)
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new('RGB', (200, 100), color='white')
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.load_default()
            draw.text((50, 30), sample['text'], fill='black', font=font)
        except:
            draw.text((50, 30), sample['text'], fill='black')
        
        image_path = test_dir / "images" / f"sample_{i:03d}.png"
        img.save(image_path)
        
        # สร้าง label
        label_path = test_dir / "labels" / f"sample_{i:03d}.txt"
        with open(label_path, 'w', encoding='utf-8') as f:
            f.write(sample['text'])
        
        # สร้าง metadata
        metadata = {
            **sample,
            "generated_at": datetime.now().isoformat(),
            "language": "lao",
            "difficulty": "easy",
            "source": "synthetic"
        }
        
        metadata_path = test_dir / "metadata" / f"sample_{i:03d}.json"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        print(f"  ✓ Created sample {i}: {sample['text']} ({sample['font']}, {sample['style']})")
    
    print(f"\n✅ Created {len(samples)} samples in {test_dir}/")
    return test_dir


def test_load_dataset_with_metadata(dataset_path):
    """ทดสอบการโหลด dataset พร้อม metadata"""
    print("\n" + "=" * 60)
    print("ทดสอบการโหลด Dataset พร้อม Metadata")
    print("=" * 60)
    
    dm = DatasetManager()
    
    # โหลด dataset
    print(f"\nโหลด dataset จาก: {dataset_path}")
    items = dm.load_dataset(str(dataset_path), use_cache=False)
    
    print(f"\n✅ โหลดสำเร็จ: {len(items)} items")
    
    # แสดงตัวอย่าง
    print("\n" + "-" * 60)
    print("ตัวอย่าง Dataset Items:")
    print("-" * 60)
    
    for i, item in enumerate(items[:3]):
        print(f"\nItem {i+1}:")
        print(f"  Text: {item.text}")
        print(f"  Language: {item.language}")
        print(f"  Font: {item.font}")
        print(f"  Style: {item.style}")
        print(f"  Test Mode: {item.test_mode}")
        print(f"  Generated At: {item.generated_at}")
        print(f"  Metadata Path: {item.metadata_path}")
        if item.metadata:
            print(f"  Full Metadata: {json.dumps(item.metadata, indent=4, ensure_ascii=False)}")
    
    return items


def test_metadata_statistics(items):
    """ทดสอบการดูสถิติ metadata"""
    print("\n" + "=" * 60)
    print("สถิติ Metadata")
    print("=" * 60)
    
    dm = DatasetManager()
    
    # ดูสถิติทั่วไป
    stats = dm.get_statistics(items)
    print("\n📊 General Statistics:")
    print(f"  Total samples: {stats['total_samples']}")
    print(f"  Valid pairs: {stats['valid_pairs']}")
    print(f"  Total size: {stats['total_size_gb']:.4f} GB")
    print(f"  Avg text length: {stats['avg_text_length']:.1f} chars")
    print(f"  Languages: {stats['languages']}")
    
    # ดูสถิติ metadata
    metadata_stats = dm.get_metadata_statistics(items)
    print("\n📊 Metadata Statistics:")
    print(f"  Total items: {metadata_stats['total_items']}")
    print(f"  Items with metadata: {metadata_stats['items_with_metadata']}")
    print(f"  Metadata coverage: {metadata_stats['metadata_coverage']:.1f}%")
    print(f"  Fonts: {metadata_stats['fonts']}")
    print(f"  Styles: {metadata_stats['styles']}")
    print(f"  Test mode count: {metadata_stats['test_mode_count']}")
    print(f"  Metadata fields: {metadata_stats['metadata_fields']}")


def test_filter_by_metadata(items):
    """ทดสอบการกรอง dataset ตาม metadata"""
    print("\n" + "=" * 60)
    print("กรอง Dataset ตาม Metadata")
    print("=" * 60)
    
    # กรองตาม font
    baihyar_items = [item for item in items if item.font == 'BaiHyar']
    print(f"\n🔍 BaiHyar font: {len(baihyar_items)} items")
    for item in baihyar_items:
        print(f"  - {item.text}")
    
    # กรองตาม style
    clear_items = [item for item in items if item.style == 'clear']
    print(f"\n🔍 Clear style: {len(clear_items)} items")
    for item in clear_items:
        print(f"  - {item.text} ({item.font})")
    
    # กรองตาม test_mode
    training_items = [item for item in items if not item.test_mode]
    test_items = [item for item in items if item.test_mode]
    print(f"\n🔍 Training items: {len(training_items)}")
    print(f"🔍 Test items: {len(test_items)}")
    
    # กรองแบบซับซ้อน
    filtered = [
        item for item in items
        if item.font == 'BaiHyar' and item.style == 'clear' and not item.test_mode
    ]
    print(f"\n🔍 Filtered (BaiHyar + clear + not test): {len(filtered)} items")
    for item in filtered:
        print(f"  - {item.text}")


def test_backward_compatibility():
    """ทดสอบ backward compatibility (dataset แบบเก่า)"""
    print("\n" + "=" * 60)
    print("ทดสอบ Backward Compatibility")
    print("=" * 60)
    
    # สร้าง dataset แบบเก่า (ไม่มี metadata)
    old_dir = Path("test_dataset_old")
    (old_dir / "images").mkdir(parents=True, exist_ok=True)
    (old_dir / "labels").mkdir(parents=True, exist_ok=True)
    
    # สร้างตัวอย่าง
    from PIL import Image, ImageDraw
    for i in range(3):
        img = Image.new('RGB', (200, 100), color='white')
        draw = ImageDraw.Draw(img)
        text = f"Text{i}"
        draw.text((50, 30), text, fill='black')
        
        img.save(old_dir / "images" / f"old_{i}.png")
        
        with open(old_dir / "labels" / f"old_{i}.txt", 'w', encoding='utf-8') as f:
            f.write(text)
    
    print(f"\n✓ Created old-style dataset in {old_dir}/")
    
    # โหลด dataset
    dm = DatasetManager()
    items = dm.load_dataset(str(old_dir), use_cache=False)
    
    print(f"\n✅ โหลดสำเร็จ: {len(items)} items")
    
    # ตรวจสอบว่า metadata เป็น None
    print("\nตรวจสอบ metadata fields:")
    for i, item in enumerate(items):
        print(f"  Item {i+1}:")
        print(f"    Text: {item.text}")
        print(f"    Metadata: {item.metadata}")
        print(f"    Font: {item.font}")
        print(f"    Style: {item.style}")
        assert item.metadata is None, "Metadata should be None for old dataset"
        assert item.font is None, "Font should be None for old dataset"
    
    print("\n✅ Backward compatibility test passed!")


def main():
    """Main test function"""
    print("\n" + "=" * 60)
    print("🧪 RICH METADATA TEST SUITE")
    print("=" * 60)
    
    try:
        # Test 1: สร้าง dataset พร้อม metadata
        test_dir = create_test_dataset_with_metadata()
        
        # Test 2: โหลด dataset
        items = test_load_dataset_with_metadata(test_dir)
        
        # Test 3: ดูสถิติ metadata
        test_metadata_statistics(items)
        
        # Test 4: กรอง dataset
        test_filter_by_metadata(items)
        
        # Test 5: Backward compatibility
        test_backward_compatibility()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        print("\n🎉 Rich Metadata support is working correctly!")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
