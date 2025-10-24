"""
Resume Training Script
เริ่มต้น training ต่อจาก checkpoint ที่ค้างไว้
"""

import os
import sys
from pathlib import Path
from transformers import (
    Trainer,
    TrainingArguments,
    Qwen2VLForConditionalGeneration,
    AutoProcessor
)
from peft import LoraConfig, get_peft_model
import torch

# Checkpoint path
CHECKPOINT_PATH = "models/lora_adapters/lao_ocr_20251005_131908/checkpoint-1000"

print("=" * 60)
print("🔄 Resume Training from Checkpoint")
print("=" * 60)
print(f"📁 Checkpoint: {CHECKPOINT_PATH}")

# ตรวจสอบว่า checkpoint มีอยู่
checkpoint_dir = Path(CHECKPOINT_PATH)
if not checkpoint_dir.exists():
    print(f"❌ Error: Checkpoint not found at {CHECKPOINT_PATH}")
    sys.exit(1)

print("✅ Checkpoint found!")

# อ่าน trainer_state.json
import json
trainer_state_file = checkpoint_dir / "trainer_state.json"
with open(trainer_state_file, 'r') as f:
    trainer_state = json.load(f)

current_step = trainer_state.get('global_step', 0)
max_steps = trainer_state.get('max_steps', 0)
progress = (current_step / max_steps * 100) if max_steps > 0 else 0

print(f"📊 Current Progress:")
print(f"   Step: {current_step}/{max_steps}")
print(f"   Progress: {progress:.1f}%")
print(f"   Remaining: {max_steps - current_step} steps")

print("\n" + "=" * 60)
print("🚀 Starting Resume Training...")
print("=" * 60)

# TODO: เพิ่มโค้ด resume training ที่นี่
# ตัวอย่าง:
# trainer = Trainer(
#     model=model,
#     args=training_args,
#     train_dataset=train_dataset,
#     eval_dataset=eval_dataset,
# )
# trainer.train(resume_from_checkpoint=CHECKPOINT_PATH)

print("\n💡 วิธีใช้งาน:")
print("   1. แก้ไขไฟล์นี้เพื่อเพิ่มโค้ด training")
print("   2. หรือใช้คำสั่ง:")
print(f"      python -m transformers.trainer --resume_from_checkpoint {CHECKPOINT_PATH}")
print("\n✅ สคริปต์พร้อมใช้งาน!")
