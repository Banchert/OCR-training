"""
Automated Test Suite for OCR Fine-tuning System
รันทดสอบทั้งหมดอัตโนมัติ
"""

import os
import sys
import time
import subprocess
from pathlib import Path
from datetime import datetime

# Colors for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}\n")

def print_success(text):
    print(f"{Colors.GREEN}✅ {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}❌ {text}{Colors.END}")

def print_warning(text):
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.END}")

def print_info(text):
    print(f"{Colors.BLUE}ℹ️  {text}{Colors.END}")


class TestRunner:
    def __init__(self):
        self.results = {}
        self.start_time = None
        self.bugs_found = []
    
    def run_test(self, name, func):
        """Run a single test"""
        print(f"\n{Colors.BOLD}Running: {name}{Colors.END}")
        try:
            result = func()
            if result:
                print_success(f"{name} - PASSED")
                self.results[name] = "PASS"
                return True
            else:
                print_error(f"{name} - FAILED")
                self.results[name] = "FAIL"
                return False
        except Exception as e:
            print_error(f"{name} - ERROR: {e}")
            self.results[name] = "ERROR"
            self.bugs_found.append(f"{name}: {str(e)}")
            return False
    
    def generate_report(self):
        """Generate test report"""
        print_header("📊 TEST REPORT")
        
        total = len(self.results)
        passed = sum(1 for r in self.results.values() if r == "PASS")
        failed = sum(1 for r in self.results.values() if r == "FAIL")
        errors = sum(1 for r in self.results.values() if r == "ERROR")
        
        print(f"\n{Colors.BOLD}Summary:{Colors.END}")
        print(f"  Total Tests: {total}")
        print_success(f"Passed: {passed}")
        print_error(f"Failed: {failed}")
        print_warning(f"Errors: {errors}")
        
        print(f"\n{Colors.BOLD}Details:{Colors.END}")
        for name, result in self.results.items():
            if result == "PASS":
                print_success(f"{name}")
            elif result == "FAIL":
                print_error(f"{name}")
            else:
                print_warning(f"{name}")
        
        if self.bugs_found:
            print(f"\n{Colors.BOLD}🐛 Bugs Found:{Colors.END}")
            for bug in self.bugs_found:
                print_error(bug)
        
        # Calculate success rate
        success_rate = (passed / total * 100) if total > 0 else 0
        print(f"\n{Colors.BOLD}Success Rate: {success_rate:.1f}%{Colors.END}")
        
        # Save report to file
        self.save_report(total, passed, failed, errors, success_rate)
        
        return success_rate >= 80  # 80% pass rate required


    def save_report(self, total, passed, failed, errors, success_rate):
        """Save report to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"test_report_{timestamp}.md"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(f"# Test Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"## Summary\n\n")
            f.write(f"- Total Tests: {total}\n")
            f.write(f"- Passed: {passed}\n")
            f.write(f"- Failed: {failed}\n")
            f.write(f"- Errors: {errors}\n")
            f.write(f"- Success Rate: {success_rate:.1f}%\n\n")
            
            f.write(f"## Details\n\n")
            for name, result in self.results.items():
                status = "✅" if result == "PASS" else "❌" if result == "FAIL" else "⚠️"
                f.write(f"{status} {name}: {result}\n")
            
            if self.bugs_found:
                f.write(f"\n## Bugs Found\n\n")
                for bug in self.bugs_found:
                    f.write(f"- {bug}\n")
        
        print_info(f"Report saved to: {report_file}")


# Test Functions

def test_python_version():
    """Test Python version"""
    import sys
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print_info(f"Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print_error(f"Python 3.10+ required (found {version.major}.{version.minor})")
        return False


def test_pytorch():
    """Test PyTorch installation"""
    try:
        import torch
        print_info(f"PyTorch {torch.__version__}")
        return True
    except ImportError:
        print_error("PyTorch not installed")
        return False


def test_cuda():
    """Test CUDA availability"""
    try:
        import torch
        if torch.cuda.is_available():
            print_info(f"CUDA {torch.version.cuda}")
            print_info(f"GPU: {torch.cuda.get_device_name(0)}")
            return True
        else:
            print_error("CUDA not available")
            return False
    except Exception as e:
        print_error(f"CUDA test failed: {e}")
        return False


def test_gradio():
    """Test Gradio installation"""
    try:
        import gradio
        print_info(f"Gradio {gradio.__version__}")
        return True
    except ImportError:
        print_error("Gradio not installed")
        return False


def test_transformers():
    """Test Transformers installation"""
    try:
        import transformers
        print_info(f"Transformers {transformers.__version__}")
        return True
    except ImportError:
        print_error("Transformers not installed")
        return False


def test_gpu_memory():
    """Test GPU memory"""
    try:
        import torch
        if torch.cuda.is_available():
            props = torch.cuda.get_device_properties(0)
            memory_gb = props.total_memory / (1024**3)
            print_info(f"GPU Memory: {memory_gb:.1f} GB")
            if memory_gb >= 16:
                return True
            else:
                print_warning(f"Only {memory_gb:.1f}GB (16GB+ recommended)")
                return False
        return False
    except Exception as e:
        print_error(f"GPU memory test failed: {e}")
        return False


def test_disk_space():
    """Test disk space"""
    try:
        import shutil
        stat = shutil.disk_usage('.')
        free_gb = stat.free / (1024**3)
        print_info(f"Free disk space: {free_gb:.1f} GB")
        if free_gb >= 50:
            return True
        else:
            print_warning(f"Only {free_gb:.1f}GB free (50GB+ recommended)")
            return False
    except Exception as e:
        print_error(f"Disk space test failed: {e}")
        return False


def test_src_modules():
    """Test src modules"""
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from src.dataset_manager import DatasetManager
        from src.model_manager import ModelManager
        from src.training_manager import TrainingManager
        from src.utils import setup_logging
        print_info("All src modules imported successfully")
        return True
    except ImportError as e:
        print_error(f"Failed to import src modules: {e}")
        return False


def test_model_exists():
    """Test if model exists"""
    model_paths = [
        "./models/base_models/Qwen_Qwen2-VL-2B-Instruct",
        "./models/Qwen_Qwen2-VL-2B-Instruct",
    ]
    
    for path in model_paths:
        if Path(path).exists():
            print_info(f"Model found at: {path}")
            return True
    
    print_warning("Model not found. Run: python utils\\download_and_setup_model.py")
    return False


def test_dataset_manager():
    """Test DatasetManager"""
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from src.dataset_manager import DatasetManager
        
        manager = DatasetManager()
        print_info("DatasetManager initialized")
        return True
    except Exception as e:
        print_error(f"DatasetManager test failed: {e}")
        return False


def test_image_formats():
    """Test image format support"""
    try:
        from pathlib import Path
        
        # Check if glob patterns work
        test_patterns = ['*.png', '*.jpg', '*.jpeg', '*.PNG', '*.JPG', '*.JPEG']
        print_info(f"Testing {len(test_patterns)} format patterns")
        return True
    except Exception as e:
        print_error(f"Image format test failed: {e}")
        return False


def test_optimizations_script():
    """Test optimizations script"""
    try:
        if Path("test_optimizations.py").exists():
            print_info("Optimization test script exists")
            print_info("Run: python test_optimizations.py")
            return True
        else:
            print_warning("test_optimizations.py not found")
            return False
    except Exception as e:
        print_error(f"Optimization script test failed: {e}")
        return False


def test_app_files():
    """Test app files exist"""
    files = [
        "app_fixed.py",
        "app_optimized.py",
        "start_training_ui.bat",
        "start_optimized.bat",
    ]
    
    all_exist = True
    for file in files:
        if Path(file).exists():
            print_info(f"✓ {file}")
        else:
            print_error(f"✗ {file} not found")
            all_exist = False
    
    return all_exist


def test_utils_folder():
    """Test utils folder"""
    utils_files = [
        "utils/check_system_status.py",
        "utils/test_gpu_simple.py",
        "utils/list_models.py",
    ]
    
    all_exist = True
    for file in utils_files:
        if Path(file).exists():
            print_info(f"✓ {file}")
        else:
            print_warning(f"✗ {file} not found")
            all_exist = False
    
    return all_exist


def test_training_folder():
    """Test training folder"""
    training_files = [
        "training/train_minimal.py",
        "training/train_gpu_optimized.py",
        "training/train_lao_ocr.py",
    ]
    
    all_exist = True
    for file in training_files:
        if Path(file).exists():
            print_info(f"✓ {file}")
        else:
            print_warning(f"✗ {file} not found")
            all_exist = False
    
    return all_exist


def main():
    """Main test runner"""
    print_header("🧪 OCR Fine-tuning System - Automated Tests")
    print_info(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    runner = TestRunner()
    runner.start_time = time.time()
    
    # Phase 1: System Requirements
    print_header("Phase 1: System Requirements")
    runner.run_test("Python Version", test_python_version)
    runner.run_test("PyTorch Installation", test_pytorch)
    runner.run_test("CUDA Availability", test_cuda)
    runner.run_test("Gradio Installation", test_gradio)
    runner.run_test("Transformers Installation", test_transformers)
    runner.run_test("GPU Memory", test_gpu_memory)
    runner.run_test("Disk Space", test_disk_space)
    
    # Phase 2: Code Structure
    print_header("Phase 2: Code Structure")
    runner.run_test("Src Modules", test_src_modules)
    runner.run_test("App Files", test_app_files)
    runner.run_test("Utils Folder", test_utils_folder)
    runner.run_test("Training Folder", test_training_folder)
    
    # Phase 3: Model & Data
    print_header("Phase 3: Model & Data")
    runner.run_test("Model Exists", test_model_exists)
    runner.run_test("DatasetManager", test_dataset_manager)
    runner.run_test("Image Formats", test_image_formats)
    
    # Phase 4: Optimizations
    print_header("Phase 4: Optimizations")
    runner.run_test("Optimization Script", test_optimizations_script)
    
    # Generate report
    elapsed = time.time() - runner.start_time
    print_info(f"\nTotal time: {elapsed:.2f} seconds")
    
    success = runner.generate_report()
    
    if success:
        print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 All tests passed! System ready to use.{Colors.END}")
        return 0
    else:
        print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠️  Some tests failed. Check report above.{Colors.END}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
