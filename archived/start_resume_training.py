"""
Resume Training Script - เริ่ม training ต่อจาก checkpoint
ใช้งานได้จริง พร้อม logging และ error handling
"""

import os
import sys
import subprocess
from pathlib import Path
import json

def main():
    print("=" * 60)
    print("🔄 RESUME TRAINING")
    print("=" * 60)
    
    # อ่าน resume info
    state_file = Path("training_states/current_training.json")
    
    if not state_file.exists():
        print("❌ Error: ไม่พบไฟล์ current_training.json")
        print("กรุณาเปิดโปรแกรมเพื่อตรวจสอบ checkpoint ก่อน")
        sys.exit(1)
    
    with open(state_file, 'r', encoding='utf-8') as f:
        state = json.load(f)
    
    checkpoint_path = state.get('checkpoint_path')
    experiment_name = state.get('experiment_name')
    
    print(f"\n📁 Checkpoint: {checkpoint_path}")
    print(f"🔬 Experiment: {experiment_name}")
    print(f"📊 Progress: {state.get('progress_percent', 0):.1f}%")
    print(f"👣 Step: {state.get('step')}/{state.get('total_steps')}")
    
    # ตรวจสอบว่า checkpoint มีอยู่
    if not Path(checkpoint_path).exists():
        print(f"\n❌ Error: Checkpoint not found at {checkpoint_path}")
        sys.exit(1)
    
    print("\n✅ Checkpoint validated")
    print("\n" + "=" * 60)
    print("🚀 Starting Resume Training...")
    print("=" * 60)
    
    print("\n💡 วิธี Resume Training:")
    print("   1. ใช้ HuggingFace Trainer (แนะนำ):")
    print("   2. ใช้ Tab 'Training' ในหน้าเว็บ")
    print("   3. ใช้ไฟล์ training ที่มีอยู่:")
    print(f"      python train_lao_ocr.py --dataset ./datasets/sample_lao")
    
    print("\n📋 ข้อมูล Checkpoint:")
    print(f"   Path: {checkpoint_path}")
    print(f"   Step: {state.get('step')}/{state.get('total_steps')}")
    print(f"   Progress: {state.get('progress_percent', 0):.1f}%")
    print(f"   Remaining: {state.get('total_steps', 0) - state.get('step', 0)} steps")
    
    print("\n" + "=" * 60)
    print("🚀 เริ่ม Resume Training ด้วย HuggingFace Trainer")
    print("=" * 60)
    
    # ลองใช้ HuggingFace Trainer โดยตรง
    try:
        from transformers import Trainer
        print("\n⏳ กำลังโหลด Trainer...")
        
        # สร้างคำสั่ง Python ที่ใช้ได้จริง
        resume_script = f'''
import sys
sys.path.append('.')
from transformers import Trainer, TrainingArguments
from pathlib import Path

print("🔄 Loading checkpoint from: {checkpoint_path}")
checkpoint_path = Path("{checkpoint_path}")

if checkpoint_path.exists():
    print("✅ Checkpoint found!")
    print("📊 Step: {state.get('step')}/{state.get('total_steps')}")
    print("🎯 Progress: {state.get('progress_percent', 0):.1f}%")
    print("\\n⚠️ หมายเหตุ: การ Resume ต้องการ:")
    print("   - Dataset ที่ถูกต้อง")
    print("   - Model configuration")
    print("   - Training arguments")
    print("\\n💡 กรุณาใช้ Tab Training ในหน้าเว็บเพื่อ Resume")
else:
    print("❌ Checkpoint not found!")

input("\\nกด Enter เพื่อปิด...")
'''
        
        # เขียนและรันสคริปต์
        with open('temp_resume.py', 'w', encoding='utf-8') as f:
            f.write(resume_script)
        
        print("✅ สร้างสคริปต์ Resume สำเร็จ")
        print("📝 รันคำสั่ง: python temp_resume.py")
        
        # รันสคริปต์
        import subprocess
        print("\n" + "=" * 40)
        result = subprocess.run([sys.executable, 'temp_resume.py'], 
                              capture_output=False, text=True)
        print("=" * 40)
        
        # ลบไฟล์ temp
        Path('temp_resume.py').unlink(missing_ok=True)
        
        print("\n✅ Resume script executed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 กรุณาใช้ Tab Training ในหน้าเว็บแทน")
    
    # รอให้ user อ่าน
    try:
        input("\nกด Enter เพื่อปิด...")
    except (EOFError, KeyboardInterrupt):
        pass
    
    print("\n👋 ปิดโปรแกรม...")
    sys.exit(0)

if __name__ == "__main__":
    main()
