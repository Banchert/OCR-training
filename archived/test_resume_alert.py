"""
ทดสอบระบบ Auto Resume Alert
สร้าง pending training เพื่อทดสอบการแจ้งเตือน
"""

import json
from pathlib import Path
from datetime import datetime

# สร้าง training_states directory
state_dir = Path("./training_states")
state_dir.mkdir(parents=True, exist_ok=True)

# สร้าง checkpoint directory
checkpoint_dir = Path("./checkpoints")
checkpoint_dir.mkdir(parents=True, exist_ok=True)

# สร้าง dummy checkpoint
dummy_checkpoint = checkpoint_dir / "test_checkpoint.pt"
dummy_checkpoint.touch()

# สร้าง pending training state
pending_state = {
    'experiment_name': 'lao_ocr_test_001',
    'status': 'in_progress',
    'epoch': 2,
    'step': 1500,
    'total_steps': 5000,
    'progress_percent': 30.0,
    'metrics': {
        'train_loss': 0.45,
        'val_loss': 0.52,
        'learning_rate': 0.0002
    },
    'config': {
        'batch_size': 4,
        'learning_rate': 0.0002,
        'num_epochs': 5
    },
    'checkpoint_path': str(dummy_checkpoint),
    'last_updated': datetime.now().isoformat(),
    'can_resume': True
}

# บันทึก current_training.json
current_state_file = state_dir / "current_training.json"
with open(current_state_file, 'w', encoding='utf-8') as f:
    json.dump(pending_state, f, indent=2, ensure_ascii=False)

print("✅ สร้าง Pending Training State สำเร็จ!")
print(f"\nไฟล์ที่สร้าง:")
print(f"  - {current_state_file}")
print(f"  - {dummy_checkpoint}")
print(f"\nข้อมูล Pending Training:")
print(f"  Experiment: {pending_state['experiment_name']}")
print(f"  Status: {pending_state['status']}")
print(f"  Progress: {pending_state['progress_percent']:.1f}%")
print(f"  Epoch: {pending_state['epoch']}")
print(f"  Step: {pending_state['step']}/{pending_state['total_steps']}")
print(f"\n🚀 ตอนนี้เปิด app.py จะเห็นการแจ้งเตือน Auto Resume!")
print(f"\nคำสั่งเปิด app:")
print(f"  python app.py")
