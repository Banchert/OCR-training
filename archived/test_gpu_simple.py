"""
🎮 Simple GPU Test
ทดสอบ GPU แบบง่ายและรวดเร็ว
"""

import torch
import time
import sys
from torch.utils.data import Dataset, DataLoader

# Define dataset at module level for Windows multiprocessing
class DummyDataset(Dataset):
    def __init__(self, size=500):
        self.size = size
    
    def __len__(self):
        return self.size
    
    def __getitem__(self, idx):
        return torch.randn(3, 224, 224), idx

def print_header(title):
    print()
    print("=" * 80)
    print(f"  {title}")
    print("=" * 80)
    print()

def test_cuda():
    """ทดสอบ CUDA"""
    print_header("🎮 CUDA Test")
    
    if not torch.cuda.is_available():
        print("❌ CUDA ไม่พร้อมใช้งาน")
        print()
        print("💡 วิธีแก้ไข:")
        print("   1. ติดตั้ง NVIDIA drivers")
        print("   2. ติดตั้ง CUDA toolkit")
        print("   3. ติดตั้ง PyTorch with CUDA:")
        print("      pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")
        print()
        return False
    
    print("✅ CUDA Available")
    print(f"✅ CUDA Version: {torch.version.cuda}")
    print(f"✅ GPU Count: {torch.cuda.device_count()}")
    print()
    
    for i in range(torch.cuda.device_count()):
        props = torch.cuda.get_device_properties(i)
        print(f"GPU {i}: {torch.cuda.get_device_name(i)}")
        print(f"   Total Memory: {props.total_memory / (1024**3):.2f} GB")
        print(f"   Compute Capability: {props.major}.{props.minor}")
        print()
    
    return True

def test_computation():
    """ทดสอบการคำนวณ"""
    print_header("🧮 GPU Computation Test")
    
    device = torch.device("cuda:0")
    
    # Test 1: Matrix Multiplication
    print("Test 1: Matrix Multiplication (2048x2048)")
    
    size = 2048
    a = torch.randn(size, size, device=device)
    b = torch.randn(size, size, device=device)
    
    # Warm-up
    _ = torch.matmul(a, b)
    torch.cuda.synchronize()
    
    # Benchmark
    start = time.time()
    for _ in range(10):
        c = torch.matmul(a, b)
    torch.cuda.synchronize()
    elapsed = time.time() - start
    
    print(f"   Time: {elapsed:.3f} seconds (10 iterations)")
    print(f"   Average: {elapsed/10*1000:.2f} ms per iteration")
    print()
    
    # Test 2: Simple Operations
    print("Test 2: Element-wise Operations")
    
    x = torch.randn(1000, 1000, device=device)
    y = torch.randn(1000, 1000, device=device)
    
    start = time.time()
    for _ in range(100):
        z = torch.relu(x) + y
    torch.cuda.synchronize()
    elapsed = time.time() - start
    
    print(f"   Time: {elapsed:.3f} seconds (100 iterations)")
    print(f"   Average: {elapsed/100*1000:.2f} ms per iteration")
    print()
    
    del a, b, c, x, y, z
    torch.cuda.empty_cache()

def test_mixed_precision():
    """ทดสอบ Mixed Precision"""
    print_header("🎯 Mixed Precision Test")
    
    device = torch.device("cuda:0")
    
    # Simple model
    model = torch.nn.Sequential(
        torch.nn.Linear(1024, 2048),
        torch.nn.ReLU(),
        torch.nn.Linear(2048, 1024),
    ).to(device)
    
    x = torch.randn(64, 1024, device=device)
    y = torch.randn(64, 1024, device=device)
    
    optimizer = torch.optim.Adam(model.parameters())
    criterion = torch.nn.MSELoss()
    
    # Test without AMP
    print("Test 1: Without AMP (FP32)")
    
    start = time.time()
    for _ in range(50):
        optimizer.zero_grad()
        output = model(x)
        loss = criterion(output, y)
        loss.backward()
        optimizer.step()
    torch.cuda.synchronize()
    time_fp32 = time.time() - start
    
    memory_fp32 = torch.cuda.max_memory_allocated(device) / (1024**3)
    torch.cuda.reset_peak_memory_stats(device)
    
    print(f"   Time: {time_fp32:.3f} seconds")
    print(f"   Memory: {memory_fp32:.2f} GB")
    print()
    
    # Test with AMP
    print("Test 2: With AMP (FP16)")
    
    scaler = torch.cuda.amp.GradScaler()
    
    start = time.time()
    for _ in range(50):
        optimizer.zero_grad()
        
        with torch.cuda.amp.autocast():
            output = model(x)
            loss = criterion(output, y)
        
        scaler.scale(loss).backward()
        scaler.step(optimizer)
        scaler.update()
    torch.cuda.synchronize()
    time_fp16 = time.time() - start
    
    memory_fp16 = torch.cuda.max_memory_allocated(device) / (1024**3)
    
    print(f"   Time: {time_fp16:.3f} seconds")
    print(f"   Memory: {memory_fp16:.2f} GB")
    print()
    
    print(f"📊 Improvement:")
    print(f"   Speed: {time_fp32/time_fp16:.2f}x faster")
    print(f"   Memory: {memory_fp32/memory_fp16:.2f}x less")
    print()
    
    del model, x, y
    torch.cuda.empty_cache()

