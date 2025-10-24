"""
Comprehensive Training Test
ทดสอบการ training อย่างละเอียดและครบถ้วน
"""

import time
import requests
import json
import subprocess
import psutil
from pathlib import Path
from datetime import datetime

def test_system_status():
    """ทดสอบสถานะระบบ"""
    
    print("🔍 SYSTEM STATUS TEST")
    print("=" * 60)
    
    # 1. Check Python processes
    print("1. Python Processes:")
    try:
        result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq python.exe'], 
                              capture_output=True, text=True)
        if 'python.exe' in result.stdout:
            lines = result.stdout.split('\n')
            for line in lines:
                if 'python.exe' in line:
                    parts = line.split()
                    if len(parts) >= 5:
                        pid = parts[1]
                        memory = parts[4]
                        print(f"   ✅ PID {pid}: {memory} memory")
        else:
            print("   ❌ No Python processes found")
    except Exception as e:
        print(f"   ❌ Error checking processes: {e}")
    
    # 2. Check system resources
    print(f"\n2. System Resources:")
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    print(f"   💻 CPU: {cpu_percent}%")
    print(f"   💾 Memory: {memory.percent}% ({memory.used/1024**3:.1f}GB/{memory.total/1024**3:.1f}GB)")
    
    # 3. Check GPU
    print(f"\n3. GPU Status:")
    try:
        import torch
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            print(f"   🎮 GPU: {gpu_name}")
            print(f"   ✅ CUDA Available")
        else:
            print(f"   ❌ CUDA Not Available")
    except:
        print(f"   ❌ PyTorch not available")

def test_gradio_connection():
    """ทดสอบการเชื่อมต่อ Gradio อย่างละเอียด"""
    
    print(f"\n🌐 GRADIO CONNECTION TEST")
    print("=" * 60)
    
    ports = [7860, 7861, 7862, 7863]
    working_ports = []
    
    for port in ports:
        try:
            url = f"http://127.0.0.1:{port}"
            print(f"Testing port {port}...", end=" ")
            
            response = requests.get(url, timeout=3)
            if response.status_code == 200:
                working_ports.append(port)
                print(f"✅ ACTIVE")
                
                # Test API endpoint
                try:
                    api_url = f"{url}/api/"
                    api_response = requests.get(api_url, timeout=3)
                    print(f"   API Status: {api_response.status_code}")
                except:
                    print(f"   API Status: Not accessible")
            else:
                print(f"❌ Status {response.status_code}")
        except requests.exceptions.ConnectRefused:
            print(f"❌ Connection refused")
        except requests.exceptions.Timeout:
            print(f"❌ Timeout")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    if working_ports:
        print(f"\n✅ Active Gradio servers: {working_ports}")
        return working_ports[0]
    else:
        print(f"\n❌ No active Gradio servers found")
        return None

def test_config_files():
    """ทดสอบไฟล์ config ทั้งหมด"""
    
    print(f"\n⚙️ CONFIG FILES TEST")
    print("=" * 60)
    
    configs = [
        ("optimized_training_config.json", "Optimized Config"),
        ("emergency_fast_config.json", "Emergency Config"),
        ("training_states/current_training.json", "Resume State")
    ]
    
    for file_path, name in configs:
        config_file = Path(file_path)
        print(f"Testing {name}...", end=" ")
        
        if not config_file.exists():
            print(f"❌ Not found")
            continue
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            print(f"✅ Valid JSON")
            
            # Show key settings
            if 'gradient_accumulation_steps' in config:
                gas = config['gradient_accumulation_steps']
                workers = config.get('dataloader_num_workers', 'N/A')
                compile_model = config.get('compile_model', 'N/A')
                print(f"   📊 GAS: {gas}, Workers: {workers}, Compile: {compile_model}")
            elif 'step' in config:
                step = config.get('step', 0)
                total = config.get('total_steps', 0)
                progress = config.get('progress_percent', 0)
                print(f"   📈 Step: {step}/{total} ({progress:.1f}%)")
                
        except Exception as e:
            print(f"❌ Error: {e}")

