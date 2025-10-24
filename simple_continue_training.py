#!/usr/bin/env python3
"""
Simple Continue Training
วิธีง่ายๆ ในการ continue training
"""

import sys
from pathlib import Path
sys.path.append('.')

def main():
    """Simple continue training using command line"""
    
    print("🔄 Simple Continue Training")
    print("=" * 50)
    
    # ตั้งค่า
    trained_model_path = "D:/TRANINGMODEL/models/lora_adapters/lao_ocr_20251008_115121"
    
    print(f"📁 Base model: {trained_model_path}")
    
    # ตรวจสอบโมเดล
    if not Path(trained_model_path).exists():
        print(f"❌ Model not found: {trained_model_path}")
        return
    
    print("✅ Model found!")
    
    # ถาม dataset
    print("\n📂 Dataset:")
    dataset_path = input("ใส่ path ของ dataset ใหม่ (หรือ Enter สำหรับ dataset เดิม): ").strip()
    
    if not dataset_path:
        dataset_path = "./datasets/sample_lao"
    
    if not Path(dataset_path).exists():
        print(f"❌ Dataset not found: {dataset_path}")
        return
    
    print(f"📊 Dataset: {dataset_path}")
    
    # ถาม experiment name
    experiment_name = input("\n🏷️ ชื่อ experiment ใหม่: ").strip()
    if not experiment_name:
        from datetime import datetime
        experiment_name = f"continue_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # สร้าง command
    output_dir = f"./models/lora_adapters/{experiment_name}"
    
    print(f"\n📋 Summary:")
    print(f"   Dataset: {dataset_path}")
    print(f"   Output: {output_dir}")
    print(f"   Experiment: {experiment_name}")
    
    # สร้าง training command
    cmd = f"""python train_lao_ocr.py \\
    --dataset "{dataset_path}" \\
    --output_dir "{output_dir}" \\
    --experiment_name "{experiment_name}" \\
    --epochs 3 \\
    --batch_size 4 \\
    --learning_rate 1e-4"""
    
    print(f"\n🚀 Training Command:")
    print(cmd)
    
    # วิธีใช้โมเดลที่ train แล้ว
    print(f"\n💡 วิธีใช้โมเดลที่ train แล้วเป็น base model:")
    print(f"1. Copy โมเดลที่ train แล้วไปเป็น base model:")
    print(f"   cp -r \"{trained_model_path}\" \"./models/base_models/my_trained_model\"")
    print(f"")
    print(f"2. แก้ไข model_manager.py ให้รองรับโมเดลที่ train แล้ว")
    print(f"")
    print(f"3. หรือใช้ HuggingFace Transformers โดยตรง:")
    
    # สร้าง simple training script
    simple_script = f'''
# Simple Continue Training Script
from transformers import AutoProcessor, AutoModelForVision2Seq, TrainingArguments, Trainer
from peft import LoraConfig, get_peft_model
import torch

# 1. Load trained model
model_path = "{trained_model_path}"
processor = AutoProcessor.from_pretrained(model_path)
model = AutoModelForVision2Seq.from_pretrained(model_path, torch_dtype=torch.float16, device_map="auto")

# 2. Apply new LoRA for continue training
lora_config = LoraConfig(
    r=16, lora_alpha=32, target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    lora_dropout=0.05, bias="none", task_type="FEATURE_EXTRACTION"
)
model = get_peft_model(model, lora_config)

# 3. Load new dataset
# (ใส่โค้ดโหลด dataset ตรงนี้)

# 4. Setup training
training_args = TrainingArguments(
    output_dir="{output_dir}",
    num_train_epochs=3,
    per_device_train_batch_size=4,
    learning_rate=1e-4,
    fp16=True,
    save_steps=500,
    eval_steps=250,
    logging_steps=50,
)

# 5. Create trainer and train
trainer = Trainer(model=model, args=training_args, train_dataset=train_dataset, eval_dataset=val_dataset)
trainer.train()
trainer.save_model()
'''
    
    print(simple_script)
    
    # บันทึก script
    script_file = f"continue_training_{experiment_name}.py"
    with open(script_file, 'w', encoding='utf-8') as f:
        f.write(simple_script)
    
    print(f"\n💾 Script saved to: {script_file}")
    
    print(f"\n🎯 Next Steps:")
    print(f"1. แก้ไข script ให้โหลด dataset ใหม่")
    print(f"2. รัน: python {script_file}")
    print(f"3. หรือใช้ GUI: python app_stable.py")

if __name__ == "__main__":
    main()