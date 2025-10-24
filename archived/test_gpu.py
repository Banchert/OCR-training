"""
🎮 GPU Performance Test
ทดสอบประสิทธิภาพ GPU และความสามารถในการทำงานแบบ parallel
"""

import torch
import time
import numpy as np
from pathlib import Path
import sys

def print_header(title):
    """พิมพ์หัวข้อ"""
    print()
    print("=" * 80)
    print(f"  {title}")
    print("=" * 80)
    print()

def check_gpu_availability():
    """ตรวจสอบ GPU"""
    print_header("🎮 GPU Availability Check")
    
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
    print(f"✅ cuDNN Version: {torch.backends.cudnn.version()}")
    print(f"✅ GPU Count: {torch.cuda.device_count()}")
    print()
    
    return True

def show_gpu_info():
    """แสดงข้อมูล GPU"""
    print_header("📊 GPU Information")
    
    device_count = torch.cuda.device_count()
    
    for i in range(device_count):
        props = torch.cuda.get_device_properties(i)
        
        print(f"GPU {i}: {torch.cuda.get_device_name(i)}")
        print(f"   Compute Capability: {props.major}.{props.minor}")
        print(f"   Total Memory: {props.total_memory / (1024**3):.2f} GB")
        print(f"   Multi Processors: {props.multi_processor_count}")
        
        # Memory info
        allocated = torch.cuda.memory_allocated(i) / (1024**3)
        reserved = torch.cuda.memory_reserved(i) / (1024**3)
        free = (props.total_memory - torch.cuda.memory_reserved(i)) / (1024**3)
        
        print(f"   Memory Allocated: {allocated:.2f} GB")
        print(f"   Memory Reserved: {reserved:.2f} GB")
        print(f"   Memory Free: {free:.2f} GB")
        print()

def test_gpu_computation():
    """ทดสอบการคำนวณบน GPU"""
    print_header("🧮 GPU Computation Test")
    
    device = torch.device("cuda:0")
    
    # ทดสอบ 1: Matrix Multiplication
    print("Test 1: Matrix Multiplication (4096x4096)")
    
    size = 4096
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
    print(f"   Average: {elapsed/10:.3f} seconds per iteration")
    print(f"   TFLOPS: {(2 * size**3 * 10) / (elapsed * 1e12):.2f}")
    print()
    
    # ทดสอบ 2: Convolution
    print("Test 2: 2D Convolution (Batch=32, Channels=256)")
    
    batch_size = 32
    channels = 256
    height, width = 224, 224
    
    x = torch.randn(batch_size, channels, height, width, device=device)
    conv = torch.nn.Conv2d(channels, channels, kernel_size=3, padding=1).to(device)
    
    # Warm-up
    _ = conv(x)
    torch.cuda.synchronize()
    
    # Benchmark
    start = time.time()
    for _ in range(100):
        y = conv(x)
    torch.cuda.synchronize()
    elapsed = time.time() - start
    
    print(f"   Time: {elapsed:.3f} seconds (100 iterations)")
    print(f"   Average: {elapsed/100*1000:.2f} ms per iteration")
    print(f"   Throughput: {batch_size * 100 / elapsed:.1f} images/second")
    print()
    
    # ทดสอบ 3: Element-wise Operations
    print("Test 3: Element-wise Operations (ReLU + Add)")
    
    size = (1024, 1024, 256)
    a = torch.randn(size, device=device)
    b = torch.randn(size, device=device)
    
    # Warm-up
    _ = torch.relu(a) + b
    torch.cuda.synchronize()
    
    # Benchmark
    start = time.time()
    for _ in range(1000):
        c = torch.relu(a) + b
    torch.cuda.synchronize()
    elapsed = time.time() - start
    
    print(f"   Time: {elapsed:.3f} seconds (1000 iterations)")
    print(f"   Average: {elapsed/1000*1000:.2f} ms per iteration")
    print()
    
    # Clean up
    del a, b, c, x, y, conv
    torch.cuda.empty_cache()

