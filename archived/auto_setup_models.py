"""
🤖 Auto Setup Models
ค้นหาและย้ายโมเดลจาก HuggingFace cache อัตโนมัติ
"""

import os
import shutil
from pathlib import Path
import sys

def find_cached_models():
    """ค้นหาโมเดลใน HuggingFace cache"""
    
    print("=" * 80)
    print("🔍 ค้นหาโมเดลใน HuggingFace cache")
    print("=" * 80)
    print()
    
    # ตำแหน่ง cache
    username = os.getenv('USERNAME', 'banch')
    cache_dir = Path(f"C:/Users/{username}/.cache/huggingface/hub")
    
    if not cache_dir.exists():
        print(f"❌ ไม่พบ cache directory: {cache_dir}")
        return []
    
    print(f"📁 ค้นหาใน: {cache_dir}")
    print()
    
    # ค้นหาโมเดล Qwen
    qwen_dirs = list(cache_dir.glob("models--Qwen--Qwen2*VL*"))
    
    found_models = []
    
    for model_dir in qwen_dirs:
        print(f"✅ พบ: {model_dir.name}")
        
        # หา snapshot ล่าสุด
        snapshots_dir = model_dir / "snapshots"
        if snapshots_dir.exists():
            snapshots = [d for d in snapshots_dir.iterdir() if d.is_dir()]
            if snapshots:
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
                    display_name = model_dir.name.replace("models--", "").replace("--", "_")
                    
                    found_models.append({
                        'name': model_name,
                        'display_name': display_name,
                        'cache_path': latest_snapshot,
                        'files': file_count,
                        'size_gb': size_gb
                    })
                    
                    print(f"   📊 Files: {file_count}")
                    print(f"   💾 Size: {size_gb:.2f} GB")
                    print(f"   📁 Path: {latest_snapshot}")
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
        existing_files = list(target_path.rglob('*'))
        if existing_files and len([f for f in existing_files if f.is_file()]) > 0:
            print("✅ โมเดลมีอยู่แล้วที่ปลายทาง - ข้าม")
            print()
            return True
    
    # สร้างโฟลเดอร์
    target_path.mkdir(parents=True, exist_ok=True)
    
    print("📋 กำลังคัดลอกไฟล์...")
    print("   (อาจใช้เวลา 1-5 นาที)")
    print()
    
    try:
        # คัดลอกทั้งหมด
        for item in source_path.iterdir():
            src = item
            dst = target_path / item.name
            
            if item.is_file():
                shutil.copy2(src, dst)
            elif item.is_dir():
                shutil.copytree(src, dst, dirs_exist_ok=True)
        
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


def main():
    """Main function"""
    
    print()
    print("=" * 80)
    print("  🤖 Auto Setup Models - ค้นหาและย้ายโมเดลอัตโนมัติ")
    print("=" * 80)
    print()
    
    # 1. ค้นหาโมเดล
    found_models = find_cached_models()
    
    if not found_models:
        print("=" * 80)
        print("❌ ไม่พบโมเดลใน cache")
        print("=" * 80)
        print()
        print("💡 ดาวน์โหลดโมเดล:")
        print("   python download_and_setup_model.py")
        print()
        return
    
    print("=" * 80)
    print(f"✅ พบโมเดล {len(found_models)} โมเดล")
    print("=" * 80)
    print()
    
    # 2. กำหนดตำแหน่งปลายทาง
    target_base_dir = Path("./models/base_models")
    target_base_dir.mkdir(parents=True, exist_ok=True)
    
    # 3. คัดลอกโมเดลทั้งหมด
    success_count = 0
    
    for model in found_models:
        success = copy_model(model, target_base_dir)
        if success:
            success_count += 1
    
    # 4. สรุป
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
        print("3. ทดสอบ GPU:")
        print("   python test_gpu.py")
        print()
        print("4. Fine-tune:")
        print("   python train_minimal.py --dataset ./datasets/sample_lao --epochs 3")
        print()

if __name__ == "__main__":
    main()
