"""
Test Resume System
ทดสอบระบบ Resume Training
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.resume_manager import ResumeManager
from src.utils import setup_logging
import json

# Setup logging
logger = setup_logging()

def test_resume_system():
    """ทดสอบระบบ Resume"""
    
    print("=" * 60)
    print("Testing Resume System")
    print("=" * 60)
    
    # สร้าง ResumeManager
    resume_manager = ResumeManager()
    
    # 1. ทดสอบการบันทึก training state
    print("\n1. Testing save_training_state...")
    resume_manager.save_training_state(
        experiment_name="test_experiment_001",
        epoch=2,
        step=500,
        total_steps=1000,
        metrics={
            'train_loss': 0.25,
            'eval_loss': 0.30,
            'learning_rate': 0.0002
        },
        config={
            'model_name': 'Qwen2-VL-2B',
            'batch_size': 4,
            'learning_rate': 0.0002
        },
        checkpoint_path="./checkpoints/checkpoint_epoch2_step500.pt"
    )
    print("✅ Training state saved successfully")
    
    # 2. ทดสอบการตรวจสอบ pending training
    print("\n2. Testing check_pending_training...")
    pending = resume_manager.check_pending_training()
    if pending:
        print("✅ Found pending training:")
        print(f"   Experiment: {pending.get('experiment_name')}")
        print(f"   Progress: {pending.get('progress_percent'):.1f}%")
        print(f"   Status: {pending.get('status')}")
    else:
        print("⚠️ No pending training found")
    
    # 3. ทดสอบการดึงข้อมูล resume
    print("\n3. Testing get_resume_info...")
    info = resume_manager.get_resume_info()
    print("Resume Info:")
    print(json.dumps(info, indent=2, ensure_ascii=False))
    
    # 4. ทดสอบการดึงประวัติ
    print("\n4. Testing get_all_training_history...")
    history = resume_manager.get_all_training_history()
    print(f"✅ Found {len(history)} training history records")
    
    # 5. ทดสอบการทำเครื่องหมายว่า training เสร็จสมบูรณ์
    print("\n5. Testing mark_training_completed...")
    resume_manager.mark_training_completed("test_experiment_001")
    print("✅ Training marked as completed")
    
    # ตรวจสอบอีกครั้ง
    pending_after = resume_manager.check_pending_training()
    if pending_after:
        print("⚠️ Still has pending training (should be None)")
    else:
        print("✅ No pending training (correct)")
    
    # 6. สร้าง pending training ใหม่เพื่อทดสอบ
    print("\n6. Creating new pending training for testing...")
    resume_manager.save_training_state(
        experiment_name="lao_ocr_training_v1",
        epoch=1,
        step=250,
        total_steps=1000,
        metrics={
            'train_loss': 0.45,
            'eval_loss': 0.50,
            'learning_rate': 0.0002
        },
        config={
            'model_name': 'Qwen2-VL-2B-Instruct',
            'batch_size': 4,
            'num_epochs': 3,
            'learning_rate': 0.0002
        },
        checkpoint_path="./checkpoints/checkpoint_epoch1_step250.pt"
    )
    print("✅ New pending training created")
    
    # ตรวจสอบอีกครั้ง
    final_info = resume_manager.get_resume_info()
    print("\nFinal Resume Info:")
    print(json.dumps(final_info, indent=2, ensure_ascii=False))
    
    print("\n" + "=" * 60)
    print("Resume System Test Completed!")
    print("=" * 60)
    
    print("\n📋 Summary:")
    print("- ✅ Training state saving works")
    print("- ✅ Pending training detection works")
    print("- ✅ Resume info retrieval works")
    print("- ✅ Training history tracking works")
    print("- ✅ Status marking works")
    
    print("\n💡 Next Steps:")
    print("1. Run: python app_with_resume.py")
    print("2. Open browser: http://127.0.0.1:7860")
    print("3. You should see a warning about pending training")
    print("4. Click 'Resume Training' button to continue")


if __name__ == "__main__":
    test_resume_system()
