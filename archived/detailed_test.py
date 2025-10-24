"""
Detailed Training Test
ทดสอบการ training อย่างละเอียดทุกขั้นตอน
"""

import time
import requests
import json
import subprocess
import psutil
from pathlib import Path
from datetime import datetime, timedelta

def test_1_system_processes():
    """ทดสอบ 1: System Processes"""
    
    print("🔍 TEST 1: SYSTEM PROCESSES")
    print("=" * 60)
    
    try:
        result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq python.exe'], 
                              capture_output=True, text=True)
        
        if 'python.exe' in result.stdout:
            lines = result.stdout.split('\n')
            python_processes = []
            
            for line in lines:
                if 'python.exe' in line:
                    parts = line.split()
                    if len(parts) >= 5:
                        pid = parts[1]
                        memory = parts[4]
                        python_processes.append((pid, memory))
            
            print(f"✅ Found {len(python_processes)} Python process(es):")
            for pid, memory in python_processes:
                print(f"   PID {pid}: {memory} memory")
            
            return len(python_processes) > 0
        else:
            print("❌ No Python processes found")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_2_gradio_ports():
    """ทดสอบ 2: Gradio Port Connectivity"""
    
    print(f"\n🌐 TEST 2: GRADIO PORT CONNECTIVITY")
    print("=" * 60)
    
    ports_to_test = [7860, 7861, 7862]
    active_ports = []
    
    for port in ports_to_test:
        print(f"Testing port {port}...", end=" ")
        
        try:
            response = requests.get(f"http://127.0.0.1:{port}", timeout=5)
            if response.status_code == 200:
                active_ports.append(port)
                print(f"✅ ACTIVE (Status: {response.status_code})")
                
                # Test if it's actually Gradio
                if 'gradio' in response.text.lower() or 'interface' in response.text.lower():
                    print(f"   📱 Confirmed Gradio interface")
                else:
                    print(f"   ⚠️ Not Gradio interface")
                    
            else:
                print(f"❌ Status: {response.status_code}")
        except requests.exceptions.ConnectionError:
            print(f"❌ Connection refused")
        except requests.exceptions.Timeout:
            print(f"❌ Timeout (>5s)")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    if active_ports:
        print(f"\n✅ Active ports: {active_ports}")
        return active_ports[0]
    else:
        print(f"\n❌ No active Gradio ports")
        return None

def test_3_config_validation():
    """ทดสอบ 3: Configuration Validation"""
    
    print(f"\n⚙️ TEST 3: CONFIGURATION VALIDATION")
    print("=" * 60)
    
    config_file = Path("optimized_training_config.json")
    
    if not config_file.exists():
        print("❌ Config file not found")
        return False
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        print("✅ Config file loaded successfully")
        
        # Validate key settings
        critical_settings = {
            'num_epochs': 1,
            'gradient_accumulation_steps': 8,
            'dataloader_num_workers': 6,
            'learning_rate': 2e-5,
            'fp16': True,
            'compile_model': False
        }
        
        print(f"\n📊 Critical Settings Validation:")
        all_correct = True
        
        for key, expected in critical_settings.items():
            actual = config.get(key, 'MISSING')
            if actual == expected:
                print(f"   ✅ {key}: {actual}")
            else:
                print(f"   ❌ {key}: {actual} (expected: {expected})")
                all_correct = False
        
        # Calculate expected steps
        dataset_size = 91750
        batch_size = config.get('batch_size', 1)
        gas = config.get('gradient_accumulation_steps', 1)
        epochs = config.get('num_epochs', 1)
        
        effective_batch = batch_size * gas
        steps_per_epoch = dataset_size // effective_batch
        total_steps = steps_per_epoch * epochs
        
        print(f"\n📈 Expected Training Calculation:")
        print(f"   Dataset Size: {dataset_size:,}")
        print(f"   Batch Size: {batch_size}")
        print(f"   Gradient Accumulation: {gas}")
        print(f"   Effective Batch: {effective_batch}")
        print(f"   Steps per Epoch: {steps_per_epoch:,}")
        print(f"   Epochs: {epochs}")
        print(f"   Total Expected Steps: {total_steps:,}")
        
        # ETA calculation
        expected_speed = 1.75  # it/s
        eta_seconds = total_steps / expected_speed
        eta_hours = eta_seconds / 3600
        
        print(f"\n⏰ ETA Calculation:")
        print(f"   Expected Speed: {expected_speed} it/s")
        print(f"   ETA: {eta_hours:.1f} hours")
        
        finish_time = datetime.now() + timedelta(seconds=eta_seconds)
        print(f"   Finish Time: {finish_time.strftime('%H:%M')} tonight")
        
        return all_correct and total_steps < 15000  # Should be around 11,469
        
    except Exception as e:
        print(f"❌ Config validation error: {e}")
        return False

