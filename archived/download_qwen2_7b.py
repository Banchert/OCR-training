"""
ดาวน์โหลด Qwen2-VL-7B-Instruct สำหรับ Fine-tuning
ขนาด: ~14-15 GB
เวลา: ~30-60 นาที (ขึ้นอยู่กับความเร็วอินเทอร์เน็ต)
"""

import os
import torch
from huggingface_hub import snapshot_download
from transformers import AutoProcessor, Qwen2VLForConditionalGeneration
import time

def check_disk_space():
    """ตรวจสอบพื้นที่ว่างในดิสก์"""
    import shutil
    total, used, free = shutil.disk_usage(".")
    free_gb = free / (1024**3)
    print(f"💾 พื้นที่ว่าง: {free_gb:.2f} GB")
    
    if free_gb < 20:
        print("⚠️ คำเตือน: พื้นที่ว่างน้อยกว่า 20 GB")
        print("   แนะนำให้มีพื้นที่อย่างน้อย 20 GB สำหรับโมเดล 7B")
        response = input("ต้องการดาวน์โหลดต่อไหม? (y/n): ")
        if response.lower() != 'y':
            return False
    return True

def download_qwen2_7b():
    """ดาวน์โหลด Qwen2-VL-7B-Instruct"""
    
    print("=" * 60)
    print("🚀 ดาวน์โหลด Qwen2-VL-7B-Instruct")
    print("=" * 60)
    print()
    
    # ตรวจสอบพื้นที่
    if not check_disk_space():
        print("❌ ยกเลิกการดาวน์โหลด")
        return
    
    # ตรวจสอบ GPU
    if torch.cuda.is_available():
        gpu_name = torch.cuda.get_device_name(0)
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
        print(f"🎮 GPU: {gpu_name}")
        print(f"💾 GPU Memory: {gpu_memory:.2f} GB")
        
        if gpu_memory < 16:
            print("⚠️ คำเตือน: GPU memory น้อยกว่า 16 GB")
            print("   แนะนำให้ใช้ 4-bit quantization เมื่อ fine-tune")
    else:
        print("⚠️ ไม่พบ GPU - จะใช้ CPU (ช้ามาก)")
    
    print()
    
    # กำหนดโฟลเดอร์
    model_name = "Qwen/Qwen2-VL-7B-Instruct"
    save_dir = "./models/Qwen2-VL-7B-Instruct"
    
    print(f"📦 โมเดล: {model_name}")
    print(f"📁 บันทึกที่: {save_dir}")
    print(f"📊 ขนาดโมเดล: ~14-15 GB")
    print(f"⏱️ เวลาโดยประมาณ: 30-60 นาที")
    print()
    
    # ยืนยัน
    response = input("เริ่มดาวน์โหลดเลยไหม? (y/n): ")
    if response.lower() != 'y':
        print("❌ ยกเลิกการดาวน์โหลด")
        return
    
    print()
    print("=" * 60)
    print("⏳ กำลังดาวน์โหลด... (อาจใช้เวลานาน)")
    print("=" * 60)
    print()
    
    start_time = time.time()
    
    try:
        # วิธีที่ 1: ดาวน์โหลดทั้งหมดด้วย snapshot_download (แนะนำ)
        print("📥 กำลังดาวน์โหลดไฟล์โมเดล...")
        snapshot_download(
            repo_id=model_name,
            local_dir=save_dir,
            local_dir_use_symlinks=False,
            resume_download=True,  # ดาวน์โหลดต่อได้ถ้าขาด
            max_workers=4  # ดาวน์โหลดพร้อมกัน 4 ไฟล์
        )
        
        print("✅ ดาวน์โหลดไฟล์โมเดลสำเร็จ!")
        print()
        
        # ทดสอบโหลดโมเดล
        print("🔍 กำลังทดสอบโหลดโมเดล...")
        
        # โหลด processor
        processor = AutoProcessor.from_pretrained(save_dir)
        print("✅ โหลด processor สำเร็จ")
        
        # โหลดโมเดลแบบ 4-bit (ประหยัด memory)
        print("⏳ กำลังโหลดโมเดล (4-bit quantization)...")
        model = Qwen2VLForConditionalGeneration.from_pretrained(
            save_dir,
            torch_dtype=torch.float16,
            device_map="auto",
            load_in_4bit=True  # ใช้ 4-bit เพื่อประหยัด memory
        )
        print("✅ โหลดโมเดลสำเร็จ")
        
        # แสดงข้อมูลโมเดล
        print()
        print("=" * 60)
        print("📊 ข้อมูลโมเดล")
        print("=" * 60)
        
        # นับจำนวน parameters
        total_params = sum(p.numel() for p in model.parameters())
        trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
        
        print(f"📈 Total Parameters: {total_params:,}")
        print(f"🎯 Trainable Parameters: {trainable_params:,}")
        print(f"💾 Model Size: ~14-15 GB")
        print(f"🎮 Device: {model.device}")
        
        # แสดงเวลาที่ใช้
        elapsed_time = time.time() - start_time
        minutes = int(elapsed_time // 60)
        seconds = int(elapsed_time % 60)
        
        print()
        print("=" * 60)
        print(f"✅ ดาวน์โหลดและทดสอบสำเร็จ!")
        print(f"⏱️ เวลาที่ใช้: {minutes} นาที {seconds} วินาที")
        print("=" * 60)
        print()
        
        # คำแนะนำการใช้งาน
        print("📝 วิธีใช้งาน:")
        print()
        print("1. Fine-tune ด้วย LoRA (แนะนำ):")
        print("   python train_minimal.py --model ./models/Qwen2-VL-7B-Instruct --dataset ./datasets/your_dataset")
        print()
        print("2. ทดสอบโมเดล:")
        print("   python test_model.py --model ./models/Qwen2-VL-7B-Instruct")
        print()
        print("3. ใช้ใน UI:")
        print("   python app.py")
        print("   (เลือกโมเดล Qwen2-VL-7B-Instruct ใน Model Tab)")
        print()
        
        # คำเตือนเรื่อง memory
        print("⚠️ คำแนะนำ:")
        print("   - โมเดล 7B ต้องการ GPU memory อย่างน้อย 16 GB")
        print("   - ถ้า GPU memory น้อยกว่า 16 GB ให้ใช้ 4-bit quantization")
        print("   - สำหรับ fine-tuning แนะนำให้ใช้ LoRA (ประหยัด memory)")
        print()
        
    except KeyboardInterrupt:
        print()
        print("⚠️ ยกเลิกการดาวน์โหลด")
        print("💡 สามารถดาวน์โหลดต่อได้โดยรันสคริปต์อีกครั้ง")
        
    except Exception as e:
        print()
        print(f"❌ เกิดข้อผิดพลาด: {str(e)}")
        print()
        print("💡 วิธีแก้ไข:")
        print("1. ตรวจสอบการเชื่อมต่ออินเทอร์เน็ต")
        print("2. ตรวจสอบพื้นที่ว่างในดิสก์")
        print("3. ลองรันสคริปต์อีกครั้ง (จะดาวน์โหลดต่อจากที่ค้าง)")
        print()

if __name__ == "__main__":
    download_qwen2_7b()
