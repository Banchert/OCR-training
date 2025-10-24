"""
Download Qwen models without authentication
ดาวน์โหลดโมเดล Qwen โดยไม่ต้อง authentication
"""

import os
import subprocess
import sys
from pathlib import Path

def download_with_git_lfs(repo_name, local_dir):
    """Download using git lfs (no auth required)"""
    
    print(f"\n📥 Downloading {repo_name} using git...")
    print(f"📁 To: {local_dir}")
    
    try:
        # Create directory
        Path(local_dir).mkdir(parents=True, exist_ok=True)
        
        # Change to target directory
        os.chdir(local_dir)
        
        # Clone repository
        repo_url = f"https://huggingface.co/{repo_name}"
        
        print("🔄 Cloning repository...")
        result = subprocess.run([
            "git", "clone", repo_url, "."
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ Git clone failed: {result.stderr}")
            return False
        
        print("📦 Downloading large files...")
        result = subprocess.run([
            "git", "lfs", "pull"
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"⚠️ Git LFS pull warning: {result.stderr}")
            # Continue anyway, some files might be downloaded
        
        print("✅ Download complete!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def download_with_wget(repo_name, local_dir):
    """Download specific files using wget"""
    
    print(f"\n📥 Downloading {repo_name} using wget...")
    print(f"📁 To: {local_dir}")
    
    # Essential files to download
    files_to_download = [
        "config.json",
        "tokenizer.json",
        "tokenizer_config.json",
        "vocab.json",
        "merges.txt",
        "preprocessor_config.json",
        "chat_template.json",
        "generation_config.json",
        "model.safetensors.index.json"
    ]
    
    # Model files (try to get both parts)
    model_files = [
        "model-00001-of-00002.safetensors",
        "model-00002-of-00002.safetensors"
    ]
    
    try:
        Path(local_dir).mkdir(parents=True, exist_ok=True)
        
        base_url = f"https://huggingface.co/{repo_name}/resolve/main"
        
        for file_name in files_to_download + model_files:
            file_url = f"{base_url}/{file_name}"
            output_path = Path(local_dir) / file_name
            
            print(f"📥 Downloading {file_name}...")
            
            result = subprocess.run([
                "curl", "-L", "-o", str(output_path), file_url
            ], capture_output=True)
            
            if result.returncode == 0 and output_path.exists():
                print(f"✅ {file_name}")
            else:
                print(f"❌ Failed: {file_name}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main function"""
    
    print("=" * 60)
    print("🔧 Download Qwen Models (No Auth)")
    print("=" * 60)
    
    models = [
        {
            "name": "Qwen/Qwen2-VL-2B-Instruct",
            "local_dir": "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
        },
        {
            "name": "Qwen/Qwen2.5-VL-2B-Instruct", 
            "local_dir": "./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct"
        }
    ]
    
    print("\nAvailable models:")
    for i, model in enumerate(models, 1):
        print(f"  [{i}] {model['name']}")
    
    print("  [3] Both models")
    print("  [0] Exit")
    
    choice = input("\nChoose (0-3): ").strip()
    
    if choice == "0":
        return
    elif choice == "1":
        selected_models = [models[0]]
    elif choice == "2":
        selected_models = [models[1]]
    elif choice == "3":
        selected_models = models
    else:
        print("❌ Invalid choice")
        return
    
    # Change back to original directory
    original_dir = os.getcwd()
    
    for model in selected_models:
        print(f"\n{'='*60}")
        print(f"📦 Processing: {model['name']}")
        print(f"📁 Target: {model['local_dir']}")
        
        # Try git method first
        success = download_with_git_lfs(model['name'], model['local_dir'])
        
        # Change back to original directory
        os.chdir(original_dir)
        
        if not success:
            print("\n🔄 Trying alternative method...")
            success = download_with_wget(model['name'], model['local_dir'])
        
        if success:
            print(f"✅ {model['name']} downloaded successfully!")
        else:
            print(f"❌ Failed to download {model['name']}")
    
    print(f"\n{'='*60}")
    print("🎯 Download Summary")
    print("="*60)
    
    for model in selected_models:
        model_path = Path(model['local_dir'])
        if model_path.exists():
            files = list(model_path.glob("*"))
            size_mb = sum(f.stat().st_size for f in files if f.is_file()) / (1024*1024)
            print(f"✅ {model['name']}: {len(files)} files, {size_mb:.1f} MB")
        else:
            print(f"❌ {model['name']}: Not found")
    
    print("\n🚀 Next steps:")
    print("1. RUN.bat → [1] Start Application")
    print("2. Go to Testing Tab")
    print("3. Check Model Status")
    print("4. Test OCR!")

if __name__ == "__main__":
    main()