def test_4_resume_state():
    """ทดสอบ 4: Resume State Validation"""
    
    print(f"\n🔄 TEST 4: RESUME STATE VALIDATION")
    print("=" * 60)
    
    state_file = Path("training_states/current_training.json")
    
    if not state_file.exists():
        print("❌ Resume state file not found")
        return False
    
    try:
        with open(state_file, 'r', encoding='utf-8') as f:
            state = json.load(f)
        
        print("✅ Resume state loaded successfully")
        
        # Validate resume data
        experiment = state.get('experiment_name', 'Unknown')
        current_step = state.get('step', 0)
        total_steps = state.get('total_steps', 0)
        checkpoint_path = state.get('checkpoint_path', '')
        progress = state.get('progress_percent', 0)
        
        print(f"\n📊 Resume State Details:")
        print(f"   Experiment: {experiment}")
        print(f"   Current Step: {current_step:,}")
        print(f"   Total Steps: {total_steps:,}")
        print(f"   Progress: {progress:.1f}%")
        print(f"   Checkpoint: {Path(checkpoint_path).name if checkpoint_path else 'None'}")
        
        # Check checkpoint exists
        checkpoint_dir = Path(checkpoint_path) if checkpoint_path else None
        if checkpoint_dir and checkpoint_dir.exists():
            print(f"   ✅ Checkpoint directory exists")
            
            # Check trainer_state.json
            trainer_state = checkpoint_dir / "trainer_state.json"
            if trainer_state.exists():
                print(f"   ✅ trainer_state.json found")
                
                # Read trainer state
                with open(trainer_state, 'r') as f:
                    trainer_data = json.load(f)
                
                global_step = trainer_data.get('global_step', 0)
                max_steps = trainer_data.get('max_steps', 0)
                
                print(f"   📈 Trainer State: {global_step}/{max_steps} steps")
                
                return True
            else:
                print(f"   ❌ trainer_state.json missing")
                return False
        else:
            print(f"   ❌ Checkpoint directory not found")
            return False
            
    except Exception as e:
        print(f"❌ Resume state validation error: {e}")
        return False

def test_5_dataset_availability():
    """ทดสอบ 5: Dataset Availability"""
    
    print(f"\n📁 TEST 5: DATASET AVAILABILITY")
    print("=" * 60)
    
    dataset_path = Path("datasets/sample_lao")
    
    if not dataset_path.exists():
        print(f"❌ Dataset directory not found: {dataset_path}")
        return False
    
    print(f"✅ Dataset directory found: {dataset_path}")
    
    try:
        # Count JSON files
        json_files = list(dataset_path.rglob("*.json"))
        image_files = list(dataset_path.rglob("*.jpg")) + list(dataset_path.rglob("*.png"))
        
        print(f"📊 Dataset Contents:")
        print(f"   JSON files: {len(json_files):,}")
        print(f"   Image files: {len(image_files):,}")
        
        if len(json_files) > 0:
            print(f"   ✅ Dataset has content")
            return True
        else:
            print(f"   ❌ Dataset is empty")
            return False
            
    except Exception as e:
        print(f"❌ Dataset check error: {e}")
        return False

