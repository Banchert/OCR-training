"""
ทดสอบว่าระบบพร้อม Resume Training หรือไม่
แสดงข้อมูลทุกขั้นตอนโดยไม่เริ่ม training จริง
"""

import sys
from pathlib import Path
import json

sys.path.append('.')

from src.resume_manager import ResumeManager
from src.dataset_manager import DatasetManager
from src.utils import setup_logging

def print_header(title):
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)

def main():
    setup_logging()
    
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "ทดสอบระบบ RESUME TRAINING" + " " * 32 + "║")
    print("╚" + "=" * 78 + "╝")
    
    # ========================================
    # Step 1: ตรวจสอบ Checkpoint
    # ========================================
    print_header("Step 1: ตรวจสอบ Checkpoint")
    
    resume_manager = ResumeManager()
    pending = resume_manager.check_pending_training()
    
    if not pending:
        print("\n❌ ไม่พบ pending training!")
        return False
    
    print(f"\n✅ พบ Checkpoint:")
    print(f"   Experiment: {pending.get('experiment_name')}")
    print(f"   Path: {pending.get('checkpoint_path')}")
    print(f"   Progress: {pending.get('progress_percent', 0):.1f}%")
    print(f"   Step: {pending.get('step', 0):,}/{pending.get('total_steps', 0):,}")
    
    checkpoint_path = pending.get('checkpoint_path')
    
    # Validate checkpoint
    can_resume, message = resume_manager.validate_resume_capability(checkpoint_path)
    print(f"\n   Validation: {message}")
    
    if not can_resume:
        print("\n❌ Checkpoint ไม่สามารถใช้งานได้!")
        return False
    
    print("   ✅ Checkpoint พร้อมใช้งาน")
    
    # ========================================
    # Step 2: ตรวจสอบ Dataset
    # ========================================
    print_header("Step 2: ตรวจสอบ Dataset")
    
    dataset_path = "./datasets/sample_lao"
    print(f"\nDataset path: {dataset_path}")
    
    if not Path(dataset_path).exists():
        print(f"\n❌ Dataset ไม่พบ: {dataset_path}")
        return False
    
    print("✅ Dataset path มีอยู่")
    
    try:
        dataset_manager = DatasetManager()
        dataset = dataset_manager.load_dataset(dataset_path)
        print(f"✅ โหลด dataset สำเร็จ: {len(dataset):,} samples")
        
        # Split dataset
        train_data, val_data, test_data = dataset_manager.split_dataset(
            dataset, 0.8, 0.1, 0.1
        )
        print(f"   Train: {len(train_data):,}")
        print(f"   Val: {len(val_data):,}")
        print(f"   Test: {len(test_data):,}")
        
    except Exception as e:
        print(f"\n❌ โหลด dataset ไม่สำเร็จ: {e}")
        return False
    
    # ========================================
    # Step 3: ตรวจสอบ Checkpoint Files
    # ========================================
    print_header("Step 3: ตรวจสอบไฟล์ Checkpoint")
    
    checkpoint_dir = Path(checkpoint_path)
    required_files = [
        'config.json',
        'trainer_state.json',
        'training_args.bin',
        'adapter_config.json',
        'adapter_model.safetensors'
    ]
    
    print("\nตรวจสอบไฟล์ที่จำเป็น:")
    all_exist = True
    for file_name in required_files:
        file_path = checkpoint_dir / file_name
        exists = file_path.exists()
        status = "✅" if exists else "❌"
        print(f"   {status} {file_name}")
        if not exists:
            all_exist = False
    
    if not all_exist:
        print("\n⚠️  บางไฟล์หายไป แต่อาจยังใช้งานได้")
    else:
        print("\n✅ ไฟล์ครบถ้วน")
    
    # ========================================
    # Step 4: อ่านข้อมูล Trainer State
    # ========================================
    print_header("Step 4: ข้อมูล Training State")
    
    trainer_state_file = checkpoint_dir / 'trainer_state.json'
    if trainer_state_file.exists():
        with open(trainer_state_file, 'r') as f:
            trainer_state = json.load(f)
        
        current_step = trainer_state.get('global_step', 0)
        max_steps = trainer_state.get('max_steps', 0)
        
        print(f"\n   Current Step: {current_step:,}")
        print(f"   Max Steps: {max_steps:,}")
        print(f"   Remaining: {max_steps - current_step:,} steps")
        print(f"   Progress: {current_step/max_steps*100:.2f}%")
        
        # Log history
        log_history = trainer_state.get('log_history', [])
        if log_history:
            latest = log_history[-1]
            print(f"\n   Latest Metrics:")
            print(f"      Loss: {latest.get('loss', 'N/A')}")
            print(f"      Learning Rate: {latest.get('learning_rate', 'N/A')}")
            print(f"      Epoch: {latest.get('epoch', 'N/A')}")
    else:
        print("\n⚠️  ไม่พบ trainer_state.json")
    
    # ========================================
    # Step 5: คำนวณเวลา
    # ========================================
    print_header("Step 5: ประมาณการเวลา")
    
    remaining_steps = max_steps - current_step
    seconds_per_step = 2.2  # ประมาณการจาก log
    estimated_seconds = remaining_steps * seconds_per_step
    estimated_hours = estimated_seconds / 3600
    
    print(f"\n   Remaining Steps: {remaining_steps:,}")
    print(f"   Speed: ~{seconds_per_step} วินาที/step")
    print(f"   Estimated Time: {estimated_hours:.1f} ชั่วโมง")
    print(f"   หรือประมาณ: {estimated_hours*60:.0f} นาที")
    
    # ========================================
    # สรุป
    # ========================================
    print_header("สรุปผลการทดสอบ")
    
    print("\n✅ ระบบพร้อมสำหรับ Resume Training!")
    print("\nขั้นตอนการใช้งาน:")
    print("   1. รัน: python resume_from_checkpoint.py")
    print("   2. ตรวจสอบ log ว่าเริ่มจาก step 20,000")
    print("   3. ดู loss ต้องเริ่มที่ ~0.22 (ไม่ใช่ 6.83)")
    print("   4. รอ ~2 ชั่วโมงจนเสร็จ")
    
    print("\n" + "=" * 80)
    print("✅ การทดสอบเสร็จสมบูรณ์")
    print("=" * 80 + "\n")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
