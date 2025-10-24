"""
หา Best Checkpoint จาก eval_loss
"""

import json
from pathlib import Path
import sys


def find_best_checkpoint(experiment_path):
    """หา checkpoint ที่ดีที่สุด"""
    
    experiment_path = Path(experiment_path)
    
    print("\n" + "=" * 80)
    print("Finding Best Checkpoint")
    print("=" * 80 + "\n")
    
    print(f"Experiment: {experiment_path.name}")
    print()
    
    # หา checkpoints ทั้งหมด
    checkpoints = []
    for cp_dir in experiment_path.iterdir():
        if cp_dir.is_dir() and cp_dir.name.startswith('checkpoint-'):
            trainer_state_file = cp_dir / 'trainer_state.json'
            
            if trainer_state_file.exists():
                with open(trainer_state_file, 'r') as f:
                    trainer_state = json.load(f)
                
                # หา eval_loss ล่าสุด
                log_history = trainer_state.get('log_history', [])
                eval_losses = [log for log in log_history if 'eval_loss' in log]
                
                if eval_losses:
                    latest_eval = eval_losses[-1]
                    eval_loss = latest_eval['eval_loss']
                    step = trainer_state.get('global_step', 0)
                    
                    checkpoints.append({
                        'path': cp_dir,
                        'name': cp_dir.name,
                        'step': step,
                        'eval_loss': eval_loss,
                        'epoch': latest_eval.get('epoch', 0)
                    })
    
    if not checkpoints:
        print("❌ No checkpoints found with eval_loss")
        return
    
    # เรียงตาม eval_loss
    checkpoints.sort(key=lambda x: x['eval_loss'])
    
    print(f"Found {len(checkpoints)} checkpoints with eval_loss:\n")
    
    # แสดง top 5
    print("📊 Top 5 Best Checkpoints (by eval_loss):")
    print()
    
    for i, cp in enumerate(checkpoints[:5], 1):
        marker = "🏆" if i == 1 else f"{i}."
        print(f"{marker} {cp['name']}")
        print(f"   Step: {cp['step']:,}")
        print(f"   Eval Loss: {cp['eval_loss']:.4f}")
        print(f"   Epoch: {cp['epoch']:.2f}")
        print()
    
    # แสดง latest
    latest = max(checkpoints, key=lambda x: x['step'])
    print("📍 Latest Checkpoint:")
    print(f"   {latest['name']}")
    print(f"   Step: {latest['step']:,}")
    print(f"   Eval Loss: {latest['eval_loss']:.4f}")
    print()
    
    # แสดง worst
    worst = checkpoints[-1]
    print("⚠️  Worst Checkpoint:")
    print(f"   {worst['name']}")
    print(f"   Step: {worst['step']:,}")
    print(f"   Eval Loss: {worst['eval_loss']:.4f}")
    print()
    
    # คำแนะนำ
    print("=" * 80)
    print("Recommendations")
    print("=" * 80 + "\n")
    
    best = checkpoints[0]
    
    print("✅ Keep these checkpoints:")
    print(f"   1. Best: {best['name']} (eval_loss: {best['eval_loss']:.4f})")
    print(f"   2. Latest: {latest['name']} (for resume)")
    
    if len(checkpoints) > 2:
        print("\n❌ Can delete these checkpoints:")
        for cp in checkpoints[1:-1]:  # ไม่รวม best และ latest
            if cp['name'] != best['name'] and cp['name'] != latest['name']:
                size = sum(f.stat().st_size for f in cp['path'].rglob('*') if f.is_file())
                size_gb = size / (1024**3)
                print(f"   - {cp['name']} ({size_gb:.2f} GB)")
    
    # คำนวณพื้นที่ที่จะประหยัด
    total_size = 0
    keep_size = 0
    
    for cp in checkpoints:
        size = sum(f.stat().st_size for f in cp['path'].rglob('*') if f.is_file())
        total_size += size
        
        if cp['name'] == best['name'] or cp['name'] == latest['name']:
            keep_size += size
    
    can_delete_size = total_size - keep_size
    
    print(f"\n💾 Storage:")
    print(f"   Total: {total_size/(1024**3):.2f} GB")
    print(f"   Keep: {keep_size/(1024**3):.2f} GB")
    print(f"   Can free: {can_delete_size/(1024**3):.2f} GB")
    
    print()


def main():
    """Main function"""
    
    if len(sys.argv) < 2:
        print("\nUsage: python find_best_checkpoint.py <experiment_path>")
        print("\nExample:")
        print("   python find_best_checkpoint.py ./models/lora_adapters/lao_ocr_20251005_214543")
        print()
        
        # หา experiments
        lora_dir = Path("./models/lora_adapters")
        if lora_dir.exists():
            experiments = [d for d in lora_dir.iterdir() if d.is_dir()]
            
            if experiments:
                print("Found experiments:")
                for exp in sorted(experiments):
                    print(f"   {exp}")
                print("\nRun with one of these paths:")
                print(f"   python find_best_checkpoint.py {experiments[-1]}")
        
        return
    
    experiment_path = sys.argv[1]
    find_best_checkpoint(experiment_path)


if __name__ == "__main__":
    main()
