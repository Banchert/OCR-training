"""
Test Qwen OCR Model
ทดสอบโมเดล Qwen OCR โดยตรง
"""

import os
import sys
import time
from pathlib import Path
import torch
from PIL import Image
import gradio as gr

def test_model_loading():
    """ทดสอบการโหลดโมเดล"""
    
    print("🧪 ทดสอบการโหลดโมเดล Qwen2-VL-2B-Instruct")
    print("=" * 60)
    
    model_path = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
    
    try:
        from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
        
        print("🔄 Loading processor...")
        processor = AutoProcessor.from_pretrained(
            model_path,
            trust_remote_code=True
        )
        print("✅ Processor loaded successfully")
        
        print("🔄 Loading model...")
        print("⏳ This may take 30-60 seconds...")
        
        # Try FlashAttention2 first, fallback to eager
        try:
            model = Qwen2VLForConditionalGeneration.from_pretrained(
                model_path,
                torch_dtype=torch.float16,
                device_map="auto",
                trust_remote_code=True,
                attn_implementation="flash_attention_2" if torch.cuda.is_available() else "eager"
            )
            print("✅ Using FlashAttention2")
        except Exception as flash_error:
            print(f"⚠️ FlashAttention2 failed: {flash_error}")
            print("🔄 Falling back to eager attention")
            model = Qwen2VLForConditionalGeneration.from_pretrained(
                model_path,
                torch_dtype=torch.float16,
                device_map="auto",
                trust_remote_code=True,
                attn_implementation="eager"
            )
        
        model.eval()
        
        print("✅ Model loaded successfully!")
        print(f"📱 Device: {model.device}")
        print(f"🧮 Data type: {model.dtype}")
        
        if torch.cuda.is_available():
            memory_used = torch.cuda.memory_allocated() / (1024**3)
            memory_total = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            print(f"💾 VRAM: {memory_used:.1f} GB / {memory_total:.1f} GB")
        
        return model, processor
        
    except Exception as e:
        print(f"❌ Model loading failed: {e}")
        import traceback
        traceback.print_exc()
        return None, None