def test_multi_gpu():
    """ทดสอบ Multi-GPU"""
    print_header("🔀 Multi-GPU Test")
    
    device_count = torch.cuda.device_count()
    
    if device_count < 2:
        print("⚠️  มี GPU เพียง 1 ตัว - ข้ามการทดสอบ Multi-GPU")
        print()
        return
    
    print(f"✅ พบ {device_count} GPUs")
    print()
    
    # ทดสอบ DataParallel
    print("Test: DataParallel")
    
    class SimpleModel(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.fc1 = torch.nn.Linear(1024, 2048)
            self.fc2 = torch.nn.Linear(2048, 1024)
            self.fc3 = torch.nn.Linear(1024, 512)
        
        def forward(self, x):
            x = torch.relu(self.fc1(x))
            x = torch.relu(self.fc2(x))
            x = self.fc3(x)
            return x
    
    # Single GPU
    model_single = SimpleModel().cuda()
    x = torch.randn(128, 1024).cuda()
    
    start = time.time()
    for _ in range(100):
        _ = model_single(x)
    torch.cuda.synchronize()
    time_single = time.time() - start
    
    print(f"   Single GPU: {time_single:.3f} seconds")
    
    # Multi GPU
    model_multi = torch.nn.DataParallel(SimpleModel()).cuda()
    
    start = time.time()
    for _ in range(100):
        _ = model_multi(x)
    torch.cuda.synchronize()
    time_multi = time.time() - start
    
    print(f"   Multi GPU: {time_multi:.3f} seconds")
    print(f"   Speedup: {time_single/time_multi:.2f}x")
    print()
    
    del model_single, model_multi, x
    torch.cuda.empty_cache()

def test_memory_bandwidth():
    """ทดสอบ Memory Bandwidth"""
    print_header("💾 Memory Bandwidth Test")
    
    device = torch.device("cuda:0")
    
    # ทดสอบ Host to Device
    print("Test 1: Host to Device Transfer")
    
    size_mb = 1024  # 1 GB
    data_cpu = torch.randn(size_mb * 1024 * 1024 // 4)  # float32 = 4 bytes
    
    start = time.time()
    data_gpu = data_cpu.to(device)
    torch.cuda.synchronize()
    elapsed = time.time() - start
    
    bandwidth = size_mb / elapsed / 1024  # GB/s
    print(f"   Size: {size_mb} MB")
    print(f"   Time: {elapsed:.3f} seconds")
    print(f"   Bandwidth: {bandwidth:.2f} GB/s")
    print()
    
    # ทดสอบ Device to Host
    print("Test 2: Device to Host Transfer")
    
    start = time.time()
    data_cpu2 = data_gpu.cpu()
    torch.cuda.synchronize()
    elapsed = time.time() - start
    
    bandwidth = size_mb / elapsed / 1024  # GB/s
    print(f"   Size: {size_mb} MB")
    print(f"   Time: {elapsed:.3f} seconds")
    print(f"   Bandwidth: {bandwidth:.2f} GB/s")
    print()
    
    # ทดสอบ Device to Device
    print("Test 3: Device to Device Copy")
    
    start = time.time()
    data_gpu2 = data_gpu.clone()
    torch.cuda.synchronize()
    elapsed = time.time() - start
    
    bandwidth = size_mb / elapsed / 1024  # GB/s
    print(f"   Size: {size_mb} MB")
    print(f"   Time: {elapsed:.3f} seconds")
    print(f"   Bandwidth: {bandwidth:.2f} GB/s")
    print()
    
    del data_cpu, data_cpu2, data_gpu, data_gpu2
    torch.cuda.empty_cache()

def test_mixed_precision():
    """ทดสอบ Mixed Precision Training"""
    print_header("🎯 Mixed Precision Test")
    
    device = torch.device("cuda:0")
    
    # ตรวจสอบว่ารองรับ AMP หรือไม่
    if not torch.cuda.is_available():
        print("❌ CUDA ไม่พร้อมใช้งาน")
        return
    
    print("✅ Testing Automatic Mixed Precision (AMP)")
    print()
    
    class TestModel(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.layers = torch.nn.Sequential(
                torch.nn.Linear(1024, 2048),
                torch.nn.ReLU(),
                torch.nn.Linear(2048, 2048),
                torch.nn.ReLU(),
                torch.nn.Linear(2048, 1024),
            )
        
        def forward(self, x):
            return self.layers(x)
    
    model = TestModel().to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
    criterion = torch.nn.MSELoss()
    
    # Test without AMP
    print("Test 1: Without AMP (FP32)")
    
    x = torch.randn(128, 1024, device=device)
    y = torch.randn(128, 1024, device=device)
    
    start = time.time()
    for _ in range(100):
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
    for _ in range(100):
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
    
    del model, optimizer, x, y
    torch.cuda.empty_cache()

def test_parallel_data_loading():
    """ทดสอบ Parallel Data Loading"""
    print_header("📦 Parallel Data Loading Test")
    
    from torch.utils.data import Dataset, DataLoader
    
    class DummyDataset(Dataset):
        def __init__(self, size=1000):
            self.size = size
        
        def __len__(self):
            return self.size
        
        def __getitem__(self, idx):
            # Simulate some processing
            x = torch.randn(3, 224, 224)
            y = torch.randint(0, 1000, (1,)).item()
            return x, y
    
    dataset = DummyDataset(1000)
    
    # Test with different num_workers
    for num_workers in [0, 2, 4, 8]:
        dataloader = DataLoader(
            dataset,
            batch_size=32,
            num_workers=num_workers,
            pin_memory=True
        )
        
        start = time.time()
        for batch_idx, (x, y) in enumerate(dataloader):
            x = x.cuda(non_blocking=True)
            y = y.cuda(non_blocking=True)
            
            if batch_idx >= 30:  # Test 30 batches
                break
        
        elapsed = time.time() - start
        
        print(f"   Workers: {num_workers:2d} | Time: {elapsed:.3f}s | Speed: {30/elapsed:.1f} batches/s")
    
    print()

def benchmark_model_inference():
    """ทดสอบ Model Inference Speed"""
    print_header("⚡ Model Inference Benchmark")
    
    device = torch.device("cuda:0")
    
    print("Testing Vision Transformer-like model")
    print()
    
    class VisionModel(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.conv1 = torch.nn.Conv2d(3, 64, 7, stride=2, padding=3)
            self.conv2 = torch.nn.Conv2d(64, 128, 3, padding=1)
            self.conv3 = torch.nn.Conv2d(128, 256, 3, padding=1)
            self.pool = torch.nn.AdaptiveAvgPool2d((1, 1))
            self.fc = torch.nn.Linear(256, 1000)
        
        def forward(self, x):
            x = torch.relu(self.conv1(x))
            x = torch.relu(self.conv2(x))
            x = torch.relu(self.conv3(x))
            x = self.pool(x)
            x = x.view(x.size(0), -1)
            x = self.fc(x)
            return x
    
    model = VisionModel().to(device).eval()
    
    # Test different batch sizes
    batch_sizes = [1, 4, 8, 16, 32]
    
    print("Batch Size | Time (ms) | Throughput (img/s)")
    print("-" * 50)
    
    for batch_size in batch_sizes:
        x = torch.randn(batch_size, 3, 224, 224, device=device)
        
        # Warm-up
        with torch.no_grad():
            for _ in range(10):
                _ = model(x)
        torch.cuda.synchronize()
        
        # Benchmark
        start = time.time()
        with torch.no_grad():
            for _ in range(100):
                _ = model(x)
        torch.cuda.synchronize()
        elapsed = time.time() - start
        
        time_per_batch = elapsed / 100 * 1000  # ms
        throughput = batch_size * 100 / elapsed
        
        print(f"{batch_size:10d} | {time_per_batch:9.2f} | {throughput:18.1f}")
    
    print()
    
    del model, x
    torch.cuda.empty_cache()

def show_recommendations():
    """แสดงคำแนะนำ"""
    print_header("💡 Recommendations for OCR Fine-tuning")
    
    props = torch.cuda.get_device_properties(0)
    total_memory_gb = props.total_memory / (1024**3)
    
    print("Based on your GPU:")
    print()
    
    if total_memory_gb >= 24:
        print("✅ GPU Memory: Excellent (24+ GB)")
        print("   Recommended settings:")
        print("   - Batch size: 8-16")
        print("   - Model: Qwen2-VL-7B or Qwen2-VL-2B")
        print("   - Mixed precision: Enabled")
        print("   - Gradient checkpointing: Optional")
    elif total_memory_gb >= 16:
        print("✅ GPU Memory: Good (16-24 GB)")
        print("   Recommended settings:")
        print("   - Batch size: 4-8")
        print("   - Model: Qwen2-VL-2B")
        print("   - Mixed precision: Enabled")
        print("   - Gradient checkpointing: Recommended")
    elif total_memory_gb >= 8:
        print("⚠️  GPU Memory: Moderate (8-16 GB)")
        print("   Recommended settings:")
        print("   - Batch size: 2-4")
        print("   - Model: Qwen2-VL-2B")
        print("   - Mixed precision: Required")
        print("   - Gradient checkpointing: Required")
        print("   - 4-bit quantization: Recommended")
    else:
        print("❌ GPU Memory: Limited (< 8 GB)")
        print("   Recommended settings:")
        print("   - Batch size: 1-2")
        print("   - Model: Qwen2-VL-2B with 4-bit quantization")
        print("   - Mixed precision: Required")
        print("   - Gradient checkpointing: Required")
        print("   - Consider using smaller input resolution")
    
    print()
    print("Optimization tips:")
    print("   ✅ Use pin_memory=True in DataLoader")
    print("   ✅ Use num_workers=4-8 for data loading")
    print("   ✅ Enable torch.backends.cudnn.benchmark = True")
    print("   ✅ Use gradient accumulation for larger effective batch size")
    print("   ✅ Clear cache regularly: torch.cuda.empty_cache()")
    print()

def main():
    """Main function"""
    
    print()
    print("=" * 80)
    print("  🎮 GPU Performance Test Suite")
    print("=" * 80)
    
    # 1. Check GPU
    if not check_gpu_availability():
        sys.exit(1)
    
    # 2. Show GPU info
    show_gpu_info()
    
    # 3. Enable optimizations
    print_header("⚙️  Enabling Optimizations")
    torch.backends.cudnn.benchmark = True
    torch.backends.cudnn.enabled = True
    print("✅ cuDNN benchmark: Enabled")
    print("✅ cuDNN: Enabled")
    print()
    
    # 4. Run tests
    try:
        test_gpu_computation()
        test_memory_bandwidth()
        test_mixed_precision()
        test_parallel_data_loading()
        benchmark_model_inference()
        
        if torch.cuda.device_count() > 1:
            test_multi_gpu()
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
    
    # 5. Show recommendations
    show_recommendations()
    
    # 6. Final summary
    print_header("✅ Test Complete")
    
    print("GPU is ready for OCR fine-tuning!")
    print()
    print("Next steps:")
    print("   1. python create_sample_dataset.py --num_samples 100")
    print("   2. python train_minimal.py --dataset ./datasets/sample_lao --epochs 3")
    print()

if __name__ == "__main__":
    main()
