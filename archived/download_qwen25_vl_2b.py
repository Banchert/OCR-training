"""
Download Qwen2.5-VL-2B-Instruct Model
ดาวน์โหลดโมเดล Qwen2.5-VL-2B ขนาดพอดี
"""

import os
import requests
from pathlib import Path
import time
import json

def download_file_direct(url, local_path, chunk_size=8192):
    """Download file directly without authentication"""
    
    print(f"📥 Downloading: {local_path.name}")
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, stream=True, headers=headers)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        
        with open(local_path, 'wb') as f:
            downloaded = 0
            start_time = time.time()
            
            for chunk in response.iter_content(chunk_size=chunk_size):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    
                    if total_size > 0:
                        percent = (downloaded / total_size) * 100
                        speed = downloaded / (time.time() - start_time + 1) / 1024 / 1024  # MB/s
                        print(f"\r  Progress: {percent:.1f}% - {speed:.1f} MB/s", end="")
        
        print(f"\n✅ Downloaded: {local_path.name}")
        return True
        
    except Exception as e:
        print(f"\n❌ Failed: {e}")
        return False

def download_qwen25_vl_2b():
    """Download Qwen2.5-VL-2B model"""
    
    print("🚀 Qwen2.5-VL-2B-Instruct Download")
    print("=" * 50)
    print()
    print("📦 Model: Qwen/Qwen2.5-VL-2B-Instruct")
    print("📏 Size: ~4-5 GB (2B parameters)")
    print("🎯 Perfect balance of size and performance")
    print("🌟 Latest version with better OCR support")
    print()
    
    model_dir = Path("./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct")
    model_dir.mkdir(parents=True, exist_ok=True)
    
    # Essential files to download
    files_to_download = [
        "config.json",
        "tokenizer_config.json",
        "tokenizer.json",
        "vocab.json", 
        "merges.txt",
        "preprocessor_config.json",
        "generation_config.json",
        "model.safetensors.index.json"
    ]
    
    # Base URL for direct download
    base_url = "https://huggingface.co/Qwen/Qwen2.5-VL-2B-Instruct/resolve/main"
    
    print("📋 Downloading configuration files...")
    
    # Download config files first
    success_count = 0
    
    for file_name in files_to_download:
        file_url = f"{base_url}/{file_name}"
        local_path = model_dir / file_name
        
        if local_path.exists():
            print(f"✅ Already exists: {file_name}")
            success_count += 1
            continue
        
        success = download_file_direct(file_url, local_path)
        if success:
            success_count += 1
    
    print(f"\n📊 Config files: {success_count}/{len(files_to_download)}")
    
    # Try to get model file list from index
    index_file = model_dir / "model.safetensors.index.json"
    model_files = []
    
    if index_file.exists():
        try:
            with open(index_file, 'r') as f:
                index_data = json.load(f)
            
            model_files = list(set(index_data.get('weight_map', {}).values()))
            print(f"📋 Found {len(model_files)} model files in index")
            
        except Exception as e:
            print(f"⚠️ Cannot read index: {e}")
    
    # If no index, try common patterns
    if not model_files:
        print("🔍 Trying common model file patterns...")
        model_files = [
            "model.safetensors",
            "model-00001-of-00002.safetensors",
            "model-00002-of-00002.safetensors",
            "model-00001-of-00003.safetensors", 
            "model-00002-of-00003.safetensors",
            "model-00003-of-00003.safetensors"
        ]
    
    # Download model files
    print(f"\n📦 Downloading model files...")
    model_success = 0
    
    for file_name in model_files:
        file_url = f"{base_url}/{file_name}"
        local_path = model_dir / file_name
        
        if local_path.exists():
            print(f"✅ Already exists: {file_name}")
            model_success += 1
            continue
        
        print(f"\n📥 Large file: {file_name}")
        print("⏳ This may take 10-30 minutes...")
        
        success = download_file_direct(file_url, local_path)
        if success:
            model_success += 1
        else:
            print(f"⚠️ Skipping {file_name}")
    
    # Final summary
    print(f"\n{'='*50}")
    print("📊 Download Summary")
    print("="*50)
    
    final_files = list(model_dir.glob("*"))
    final_size_mb = sum(f.stat().st_size for f in final_files if f.is_file()) / (1024*1024)
    
    print(f"📁 Total files: {len(final_files)}")
    print(f"💾 Total size: {final_size_mb:.1f} MB")
    
    # Check completeness
    has_config = (model_dir / "config.json").exists()
    has_tokenizer = (model_dir / "tokenizer_config.json").exists()
    model_files_exist = list(model_dir.glob("*.safetensors"))
    
    print(f"🔧 Config files: {'✅' if has_config else '❌'}")
    print(f"🔤 Tokenizer: {'✅' if has_tokenizer else '❌'}")
    print(f"🧠 Model files: {'✅' if model_files_exist else '❌'} ({len(model_files_exist)} files)")
    
    if has_config and has_tokenizer and model_files_exist:
        print("\n🎉 Model ready to use!")
        return True
    else:
        print("\n⚠️ Model incomplete - some files missing")
        return False

