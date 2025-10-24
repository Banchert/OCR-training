"""
📥 Download and Setup Qwen2-VL Model
ดาวน์โหลดและตั้งค่าโมเดล Qwen2-VL สำหรับ Fine-tuning
"""

import os
import sys
from pathlib import Path
import torch
from huggingface_hub import snapshot_download, login
from dotenv import load_dotenv
import shutil

# โหลด environment variables
load_dotenv()

def check_requirements():
    """ตรวจสอบความพร้อมของระบบ"""
    
    print("=" * 80)
    print("🔍 ตรวจสอบความพร้อมของระบบ")
    print("=" * 80)
    print()
    
    issues = []
    
    # 1. ตรวจสอบ Python version
    python_version = sys.version_info
    print(f"✅ Python: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # 2. ตรวจสอบ PyTorch
    try:
        print(f"✅ PyTorch: {torch.__version__}")
    except:
        print("❌ PyTorch: ไม่พบ")
        issues.append("ติดตั้ง PyTorch: pip install torch torchvision torchaudio")
    
    # 3. ตรวจสอบ CUDA
    if torch.cuda.is_available():
        gpu_name = torch.cuda.get_device_name(0)
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
        print(f"✅ GPU: {gpu_name}")
        print(f"✅ VRAM: {gpu_memory:.1f} GB")
        
        if gpu_memory < 8:
            print(f"⚠️  คำเตือน: VRAM น้อยกว่า 8 GB อาจไม่เพียงพอ")
    else:
        print("⚠️  GPU: ไม่พบ CUDA (จะใช้ CPU - ช้ามาก)")
    
    # 4. ตรวจสอบพื้นที่ว่าง
    total, used, free = shutil.disk_usage(".")
    free_gb = free / (1024**3)
    print(f"✅ พื้นที่ว่าง: {free_gb:.1f} GB")
    
    if free_gb < 15:
        print(f"⚠️  คำเตือน: พื้นที่ว่างน้อยกว่า 15 GB")
        issues.append("ต้องการพื้นที่อย่างน้อย 15 GB สำหรับโมเดล 2B")
    
    # 5. ตรวจสอบ HuggingFace token
    hf_token = os.getenv('HF_TOKEN')
    if hf_token and hf_token != 'your_huggingface_token_here':
        print(f"✅ HuggingFace Token: พบ")
    else:
        print(f"⚠️  HuggingFace Token: ไม่พบ")
        print(f"   💡 บางโมเดลอาจต้องการ token")
        print(f"   💡 ตั้งค่าใน .env: HF_TOKEN=your_token")
    
    print()
    
    if issues:
        print("⚠️  พบปัญหา:")
        for issue in issues:
            print(f"   - {issue}")
        print()
        response = input("ต้องการดำเนินการต่อไหม? (y/n): ")
        if response.lower() != 'y':
            return False
    
    return True


def download_model(model_name="Qwen/Qwen2-VL-2B-Instruct", save_to="base_models"):
    """ดาวน์โหลดโมเดล"""
    
    print("=" * 80)
    print(f"📥 ดาวน์โหลดโมเดล: {model_name}")
    print("=" * 80)
    print()
    
    # กำหนด path
    model_dir_name = model_name.replace("/", "_")
    save_path = Path("./models") / save_to / model_dir_name
    
    print(f"📦 โมเดล: {model_name}")
    print(f"📁 บันทึกที่: {save_path}")
    print()
    
    # ตรวจสอบว่ามีอยู่แล้วหรือไม่
    if save_path.exists() and any(save_path.iterdir()):
        print("✅ โมเดลมีอยู่แล้ว!")
        print()
        
        # แสดงข้อมูลโมเดล
        files = list(save_path.rglob('*'))
        file_count = len([f for f in files if f.is_file()])
        total_size = sum(f.stat().st_size for f in files if f.is_file())
        size_gb = total_size / (1024**3)
        
        print(f"   📊 จำนวนไฟล์: {file_count}")
        print(f"   💾 ขนาด: {size_gb:.2f} GB")
        print()
        
        response = input("ต้องการดาวน์โหลดใหม่ไหม? (y/n): ")
        if response.lower() != 'y':
            return save_path
        
        # ลบโฟลเดอร์เก่า
        print("🗑️  ลบโฟลเดอร์เก่า...")
        shutil.rmtree(save_path)
    
    # สร้างโฟลเดอร์
    save_path.mkdir(parents=True, exist_ok=True)
    
    # Login ถ้ามี token
    hf_token = os.getenv('HF_TOKEN')
    if hf_token and hf_token != 'your_huggingface_token_here':
        try:
            login(token=hf_token)
            print("✅ Login HuggingFace สำเร็จ")
        except:
            print("⚠️  Login HuggingFace ล้มเหลว")
    
    print()
    print("⏳ กำลังดาวน์โหลด...")
    print("   (อาจใช้เวลา 10-30 นาที ขึ้นอยู่กับความเร็วอินเทอร์เน็ต)")
    print()
    
    try:
        # ดาวน์โหลด
        snapshot_download(
            repo_id=model_name,
            local_dir=str(save_path),
            local_dir_use_symlinks=False,
            resume_download=True,
            max_workers=4
        )
        
        print()
        print("✅ ดาวน์โหลดสำเร็จ!")
        print()
        
        # แสดงข้อมูลโมเดล
        files = list(save_path.rglob('*'))
        file_count = len([f for f in files if f.is_file()])
        total_size = sum(f.stat().st_size for f in files if f.is_file())
        size_gb = total_size / (1024**3)
        
        print(f"📊 ข้อมูลโมเดล:")
        print(f"   📁 Path: {save_path}")
        print(f"   📊 Files: {file_count}")
        print(f"   💾 Size: {size_gb:.2f} GB")
        print()
        
        return save_path
        
    except KeyboardInterrupt:
        print()
        print("⚠️  ยกเลิกการดาวน์โหลด")
        print("💡 สามารถดาวน์โหลดต่อได้โดยรันสคริปต์อีกครั้ง")
        return None
        
    except Exception as e:
        print()
        print(f"❌ เกิดข้อผิดพลาด: {str(e)}")
        print()
        print("💡 วิธีแก้ไข:")
        print("   1. ตรวจสอบการเชื่อมต่ออินเทอร์เน็ต")
        print("   2. ตรวจสอบพื้นที่ว่างในดิสก์")
        print("   3. ตรวจสอบ HuggingFace token (ถ้าจำเป็น)")
        print("   4. ลองรันสคริปต์อีกครั้ง")
        print()
        return None


def test_model(model_path):
    """ทดสอบโหลดโมเดล"""
    
    print("=" * 80)
    print("🧪 ทดสอบโหลดโมเดล")
    print("=" * 80)
    print()
    
    try:
        from transformers import AutoProcessor, Qwen2VLForConditionalGeneration
        
        print("⏳ กำลังโหลด processor...")
        processor = AutoProcessor.from_pretrained(str(model_path))
        print("✅ โหลด processor สำเร็จ")
        
        print("⏳ กำลังโหลดโมเดล...")
        model = Qwen2VLForConditionalGeneration.from_pretrained(
            str(model_path),
            torch_dtype=torch.float16,
            device_map="auto"
        )
        print("✅ โหลดโมเดลสำเร็จ")
        
        # แสดงข้อมูลโมเดล
        print()
        print("📊 ข้อมูลโมเดล:")
        
        total_params = sum(p.numel() for p in model.parameters())
        trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
        
        print(f"   📈 Total Parameters: {total_params:,}")
        print(f"   🎯 Trainable Parameters: {trainable_params:,}")
        print(f"   🎮 Device: {model.device}")
        
        if torch.cuda.is_available():
            allocated = torch.cuda.memory_allocated() / (1024**3)
            print(f"   💾 GPU Memory Used: {allocated:.2f} GB")
        
        print()
        print("✅ โมเดลพร้อมใช้งาน!")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {str(e)}")
        print()
        return False


def main():
    """Main function"""
    
    print()
    print("=" * 80)
    print("🚀 OCR Fine-tuning - Model Setup")
    print("=" * 80)
    print()
    
    # 1. ตรวจสอบความพร้อม
    if not check_requirements():
        print("❌ ระบบไม่พร้อม")
        return
    
    print()
    
    # 2. เลือกโมเดล
    print("=" * 80)
    print("📦 เลือกโมเดล")
    print("=" * 80)
    print()
    print("โมเดลที่รองรับ:")
    print()
    print("1. Qwen/Qwen2-VL-2B-Instruct (แนะนำ)")
    print("   - ขนาด: ~4-5 GB")
    print("   - VRAM: 8 GB ขึ้นไป")
    print("   - เหมาะสำหรับ: RTX 3060, RTX 4060, RTX 4090")
    print()
    print("2. Qwen/Qwen2-VL-7B-Instruct")
    print("   - ขนาด: ~14-15 GB")
    print("   - VRAM: 16 GB ขึ้นไป")
    print("   - เหมาะสำหรับ: RTX 4080, RTX 4090, A100")
    print()
    print("3. Qwen/Qwen2.5-VL-2B-Instruct (ใหม่กว่า)")
    print("   - ขนาด: ~4-5 GB")
    print("   - VRAM: 8 GB ขึ้นไป")
    print("   - ประสิทธิภาพดีกว่า Qwen2")
    print()
    
    choice = input("เลือกโมเดล (1-3) [1]: ").strip() or "1"
    
    models = {
        "1": "Qwen/Qwen2-VL-2B-Instruct",
        "2": "Qwen/Qwen2-VL-7B-Instruct",
        "3": "Qwen/Qwen2.5-VL-2B-Instruct"
    }
    
    model_name = models.get(choice, models["1"])
    
    print()
    print(f"✅ เลือก: {model_name}")
    print()
    
    # 3. ดาวน์โหลดโมเดล
    model_path = download_model(model_name)
    
    if not model_path:
        print("❌ ดาวน์โหลดล้มเหลว")
        return
    
    print()
    
    # 4. ทดสอบโมเดล
    response = input("ต้องการทดสอบโหลดโมเดลไหม? (y/n) [y]: ").strip().lower() or "y"
    
    if response == 'y':
        print()
        test_model(model_path)
    
    # 5. แสดงขั้นตอนถัดไป
    print("=" * 80)
    print("✅ เสร็จสิ้น!")
    print("=" * 80)
    print()
    print("📝 ขั้นตอนถัดไป:")
    print()
    print("1. ดูรายการโมเดล:")
    print("   python list_models.py")
    print()
    print("2. เตรียม dataset:")
    print("   python create_sample_dataset.py --num_samples 50")
    print()
    print("3. Fine-tune โมเดล:")
    print("   python train_minimal.py --dataset ./datasets/sample_lao --epochs 3")
    print()
    print("4. ทดสอบโมเดล:")
    print("   python app.py")
    print()
    print("💡 เอกสาร:")
    print("   - README.md - คู่มือการใช้งาน")
    print("   - HOW_TO_FINETUNE.md - วิธี fine-tune")
    print("   - QUICK_START.md - เริ่มต้นอย่างรวดเร็ว")
    print()


if __name__ == "__main__":
    main()
