"""
Download Qwen models directly
ดาวน์โหลดโมเดล Qwen โดยตรง
"""

from huggingface_hub import snapshot_download
from pathlib import Path
import os

def download_qwen_models():
    """Download both Qwen models"""
    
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
    
    for model in models:
        print(f"\n📥 Downloading {model['name']}...")
        print(f"📁 To: {model['local_dir']}")
        
        try:
            # Create directory
            Path(model['local_dir']).mkdir(parents=True, exist_ok=True)
            
            # Download
            snapshot_download(
                repo_id=model['name'],
                local_dir=model['local_dir'],
                local_dir_use_symlinks=False,
                resume_download=True
            )
            
            print(f"✅ Downloaded: {model['name']}")
            
        except Exception as e:
            print(f"❌ Failed to download {model['name']}: {e}")
            continue
    
    print("\n✅ Download complete!")

if __name__ == "__main__":
    download_qwen_models()
