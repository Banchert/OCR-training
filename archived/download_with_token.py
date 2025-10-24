"""
Download Qwen2.5-VL-2B with HuggingFace Token
ดาวน์โหลด Qwen2.5-VL-2B ด้วย token
"""

import os
from pathlib import Path
import time

def download_qwen25_with_token():
    """Download Qwen2.5-VL-2B using HuggingFace token"""
    
    # Set token
    token = os.getenv("HF_TOKEN", "your_huggingface_token_here")
    
    print("🚀 Qwen2.5-VL-2B Download with Token")
    print("=" * 50)
    print()
    print("🔑 Using HuggingFace token")
    print("📦 Model: Qwen/Qwen2.5-VL-2B-Instruct")
    print("📏 Size: ~4-5 GB (2B parameters)")
    print("⏳ Estimated time: 10-30 minutes")
    print()
    
    # Set environment variables
    os.environ['HUGGINGFACE_HUB_TOKEN'] = token
    os.environ['HF_TOKEN'] = token
    
    try:
        from huggingface_hub import snapshot_download
        
        model_dir = "./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct"
        
        print(f"📁 Target directory: {model_dir}")
        print("📥 Starting download...")
        print()
        
        # Download model
        downloaded_path = snapshot_download(
            repo_id="Qwen/Qwen2.5-VL-2B-Instruct",
            local_dir=model_dir,
            local_dir_use_symlinks=False,
            token=token,
            resume_download=True
        )
        
        if Path(downloaded_path).exists():
            # Check what we got
            files = list(Path(model_dir).glob("*"))
            size_mb = sum(f.stat().st_size for f in files if f.is_file()) / (1024*1024)
            
            print(f"\n✅ Download successful!")
            print(f"📁 Files: {len(files)}")
            print(f"💾 Size: {size_mb:.1f} MB")
            
            # Check essential files
            essential_files = ["config.json", "tokenizer_config.json"]
            model_files = list(Path(model_dir).glob("*.safetensors"))
            
            has_essentials = all((Path(model_dir) / f).exists() for f in essential_files)
            has_model = len(model_files) > 0
            
            print(f"🔧 Config files: {'✅' if has_essentials else '❌'}")
            print(f"🧠 Model files: {'✅' if has_model else '❌'} ({len(model_files)} files)")
            
            if has_essentials and has_model:
                print("\n🎉 Model ready to use!")
                return True
            else:
                print("\n⚠️ Model incomplete")
                return False
        else:
            print("❌ Download failed")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main function"""
    
    success = download_qwen25_with_token()
    
    if success:
        print(f"\n{'='*50}")
        print("🎉 Success!")
        print("="*50)
        print()
        print("✅ Qwen2.5-VL-2B downloaded successfully")
        print("✅ Model ready for OCR and fine-tuning")
        print()
        print("🚀 Next steps:")
        print("1. RUN.bat → [1] Start Application")
        print("2. Go to Testing Tab")
        print("3. Select 'Qwen2.5-VL-2B (Newer)'")
        print("4. Upload image and test OCR!")
        print()
        print("🎯 Perfect size model for your needs")
        
    else:
        print(f"\n{'='*50}")
        print("❌ Download failed")
        print("="*50)
        print()
        print("Try:")
        print("1. Check internet connection")
        print("2. Run script again")
        print("3. Use PaddleOCR as alternative")

if __name__ == "__main__":
    main()
