"""
Simple Qwen Test - Quick verification
ทดสอบ Qwen แบบง่ายๆ เพื่อยืนยันว่าทำงานได้
"""

import torch
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def quick_model_check():
    """ตรวจสอบโมเดลแบบเร็ว"""
    
    print("⚡ Quick Model Check")
    print("=" * 30)
    
    model_path = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
    
    # Check files exist
    model_dir = Path(model_path)
    if not model_dir.exists():
        print("❌ Model directory not found")
        return False
    
    # Check essential files
    essential_files = ["config.json", "tokenizer.json"]
    model_files = list(model_dir.glob("model-*.safetensors"))
    
    print(f"📁 Model directory: {model_dir}")
    print(f"📋 Config files: {len([f for f in essential_files if (model_dir / f).exists()])}/{len(essential_files)}")
    print(f"🧠 Model files: {len(model_files)}")
    
    if len(model_files) >= 2:
        total_size = sum(f.stat().st_size for f in model_files) / (1024**3)
        print(f"💾 Model size: {total_size:.1f} GB")
        print("✅ Model files look complete")
        return True
    else:
        print("❌ Model files incomplete")
        return False

def create_simple_test():
    """สร้างการทดสอบแบบง่าย"""
    
    print("\n🎨 Creating Simple Test")
    print("=" * 30)
    
    # Create simple test image
    img = Image.new('RGB', (400, 100), color='white')
    draw = ImageDraw.Draw(img)
    
    try:
        font = ImageFont.truetype("arial.ttf", 24)
    except:
        font = ImageFont.load_default()
    
    draw.text((20, 30), "Hello OCR Test!", fill='black', font=font)
    
    test_path = "simple_test.png"
    img.save(test_path)
    
    print(f"✅ Test image created: {test_path}")
    return test_path

def test_basic_loading():
    """ทดสอบการโหลดพื้นฐาน"""
    
    print("\n🔄 Testing Basic Loading")
    print("=" * 30)
    
    try:
        from transformers import AutoProcessor, Qwen2VLForConditionalGeneration
        
        model_path = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
        
        print("📦 Loading processor...")
        processor = AutoProcessor.from_pretrained(
            model_path,
            trust_remote_code=True
        )
        print("✅ Processor loaded")
        
        print("🧠 Loading model (this may take time)...")
        model = Qwen2VLForConditionalGeneration.from_pretrained(
            model_path,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True,
            attn_implementation="eager"
        )
        
        print("✅ Model loaded successfully!")
        print(f"📱 Device: {model.device}")
        print(f"🔢 Data type: {model.dtype}")
        
        if torch.cuda.is_available():
            memory_used = torch.cuda.memory_allocated() / (1024**3)
            print(f"💾 VRAM used: {memory_used:.1f} GB")
        
        return model, processor
        
    except Exception as e:
        print(f"❌ Loading failed: {e}")
        return None, None

def simple_ocr_test(model, processor, image_path):
    """ทดสอบ OCR แบบง่าย"""
    
    print(f"\n🔍 Simple OCR Test")
    print("=" * 30)
    
    try:
        # Load image
        image = Image.open(image_path)
        print(f"📸 Image loaded: {image.size}")
        
        # Simple approach - just use the processor directly
        inputs = processor(
            images=image,
            text="What text is in this image?",
            return_tensors="pt"
        )
        
        print("🔄 Running inference...")
        
        with torch.no_grad():
            outputs = model.generate(
                **inputs.to(model.device),
                max_new_tokens=100,
                do_sample=False
            )
        
        # Decode
        result = processor.batch_decode(outputs, skip_special_tokens=True)[0]
        
        print("✅ OCR completed!")
        print(f"📝 Result: {result}")
        
        return result
        
    except Exception as e:
        print(f"❌ OCR failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    """Main function"""
    
    print("🚀 Simple Qwen Test")
    print("=" * 50)
    
    # Quick checks
    if not quick_model_check():
        print("❌ Model not ready")
        return
    
    # Create test image
    test_image = create_simple_test()
    
    # Test loading
    model, processor = test_basic_loading()
    
    if model is None:
        print("❌ Cannot proceed without model")
        return
    
    # Test OCR
    result = simple_ocr_test(model, processor, test_image)
    
    if result:
        print(f"\n{'='*50}")
        print("🎉 SUCCESS!")
        print("="*50)
        print("✅ Model loads correctly")
        print("✅ OCR works")
        print("✅ Ready for full testing")
        print(f"📝 OCR result: {result}")
        
        print(f"\n🎯 Next steps:")
        print("1. Test with more complex images")
        print("2. Test with Lao/Thai text")
        print("3. Integrate with main app")
        print("4. Start fine-tuning preparation")
        
    else:
        print(f"\n{'='*50}")
        print("⚠️ PARTIAL SUCCESS")
        print("="*50)
        print("✅ Model loads")
        print("❌ OCR needs debugging")
        print("🔧 Need to fix OCR implementation")

if __name__ == "__main__":
    main()
