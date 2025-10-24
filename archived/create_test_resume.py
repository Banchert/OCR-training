"""
Create Test Resume Data
สร้างข้อมูลทดสอบสำหรับระบบ Auto Resume
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.resume_manager import ResumeManager
from src.utils import setup_logging

# Setup logging
logger = setup_logging()

def create_test_resume_data():
    """สร้างข้อมูลทดสอบสำหรับ Resume"""
    
    print("=" * 60)
    print("Creating Test Resume Data")
    print("=" * 60)
    
    resume_manager = ResumeManager()
    
    # สร้าง pending training
    print("\n📝 Creating pending training state...")
    resume_manager.save_training_state(
        experiment_name="lao_ocr_training_stable_v1",
        epoch=2,
        step=750,
        total_steps=1500,
        metrics={
            'train_loss': 0.35,
            'eval_loss': 0.42,
            'learning_rate': 1e-5,
            'accuracy': 0.78
        },
        config={
            'model_name': 'Qwen2-VL-2B-Instruct',
            'batch_size': 1,  # Stable version uses batch_size=1
            'num_epochs': 3,
            'learning_rate': 1e-5,
            'max_seq_length': 512,
            'dataset_path': './datasets/sample_lao'
        },
        checkpoint_path="./checkpoints/stable_checkpoint_epoch2_step750.pt"
    )
    
    print("✅ Test resume data created successfully!")
    
    # ตรวจสอบข้อมูลที่สร้าง
    print("\n🔍 Verifying created data...")
    info = resume_manager.get_resume_info()
    
    if info.get('has_pending'):
        print("✅ Pending training detected:")
        print(f"   📁 Experiment: {info.get('experiment_name')}")
        print(f"   📊 Progress: {info.get('progress_percent'):.1f}%")
        print(f"   🎯 Epoch: {info.get('epoch')} | Step: {info.get('step')}")
        print(f"   📈 Status: {info.get('status')}")
        print(f"   🕐 Last Updated: {info.get('last_updated')}")
    else:
        print("❌ No pending training found")
    
    print("\n" + "=" * 60)
    print("Test Resume Data Creation Completed!")
    print("=" * 60)
    
    print("\n🚀 Next Steps:")
    print("1. Run: start_stable.bat")
    print("2. Open browser: http://127.0.0.1:7860")
    print("3. You should see a warning about pending training")
    print("4. Test the Resume and Clear buttons")
    
    print("\n💡 Tips:")
    print("- The warning will appear at the top of the page")
    print("- Click 'ทำงานต่อ (Resume)' to test resume functionality")
    print("- Click 'ลบและเริ่มใหม่' to clear and start fresh")


if __name__ == "__main__":
    create_test_resume_data()
