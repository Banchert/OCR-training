"""
Test Resume Detection
ทดสอบว่าระบบตรวจจับ checkpoint ได้หรือไม่
"""

import sys
from pathlib import Path

sys.path.append('.')

from src.resume_manager import ResumeManager
from src.utils import setup_logging

def main():
    setup_logging()
    
    print("\n" + "=" * 80)
    print("Testing Resume Detection")
    print("=" * 80 + "\n")
    
    # สร้าง ResumeManager
    resume_manager = ResumeManager()
    
    # ตรวจสอบ pending training
    print("Checking for pending training...")
    pending = resume_manager.check_pending_training()
    
    if pending:
        print("\n✅ Found pending training!")
        print(f"  Experiment: {pending.get('experiment_name')}")
        print(f"  Checkpoint: {pending.get('checkpoint_path')}")
        print(f"  Progress: {pending.get('progress_percent', 0):.1f}%")
        print(f"  Step: {pending.get('step', 0)}/{pending.get('total_steps', 0)}")
        print(f"  Status: {pending.get('status')}")
        print(f"  Can resume: {pending.get('can_resume')}")
        
        # แสดง metrics
        metrics = pending.get('metrics', {})
        print(f"\n  Metrics:")
        print(f"    Train Loss: {metrics.get('train_loss', 'N/A')}")
        print(f"    Eval Loss: {metrics.get('eval_loss', 'N/A')}")
        print(f"    Learning Rate: {metrics.get('learning_rate', 'N/A')}")
        
        # ตรวจสอบว่า checkpoint มีอยู่จริง
        checkpoint_path = pending.get('checkpoint_path')
        if checkpoint_path:
            can_resume, message = resume_manager.validate_resume_capability(checkpoint_path)
            print(f"\n  Validation: {message}")
            print(f"  Can resume: {'✅ Yes' if can_resume else '❌ No'}")
        
        # แสดงข้อมูลเพิ่มเติม
        print(f"\n  Last updated: {pending.get('last_updated')}")
        print(f"  Auto-detected: {pending.get('auto_detected', False)}")
        
    else:
        print("\n❌ No pending training found")
        print("\nScanning for checkpoints manually...")
        
        # ลอง scan checkpoint folders
        lora_dir = Path("./models/lora_adapters")
        if lora_dir.exists():
            print(f"\nFound lora_adapters directory: {lora_dir}")
            
            for exp_dir in lora_dir.iterdir():
                if exp_dir.is_dir():
                    print(f"\n  Experiment: {exp_dir.name}")
                    
                    # หา checkpoints
                    checkpoints = [d for d in exp_dir.iterdir() if d.is_dir() and d.name.startswith('checkpoint-')]
                    if checkpoints:
                        checkpoints.sort(key=lambda x: int(x.name.split('-')[1]))
                        print(f"    Checkpoints: {len(checkpoints)}")
                        for cp in checkpoints[-3:]:  # แสดง 3 ล่าสุด
                            print(f"      - {cp.name}")
    
    print("\n" + "=" * 80)
    print("Test completed")
    print("=" * 80 + "\n")

if __name__ == "__main__":
    main()
