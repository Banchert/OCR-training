#!/usr/bin/env python3
"""
Test Trained Model
ทดสอบโมเดลที่ train แล้ว
"""

import sys
from pathlib import Path
sys.path.append('.')

from transformers import AutoProcessor, AutoModelForVision2Seq
from PIL import Image
import torch
import time

def test_model(model_path, image_path):
    """ทดสอบโมเดล"""
    print(f"🔍 Testing model: {model_path}")
    print(f"📸 Image: {image_path}")
    
    try:
        # โหลดโมเดล
        print("📥 Loading model...")
        processor = AutoProcessor.from_pretrained(model_path)
        model = AutoModelForVision2Seq.from_pretrained(
            model_path,
            torch_dtype=torch.float16,
            device_map="auto"
        )
        
        # โหลดภาพ
        print("🖼️ Loading image...")
        image = Image.open(image_path).convert('RGB')
        print(f"   Size: {image.size}")
        
        # OCR
        print("🎯 Running OCR...")
        start_time = time.time()
        
        # สร้าง prompt สำหรับ OCR
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": image},
                    {"type": "text", "text": "อ่านข้อความในภาพนี้ให้หน่อย"}
                ]
            }
        ]
        
        # Process
        text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        image_inputs, video_inputs = processor.process_vision_info(messages)
        inputs = processor(text=[text], images=image_inputs, videos=video_inputs, padding=True, return_tensors="pt")
        inputs = inputs.to("cuda")
        
        # Generate
        with torch.no_grad():
            generated_ids = model.generate(**inputs, max_new_tokens=512)
        
        generated_ids_trimmed = [
            out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
        ]
        
        output_text = processor.batch_decode(
            generated_ids_trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False
        )[0]
        
        end_time = time.time()
        
        # ผลลัพธ์
        print("\n" + "="*50)
        print("📝 OCR Result:")
        print("="*50)
        print(output_text)
        print("="*50)
        print(f"⏱️ Time: {(end_time - start_time)*1000:.0f}ms")
        print(f"💾 GPU Memory: {torch.cuda.memory_allocated()/1024**3:.2f}GB")
        
        return output_text
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def main():
    """Main function"""
    print("🧪 Trained Model Tester")
    print("=" * 50)
    
    # โมเดลที่ train แล้ว
    model_path = "./models/lora_adapters/lao_ocr_20251008_115121"
    
    # ตรวจสอบว่าโมเดลมีอยู่
    if not Path(model_path).exists():
        print(f"❌ Model not found: {model_path}")
        return
    
    print(f"✅ Found model: {model_path}")
    
    # หาภาพทดสอบ
    test_images = []
    
    # ลองหาใน dataset
    dataset_images = Path("./datasets/sample_lao/images")
    if dataset_images.exists():
        images = list(dataset_images.glob("*.png"))[:5]  # เอา 5 ภาพแรก
        test_images.extend(images)
    
    if not test_images:
        print("❌ No test images found")
        print("💡 Put some images in ./datasets/sample_lao/images/")
        return
    
    print(f"📸 Found {len(test_images)} test images")
    
    # ทดสอบแต่ละภาพ
    for i, image_path in enumerate(test_images, 1):
        print(f"\n🔍 Test {i}/{len(test_images)}")
        result = test_model(model_path, image_path)
        
        if result:
            print("✅ Success!")
        else:
            print("❌ Failed!")
        
        if i < len(test_images):
            input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()