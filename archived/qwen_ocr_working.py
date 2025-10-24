"""
Working Qwen OCR Implementation
การ implement Qwen OCR ที่ทำงานได้จริง
"""

import os
import sys
import time
from pathlib import Path
import torch
from PIL import Image
import gradio as gr

def load_qwen_model():
    """โหลดโมเดล Qwen"""
    
    model_path = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
    
    try:
        from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
        
        print("🔄 Loading Qwen2-VL processor...")
        processor = AutoProcessor.from_pretrained(
            model_path,
            trust_remote_code=True
        )
        
        print("🔄 Loading Qwen2-VL model...")
        model = Qwen2VLForConditionalGeneration.from_pretrained(
            model_path,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True,
            attn_implementation="eager"
        )
        model.eval()
        
        print("✅ Qwen2-VL model loaded successfully")
        return model, processor
        
    except Exception as e:
        print(f"❌ Failed to load Qwen model: {e}")
        return None, None

def run_qwen_ocr_correct(model, processor, image_path):
    """รัน OCR ด้วย Qwen2-VL อย่างถูกต้อง"""
    
    try:
        # Load and prepare image
        image = Image.open(image_path).convert('RGB')
        
        # Prepare conversation format for Qwen2-VL
        messages = [
            {
                "role": "user", 
                "content": [
                    {"type": "image", "image": image_path},
                    {"type": "text", "text": "What text can you see in this image? Please extract all text content."}
                ]
            }
        ]
        
        start_time = time.time()
        
        # Apply chat template
        text = processor.apply_chat_template(
            messages, 
            tokenize=False, 
            add_generation_prompt=True
        )
        
        # Process inputs
        inputs = processor(
            text=[text],
            images=[image],
            padding=True,
            return_tensors="pt"
        )
        
        # Move to device
        inputs = inputs.to(model.device)
        
        # Generate response
        with torch.no_grad():
            generated_ids = model.generate(
                **inputs,
                max_new_tokens=512,
                do_sample=False,
                pad_token_id=processor.tokenizer.eos_token_id
            )
        
        # Decode response
        generated_ids_trimmed = [
            out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
        ]
        
        response_text = processor.batch_decode(
            generated_ids_trimmed,
            skip_special_tokens=True,
            clean_up_tokenization_spaces=False
        )[0]
        
        inference_time = (time.time() - start_time) * 1000
        
        return {
            'text': response_text.strip(),
            'time_ms': inference_time,
            'success': True
        }
        
    except Exception as e:
        print(f"❌ OCR Error: {e}")
        return {
            'text': f"Error: {str(e)}",
            'time_ms': 0.0,
            'success': False
        }

def create_test_images():
    """สร้างภาพทดสอบหลายแบบ"""
    
    from PIL import Image, ImageDraw, ImageFont
    
    images = []
    
    # Test image 1: Simple English
    img1 = Image.new('RGB', (600, 200), color='white')
    draw1 = ImageDraw.Draw(img1)
    try:
        font = ImageFont.truetype("arial.ttf", 36)
    except:
        font = ImageFont.load_default()
    
    draw1.text((50, 50), "Hello World!", fill='black', font=font)
    draw1.text((50, 120), "Test 123", fill='black', font=font)
    img1.save("test_english.png")
    images.append(("test_english.png", "English Text"))
    
    # Test image 2: Mixed content
    img2 = Image.new('RGB', (600, 300), color='white')
    draw2 = ImageDraw.Draw(img2)
    
    texts = [
        "OCR Testing",
        "Numbers: 12345",
        "Symbols: @#$%",
        "Mixed: ABC123xyz"
    ]
    
    y_pos = 30
    for text in texts:
        draw2.text((30, y_pos), text, fill='black', font=font)
        y_pos += 60
    
    img2.save("test_mixed.png")
    images.append(("test_mixed.png", "Mixed Content"))
    
    return images

