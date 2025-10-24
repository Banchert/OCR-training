"""
🗂️ Setup Models Directory Structure
สร้างโครงสร้างโฟลเดอร์สำหรับจัดเก็บโมเดล
"""

import os
from pathlib import Path
import shutil

def setup_model_directories():
    """สร้างโครงสร้างโฟลเดอร์สำหรับโมเดล"""
    
    print("=" * 70)
    print("🗂️  Setup Models Directory Structure")
    print("=" * 70)
    print()
    
    base_dir = Path("./models")
    
    # โครงสร้างโฟลเดอร์
    directories = {
        "base_models": "โมเดลต้นฉบับที่ดาวน์โหลดมา (Qwen2-VL, Qwen2.5-VL)",
        "lora_adapters": "LoRA adapters ที่ fine-tune แล้ว",
        "merged_models": "โมเดลที่ merge LoRA เข้ากับ base model แล้ว",
        "quantized": "โมเดลที่ quantize แล้ว (GGUF, AWQ, etc.)",
        "checkpoints": "Checkpoints ระหว่าง training"
    }
    
    print("📁 สร้างโฟลเดอร์:")
    print()
    
    for dir_name, description in directories.items():
        dir_path = base_dir / dir_name
        dir_path.mkdir(parents=True, exist_ok=True)
        
        # สร้าง .gitkeep เพื่อให้ git track โฟลเดอร์ว่าง
        gitkeep = dir_path / ".gitkeep"
        gitkeep.touch()
        
        # สร้าง README.md ในแต่ละโฟลเดอร์
        readme = dir_path / "README.md"
        with open(readme, 'w', encoding='utf-8') as f:
            f.write(f"# {dir_name}\n\n")
            f.write(f"{description}\n\n")
            
            if dir_name == "base_models":
                f.write("## โมเดลที่รองรับ:\n\n")
                f.write("- **Qwen2-VL-2B-Instruct** (~4-5 GB)\n")
                f.write("  - เหมาะสำหรับ GPU 8 GB ขึ้นไป\n")
                f.write("  - ดาวน์โหลด: `python download_qwen2_2b.py`\n\n")
                f.write("- **Qwen2-VL-7B-Instruct** (~14-15 GB)\n")
                f.write("  - เหมาะสำหรับ GPU 16 GB ขึ้นไป\n")
                f.write("  - ดาวน์โหลด: `python download_qwen2_7b.py`\n\n")
                f.write("- **Qwen2.5-VL-2B-Instruct** (~4-5 GB)\n")
                f.write("  - เวอร์ชันใหม่กว่า Qwen2\n")
                f.write("  - ประสิทธิภาพดีขึ้น\n\n")
                
            elif dir_name == "lora_adapters":
                f.write("## โครงสร้าง:\n\n")
                f.write("```\n")
                f.write("lora_adapters/\n")
                f.write("├── lao_ocr_v1/\n")
                f.write("│   ├── adapter_config.json\n")
                f.write("│   ├── adapter_model.safetensors\n")
                f.write("│   └── training_args.json\n")
                f.write("├── lao_ocr_v2/\n")
                f.write("└── ...\n")
                f.write("```\n\n")
                f.write("## การใช้งาน:\n\n")
                f.write("```python\n")
                f.write("from peft import PeftModel\n")
                f.write("model = PeftModel.from_pretrained(base_model, './models/lora_adapters/lao_ocr_v1')\n")
                f.write("```\n\n")
                
            elif dir_name == "merged_models":
                f.write("## โครงสร้าง:\n\n")
                f.write("```\n")
                f.write("merged_models/\n")
                f.write("├── qwen2-vl-2b-lao-ocr/\n")
                f.write("│   ├── config.json\n")
                f.write("│   ├── model.safetensors\n")
                f.write("│   ├── tokenizer.json\n")
                f.write("│   └── ...\n")
                f.write("└── ...\n")
                f.write("```\n\n")
                f.write("## การ merge:\n\n")
                f.write("```bash\n")
                f.write("python merge_and_optimize.py --lora ./models/lora_adapters/lao_ocr_v1\n")
                f.write("```\n\n")
                
            elif dir_name == "quantized":
                f.write("## รูปแบบที่รองรับ:\n\n")
                f.write("- **GGUF** - สำหรับ llama.cpp, Ollama\n")
                f.write("- **AWQ** - 4-bit quantization\n")
                f.write("- **GPTQ** - 4-bit quantization\n\n")
                
            elif dir_name == "checkpoints":
                f.write("## โครงสร้าง:\n\n")
                f.write("```\n")
                f.write("checkpoints/\n")
                f.write("├── experiment_20250104_143000/\n")
                f.write("│   ├── checkpoint-100/\n")
                f.write("│   ├── checkpoint-200/\n")
                f.write("│   └── checkpoint-300/\n")
                f.write("└── ...\n")
                f.write("```\n\n")
        
        print(f"  ✅ {dir_name:<20} - {description}")
    
    print()
    print("=" * 70)
    print("✅ สร้างโครงสร้างโฟลเดอร์สำเร็จ!")
    print("=" * 70)
    print()
    
    # แสดงโครงสร้าง
    print("📂 โครงสร้างโฟลเดอร์:")
    print()
    print("models/")
    for dir_name in directories.keys():
        print(f"├── {dir_name}/")
        print(f"│   ├── .gitkeep")
        print(f"│   └── README.md")
    print()
    
    return base_dir


