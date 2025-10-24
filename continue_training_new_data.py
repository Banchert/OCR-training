#!/usr/bin/env python3
"""
Continue Training with New Data
ใช้โมเดลที่ train แล้วเป็น base model สำหรับ dataset ใหม่
"""

import sys
from pathlib import Path
sys.path.append('.')

from src.model_manager import ModelManager
from src.dataset_manager import DatasetManager
from src.training_manager import TrainingManager
from src.utils import setup_logging
import logging
import shutil

def main():
    """Continue training with new dataset"""
    setup_logging()
    logger = logging.getLogger('OCR.ContinueTraining')
    
    print("🔄 Continue Training with New Data")
    print("=" * 60)
    
    # ตั้งค่า paths
    trained_model_path = "D:/TRANINGMODEL/models/lora_adapters/lao_ocr_20251008_115121"
    
    print(f"📁 Trained model: {trained_model_path}")
    
    # ตรวจสอบว่าโมเดลมีอยู่
    if not Path(trained_model_path).exists():
        print(f"❌ Model not found: {trained_model_path}")
        return
    
    # ถาม dataset ใหม่
    print("\n📂 Dataset Options:")
    print("1. ใส่ path ของ dataset ใหม่")
    print("2. ใช้ dataset เดิม (./datasets/sample_lao)")
    
    choice = input("\nเลือก (1/2): ").strip()
    
    if choice == "1":
        new_dataset_path = input("📁 ใส่ path ของ dataset ใหม่: ").strip()
        if not Path(new_dataset_path).exists():
            print(f"❌ Dataset not found: {new_dataset_path}")
            return
    else:
        new_dataset_path = "./datasets/sample_lao"
    
    print(f"📊 Dataset: {new_dataset_path}")
    
    # ถาม experiment name
    experiment_name = input("\n🏷️ ใส่ชื่อ experiment ใหม่ (เช่น lao_ocr_v2): ").strip()
    if not experiment_name:
        from datetime import datetime
        experiment_name = f"lao_ocr_continue_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    output_dir = f"./models/lora_adapters/{experiment_name}"
    print(f"💾 Output: {output_dir}")
    
    # ถาม training parameters
    print("\n⚙️ Training Parameters:")
    epochs = int(input("🔄 Epochs (แนะนำ 2-3): ") or "2")
    batch_size = int(input("📦 Batch size (แนะนำ 4): ") or "4")
    learning_rate = float(input("📈 Learning rate (แนะนำ 1e-4 สำหรับ continue training): ") or "1e-4")
    
    print(f"\n📋 Summary:")
    print(f"   Base model: {trained_model_path}")
    print(f"   Dataset: {new_dataset_path}")
    print(f"   Output: {output_dir}")
    print(f"   Epochs: {epochs}")
    print(f"   Batch size: {batch_size}")
    print(f"   Learning rate: {learning_rate}")
    
    # ยืนยัน
    confirm = input("\n🤔 เริ่ม training หรือไม่? (y/n): ").lower().startswith('y')
    if not confirm:
        print("❌ ยกเลิก")
        return
    
    try:
        print("\n🚀 Starting continue training...")
        
        # 1. Copy trained model เป็น base model
        print("📋 Step 1: Preparing base model...")
        
        # สร้าง output directory
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # 2. Load dataset
        print("📋 Step 2: Loading dataset...")
        dataset_manager = DatasetManager()
        dataset = dataset_manager.load_dataset(new_dataset_path)
        train_data, val_data, test_data = dataset_manager.split_dataset(dataset)
        
        print(f"✅ Dataset loaded: {len(train_data)} train, {len(val_data)} val, {len(test_data)} test")
        
        # 3. Load trained model
        print("📋 Step 3: Loading trained model...")
        model_manager = ModelManager()
        
        # โหลดโมเดลที่ train แล้ว
        from transformers import AutoProcessor, AutoModelForVision2Seq
        
        print("📥 Loading processor...")
        processor = AutoProcessor.from_pretrained(trained_model_path)
        
        print("📥 Loading model...")
        model = AutoModelForVision2Seq.from_pretrained(
            trained_model_path,
            torch_dtype="auto",
            device_map="auto"
        )
        
        print("✅ Model loaded successfully!")
        
        # 4. Apply LoRA for continue training
        print("📋 Step 4: Applying LoRA for continue training...")
        from peft import LoraConfig, get_peft_model
        
        # LoRA config สำหรับ continue training
        lora_config = LoraConfig(
            r=16,  # ใช้ rank เดิม
            lora_alpha=32,
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
            lora_dropout=0.05,
            bias="none",
            task_type="FEATURE_EXTRACTION"
        )
        
        # Apply LoRA
        model = get_peft_model(model, lora_config)
        print("✅ LoRA applied for continue training")
        model.print_trainable_parameters()
        
        # 5. Setup training
        print("📋 Step 5: Setting up training...")
        training_manager = TrainingManager()
        
        config = training_manager.create_config_from_dict({
            'model_name': f"continue_from_{Path(trained_model_path).name}",
            'dataset_path': new_dataset_path,
            'output_dir': output_dir,
            'learning_rate': learning_rate,
            'batch_size': batch_size,
            'num_epochs': epochs,
            'max_seq_length': 512,
            'warmup_steps': 10,
            'save_steps': 500,
            'eval_steps': 250,
            'fp16': True,
            'gradient_checkpointing': True,
        })
        
        # Setup trainer
        trainer = training_manager.setup_training(
            model=model,
            processor=processor,
            train_dataset=train_data,
            eval_dataset=val_data
        )
        
        print("✅ Training setup complete")
        
        # 6. Start training
        print("📋 Step 6: Starting training...")
        print(f"🎯 Training {len(train_data)} samples for {epochs} epochs...")
        
        results = training_manager.start_training()
        
        print("\n🎉 Training completed!")
        print(f"📊 Final loss: {results.get('train_loss', 0):.4f}")
        print(f"⏱️ Runtime: {results.get('train_runtime', 0)/60:.1f} minutes")
        
        # 7. Save model
        print("📋 Step 7: Saving model...")
        final_output = training_manager.save_model(model, processor)
        
        print(f"💾 Model saved to: {final_output}")
        
        # 8. Save training info
        info_file = Path(output_dir) / "continue_training_info.txt"
        with open(info_file, 'w', encoding='utf-8') as f:
            f.write("Continue Training Information\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Base Model: {trained_model_path}\n")
            f.write(f"Dataset: {new_dataset_path}\n")
            f.write(f"Training Samples: {len(train_data)}\n")
            f.write(f"Epochs: {epochs}\n")
            f.write(f"Batch Size: {batch_size}\n")
            f.write(f"Learning Rate: {learning_rate}\n")
            f.write(f"Final Loss: {results.get('train_loss', 0):.4f}\n")
            f.write(f"Runtime: {results.get('train_runtime', 0)/60:.1f} minutes\n")
        
        print(f"📄 Training info saved to: {info_file}")
        
        print("\n✅ Continue training completed successfully!")
        print(f"🎯 Your new model is ready at: {output_dir}")
        
    except Exception as e:
        logger.error(f"Continue training failed: {e}")
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()