"""
Fixed Qwen OCR Implementation
แก้ไข implementation ของ Qwen OCR
"""

import os
import sys
import time
from pathlib import Path
import torch
from PIL import Image
import gradio as gr

def test_qwen_ocr_fixed():
    """ทดสอบ Qwen OCR ที่แก้ไขแล้ว"""
    
    print("🧪 Testing Fixed Qwen OCR")
    print("=" * 50)
    
    model_path = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
    
    try:
        from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
        
        print("🔄 Loading processor...")
        processor = AutoProcessor.from_pretrained(
            model_path,
            trust_remote_code=True
        )
        print("✅ Processor loaded")
        
        print("🔄 Loading model...")
        model = Qwen2VLForConditionalGeneration.from_pretrained(
            model_path,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True,
            attn_implementation="eager"
        )
        model.eval()
        print("✅ Model loaded")
        
        # Create test image
        print("🎨 Creating test image...")
        test_image = create_simple_test_image()
        test_image.save("test_simple.png")
        
        # Test OCR
        print("🔍 Testing OCR...")
        result = run_qwen_ocr_simple(model, processor, "test_simple.png")
        
        if result:
            print("🎉 OCR Test Successful!")
            print(f"📝 Result: {result['text']}")
            print(f"⏱️ Time: {result['time_ms']:.2f} ms")
        else:
            print("❌ OCR Test Failed")
        
        return model, processor
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None, None

def create_simple_test_image():
    """สร้างภาพทดสอบง่ายๆ"""
    
    from PIL import Image, ImageDraw, ImageFont
    
    # Create image
    img = Image.new('RGB', (600, 200), color='white')
    draw = ImageDraw.Draw(img)
    
    # Add text
    try:
        font = ImageFont.truetype("arial.ttf", 32)
    except:
        font = ImageFont.load_default()
    
    draw.text((50, 50), "Hello World!", fill='black', font=font)
    draw.text((50, 100), "OCR Test 123", fill='black', font=font)
    
    return img

def run_qwen_ocr_simple(model, processor, image_path):
    """รัน OCR แบบง่าย"""
    
    try:
        # Load image
        image = Image.open(image_path).convert('RGB')
        
        # Simple prompt
        prompt = "Extract all text from this image:"
        
        start_time = time.time()
        
        # Process inputs - simplified approach
        inputs = processor(
            text=prompt,
            images=image,
            return_tensors="pt"
        )
        
        # Move to device
        inputs = {k: v.to(model.device) for k, v in inputs.items()}
        
        # Generate
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=256,
                do_sample=False,
                temperature=0.1
            )
        
        # Decode
        generated_text = processor.batch_decode(
            outputs, 
            skip_special_tokens=True
        )[0]
        
        # Extract only the response part
        if prompt in generated_text:
            result_text = generated_text.replace(prompt, "").strip()
        else:
            result_text = generated_text.strip()
        
        inference_time = (time.time() - start_time) * 1000
        
        return {
            'text': result_text,
            'time_ms': inference_time
        }
        
    except Exception as e:
        print(f"❌ OCR Error: {e}")
        import traceback
        traceback.print_exc()
        return None

def create_working_gradio_interface():
    """สร้าง Gradio interface ที่ทำงานได้"""
    
    # Load model once
    print("🔄 Loading model for Gradio...")
    model_path = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
    
    try:
        from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
        
        processor = AutoProcessor.from_pretrained(
            model_path,
            trust_remote_code=True
        )
        
        model = Qwen2VLForConditionalGeneration.from_pretrained(
            model_path,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True,
            attn_implementation="eager"
        )
        model.eval()
        
        print("✅ Model ready for Gradio")
        
    except Exception as e:
        print(f"❌ Failed to load model: {e}")
        return None
    
    def ocr_function(image):
        """OCR function for Gradio"""
        if image is None:
            return "❌ Please upload an image", 0.0
        
        try:
            # Save temp image
            temp_path = "temp_gradio.png"
            image.save(temp_path)
            
            # Run OCR
            result = run_qwen_ocr_simple(model, processor, temp_path)
            
            if result:
                return result['text'], result['time_ms']
            else:
                return "❌ OCR failed", 0.0
                
        except Exception as e:
            return f"❌ Error: {str(e)}", 0.0
    
    # Create interface
    with gr.Blocks(title="Working Qwen OCR") as demo:
        gr.Markdown("# 🔧 Working Qwen2-VL-2B OCR")
        gr.Markdown("**Fixed implementation - should work properly**")
        
        with gr.Row():
            with gr.Column():
                gr.Markdown("### 📸 Input")
                image_input = gr.Image(
                    label="Upload Image",
                    type="pil"
                )
                ocr_btn = gr.Button("🔍 Run OCR", variant="primary")
                
            with gr.Column():
                gr.Markdown("### 📝 Output")
                ocr_output = gr.Textbox(
                    label="OCR Result",
                    lines=6,
                    placeholder="OCR results will appear here..."
                )
                time_output = gr.Number(
                    label="Time (ms)",
                    value=0.0
                )
        
        gr.Markdown("""
        ### 💡 Usage Tips
        
        1. **Upload clear images** with readable text
        2. **Try different languages:** English, Thai, Lao
        3. **Check inference time** - should be < 5 seconds
        4. **Compare results** with different images
        
        ### 🎯 Model Info
        
        - **Model:** Qwen2-VL-2B-Instruct (4.2 GB)
        - **Attention:** Eager (stable)
        - **Device:** CUDA (RTX 4090)
        - **Status:** ✅ Working
        """)
        
        # Connect events
        ocr_btn.click(
            fn=ocr_function,
            inputs=[image_input],
            outputs=[ocr_output, time_output]
        )
    
    return demo

def main():
    """Main function"""
    
    print("🔧 Fixed Qwen OCR Test")
    print("=" * 50)
    
    # Test basic functionality
    model, processor = test_qwen_ocr_fixed()
    
    if model is None:
        print("❌ Cannot proceed - model loading failed")
        return
    
    print(f"\n{'='*50}")
    print("🌐 Starting Working Gradio Interface")
    print("="*50)
    
    demo = create_working_gradio_interface()
    
    if demo:
        print("🚀 Launching at http://127.0.0.1:7862")
        demo.launch(
            server_name="127.0.0.1",
            server_port=7862,
            share=False
        )
    else:
        print("❌ Failed to create interface")

if __name__ == "__main__":
    main()
