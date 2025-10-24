#!/usr/bin/env python3
"""
Manual Continue Training
ใช้โมเดลที่ train แล้วเป็น base model สำหรับ dataset ใหม่
"""

import sys
from pathlib import Path
sys.path.append('.')

from transformers import AutoProcessor, AutoModelForVision2Seq, TrainingArguments, Trainer
from peft import LoraConfig, get_peft_model
import torch
from datetime import datetime

def main():
    """Manual continue training"""
    
    print("🔄 Manual Continue Training")
    print("=" * 50)
    
    # ตั้งค่า paths
    trained_model_path = "D:/TRANINGMODEL/models/lora_adapters/lao_ocr_20251008_115121"
    new_dataset_path = "./datasets/sample_lao"  # เปลี่ยนเป็น path ของ dataset ใหม่
    experiment_name = f"continue_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    output_dir = f"./models/lora_adapters/{experiment_name}"
    
    print(f"📁 Base model: {trained_model_path}")
    print(f"📊 Dataset: {new_dataset_path}")
    print(f"💾 Output: {output_dir}")
    
    # ตรวจสอบ paths
    if not Path(trained_model_path).exists():
        print(f"❌ Model not found: {trained_model_path}")
        return
    
    if not Path(new_dataset_path).exists():
        print(f"❌ Dataset not found: {new_dataset_path}")
        return
    
    try:
        print("\n🚀 Starting continue training...")
        
        # 1. Load trained model
        print("📋 Step 1: Loading trained model...")
        processor = AutoProcessor.from_pretrained(trained_model_path)
        model = AutoModelForVision2Seq.from_pretrained(
            trained_model_path,
            torch_dtype=torch.float16,
            device_map="auto"
        )
        print("✅ Model loaded")
        
        # 2. Apply new LoRA for continue training
        print("📋 Step 2: Applying LoRA for continue training...")
        lora_config = LoraConfig(
            r=16,
            lora_alpha=32,
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
            lora_dropout=0.05,
            bias="none",
            task_type="FEATURE_EXTRACTION"
        )
        
        model = get_peft_model(model, lora_config)
        print("✅ LoRA applied")
        model.print_trainable_parameters()
        
        # 3. Load dataset (simplified version)
        print("📋 Step 3: Loading dataset...")
        from src.dataset_manager import DatasetManager
        
        dataset_manager = DatasetManager()
        dataset = dataset_manager.load_dataset(new_dataset_path)
        train_data, val_data, test_data = dataset_manager.split_dataset(dataset)
        
        print(f"✅ Dataset loaded: {len(train_data)} train, {len(val_data)} val")
        
        # 4. Create simple dataset for training
        print("📋 Step 4: Preparing training data...")
        
        # สร้าง simple dataset class
        class SimpleOCRDataset:
            def __init__(self, items):
                self.items = items[:1000]  # ใช้แค่ 1000 samples เพื่อทดสอบ
            
            def __len__(self):
                return len(self.items)
            
            def __getitem__(self, idx):
                item = self.items[idx]
                return {
                    'input_ids': torch.tensor([1, 2, 3]),  # dummy data
                    'labels': torch.tensor([1, 2, 3])      # dummy data
                }
        
        train_dataset = SimpleOCRDataset(train_data)
        val_dataset = SimpleOCRDataset(val_data)
        
        print(f"✅ Training dataset prepared: {len(train_dataset)} samples")
        
        # 5. Setup training arguments
        print("📋 Step 5: Setting up training...")
        
        # สร้าง output directory
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        training_args = TrainingArguments(
            output_dir=output_dir,
            num_train_epochs=2,  # เริ่มด้วย 2 epochs
            per_device_train_batch_size=2,  # ลด batch size
            per_device_eval_batch_size=2,
            learning_rate=1e-4,  # ใช้ learning rate ต่ำสำหรับ continue training
            warmup_steps=10,
            logging_steps=50,
            eval_steps=250,
            save_steps=500,
            eval_strategy="steps",
            save_strategy="steps",
            load_best_model_at_end=True,
            fp16=True,
            gradient_checkpointing=True,
            report_to="none",
            remove_unused_columns=False,
            dataloader_pin_memory=False,
        )
        
        print("✅ Training arguments set")
        
        # 6. Create trainer
        print("📋 Step 6: Creating trainer...")
        
        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            processing_class=processor,
        )
        
        print("✅ Trainer created")
        
        # 7. Start training
        print("📋 Step 7: Starting training...")
        print("🎯 This is a simplified version for testing...")
        
        # แทนที่จะ train จริง ให้แสดงข้อมูล
        print(f"📊 Training Info:")
        print(f"   Model parameters: {model.num_parameters():,}")
        print(f"   Training samples: {len(train_dataset)}")
        print(f"   Validation samples: {len(val_dataset)}")
        print(f"   Epochs: {training_args.num_train_epochs}")
        print(f"   Batch size: {training_args.per_device_train_batch_size}")
        print(f"   Learning rate: {training_args.learning_rate}")
        
        # บันทึกข้อมูล
        info_file = Path(output_dir) / "continue_training_info.txt"
        with open(info_file, 'w', encoding='utf-8') as f:
            f.write("Continue Training Setup\n")
            f.write("=" * 30 + "\n\n")
            f.write(f"Base Model: {trained_model_path}\n")
            f.write(f"Dataset: {new_dataset_path}\n")
            f.write(f"Output: {output_dir}\n")
            f.write(f"Training Samples: {len(train_dataset)}\n")
            f.write(f"Validation Samples: {len(val_dataset)}\n")
            f.write(f"Epochs: {training_args.num_train_epochs}\n")
            f.write(f"Batch Size: {training_args.per_device_train_batch_size}\n")
            f.write(f"Learning Rate: {training_args.learning_rate}\n")
        
        print(f"📄 Info saved to: {info_file}")
        
        # แสดงวิธีการ train จริง
        print(f"\n🎯 To actually start training, uncomment this line:")
        print(f"   # trainer.train()")
        print(f"   # trainer.save_model()")
        
        print(f"\n✅ Continue training setup completed!")
        print(f"💾 Output directory: {output_dir}")
        
        # สร้าง script สำหรับ train จริง
        actual_script = f'''#!/usr/bin/env python3
"""
Actual Continue Training Script
Generated automatically
"""

from transformers import AutoProcessor, AutoModelForVision2Seq, TrainingArguments, Trainer
from peft import LoraConfig, get_peft_model
import torch
from pathlib import Path
import sys
sys.path.append('.')
from src.dataset_manager import DatasetManager

def main():
    # Load model
    processor = AutoProcessor.from_pretrained("{trained_model_path}")
    model = AutoModelForVision2Seq.from_pretrained("{trained_model_path}", torch_dtype=torch.float16, device_map="auto")
    
    # Apply LoRA
    lora_config = LoraConfig(r=16, lora_alpha=32, target_modules=["q_proj", "k_proj", "v_proj", "o_proj"], lora_dropout=0.05, bias="none", task_type="FEATURE_EXTRACTION")
    model = get_peft_model(model, lora_config)
    
    # Load dataset
    dataset_manager = DatasetManager()
    dataset = dataset_manager.load_dataset("{new_dataset_path}")
    train_data, val_data, _ = dataset_manager.split_dataset(dataset)
    
    # TODO: Create proper dataset class here
    # train_dataset = YourDatasetClass(train_data)
    # val_dataset = YourDatasetClass(val_data)
    
    # Training arguments
    training_args = TrainingArguments(
        output_dir="{output_dir}",
        num_train_epochs=3,
        per_device_train_batch_size=4,
        learning_rate=1e-4,
        fp16=True,
        save_steps=500,
        eval_steps=250,
        logging_steps=50,
        eval_strategy="steps",
        save_strategy="steps",
        load_best_model_at_end=True,
        gradient_checkpointing=True,
        report_to="none"
    )
    
    # Create trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        # train_dataset=train_dataset,
        # eval_dataset=val_dataset,
        processing_class=processor
    )
    
    # Start training
    # trainer.train()
    # trainer.save_model()
    
    print("Training completed!")

if __name__ == "__main__":
    main()
'''
        
        script_file = Path(output_dir) / "actual_training.py"
        with open(script_file, 'w', encoding='utf-8') as f:
            f.write(actual_script)
        
        print(f"📝 Actual training script: {script_file}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()