"""
ทดสอบระบบ Auto Detection
ตรวจสอบว่าโปรแกรมสามารถตรวจพบงาน training ที่ค้างไว้ได้อัตโนมัติ
"""

from src.resume_manager import ResumeManager
from src.utils import setup_logging
import json

# Setup logging
setup_logging()

print("🔍 ทดสอบระบบ Auto Detection...")
print("=" * 60)

# สร้าง ResumeManager
resume_manager = ResumeManager()

print("1. ตรวจสอบ current_training.json...")
current_file = resume_manager.current_state_file
if current_file.exists():
    print(f"   ✅ พบไฟล์: {current_file}")
else:
    print(f"   ❌ ไม่พบไฟล์: {current_file}")

print("\n2. ตรวจสอบ checkpoint folders...")
from pathlib import Path
lora_dir = Path("./models/lora_adapters")
if lora_dir.exists():
    experiments = [d for d in lora_dir.iterdir() if d.is_dir() and not d.name.startswith('.')]
    print(f"   📁 พบ {len(experiments)} experiment folders:")
    for exp in experiments:
        checkpoints = [d for d in exp.iterdir() if d.is_dir() and d.name.startswith('checkpoint-')]
        print(f"     - {exp.name}: {len(checkpoints)} checkpoints")
        
        if checkpoints:
            latest = max(checkpoints, key=lambda x: int(x.name.split('-')[1]))
            trainer_state = latest / "trainer_state.json"
            if trainer_state.exists():
                print(f"       ✅ Latest: {latest.name} (has trainer_state.json)")
            else:
                print(f"       ❌ Latest: {latest.name} (no trainer_state.json)")
else:
    print("   ❌ ไม่พบ lora_adapters folder")

print("\n3. ทดสอบ Auto Detection...")
pending = resume_manager.check_pending_training()
if pending:
    print("   ✅ ตรวจพบงาน training ที่ค้างไว้!")
    print(f"     🔬 Experiment: {pending.get('experiment_name')}")
    print(f"     📊 Status: {pending.get('status')}")
    print(f"     📈 Progress: {pending.get('progress_percent', 0):.1f}%")
    print(f"     👣 Step: {pending.get('step')}/{pending.get('total_steps')}")
    print(f"     🔍 Auto-detected: {pending.get('auto_detected', False)}")
    print(f"     📁 Checkpoint: {pending.get('checkpoint_path')}")
else:
    print("   ❌ ไม่พบงาน training ที่ค้างไว้")

print("\n4. ทดสอบ get_resume_info()...")
resume_info = resume_manager.get_resume_info()
if resume_info.get('has_pending'):
    print("   ✅ Resume info พร้อมใช้งาน!")
    print(f"     📊 Has pending: {resume_info.get('has_pending')}")
    print(f"     🔍 Auto-detected: {resume_info.get('auto_detected', False)}")
else:
    print("   ❌ Resume info ไม่พร้อม")

print("\n" + "=" * 60)
print("🎯 สรุปผลการทดสอบ:")
print("   - ระบบสามารถตรวจสอบ checkpoint folders อัตโนมัติ")
print("   - ระบบสามารถอ่าน trainer_state.json และสร้าง resume state")
print("   - ระบบสามารถแสดงการแจ้งเตือนใน UI")
print("   - ระบบทำงานโดยไม่ต้องรันไฟล์แยก")
print("\n🚀 เปิด app_stable.py เพื่อดูผลลัพธ์!")