def test_training_readiness():
    """ทดสอบความพร้อมของการ training"""
    
    print(f"\n🚀 TRAINING READINESS TEST")
    print("=" * 60)
    
    checks = []
    
    # 1. Check resume state
    state_file = Path("training_states/current_training.json")
    if state_file.exists():
        try:
            with open(state_file, 'r', encoding='utf-8') as f:
                state = json.load(f)
            
            experiment = state.get('experiment_name', 'Unknown')
            step = state.get('step', 0)
            total = state.get('total_steps', 0)
            checkpoint = state.get('checkpoint_path', '')
            
            print(f"1. Resume State: ✅")
            print(f"   Experiment: {experiment}")
            print(f"   Progress: {step}/{total} steps")
            print(f"   Checkpoint: {Path(checkpoint).name if checkpoint else 'None'}")
            checks.append(True)
        except Exception as e:
            print(f"1. Resume State: ❌ {e}")
            checks.append(False)
    else:
        print(f"1. Resume State: ❌ Not found")
        checks.append(False)
    
    # 2. Check checkpoint exists
    if state_file.exists():
        try:
            with open(state_file, 'r', encoding='utf-8') as f:
                state = json.load(f)
            checkpoint_path = Path(state.get('checkpoint_path', ''))
            
            if checkpoint_path.exists():
                print(f"2. Checkpoint: ✅ Found")
                
                # Check trainer_state.json
                trainer_state = checkpoint_path / "trainer_state.json"
                if trainer_state.exists():
                    print(f"   trainer_state.json: ✅")
                else:
                    print(f"   trainer_state.json: ❌")
                checks.append(True)
            else:
                print(f"2. Checkpoint: ❌ Not found at {checkpoint_path}")
                checks.append(False)
        except:
            print(f"2. Checkpoint: ❌ Error checking")
            checks.append(False)
    else:
        print(f"2. Checkpoint: ❌ No resume state")
        checks.append(False)
    
    # 3. Check dataset
    dataset_path = Path("datasets/sample_lao")
    if dataset_path.exists():
        print(f"3. Dataset: ✅ Found at {dataset_path}")
        
        # Count files
        try:
            files = list(dataset_path.rglob("*.json"))
            print(f"   Files: {len(files)} JSON files")
        except:
            print(f"   Files: Unable to count")
        checks.append(True)
    else:
        print(f"3. Dataset: ❌ Not found at {dataset_path}")
        checks.append(False)
    
    # 4. Check optimized config
    config_file = Path("optimized_training_config.json")
    if config_file.exists():
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            
            gas = config.get('gradient_accumulation_steps', 0)
            workers = config.get('dataloader_num_workers', 0)
            fp16 = config.get('fp16', False)
            
            print(f"4. Config: ✅ Emergency settings")
            print(f"   GAS: {gas} (should be 1)")
            print(f"   Workers: {workers} (should be 4)")
            print(f"   FP16: {fp16}")
            
            if gas == 1 and workers == 4:
                print(f"   ✅ Emergency config active")
                checks.append(True)
            else:
                print(f"   ⚠️ Not emergency config")
                checks.append(False)
        except Exception as e:
            print(f"4. Config: ❌ {e}")
            checks.append(False)
    else:
        print(f"4. Config: ❌ Not found")
        checks.append(False)
    
    return all(checks)

def estimate_performance():
    """ประเมินประสิทธิภาพที่คาดหวัง"""
    
    print(f"\n📊 PERFORMANCE ESTIMATION")
    print("=" * 60)
    
    # Read current state
    state_file = Path("training_states/current_training.json")
    if not state_file.exists():
        print("❌ Cannot estimate - no resume state")
        return
    
    with open(state_file, 'r', encoding='utf-8') as f:
        state = json.load(f)
    
    current_step = state.get('step', 0)
    total_steps = state.get('total_steps', 0)
    remaining_steps = total_steps - current_step
    
    print(f"📈 Training Progress:")
    print(f"   Current: {current_step:,} steps")
    print(f"   Total: {total_steps:,} steps")
    print(f"   Remaining: {remaining_steps:,} steps")
    
    # Performance scenarios
    scenarios = [
        ("Previous Slow", 0.064, "❌"),
        ("Original Speed", 1.72, "⚠️"),
        ("Emergency Target", 2.0, "✅"),
        ("Best Case", 2.5, "🚀")
    ]
    
    print(f"\n⏱️ ETA Scenarios:")
    for name, speed, icon in scenarios:
        if speed > 0:
            eta_hours = remaining_steps / speed / 3600
            eta_minutes = (eta_hours % 1) * 60
            
            if eta_hours >= 24:
                time_str = f"{eta_hours/24:.1f} days"
            elif eta_hours >= 1:
                time_str = f"{int(eta_hours)}h {int(eta_minutes)}m"
            else:
                time_str = f"{int(eta_minutes)} minutes"
            
            print(f"   {icon} {name} ({speed:.2f} it/s): {time_str}")

def run_comprehensive_test():
    """รันการทดสอบครบถ้วน"""
    
    print("🧪 COMPREHENSIVE TRAINING TEST")
    print("=" * 80)
    print(f"⏰ Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # Run all tests
    test_system_status()
    active_port = test_gradio_connection()
    test_config_files()
    training_ready = test_training_readiness()
    estimate_performance()
    
    # Final summary
    print(f"\n" + "=" * 80)
    print(f"📋 COMPREHENSIVE TEST SUMMARY")
    print("=" * 80)
    
    if active_port:
        print(f"✅ Gradio Server: Active on port {active_port}")
    else:
        print(f"❌ Gradio Server: Not running")
    
    if training_ready:
        print(f"✅ Training Ready: All checks passed")
    else:
        print(f"❌ Training Ready: Some checks failed")
    
    # Action items
    print(f"\n🎯 ACTION ITEMS:")
    
    if active_port and training_ready:
        print(f"   1. ✅ Open browser: http://127.0.0.1:{active_port}")
        print(f"   2. ✅ Go to Training Tab")
        print(f"   3. ✅ Click 'Start Training'")
        print(f"   4. ✅ Monitor speed (should be 2.0+ it/s)")
        print(f"   5. ✅ Check ETA (should be 1-2 hours)")
        
        print(f"\n🚨 CRITICAL MONITORING:")
        print(f"   - Speed MUST be 2.0+ it/s (not 0.064!)")
        print(f"   - ETA MUST be 1-2 hours (not 37+ hours!)")
        print(f"   - If slow, emergency config failed!")
        
    else:
        if not active_port:
            print(f"   1. ❌ Start Gradio: python app_stable.py")
        if not training_ready:
            print(f"   2. ❌ Fix training setup issues")
    
    print(f"\n" + "=" * 80)
    status = "🎉 READY TO TRAIN" if (active_port and training_ready) else "⚠️ ISSUES FOUND"
    print(f"{status}")
    print("=" * 80)

def main():
    """Main test function"""
    
    run_comprehensive_test()
    
    input(f"\nกด Enter เพื่อปิด...")

if __name__ == "__main__":
    main()
