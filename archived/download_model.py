"""
Download Qwen2-VL Model
ดาวน์โหลดโมเดล Qwen2-VL

วิธีใช้:
    # ดาวน์โหลด Qwen2-VL-2B (แนะนำ)
    python download_model.py

    # ดาวน์โหลด Qwen2-VL-7B
    python download_model.py --model Qwen/Qwen2-VL-7B-Instruct

    # ดาวน์โหลดไปที่อื่น
    python download_model.py --output ./my_models
"""

import argparse
import sys
import os
from pathlib import Path

sys.path.append('.')

from transformers import AutoModelForVision2Seq, AutoProcessor
import torch


def print_header():
    """Print header"""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "QWEN2-VL MODEL DOWNLOADER" + " " * 33 + "║")
    print("╚" + "=" * 78 + "╝")
    print("\n")


def get_model_size_estimate(model_name: str) -> float:
    """ประมาณการขนาดโมเดล (GB)"""
    if "2B" in model_name:
        return 4.0
    elif "7B" in model_name:
        return 14.0
    elif "72B" in model_name:
        return 140.0
    else:
        return 4.0


def check_disk_space(required_gb: float) -> bool:
    """ตรวจสอบ disk space"""
    import shutil
    
    stat = shutil.disk_usage(".")
    free_gb = stat.free / (1024**3)
    
    print(f"Disk space:")
    print(f"  Free: {free_gb:.2f} GB")
    print(f"  Required: {required_gb:.2f} GB")
    
    if free_gb < required_gb:
        print(f"\n⚠ WARNING: Not enough disk space!")
        print(f"  Need at least {required_gb:.2f} GB")
        return False
    
    print(f"  ✓ Sufficient space")
    return True


