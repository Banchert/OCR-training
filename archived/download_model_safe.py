"""
Safe Model Downloader - ดาวน์โหลดแบบประหยัด memory

วิธีใช้:
    python download_model_safe.py
"""

import os
from huggingface_hub import hf_hub_download
from pathlib import Path

def download_model_safe():
    """ดาวน์โหลดโมเดลทีละไฟล์"""
    
    model_name = "Qwen/Qwen2-VL-2B-Instruct"
    output_dir = Path("./models/Qwen_Qwen2-VL-2B-Instruct")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("\n" + "=" * 80)
    print("SAFE MODEL DOWNLOADER")
    print("=" * 80)
    print(f"\nModel: {model_name}")
    print(f"Output: {output_dir}")
    print("\nThis will download files one by one to save memory.")
    print("Total size: ~4 GB")
    print()
    
    # รายการไฟล์ที่ต้องดาวน์โหลด
    files = [
        "config.json",
        "generation_config.json",
        "preprocessor_config.json",
        "tokenizer_config.json",
        "tokenizer.json",
        "vocab.json",
        "merges.txt",
        "chat_template.json",
        "model.safetensors.index.json",
        "model-00001-of-00002.safetensors",  # 4 GB
        "model-00002-of-00002.safetensors",  # 429 MB
    ]
    
    print("Files to download:")
    for i, f in enumerate(files, 1):
        print(f"  {i}. {f}")
    print()
    
    if not input("Start download? (y/n): ").lower().startswith('y'):
        print("Cancelled.")
        return
    
    # ดาวน์โหลดทีละไฟล์
    for i, filename in enumerate(files, 1):
        print(f"\n[{i}/{len(files)}] Downloading {filename}...")
        
        try:
            downloaded_path = hf_hub_download(
                repo_id=model_name,
                filename=filename,
                cache_dir=str(output_dir.parent),
                local_dir=str(output_dir),
                local_dir_use_symlinks=False,
                resume_download=True  # รองรับการดาวน์โหลดต่อ
            )
            print(f"✓ Downloaded: {filename}")
            
        except KeyboardInterrupt:
            print("\n\nDownload interrupted!")
            print("You can resume by running this script again.")
            return
            
        except Exception as e:
            print(f"✗ Failed: {filename}")
            print(f"Error: {e}")
            print("\nYou can:")
            print("1. Check your internet connection")
            print("2. Run this script again to resume")
            print("3. Try downloading manually from:")
            print(f"   https://huggingface.co/{model_name}/tree/main")
            return
    
    print("\n" + "=" * 80)
    print("DOWNLOAD COMPLETED! 🎉")
    print("=" * 80)
    print(f"\nModel saved to: {output_dir}")
    print("\nNext steps:")
    print("1. Test the model:")
    print(f"   python test_model.py --model {output_dir}")
    print("\n2. Fine-tune for Lao OCR:")
    print(f"   python train_lao_ocr.py --dataset ./datasets/lao_ocr")
    print()


if __name__ == "__main__":
    download_model_safe()
