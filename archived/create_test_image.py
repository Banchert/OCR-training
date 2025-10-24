"""
Create Test Image - สร้างรูปทดสอบ
"""

from PIL import Image, ImageDraw, ImageFont

def create_test_images():
    """สร้างรูปทดสอบหลายภาษา"""
    
    print("🎨 Creating test images...")
    print()
    
    # Test 1: English
    img1 = Image.new('RGB', (600, 150), color='white')
    draw1 = ImageDraw.Draw(img1)
    
    try:
        font = ImageFont.truetype("arial.ttf", 32)
    except:
        font = ImageFont.load_default()
    
    draw1.text((20, 50), "Hello World! OCR Test 123", fill='black', font=font)
    img1.save("test_english.png")
    print("✅ Created: test_english.png")
    
    # Test 2: Thai
    img2 = Image.new('RGB', (600, 150), color='white')
    draw2 = ImageDraw.Draw(img2)
    
    try:
        # Try to use a Thai font
        font_thai = ImageFont.truetype("C:/Windows/Fonts/tahoma.ttf", 32)
    except:
        font_thai = font
    
    draw2.text((20, 50), "สวัสดีครับ ทดสอบ OCR", fill='black', font=font_thai)
    img2.save("test_thai.png")
    print("✅ Created: test_thai.png")
    
    # Test 3: Numbers
    img3 = Image.new('RGB', (600, 150), color='white')
    draw3 = ImageDraw.Draw(img3)
    draw3.text((20, 50), "Price: $123.45 | Tel: 020-1234567", fill='black', font=font)
    img3.save("test_numbers.png")
    print("✅ Created: test_numbers.png")
    
    print()
    print("🎉 Test images created!")
    print()
    print("Test with:")
    print("  python test_ocr_simple.py test_english.png")
    print("  python test_ocr_simple.py test_thai.png")
    print("  python test_ocr_simple.py test_numbers.png")

if __name__ == "__main__":
    create_test_images()
