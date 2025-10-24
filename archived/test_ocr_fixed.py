"""
OCR ทดสอบอย่างง่าย - ไม่ใช้ Gradio
ใช้งานง่าย ไม่ซับซ้อน เหมาะสำหรับทดสอบด่วน
"""

import os
import sys
import time
from pathlib import Path
from PIL import Image
import torch

def test_ocr_simple(image_path, model_path=None):
    """ทดสอบ OCR แบบง่าย"""

    print("=" * 60)
    print("🔍 OCR ทดสอบอย่างง่าย")
    print("=" * 60)

    # กำหนด path โมเดล
    if model_path is None:
        model_path = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"

    model_path = Path(model_path)

    # ตรวจสอบภาพ
    if not Path(image_path).exists():
        print(f"❌ ไม่พบไฟล์ภาพ: {image_path}")
        return

    print(f"📸 ภาพ: {image_path}")
    print(f"🤖 โมเดล: {model_path}")

    try:
        # โหลด dependencies
        from transformers import Qwen2VLForConditionalGeneration, AutoProcessor

        print("⏳ กำลังโหลดโมเดล...")

        # โหลด processor
        processor = AutoProcessor.from_pretrained(
            model_path,
            trust_remote_code=True
        )

        # โหลด model
        model = Qwen2VLForConditionalGeneration.from_pretrained(
            model_path,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True,
            attn_implementation="sdpa"  # ใช้ SDPA แทน FlashAttention
        )
        model.eval()

        print(f"✅ โมเดลพร้อมใช้งานบน: {model.device}")
        print()

        # เตรียมภาพ
        image = Image.open(image_path).convert('RGB')
        print(f"📐 ขนาดภาพ: {image.size}")

        # เตรียมข้อความ
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": image_path},
                    {"type": "text", "text": "อ่านข้อความทั้งหมดจากภาพนี้ ให้ผลลัพธ์เป็นข้อความล้วน"}
                ],
            }
        ]

        # ประมวลผล
        text = processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )

        # โหลดและประมวลผลภาพ
        from qwen_vl_utils import process_vision_info
        image_inputs, video_inputs = process_vision_info(messages)

        inputs = processor(
            text=[text],
            images=image_inputs,
            videos=video_inputs,
            padding=True,
            return_tensors="pt",
        )
        inputs = inputs.to(model.device)

        print("🚀 กำลังประมวลผล...")

        # วัดเวลา
        start_time = time.time()

        with torch.no_grad():
            generated_ids = model.generate(
                **inputs,
                max_new_tokens=512,
                do_sample=False
            )

        inference_time = time.time() - start_time

        # ถอดรหัสผลลัพธ์
        input_token_len = inputs.input_ids.shape[1]
        generated_ids_trimmed = generated_ids[:, input_token_len:]

        predicted_text = processor.batch_decode(
            generated_ids_trimmed,
            skip_special_tokens=True,
            clean_up_tokenization_spaces=False
        )[0]

        # ทำความสะอาดผลลัพธ์
        predicted_text = predicted_text.strip()

        print("=" * 60)
        print("✅ ผลลัพธ์ OCR")
        print("=" * 60)
        print()
        print("📝 ข้อความที่ตรวจจับได้:")
        print(predicted_text)
        print()

        if torch.cuda.is_available():
            memory_used = torch.cuda.memory_allocated() / (1024**3)
            print(f"💾 ใช้ VRAM: {memory_used:.2f} GB")

        print(f"⏱️  เวลาในการประมวลผล: {inference_time:.2f} วินาที")

        return predicted_text

    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    """ฟังก์ชันหลัก"""

    print("OCR ทดสอบอย่างง่าย")
    print("==================")

    # ตรวจสอบอาร์กิวเมนต์
    if len(sys.argv) < 2:
        print("📖 วิธีใช้งาน:")
        print("  python test_ocr_fixed.py <ภาพที่ต้องการทดสอบ>")
        print()
        print("ตัวอย่าง:")
        print("  python test_ocr_fixed.py test_image.png")
        print("  python test_ocr_fixed.py ./test_simple.png")
        print()
        print("ภาพทดสอบที่มี:")
        test_images = list(Path(".").glob("test*.png"))
        for img in test_images[:5]:  # แสดง 5 ภาพแรก
            print(f"  - {img}")
        return

    image_path = sys.argv[1]

    # ทดสอบ OCR
    result = test_ocr_simple(image_path)

    if result:
        print()
        print("🎉 ทดสอบสำเร็จ!")
    else:
        print()
        print("❌ ทดสอบไม่สำเร็จ")

if __name__ == "__main__":
    main()
