"""
Calculate Training ETA
คำนวณเวลาที่เหลือของการ training
"""

import json
from pathlib import Path
from datetime import datetime, timedelta

def calculate_training_eta():
    """คำนวณเวลาที่เหลือ"""
    
    print("⏰ Training ETA Calculator")
    print("=" * 40)
    
    # อ่านข้อมูล resume state
    state_file = Path("training_states/current_training.json")
    
    if not state_file.exists():
        print("❌ ไม่พบไฟล์ training state")
        return
    
    with open(state_file, 'r', encoding='utf-8') as f:
        state = json.load(f)
    
    # ข้อมูลพื้นฐาน
    current_step = state.get('step', 0)
    total_steps = state.get('total_steps', 0)
    experiment = state.get('experiment_name', 'Unknown')
    
    remaining_steps = total_steps - current_step
    progress_percent = (current_step / total_steps * 100) if total_steps > 0 else 0
    
    print(f"📊 Training Progress:")
    print(f"   Experiment: {experiment}")
    print(f"   Current Step: {current_step:,}")
    print(f"   Total Steps: {total_steps:,}")
    print(f"   Remaining: {remaining_steps:,} steps")
    print(f"   Progress: {progress_percent:.1f}%")
    
    # คำนวณ ETA ด้วยความเร็วต่างๆ
    print(f"\n⏱️ ETA Calculations:")
    
    speeds = [
        ("Original Speed", 1.72),
        ("Conservative Optimized", 3.0),
        ("Expected Optimized", 3.5),
        ("Best Case Optimized", 4.3)
    ]
    
    for name, speed in speeds:
        if speed > 0:
            eta_seconds = remaining_steps / speed
            eta_hours = eta_seconds / 3600
            eta_days = eta_hours / 24
            
            # สร้าง timedelta object
            eta_timedelta = timedelta(seconds=eta_seconds)
            
            print(f"   {name} ({speed:.1f} it/s):")
            if eta_days >= 1:
                print(f"     ⏰ {eta_days:.1f} days ({eta_hours:.1f} hours)")
            else:
                print(f"     ⏰ {eta_hours:.1f} hours")
            
            # คำนวณเวลาที่จะเสร็จ
            now = datetime.now()
            finish_time = now + eta_timedelta
            print(f"     🎯 Finish: {finish_time.strftime('%Y-%m-%d %H:%M')}")
            print()
    
    # เปรียบเทียบการประหยัดเวลา
    original_eta = remaining_steps / 1.72 / 3600
    optimized_eta = remaining_steps / 3.5 / 3600
    time_saved = original_eta - optimized_eta
    
    print(f"💰 Time Savings with Optimization:")
    print(f"   Original: {original_eta:.1f} hours")
    print(f"   Optimized: {optimized_eta:.1f} hours")
    print(f"   Saved: {time_saved:.1f} hours ({time_saved/24:.1f} days)")
    
    # แสดงความคืบหน้าแบบ visual
    progress_bar_length = 50
    filled_length = int(progress_bar_length * progress_percent / 100)
    bar = '█' * filled_length + '░' * (progress_bar_length - filled_length)
    
    print(f"\n📈 Progress Bar:")
    print(f"   [{bar}] {progress_percent:.1f}%")
    
    return {
        'current_step': current_step,
        'total_steps': total_steps,
        'remaining_steps': remaining_steps,
        'progress_percent': progress_percent,
        'eta_hours_optimized': optimized_eta
    }

def main():
    """Main function"""
    
    result = calculate_training_eta()
    
    if result:
        print(f"\n" + "=" * 40)
        print(f"🎯 Summary:")
        print(f"   Steps remaining: {result['remaining_steps']:,}")
        print(f"   Progress: {result['progress_percent']:.1f}%")
        print(f"   ETA (optimized): {result['eta_hours_optimized']:.1f} hours")
        print("=" * 40)
    
    input(f"\nกด Enter เพื่อปิด...")

if __name__ == "__main__":
    main()
