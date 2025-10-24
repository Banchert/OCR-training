"""
Fix FlashAttention2 issue
แก้ปัญหา FlashAttention2 สำหรับ Qwen model
"""

import subprocess
import sys
from pathlib import Path

def install_flash_attention():
    """Install flash-attn package"""
    
    print("🔧 Installing FlashAttention2")
    print("=" * 50)
    print()
    print("⚠️ FlashAttention2 ต้องการ:")
    print("  - CUDA-compatible GPU")
    print("  - PyTorch with CUDA")
    print("  - Compilation tools")
    print()
    
    try:
        print("📦 Installing flash-attn...")
        print("⏳ This may take 5-15 minutes (compilation required)")
        
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", 
            "flash-attn", "--no-build-isolation"
        ], capture_output=True, text=True, timeout=1800)  # 30 minutes timeout
        
        if result.returncode == 0:
            print("✅ FlashAttention2 installed successfully!")
            return True
        else:
            print(f"❌ Installation failed: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("⏰ Installation timeout")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def modify_app_for_no_flash_attention():
    """Modify app.py to disable FlashAttention2"""
    
    print("\n🔧 Alternative: Disable FlashAttention2")
    print("=" * 50)
    
    try:
        app_file = Path("app.py")
        
        if not app_file.exists():
            print("❌ app.py not found")
            return False
        
        # Read current content
        with open(app_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Replace FlashAttention2 with eager attention
        old_attention = 'attn_implementation="flash_attention_2"'
        new_attention = 'attn_implementation="eager"'
        
        if old_attention in content:
            content = content.replace(old_attention, new_attention)
            
            # Write back
            with open(app_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print("✅ Modified app.py to use eager attention")
            print("💡 This is slower but works without FlashAttention2")
            return True
        else:
            print("⚠️ FlashAttention2 reference not found in app.py")
            return False
            
    except Exception as e:
        print(f"❌ Error modifying app.py: {e}")
        return False

def create_fixed_app():
    """Create a fixed version of the model loading"""
    
    print("\n🔧 Creating Fixed Model Loader")
    print("=" * 50)
    
    fixed_code = '''
def load_qwen_model_safe(model_path):
    """Load Qwen model with safe attention implementation"""
    
    try:
        from transformers import AutoProcessor, Qwen2VLForConditionalGeneration
        import torch
        
        print(f"🔄 Loading model from: {model_path}")
        
        # Load processor
        processor = AutoProcessor.from_pretrained(
            model_path,
            trust_remote_code=True
        )
        
        # Load model with eager attention (no FlashAttention2)
        model = Qwen2VLForConditionalGeneration.from_pretrained(
            model_path,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True,
            attn_implementation="eager"  # Use eager instead of flash_attention_2
        )
        
        model.eval()
        
        print("✅ Model loaded successfully with eager attention")
        return model, processor
        
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return None, None

# Test the model loading
if __name__ == "__main__":
    model_path = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
    model, processor = load_qwen_model_safe(model_path)
    
    if model and processor:
        print("🎉 Model loading test successful!")
    else:
        print("❌ Model loading test failed")
'''
    
    try:
        fixed_file = Path("test_qwen_loading.py")
        with open(fixed_file, 'w', encoding='utf-8') as f:
            f.write(fixed_code)
        
        print("✅ Created test_qwen_loading.py")
        print("💡 You can test model loading with this file")
        return True
        
    except Exception as e:
        print(f"❌ Error creating fixed loader: {e}")
        return False

def test_model_loading():
    """Test if model can be loaded"""
    
    print("\n🧪 Testing Model Loading")
    print("=" * 50)
    
    try:
        # Test import
        from transformers import AutoProcessor, Qwen2VLForConditionalGeneration
        import torch
        
        model_path = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
        
        if not Path(model_path).exists():
            print("❌ Model directory not found")
            return False
        
        print("🔄 Testing model loading...")
        
        # Try to load processor first
        processor = AutoProcessor.from_pretrained(
            model_path,
            trust_remote_code=True
        )
        
        print("✅ Processor loaded successfully")
        
        # Try to load model with eager attention
        model = Qwen2VLForConditionalGeneration.from_pretrained(
            model_path,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True,
            attn_implementation="eager"  # Safe attention
        )
        
        print("✅ Model loaded successfully!")
        print(f"📊 Model device: {model.device}")
        print(f"🧠 Model dtype: {model.dtype}")
        
        return True
        
    except Exception as e:
        print(f"❌ Model loading failed: {e}")
        return False

def main():
    """Main function"""
    
    print("🔧 Fix FlashAttention2 Issue")
    print("=" * 60)
    print()
    print("Issue: FlashAttention2 package not installed")
    print("Solutions: Install package OR use eager attention")
    print()
    
    # Check GPU availability
    try:
        import torch
        gpu_available = torch.cuda.is_available()
        print(f"🔍 CUDA GPU: {'✅ Available' if gpu_available else '❌ Not available'}")
        
        if gpu_available:
            print(f"   GPU: {torch.cuda.get_device_name()}")
            print(f"   VRAM: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
    except:
        gpu_available = False
        print("🔍 CUDA GPU: ❌ PyTorch CUDA not available")
    
    print()
    
    # Choose solution
    if gpu_available:
        print("Choose solution:")
        print("  [1] Install FlashAttention2 (recommended for speed)")
        print("  [2] Use eager attention (slower but works)")
        print("  [3] Test current model loading")
        print("  [0] Exit")
        
        choice = input("\nChoice (0-3): ").strip()
        
        if choice == "1":
            success = install_flash_attention()
            if success:
                print("\n🎉 FlashAttention2 installed!")
                print("Now you can use the original app.py")
            else:
                print("\n⚠️ Installation failed. Using eager attention instead...")
                modify_app_for_no_flash_attention()
                
        elif choice == "2":
            modify_app_for_no_flash_attention()
            create_fixed_app()
            
        elif choice == "3":
            test_model_loading()
            
        else:
            print("👋 Goodbye!")
            return
    else:
        print("⚠️ No CUDA GPU detected. Using CPU-compatible settings...")
        modify_app_for_no_flash_attention()
        create_fixed_app()
    
    # Final test
    print(f"\n{'='*60}")
    print("🧪 Final Test")
    print("="*60)
    
    success = test_model_loading()
    
    if success:
        print("\n🎉 Success!")
        print("Model is ready to use!")
        print("\nNext steps:")
        print("1. RUN.bat → [1] Start Application")
        print("2. Go to Testing Tab")
        print("3. Select 'Qwen2-VL-2B (Original)'")
        print("4. Test OCR with your images!")
    else:
        print("\n❌ Still having issues")
        print("Try:")
        print("1. Check GPU drivers")
        print("2. Reinstall PyTorch with CUDA")
        print("3. Use CPU-only mode")

if __name__ == "__main__":
    main()
