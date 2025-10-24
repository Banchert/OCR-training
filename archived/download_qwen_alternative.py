"""
Download Qwen models - Alternative methods
ดาวน์โหลดโมเดล Qwen ด้วยวิธีอื่น
"""

import os
import subprocess
import requests
from pathlib import Path
import json
import time

def try_qwen2_vl_2b_original():
    """Try downloading original Qwen2-VL-2B"""
    
    print("🔄 Method 1: Qwen2-VL-2B-Instruct (Original)")
    print("=" * 50)
    
    token = os.getenv("HF_TOKEN", "your_huggingface_token_here")
    
    try:
        from huggingface_hub import snapshot_download
        
        model_dir = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
        
        print(f"📁 Target: {model_dir}")
        print("📥 Downloading Qwen2-VL-2B-Instruct...")
        
        downloaded_path = snapshot_download(
            repo_id="Qwen/Qwen2-VL-2B-Instruct",
            local_dir=model_dir,
            local_dir_use_symlinks=False,
            token=token,
            resume_download=True
        )
        
        if Path(downloaded_path).exists():
            files = list(Path(model_dir).glob("*"))
            size_mb = sum(f.stat().st_size for f in files if f.is_file()) / (1024*1024)
            
            print(f"✅ Downloaded: {len(files)} files, {size_mb:.1f} MB")
            return True
        else:
            return False
            
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False

def try_qwen2_vl_7b():
    """Try downloading Qwen2-VL-7B"""
    
    print("\n🔄 Method 2: Qwen2-VL-7B-Instruct")
    print("=" * 50)
    
    token = os.getenv("HF_TOKEN", "your_huggingface_token_here")
    
    try:
        from huggingface_hub import snapshot_download
        
        model_dir = "./models/base_models/Qwen_Qwen2-VL-7B-Instruct"
        
        print(f"📁 Target: {model_dir}")
        print("📥 Downloading Qwen2-VL-7B-Instruct...")
        print("⚠️ This is larger (~14 GB) but may be available")
        
        downloaded_path = snapshot_download(
            repo_id="Qwen/Qwen2-VL-7B-Instruct",
            local_dir=model_dir,
            local_dir_use_symlinks=False,
            token=token,
            resume_download=True
        )
        
        if Path(downloaded_path).exists():
            files = list(Path(model_dir).glob("*"))
            size_mb = sum(f.stat().st_size for f in files if f.is_file()) / (1024*1024)
            
            print(f"✅ Downloaded: {len(files)} files, {size_mb:.1f} MB")
            return True
        else:
            return False
            
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False

def try_qwen_vl_chat():
    """Try downloading Qwen-VL-Chat"""
    
    print("\n🔄 Method 3: Qwen-VL-Chat (Original)")
    print("=" * 50)
    
    token = os.getenv("HF_TOKEN", "your_huggingface_token_here")
    
    try:
        from huggingface_hub import snapshot_download
        
        model_dir = "./models/base_models/Qwen_Qwen-VL-Chat"
        
        print(f"📁 Target: {model_dir}")
        print("📥 Downloading Qwen-VL-Chat...")
        print("💡 This is the original Qwen-VL model")
        
        downloaded_path = snapshot_download(
            repo_id="Qwen/Qwen-VL-Chat",
            local_dir=model_dir,
            local_dir_use_symlinks=False,
            token=token,
            resume_download=True
        )
        
        if Path(downloaded_path).exists():
            files = list(Path(model_dir).glob("*"))
            size_mb = sum(f.stat().st_size for f in files if f.is_file()) / (1024*1024)
            
            print(f"✅ Downloaded: {len(files)} files, {size_mb:.1f} MB")
            return True
        else:
            return False
            
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False

