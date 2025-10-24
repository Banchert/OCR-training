"""
ตรวจสอบสถานะ Checkpoint
"""

import json
from pathlib import Path
import sys


def check_checkpoint(checkpoint_path):
    """ตรวจสอบ checkpoint"""
    
    checkpoint_path = Path(checkpoint_path)
    
    print("\n" + "=" * 80)
    print("Checkpoint Information")
    print("=" * 80 + "\n")
    
    print(f"Path: {checkpoint_path}")
    print(f"Exists: {'✅ Yes' if checkpoint_path.exists() else '❌ No'}")
    print()
    
    if not checkpoint_path.exists():
        print("❌ Checkpoint not found!")
        return False
    
    # Check files
    print("📁 Files:")
    
    required_files = {
        'model.safetensors': 'Model weights',
        'config.json': 'Model config',
        'trainer_state.json': 'Training state',
        'training_args.bin': 'Training arguments',
        'tokenizer.json': 'Tokenizer',
    }
    
    all_exist = True
    for file, desc in required_files.items():
        file_path = checkpoint_path / file
        exists = file_path.exists()
        status = "✅" if exists else "❌"
        
        if exists:
            size = file_path.stat().st_size / (1024**2)  # MB
            if size > 1024:
                size_str = f"{size/1024:.2f} GB"
            else:
                size_str = f"{size:.2f} MB"
            print(f"   {status} {file:<30} {size_str:>15}  ({desc})")
        else:
            print(f"   {status} {file:<30} {'Missing':>15}  ({desc})")
            all_exist = False
    
    print()
    
    # Read trainer state
    trainer_state_file = checkpoint_path / 'trainer_state.json'
    if trainer_state_file.exists():
        print("📊 Training State:")
        
        with open(trainer_state_file, 'r') as f:
            trainer_state = json.load(f)
        
        current_step = trainer_state.get('global_step', 0)
        max_steps = trainer_state.get('max_steps', 0)
        best_metric = trainer_state.get('best_metric')
        best_model_checkpoint = trainer_state.get('best_model_checkpoint')
        
        print(f"   Current Step: {current_step:,}")
        print(f"   Max Steps: {max_steps:,}")
        
        if max_steps > 0:
            progress = (current_step / max_steps) * 100
            print(f"   Progress: {progress:.2f}%")
            
            if current_step < max_steps:
                remaining = max_steps - current_step
                print(f"   Remaining: {remaining:,} steps")
                print(f"   Status: ⚠️  Incomplete (can resume)")
            else:
                print(f"   Status: ✅ Complete")
        
        if best_metric is not None:
            print(f"   Best Metric: {best_metric:.4f}")
        
        if best_model_checkpoint:
            print(f"   Best Checkpoint: {best_model_checkpoint}")
        
        # Log history
        log_history = trainer_state.get('log_history', [])
        if log_history:
            print(f"\n   Latest Metrics:")
            latest = log_history[-1]
            
            if 'loss' in latest:
                print(f"      Loss: {latest['loss']:.4f}")
            if 'eval_loss' in latest:
                print(f"      Eval Loss: {latest['eval_loss']:.4f}")
            if 'learning_rate' in latest:
                print(f"      Learning Rate: {latest['learning_rate']:.2e}")
            if 'epoch' in latest:
                print(f"      Epoch: {latest['epoch']:.2f}")
    
    print()
    
    # Summary
    print("=" * 80)
    print("Summary")
    print("=" * 80 + "\n")
    
    if all_exist:
        print("✅ Checkpoint is complete and ready to use!")
        print("\n📝 You can:")
        print("   1. Continue training (resume)")
        print("   2. Use for inference")
        print("   3. Fine-tune with new dataset")
    else:
        print("⚠️  Checkpoint is incomplete!")
        print("   Some required files are missing.")
    
    print()
    
    return all_exist


def main():
    """Main function"""
    
    if len(sys.argv) < 2:
        print("\nUsage: python check_checkpoint.py <checkpoint_path>")
        print("\nExample:")
        print("   python check_checkpoint.py ./models/lora_adapters/lao_ocr_20251005_214543/checkpoint-20000")
        print()
        
        # Try to find checkpoints
        print("Looking for checkpoints...")
        lora_dir = Path("./models/lora_adapters")
        
        if lora_dir.exists():
            checkpoints = []
            for exp_dir in lora_dir.iterdir():
                if exp_dir.is_dir():
                    for cp_dir in exp_dir.iterdir():
                        if cp_dir.is_dir() and cp_dir.name.startswith('checkpoint-'):
                            checkpoints.append(cp_dir)
            
            if checkpoints:
                print(f"\nFound {len(checkpoints)} checkpoint(s):")
                for cp in sorted(checkpoints):
                    print(f"   {cp}")
                print("\nRun with one of these paths:")
                print(f"   python check_checkpoint.py {checkpoints[-1]}")
            else:
                print("\n❌ No checkpoints found")
        
        return
    
    checkpoint_path = sys.argv[1]
    check_checkpoint(checkpoint_path)


if __name__ == "__main__":
    main()
