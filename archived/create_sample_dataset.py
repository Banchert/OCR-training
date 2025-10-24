"""
สร้าง Sample Dataset สำหรับทดสอบ
Create a small sample dataset for testing
"""

import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random

def create_sample_dataset(output_dir="./datasets/sample_lao", num_samples=20):
    """
    สร้าง sample dataset ด้วยภาพและ text ภาษาลาว
    
    Args:
        output_dir: โฟลเดอร์ output
        num_samples: จำนวน samples ที่ต้องการ
    """
    print(f"Creating sample dataset with {num_samples} samples...")
    print(f"Output directory: {output_dir}")
    
    # สร้างโฟลเดอร์
    output_path = Path(output_dir)
    images_dir = output_path / "images"
    labels_dir = output_path / "labels"
    
    images_dir.mkdir(parents=True, exist_ok=True)
    labels_dir.mkdir(parents=True, exist_ok=True)
    
    # ตัวอย่างข้อความภาษาลาว
    lao_texts = [
        "ສະບາຍດີ",
        "ຂອບໃຈ",
        "ລາວ",
        "ພາສາລາວ",
        "ສາທາລະນະລັດ",
        "ປະຊາທິປະໄຕ",
        "ປະຊາຊົນລາວ",
        "ວຽງຈັນ",
        "ຫຼວງພະບາງ",
        "ປາກເຊ",
        "ສະຫວັນນະເຂດ",
        "ຊຽງຂວາງ",
        "ບໍລິກຳ",
        "ການສຶກສາ",
        "ສຸຂະພາບ",
        "ເສດຖະກິດ",
        "ວັດທະນະທຳ",
        "ປະຫວັດສາດ",
        "ພູມສາດ",
        "ວິທະຍາສາດ",
    ]
    
    # สร้าง samples
    for i in range(num_samples):
        # เลือกข้อความ
        text = lao_texts[i % len(lao_texts)]
        
        # สร้างภาพ
        width, height = 400, 100
        image = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(image)
        
        # พยายามใช้ font ที่รองรับภาษาลาว
        try:
            # ลองหา font ที่รองรับภาษาลาว
            font_paths = [
                "C:/Windows/Fonts/phetsarath_ot.ttf",  # Phetsarath OT
                "C:/Windows/Fonts/DokChampa.ttf",      # DokChampa
                "C:/Windows/Fonts/arial.ttf",          # Arial (fallback)
            ]
            
            font = None
            for font_path in font_paths:
                if os.path.exists(font_path):
                    font = ImageFont.truetype(font_path, 40)
                    break
            
            if font is None:
                font = ImageFont.load_default()
        except:
            font = ImageFont.load_default()
        
        # วาดข้อความ
        # คำนวณตำแหน่งกึ่งกลาง
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (width - text_width) // 2
        y = (height - text_height) // 2
        
        # เพิ่มความหลากหลาย
        bg_color = (255, 255, 255)  # white
        text_color = (0, 0, 0)  # black
        
        # สุ่มสีพื้นหลังและข้อความ
        if random.random() > 0.5:
            bg_color = (random.randint(240, 255), random.randint(240, 255), random.randint(240, 255))
        
        image = Image.new('RGB', (width, height), color=bg_color)
        draw = ImageDraw.Draw(image)
        draw.text((x, y), text, fill=text_color, font=font)
        
        # เพิ่ม noise เล็กน้อย
        if random.random() > 0.7:
            for _ in range(random.randint(5, 15)):
                px = random.randint(0, width-1)
                py = random.randint(0, height-1)
                image.putpixel((px, py), (random.randint(200, 255), random.randint(200, 255), random.randint(200, 255)))
        
        # บันทึกภาพ
        image_filename = f"sample_{i:04d}.png"
        label_filename = f"sample_{i:04d}.txt"
        
        image_path = images_dir / image_filename
        label_path = labels_dir / label_filename
        
        image.save(image_path)
        
        # บันทึก label
        with open(label_path, 'w', encoding='utf-8') as f:
            f.write(text)
        
        print(f"  Created: {image_filename} -> {text}")
    
    print(f"\n✓ Created {num_samples} samples successfully!")
    print(f"\nDataset structure:")
    print(f"  {output_dir}/")
    print(f"    images/")
    print(f"      sample_0000.png")
    print(f"      sample_0001.png")
    print(f"      ...")
    print(f"    labels/")
    print(f"      sample_0000.txt")
    print(f"      sample_0001.txt")
    print(f"      ...")
    
    print(f"\nYou can now use this dataset for testing:")
    print(f"  python train_minimal.py --dataset {output_dir} --epochs 1")
    print(f"  python app.py  # Then import dataset in UI")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Create sample dataset')
    parser.add_argument('--output', type=str, default='./datasets/sample_lao',
                        help='Output directory')
    parser.add_argument('--num_samples', type=int, default=20,
                        help='Number of samples to create')
    
    args = parser.parse_args()
    
    create_sample_dataset(args.output, args.num_samples)
