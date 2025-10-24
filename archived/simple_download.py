"""
Simple model download without authentication
ดาวน์โหลดโมเดลแบบง่ายไม่ต้อง authentication
"""

import requests
import os
from pathlib import Path
import json

def download_file(url, local_path):
    """Download file with progress"""
    
    print(f"📥 Downloading: {local_path.name}")
    
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        
        with open(local_path, 'wb') as f:
            downloaded = 0
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    
                    if total_size > 0:
                        percent = (downloaded / total_size) * 100
                        print(f"\r  Progress: {percent:.1f}% ({downloaded}/{total_size})", end="")
        
        print(f"\n✅ Downloaded: {local_path.name}")
        return True
        
    except Exception as e:
        print(f"\n❌ Failed: {e}")
        return False

def download_essential_files():
    """Download essential files for Qwen2.5-VL-2B"""
    
    model_dir = Path("./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct")
    model_dir.mkdir(parents=True, exist_ok=True)
    
    base_url = "https://huggingface.co/Qwen/Qwen2.5-VL-2B-Instruct/resolve/main"
    
    # Essential files (small)
    essential_files = [
        "config.json",
        "tokenizer.json", 
        "tokenizer_config.json",
        "vocab.json",
        "merges.txt",
        "preprocessor_config.json",
        "generation_config.json"
    ]
    
    print("📦 Downloading essential files...")
    
    for file_name in essential_files:
        url = f"{base_url}/{file_name}"
        local_path = model_dir / file_name
        
        if not local_path.exists():
            success = download_file(url, local_path)
            if not success:
                print(f"⚠️ Skipping {file_name}")
        else:
            print(f"✅ Already exists: {file_name}")
    
    # Try to download model files (large)
    print("\n📦 Downloading model files...")
    
    # First, get the index to see what files we need
    index_url = f"{base_url}/model.safetensors.index.json"
    index_path = model_dir / "model.safetensors.index.json"
    
    if download_file(index_url, index_path):
        try:
            with open(index_path, 'r') as f:
                index_data = json.load(f)
            
            model_files = list(set(index_data.get('weight_map', {}).values()))
            print(f"📋 Found {len(model_files)} model files to download")
            
            for file_name in model_files:
                url = f"{base_url}/{file_name}"
                local_path = model_dir / file_name
                
                if not local_path.exists():
                    print(f"\n📥 Downloading large file: {file_name}")
                    success = download_file(url, local_path)
                    if not success:
                        print(f"❌ Failed to download {file_name}")
                        break
                else:
                    print(f"✅ Already exists: {file_name}")
            
        except Exception as e:
            print(f"❌ Error reading index: {e}")
    
    # Check what we have
    print(f"\n{'='*50}")
    print("📊 Download Summary")
    print("="*50)
    
    files = list(model_dir.glob("*"))
    total_size = sum(f.stat().st_size for f in files if f.is_file()) / (1024*1024)
    
    print(f"📁 Files: {len(files)}")
    print(f"💾 Size: {total_size:.1f} MB")
    
    # Check essential files
    essential_present = all((model_dir / f).exists() for f in essential_files)
    model_files_present = len(list(model_dir.glob("model*.safetensors"))) > 0
    
    if essential_present and model_files_present:
        print("✅ Model ready to use!")
        return True
    else:
        print("⚠️ Model incomplete")
        print(f"Essential files: {'✅' if essential_present else '❌'}")
        print(f"Model files: {'✅' if model_files_present else '❌'}")
        return False

def main():
    """Main function"""
    
    print("🔧 Simple Model Download")
    print("=" * 50)
    
    success = download_essential_files()
    
    if success:
        print("\n🎉 Success!")
        print("Next steps:")
        print("1. RUN.bat → [1] Start Application") 
        print("2. Go to Testing Tab")
        print("3. Select 'Qwen2.5-VL-2B (Newer)'")
        print("4. Test OCR!")
    else:
        print("\n⚠️ Partial download")
        print("You can still try to use it")
        print("Some files might be missing")

if __name__ == "__main__":
    main()
