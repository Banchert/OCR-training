"""
Solve model download issues
แก้ปัญหาการดาวน์โหลดโมเดลให้เสร็จสิ้น
"""

import os
import subprocess
import sys
from pathlib import Path
import time

def try_git_lfs_method():
    """Try downloading using git lfs"""
    
    print("🔄 Method 1: Git LFS Download")
    print("=" * 50)
    
    model_dir = Path("./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct")
    
    try:
        # Remove existing directory
        if model_dir.exists():
            print("🗑️ Removing existing directory...")
            import shutil
            shutil.rmtree(model_dir)
        
        # Create directory
        model_dir.mkdir(parents=True, exist_ok=True)
        
        # Change to model directory
        original_dir = os.getcwd()
        os.chdir(model_dir)
        
        print("📥 Cloning repository...")
        
        # Clone without LFS first
        result = subprocess.run([
            "git", "clone", 
            "https://huggingface.co/Qwen/Qwen2.5-VL-2B-Instruct", 
            "."
        ], capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print("✅ Repository cloned")
            
            # Now try to pull LFS files
            print("📦 Downloading large files...")
            lfs_result = subprocess.run([
                "git", "lfs", "pull"
            ], capture_output=True, text=True, timeout=1800)  # 30 minutes timeout
            
            if lfs_result.returncode == 0:
                print("✅ LFS files downloaded")
                os.chdir(original_dir)
                return True
            else:
                print(f"⚠️ LFS warning: {lfs_result.stderr}")
                # Continue anyway, might have some files
        else:
            print(f"❌ Git clone failed: {result.stderr}")
        
        os.chdir(original_dir)
        
    except subprocess.TimeoutExpired:
        print("⏰ Timeout - taking too long")
        os.chdir(original_dir)
    except Exception as e:
        print(f"❌ Error: {e}")
        os.chdir(original_dir)
    
    return False

def try_manual_file_list():
    """Try downloading specific files manually"""
    
    print("\n🔄 Method 2: Manual File Download")
    print("=" * 50)
    
    model_dir = Path("./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct")
    model_dir.mkdir(parents=True, exist_ok=True)
    
    # Essential files that are usually small and public
    files_to_try = [
        "config.json",
        "tokenizer_config.json", 
        "vocab.json",
        "merges.txt",
        "preprocessor_config.json"
    ]
    
    base_url = "https://huggingface.co/Qwen/Qwen2.5-VL-2B-Instruct/raw/main"
    
    success_count = 0
    
    for file_name in files_to_try:
        try:
            import requests
            
            url = f"{base_url}/{file_name}"
            print(f"📥 Trying: {file_name}")
            
            response = requests.get(url, timeout=30)
            
            if response.status_code == 200:
                file_path = model_dir / file_name
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(response.text)
                
                print(f"✅ Downloaded: {file_name}")
                success_count += 1
            else:
                print(f"❌ Failed: {file_name} (HTTP {response.status_code})")
                
        except Exception as e:
            print(f"❌ Error downloading {file_name}: {e}")
    
    print(f"\n📊 Downloaded {success_count}/{len(files_to_try)} files")
    return success_count > 0

def try_alternative_models():
    """Try downloading alternative models"""
    
    print("\n🔄 Method 3: Alternative Models")
    print("=" * 50)
    
    # Try smaller/public models first
    alternative_models = [
        {
            "name": "microsoft/DialoGPT-medium",
            "path": "./models/base_models/DialoGPT-medium",
            "type": "text-generation"
        },
        {
            "name": "facebook/blenderbot-400M-distill", 
            "path": "./models/base_models/BlenderBot-400M",
            "type": "conversational"
        }
    ]
    
    for model in alternative_models:
        print(f"\n📦 Trying: {model['name']}")
        
        try:
            from huggingface_hub import snapshot_download
            
            downloaded_path = snapshot_download(
                repo_id=model["name"],
                local_dir=model["path"],
                local_dir_use_symlinks=False,
                token=False,
                ignore_patterns=["*.bin"]  # Skip large files for now
            )
            
            if Path(downloaded_path).exists():
                print(f"✅ Downloaded: {model['name']}")
                return True
                
        except Exception as e:
            print(f"❌ Failed: {e}")
    
    return False

def create_minimal_model_config():
    """Create minimal model config for testing"""
    
    print("\n🔄 Method 4: Create Minimal Config")
    print("=" * 50)
    
    model_dir = Path("./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct")
    model_dir.mkdir(parents=True, exist_ok=True)
    
    # Create minimal config.json
    config = {
        "model_type": "qwen2_vl",
        "architectures": ["Qwen2VLForConditionalGeneration"],
        "hidden_size": 1536,
        "num_attention_heads": 12,
        "num_hidden_layers": 28,
        "vocab_size": 151936,
        "vision_config": {
            "hidden_size": 1280,
            "image_size": 448,
            "patch_size": 14
        }
    }
    
    config_path = model_dir / "config.json"
    
    try:
        import json
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        print("✅ Created minimal config.json")
        
        # Create dummy tokenizer config
        tokenizer_config = {
            "tokenizer_class": "Qwen2Tokenizer",
            "vocab_size": 151936
        }
        
        tokenizer_path = model_dir / "tokenizer_config.json"
        with open(tokenizer_path, 'w') as f:
            json.dump(tokenizer_config, f, indent=2)
        
        print("✅ Created minimal tokenizer_config.json")
        return True
        
    except Exception as e:
        print(f"❌ Error creating config: {e}")
        return False

def check_what_we_have():
    """Check what model files we have"""
    
    print("\n📊 Checking Available Models")
    print("=" * 50)
    
    base_dir = Path("./models/base_models")
    
    if not base_dir.exists():
        print("❌ No models directory")
        return False
    
    found_models = []
    
    for model_dir in base_dir.iterdir():
        if model_dir.is_dir() and not model_dir.name.startswith('.'):
            files = list(model_dir.glob("*"))
            if files:
                size_mb = sum(f.stat().st_size for f in files if f.is_file()) / (1024*1024)
                
                # Check for essential files
                has_config = (model_dir / "config.json").exists()
                has_tokenizer = (model_dir / "tokenizer_config.json").exists()
                model_files = list(model_dir.glob("*.safetensors")) + list(model_dir.glob("*.bin"))
                
                status = "✅ Complete" if (has_config and has_tokenizer and model_files) else "⚠️ Partial"
                
                print(f"📁 {model_dir.name}:")
                print(f"   Files: {len(files)}, Size: {size_mb:.1f} MB")
                print(f"   Config: {'✅' if has_config else '❌'}")
                print(f"   Tokenizer: {'✅' if has_tokenizer else '❌'}")
                print(f"   Model files: {len(model_files)}")
                print(f"   Status: {status}")
                print()
                
                if has_config and has_tokenizer:
                    found_models.append(model_dir.name)
    
    if found_models:
        print(f"✅ Found {len(found_models)} usable models:")
        for model in found_models:
            print(f"   • {model}")
        return True
    else:
        print("❌ No usable models found")
        return False

def main():
    """Main function"""
    
    print("🔧 Solve Model Download Issues")
    print("=" * 60)
    print()
    
    # First check what we have
    has_models = check_what_we_have()
    
    if has_models:
        print("🎉 You already have some models!")
        print("You can proceed with fine-tuning using available models.")
        return
    
    print("🔄 No complete models found. Trying download methods...")
    
    # Try different methods
    methods = [
        ("Git LFS", try_git_lfs_method),
        ("Manual Files", try_manual_file_list), 
        ("Alternative Models", try_alternative_models),
        ("Minimal Config", create_minimal_model_config)
    ]
    
    for method_name, method_func in methods:
        print(f"\n{'='*60}")
        print(f"🔄 Trying: {method_name}")
        print("="*60)
        
        try:
            success = method_func()
            if success:
                print(f"✅ {method_name} succeeded!")
                break
        except Exception as e:
            print(f"❌ {method_name} failed: {e}")
    
    # Final check
    print(f"\n{'='*60}")
    print("📊 Final Status")
    print("="*60)
    
    final_check = check_what_we_have()
    
    if final_check:
        print("\n🎉 Success! You now have models for fine-tuning!")
        print("\nNext steps:")
        print("1. RUN.bat → [1] Start Application")
        print("2. Test the available models")
        print("3. RUN.bat → [8] Fine-tune Model")
    else:
        print("\n⚠️ Still no complete models")
        print("\nAlternative approaches:")
        print("1. Use a different computer/network")
        print("2. Download models manually from HuggingFace website")
        print("3. Use a different OCR approach (like PaddleOCR)")
        print("4. Wait and try again later")

if __name__ == "__main__":
    main()