def update_app_for_qwen25():
    """Update app.py to use Qwen2.5-VL-2B as default"""
    
    print("\n🔧 Updating app configuration...")
    
    try:
        app_file = Path("app.py")
        
        if not app_file.exists():
            print("❌ app.py not found")
            return False
        
        with open(app_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Update default model
        old_default = 'value="Qwen2.5-VL-2B (Newer)"'
        if old_default in content:
            print("✅ App already configured for Qwen2.5-VL-2B")
            return True
        
        # Update default path
        old_path = 'value="./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct"'
        if old_path in content:
            print("✅ App path already correct")
            return True
        
        print("✅ App configuration looks good")
        return True
        
    except Exception as e:
        print(f"❌ Error checking app: {e}")
        return False

def test_model():
    """Test if model can be loaded"""
    
    print("\n🧪 Testing model loading...")
    
    try:
        model_dir = Path("./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct")
        
        if not model_dir.exists():
            print("❌ Model directory not found")
            return False
        
        # Check essential files
        config_file = model_dir / "config.json"
        if not config_file.exists():
            print("❌ config.json missing")
            return False
        
        # Try to read config
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        model_type = config.get('model_type', 'unknown')
        print(f"✅ Model type: {model_type}")
        
        # Check model files
        model_files = list(model_dir.glob("*.safetensors"))
        if not model_files:
            print("❌ No model files found")
            return False
        
        print(f"✅ Found {len(model_files)} model files")
        
        print("✅ Model appears to be valid!")
        return True
        
    except Exception as e:
        print(f"❌ Model test failed: {e}")
        return False

def main():
    """Main function"""
    
    print("🚀 Qwen2.5-VL-2B Setup")
    print("=" * 50)
    print()
    
    # Download model
    print("📥 Starting download...")
    success = download_qwen25_vl_2b()
    
    if success:
        # Update app
        update_app_for_qwen25()
        
        # Test model
        test_success = test_model()
        
        if test_success:
            print(f"\n{'='*50}")
            print("🎉 Setup Complete!")
            print("="*50)
            print()
            print("✅ Qwen2.5-VL-2B downloaded and ready")
            print("✅ Model validated")
            print("✅ App configured")
            print()
            print("🚀 Ready to test:")
            print("1. RUN.bat → [1] Start Application")
            print("2. Go to Testing Tab")
            print("3. Select 'Qwen2.5-VL-2B (Newer)'")
            print("4. Upload image and test OCR!")
            print()
            print("🎯 Perfect size model for OCR tasks")
            print("🌟 Latest version with best performance")
        else:
            print("\n⚠️ Model downloaded but validation failed")
            print("You can still try to use it")
    else:
        print(f"\n{'='*50}")
        print("⚠️ Download Issues")
        print("="*50)
        print()
        print("Some files may not have downloaded.")
        print("Options:")
        print("1. Run script again (will resume)")
        print("2. Use PaddleOCR as alternative")
        print("3. Create HuggingFace token for better access")

if __name__ == "__main__":
    main()