def test_qwen_ocr():
    """ทดสอบ Qwen OCR"""
    
    print("🧪 Testing Qwen OCR")
    print("=" * 50)
    
    # Load model
    model, processor = load_qwen_model()
    
    if model is None or processor is None:
        print("❌ Cannot test without model")
        return None, None
    
    # Create test images
    print("🎨 Creating test images...")
    test_images = create_test_images()
    
    # Test each image
    print("\n🔍 Testing OCR on sample images:")
    
    for image_path, description in test_images:
        print(f"\n📸 Testing: {description}")
        result = run_qwen_ocr_correct(model, processor, image_path)
        
        if result['success']:
            print(f"✅ Success!")
            print(f"📝 Text: {result['text']}")
            print(f"⏱️ Time: {result['time_ms']:.2f} ms")
        else:
            print(f"❌ Failed: {result['text']}")
    
    return model, processor

def create_gradio_demo(model, processor):
    """สร้าง Gradio demo"""
    
    def ocr_demo(image):
        """OCR demo function"""
        if image is None:
            return "❌ Please upload an image", 0.0, "No image"
        
        try:
            # Save uploaded image
            temp_path = "uploaded_image.png"
            image.save(temp_path)
            
            # Run OCR
            result = run_qwen_ocr_correct(model, processor, temp_path)
            
            if result['success']:
                status = f"✅ OCR completed in {result['time_ms']:.2f} ms"
                return result['text'], result['time_ms'], status
            else:
                return result['text'], 0.0, "❌ OCR failed"
                
        except Exception as e:
            return f"Error: {str(e)}", 0.0, "❌ Exception occurred"
    
    # Create interface
    with gr.Blocks(title="Qwen OCR Demo") as demo:
        gr.Markdown("# 🎯 Qwen2-VL-2B OCR Demo")
        gr.Markdown("**Working implementation of Qwen2-VL for OCR tasks**")
        
        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("### 📤 Input")
                
                image_input = gr.Image(
                    label="Upload Image",
                    type="pil"
                )
                
                ocr_button = gr.Button(
                    "🔍 Extract Text", 
                    variant="primary",
                    size="lg"
                )
                
                gr.Markdown("""
                ### 💡 Tips
                - Use clear, high-contrast images
                - Avoid very small text
                - Try different languages
                - Check processing time
                """)
                
            with gr.Column(scale=2):
                gr.Markdown("### 📤 Output")
                
                extracted_text = gr.Textbox(
                    label="Extracted Text",
                    lines=8,
                    placeholder="Extracted text will appear here...",
                    show_copy_button=True
                )
                
                with gr.Row():
                    processing_time = gr.Number(
                        label="Processing Time (ms)",
                        value=0.0
                    )
                    
                    status_text = gr.Textbox(
                        label="Status",
                        value="Ready",
                        interactive=False
                    )
        
        gr.Markdown("""
        ---
        
        ### 📊 Model Information
        
        - **Model:** Qwen2-VL-2B-Instruct
        - **Size:** 4.2 GB (2B parameters)
        - **GPU:** RTX 4090 D (24GB VRAM)
        - **Attention:** Eager (stable)
        - **Languages:** Multi-language support
        
        ### 🎯 Test Suggestions
        
        1. **English text** - Basic functionality
        2. **Thai text** - Asian language support  
        3. **Lao text** - Target language
        4. **Mixed content** - Numbers, symbols
        5. **Different fonts** - Robustness test
        """)
        
        # Connect events
        ocr_button.click(
            fn=ocr_demo,
            inputs=[image_input],
            outputs=[extracted_text, processing_time, status_text]
        )
    
    return demo

def main():
    """Main function"""
    
    print("🚀 Qwen OCR Working Implementation")
    print("=" * 60)
    
    # Test OCR functionality
    model, processor = test_qwen_ocr()
    
    if model is None or processor is None:
        print("❌ Cannot start demo without working model")
        return
    
    print(f"\n{'='*60}")
    print("🌐 Starting Gradio Demo")
    print("="*60)
    print("📱 Features:")
    print("  • Upload any image")
    print("  • Extract text using Qwen2-VL")
    print("  • Multi-language support")
    print("  • Real-time processing")
    print()
    
    # Create and launch demo
    demo = create_gradio_demo(model, processor)
    
    print("🚀 Launching demo at http://127.0.0.1:7863")
    print("Press Ctrl+C to stop")
    
    demo.launch(
        server_name="127.0.0.1",
        server_port=7863,
        share=False,
        show_error=True
    )

if __name__ == "__main__":
    main()