def test_6_system_resources():
    """ทดสอบ 6: System Resources"""
    
    print(f"\n💻 TEST 6: SYSTEM RESOURCES")
    print("=" * 60)
    
    # CPU Test
    cpu_percent = psutil.cpu_percent(interval=1)
    cpu_count = psutil.cpu_count()
    
    print(f"💻 CPU Status:")
    print(f"   Cores: {cpu_count}")
    print(f"   Usage: {cpu_percent}%")
    
    # Memory Test
    memory = psutil.virtual_memory()
    memory_gb = memory.total / 1024**3
    memory_used_gb = memory.used / 1024**3
    
    print(f"💾 Memory Status:")
    print(f"   Total: {memory_gb:.1f} GB")
    print(f"   Used: {memory_used_gb:.1f} GB ({memory.percent}%)")
    print(f"   Available: {(memory_gb - memory_used_gb):.1f} GB")
    
    # GPU Test
    try:
        import torch
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
            
            print(f"🎮 GPU Status:")
            print(f"   Name: {gpu_name}")
            print(f"   Memory: {gpu_memory:.1f} GB")
            print(f"   CUDA: ✅ Available")
            
            return True
        else:
            print(f"🎮 GPU Status: ❌ CUDA not available")
            return False
    except Exception as e:
        print(f"🎮 GPU Status: ❌ Error: {e}")
        return False

def run_detailed_test():
    """รันการทดสอบละเอียดทั้งหมด"""
    
    print("🧪 DETAILED TRAINING TEST SUITE")
    print("=" * 80)
    print(f"⏰ Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # Run all tests
    test_results = []
    
    test_results.append(("System Processes", test_1_system_processes()))
    active_port = test_2_gradio_ports()
    test_results.append(("Gradio Connectivity", active_port is not None))
    test_results.append(("Config Validation", test_3_config_validation()))
    test_results.append(("Resume State", test_4_resume_state()))
    test_results.append(("Dataset Availability", test_5_dataset_availability()))
    test_results.append(("System Resources", test_6_system_resources()))
    
    # Summary
    print(f"\n" + "=" * 80)
    print(f"📋 DETAILED TEST RESULTS")
    print("=" * 80)
    
    passed_tests = 0
    total_tests = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {status} {test_name}")
        if result:
            passed_tests += 1
    
    print(f"\n📊 Test Summary: {passed_tests}/{total_tests} tests passed")
    
    # Final assessment
    if passed_tests == total_tests:
        print(f"\n🎉 ALL TESTS PASSED - READY TO TRAIN!")
        
        if active_port:
            print(f"\n🚀 TRAINING INSTRUCTIONS:")
            print(f"   1. Open: http://127.0.0.1:{active_port}")
            print(f"   2. Go to Training Tab")
            print(f"   3. Click 'Start Training'")
            print(f"   4. Monitor: Should be ~11,469 steps (not 275,250!)")
            print(f"   5. Speed: Should be 1.75+ it/s")
            print(f"   6. ETA: Should be ~1.8 hours")
            
            print(f"\n⚠️ CRITICAL MONITORING:")
            print(f"   - Total Steps MUST be ~11,469")
            print(f"   - Speed MUST be 1.75+ it/s")
            print(f"   - ETA MUST be 1-2 hours")
            print(f"   - If wrong, config failed!")
    else:
        print(f"\n❌ {total_tests - passed_tests} TESTS FAILED - ISSUES FOUND")
        print(f"   Please fix failed tests before training")
    
    print(f"\n" + "=" * 80)

def main():
    """Main function"""
    
    run_detailed_test()
    
    input(f"\nกด Enter เพื่อปิด...")

if __name__ == "__main__":
    main()
