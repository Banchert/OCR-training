"""
ลบ checkpoints ที่ไม่จำเป็น (เก็บแค่ best และ latest)
"""

import json
from pathlib import Path
import shutil
import sys


def cleanup_checkpoints(experiment_path, dry_run=True):
    """ลบ checkpoints ที่ไม่จำเป็น"""
    
    experiment_path = Path(experiment_path)
    
    print("\n" + "=" * 80)
    print("Cleanup Checkpoints")
    print("=" * 80 + "\n")
    
    if dry_run:
        print("⚠️  DRY RUN MODE - No files will be deleted")
        print("   Run with --delete to actually delete files")
        print()
    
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
                    
                    # คำนวณขนาด
                    size = sum(f.stat().st_size for f in cp_dir.rglob('*') if f.is_file())
                    
                    checkpoints.append({
                        'path': cp_dir,
                        'name': cp_dir.name,
                        'step': step,
                        'eval_loss': eval_loss,
                        'size': size
                    })
    
    if not checkpoints:
        print("❌ No checkpoints found")
        return
    
    # หา best และ latest
    best = min(checkpoints, key=lambda x: x['eval_loss'])
    latest = max(checkpoints, key=lambda x: x['step'])
    
    print(f"Found {len(checkpoints)} checkpoints\n")
    
    print("✅ Will KEEP:")
    print(f"   🏆 Best: {best['name']} (eval_loss: {best['eval_loss']:.4f})")
    print(f"   📍 Latest: {latest['name']} (step: {latest['step']:,})")
    print()
    
    # หา checkpoints ที่จะลบ
    to_delete = []
    for cp in checkpoints:
        if cp['name'] != best['name'] and cp['name'] != latest['name']:
            to_delete.append(cp)
    
    if not to_delete:
        print("✅ No checkpoints to delete")
        return
    
    print(f"❌ Will DELETE ({len(to_delete)} checkpoints):")
    
    total_size = 0
    for cp in to_delete:
        size_gb = cp['size'] / (1024**3)
        total_size += cp['size']
        print(f"   - {cp['name']} ({size_gb:.2f} GB, eval_loss: {cp['eval_loss']:.4f})")
    
    print()
    print(f"💾 Total space to free: {total_size/(1024**3):.2f} GB")
    print()
    
    # ลบ
    if not dry_run:
        print("🗑️  Deleting...")
        
        for cp in to_delete:
            try:
                print(f"   Deleting {cp['name']}...", end=" ")
                shutil.rmtree(cp['path'])
                print("✅")
            except Exception as e:
                print(f"❌ Error: {e}")
        
        print()
        print("✅ Cleanup complete!")
    else:
        print("ℹ️  To actually delete, run:")
        print(f"   python cleanup_checkpoints.py {experiment_path} --delete")
    
    print()


def main():
    """Main function"""
    
    if len(sys.argv) < 2:
        print("\nUsage: python cleanup_checkpoints.py <experiment_path> [--delete]")
        print("\nExample:")
        print("   python cleanup_checkpoints.py ./models/lora_adapters/lao_ocr_20251005_214543")
        print("   python cleanup_checkpoints.py ./models/lora_adapters/lao_ocr_20251005_214543 --delete")
        print()
        print("⚠️  By default, runs in DRY RUN mode (no files deleted)")
        print("   Add --delete to actually delete files")
        print()
        
        # หา experiments
        lora_dir = Path("./models/lora_adapters")
        if lora_dir.exists():
            experiments = [d for d in lora_dir.iterdir() if d.is_dir()]
            
            if experiments:
                print("Found experiments:")
                for exp in sorted(experiments):
                    print(f"   {exp}")
        
        return
    
    experiment_path = sys.argv[1]
    delete = '--delete' in sys.argv
    
    cleanup_checkpoints(experiment_path, dry_run=not delete)


if __name__ == "__main__":
    main()