def download_model(
    model_name: str = "Qwen/Qwen2-VL-2B-Instruct",
    output_dir: str = "./models"
):
    """
    ดาวน์โหลดโมเดล Qwen2-VL
    
    Args:
        model_name: ชื่อโมเดล
        output_dir: โฟลเดอร์เก็บโมเดล
    """
    print_header()
    
    print("=" * 80)
    print("DOWNLOAD CONFIGURATION")
    print("=" * 80)
    print(f"Model: {model_name}")
    print(f"Output directory: {output_dir}")
    
    # ประมาณการขนาด
    estimated_size = get_model_size_estimate(model_name)
    print(f"Estimated size: {estimated_size:.2f} GB")
    print()
    
    # ตรวจสอบ disk space
    print("Checking disk space...")
    if not check_disk_space(estimated_size + 2):  # +2 GB buffer
        if not input("\nContinue anyway? (y/n): ").lower().startswith('y'):
            print("Download cancelled.")
            return
    print()
    
    # สร้าง output directory
    output_path = Path(output_dir) / model_name.replace('/', '_')
    output_path.mkdir(parents=True, exist_ok=True)
    
    print("=" * 80)
    print("DOWNLOADING MODEL")
    print("=" * 80)
    print()
    print("This will take 10-30 minutes depending on your internet speed.")
    print("Please be patient...")
    print()
    
    try:
        # ดาวน์โหลด processor
        print("[1/2] Downloading processor...")
        processor = AutoProcessor.from_pretrained(
            model_name,
            trust_remote_code=True
        )
        print("✓ Processor downloaded")
        
        # ดาวน์โหลด model
        print("\n[2/2] Downloading model...")
        print("This is the large file (4-14 GB)...")
        
        model = AutoModelForVision2Seq.from_pretrained(
            model_name,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True
        )
        print("✓ Model downloaded")
        
        # บันทึกลงเครื่อง
        print(f"\nSaving to: {output_path}")
        
        print("Saving processor...")
        processor.save_pretrained(output_path)
        print("✓ Processor saved")
        
        print("Saving model...")
        model.save_pretrained(output_path)
        print("✓ Model saved")
        
        # ตรวจสอบขนาดจริง
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(output_path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                total_size += os.path.getsize(filepath)
        
        actual_size = total_size / (1024**3)
        
        print("\n" + "=" * 80)
        print("DOWNLOAD COMPLETED! 🎉")
        print("=" * 80)
        print(f"\nModel saved to: {output_path}")
        print(f"Actual size: {actual_size:.2f} GB")
        print()
        
        # แสดงไฟล์ที่ดาวน์โหลด
        print("Downloaded files:")
        for item in sorted(output_path.iterdir()):
            if item.is_file():
                size_mb = item.stat().st_size / (1024**2)
                print(f"  - {item.name} ({size_mb:.2f} MB)")
        
        print("\n" + "=" * 80)
        print("NEXT STEPS")
        print("=" * 80)
        print("\n1. Test the model:")
        print(f"   python test_model.py --model {output_path}")
        print("\n2. Fine-tune for Lao OCR:")
        print(f"   python train_lao_ocr.py --model {model_name} --dataset ./datasets/lao_ocr")
        print("\n3. Use in your code:")
        print(f"""
from transformers import AutoModelForVision2Seq, AutoProcessor

model = AutoModelForVision2Seq.from_pretrained("{output_path}")
processor = AutoProcessor.from_pretrained("{output_path}")
""")
        print()
        
    except Exception as e:
        print(f"\n✗ Download failed: {e}")
        print("\nTroubleshooting:")
        print("1. Check your internet connection")
        print("2. Make sure you have enough disk space")
        print("3. Try again later (Hugging Face might be busy)")
        print("4. Check if you need to login to Hugging Face:")
        print("   huggingface-cli login")
        import traceback
        traceback.print_exc()


def main():
    parser = argparse.ArgumentParser(
        description='Download Qwen2-VL Model',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Download Qwen2-VL-2B (recommended)
  python download_model.py

  # Download Qwen2-VL-7B
  python download_model.py --model Qwen/Qwen2-VL-7B-Instruct

  # Download to custom directory
  python download_model.py --output ./my_models

Available models:
  Qwen2.5 (Latest - Recommended):
  - Qwen/Qwen2.5-VL-2B-Instruct   (4 GB, recommended) ⭐
  - Qwen/Qwen2.5-VL-7B-Instruct   (14 GB, high accuracy)
  - Qwen/Qwen2.5-VL-72B-Instruct  (140 GB, research only)
  
  Qwen2 (Previous version):
  - Qwen/Qwen2-VL-2B-Instruct   (4 GB)
  - Qwen/Qwen2-VL-7B-Instruct   (14 GB)
  - Qwen/Qwen2-VL-72B-Instruct  (140 GB)
        """
    )
    
    parser.add_argument(
        '--model',
        type=str,
        default='Qwen/Qwen2.5-VL-2B-Instruct',
        choices=[
            'Qwen/Qwen2-VL-2B-Instruct',
            'Qwen/Qwen2-VL-7B-Instruct',
            'Qwen/Qwen2-VL-72B-Instruct',
            'Qwen/Qwen2.5-VL-2B-Instruct',
            'Qwen/Qwen2.5-VL-7B-Instruct',
            'Qwen/Qwen2.5-VL-72B-Instruct'
        ],
        help='Model to download (default: Qwen2.5-VL-2B-Instruct - Latest!)'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default='./models',
        help='Output directory (default: ./models)'
    )
    
    args = parser.parse_args()
    
    # ยืนยันก่อนดาวน์โหลด
    print("\n" + "=" * 80)
    print("DOWNLOAD CONFIRMATION")
    print("=" * 80)
    print(f"\nModel: {args.model}")
    print(f"Output: {args.output}")
    
    estimated_size = get_model_size_estimate(args.model)
    print(f"Size: ~{estimated_size:.0f} GB")
    
    if "2B" in args.model:
        if "2.5" in args.model:
            print("\n✅ Excellent choice! Qwen2.5 is the latest version!")
            print("   - 15-20% better than Qwen2")
            print("   - Better Lao language support")
            print("   - 20% faster inference")
        else:
            print("\n✅ Good choice! (Consider Qwen2.5 for better performance)")
        print("   - Development & testing")
        print("   - Production (budget limited)")
        print("   - GPU: 12-16 GB VRAM")
    elif "7B" in args.model:
        print("\n⚠ This is a large model!")
        print("   - Requires: 32 GB VRAM")
        print("   - Better accuracy than 2B")
        print("   - Slower inference")
    elif "72B" in args.model:
        print("\n⚠⚠ This is a VERY large model!")
        print("   - Requires: 80+ GB VRAM")
        print("   - Multiple GPUs needed")
        print("   - Research only")
    
    print()
    if not input("Start download? (y/n): ").lower().startswith('y'):
        print("Download cancelled.")
        return
    
    download_model(args.model, args.output)


if __name__ == "__main__":
    main()
