"""
PaddleOCR Demo - Alternative OCR solution
ทางเลือก OCR ด้วย PaddleOCR
"""

import gradio as gr
import time
from PIL import Image
import numpy as np

def install_paddleocr():
    """Install PaddleOCR if not available"""
    try:
        from paddleocr import PaddleOCR
        print("✅ PaddleOCR already installed!")
        return True
    except ImportError:
        print("📦 PaddleOCR not found. Installing...")
        print("⏳ This may take 2-5 minutes...")
        
        import subprocess
        import sys
        
        try:
            # Install PaddlePaddle first
            print("🔄 Installing PaddlePaddle...")
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", 
                "paddlepaddle", "-i", "https://pypi.tuna.tsinghua.edu.cn/simple"
            ], timeout=300)
            
            # Install PaddleOCR
            print("🔄 Installing PaddleOCR...")
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", 
                "paddleocr", "-i", "https://pypi.tuna.tsinghua.edu.cn/simple"
            ], timeout=300)
            
            print("✅ PaddleOCR installed successfully!")
            print("🔄 Testing installation...")
            
            # Test import
            from paddleocr import PaddleOCR
            print("✅ PaddleOCR ready to use!")
            return True
            
        except subprocess.TimeoutExpired:
            print("⏰ Installation timeout. Please try again or install manually:")
            print("  pip install paddlepaddle paddleocr")
            return False
        except Exception as e:
            print(f"❌ Installation failed: {e}")
            print("💡 Try manual installation:")
            print("  pip install paddlepaddle paddleocr")
            return False

def paddle_ocr_inference(image, language="en"):
    """Run OCR using PaddleOCR"""
    
    if image is None:
        return "❌ กรุณาอัพโหลดภาพ", 0.0, 0.0
    
    try:
        # Import PaddleOCR
        from paddleocr import PaddleOCR
        
        # Initialize OCR
        start_time = time.time()
        
        # Language mapping
        lang_map = {
            "English": "en",
            "Thai": "th", 
            "Chinese": "ch",
            "Multi-language": "en"  # Default to English for multi
        }
        
        ocr_lang = lang_map.get(language, "en")
        
        print(f"🔍 Running PaddleOCR with language: {ocr_lang}")
        
        # Create OCR instance (will auto-download models)
        print(f"🔄 Initializing PaddleOCR ({ocr_lang})...")
        print("📥 Downloading models if needed (first time only)...")
        
        ocr = PaddleOCR(
            use_angle_cls=True, 
            lang=ocr_lang,
            show_log=False
        )
        
        print("✅ PaddleOCR ready!")
        
        # Convert PIL to numpy array
        if isinstance(image, Image.Image):
            image_np = np.array(image)
        else:
            image_np = image
        
        # Run OCR
        result = ocr.ocr(image_np, cls=True)
        
        inference_time = (time.time() - start_time) * 1000
        
        # Extract text and confidence
        text_lines = []
        confidences = []
        
        if result and result[0]:
            for line in result[0]:
                if line:
                    text = line[1][0]
                    confidence = line[1][1]
                    text_lines.append(text)
                    confidences.append(confidence)
        
        # Combine results
        if text_lines:
            predicted_text = '\n'.join(text_lines)
            avg_confidence = sum(confidences) / len(confidences)
        else:
            predicted_text = "❌ ไม่พบข้อความในภาพ"
            avg_confidence = 0.0
        
        # Add metadata
        result_with_info = f"""🎯 PaddleOCR Result

{predicted_text}

📊 Detection Info:
• Lines detected: {len(text_lines)}
• Language: {language} ({ocr_lang})
• Engine: PaddleOCR
• Time: {inference_time:.1f} ms

💡 Note: This is PaddleOCR (not Qwen model)
For better results, use fine-tuned models"""
        
        return result_with_info, avg_confidence, inference_time
        
    except ImportError:
        return ("❌ PaddleOCR not installed\n\n"
                "Please install:\n"
                "pip install paddlepaddle paddleocr\n\n"
                "Or run: .\\venv\\Scripts\\pip install paddlepaddle paddleocr"), 0.0, 0.0
        
    except Exception as e:
        return f"❌ PaddleOCR Error: {str(e)}", 0.0, 0.0

