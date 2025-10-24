"""
Fix Total Steps Issue
แก้ไขปัญหา total steps ที่มากเกินไป
"""

import json
from pathlib import Path

def analyze_steps_issue():
    """วิเคราะห์ปัญหา total steps"""
    
    print("🔍 TOTAL STEPS ANALYSIS")
    print("=" * 50)
    
    print("❌ Current Issue:")
    print("   Total Steps: 275,250 (too many!)")
    print("   Expected: ~11,469 steps")
    print("   Ratio: 24x more than expected")
    print("   ETA: 43+ hours (should be 1-2 hours)")
    
    print(f"\n🤔 Possible Causes:")
    print("   1. Gradient accumulation changed calculation")
    print("   2. Dataset size miscalculated")
    print("   3. Epochs * steps calculation wrong")
    print("   4. Emergency config side effects")

def check_current_config():
    """ตรวจสอบ config ปัจจุบัน"""
    
    print(f"\n⚙️ CURRENT CONFIG CHECK")
    print("=" * 50)
    
    config_file = Path("optimized_training_config.json")
    if config_file.exists():
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        print("📊 Key Settings:")
        print(f"   Gradient Accumulation: {config.get('gradient_accumulation_steps', 'N/A')}")
        print(f"   Batch Size: {config.get('batch_size', 'N/A')}")
        print(f"   Epochs: {config.get('num_epochs', 'N/A')}")
        print(f"   DataLoader Workers: {config.get('dataloader_num_workers', 'N/A')}")
        
        # Calculate expected steps
        gas = config.get('gradient_accumulation_steps', 1)
        batch_size = config.get('batch_size', 1)
        epochs = config.get('num_epochs', 3)
        
        # Assume dataset size
        dataset_size = 91750  # From previous logs
        
        steps_per_epoch = dataset_size // (batch_size * gas)
        total_expected = steps_per_epoch * epochs
        
        print(f"\n📈 Expected Calculation:")
        print(f"   Dataset Size: {dataset_size:,}")
        print(f"   Effective Batch: {batch_size * gas}")
        print(f"   Steps per Epoch: {steps_per_epoch:,}")
        print(f"   Total Expected: {total_expected:,}")
        print(f"   Current Total: 275,250")
        print(f"   Difference: {275250 - total_expected:,}")

def create_corrected_config():
    """สร้าง config ที่แก้ไขแล้ว"""
    
    print(f"\n🔧 CREATING CORRECTED CONFIG")
    print("=" * 50)
    
    # Config ที่แก้ไขแล้ว - เน้นลด total steps
    corrected_config = {
        # Basic settings
        'learning_rate': 2e-5,  # เพิ่มขึ้นเล็กน้อย
        'batch_size': 1,
        'gradient_accumulation_steps': 8,  # เพิ่มขึ้นเล็กน้อย
        'max_seq_length': 512,
        'num_epochs': 1,  # ลดลงเป็น 1 epoch
        
        # DataLoader
        'dataloader_num_workers': 6,  # เพิ่มขึ้นเล็กน้อย
        'dataloader_pin_memory': True,
        'dataloader_persistent_workers': False,
        
        # Memory
        'fp16': True,
        'gradient_checkpointing': False,
        'max_memory_MB': 45000,
        
        # GPU
        'use_cuda': True,
        'cuda_benchmark': True,
        'compile_model': False,
        
        # Training
        'warmup_steps': 100,
        'save_steps': 500,
        'eval_steps': 500,
        'logging_steps': 10,
        'remove_unused_columns': True,
        
        # Optimizer
        'optim': 'adamw_hf',
        'adam_beta1': 0.9,
        'adam_beta2': 0.999,
        'weight_decay': 0.01,
        
        # Scheduler
        'lr_scheduler_type': 'linear',
        'warmup_ratio': 0.05,
    }
    
    # บันทึก corrected config
    config_file = Path("corrected_training_config.json")
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(corrected_config, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Corrected config saved: {config_file}")
    
    # คำนวณ expected steps
    dataset_size = 91750
    gas = corrected_config['gradient_accumulation_steps']
    batch_size = corrected_config['batch_size']
    epochs = corrected_config['num_epochs']
    
    steps_per_epoch = dataset_size // (batch_size * gas)
    total_expected = steps_per_epoch * epochs
    eta_hours = total_expected / 1.75 / 3600
    
    print(f"\n📊 Corrected Calculation:")
    print(f"   Epochs: {epochs}")
    print(f"   Gradient Accumulation: {gas}")
    print(f"   Steps per Epoch: {steps_per_epoch:,}")
    print(f"   Total Steps: {total_expected:,}")
    print(f"   ETA (1.75 it/s): {eta_hours:.1f} hours")
    
    return corrected_config

def show_restart_plan():
    """แสดงแผนการรีสตาร์ท"""
    
    print(f"\n🚨 RESTART PLAN")
    print("=" * 50)
    
    print(f"📋 Steps:")
    print(f"   1. Stop current training (Ctrl+C)")
    print(f"   2. Replace optimized config with corrected config")
    print(f"   3. Restart app")
    print(f"   4. Start training with corrected settings")
    
    print(f"\n🎯 Expected Results:")
    print(f"   Current: 275,250 steps (43+ hours)")
    print(f"   Corrected: ~11,469 steps (1-2 hours)")
    print(f"   Speed: 1.75+ it/s (maintained)")
    print(f"   Total Time: Much shorter!")

def main():
    """Main function"""
    
    print("🔧 Fix Total Steps Issue")
    print("=" * 60)
    
    analyze_steps_issue()
    check_current_config()
    corrected_config = create_corrected_config()
    show_restart_plan()
    
    print(f"\n" + "=" * 60)
    print(f"⚠️ CRITICAL: Total steps is 24x too high!")
    print(f"🚨 ACTION: Restart with corrected config")
    print("=" * 60)
    
    input(f"\nกด Enter เพื่อปิด...")

if __name__ == "__main__":
    main()
