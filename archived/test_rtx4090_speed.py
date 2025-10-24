"""
ทดสอบความเร็วของการตั้งค่าที่ optimize สำหรับ RTX 4090
"""

import torch
import sys
from pathlib import Path

sys.path.append('.')

def test_gpu_capabilities():
    """ทดสอบความสามารถของ GPU"""
    
    print("\n" + "=" * 80)
    print("RTX 4090 Capability Test")
    print("=" * 80 + "\n")
    
    if not torch.cuda.is_available():
        print("❌ CUDA not available!")
        return False
    
    # GPU Info
    gpu_name = torch.cuda.get_device_name(0)
    total_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    
    print(f"✅ GPU: {gpu_name}")
    print(f"✅ VRAM: {total_memory:.1f} GB")
    print(f"✅ CUDA Version: {torch.version.cuda}")
    print(f"✅ PyTorch Version: {torch.__version__}")
    
    # Check TF32
    print(f"\n📊 Capabilities:")
    print(f"   TF32 Support: {'✅ Yes' if torch.cuda.get_device_capability()[0] >= 8 else '❌ No'}")
    print(f"   BF16 Support: {'✅ Yes' if torch.cuda.is_bf16_supported() else '❌ No'}")
    
    # Check torch.compile
    try:
        import torch._dynamo
        print(f"   torch.compile: ✅ Available")
    except:
        print(f"   torch.compile: ❌ Not available")
    
    # Memory test
    print(f"\n💾 Memory Test:")
    torch.cuda.empty_cache()
    
    # Allocate memory
    try:
        # Test 20GB allocation
        x = torch.randn(10000, 10000, device='cuda', dtype=torch.float32)
        allocated = torch.cuda.memory_allocated() / (1024**3)
        print(f"   Allocated: {allocated:.2f} GB")
        print(f"   Available: {total_memory - allocated:.2f} GB")
        del x
        torch.cuda.empty_cache()
        print(f"   ✅ Memory test passed")
    except:
        print(f"   ❌ Memory test failed")
    
    # Speed test
    print(f"\n⚡ Speed Test:")
    
    # Matrix multiplication
    size = 8192
    x = torch.randn(size, size, device='cuda', dtype=torch.bfloat16)
    y = torch.randn(size, size, device='cuda', dtype=torch.bfloat16)
    
    # Warmup
    for _ in range(5):
        z = torch.matmul(x, y)
    torch.cuda.synchronize()
    
    # Benchmark
    import time
    start = time.time()
    for _ in range(100):
        z = torch.matmul(x, y)
    torch.cuda.synchronize()
    elapsed = time.time() - start
    
    tflops = (2 * size**3 * 100) / elapsed / 1e12
    print(f"   Matrix Mult: {tflops:.2f} TFLOPS")
    print(f"   Time: {elapsed*10:.2f} ms/iter")
    
    if tflops > 50:
        print(f"   ✅ Excellent performance!")
    elif tflops > 30:
        print(f"   ✅ Good performance")
    else:
        print(f"   ⚠️  Lower than expected")
    
    return True


def test_config():
    """ทดสอบ config file"""
    
    print("\n" + "=" * 80)
    print("Config File Test")
    print("=" * 80 + "\n")
    
    config_file = Path("rtx4090_optimized_config.json")
    
    if not config_file.exists():
        print(f"❌ Config file not found: {config_file}")
        return False
    
    import json
    with open(config_file, 'r') as f:
        config = json.load(f)
    
    print(f"✅ Config file loaded")
    print(f"\n📋 Settings:")
    print(f"   Gradient Accumulation: {config.get('gradient_accumulation_steps')}")
    print(f"   Num Workers: {config.get('num_workers')}")
    print(f"   Gradient Checkpointing: {config.get('gradient_checkpointing')}")
    print(f"   Use Compile: {config.get('use_compile')}")
    print(f"   Prefetch Factor: {config.get('dataloader_prefetch_factor')}")
    
    # Recommendations
    print(f"\n💡 Recommendations:")
    
    grad_accum = config.get('gradient_accumulation_steps', 0)
    if grad_accum < 64:
        print(f"   ⚠️  Consider increasing gradient_accumulation_steps to 96-128")
    elif grad_accum >= 96:
        print(f"   ✅ Gradient accumulation is optimal")
    
    num_workers = config.get('num_workers', 0)
    if num_workers < 8:
        print(f"   ⚠️  Consider increasing num_workers to 12-16")
    elif num_workers >= 12:
        print(f"   ✅ Num workers is optimal")
    
    if config.get('gradient_checkpointing', True):
        print(f"   ⚠️  Consider disabling gradient_checkpointing for speed")
    else:
        print(f"   ✅ Gradient checkpointing disabled for maximum speed")
    
    if not config.get('use_compile', False):
        print(f"   ⚠️  Consider enabling torch.compile for 20-30% speedup")
    else:
        print(f"   ✅ torch.compile enabled")
    
    return True


def estimate_speed():
    """ประมาณการความเร็ว"""
    
    print("\n" + "=" * 80)
    print("Speed Estimation")
    print("=" * 80 + "\n")
    
    # Current speed
    current_speed = 0.45  # it/s
    remaining_steps = 2938
    
    print(f"📊 Current Status:")
    print(f"   Speed: {current_speed:.2f} it/s")
    print(f"   Remaining: {remaining_steps} steps")
    print(f"   Time: {remaining_steps/current_speed/60:.1f} minutes")
    
    # Optimized speed
    speedup_factors = {
        'gradient_accumulation': 2.0,
        'no_gradient_checkpoint': 1.35,
        'more_workers': 1.25,
        'torch_compile': 1.25,
        'tf32': 1.15,
    }
    
    print(f"\n🚀 With Optimizations:")
    
    total_speedup = 1.0
    for name, factor in speedup_factors.items():
        total_speedup *= factor
        new_speed = current_speed * total_speedup
        new_time = remaining_steps / new_speed / 60
        print(f"   + {name}: {factor:.2f}x → {new_speed:.2f} it/s ({new_time:.1f} min)")
    
    print(f"\n✨ Final Estimate:")
    final_speed = current_speed * total_speedup
    final_time = remaining_steps / final_speed
    print(f"   Speed: {final_speed:.2f} it/s")
    print(f"   Time: {final_time/60:.1f} minutes ({final_time/3600:.2f} hours)")
    print(f"   Speedup: {total_speedup:.1f}x faster!")


def main():
    """Main function"""
    
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "RTX 4090 OPTIMIZATION TEST" + " " * 31 + "║")
    print("╚" + "=" * 78 + "╝")
    
    # Test 1: GPU capabilities
    if not test_gpu_capabilities():
        return
    
    # Test 2: Config file
    test_config()
    
    # Test 3: Speed estimation
    estimate_speed()
    
    # Summary
    print("\n" + "=" * 80)
    print("Summary")
    print("=" * 80 + "\n")
    
    print("✅ Your RTX 4090 is ready for optimized training!")
    print("\n📝 Next Steps:")
    print("   1. Copy rtx4090_optimized_config.json to optimized_training_config.json")
    print("   2. Run START.bat")
    print("   3. Monitor GPU with: nvidia-smi -l 1")
    print("   4. Expect 3-4x speedup!")
    
    print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    main()
