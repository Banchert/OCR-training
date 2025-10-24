"""
Simple OCR Test - ทดสอบ OCR แบบง่าย
"""

import sys
from pathlib import Path
from PIL import Image
import torch

def test_ocr(image_path):
    """ทดสอบ OCR"""
    
    print("=" * 60)
    print("  🔍 Simple OCR Test")
    print("=" * 60)
    print()
    
    model_path = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
    
    # Check image
    if not Path(image_path).exists():
        print(f"❌ Image not found: {image_path}")
        return
    
    print(f"📸 Image: {image_path}")
    
    try:
        from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
        from qwen_vl_utils import process_vision_info
        
        # Load model
        print("🔄 Loading model...")
        processor = AutoProcessor.from_pretrained(
            model_path,
            trust_remote_code=True
        )
        
        model = Qwen2VLForConditionalGeneration.from_pretrained(
            model_path,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True,
            attn_implementation="sdpa"
        )
        model.eval()
        
        print(f"✅ Model loaded on: {model.device}")
        print()
        
        # Prepare messages
        print("🔄 Preparing input...")
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": image_path},
                    {"type": "text", "text": "Extract all text from this image. Return only the text content."}
                ],
            }
        ]
        
        # Apply chat template
        text = processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        print(f"📝 Prompt: {text[:100]}...")
        print()
        
        # Process vision info
        image_inputs, video_inputs = process_vision_info(messages)
        print(f"🖼️  Image inputs: {len(image_inputs) if image_inputs else 0}")
        
        # Prepare inputs
        inputs = processor(
            text=[text],
            images=image_inputs,
            videos=video_inputs,
            padding=True,
            return_tensors="pt",
        )
        inputs = inputs.to(model.device)
        
        print(f"✅ Input prepared")
        print()
        
        # Generate
        print("🔄 Running inference...")
        with torch.no_grad():
            generated_ids = model.generate(
                **inputs,
                max_new_tokens=512,
                do_sample=False
            )
        
        print(f"✅ Generation complete")
        print()
        
        # Decode
        generated_ids_trimmed = [
            out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
        ]
        
        predicted_text = processor.batch_decode(
            generated_ids_trimmed,
            skip_special_tokens=True,
            clean_up_tokenization_spaces=False
        )[0]
        
        # Results
        print("=" * 60)
        print("  ✅ OCR RESULT")
        print("=" * 60)
        print()
        print(predicted_text)
        print()
        print("=" * 60)
        
        if torch.cuda.is_available():
            memory_used = torch.cuda.memory_allocated() / (1024**3)
            print(f"💾 VRAM used: {memory_used:.1f} GB")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_ocr_simple.py <image_path>")
        print()
        print("Example:")
        print("  python test_ocr_simple.py test.png")
        sys.exit(1)
    
    test_ocr(sys.argv[1])
