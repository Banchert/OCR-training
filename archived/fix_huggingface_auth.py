"""
Fix HuggingFace Authentication Issues
แก้ปัญหา HuggingFace Authentication
"""

import os
from pathlib import Path
import subprocess
import sys

def create_huggingface_token():
    """Guide user to create HuggingFace token"""
    
    print("🔑 HuggingFace Token Setup")
    print("=" * 50)
    print()
    print("ปัญหา: 401 Unauthorized - ต้องใช้ HuggingFace Token")
    print()
    print("📋 ขั้นตอนสร้าง Token:")
    print()
    print("1. 🌐 ไปที่: https://huggingface.co/")
    print("2. 📝 สร้าง account (ถ้ายังไม่มี)")
    print("3. 🔑 ไปที่: Settings → Access Tokens")
    print("4. ➕ คลิก 'New token'")
    print("5. 📋 ตั้งชื่อ: 'OCR_Project'")
    print("6. 🔓 เลือก Type: 'Read'")
    print("7. ✅ คลิก 'Generate'")
    print("8. 📋 Copy token ที่ได้")
    print()
    
    token = input("🔑 Paste your HuggingFace token here: ").strip()
    
    if not token:
        print("❌ No token provided")
        return None
    
    if not token.startswith('hf_'):
        print("⚠️ Warning: Token should start with 'hf_'")
        confirm = input("Continue anyway? (y/n): ").strip().lower()
        if confirm != 'y':
            return None
    
    return token

def save_token(token):
    """Save token to environment and file"""
    
    print("\n💾 Saving token...")
    
    try:
        # Save to environment variable
        os.environ['HUGGINGFACE_HUB_TOKEN'] = token
        os.environ['HF_TOKEN'] = token
        
        # Save to .env file
        env_file = Path(".env")
        with open(env_file, 'w') as f:
            f.write(f"HUGGINGFACE_HUB_TOKEN={token}\n")
            f.write(f"HF_TOKEN={token}\n")
        
        print("✅ Token saved to:")
        print(f"   • Environment variables")
        print(f"   • .env file")
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving token: {e}")
        return False

def test_token(token):
    """Test if token works"""
    
    print("\n🧪 Testing token...")
    
    try:
        from huggingface_hub import HfApi
        
        api = HfApi(token=token)
        
        # Try to get user info
        user_info = api.whoami()
        
        if user_info:
            print(f"✅ Token works! User: {user_info.get('name', 'Unknown')}")
            return True
        else:
            print("❌ Token test failed")
            return False
            
    except Exception as e:
        print(f"❌ Token test error: {e}")
        return False

def download_with_token(token):
    """Try downloading model with token"""
    
    print("\n📥 Trying to download model with token...")
    
    try:
        from huggingface_hub import snapshot_download
        
        model_dir = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
        
        print(f"📁 Target: {model_dir}")
        print("⏳ This may take 10-30 minutes...")
        
        downloaded_path = snapshot_download(
            repo_id="Qwen/Qwen2-VL-2B-Instruct",
            local_dir=model_dir,
            local_dir_use_symlinks=False,
            token=token,
            resume_download=True
        )
        
        if Path(downloaded_path).exists():
            print("✅ Model downloaded successfully!")
            
            # Check files
            files = list(Path(model_dir).glob("*"))
            size_mb = sum(f.stat().st_size for f in files if f.is_file()) / (1024*1024)
            
            print(f"📊 Downloaded: {len(files)} files, {size_mb:.1f} MB")
            return True
        else:
            print("❌ Download failed")
            return False
            
    except Exception as e:
        print(f"❌ Download error: {e}")
        return False

def try_alternative_method():
    """Try alternative download methods"""
    
    print("\n🔄 Trying alternative methods...")
    
    # Method 1: Try different model
    print("\n📦 Method 1: Try Qwen2.5-VL instead")
    
    try:
        from huggingface_hub import snapshot_download
        
        model_dir = "./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct"
        
        downloaded_path = snapshot_download(
            repo_id="Qwen/Qwen2.5-VL-2B-Instruct",
            local_dir=model_dir,
            local_dir_use_symlinks=False,
            token=False  # Try without token
        )
        
        if Path(downloaded_path).exists():
            print("✅ Qwen2.5-VL downloaded!")
            return True
            
    except Exception as e:
        print(f"❌ Qwen2.5-VL failed: {e}")
    
    # Method 2: Try public models
    print("\n📦 Method 2: Try public models")
    
    public_models = [
        "microsoft/DialoGPT-medium",
        "facebook/blenderbot-400M-distill"
    ]
    
    for model_name in public_models:
        try:
            print(f"🔄 Trying: {model_name}")
            
            model_dir = f"./models/base_models/{model_name.replace('/', '_')}"
            
            downloaded_path = snapshot_download(
                repo_id=model_name,
                local_dir=model_dir,
                local_dir_use_symlinks=False,
                token=False
            )
            
            if Path(downloaded_path).exists():
                print(f"✅ Downloaded: {model_name}")
                return True
                
        except Exception as e:
            print(f"❌ Failed {model_name}: {e}")
    
    return False

def main():
    """Main function"""
    
    print("🔧 Fix HuggingFace Authentication")
    print("=" * 60)
    print()
    
    print("Current issue: 401 Client Error: Unauthorized")
    print("Solution: Use HuggingFace Token")
    print()
    
    # Check if we already have a token
    existing_token = os.environ.get('HUGGINGFACE_HUB_TOKEN') or os.environ.get('HF_TOKEN')
    
    if existing_token:
        print(f"🔑 Found existing token: {existing_token[:10]}...")
        use_existing = input("Use existing token? (y/n): ").strip().lower()
        
        if use_existing == 'y':
            token = existing_token
        else:
            token = create_huggingface_token()
    else:
        print("🔑 No token found. Need to create one.")
        
        choice = input("\nChoose option:\n  [1] Create HuggingFace token\n  [2] Try alternative methods\n  [0] Exit\n\nChoice: ").strip()
        
        if choice == "1":
            token = create_huggingface_token()
        elif choice == "2":
            success = try_alternative_method()
            if success:
                print("\n🎉 Alternative method worked!")
                print("You can now use the downloaded model.")
            else:
                print("\n❌ All alternative methods failed")
                print("Please create HuggingFace token.")
            return
        else:
            print("👋 Goodbye!")
            return
    
    if not token:
        print("❌ No token provided. Exiting.")
        return
    
    # Save token
    if save_token(token):
        
        # Test token
        if test_token(token):
            
            # Try download
            success = download_with_token(token)
            
            if success:
                print("\n🎉 Success!")
                print("Model downloaded successfully!")
                print("\nNext steps:")
                print("1. RUN.bat → [1] Start Application")
                print("2. Go to Testing Tab")
                print("3. Test OCR with real model!")
            else:
                print("\n❌ Download still failed")
                print("Try alternative methods or check network")
        else:
            print("\n❌ Token doesn't work")
            print("Please check token and try again")
    else:
        print("\n❌ Cannot save token")

if __name__ == "__main__":
    main()