def test_ocr_inference(model, processor, image_path=None):
    """ทดสอบการทำ OCR"""
    
    print(f"\n{'='*60}")
    print("🔍 ทดสอบการทำ OCR")
    print("="*60)
    
    if model is None or processor is None:
        print("❌ Model not loaded")
        return None
    
    # Create test image if not provided
    if image_path is None:
        print("🎨 Creating test image...")
        test_image = create_test_image()
        image_path = "test_image.png"
        test_image.save(image_path)
        print(f"✅ Test image saved: {image_path}")
    
    try:
        # Load image
        print(f"🖼️ Loading image: {image_path}")
        img = Image.open(image_path).convert('RGB')
        width, height = img.size
        print(f"📏 Image size: {width}x{height}")
        
        # Prepare messages
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": image_path},
                    {"type": "text", "text": "Extract all text from this image. Return only the text content."}
                ],
            }
        ]
        
        print("🔄 Processing image...")
        start_time = time.time()
        
        # Apply chat template
        text = processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        
        # Process vision info
        image_inputs, video_inputs = processor.process_vision_info(messages)
        
        # Prepare inputs
        inputs = processor(
            text=[text],
            images=image_inputs,
            videos=video_inputs,
            padding=True,
            return_tensors="pt",
        )
        inputs = inputs.to(model.device)
        
        print("🧠 Running inference...")
        
        # Generate
        with torch.no_grad():
            generated_ids = model.generate(
                **inputs,
                max_new_tokens=512,
                do_sample=False
            )
        
        # Decode
        generated_ids_trimmed = [
            out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
        ]
        
        predicted_text = processor.batch_decode(
            generated_ids_trimmed,
            skip_special_tokens=True,
            clean_up_tokenization_spaces=False
        )[0]
        
        inference_time = (time.time() - start_time) * 1000
        
        print("✅ OCR completed!")
        print(f"⏱️ Time: {inference_time:.2f} ms")
        print(f"📝 Result: {predicted_text}")
        
        return {
            'text': predicted_text,
            'time_ms': inference_time,
            'image_size': (width, height)
        }
        
    except Exception as e:
        print(f"❌ OCR failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def create_test_image():
    """สร้างภาพทดสอบ"""
    
    from PIL import Image, ImageDraw, ImageFont
    
    # Create white background
    img = Image.new('RGB', (800, 400), color='white')
    draw = ImageDraw.Draw(img)
    
    # Try to use default font
    try:
        font = ImageFont.truetype("arial.ttf", 40)
    except:
        font = ImageFont.load_default()
    
    # Add test text
    test_texts = [
        "Hello World!",
        "ສະບາຍດີ (Lao)",
        "สวัสดี (Thai)",
        "OCR Test 123"
    ]
    
    y_pos = 50
    for text in test_texts:
        draw.text((50, y_pos), text, fill='black', font=font)
        y_pos += 80
    
    return img

def create_gradio_interface(model, processor):
    """สร้าง Gradio interface สำหรับทดสอบ"""
    
    def ocr_interface(image):
        """OCR interface function"""
        if image is None:
            return "❌ กรุณาอัพโหลดภาพ", 0.0
        
        try:
            # Save uploaded image temporarily
            temp_path = "temp_upload.png"
            image.save(temp_path)
            
            # Run OCR
            result = test_ocr_inference(model, processor, temp_path)
            
            if result:
                return result['text'], result['time_ms']
            else:
                return "❌ OCR failed", 0.0
                
        except Exception as e:
            return f"❌ Error: {str(e)}", 0.0
    
    # Create interface
    with gr.Blocks(title="Qwen OCR Test") as demo:
        gr.Markdown("# 🧪 Qwen2-VL-2B OCR Test")
        gr.Markdown("ทดสอบโมเดล Qwen2-VL-2B-Instruct โดยตรง")
        
        with gr.Row():
            with gr.Column():
                image_input = gr.Image(
                    label="Upload Image",
                    type="pil"
                )
                
                test_btn = gr.Button("🔍 Run OCR", variant="primary")
                
            with gr.Column():
                image_preview = gr.Image(
                    label="Preview",
                    type="pil"
                )
        
        with gr.Row():
            ocr_result = gr.Textbox(
                label="OCR Result",
                lines=8,
                placeholder="OCR results will appear here..."
            )
            
            inference_time = gr.Number(
                label="Inference Time (ms)",
                value=0.0
            )
        
        gr.Markdown("""
        ---
        
        ## 📊 Model Info
        
        - **Model:** Qwen2-VL-2B-Instruct
        - **Size:** 4.2 GB (2B parameters)
        - **GPU:** RTX 4090 D (24GB VRAM)
        - **Attention:** FlashAttention2 + Eager fallback
        
        ## 🎯 Test Instructions
        
        1. Upload an image with text
        2. Click "Run OCR"
        3. Check the results
        4. Try different images (Lao, Thai, English)
        
        ## 💡 Tips
        
        - Use clear, high-contrast images
        - Avoid very small text
        - Try different languages
        - Check inference time
        """)
        
        # Event handlers
        image_input.change(
            fn=lambda x: x,
            inputs=[image_input],
            outputs=[image_preview]
        )
        
        test_btn.click(
            fn=ocr_interface,
            inputs=[image_input],
            outputs=[ocr_result, inference_time]
        )
    
    return demo

def main():
    """Main function"""
    
    print("🚀 Qwen OCR Model Test")
    print("=" * 60)
    
    # Test model loading
    model, processor = test_model_loading()
    
    if model is None or processor is None:
        print("❌ Cannot proceed without model")
        return
    
    # Test OCR with sample image
    print("\n" + "="*60)
    print("🔍 Testing OCR with sample image")
    print("="*60)
    
    result = test_ocr_inference(model, processor)
    
    if result:
        print(f"\n🎉 OCR Test Successful!")
        print(f"📝 Text: {result['text']}")
        print(f"⏱️ Time: {result['time_ms']:.2f} ms")
        print(f"📏 Image: {result['image_size']}")
    
    # Ask if user wants to start Gradio interface
    print(f"\n{'='*60}")
    print("🌐 Gradio Interface")
    print("="*60)
    
    choice = input("\nStart Gradio interface for interactive testing? (y/n): ").strip().lower()
    
    if choice == 'y':
        print("🚀 Starting Gradio interface...")
        demo = create_gradio_interface(model, processor)
        demo.launch(
            server_name="127.0.0.1",
            server_port=7861,  # Different port to avoid conflict
            share=False
        )
    else:
        print("✅ Test completed!")
        print("\nNext steps:")
        print("1. Use the main app: RUN.bat → [1] Start Application")
        print("2. Go to Testing Tab")
        print("3. Select 'Qwen2-VL-2B (Original)'")
        print("4. Test with your own images")

if __name__ == "__main__":
    main()
