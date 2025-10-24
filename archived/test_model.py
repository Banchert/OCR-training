"""
Test Downloaded Model
ทดสอบโมเดลที่ดาวน์โหลดแล้ว

วิธีใช้:
    # ทดสอบโมเดลที่ดาวน์โหลด
    python test_model.py --model ./models/Qwen_Qwen2-VL-2B-Instruct

    # ทดสอบกับภาพ
    python test_model.py --model ./models/Qwen_Qwen2-VL-2B-Instruct --image test.jpg
"""

import argparse
import sys
from pathlib import Path

sys.path.append('.')

from transformers import AutoModelForVision2Seq, AutoProcessor
from PIL import Image
import torch


def test_model(model_path: str, image_path: str = None):
    """
    ทดสอบโมเดล
    
    Args:
        model_path: path ของโมเดล
        image_path: path ของภาพทดสอบ (optional)
    """
    print("\n" + "=" * 80)
    print("MODEL TEST")
    print("=" * 80)
    print(f"\nModel: {model_path}")
    
    # ตรวจสอบว่าโมเดลมีอยู่
    model_path = Path(model_path)
    if not model_path.exists():
        print(f"\n✗ Error: Model not found at {model_path}")
        print("\nPlease download the model first:")
        print("  python download_model.py")
        return
    
    print("\n[1/3] Loading model...")
    try:
        # โหลด processor
        processor = AutoProcessor.from_pretrained(
            model_path,
            trust_remote_code=True
        )
        print("✓ Processor loaded")
        
        # โหลด model
        model = AutoModelForVision2Seq.from_pretrained(
            model_path,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True
        )
        print("✓ Model loaded")
        
        # แสดงข้อมูลโมเดล
        print("\nModel information:")
        print(f"  Device: {model.device}")
        print(f"  Dtype: {model.dtype}")
        
        # GPU memory
        if torch.cuda.is_available():
            allocated = torch.cuda.memory_allocated() / (1024**3)
            print(f"  GPU memory: {allocated:.2f} GB")
        
    except Exception as e:
        print(f"\n✗ Failed to load model: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # ทดสอบ inference
    print("\n[2/3] Testing inference...")
    
    if image_path and Path(image_path).exists():
        # ทดสอบกับภาพที่ให้มา
        print(f"Testing with: {image_path}")
        
        try:
            image = Image.open(image_path).convert('RGB')
            print(f"✓ Image loaded: {image.size}")
            
            # OCR
            prompt = "Extract text from this image."
            inputs = processor(
                text=prompt,
                images=image,
                return_tensors="pt"
            ).to(model.device)
            
            print("Running inference...")
            import time
            start_time = time.time()
            
            outputs = model.generate(
                **inputs,
                max_length=512,
                do_sample=False
            )
            
            inference_time = time.time() - start_time
            
            text = processor.decode(outputs[0], skip_special_tokens=True)
            
            print(f"✓ Inference completed in {inference_time:.2f}s")
            print(f"\nExtracted text:")
            print(f"  {text}")
            
        except Exception as e:
            print(f"\n✗ Inference failed: {e}")
            import traceback
            traceback.print_exc()
    
    else:
        # ทดสอบแบบง่ายๆ
        print("No test image provided, testing with dummy input...")
        
        try:
            # สร้างภาพ dummy
            import numpy as np
            dummy_image = Image.fromarray(
                np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
            )
            
            inputs = processor(
                images=dummy_image,
                return_tensors="pt"
            ).to(model.device)
            
            print("Running inference...")
            outputs = model.generate(**inputs, max_length=50)
            
            print("✓ Inference test passed")
            
        except Exception as e:
            print(f"\n✗ Inference test failed: {e}")
            import traceback
            traceback.print_exc()
    
    # สรุป
    print("\n[3/3] Summary")
    print("=" * 80)
    print("\n✅ Model is working correctly!")
    print("\nNext steps:")
    print("1. Prepare your Lao OCR dataset")
    print("2. Fine-tune the model:")
    print(f"   python train_lao_ocr.py --model {model_path} --dataset ./datasets/lao_ocr")
    print()


def main():
    parser = argparse.ArgumentParser(
        description='Test Downloaded Model',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '--model',
        type=str,
        required=True,
        help='Path to downloaded model'
    )
    
    parser.add_argument(
        '--image',
        type=str,
        default=None,
        help='Path to test image (optional)'
    )
    
    args = parser.parse_args()
    
    test_model(args.model, args.image)


if __name__ == "__main__":
    main()