def test_data_loading():
    """ทดสอบ Data Loading"""
    print_header("📦 Data Loading Test")
    
    dataset = DummyDataset()
    
    print("Testing different num_workers:")
    print()
    
    # On Windows, use num_workers=0 to avoid multiprocessing issues
    # On Linux/Mac, you can use [0, 2, 4]
    for num_workers in [0]:
        dataloader = DataLoader(
            dataset,
            batch_size=32,
            num_workers=num_workers,
            pin_memory=True
        )
        
        start = time.time()
        for batch_idx, (x, y) in enumerate(dataloader):
            x = x.cuda(non_blocking=True)
            if batch_idx >= 15:
                break
        elapsed = time.time() - start
        
        print(f"   Workers: {num_workers} | Time: {elapsed:.3f}s | Speed: {15/elapsed:.1f} batches/s")
    
    print(f"   ℹ️  Note: Using num_workers=0 on Windows to avoid multiprocessing issues")
    print()

def show_recommendations():
    """แสดงคำแนะนำ"""
    print_header("💡 Recommendations")
    
    if not torch.cuda.is_available():
        return
    
    props = torch.cuda.get_device_properties(0)
    total_memory_gb = props.total_memory / (1024**3)
    
    print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"Memory: {total_memory_gb:.1f} GB")
    print()
    
    if total_memory_gb >= 24:
        print("✅ Excellent GPU! Recommended settings:")
        print("   - Batch size: 8-16")
        print("   - Model: Qwen2-VL-7B or Qwen2-VL-2B")
        print("   - Mixed precision: Enabled")
    elif total_memory_gb >= 16:
        print("✅ Good GPU! Recommended settings:")
        print("   - Batch size: 4-8")
        print("   - Model: Qwen2-VL-2B")
        print("   - Mixed precision: Enabled")
    elif total_memory_gb >= 8:
        print("⚠️  Moderate GPU. Recommended settings:")
        print("   - Batch size: 2-4")
        print("   - Model: Qwen2-VL-2B")
        print("   - Mixed precision: Required")
        print("   - Gradient checkpointing: Recommended")
    else:
        print("❌ Limited GPU. Recommended settings:")
        print("   - Batch size: 1-2")
        print("   - Model: Qwen2-VL-2B with 4-bit quantization")
        print("   - Mixed precision: Required")
    
    print()
    print("Optimization tips:")
    print("   ✅ Enable cuDNN benchmark: torch.backends.cudnn.benchmark = True")
    print("   ✅ Use pin_memory=True in DataLoader")
    print("   ✅ Use num_workers=4-8 for data loading")
    print("   ✅ Enable AMP for faster training")
    print()

def main():
    """Main function"""
    
    print()
    print("=" * 80)
    print("  🎮 Simple GPU Test")
    print("=" * 80)
    
    # Test CUDA
    if not test_cuda():
        sys.exit(1)
    
    # Enable optimizations
    print_header("⚙️  Enabling Optimizations")
    torch.backends.cudnn.benchmark = True
    torch.backends.cudnn.enabled = True
    print("✅ cuDNN benchmark: Enabled")
    print("✅ cuDNN: Enabled")
    
    # Run tests
    try:
        test_computation()
        test_mixed_precision()
        test_data_loading()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    # Show recommendations
    show_recommendations()
    
    # Summary
    print_header("✅ Test Complete")
    print("GPU is ready for OCR fine-tuning!")
    print()
    print("Next steps:")
    print("   1. python list_models.py")
    print("   2. python check_system_status.py")
    print("   3. python create_sample_dataset.py --num_samples 100")
    print("   4. python train_minimal.py --dataset ./datasets/sample_lao --epochs 3")
    print()

if __name__ == "__main__":
    # Required for Windows multiprocessing
    import multiprocessing
    multiprocessing.freeze_support()
    main()
