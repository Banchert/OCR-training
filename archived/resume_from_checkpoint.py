"""
Resume Training from Checkpoint
ทำงานต่อจาก checkpoint ที่ค้างไว้

วิธีใช้:
    python resume_from_checkpoint.py
    
หรือระบุ checkpoint เอง:
    python resume_from_checkpoint.py --checkpoint ./models/lora_adapters/lao_ocr_20251005_214543/checkpoint-20000
"""

import sys
import argparse
from pathlib import Path
import json

sys.path.append('.')

from src.utils import setup_logging
from src.resume_manager import ResumeManager
from src.dataset_manager import DatasetManager
from src.model_manager import ModelManager
from src.training_manager import TrainingManager
import logging

logger = logging.getLogger('OCR.Resume')


def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='Resume training from checkpoint')
    
    parser.add_argument('--checkpoint', type=str, default=None,
                       help='Checkpoint path (auto-detect if not specified)')
    parser.add_argument('--dataset', type=str, default=None,
                       help='Dataset path (use from state if not specified)')
    
    return parser.parse_args()


def print_header():
    """Print header"""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "RESUME TRAINING FROM CHECKPOINT" + " " * 27 + "║")
    print("╚" + "=" * 78 + "╝")
    print("\n")


def main():
    """Main function"""
    setup_logging()
    print_header()
    
    args = parse_args()
    
    # ========================================
    # Step 1: Check for pending training
    # ========================================
    print("=" * 80)
    print("Step 1: Checking for pending training")
    print("=" * 80)
    
    resume_manager = ResumeManager()
    
    if args.checkpoint:
        # ใช้ checkpoint ที่ระบุ
        checkpoint_path = args.checkpoint
        print(f"Using specified checkpoint: {checkpoint_path}")
        
        # ตรวจสอบว่า checkpoint มีอยู่จริง
        can_resume, message = resume_manager.validate_resume_capability(checkpoint_path)
        if not can_resume:
            print(f"\n✗ Cannot resume from checkpoint: {message}")
            return
        
        print(f"✓ {message}")
        
        # สร้าง state จาก checkpoint
        pending_state = {
            'checkpoint_path': checkpoint_path,
            'experiment_name': Path(checkpoint_path).parent.name,
        }
        
    else:
        # Auto-detect pending training
        print("Auto-detecting pending training...")
        pending_state = resume_manager.check_pending_training()
        
        if not pending_state:
            print("\n✗ No pending training found!")
            print("\nTo resume from a specific checkpoint:")
            print("  python resume_from_checkpoint.py --checkpoint <path>")
            return
        
        checkpoint_path = pending_state.get('checkpoint_path')
        print(f"\n✓ Found pending training:")
        print(f"  Experiment: {pending_state.get('experiment_name')}")
        print(f"  Checkpoint: {checkpoint_path}")
        print(f"  Progress: {pending_state.get('progress_percent', 0):.1f}%")
        print(f"  Step: {pending_state.get('step', 0)}/{pending_state.get('total_steps', 0)}")
        print(f"  Last loss: {pending_state.get('metrics', {}).get('train_loss', 0):.4f}")
    
    print()
    
    # ========================================
    # Step 2: Load dataset
    # ========================================
    print("=" * 80)
    print("Step 2: Loading dataset")
    print("=" * 80)
    
    # ดึง dataset path จาก state หรือ args
    if args.dataset:
        dataset_path = args.dataset
    else:
        # พยายามหา dataset path จาก config
        config_path = Path(checkpoint_path).parent / 'training_config.json'
        if config_path.exists():
            with open(config_path, 'r') as f:
                config = json.load(f)
                dataset_path = config.get('dataset_path', './datasets/sample_lao')
        else:
            # ใช้ default dataset ที่ระบบใช้
            dataset_path = './datasets/sample_lao'
    
    print(f"Dataset path: {dataset_path}")
    
    dataset_manager = DatasetManager()
    
    try:
        dataset = dataset_manager.load_dataset(dataset_path)
        print(f"✓ Loaded {len(dataset)} samples")
        
        # Split dataset (ใช้ค่าเดิม)
        train_data, val_data, test_data = dataset_manager.split_dataset(
            dataset, train_ratio=0.8, val_ratio=0.1, test_ratio=0.1
        )
        print(f"  Train: {len(train_data)}, Val: {len(val_data)}, Test: {len(test_data)}")
        
    except Exception as e:
        logger.error(f"Failed to load dataset: {e}")
        print(f"\n✗ Error: {e}")
        print("\nPlease specify dataset path:")
        print("  python resume_from_checkpoint.py --dataset <path>")
        return
    
    print()
    
    # ========================================
    # Step 3: Load model
    # ========================================
    print("=" * 80)
    print("Step 3: Loading model")
    print("=" * 80)
    
    model_manager = ModelManager()
    
    try:
        # ดึง model name จาก checkpoint config
        checkpoint_dir = Path(checkpoint_path)
        config_file = checkpoint_dir / 'config.json'
        
        if config_file.exists():
            with open(config_file, 'r') as f:
                model_config = json.load(f)
                model_name = model_config.get('_name_or_path', 'Qwen/Qwen2-VL-2B-Instruct')
        else:
            model_name = 'Qwen/Qwen2-VL-2B-Instruct'
        
        print(f"Model: {model_name}")
        print("Loading model...")
        
        model, processor = model_manager.load_model(model_name)
        print("✓ Model loaded successfully")
        
        # Load LoRA weights from checkpoint
        print(f"\nLoading LoRA weights from checkpoint...")
        try:
            from peft import PeftModel
            
            # ตรวจสอบว่ามี adapter_config.json
            adapter_config_path = Path(checkpoint_path) / 'adapter_config.json'
            if adapter_config_path.exists():
                # Load LoRA adapter from checkpoint
                model = PeftModel.from_pretrained(model, checkpoint_path)
                print("✓ LoRA weights loaded from checkpoint")
            else:
                # Checkpoint นี้อาจเป็น full model checkpoint
                logger.info("No LoRA adapter found, checkpoint may contain full model weights")
                print("ℹ️  Checkpoint will be loaded by Trainer automatically")
            
        except Exception as e:
            logger.warning(f"Could not load LoRA weights: {e}")
            print(f"⚠ Warning: LoRA weights will be loaded by Trainer")
        
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        print(f"\n✗ Error: {e}")
        return
    
    print()
    
    # ========================================
    # Step 4: Setup training
    # ========================================
    print("=" * 80)
    print("Step 4: Setting up training")
    print("=" * 80)
    
    training_manager = TrainingManager()
    
    try:
        # ดึง config จาก checkpoint
        trainer_state_file = Path(checkpoint_path) / 'trainer_state.json'
        if trainer_state_file.exists():
            with open(trainer_state_file, 'r') as f:
                trainer_state = json.load(f)
            
            batch_size = trainer_state.get('train_batch_size', 1)
            learning_rate = trainer_state.get('learning_rate', 1e-5)
            max_steps = trainer_state.get('max_steps', 22938)
            
        else:
            batch_size = 1
            learning_rate = 1e-5
            max_steps = 22938
        
        # สร้าง config
        experiment_name = pending_state.get('experiment_name', 'lao_ocr_resumed')
        output_dir = f"./models/lora_adapters/{experiment_name}"
        
        config_dict = {
            'model_name': model_name,
            'dataset_path': dataset_path,
            'output_dir': output_dir,
            'learning_rate': learning_rate,
            'batch_size': batch_size,
            'num_epochs': 1,  # จะใช้ max_steps แทน
            'warmup_steps': 0,  # ไม่ต้อง warmup เพราะ resume
            'save_steps': 1000,
            'eval_steps': 1000,
            'fp16': True,
            'gradient_checkpointing': True,
        }
        
        config = training_manager.create_config_from_dict(config_dict)
        print("✓ Training configuration created")
        
        # Setup trainer with resume checkpoint
        print(f"\nPreparing trainer (will resume from {checkpoint_path})...")
        trainer = training_manager.setup_training(
            model=model,
            processor=processor,
            train_dataset=train_data,
            eval_dataset=val_data,
            resume_from_checkpoint=checkpoint_path  # สำคัญ!
        )
        print("✓ Trainer ready")
        
        # แสดงข้อมูล
        current_step = pending_state.get('step', 0)
        total_steps = pending_state.get('total_steps', max_steps)
        remaining_steps = total_steps - current_step
        
        print(f"\nTraining progress:")
        print(f"  Current step: {current_step}")
        print(f"  Total steps: {total_steps}")
        print(f"  Remaining: {remaining_steps} steps")
        print(f"  Progress: {current_step/total_steps*100:.1f}%")
        
        # คำนวณเวลาโดยประมาณ
        estimated_time_hours = (remaining_steps * 2.2) / 3600  # ~2.2 วินาทีต่อ step
        print(f"  Estimated time: {estimated_time_hours:.1f} hours")
        
    except Exception as e:
        logger.error(f"Failed to setup training: {e}")
        print(f"\n✗ Error: {e}")
        return
    
    print()
    
    # ========================================
    # Step 5: Confirm and start
    # ========================================
    print("=" * 80)
    print("Step 5: Ready to resume training")
    print("=" * 80)
    
    print("\nFinal configuration:")
    print(f"  Checkpoint: {checkpoint_path}")
    print(f"  Dataset: {dataset_path} ({len(train_data)} samples)")
    print(f"  Output: {output_dir}")
    print(f"  Resume from step: {current_step}")
    print(f"  Target steps: {total_steps}")
    print()
    
    confirm = input("Resume training? (y/n): ")
    if not confirm.lower().startswith('y'):
        print("Training cancelled.")
        return
    
    try:
        print("\n🚀 Resuming training...")
        print("Monitor progress in the logs.")
        print()
        
        results = training_manager.start_training()
        
        print("\n" + "=" * 80)
        print("Training Completed! 🎉")
        print("=" * 80)
        print(f"Final loss: {results['train_loss']:.4f}")
        print(f"Runtime: {results['train_runtime']:.2f} seconds ({results['train_runtime']/3600:.2f} hours)")
        print(f"Samples/second: {results['train_samples_per_second']:.2f}")
        
        # Mark as completed
        resume_manager.mark_training_completed(experiment_name)
        print(f"\n✓ Training state updated")
        
    except Exception as e:
        logger.error(f"Training failed: {e}")
        print(f"\n✗ Training failed: {e}")
        import traceback
        traceback.print_exc()
        
        # Mark as failed
        resume_manager.mark_training_failed(experiment_name, str(e))
        return
    
    print()
    print("=" * 80)
    print("All Done! 🎉")
    print("=" * 80)
    print(f"\nYour model is ready at: {output_dir}")
    print()


if __name__ == "__main__":
    main()