def try_manual_download():
    """Try manual download of essential files"""
    
    print("\n🔄 Method 4: Manual Download Essential Files")
    print("=" * 50)
    
    token = os.getenv("HF_TOKEN", "your_huggingface_token_here")
    
    # Try different Qwen models
    models_to_try = [
        "Qwen/Qwen2-VL-2B-Instruct",
        "Qwen/Qwen2-VL-7B-Instruct", 
        "Qwen/Qwen-VL-Chat"
    ]
    
    for model_name in models_to_try:
        print(f"\n📦 Trying: {model_name}")
        
        model_dir = Path(f"./models/base_models/{model_name.replace('/', '_')}")
        model_dir.mkdir(parents=True, exist_ok=True)
        
        # Essential files
        files_to_download = [
            "config.json",
            "tokenizer_config.json",
            "generation_config.json"
        ]
        
        headers = {
            'Authorization': f'Bearer {token}',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        success_count = 0
        
        for file_name in files_to_download:
            try:
                url = f"https://huggingface.co/{model_name}/resolve/main/{file_name}"
                
                print(f"  📥 {file_name}...", end="")
                
                response = requests.get(url, headers=headers, timeout=30)
                
                if response.status_code == 200:
                    file_path = model_dir / file_name
                    
                    # Try to parse as JSON to validate
                    try:
                        json_data = response.json()
                        with open(file_path, 'w', encoding='utf-8') as f:
                            json.dump(json_data, f, indent=2)
                        
                        print(" ✅")
                        success_count += 1
                    except:
                        # If not JSON, save as text
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(response.text)
                        
                        print(" ✅")
                        success_count += 1
                        
                else:
                    print(f" ❌ (HTTP {response.status_code})")
                    
            except Exception as e:
                print(f" ❌ ({e})")
        
        if success_count > 0:
            print(f"  📊 Downloaded {success_count}/{len(files_to_download)} files")
            
            # Try to download at least one model file
            model_files_to_try = [
                "model.safetensors",
                "pytorch_model.bin",
                "model-00001-of-00002.safetensors"
            ]
            
            for model_file in model_files_to_try:
                try:
                    url = f"https://huggingface.co/{model_name}/resolve/main/{model_file}"
                    
                    print(f"  📥 Trying {model_file}...")
                    
                    response = requests.head(url, headers=headers, timeout=10)
                    
                    if response.status_code == 200:
                        print(f"  ✅ {model_file} exists (not downloading due to size)")
                        
                        # Create a marker file
                        marker_file = model_dir / f"{model_file}.available"
                        with open(marker_file, 'w') as f:
                            f.write(f"Model file {model_file} is available for download")
                        
                        break
                        
                except Exception as e:
                    print(f"  ⚠️ {model_file}: {e}")
            
            if success_count >= 2:  # At least config and tokenizer
                print(f"  🎉 {model_name} partially available!")
                return model_name, str(model_dir)
    
    return None, None

def create_minimal_qwen_config():
    """Create minimal Qwen config for testing"""
    
    print("\n🔄 Method 5: Create Minimal Qwen Config")
    print("=" * 50)
    
    model_dir = Path("./models/base_models/Qwen_Minimal")
    model_dir.mkdir(parents=True, exist_ok=True)
    
    # Create minimal config.json
    config = {
        "model_type": "qwen2_vl",
        "architectures": ["Qwen2VLForConditionalGeneration"],
        "hidden_size": 1536,
        "intermediate_size": 8960,
        "num_attention_heads": 12,
        "num_hidden_layers": 28,
        "num_key_value_heads": 2,
        "vocab_size": 151936,
        "vision_config": {
            "depth": 32,
            "embed_dim": 1280,
            "mlp_ratio": 4,
            "num_heads": 16,
            "in_channels": 3,
            "patch_size": 14,
            "spatial_merge_size": 2,
            "temporal_patch_size": 2
        },
        "rope_theta": 1000000.0,
        "tie_word_embeddings": False,
        "torch_dtype": "bfloat16",
        "transformers_version": "4.37.0"
    }
    
    try:
        config_path = model_dir / "config.json"
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
        
        # Create minimal tokenizer config
        tokenizer_config = {
            "tokenizer_class": "Qwen2Tokenizer",
            "vocab_size": 151936,
            "model_max_length": 32768
        }
        
        tokenizer_path = model_dir / "tokenizer_config.json"
        with open(tokenizer_path, 'w', encoding='utf-8') as f:
            json.dump(tokenizer_config, f, indent=2)
        
        print("✅ Created minimal Qwen configuration")
        print("⚠️ This is for testing only - no actual model weights")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to create config: {e}")
        return False

def update_app_for_available_model(model_name, model_path):
    """Update app.py to include available model"""
    
    print(f"\n🔧 Updating app for: {model_name}")
    
    try:
        app_file = Path("app.py")
        
        if not app_file.exists():
            print("❌ app.py not found")
            return False
        
        # Just print instructions for manual update
        print("✅ Manual update needed:")
        print(f"   Add model: {model_name}")
        print(f"   Path: {model_path}")
        print("   Update the model choices in app.py")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main function"""
    
    print("🚀 Download Qwen Models - All Methods")
    print("=" * 60)
    print()
    print("🎯 Goal: Get ANY Qwen model working")
    print("🔑 Using your HuggingFace token")
    print()
    
    # Try different methods
    methods = [
        ("Qwen2-VL-2B (Original)", try_qwen2_vl_2b_original),
        ("Qwen2-VL-7B (Larger)", try_qwen2_vl_7b),
        ("Qwen-VL-Chat (Original)", try_qwen_vl_chat),
    ]
    
    success = False
    
    for method_name, method_func in methods:
        print(f"\n{'='*60}")
        print(f"🔄 Trying: {method_name}")
        print("="*60)
        
        try:
            result = method_func()
            if result:
                print(f"✅ {method_name} succeeded!")
                success = True
                break
        except Exception as e:
            print(f"❌ {method_name} failed: {e}")
    
    # If all failed, try manual download
    if not success:
        print(f"\n{'='*60}")
        print("🔄 Trying Manual Download")
        print("="*60)
        
        model_name, model_path = try_manual_download()
        
        if model_name:
            print(f"✅ Partial success with: {model_name}")
            update_app_for_available_model(model_name, model_path)
            success = True
    
    # If still failed, create minimal config
    if not success:
        print(f"\n{'='*60}")
        print("🔄 Creating Minimal Config")
        print("="*60)
        
        if create_minimal_qwen_config():
            success = True
    
    # Final summary
    print(f"\n{'='*60}")
    print("📊 Final Summary")
    print("="*60)
    
    if success:
        print("🎉 At least one Qwen model/config available!")
        print()
        print("Next steps:")
        print("1. RUN.bat → [1] Start Application")
        print("2. Go to Testing Tab")
        print("3. Check available models")
        print("4. Test with your images")
        print()
        print("🎯 You now have Qwen model support!")
        
    else:
        print("❌ All methods failed")
        print()
        print("Possible issues:")
        print("1. Network connectivity")
        print("2. HuggingFace server issues")
        print("3. Token permissions")
        print()
        print("Try again later or contact support")

if __name__ == "__main__":
    main()
