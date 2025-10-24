"""
Fix download issues - Complete missing model files
แก้ปัญหาการดาวน์โหลด - เติมไฟล์โมเดลที่ขาดหาย
"""

import os
from pathlib import Path
from huggingface_hub import hf_hub_download
import time

def download_missing_files():
    """Download only missing files"""
    
    print("🔧 Fix Missing Model Files")
    print("=" * 50)
    
    # Check Qwen2-VL-2B-Instruct
    model_dir = Path("./models/base_models/Qwen_Qwen2-VL-2B-Instruct")
    
    if not model_dir.exists():
        print("❌ Model directory not found")
        return False
    
    # Check what files are missing
    required_files = [
        "model-00001-of-00002.safetensors",
        "model-00002-of-00002.safetensors"
    ]
    
    missing_files = []
    for file_name in required_files:
        file_path = model_dir / file_name
        if not file_path.exists():
            missing_files.append(file_name)
        else:
            size_mb = file_path.stat().st_size / (1024*1024)
            print(f"✅ {file_name}: {size_mb:.1f} MB")
    
    if not missing_files:
        print("✅ All files present!")
        return True
    
    print(f"\n❌ Missing files: {missing_files}")
    
    # Try to download missing files
    repo_id = "Qwen/Qwen2-VL-2B-Instruct"
    
    for file_name in missing_files:
        print(f"\n📥 Downloading {file_name}...")
        
        try:
            # Download without token
            downloaded_path = hf_hub_download(
                repo_id=repo_id,
                filename=file_name,
                local_dir=str(model_dir),
                local_dir_use_symlinks=False,
                resume_download=True,
                token=False  # Explicitly no token
            )
            
            if Path(downloaded_path).exists():
                size_mb = Path(downloaded_path).stat().st_size / (1024*1024)
                print(f"✅ Downloaded: {file_name} ({size_mb:.1f} MB)")
            else:
                print(f"❌ Failed: {file_name}")
                
        except Exception as e:
            print(f"❌ Error downloading {file_name}: {e}")
            
            # Try alternative method
            print("🔄 Trying alternative download...")
            try:
                import requests
                
                url = f"https://huggingface.co/{repo_id}/resolve/main/{file_name}"
                response = requests.get(url, stream=True)
                
                if response.status_code == 200:
                    file_path = model_dir / file_name
                    
                    with open(file_path, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    
                    if file_path.exists():
                        size_mb = file_path.stat().st_size / (1024*1024)
                        print(f"✅ Downloaded via requests: {file_name} ({size_mb:.1f} MB)")
                    else:
                        print(f"❌ Failed via requests: {file_name}")
                else:
                    print(f"❌ HTTP {response.status_code}: {file_name}")
                    
            except Exception as e2:
                print(f"❌ Alternative method failed: {e2}")
    
    # Final check
    print(f"\n{'='*50}")
    print("📊 Final Status")
    print("=" * 50)
    
    all_present = True
    for file_name in required_files:
        file_path = model_dir / file_name
        if file_path.exists():
            size_mb = file_path.stat().st_size / (1024*1024)
            print(f"✅ {file_name}: {size_mb:.1f} MB")
        else:
            print(f"❌ {file_name}: Missing")
            all_present = False
    
    if all_present:
        print("\n🎉 All files complete! Model ready to use.")
        return True
    else:
        print("\n⚠️ Some files still missing. Try:")
        print("1. Check internet connection")
        print("2. Try again later")
        print("3. Use Qwen2.5-VL-2B instead")
        return False

def check_qwen25_status():
    """Check Qwen2.5-VL-2B status"""
    
    print(f"\n{'='*50}")
    print("📊 Qwen2.5-VL-2B Status")
    print("=" * 50)
    
    model_dir = Path("./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct")
    
    if not model_dir.exists():
        print("❌ Qwen2.5-VL-2B not found")
        print("💡 Download with: RUN.bat → [6] → [3] Qwen2.5-VL-2B")
        return False
    
    files = list(model_dir.glob("*"))
    if files:
        total_size = sum(f.stat().st_size for f in files if f.is_file()) / (1024*1024)
        print(f"✅ Found {len(files)} files, {total_size:.1f} MB")
        
        # Check for essential files
        essential_files = ["config.json", "tokenizer.json"]
        model_files = list(model_dir.glob("model*.safetensors"))
        
        has_essentials = all((model_dir / f).exists() for f in essential_files)
        has_model = len(model_files) > 0
        
        if has_essentials and has_model:
            print("✅ Qwen2.5-VL-2B ready to use!")
            return True
        else:
            print("⚠️ Qwen2.5-VL-2B incomplete")
            return False
    else:
        print("❌ Empty directory")
        return False

def main():
    """Main function"""
    
    print("🔧 Model Download Fixer")
    print("=" * 50)
    
    # Fix Qwen2-VL-2B
    qwen2_ready = download_missing_files()
    
    # Check Qwen2.5-VL-2B
    qwen25_ready = check_qwen25_status()
    
    print(f"\n{'='*50}")
    print("🎯 Summary")
    print("=" * 50)
    
    if qwen2_ready:
        print("✅ Qwen2-VL-2B: Ready")
    else:
        print("❌ Qwen2-VL-2B: Not ready")
    
    if qwen25_ready:
        print("✅ Qwen2.5-VL-2B: Ready")
    else:
        print("❌ Qwen2.5-VL-2B: Not ready")
    
    if qwen2_ready or qwen25_ready:
        print("\n🚀 You can now test OCR!")
        print("1. RUN.bat → [1] Start Application")
        print("2. Go to Testing Tab")
        print("3. Select available model")
        print("4. Upload image and test!")
    else:
        print("\n⚠️ No models ready. Try:")
        print("1. RUN.bat → [6] Download Model")
        print("2. Choose Qwen2.5-VL-2B (newer)")
        print("3. Wait for download to complete")

if __name__ == "__main__":
    main()