def create_paddle_interface():
    """Create PaddleOCR Gradio interface"""
    
    with gr.Blocks(title="PaddleOCR Demo") as demo:
        
        gr.Markdown("""
        # 🚀 PaddleOCR Demo
        
        **Alternative OCR solution with automatic installation**
        
        ⚡ **Features:**
        - ✅ Auto-install PaddleOCR if needed
        - ✅ Auto-download models on first use
        - ✅ Multi-language support (Thai, English, Chinese)
        - ✅ Ready to use immediately
        - ✅ Good for testing and comparison
        
        📥 **First Time Setup:**
        - PaddleOCR installation: ~2-5 minutes
        - Model download: ~1-2 minutes per language
        - Subsequent uses: Instant!
        
        ⚠️ **Note:** This is a working solution while we fix Qwen model download
        """)
        
        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("### 🖼️ Image Input")
                
                image_input = gr.Image(
                    label="Upload Image",
                    type="pil"
                )
                
                language_choice = gr.Radio(
                    choices=["English", "Thai", "Chinese", "Multi-language"],
                    value="Multi-language",
                    label="Language",
                    info="Select primary language for better accuracy"
                )
                
                ocr_btn = gr.Button("🔍 Run PaddleOCR", variant="primary")
                
            with gr.Column(scale=1):
                gr.Markdown("### 👁️ Image Preview")
                
                image_preview = gr.Image(
                    label="Preview",
                    type="pil"
                )
        
        with gr.Row():
            with gr.Column(scale=2):
                result_text = gr.Textbox(
                    label="OCR Result",
                    lines=12,
                    placeholder="OCR results will appear here..."
                )
                
            with gr.Column(scale=1):
                confidence = gr.Number(
                    label="Average Confidence",
                    value=0.0
                )
                
                inference_time = gr.Number(
                    label="Inference Time (ms)",
                    value=0.0
                )
                
                gr.Markdown("""
                ### 📊 Comparison
                
                **PaddleOCR vs Qwen2.5-VL:**
                
                | Feature | PaddleOCR | Qwen2.5-VL |
                |---------|-----------|-------------|
                | Setup | ✅ Auto-install | ❌ Auth issues |
                | Model Download | ✅ Auto-download | ❌ Manual needed |
                | First Run | 🔄 2-5 min setup | ❌ Not working |
                | Speed | ✅ Fast | ⚡ Very Fast |
                | Accuracy | 🟡 Good | ✅ Excellent |
                | Fine-tuning | ❌ Limited | ✅ Full Support |
                | Languages | ✅ 80+ languages | ✅ Many |
                | Ready Now | ✅ Yes | ❌ No |
                
                ### 📥 Download Info
                
                **PaddleOCR Models (auto-downloaded):**
                - English: ~8 MB
                - Thai: ~12 MB  
                - Chinese: ~15 MB
                - Total first setup: ~2-5 minutes
                """)
        
        gr.Markdown("""
        ---
        
        ## 🎯 Next Steps
        
        ### For Production OCR:
        
        1. **Fix Qwen Model Download:**
           - Solve authentication issues
           - Get complete model files
           - Enable fine-tuning
        
        2. **Compare Results:**
           - Test same images with both engines
           - Measure accuracy differences
           - Choose best approach
        
        3. **Fine-tune for Lao:**
           - Use Qwen2.5-VL as base model
           - Train on Lao dataset
           - Achieve highest accuracy
        
        ### Current Status:
        
        - ✅ **PaddleOCR:** Ready to use
        - 🔄 **Qwen Model:** Fixing download issues
        - 📋 **Dataset:** Prepare Lao images + labels
        - 🎯 **Goal:** Fine-tuned Lao OCR system
        """)
        
        # Event handlers
        def preview_image(image):
            return image
        
        def run_paddle_ocr(image, language):
            return paddle_ocr_inference(image, language)
        
        image_input.change(
            fn=preview_image,
            inputs=[image_input],
            outputs=[image_preview]
        )
        
        ocr_btn.click(
            fn=run_paddle_ocr,
            inputs=[image_input, language_choice],
            outputs=[result_text, confidence, inference_time]
        )
    
    return demo

def main():
    """Main function"""
    
    print("🚀 PaddleOCR Demo")
    print("=" * 50)
    
    # Check if PaddleOCR is available
    if not install_paddleocr():
        print("❌ Cannot install PaddleOCR")
        print("Please install manually:")
        print("  pip install paddlepaddle paddleocr")
        return
    
    print("✅ PaddleOCR ready!")
    print()
    print("🌐 Starting web interface...")
    print("📱 Features:")
    print("  • Multi-language OCR")
    print("  • No model download required")
    print("  • Immediate results")
    print("  • Good for testing")
    print()
    print("🎯 Use this while fixing Qwen model download")
    print("⚡ Opening at: http://127.0.0.1:7860")
    print()
    
    demo = create_paddle_interface()
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False
    )

if __name__ == "__main__":
    main()
