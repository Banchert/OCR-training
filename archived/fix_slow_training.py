"""
Fix Slow Training Issue
แก้ไขปัญหาการ training ที่ช้าผิดปกติ
"""

import json
from pathlib import Path

def analyze_slow_training():
    """วิเคราะห์สาเหตุที่ training ช้า"""
    
    print("🔍 Slow Training Analysis")
    print("=" * 50)
    
    # ปัญหาที่พบ
    print("❌ Current Issues:")
    print("   Speed: 0.064 it/s (15.74s per step)")
    print("   Expected: 3.5+ it/s")
    print("   Slowdown: 27x slower than expected!")
    print("   ETA: 37+ hours (should be 1 hour)")
    
    # สาเหตุที่เป็นไปได้
    print(f"\n🔍 Possible Causes:")
    print("   1. ❌ Gradient accumulation too high")
    print("   2. ❌ DataLoader workers causing bottleneck")
    print("   3. ❌ Memory optimization backfiring")
    print("   4. ❌ Model compilation overhead")
    print("   5. ❌ Mixed precision issues")

def create_emergency_config():
    """สร้าง config ฉุกเฉินที่เร็วขึ้น"""
    
    print(f"\n🚨 Creating Emergency Fast Config...")
    
    # Config ที่เน้นความเร็ว
    emergency_config = {
        # Basic settings - ปลอดภัย
        'learning_rate': 1e-5,
        'batch_size': 1,
        'gradient_accumulation_steps': 1,  # ลดลงมาก!
        'max_seq_length': 512,
        'num_epochs': 3,
        
        # DataLoader - ลดลง
        'dataloader_num_workers': 4,  # ลดจาก 16
        'dataloader_pin_memory': True,
        'dataloader_persistent_workers': False,  # ปิด
        
        # Memory - ปลอดภัย
        'fp16': True,  # เก็บไว้
        'gradient_checkpointing': False,  # ปิด - อาจช้า
        'max_memory_MB': 40000,  # ลดลง
        
        # GPU - พื้นฐาน
        'use_cuda': True,
        'cuda_benchmark': True,
        'compile_model': False,  # ปิด - อาจช้า
        
        # Training - เร็ว
        'warmup_steps': 50,  # ลดลง
        'save_steps': 1000,  # เพิ่มขึ้น
        'eval_steps': 1000,  # เพิ่มขึ้น
        'logging_steps': 10,
        'remove_unused_columns': True,  # เปิด
        
        # Optimizer - พื้นฐาน
        'optim': 'adamw_hf',  # กลับไปใช้ standard
        'adam_beta1': 0.9,
        'adam_beta2': 0.999,
        'weight_decay': 0.01,
        
        # Scheduler
        'lr_scheduler_type': 'linear',  # เปลี่ยนจาก cosine
        'warmup_ratio': 0.05,  # ลดลง
    }
    
    # บันทึก emergency config
    config_file = Path("emergency_fast_config.json")
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(emergency_config, f, indent=2, ensure_ascii=False)
    
    print(f"   ✅ Emergency config saved: {config_file}")
    
    print(f"\n📊 Emergency Config Changes:")
    print(f"   🔥 Gradient Accumulation: 32 → 1")
    print(f"   ⚡ DataLoader Workers: 16 → 4")
    print(f"   💾 Gradient Checkpointing: ON → OFF")
    print(f"   🚀 Model Compile: ON → OFF")
    print(f"   🔧 Optimizer: fused → standard")
    
    return emergency_config

def show_restart_instructions():
    """แสดงวิธีรีสตาร์ท"""
    
    print(f"\n🚨 EMERGENCY RESTART REQUIRED!")
    print("=" * 50)
    
    print(f"📋 Steps to Fix:")
    print(f"   1. Stop current training (Ctrl+C)")
    print(f"   2. Restart app: python app_stable.py")
    print(f"   3. Go to Training Tab")
    print(f"   4. Start training (will use emergency config)")
    
    print(f"\n⚡ Expected Results:")
    print(f"   Current: 0.064 it/s (37+ hours)")
    print(f"   Target: 1.5-2.0 it/s (1-2 hours)")
    print(f"   Improvement: 25-30x faster!")
    
    print(f"\n💡 Why This Will Work:")
    print(f"   - Gradient accumulation = 1 (no batching overhead)")
    print(f"   - Fewer DataLoader workers (less CPU overhead)")
    print(f"   - No model compilation (no startup overhead)")
    print(f"   - Standard optimizer (proven fast)")

def main():
    """Main emergency fix function"""
    
    print("🚨 EMERGENCY: Fix Slow Training")
    print("=" * 60)
    
    # วิเคราะห์ปัญหา
    analyze_slow_training()
    
    # สร้าง emergency config
    emergency_config = create_emergency_config()
    
    # แสดงวิธีแก้ไข
    show_restart_instructions()
    
    print(f"\n" + "=" * 60)
    print(f"⚠️ CRITICAL: Training is 27x slower than expected!")
    print(f"🚨 ACTION REQUIRED: Restart with emergency config")
    print("=" * 60)
    
    input(f"\nกด Enter เพื่อปิด...")

if __name__ == "__main__":
    main()
