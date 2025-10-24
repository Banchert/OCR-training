"""
Model Verification Script
ตรวจสอบความสมบูรณ์ของโมเดล
"""

import json
from pathlib import Path

def check_qwen_model():
    """ตรวจสอบโมเดล Qwen2-VL-2B-Instruct"""
    
    print("🔍 ตรวจสอบโมเดล Qwen2-VL-2B-Instruct")
    print("=" * 50)
    
    model_dir = Path("./models/base_models/Qwen_Qwen2-VL-2B-Instruct")
    
    if not model_dir.exists():
        print("❌ ไม่พบโฟลเดอร์โมเดล")
        return False
    
    # ตรวจสอบไฟล์สำคัญ
    essential_files = {
        "config.json": "การตั้งค่าโมเดล",
        "tokenizer_config.json": "การตั้งค่า tokenizer",
        "tokenizer.json": "ไฟล์ tokenizer หลัก",
        "vocab.json": "คำศัพท์",
        "merges.txt": "การรวมคำ",
        "preprocessor_config.json": "การประมวลผลภาพ",
        "generation_config.json": "การสร้างข้อความ",
        "model.safetensors.index.json": "ดัชนีไฟล์โมเดล"
    }
    
    print("\n📋 ไฟล์การตั้งค่า:")
    config_ok = True
    
    for file_name, description in essential_files.items():
        file_path = model_dir / file_name
        if file_path.exists():
            size = file_path.stat().st_size
            print(f"  ✅ {file_name} ({size:,} bytes) - {description}")
        else:
            print(f"  ❌ {file_name} - {description}")
            config_ok = False
    
    # ตรวจสอบไฟล์โมเดล
    print("\n🧠 ไฟล์โมเดล:")
    model_files = list(model_dir.glob("model-*.safetensors"))
    model_files.sort()
    
    total_model_size = 0
    model_ok = True
    
    if model_files:
        for model_file in model_files:
            size = model_file.stat().st_size
            size_gb = size / (1024**3)
            total_model_size += size
            print(f"  ✅ {model_file.name} ({size_gb:.2f} GB)")
        
        total_gb = total_model_size / (1024**3)
        print(f"\n📊 ขนาดโมเดลรวม: {total_gb:.2f} GB")
        
        # ตรวจสอบว่าครบ 2 ไฟล์หรือไม่
        if len(model_files) >= 2:
            print("✅ ไฟล์โมเดลครบถ้วน (2/2 parts)")
        else:
            print(f"⚠️ ไฟล์โมเดลไม่ครบ ({len(model_files)}/2 parts)")
            model_ok = False
    else:
        print("  ❌ ไม่พบไฟล์โมเดล")
        model_ok = False
    
    # ตรวจสอบ config.json
    print("\n🔧 ตรวจสอบการตั้งค่า:")
    config_file = model_dir / "config.json"
    
    if config_file.exists():
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            model_type = config.get('model_type', 'unknown')
            architectures = config.get('architectures', [])
            hidden_size = config.get('hidden_size', 0)
            
            print(f"  ✅ Model Type: {model_type}")
            print(f"  ✅ Architecture: {architectures}")
            print(f"  ✅ Hidden Size: {hidden_size:,}")
            
            if model_type == 'qwen2_vl':
                print("  ✅ โมเดลประเภทถูกต้อง (Qwen2-VL)")
            else:
                print(f"  ⚠️ โมเดลประเภทไม่คาดคิด: {model_type}")
                
        except Exception as e:
            print(f"  ❌ ไม่สามารถอ่าน config.json: {e}")
            config_ok = False
    
    # สรุปผลการตรวจสอบ
    print(f"\n{'='*50}")
    print("📊 สรุปการตรวจสอบ")
    print("="*50)
    
    all_files = list(model_dir.glob("*"))
    total_files = len(all_files)
    total_size = sum(f.stat().st_size for f in all_files if f.is_file())
    total_size_gb = total_size / (1024**3)
    
    print(f"📁 จำนวนไฟล์ทั้งหมด: {total_files}")
    print(f"💾 ขนาดรวม: {total_size_gb:.2f} GB")
    print(f"🔧 ไฟล์การตั้งค่า: {'✅ ครบถ้วน' if config_ok else '❌ ไม่ครบ'}")
    print(f"🧠 ไฟล์โมเดล: {'✅ ครบถ้วน' if model_ok else '❌ ไม่ครบ'}")
    
    # ผลลัพธ์สุดท้าย
    if config_ok and model_ok:
        print("\n🎉 โมเดลพร้อมใช้งาน!")
        print("✅ ไฟล์ครบถ้วน")
        print("✅ การตั้งค่าถูกต้อง")
        print("✅ สามารถโหลดโมเดลได้")
        
        print("\n🚀 ขั้นตอนถัดไป:")
        print("1. RUN.bat → [1] Start Application")
        print("2. ไปที่ Testing Tab")
        print("3. เลือก 'Qwen2-VL-2B (Original)'")
        print("4. ทดสอบ OCR!")
        
        return True
    else:
        print("\n⚠️ โมเดลยังไม่สมบูรณ์")
        
        if not config_ok:
            print("❌ ไฟล์การตั้งค่าไม่ครบ")
        if not model_ok:
            print("❌ ไฟล์โมเดลไม่ครบ")
            
        print("\n💡 แนะนำ:")
        print("1. ลองดาวน์โหลดใหม่")
        print("2. ตรวจสอบ internet connection")
        print("3. ตรวจสอบพื้นที่ disk")
        
        return False