def check_existing_models():
    """ตรวจสอบโมเดลที่มีอยู่"""
    
    print("=" * 70)
    print("🔍 ตรวจสอบโมเดลที่มีอยู่")
    print("=" * 70)
    print()
    
    models_dir = Path("./models")
    
    # ตรวจสอบโมเดลต้นฉบับ
    print("📦 Base Models:")
    print()
    
    base_models = [
        "Qwen_Qwen2-VL-2B-Instruct",
        "Qwen_Qwen2.5-VL-2B-Instruct",
        "Qwen2-VL-2B-Instruct",
        "Qwen2-VL-7B-Instruct",
        "Qwen2.5-VL-2B-Instruct"
    ]
    
    found_models = []
    
    for model_name in base_models:
        model_path = models_dir / model_name
        if model_path.exists():
            # ตรวจสอบว่ามีไฟล์โมเดลจริงๆ หรือเปล่า
            has_files = any(model_path.iterdir())
            if has_files:
                # นับจำนวนไฟล์
                files = list(model_path.rglob('*'))
                file_count = len([f for f in files if f.is_file()])
                
                # คำนวณขนาด
                total_size = sum(f.stat().st_size for f in files if f.is_file())
                size_gb = total_size / (1024**3)
                
                print(f"  ✅ {model_name}")
                print(f"     📁 Path: {model_path}")
                print(f"     📊 Files: {file_count}")
                print(f"     💾 Size: {size_gb:.2f} GB")
                print()
                
                found_models.append({
                    'name': model_name,
                    'path': model_path,
                    'files': file_count,
                    'size_gb': size_gb
                })
            else:
                print(f"  ⚠️  {model_name} - โฟลเดอร์ว่าง")
                print()
        else:
            print(f"  ❌ {model_name} - ไม่พบ")
            print()
    
    if not found_models:
        print("  ❌ ไม่พบโมเดลที่ดาวน์โหลดแล้ว")
        print()
        print("  💡 ดาวน์โหลดโมเดล:")
        print("     python download_qwen2_2b.py")
        print()
    
    print("=" * 70)
    print()
    
    return found_models


def organize_models(found_models):
    """จัดระเบียบโมเดลที่พบ"""
    
    if not found_models:
        return
    
    print("=" * 70)
    print("🗂️  จัดระเบียบโมเดล")
    print("=" * 70)
    print()
    
    base_models_dir = Path("./models/base_models")
    
    for model in found_models:
        model_path = model['path']
        model_name = model['name']
        
        # ตรวจสอบว่าอยู่ใน base_models แล้วหรือยัง
        if "base_models" in str(model_path):
            print(f"  ✅ {model_name} - อยู่ในตำแหน่งที่ถูกต้องแล้ว")
            continue
        
        # ย้ายไปยัง base_models
        new_path = base_models_dir / model_name
        
        print(f"  📦 {model_name}")
        print(f"     จาก: {model_path}")
        print(f"     ไป:   {new_path}")
        
        response = input(f"     ต้องการย้ายไหม? (y/n): ")
        
        if response.lower() == 'y':
            try:
                if new_path.exists():
                    print(f"     ⚠️  ปลายทางมีอยู่แล้ว - ข้าม")
                else:
                    shutil.move(str(model_path), str(new_path))
                    print(f"     ✅ ย้ายสำเร็จ")
            except Exception as e:
                print(f"     ❌ เกิดข้อผิดพลาด: {e}")
        else:
            print(f"     ⏭️  ข้าม")
        
        print()
    
    print("=" * 70)
    print()


def create_model_info_script():
    """สร้างสคริปต์แสดงข้อมูลโมเดล"""
    
    script_path = Path("./list_models.py")
    
    script_content = '''"""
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
'''
    
    with open(script_path, 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    print(f"✅ สร้างสคริปต์: {script_path}")
    print()


def main():
    """Main function"""
    
    print()
    
    # 1. สร้างโครงสร้างโฟลเดอร์
    setup_model_directories()
    
    # 2. ตรวจสอบโมเดลที่มีอยู่
    found_models = check_existing_models()
    
    # 3. จัดระเบียบโมเดล
    if found_models:
        organize_models(found_models)
    
    # 4. สร้างสคริปต์แสดงข้อมูล
    create_model_info_script()
    
    print("=" * 70)
    print("✅ เสร็จสิ้น!")
    print("=" * 70)
    print()
    print("📝 ขั้นตอนถัดไป:")
    print()
    print("1. ดูรายการโมเดล:")
    print("   python list_models.py")
    print()
    print("2. ดาวน์โหลดโมเดล (ถ้ายังไม่มี):")
    print("   python download_qwen2_2b.py")
    print()
    print("3. Fine-tune โมเดล:")
    print("   python train_minimal.py --dataset ./datasets/sample_lao")
    print()
    print("4. ดูโมเดลที่ fine-tune แล้ว:")
    print("   ls models/lora_adapters/")
    print()

if __name__ == "__main__":
    main()
