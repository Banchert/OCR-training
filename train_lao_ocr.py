"""
Fine-tune Qwen2-VL for Lao OCR
ระบบ Fine-tune โมเดล Qwen2-VL สำหรับ OCR ภาษาลาวโดยเฉพาะ

วิธีใช้:
    python train_lao_ocr.py --dataset ./datasets/lao_ocr --epochs 3

Features:
- ✅ Lao language support
- ✅ LoRA fine-tuning
- ✅ Lao-specific prompts
- ✅ CER calculation for Lao
- ✅ Error analysis
"""

import argparse
import sys
from pathlib import Path

sys.path.append('.')

from src.utils import setup_logging
from src.dataset_manager import DatasetManager
from src.model_manager import ModelManager
from src.training_manager import TrainingManager
from src.lao_support import lao_support
import logging

logger = logging.getLogger('OCR.LaoOCR')


def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='Fine-tune Qwen2-VL for Lao OCR',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage
  python train_lao_ocr.py --dataset ./datasets/lao_ocr

  # Custom configuration
  python train_lao_ocr.py \\
    --dataset ./datasets/lao_ocr \\
    --model Qwen/Qwen2-VL-2B-Instruct \\
    --epochs 5 \\
    --batch_size 4 \\
    --learning_rate 0.0002 \\
    --output_dir ./models/lao_ocr_v1

  # Use 7B model (requires 32GB+ GPU)
  python train_lao_ocr.py \\
    --dataset ./datasets/lao_ocr \\
    --model Qwen/Qwen2-VL-7B-Instruct \\
    --batch_size 2
        """
    )
    
    # Dataset
    parser.add_argument('--dataset', type=str, required=True,
                        help='Path to Lao OCR dataset')
    parser.add_argument('--train_ratio', type=float, default=0.8,
                        help='Training data ratio (default: 0.8)')
    parser.add_argument('--val_ratio', type=float, default=0.1,
                        help='Validation data ratio (default: 0.1)')
    parser.add_argument('--test_ratio', type=float, default=0.1,
                        help='Test data ratio (default: 0.1)')
    
    # Model
    parser.add_argument('--model', type=str, default='Qwen/Qwen2-VL-2B-Instruct',
                        choices=[
                            'Qwen/Qwen2-VL-2B-Instruct',
                            'Qwen/Qwen2-VL-7B-Instruct',
                            'Qwen/Qwen2-VL-72B-Instruct'
                        ],
                        help='Qwen2-VL model to use (default: 2B)')
    
    # LoRA
    parser.add_argument('--lora_r', type=int, default=16,
                        help='LoRA rank (default: 16)')
    parser.add_argument('--lora_alpha', type=int, default=32,
                        help='LoRA alpha (default: 32)')
    parser.add_argument('--lora_dropout', type=float, default=0.05,
                        help='LoRA dropout (default: 0.05)')
    
    # Training
    parser.add_argument('--epochs', type=int, default=3,
                        help='Number of epochs (default: 3)')
    parser.add_argument('--batch_size', type=int, default=4,
                        help='Batch size (default: 4)')
    parser.add_argument('--learning_rate', type=float, default=2e-4,
                        help='Learning rate (default: 2e-4)')
    parser.add_argument('--warmup_steps', type=int, default=10,
                        help='Warmup steps (default: 10)')
    parser.add_argument('--save_steps', type=int, default=100,
                        help='Save checkpoint every N steps (default: 100)')
    parser.add_argument('--eval_steps', type=int, default=50,
                        help='Evaluate every N steps (default: 50)')
    
    # Output
    parser.add_argument('--output_dir', type=str, default='./models/lao_ocr',
                        help='Output directory (default: ./models/lao_ocr)')
    parser.add_argument('--experiment_name', type=str, default='',
                        help='Experiment name (optional)')
    
    # Options
    parser.add_argument('--skip_validation', action='store_true',
                        help='Skip dataset validation')
    parser.add_argument('--no_lora', action='store_true',
                        help='Disable LoRA (full fine-tuning)')
    parser.add_argument('--fp16', action='store_true', default=True,
                        help='Use FP16 training (default: True)')
    parser.add_argument('--gradient_checkpointing', action='store_true', default=True,
                        help='Use gradient checkpointing (default: True)')
    
    return parser.parse_args()


def print_header():
    """Print header"""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 15 + "QWEN2-VL LAO OCR FINE-TUNING SYSTEM" + " " * 28 + "║")
    print("╚" + "=" * 78 + "╝")
    print("\n")


def print_section(title):
    """Print section header"""
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def main():
    """Main function"""
    setup_logging()
    print_header()
    
    args = parse_args()
    
    # ========================================
    # Configuration Summary
    # ========================================
    print_section("Configuration")
    print(f"Model: {args.model}")
    print(f"Dataset: {args.dataset}")
    print(f"Output: {args.output_dir}")
    print(f"Epochs: {args.epochs}")
    print(f"Batch size: {args.batch_size}")
    print(f"Learning rate: {args.learning_rate}")
    print(f"LoRA: {'Disabled' if args.no_lora else f'Enabled (r={args.lora_r}, alpha={args.lora_alpha})'}")
    print(f"FP16: {args.fp16}")
    print(f"Gradient checkpointing: {args.gradient_checkpointing}")
    
    # ========================================
    # Step 1: Load and validate dataset
    # ========================================
    print_section("Step 1: Loading Lao OCR Dataset")
    
    dataset_manager = DatasetManager()
    
    try:
        dataset = dataset_manager.load_dataset(args.dataset)
        print(f"✓ Loaded {len(dataset)} samples")
        
        # Validate Lao content
        print("\nValidating Lao language content...")
        lao_count = 0
        sample_texts = []
        
        for i, sample in enumerate(dataset[:min(20, len(dataset))]):
            text = sample['text']
            if lao_support.is_lao_text(text):
                lao_count += 1
                if len(sample_texts) < 3:
                    sample_texts.append(text)
        
        lao_percentage = (lao_count / min(20, len(dataset))) * 100
        print(f"✓ Lao text detected: {lao_percentage:.0f}% of samples")
        
        if sample_texts:
            print("\nSample Lao texts:")
            for i, text in enumerate(sample_texts, 1):
                print(f"  {i}. {text[:50]}{'...' if len(text) > 50 else ''}")
        
        if lao_percentage < 50:
            print("\n⚠ WARNING: Less than 50% of samples contain Lao text!")
            print("This dataset may not be suitable for Lao OCR training.")
            if not input("\nContinue anyway? (y/n): ").lower().startswith('y'):
                return
        
        # Dataset validation
        if not args.skip_validation:
            print("\nValidating dataset structure...")
            validation = dataset_manager.validate_dataset(dataset)
            
            if validation['valid']:
                print("✓ Dataset validation passed")
                print(f"  Valid pairs: {validation['valid_pairs']}")
                print(f"  Total size: {validation['total_size_gb']:.2f} GB")
            else:
                print("✗ Dataset validation failed")
                for issue in validation.get('issues', []):
                    print(f"  - {issue}")
                if not input("\nContinue anyway? (y/n): ").lower().startswith('y'):
                    return
        
        # Split dataset
        print("\nSplitting dataset...")
        train_data, val_data, test_data = dataset_manager.split_dataset(
            dataset,
            train_ratio=args.train_ratio,
            val_ratio=args.val_ratio,
            test_ratio=args.test_ratio
        )
        print(f"✓ Train: {len(train_data)}, Val: {len(val_data)}, Test: {len(test_data)}")
        
    except Exception as e:
        logger.error(f"Failed to load dataset: {e}")
        print(f"\n✗ Error: {e}")
        return
    
    # ========================================
    # Step 2: Load model
    # ========================================
    print_section("Step 2: Loading Qwen2-VL Model")
    
    model_manager = ModelManager()
    
    try:
        # Check model availability
        if model_manager.check_model_availability(args.model):
            print("✓ Model found locally")
        else:
            print("Model not found locally")
            print("Downloading from Hugging Face...")
            print("This may take 10-30 minutes depending on your internet speed...")
        
        # Load model
        print(f"\nLoading {args.model}...")
        model, processor = model_manager.load_model(args.model)
        print("✓ Model loaded successfully")
        
        # Model info
        model_info = model_manager.get_model_info(args.model)
        print(f"\nModel information:")
        print(f"  Size: {model_info.size_gb:.2f} GB")
        print(f"  Architecture: {model_info.architecture}")
        
        # Memory estimation
        estimated_memory = model_manager.estimate_memory_usage(args.model, args.batch_size)
        print(f"  Estimated GPU memory: {estimated_memory:.2f} GB")
        
        if estimated_memory > 16:
            print(f"\n⚠ WARNING: Estimated memory ({estimated_memory:.2f} GB) exceeds 16 GB!")
            print("Consider:")
            print("  - Reducing batch size (--batch_size 2)")
            print("  - Using a smaller model (Qwen2-VL-2B)")
            print("  - Using gradient checkpointing (enabled by default)")
            if not input("\nContinue anyway? (y/n): ").lower().startswith('y'):
                return
        
        # Apply LoRA
        if not args.no_lora:
            print("\nApplying LoRA configuration...")
            try:
                from peft import LoraConfig, get_peft_model
                
                lora_config = LoraConfig(
                    r=args.lora_r,
                    lora_alpha=args.lora_alpha,
                    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
                    lora_dropout=args.lora_dropout,
                    bias="none",
                    task_type="FEATURE_EXTRACTION"
                )
                
                model = get_peft_model(model, lora_config)
                print("✓ LoRA applied successfully")
                print("\nTrainable parameters:")
                model.print_trainable_parameters()
                
            except Exception as e:
                logger.error(f"Failed to apply LoRA: {e}")
                print(f"\n✗ Error: {e}")
                print("Falling back to full fine-tuning...")
        
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        print(f"\n✗ Error: {e}")
        return
    
    # ========================================
    # Step 3: Setup training
    # ========================================
    print_section("Step 3: Setting Up Training")
    
    training_manager = TrainingManager()
    
    try:
        # Create config
        output_dir = args.output_dir
        if args.experiment_name:
            output_dir = str(Path(output_dir) / args.experiment_name)
        
        config_dict = {
            'model_name': args.model,
            'dataset_path': args.dataset,
            'output_dir': output_dir,
            'learning_rate': args.learning_rate,
            'batch_size': args.batch_size,
            'num_epochs': args.epochs,
            'warmup_steps': args.warmup_steps,
            'save_steps': args.save_steps,
            'eval_steps': args.eval_steps,
            'fp16': args.fp16,
            'gradient_checkpointing': args.gradient_checkpointing,
        }
        
        config = training_manager.create_config_from_dict(config_dict)
        print("✓ Training configuration created")
        
        # Setup trainer
        print("\nPreparing trainer...")
        trainer = training_manager.setup_training(
            model=model,
            processor=processor,
            train_dataset=train_data,
            eval_dataset=val_data
        )
        print("✓ Trainer ready")
        
        # Calculate training time estimate
        steps_per_epoch = len(train_data) // args.batch_size
        total_steps = steps_per_epoch * args.epochs
        estimated_time_hours = (total_steps * 2) / 3600  # ~2 seconds per step
        
        print(f"\nTraining estimates:")
        print(f"  Steps per epoch: {steps_per_epoch}")
        print(f"  Total steps: {total_steps}")
        print(f"  Estimated time: {estimated_time_hours:.1f} hours")
        
    except Exception as e:
        logger.error(f"Failed to setup training: {e}")
        print(f"\n✗ Error: {e}")
        return
    
    # ========================================
    # Step 4: Start training
    # ========================================
    print_section("Step 4: Training")
    
    print("\nFinal configuration:")
    print(f"  Model: {args.model}")
    print(f"  Dataset: {args.dataset} ({len(train_data)} training samples)")
    print(f"  Output: {output_dir}")
    print(f"  Epochs: {args.epochs}")
    print(f"  Batch size: {args.batch_size}")
    print(f"  Learning rate: {args.learning_rate}")
    print(f"  LoRA: {'No' if args.no_lora else 'Yes'}")
    print()
    
    if not input("Start training? (y/n): ").lower().startswith('y'):
        print("Training cancelled.")
        return
    
    try:
        print("\n🚀 Training started...")
        print("Monitor progress in the logs.")
        print("This will take a while. Go grab a coffee! ☕")
        print()
        
        results = training_manager.start_training()
        
        print_section("Training Completed! 🎉")
        print(f"Final loss: {results['train_loss']:.4f}")
        print(f"Runtime: {results['train_runtime']:.2f} seconds ({results['train_runtime']/3600:.2f} hours)")
        print(f"Samples/second: {results['train_samples_per_second']:.2f}")
        
    except Exception as e:
        logger.error(f"Training failed: {e}")
        print(f"\n✗ Training failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # ========================================
    # Step 5: Save model
    # ========================================
    print_section("Step 5: Saving Model")
    
    try:
        output_path = training_manager.save_model(model, processor)
        print(f"✓ Model saved to: {output_path}")
        
        # Save Lao-specific info
        lao_info_path = Path(output_path) / 'lao_info.txt'
        with open(lao_info_path, 'w', encoding='utf-8') as f:
            f.write("Lao OCR Model Information\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Base Model: {args.model}\n")
            f.write(f"Training Dataset: {args.dataset}\n")
            f.write(f"Training Samples: {len(train_data)}\n")
            f.write(f"Epochs: {args.epochs}\n")
            f.write(f"Final Loss: {results['train_loss']:.4f}\n")
            f.write(f"\nLao Language Support: ✓\n")
            f.write(f"LoRA Fine-tuning: {'✓' if not args.no_lora else '✗'}\n")
        
        print(f"✓ Lao info saved to: {lao_info_path}")
        
    except Exception as e:
        logger.error(f"Failed to save model: {e}")
        print(f"\n✗ Error: {e}")
        return
    
    # ========================================
    # Step 6: Test with Lao text
    # ========================================
    print_section("Step 6: Testing with Lao Text")
    
    if len(test_data) > 0:
        try:
            print("Testing with sample from test set...")
            test_sample = test_data[0]
            
            print(f"\nTest image: {test_sample['image_path']}")
            print(f"Ground truth: {test_sample['text']}")
            
            # Run inference
            result = model_manager.test_inference(test_sample['image_path'])
            print(f"Predicted: {result}")
            
            # Calculate CER
            cer = lao_support.calculate_cer(test_sample['text'], result)
            print(f"\nCER: {cer}%")
            
            if cer < 5:
                print("✓ Excellent! CER < 5%")
            elif cer < 10:
                print("✓ Good! CER < 10%")
            elif cer < 20:
                print("🟡 Fair. CER < 20%")
            else:
                print("⚠ Needs improvement. CER > 20%")
            
            # Error analysis
            if cer > 0:
                print("\nError analysis:")
                analysis = lao_support.analyze_errors(test_sample['text'], result)
                print(f"  Substitutions: {analysis['error_types']['substitution']}")
                print(f"  Deletions: {analysis['error_types']['deletion']}")
                print(f"  Insertions: {analysis['error_types']['insertion']}")
            
        except Exception as e:
            logger.error(f"Test inference failed: {e}")
            print(f"\n✗ Test failed: {e}")
    else:
        print("No test data available")
    
    # ========================================
    # Done!
    # ========================================
    print_section("All Done! 🎉")
    
    print(f"\nYour Lao OCR model is ready!")
    print(f"Location: {output_path}")
    print()
    print("Next steps:")
    print("1. Test with more Lao images")
    print("2. Evaluate on full test set")
    print("3. Calculate average CER")
    print("4. Deploy to production")
    print()
    print("To use your model:")
    print(f"  python test_with_sample_dataset.py --model {output_path}")
    print()


if __name__ == "__main__":
    main()
