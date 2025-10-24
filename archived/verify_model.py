"""
Verify Qwen2-VL-2B Model
ตรวจสอบว่าโมเดล Qwen2-VL-2B พร้อมใช้งานหรือไม่
"""

import sys
from pathlib import Path

def check_model_files():
    """ตรวจสอบไฟล์โมเดล"""
    
    print("=" * 60)
    print("  🔍 Qwen2-VL-2B Model Verification")
    print("=" * 60)
    print()
    
    model_path = Path("./models/base_models/Qwen_Qwen2-VL-2B-Instruct")
    
    # Check directory
    print(f"📁 Model Path: {model_path}")
    if not model_path.exists():
        print("❌ Model directory NOT FOUND")
        print()
        print("Please download the model:")
        print("  python download_model.py --model Qwen/Qwen2-VL-2B-Instruct")
        return False
    
    print("✅ Model directory exists")
    print()
    
    # Check essential files
    print("📋 Checking Essential Files:")
    print("-" * 60)
    
    essential_files = {
        "config.json": "Model configuration",
        "tokenizer.json": "Tokenizer data",
        "tokenizer_config.json": "Tokenizer config",
        "preprocessor_config.json": "Preprocessor config",
        "generation_config.json": "Generation config"
    }
    
    all_present = True
    for filename, description in essential_files.items():
        file_path = model_path / filename
        if file_path.exists():
            size_kb = file_path.stat().st_size / 1024
            print(f"  ✅ {filename:<30} ({size_kb:.1f} KB) - {description}")
        else:
            print(f"  ❌ {filename:<30} MISSING - {description}")
            all_present = False
    
    print()
    
    # Check model weights
    print("🧠 Checking Model Weight Files:")
    print("-" * 60)
    
    model_files = sorted(model_path.glob("model*.safetensors"))
    
    if not model_files:
        print("  ❌ NO model weight files found!")
        all_present = False
    else:
        total_size = 0
        for model_file in model_files:
            size_gb = model_file.stat().st_size / (1024**3)
            total_size += size_gb
            print(f"  ✅ {model_file.name:<30} ({size_gb:.2f} GB)")
        
        print()
        print(f"  📊 Total Model Size: {total_size:.2f} GB")
        
        if total_size < 3.5:
            print(f"  ⚠️  Warning: Model size seems small (expected ~4 GB)")
            all_present = False
        elif total_size > 5.0:
            print(f"  ⚠️  Warning: Model size seems large (expected ~4 GB)")
    
    print()
    
    # Summary
    print("=" * 60)
    if all_present:
        print("  ✅ MODEL READY FOR USE")
        print("=" * 60)
        print()
        print("You can now:")
        print("  1. Run OCR tests: python qwen_ocr_working.py")
        print("  2. Start Gradio UI: python app.py")
        print("  3. Test inference: python test_ocr_inference.py <image.png>")
        return True
    else:
        print("  ❌ MODEL INCOMPLETE")
        print("=" * 60)
        print()
        print("Please download the model:")
        print("  python download_model.py --model Qwen/Qwen2-VL-2B-Instruct")
        return False

def check_dependencies():
    """ตรวจสอบ dependencies"""
    
    print()
    print("=" * 60)
    print("  📦 Checking Dependencies")
    print("=" * 60)
    print()
    
    deps = {
        "torch": "PyTorch",
        "transformers": "Transformers",
        "PIL": "Pillow (Image processing)",
        "gradio": "Gradio (UI)"
    }
    
    all_ok = True
    for module, name in deps.items():
        try:
            __import__(module)
            print(f"  ✅ {name}")
        except ImportError:
            print(f"  ❌ {name} - NOT INSTALLED")
            all_ok = False
    
    print()
    
    if not all_ok:
        print("Install missing packages:")
        print("  pip install torch transformers pillow gradio")
        print()
    
    return all_ok

def check_gpu():
    """ตรวจสอบ GPU"""
    
    print()
    print("=" * 60)
    print("  🎮 GPU Status")
    print("=" * 60)
    print()
    
    try:
        import torch
        
        if torch.cuda.is_available():
            print(f"  ✅ CUDA Available")
            print(f"  ✅ GPU: {torch.cuda.get_device_name(0)}")
            
            total_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            print(f"  ✅ VRAM: {total_memory:.1f} GB")
            
            if total_memory >= 8:
                print(f"  ✅ Sufficient VRAM for Qwen2-VL-2B")
            else:
                print(f"  ⚠️  Low VRAM (recommended: 8+ GB)")
        else:
            print(f"  ⚠️  CUDA not available (will use CPU - very slow)")
        
        print()
        
    except Exception as e:
        print(f"  ❌ Error checking GPU: {e}")
        print()

def main():
    """Main verification"""
    
    print()
    
    # Check dependencies first
    if not check_dependencies():
        print("❌ Missing dependencies. Please install them first.")
        return
    
    # Check GPU
    check_gpu()
    
    # Check model files
    if check_model_files():
        print()
        print("🎉 All checks passed! Model is ready to use.")
    else:
        print()
        print("⚠️  Model verification failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
