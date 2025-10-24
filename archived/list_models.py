"""
📋 List All Models
แสดงรายการโมเดลทั้งหมดที่มีในระบบ
"""

import os
from pathlib import Path
import json

def format_size(bytes):
    """แปลงขนาดเป็น GB"""
    return bytes / (1024**3)

def list_models():
    """แสดงรายการโมเดลทั้งหมด"""
    
    print("=" * 80)
    print("📋 รายการโมเดลทั้งหมด")
    print("=" * 80)
    print()
    
    models_dir = Path("./models")
    
    # 1. Base Models
    print("1️⃣  Base Models (โมเดลต้นฉบับ)")
    print("-" * 80)
    base_dir = models_dir / "base_models"
    if base_dir.exists():
        models = [d for d in base_dir.iterdir() if d.is_dir() and d.name != "__pycache__"]
        if models:
            for model_path in sorted(models):
                files = list(model_path.rglob('*'))
                file_count = len([f for f in files if f.is_file()])
                total_size = sum(f.stat().st_size for f in files if f.is_file())
                
                print(f"   📦 {model_path.name}")
                print(f"      Path: {model_path}")
                print(f"      Files: {file_count}")
                print(f"      Size: {format_size(total_size):.2f} GB")
                print()
        else:
            print("   ❌ ไม่พบโมเดล")
            print()
    else:
        print("   ❌ ไม่พบโฟลเดอร์")
        print()
    
    # 2. LoRA Adapters
    print("2️⃣  LoRA Adapters (โมเดลที่ fine-tune แล้ว)")
    print("-" * 80)
    lora_dir = models_dir / "lora_adapters"
    if lora_dir.exists():
        adapters = [d for d in lora_dir.iterdir() if d.is_dir() and d.name != "__pycache__"]
        if adapters:
            for adapter_path in sorted(adapters):
                # อ่าน config ถ้ามี
                config_file = adapter_path / "adapter_config.json"
                if config_file.exists():
                    with open(config_file, 'r') as f:
                        config = json.load(f)
                    print(f"   🎯 {adapter_path.name}")
                    print(f"      Path: {adapter_path}")
                    print(f"      Type: {config.get('peft_type', 'Unknown')}")
                    print(f"      Rank: {config.get('r', 'N/A')}")
                    print(f"      Alpha: {config.get('lora_alpha', 'N/A')}")
                else:
                    print(f"   🎯 {adapter_path.name}")
                    print(f"      Path: {adapter_path}")
                print()
        else:
            print("   ❌ ยังไม่มี LoRA adapter")
            print("   💡 Fine-tune โมเดลเพื่อสร้าง adapter")
            print()
    else:
        print("   ❌ ไม่พบโฟลเดอร์")
        print()
    
    # 3. Merged Models
    print("3️⃣  Merged Models (โมเดลที่ merge แล้ว)")
    print("-" * 80)
    merged_dir = models_dir / "merged_models"
    if merged_dir.exists():
        merged = [d for d in merged_dir.iterdir() if d.is_dir() and d.name != "__pycache__"]
        if merged:
            for model_path in sorted(merged):
                files = list(model_path.rglob('*'))
                file_count = len([f for f in files if f.is_file()])
                total_size = sum(f.stat().st_size for f in files if f.is_file())
                
                print(f"   🔗 {model_path.name}")
                print(f"      Path: {model_path}")
                print(f"      Files: {file_count}")
                print(f"      Size: {format_size(total_size):.2f} GB")
                print()
        else:
            print("   ❌ ยังไม่มีโมเดลที่ merge")
            print("   💡 ใช้ merge_and_optimize.py เพื่อ merge LoRA")
            print()
    else:
        print("   ❌ ไม่พบโฟลเดอร์")
        print()
    
    # 4. Checkpoints
    print("4️⃣  Training Checkpoints")
    print("-" * 80)
    checkpoint_dir = models_dir / "checkpoints"
    if checkpoint_dir.exists():
        experiments = [d for d in checkpoint_dir.iterdir() if d.is_dir()]
        if experiments:
            for exp_path in sorted(experiments, reverse=True):
                checkpoints = [d for d in exp_path.iterdir() if d.is_dir() and d.name.startswith('checkpoint')]
                print(f"   📊 {exp_path.name}")
                print(f"      Checkpoints: {len(checkpoints)}")
                if checkpoints:
                    latest = sorted(checkpoints)[-1]
                    print(f"      Latest: {latest.name}")
                print()
        else:
            print("   ❌ ยังไม่มี checkpoint")
            print()
    else:
        print("   ❌ ไม่พบโฟลเดอร์")
        print()
    
    print("=" * 80)
    print()
    print("💡 คำแนะนำ:")
    print("   - ดาวน์โหลดโมเดล: python download_qwen2_2b.py")
    print("   - Fine-tune: python train_minimal.py --dataset ./datasets/sample_lao")
    print("   - Merge LoRA: python merge_and_optimize.py")
    print()

if __name__ == "__main__":
    list_models()
