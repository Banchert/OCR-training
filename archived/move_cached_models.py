"""
📦 Move Cached Models
ย้ายโมเดลจาก HuggingFace cache มาที่โฟลเดอร์ models/
"""

import os
import shutil
from pathlib import Path
import json

def find_cached_models():
    """ค้นหาโมเดลใน HuggingFace cache"""
    
    print("=" * 80)
    print("🔍 ค้นหาโมเดลใน HuggingFace cache")
    print("=" * 80)
    print()
    
    # ตำแหน่ง cache ที่เป็นไปได้
    possible_cache_dirs = [
        Path.home() / ".cache" / "huggingface" / "hub",
        Path("C:/Users") / os.getenv('USERNAME', 'banch') / ".cache" / "huggingface" / "hub",
        Path.home() / ".cache" / "huggingface",
    ]
    
    found_models = []
    
    for cache_dir in possible_cache_dirs:
        if not cache_dir.exists():
            continue
        
        print(f"📁 ตรวจสอบ: {cache_dir}")
        
        # ค้นหาโมเดล Qwen
        qwen_dirs = list(cache_dir.glob("models--Qwen--Qwen2*VL*"))
        
        for model_dir in qwen_dirs:
            print(f"   ✅ พบ: {model_dir.name}")
            
            # หา snapshot ล่าสุด
            snapshots_dir = model_dir / "snapshots"
            if snapshots_dir.exists():
                snapshots = [d for d in snapshots_dir.iterdir() if d.is_dir()]
                if snapshots:
                    # เรียงตามเวลา modified
                    latest_snapshot = max(snapshots, key=lambda x: x.stat().st_mtime)
                    
                    # ตรวจสอบว่ามีไฟล์โมเดล
                    config_file = latest_snapshot / "config.json"
                    if config_file.exists():
                        # นับไฟล์
                        files = list(latest_snapshot.rglob('*'))
                        file_count = len([f for f in files if f.is_file()])
                        total_size = sum(f.stat().st_size for f in files if f.is_file())
                        size_gb = total_size / (1024**3)
                        
                        # แปลงชื่อ
                        model_name = model_dir.name.replace("models--", "").replace("--", "/")
                        
                        found_models.append({
                            'name': model_name,
                            'display_name': model_dir.name.replace("models--", "").replace("--", "_"),
                            'cache_path': latest_snapshot,
                            'files': file_count,
                            'size_gb': size_gb
                        })
                        
                        print(f"      📊 Files: {file_count}")
                        print(f"      💾 Size: {size_gb:.2f} GB")
                        print(f"      📁 Path: {latest_snapshot}")
    
    print()
    
    if not found_models:
        print("❌ ไม่พบโมเดลใน cache")
        print()
        print("💡 โมเดลอาจอยู่ที่:")
        print("   - ยังไม่ได้ดาวน์โหลด")
        print("   - อยู่ในตำแหน่งอื่น")
        print()
        print("ดาวน์โหลดโมเดล:")
        print("   python download_and_setup_model.py")
        print()
    
    return found_models


def copy_model(model_info, target_base_dir):
    """คัดลอกโมเดลไปยังตำแหน่งใหม่"""
    
    source_path = model_info['cache_path']
    model_name = model_info['display_name']
    target_path = target_base_dir / model_name
    
    print("=" * 80)
    print(f"📦 คัดลอกโมเดล: {model_info['name']}")
    print("=" * 80)
    print()
    print(f"จาก: {source_path}")
    print(f"ไป:   {target_path}")
    print(f"ขนาด: {model_info['size_gb']:.2f} GB")
    print()
    
    # ตรวจสอบว่ามีอยู่แล้วหรือไม่
    if target_path.exists():
        # ตรวจสอบว่ามีไฟล์หรือเปล่า
        existing_files = list(target_path.rglob('*'))
        if existing_files:
            print("⚠️  โมเดลมีอยู่แล้วที่ปลายทาง")
            print(f"   Files: {len([f for f in existing_files if f.is_file()])}")
            print()
            
            response = input("ต้องการเขียนทับไหม? (y/n): ")
            if response.lower() != 'y':
                print("⏭️  ข้าม")
                return False
            
            # ลบโฟลเดอร์เก่า
            print("🗑️  ลบโฟลเดอร์เก่า...")
            shutil.rmtree(target_path)
    
    # สร้างโฟลเดอร์
    target_path.mkdir(parents=True, exist_ok=True)
    
    print("📋 กำลังคัดลอกไฟล์...")
    print("   (อาจใช้เวลา 1-5 นาที)")
    print()
    
    try:
        # คัดลอกทั้งหมด
        shutil.copytree(source_path, target_path, dirs_exist_ok=True)
        
        print("✅ คัดลอกสำเร็จ!")
        print()
        
        # ตรวจสอบไฟล์
        copied_files = list(target_path.rglob('*'))
        copied_count = len([f for f in copied_files if f.is_file()])
        
        print(f"📊 ตรวจสอบ:")
        print(f"   Files: {copied_count}")
        print(f"   Path: {target_path}")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        print()
        return False


