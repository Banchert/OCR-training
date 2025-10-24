"""
Force clean and download models
บังคับลบและดาวน์โหลดโมเดลใหม่
"""

import os
import shutil
import time
import subprocess
from pathlib import Path

def force_kill_processes():
    """Kill all python processes that might be using files"""
    
    print("🔄 Stopping all Python processes...")
    
    try:
        # Kill all python processes
        subprocess.run(["taskkill", "/f", "/im", "python.exe"], 
                      capture_output=True, check=False)
        
        # Wait a bit
        time.sleep(2)
        
        print("✅ Processes stopped")
        
    except Exception as e:
        print(f"⚠️ Warning: {e}")

def force_remove_directory(path):
    """Force remove directory with retry"""
    
    path = Path(path)
    
    if not path.exists():
        print(f"✅ Directory doesn't exist: {path}")
        return True
    
    print(f"🗑️ Removing: {path}")
    
    # Try multiple times
    for attempt in range(5):
        try:
            # Change permissions first
            for root, dirs, files in os.walk(path):
                for d in dirs:
                    os.chmod(os.path.join(root, d), 0o777)
                for f in files:
                    file_path = os.path.join(root, f)
                    os.chmod(file_path, 0o777)
            
            # Remove directory
            shutil.rmtree(path)
            print(f"✅ Removed: {path}")
            return True
            
        except PermissionError as e:
            print(f"⚠️ Attempt {attempt + 1}: Permission error - {e}")
            
            if attempt < 4:
                print("🔄 Retrying in 3 seconds...")
                time.sleep(3)
            else:
                print("❌ Failed to remove directory")
                return False
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
    
    return False

def download_qwen_model(model_choice="1"):
    """Download Qwen model safely"""
    
    print("📥 Starting safe download...")
    
    # Model paths
    models = {
        "1": {
            "name": "Qwen/Qwen2-VL-2B-Instruct",
            "path": "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
        },
        "2": {
            "name": "Qwen/Qwen2.5-VL-2B-Instruct", 
            "path": "./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct"
        }
    }
    
    if model_choice not in models:
        print("❌ Invalid model choice")
        return False
    
    model_info = models[model_choice]
    model_path = Path(model_info["path"])
    
    # Force remove old directory
    if not force_remove_directory(model_path):
        print("❌ Cannot remove old directory")
        return False
    
    # Create new directory
    model_path.mkdir(parents=True, exist_ok=True)
    
    # Download using huggingface-hub
    try:
        from huggingface_hub import snapshot_download
        
        print(f"📦 Downloading {model_info['name']}...")
        print(f"📁 To: {model_path}")
        print("⏳ This may take 10-30 minutes...")
        
        snapshot_download(
            repo_id=model_info["name"],
            local_dir=str(model_path),
            local_dir_use_symlinks=False,
            resume_download=True,
            token=False
        )
        
        print("✅ Download complete!")
        return True
        
    except Exception as e:
        print(f"❌ Download failed: {e}")
        return False

def main():
    """Main function"""
    
    print("🔧 Force Clean & Download")
    print("=" * 50)
    
    # Stop processes
    force_kill_processes()
    
    print("\nWhich model to download?")
    print("  [1] Qwen2-VL-2B-Instruct (Original)")
    print("  [2] Qwen2.5-VL-2B-Instruct (Newer)")
    print("  [0] Exit")
    
    choice = input("\nChoose (0-2): ").strip()
    
    if choice == "0":
        print("👋 Goodbye!")
        return
    elif choice in ["1", "2"]:
        success = download_qwen_model(choice)
        
        if success:
            print("\n🎉 Success!")
            print("Next steps:")
            print("1. RUN.bat → [1] Start Application")
            print("2. Go to Testing Tab")
            print("3. Test OCR!")
        else:
            print("\n❌ Failed!")
            print("Try:")
            print("1. Check internet connection")
            print("2. Run script again")
            print("3. Try different model")
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    main()
