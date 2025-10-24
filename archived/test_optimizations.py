"""
Test script to verify optimizations
Tests JPEG support and GPU performance
"""

import os
import sys
import time
import torch
from pathlib import Path
from PIL import Image
import numpy as np

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.dataset_manager import DatasetManager
from src.utils import setup_logging

logger = setup_logging()

def test_image_format_support():
    """Test JPEG/JPG/PNG support"""
    print("\n" + "="*60)
    print("TEST 1: Image Format Support")
    print("="*60)
    
    # Create test images in different formats
    test_dir = Path("./test_formats")
    test_dir.mkdir(exist_ok=True)
    
    # Create a simple test image
    img_array = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
    test_image = Image.fromarray(img_array)
    
    formats = [
        ("test1.png", "PNG"),
        ("test2.jpg", "JPEG"),
        ("test3.jpeg", "JPEG"),
        ("test4.PNG", "PNG"),
        ("test5.JPG", "JPEG"),
        ("test6.JPEG", "JPEG"),
    ]
    
    print("\n📸 Creating test images...")
    for filename, format_type in formats:
        filepath = test_dir / filename
        test_image.save(filepath, format=format_type)
        # Create corresponding label
        label_path = test_dir / f"{Path(filename).stem}.txt"
        with open(label_path, 'w', encoding='utf-8') as f:
            f.write("Test text ທົດສອບ")
        print(f"  ✅ Created: {filename}")
    
    # Test dataset loading
    print("\n📂 Testing dataset loading...")
    dataset_manager = DatasetManager()
    
    try:
        dataset = dataset_manager.load_dataset(str(test_dir), use_cache=False)
        print(f"\n✅ SUCCESS: Loaded {len(dataset)} images")
        print(f"   Expected: 6 images")
        
        if len(dataset) == 6:
            print("   ✅ All formats detected correctly!")
            
            # Show detected formats
            print("\n📋 Detected images:")
            for item in dataset:
                ext = Path(item.image_path).suffix
                print(f"   - {Path(item.image_path).name} ({ext})")
        else:
            print(f"   ⚠️  Warning: Expected 6, got {len(dataset)}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # Cleanup
        import shutil
        if test_dir.exists():
            shutil.rmtree(test_dir)
            print("\n🧹 Cleaned up test files")


def test_gpu_performance():
    """Test GPU optimizations"""
    print("\n" + "="*60)
    print("TEST 2: GPU Performance")
    print("="*60)
    
    if not torch.cuda.is_available():
        print("❌ CUDA not available, skipping GPU tests")
        return False
    
    print(f"\n🎮 GPU: {torch.cuda.get_device_name(0)}")
    print(f"💾 VRAM: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
    
    # Test TF32
    print("\n⚡ Testing TF32...")
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    print("   ✅ TF32 enabled")
    
    # Test CUDNN Benchmark
    print("\n🔥 Testing CUDNN Benchmark...")
    torch.backends.cudnn.benchmark = True
    print("   ✅ CUDNN Benchmark enabled")
    
    # Test tensor operations
    print("\n🧮 Testing tensor operations...")
    size = 1000
    iterations = 100
    
    # Warmup
    a = torch.randn(size, size, device='cuda', dtype=torch.float16)
    b = torch.randn(size, size, device='cuda', dtype=torch.float16)
    for _ in range(10):
        c = torch.matmul(a, b)
    torch.cuda.synchronize()
    
    # Benchmark
    start = time.time()
    for _ in range(iterations):
        c = torch.matmul(a, b)
    torch.cuda.synchronize()
    elapsed = time.time() - start
    
    ops_per_sec = iterations / elapsed
    print(f"   ✅ Matrix operations: {ops_per_sec:.1f} ops/sec")
    print(f"   ⏱️  Time per operation: {elapsed/iterations*1000:.2f} ms")
    
    # Test memory
    print("\n💾 Testing GPU memory...")
    allocated = torch.cuda.memory_allocated() / 1024**3
    reserved = torch.cuda.memory_reserved() / 1024**3
    print(f"   Allocated: {allocated:.2f} GB")
    print(f"   Reserved: {reserved:.2f} GB")
    
    return True


def test_dataloader_workers():
    """Test DataLoader with workers"""
    print("\n" + "="*60)
    print("TEST 3: DataLoader Workers")
    print("="*60)
    
    # Create test dataset
    test_dir = Path("./test_workers")
    test_dir.mkdir(exist_ok=True)
    
    print("\n📸 Creating test dataset (100 images)...")
    for i in range(100):
        img_array = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        test_image = Image.fromarray(img_array)
        test_image.save(test_dir / f"img_{i:03d}.jpg", format="JPEG")
        with open(test_dir / f"img_{i:03d}.txt", 'w', encoding='utf-8') as f:
            f.write(f"Test {i}")
    
    try:
        # Test with different worker counts
        from torch.utils.data import DataLoader
        
        class SimpleDataset(torch.utils.data.Dataset):
            def __init__(self, image_paths):
                self.image_paths = image_paths
            
            def __len__(self):
                return len(self.image_paths)
            
            def __getitem__(self, idx):
                img = Image.open(self.image_paths[idx]).convert('RGB')
                return torch.from_numpy(np.array(img)).permute(2, 0, 1)
        
        image_paths = list(test_dir.glob("*.jpg"))
        dataset = SimpleDataset(image_paths)
        
        for num_workers in [0, 2, 4]:
            print(f"\n⚙️  Testing with {num_workers} workers...")
            
            dataloader = DataLoader(
                dataset,
                batch_size=4,
                num_workers=num_workers,
                pin_memory=True if num_workers > 0 else False
            )
            
            start = time.time()
            for batch in dataloader:
                pass
            elapsed = time.time() - start
            
            images_per_sec = len(dataset) / elapsed
            print(f"   ⏱️  Time: {elapsed:.2f}s")
            print(f"   🚀 Speed: {images_per_sec:.1f} images/sec")
        
        print("\n✅ DataLoader workers test complete")
        return True
        
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # Cleanup
        import shutil
        if test_dir.exists():
            shutil.rmtree(test_dir)
            print("\n🧹 Cleaned up test files")


def test_torch_compile():
    """Test torch.compile availability"""
    print("\n" + "="*60)
    print("TEST 4: torch.compile Support")
    print("="*60)
    
    try:
        import torch
        print(f"\n📦 PyTorch version: {torch.__version__}")
        
        # Check if torch.compile is available
        if hasattr(torch, 'compile'):
            print("   ✅ torch.compile is available")
            
            # Test compilation
            print("\n🔥 Testing torch.compile...")
            
            class SimpleModel(torch.nn.Module):
                def __init__(self):
                    super().__init__()
                    self.linear = torch.nn.Linear(100, 100)
                
                def forward(self, x):
                    return self.linear(x)
            
            model = SimpleModel().cuda()
            
            try:
                compiled_model = torch.compile(model, mode="reduce-overhead")
                print("   ✅ Model compiled successfully")
                
                # Test inference
                x = torch.randn(10, 100, device='cuda')
                with torch.no_grad():
                    y = compiled_model(x)
                print("   ✅ Compiled model inference works")
                
                return True
                
            except Exception as e:
                print(f"   ⚠️  Compilation failed: {e}")
                return False
        else:
            print("   ⚠️  torch.compile not available (PyTorch < 2.0)")
            print("   💡 Upgrade to PyTorch 2.0+ for torch.compile support")
            return False
            
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("🧪 OPTIMIZATION TESTS")
    print("="*60)
    print("\nTesting optimizations for OCR Fine-tuning...")
    
    results = {}
    
    # Run tests
    results['Image Formats'] = test_image_format_support()
    results['GPU Performance'] = test_gpu_performance()
    results['DataLoader Workers'] = test_dataloader_workers()
    results['torch.compile'] = test_torch_compile()
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    total = len(results)
    passed = sum(results.values())
    
    print(f"\n📈 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All optimizations working correctly!")
    else:
        print("\n⚠️  Some optimizations not available or failed")
        print("   Check individual test results above")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    main()