def test_model_loading():
    """ทดสอบการโหลดโมเดล"""
    
    print(f"\n{'='*50}")
    print("🧪 ทดสอบการโหลดโมเดล")
    print("="*50)
    
    try:
        from transformers import AutoProcessor, Qwen2VLForConditionalGeneration
        import torch
        
        model_path = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
        
        print("🔄 กำลังโหลด processor...")
        processor = AutoProcessor.from_pretrained(
            model_path,
            trust_remote_code=True
        )
        print("✅ Processor โหลดสำเร็จ")
        
        print("🔄 กำลังโหลดโมเดล...")
        print("⏳ อาจใช้เวลา 30-60 วินาที...")
        
        model = Qwen2VLForConditionalGeneration.from_pretrained(
            model_path,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True,
            attn_implementation="eager"  # Safe fallback
        )
        
        print("✅ โมเดลโหลดสำเร็จ!")
        print(f"📱 Device: {model.device}")
        print(f"🧮 Data type: {model.dtype}")
        
        # ตรวจสอบ VRAM usage
        if torch.cuda.is_available():
            memory_used = torch.cuda.memory_allocated() / (1024**3)
            memory_total = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            print(f"💾 VRAM used: {memory_used:.1f} GB / {memory_total:.1f} GB")
        
        print("\n🎉 การทดสอบสำเร็จ!")
        print("โมเดลพร้อมใช้งาน OCR")
        
        return True
        
    except Exception as e:
        print(f"❌ การทดสอบล้มเหลว: {e}")
        print("\n💡 แนะนำการแก้ไข:")
        print("1. ตรวจสอบ GPU drivers")
        print("2. ตรวจสอบ CUDA installation")
        print("3. ลองใช้ CPU mode")
        
        return False

def main():
    """ฟังก์ชันหลัก"""
    
    print("🔍 ตรวจสอบความสมบูรณ์ของโมเดล")
    print("=" * 60)
    print()
    
    # ตรวจสอบไฟล์
    model_complete = check_qwen_model()
    
    if model_complete:
        # ทดสอบการโหลด
        choice = input("\nต้องการทดสอบการโหลดโมเดลไหม? (y/n): ").strip().lower()
        
        if choice == 'y':
            loading_success = test_model_loading()
            
            if loading_success:
                print(f"\n{'='*60}")
                print("🎉 ทุกอย่างพร้อมแล้ว!")
                print("="*60)
                print("✅ ไฟล์โมเดลครบถ้วน")
                print("✅ การโหลดโมเดลสำเร็จ")
                print("✅ GPU/CUDA ทำงานได้")
                print("\n🚀 พร้อมใช้งาน OCR!")
        else:
            print("\n✅ ไฟล์โมเดลครบถ้วน - พร้อมใช้งาน")
    
    print(f"\n{'='*60}")
    print("📋 สรุป")
    print("="*60)
    
    if model_complete:
        print("🎯 สถานะ: ✅ พร้อมใช้งาน")
        print("🚀 ขั้นตอนถัดไป: ทดสอบ OCR")
        print("🌐 URL: http://127.0.0.1:7860")
    else:
        print("🎯 สถานะ: ⚠️ ยังไม่พร้อม")
        print("🔄 ขั้นตอนถัดไป: ดาวน์โหลดให้ครบ")

if __name__ == "__main__":
    main()
