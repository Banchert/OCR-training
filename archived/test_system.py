"""
System Test Script
Run this to verify your system is ready for training
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.utils import check_system_requirements, format_size, get_gpu_memory_info

def main():
    print("=" * 70)
    print("OCR Fine-tuning - System Test")
    print("=" * 70)
    print()
    
    # Check system requirements
    print("Checking system requirements...")
    print("-" * 70)
    
    checks = check_system_requirements()
    all_passed = True
    
    for check_name, (passed, message) in checks.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        color = "\033[92m" if passed else "\033[91m"
        reset = "\033[0m"
        
        print(f"{color}{status}{reset} | {check_name:20s} | {message}")
        
        if not passed:
            all_passed = False
    
    print("-" * 70)
    print()
    
    # GPU Memory Info
    if checks['cuda_available'][0]:
        print("GPU Memory Information:")
        print("-" * 70)
        mem_info = get_gpu_memory_info()
        print(f"Total VRAM:     {mem_info['total_gb']:.2f} GB")
        print(f"Allocated:      {mem_info['allocated_gb']:.2f} GB")
        print(f"Free:           {mem_info['free_gb']:.2f} GB")
        print("-" * 70)
        print()
    
    # Summary
    print("=" * 70)
    if all_passed:
        print("✓ All checks passed! Your system is ready for training.")
        print()
        print("Next steps:")
        print("1. Copy .env.example to .env and add your Hugging Face token")
        print("2. Prepare your dataset (images + labels)")
        print("3. Run: python app.py")
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        print()
        print("Common fixes:")
        print("- Install Python 3.10+: https://www.python.org/downloads/")
        print("- Install NVIDIA drivers: https://www.nvidia.com/drivers")
        print("- Install CUDA toolkit: https://developer.nvidia.com/cuda-downloads")
        print("- Run setup.bat to install dependencies")
    print("=" * 70)
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
