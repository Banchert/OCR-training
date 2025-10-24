"""
Performance Test Script
ทดสอบประสิทธิภาพของระบบ optimized training
"""

import time
import requests
import json
from pathlib import Path
import psutil
# import GPUtil  # Optional

def test_system_resources():
    """ทดสอบทรัพยากรระบบ"""
    
    print("🔍 System Resources Test")
    print("=" * 40)
    
    # CPU Test
    cpu_count = psutil.cpu_count()
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    
    print(f"💻 CPU:")
    print(f"   Cores: {cpu_count}")
    print(f"   Usage: {cpu_percent}%")
    print(f"   Memory: {memory.used/1024**3:.1f}GB / {memory.total/1024**3:.1f}GB ({memory.percent}%)")
    
    # GPU Test (simplified)
    try:
        import torch
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
            print(f"🎮 GPU:")
            print(f"   Name: {gpu_name}")
            print(f"   Memory: {gpu_memory:.1f}GB")
            print(f"   CUDA Available: ✅")
        else:
            print("🎮 GPU: CUDA not available")
    except:
        print("🎮 GPU: PyTorch not available")
    
    return {
        'cpu_cores': cpu_count,
        'cpu_usage': cpu_percent,
        'memory_usage': memory.percent,
        'gpu_available': torch.cuda.is_available() if 'torch' in locals() else False
    }

def test_gradio_connection():
    """ทดสอบการเชื่อมต่อ Gradio"""
    
    print(f"\n🌐 Gradio Connection Test")
    print("=" * 40)
    
    ports = [7860, 7861, 7862]
    working_port = None
    
    for port in ports:
        try:
            url = f"http://127.0.0.1:{port}"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                working_port = port
                print(f"   ✅ Connected to port {port}")
                break
        except:
            print(f"   ❌ Port {port} not responding")
    
    if working_port:
        print(f"   🎯 Active URL: http://127.0.0.1:{working_port}")
        return working_port
    else:
        print(f"   ❌ No Gradio server found")
        return None

def test_optimized_config():
    """ทดสอบ optimized configuration"""
    
    print(f"\n⚙️ Optimized Config Test")
    print("=" * 40)
    
    config_file = Path("optimized_training_config.json")
    
    if not config_file.exists():
        print("   ❌ Optimized config not found")
        return False
    
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        # Check key optimizations
        optimizations = {
            'fp16': config.get('fp16', False),
            'compile_model': config.get('compile_model', False),
            'dataloader_num_workers': config.get('dataloader_num_workers', 0),
            'gradient_accumulation_steps': config.get('gradient_accumulation_steps', 1),
            'optim': config.get('optim', 'adamw_hf'),
            'dataloader_pin_memory': config.get('dataloader_pin_memory', False)
        }
        
        print("   📊 Optimization Settings:")
        for key, value in optimizations.items():
            status = "✅" if value else "❌"
            if key == 'dataloader_num_workers':
                status = "✅" if value > 0 else "❌"
            elif key == 'gradient_accumulation_steps':
                status = "✅" if value > 1 else "❌"
            elif key == 'optim':
                status = "✅" if 'fused' in str(value) else "⚠️"
            
            print(f"     {status} {key}: {value}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error reading config: {e}")
        return False

def test_resume_detection():
    """ทดสอบการตรวจจับ resume training"""
    
    print(f"\n🔄 Resume Detection Test")
    print("=" * 40)
    
    state_file = Path("training_states/current_training.json")
    
    if not state_file.exists():
        print("   ❌ No resume state found")
        return False
    
    try:
        with open(state_file, 'r', encoding='utf-8') as f:
            state = json.load(f)
        
        experiment = state.get('experiment_name', 'Unknown')
        step = state.get('step', 0)
        total_steps = state.get('total_steps', 0)
        progress = state.get('progress_percent', 0)
        
        print(f"   ✅ Resume state detected:")
        print(f"     Experiment: {experiment}")
        print(f"     Progress: {progress:.1f}% ({step}/{total_steps})")
        print(f"     Checkpoint: {state.get('checkpoint_path', 'Unknown')}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error reading resume state: {e}")
        return False

def estimate_performance_improvement():
    """ประเมินการปรับปรุงประสิทธิภาพ"""
    
    print(f"\n📈 Performance Estimation")
    print("=" * 40)
    
    # Read optimized config
    config_file = Path("optimized_training_config.json")
    if not config_file.exists():
        print("   ❌ Cannot estimate - no optimized config")
        return
    
    with open(config_file, 'r') as f:
        config = json.load(f)
    
    # Calculate expected improvements
    improvements = []
    
    if config.get('fp16'):
        improvements.append(("Mixed Precision (fp16)", 1.4))  # 40% improvement
    
    if config.get('dataloader_num_workers', 0) > 8:
        improvements.append(("Multi-core DataLoader", 1.25))  # 25% improvement
    
    if config.get('compile_model'):
        improvements.append(("PyTorch Compile", 1.15))  # 15% improvement
    
    if config.get('dataloader_pin_memory'):
        improvements.append(("Pin Memory", 1.1))  # 10% improvement
    
    if 'fused' in config.get('optim', ''):
        improvements.append(("Fused Optimizer", 1.05))  # 5% improvement
    
    # Calculate total improvement
    total_improvement = 1.0
    for name, factor in improvements:
        total_improvement *= factor
    
    print(f"   📊 Expected Improvements:")
    for name, factor in improvements:
        print(f"     ✅ {name}: +{(factor-1)*100:.0f}%")
    
    print(f"\n   🎯 Total Expected Improvement: {total_improvement:.1f}x")
    
    # Calculate new performance
    original_speed = 1.72  # it/s
    new_speed = original_speed * total_improvement
    
    total_steps = 275250
    original_eta = total_steps / original_speed / 3600
    new_eta = total_steps / new_speed / 3600
    
    print(f"\n   ⏱️ Performance Comparison:")
    print(f"     Original: {original_speed:.2f} it/s (~{original_eta:.1f} hours)")
    print(f"     Optimized: {new_speed:.2f} it/s (~{new_eta:.1f} hours)")
    print(f"     Time Saved: {original_eta - new_eta:.1f} hours")

def main():
    """Main test function"""
    
    print("🧪 Performance Test Suite")
    print("=" * 60)
    
    # Run all tests
    system_info = test_system_resources()
    port = test_gradio_connection()
    config_ok = test_optimized_config()
    resume_ok = test_resume_detection()
    
    # Performance estimation
    estimate_performance_improvement()
    
    # Summary
    print(f"\n" + "=" * 60)
    print(f"📋 Test Summary")
    print("=" * 60)
    
    tests = [
        ("System Resources", True),
        ("Gradio Connection", port is not None),
        ("Optimized Config", config_ok),
        ("Resume Detection", resume_ok)
    ]
    
    all_passed = True
    for test_name, passed in tests:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"   {status} {test_name}")
        if not passed:
            all_passed = False
    
    print(f"\n🎯 Overall Status: {'✅ READY' if all_passed else '❌ ISSUES FOUND'}")
    
    if all_passed and port:
        print(f"\n🚀 Ready to start optimized training!")
        print(f"   1. Open: http://127.0.0.1:{port}")
        print(f"   2. Go to Training Tab")
        print(f"   3. Click 'Start Training'")
        print(f"   4. Monitor improved performance")
    else:
        print(f"\n⚠️ Please fix issues before starting training")
    
    input(f"\nกด Enter เพื่อปิด...")

if __name__ == "__main__":
    main()
