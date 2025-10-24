"""
สร้าง Resume State จากงาน Training จริงของคุณ
Checkpoint: G:\TRANINGMODEL\models\lora_adapters\lao_ocr_20251005_131908\checkpoint-1000
"""

import json
from pathlib import Path
from datetime import datetime

# สร้าง training_states directory
state_dir = Path("./training_states")
state_dir.mkdir(parents=True, exist_ok=True)

# ข้อมูลจาก trainer_state.json จริง
real_checkpoint_path = "G:/TRANINGMODEL/models/lora_adapters/lao_ocr_20251005_131908/checkpoint-1000"

# สร้าง pending training state จากข้อมูลจริง
pending_state = {
    'experiment_name': 'lao_ocr_20251005_131908',  # ชื่อจริงจาก folder
    'status': 'in_progress',  # หยุดค้างไว้
    'epoch': 0.26,  # จาก trainer_state: 0.2615803814713896
    'step': 1000,   # step ล่าสุด
    'total_steps': 11469,  # max_steps จาก trainer_state
    'progress_percent': (1000 / 11469) * 100,  # คำนวณจาก step/total_steps
    'metrics': {
        'train_loss': 0.1713,  # loss ล่าสุด
        'eval_loss': 0.1759,   # eval_loss ล่าสุด
        'learning_rate': 9.94902380292889e-06,  # learning_rate ล่าสุด
        'grad_norm': 4.75      # grad_norm ล่าสุด
    },
    'config': {
        'batch_size': 1,        # train_batch_size จาก trainer_state
        'learning_rate': 1e-5,  # learning rate เริ่มต้น
        'num_epochs': 3,        # num_train_epochs จาก trainer_state
        'max_steps': 11469,     # max_steps
        'save_steps': 1000,     # save_steps
        'logging_steps': 10     # logging_steps
    },
    'checkpoint_path': real_checkpoint_path,
    'last_updated': "2025-10-05T13:19:08",  # จากชื่อ folder (20251005_131908)
    'can_resume': True,
    'model_name': 'Qwen2-VL-2B-Instruct',
    'dataset_info': {
        'total_samples': 11469,  # จาก max_steps (ถ้า batch_size=1)
        'train_samples': 11469,
        'eval_samples': 'Unknown'
    }
}

# บันทึก current_training.json
current_state_file = state_dir / "current_training.json"
with open(current_state_file, 'w', encoding='utf-8') as f:
    json.dump(pending_state, f, indent=2, ensure_ascii=False)

# บันทึก history
history_file = state_dir / f"{pending_state['experiment_name']}_state.json"
with open(history_file, 'w', encoding='utf-8') as f:
    json.dump(pending_state, f, indent=2, ensure_ascii=False)

print("✅ สร้าง Real Resume State สำเร็จ!")
print(f"\nไฟล์ที่สร้าง:")
print(f"  - {current_state_file}")
print(f"  - {history_file}")
print(f"\nข้อมูล Real Training:")
print(f"  🔬 Experiment: {pending_state['experiment_name']}")
print(f"  📊 Status: {pending_state['status']}")
print(f"  📈 Progress: {pending_state['progress_percent']:.1f}%")
print(f"  📊 Epoch: {pending_state['epoch']:.2f}")
print(f"  👣 Step: {pending_state['step']}/{pending_state['total_steps']}")
print(f"  📉 Train Loss: {pending_state['metrics']['train_loss']}")
print(f"  📉 Eval Loss: {pending_state['metrics']['eval_loss']}")
print(f"  📁 Checkpoint: {pending_state['checkpoint_path']}")
print(f"\n🚀 ตอนนี้เปิด app_stable.py จะเห็นงาน Training จริงของคุณ!")
print(f"\nคำสั่งเปิด app:")
print(f"  python app_stable.py")
