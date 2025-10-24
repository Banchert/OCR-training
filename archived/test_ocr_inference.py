"""
🧪 Test OCR Inference
ทดสอบ OCR inference ด้วยโมเดลจริง
"""

import torch
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
from PIL import Image
import time
from pathlib import Path
import sys

def load_model(model_path):
    """โหลดโมเดล"""
    
    print("=" * 80)
    print("📦 Loading Model")
    print("=" * 80)
    print()
    print(f"Model path: {model_path}")
    print()
    
    try:
        # Check if model exists
        model_path = Path(model_path)
        if not model_path.exists():
            print(f"❌ Model not found at: {model_path}")
            print()
            print("💡 Available options:")
            print("   1. Move from cache: python auto_setup_models.py")
            print("   2. Download: python download_and_setup_model.py")
            print()
            return None, None
        
        print("Loading processor...")
        processor = AutoProcessor.from_pretrained(
            str(model_path),
            trust_remote_code=True
        )
        print("✅ Processor loaded")
        
        print("Loading model...")
        model = Qwen2VLForConditionalGeneration.from_pretrained(
            str(model_path),
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True
        )
        print("✅ Model loaded")
        
        # Set to eval mode
        model.eval()
        
        print()
        print(f"📊 Model info:")
        print(f"   Device: {model.device}")
        print(f"   Dtype: {model.dtype}")
        
        # Memory info
        if torch.cuda.is_available():
            allocated = torch.cuda.memory_allocated() / (1024**3)
            print(f"   GPU Memory: {allocated:.2f} GB")
        
        print()
        
        return model, processor
        
    except Exception as e:
        print(f"❌ Failed to load model: {e}")
        import traceback
        traceback.print_exc()
        return None, None

def run_ocr(image_path, model, processor):
    """รัน OCR บนภาพ"""
    
    print("=" * 80)
    print("🔍 Running OCR")
    print("=" * 80)
    print()
    print(f"Image: {image_path}")
    print()
    
    try:
        # Load image
        image = Image.open(image_path).convert('RGB')
        width, height = image.size
        print(f"Image size: {width}x{height}")
        print()
        
        # Prepare prompt for OCR
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "image": image_path,
                    },
                    {
                        "type": "text",
                        "text": "Extract all text from this image. Return only the text content."
                    }
                ],
            }
        ]
        
        # Process
        print("Processing image...")
        start_time = time.time()
        
        text = processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        
        image_inputs, video_inputs = processor.process_vision_info(messages)
        
        inputs = processor(
            text=[text],
            images=image_inputs,
            videos=video_inputs,
            padding=True,
            return_tensors="pt",
        )
        inputs = inputs.to(model.device)
        
        # Generate
        print("Generating text...")
        with torch.no_grad():
            generated_ids = model.generate(
                **inputs,
                max_new_tokens=512,
                do_sample=False
            )
        
        # Trim input tokens
        generated_ids_trimmed = [
            out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
        ]
        
        # Decode
        output_text = processor.batch_decode(
            generated_ids_trimmed,
            skip_special_tokens=True,
            clean_up_tokenization_spaces=False
        )
        
        inference_time = (time.time() - start_time) * 1000
        
        print(f"✅ Done in {inference_time:.2f} ms")
        print()
        
        # Display result
        print("=" * 80)
        print("📝 OCR Result")
        print("=" * 80)
        print()
        print(output_text[0])
        print()
        print("=" * 80)
        print()
        
        return output_text[0], inference_time
        
    except Exception as e:
        print(f"❌ OCR failed: {e}")
        import traceback
        traceback.print_exc()
        return None, 0

def main():
    """Main function"""
    
    print()
    print("=" * 80)
    print("  🧪 Test OCR Inference")
    print("=" * 80)
    print()
    
    # Check arguments
    if len(sys.argv) < 2:
        print("Usage: python test_ocr_inference.py <image_path> [model_path]")
        print()
        print("Examples:")
        print("   python test_ocr_inference.py test.png")
        print("   python test_ocr_inference.py test.png ./models/base_models/Qwen_Qwen2-VL-2B-Instruct")
        print()
        return
    
    image_path = sys.argv[1]
    
    if len(sys.argv) >= 3:
        model_path = sys.argv[2]
    else:
        model_path = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
    
    # Check image exists
    if not Path(image_path).exists():
        print(f"❌ Image not found: {image_path}")
        return
    
    # Load model
    model, processor = load_model(model_path)
    
    if model is None:
        return
    
    # Run OCR
    text, inference_time = run_ocr(image_path, model, processor)
    
    if text:
        print("✅ OCR Test Complete!")
        print()
        print("Next steps:")
        print("   1. Test with more images")
        print("   2. Fine-tune model: RUN.bat → [8]")
        print("   3. Compare base vs fine-tuned")
        print()

if __name__ == "__main__":
    main()