def create_symlink(model_info, target_base_dir):
    """สร้าง symbolic link แทนการคัดลอก (ประหยัดพื้นที่)"""
    
    source_path = model_info['cache_path']
    model_name = model_info['display_name']
    target_path = target_base_dir / model_name
    
    print("=" * 80)
    print(f"🔗 สร้าง Symbolic Link: {model_info['name']}")
    print("=" * 80)
    print()
    print(f"จาก: {source_path}")
    print(f"ไป:   {target_path}")
    print()
    print("💡 ข้อดี: ไม่ใช้พื้นที่เพิ่ม")
    print("⚠️  ข้อเสีย: ถ้าลบ cache โมเดลจะหายด้วย")
    print()
    
    # ตรวจสอบว่ามีอยู่แล้วหรือไม่
    if target_path.exists():
        print("⚠️  ปลายทางมีอยู่แล้ว")
        response = input("ต้องการลบและสร้างใหม่ไหม? (y/n): ")
        if response.lower() != 'y':
            print("⏭️  ข้าม")
            return False
        
        # ลบ
        if target_path.is_symlink() or target_path.is_dir():
            if target_path.is_symlink():
                target_path.unlink()
            else:
                shutil.rmtree(target_path)
    
    try:
        # สร้าง parent directory
        target_path.parent.mkdir(parents=True, exist_ok=True)
        
        # สร้าง symlink (Windows ต้องใช้ admin หรือ Developer Mode)
        import os
        os.symlink(source_path, target_path, target_is_directory=True)
        
        print("✅ สร้าง symbolic link สำเร็จ!")
        print()
        return True
        
    except OSError as e:
        print(f"❌ ไม่สามารถสร้าง symbolic link: {e}")
        print()
        print("💡 ใน Windows ต้อง:")
        print("   1. เปิด Developer Mode, หรือ")
        print("   2. รันด้วย Administrator, หรือ")
        print("   3. ใช้วิธีคัดลอกแทน")
        print()
        return False


def main():
    """Main function"""
    
    print()
    print("=" * 80)
    print("  📦 Move Cached Models to Project")
    print("=" * 80)
    print()
    
    # 1. ค้นหาโมเดล
    found_models = find_cached_models()
    
    if not found_models:
        return
    
    print("=" * 80)
    print(f"✅ พบโมเดล {len(found_models)} โมเดล")
    print("=" * 80)
    print()
    
    for i, model in enumerate(found_models, 1):
        print(f"{i}. {model['name']}")
        print(f"   Size: {model['size_gb']:.2f} GB")
        print(f"   Files: {model['files']}")
        print()
    
    # 2. เลือกวิธีการ
    print("=" * 80)
    print("📋 เลือกวิธีการ")
    print("=" * 80)
    print()
    print("1. คัดลอก (Copy)")
    print("   - ใช้พื้นที่เพิ่ม")
    print("   - ปลอดภัย (ไม่ขึ้นกับ cache)")
    print()
    print("2. Symbolic Link")
    print("   - ไม่ใช้พื้นที่เพิ่ม")
    print("   - ต้องการ Developer Mode หรือ Admin")
    print("   - ถ้าลบ cache โมเดลจะหาย")
    print()
    
    method = input("เลือกวิธีการ (1-2) [1]: ").strip() or "1"
    print()
    
    # 3. กำหนดตำแหน่งปลายทาง
    target_base_dir = Path("./models/base_models")
    target_base_dir.mkdir(parents=True, exist_ok=True)
    
    # 4. ดำเนินการ
    success_count = 0
    
    for model in found_models:
        if method == "2":
            success = create_symlink(model, target_base_dir)
        else:
            success = copy_model(model, target_base_dir)
        
        if success:
            success_count += 1
    
    # 5. สรุป
    print()
    print("=" * 80)
    print("✅ เสร็จสิ้น!")
    print("=" * 80)
    print()
    print(f"ย้ายสำเร็จ: {success_count}/{len(found_models)} โมเดล")
    print()
    
    if success_count > 0:
        print("📝 ขั้นตอนถัดไป:")
        print()
        print("1. ดูรายการโมเดล:")
        print("   python list_models.py")
        print()
        print("2. ตรวจสอบสถานะ:")
        print("   python check_system_status.py")
        print()
        print("3. เตรียม dataset:")
        print("   python create_sample_dataset.py --num_samples 100")
        print()
        print("4. Fine-tune:")
        print("   python train_minimal.py --dataset ./datasets/sample_lao --epochs 3")
        print()

if __name__ == "__main__":
    main()
