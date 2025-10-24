"""
Git clone Qwen2.5-VL-2B with token
ใช้ git clone ดาวน์โหลดโมเดล
"""

import subprocess
import os
from pathlib import Path
import time

def git_clone_qwen25():
    """Clone model using git with token"""
    
    token = os.getenv("HF_TOKEN", "your_huggingface_token_here")
    
    print("🔄 Git Clone Method")
    print("=" * 50)
    print()
    print("🔑 Using git clone with token")
    print("📦 Model: Qwen/Qwen2.5-VL-2B-Instruct")
    print("⏳ This may take 10-30 minutes")
    print()
    
    model_dir = Path("./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct")
    
    # Remove existing directory if exists
    if model_dir.exists():
        print("🗑️ Removing existing directory...")
        import shutil
        shutil.rmtree(model_dir)
    
    # Create directory
    model_dir.mkdir(parents=True, exist_ok=True)
    
    # Change to model directory
    original_dir = os.getcwd()
    
    try:
        os.chdir(model_dir)
        
        # Git clone with token
        repo_url = f"https://oauth2:{token}@huggingface.co/Qwen/Qwen2.5-VL-2B-Instruct"
        
        print("📥 Cloning repository...")
        
        result = subprocess.run([
            "git", "clone", repo_url, "."
        ], capture_output=True, text=True, timeout=1800)  # 30 minutes timeout
        
        if result.returncode == 0:
            print("✅ Repository cloned successfully!")
            
            # Check what we got
            files = list(Path(".").glob("*"))
            size_mb = sum(f.stat().st_size for f in files if f.is_file()) / (1024*1024)
            
            print(f"📁 Files: {len(files)}")
            print(f"💾 Size: {size_mb:.1f} MB")
            
            os.chdir(original_dir)
            return True
        else:
            print(f"❌ Git clone failed: {result.stderr}")
            os.chdir(original_dir)
            return False
            
    except subprocess.TimeoutExpired:
        print("⏰ Timeout - taking too long")
        os.chdir(original_dir)
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        os.chdir(original_dir)
        return False

def try_huggingface_cli():
    """Try using huggingface-cli"""
    
    token = os.getenv("HF_TOKEN", "your_huggingface_token_here")
    
    print("\n🔄 HuggingFace CLI Method")
    print("=" * 50)
    
    try:
        # Login with token
        print("🔑 Logging in with token...")
        
        login_result = subprocess.run([
            "huggingface-cli", "login", "--token", token
        ], capture_output=True, text=True)
        
        if login_result.returncode == 0:
            print("✅ Login successful!")
            
            # Download model
            print("📥 Downloading model...")
            
            download_result = subprocess.run([
                "huggingface-cli", "download", 
                "Qwen/Qwen2.5-VL-2B-Instruct",
                "--local-dir", "./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct"
            ], capture_output=True, text=True, timeout=1800)
            
            if download_result.returncode == 0:
                print("✅ Download successful!")
                return True
            else:
                print(f"❌ Download failed: {download_result.stderr}")
                return False
        else:
            print(f"❌ Login failed: {login_result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ CLI method failed: {e}")
        return False

def manual_download_essential():
    """Download only essential files manually"""
    
    print("\n🔄 Manual Essential Files")
    print("=" * 50)
    
    import requests
    
    token = os.getenv("HF_TOKEN", "your_huggingface_token_here")
    model_dir = Path("./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct")
    model_dir.mkdir(parents=True, exist_ok=True)
    
    # Essential files only
    essential_files = [
        "config.json",
        "tokenizer_config.json",
        "generation_config.json"
    ]
    
    headers = {
        'Authorization': f'Bearer {token}',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    success_count = 0
    
    for file_name in essential_files:
        try:
            url = f"https://huggingface.co/Qwen/Qwen2.5-VL-2B-Instruct/resolve/main/{file_name}"
            
            print(f"📥 Downloading: {file_name}")
            
            response = requests.get(url, headers=headers)
            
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
    
    if success_count > 0:
        print(f"\n✅ Downloaded {success_count}/{len(essential_files)} essential files")
        print("⚠️ Model files still needed for full functionality")
        return True
    else:
        return False

def main():
    """Main function"""
    
    print("🚀 Multiple Download Methods")
    print("=" * 60)
    print()
    
    # Try different methods
    methods = [
        ("Git Clone", git_clone_qwen25),
        ("HuggingFace CLI", try_huggingface_cli),
        ("Manual Essential", manual_download_essential)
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
    
    # Check final status
    model_dir = Path("./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct")
    
    if model_dir.exists():
        files = list(model_dir.glob("*"))
        if files:
            size_mb = sum(f.stat().st_size for f in files if f.is_file()) / (1024*1024)
            
            print(f"\n{'='*60}")
            print("📊 Final Status")
            print("="*60)
            print(f"📁 Files: {len(files)}")
            print(f"💾 Size: {size_mb:.1f} MB")
            
            # Check essential files
            has_config = (model_dir / "config.json").exists()
            
            if has_config:
                print("✅ At least config files available")
                print("\nYou can:")
                print("1. Try to use what's downloaded")
                print("2. Use PaddleOCR as alternative")
                print("3. Continue downloading later")
            else:
                print("❌ No usable files")
                print("\nRecommend:")
                print("1. Use PaddleOCR instead")
                print("2. Try again later")
        else:
            print("\n❌ No files downloaded")
            print("\nUse PaddleOCR:")
            print("python paddle_ocr_demo.py")
    else:
        print("\n❌ No model directory")
        print("\nUse PaddleOCR:")
        print("python paddle_ocr_demo.py")

if __name__ == "__main__":
    main()
