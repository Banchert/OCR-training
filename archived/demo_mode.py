"""
Demo Mode - OCR without actual model
โหมดทดสอบ - OCR โดยไม่ต้องใช้โมเดลจริง
"""

import gradio as gr
import time
import random
from PIL import Image
import io
import base64

def demo_ocr(image_path):
    """Demo OCR function"""
    
    if image_path is None:
        return "❌ กรุณาอัพโหลดภาพ", 0.0, 0.0
    
    # Simulate processing time
    time.sleep(2)
    
    # Load image to get dimensions
    try:
        img = Image.open(image_path)
        width, height = img.size
    except:
        width, height = 800, 600
    
    # Generate demo OCR results
    demo_texts = [
        "สวัสดีครับ\nยินดีต้อนรับสู่ระบบ OCR\nสำหรับภาษาลาว",
        "ສະບາຍດີ\nຍິນດີຕ້ອນຮັບ\nລະບົບ OCR ພາສາລາວ",
        "Hello World\nWelcome to OCR System\nMulti-language Support",
        "ข้อความตัวอย่าง\nระบบ OCR ภาษาไทย\nทดสอบการทำงาน",
        "ຂໍ້ຄວາມຕົວຢ່າງ\nລະບົບ OCR\nພາສາລາວ ແລະ ໄທ"
    ]
    
    # Random result
    predicted_text = random.choice(demo_texts)
    confidence = random.uniform(0.85, 0.98)
    inference_time = random.uniform(1500, 3500)
    
    result_text = f"""🎯 Demo OCR Result

{predicted_text}

📊 Image Info:
• Size: {width}x{height} pixels
• Mode: Demo (No actual model)

⚠️ Note: This is a demo result
Real OCR requires model download"""
    
    return result_text, confidence, inference_time

def create_demo_interface():
    """Create demo interface"""
    
    with gr.Blocks(title="OCR Demo Mode") as demo:
        
        gr.Markdown("""
        # 🎯 OCR Demo Mode
        
        **ทดสอบ UI โดยไม่ต้องใช้โมเดลจริง**
        
        ⚠️ **หมายเหตุ:** นี่เป็นโหมดทดสอบ ผลลัพธ์เป็นแค่ตัวอย่าง
        
        สำหรับ OCR จริง กรุณาดาวน์โหลดโมเดลก่อน:
        - `RUN.bat → [6] Download Model`
        """)
        
        with gr.Row():
            with gr.Column():
                image_input = gr.File(
                    label="เลือกไฟล์ภาพ",
                    file_types=["image"]
                )
                
                test_btn = gr.Button("🎯 Demo OCR", variant="primary")
                
            with gr.Column():
                image_preview = gr.Image(
                    label="ตัวอย่างภาพ",
                    type="pil"
                )
        
        with gr.Row():
            with gr.Column():
                result_text = gr.Textbox(
                    label="ผลลัพธ์ OCR (Demo)",
                    lines=10,
                    placeholder="ผลลัพธ์จะแสดงที่นี่..."
                )
                
            with gr.Column():
                confidence = gr.Number(
                    label="Confidence Score",
                    value=0.0
                )
                
                inference_time = gr.Number(
                    label="Inference Time (ms)",
                    value=0.0
                )
        
        gr.Markdown("""
        ---
        
        ## 🚀 ขั้นตอนถัดไป
        
        ### สำหรับ OCR จริง:
        
        1. **ดาวน์โหลดโมเดล:**
           ```bash
           RUN.bat → [6] Download Model
           ```
        
        2. **เลือกโมเดล:**
           - Qwen2.5-VL-2B-Instruct (แนะนำ)
           - หรือ Qwen2-VL-2B-Instruct
        
        3. **รอดาวน์โหลดเสร็จ:** ~10-20 นาที
        
        4. **ทดสอบ OCR จริง:**
           ```bash
           RUN.bat → [1] Start Application
           ```
        
        ### ปัญหาที่พบ:
        
        - ❌ **401 Unauthorized:** HuggingFace ต้องการ authentication
        - ❌ **Permission Error:** ไฟล์ถูกใช้งานอยู่
        
        ### วิธีแก้:
        
        1. **ลองใหม่ภายหลัง:** HuggingFace อาจมีปัญหาชั่วคราว
        2. **ใช้ VPN:** ถ้า ISP บล็อก
        3. **ใช้ Demo Mode นี้:** สำหรับทดสอบ UI
        """)
        
        # Event handlers
        def preview_image(file):
            if file is None:
                return None
            try:
                return Image.open(file)
            except:
                return None
        
        def run_demo_ocr(file):
            if file is None:
                return "❌ กรุณาอัพโหลดภาพ", 0.0, 0.0
            return demo_ocr(file)
        
        image_input.change(
            fn=preview_image,
            inputs=[image_input],
            outputs=[image_preview]
        )
        
        test_btn.click(
            fn=run_demo_ocr,
            inputs=[image_input],
            outputs=[result_text, confidence, inference_time]
        )
    
    return demo

def main():
    """Main function"""
    
    print("🎯 Starting OCR Demo Mode...")
    print("=" * 50)
    print()
    print("📱 Demo features:")
    print("  • Upload images")
    print("  • Preview images") 
    print("  • Demo OCR results")
    print("  • UI testing")
    print()
    print("⚠️ Note: Results are fake/demo only")
    print("For real OCR, download models first")
    print()
    print("🌐 Opening at: http://127.0.0.1:7860")
    print("Press Ctrl+C to stop")
    print()
    
    demo = create_demo_interface()
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False
    )

if __name__ == "__main__":
    main()
