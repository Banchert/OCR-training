"""
Restart Training with Optimized Settings
หยุด training ปัจจุบันและเริ่มใหม่ด้วยการตั้งค่าที่ปรับแต่งแล้ว
"""

import subprocess
import time
import os
import signal
from pathlib import Path

def stop_current_training():
    """หยุด training ที่กำลังทำงานอยู่"""
    
    print("🛑 Stopping Current Training...")
    print("=" * 40)
    
    try:
        # หา Python processes ที่เกี่ยวข้องกับ training
        result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq python.exe'], 
                              capture_output=True, text=True)
        
        if 'python.exe' in result.stdout:
            print("   📋 Found Python processes:")
            lines = result.stdout.split('\n')
            for line in lines:
                if 'python.exe' in line:
                    print(f"     {line.strip()}")
            
            # Kill all Python processes (จะหยุด training)
            subprocess.run(['taskkill', '/F', '/IM', 'python.exe'], 
                          capture_output=True)
            print("   ✅ Training processes stopped")
            
            # รอให้ processes หยุดสมบูรณ์
            time.sleep(3)
        else:
            print("   ℹ️  No Python processes found")
            
    except Exception as e:
        print(f"   ⚠️  Error stopping processes: {e}")

def start_optimized_training():
    """เริ่ม training ใหม่ด้วย optimized settings"""
    
    print("\n🚀 Starting Optimized Training...")
    print("=" * 40)
    
    # ตรวจสอบว่ามี optimized config
    config_file = Path("optimized_training_config.json")
    if config_file.exists():
        print("   ✅ Optimized config found")
    else:
        print("   ⚠️  Creating optimized config...")
        subprocess.run(['python', 'optimize_training.py'], capture_output=True)
    
    # เริ่ม app ใหม่
    print("   🔄 Starting optimized app...")
    
    # Set environment variables for performance
    env = os.environ.copy()
    env.update({
        'CUDA_LAUNCH_BLOCKING': '0',  # Async CUDA
        'TORCH_CUDNN_V8_API_ENABLED': '1',  # Enable cuDNN v8
        'PYTORCH_CUDA_ALLOC_CONF': 'max_split_size_mb:512',  # Memory optimization
        'OMP_NUM_THREADS': '16',  # CPU threads
        'MKL_NUM_THREADS': '16',
    })
    
    # เริ่ม app_stable.py ใหม่
    process = subprocess.Popen(
        ['python', 'app_stable.py'],
        env=env,
        creationflags=subprocess.CREATE_NEW_CONSOLE
    )
    
    print(f"   ✅ Optimized app started (PID: {process.pid})")
    print(f"   🌐 URL: http://127.0.0.1:7860 or http://127.0.0.1:7861")
    
    return process

def show_optimization_summary():
    """แสดงสรุปการปรับแต่ง"""
    
    print("\n📊 Optimization Summary:")
    print("=" * 40)
    print("   🔥 Mixed Precision (fp16): +30-50% speed")
    print("   ⚡ Multi-core DataLoader: +20-30% speed") 
    print("   🚀 PyTorch Compile: +10-20% speed")
    print("   💾 Memory Optimization: +15-25% speed")
    print("   🔧 Fused Optimizer: +5-10% speed")
    print("   📈 Expected Total: 1.8x - 2.5x faster!")
    
    print(f"\n🎯 Performance Targets:")
    print(f"   Current: 1.72 it/s (~44 hours)")
    print(f"   Target: 3.5+ it/s (~22 hours)")
    print(f"   Best Case: 4.3+ it/s (~18 hours)")

def main():
    """Main restart function"""
    
    print("🔄 Training Optimizer & Restarter")
    print("=" * 60)
    
    # แสดงสรุปการปรับแต่ง
    show_optimization_summary()
    
    print(f"\n⚠️  Warning: This will stop current training!")
    response = input("Continue? (y/N): ").lower().strip()
    
    if response != 'y':
        print("❌ Operation cancelled")
        return
    
    # หยุด training ปัจจุบัน
    stop_current_training()
    
    # เริ่ม optimized training
    process = start_optimized_training()
    
    print(f"\n" + "=" * 60)
    print(f"✅ Optimized Training Started!")
    print(f"=" * 60)
    
    print(f"\n📋 Next Steps:")
    print(f"   1. Open browser: http://127.0.0.1:7860")
    print(f"   2. Go to Training Tab")
    print(f"   3. Click 'Start Training'")
    print(f"   4. Monitor improved performance")
    
    print(f"\n💡 Expected Improvements:")
    print(f"   - Speed: 1.8x - 2.5x faster")
    print(f"   - GPU Utilization: >90%")
    print(f"   - CPU Usage: All cores")
    print(f"   - Memory: Optimized")
    
    input(f"\nกด Enter เพื่อปิด...")

if __name__ == "__main__":
    main()
