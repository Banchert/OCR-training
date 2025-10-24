"""
Utility functions for the OCR Fine-tuning System
"""

import os
import sys
import shutil
import logging
import torch
from pathlib import Path
from typing import Dict, Tuple, Optional
import re


def check_system_requirements() -> Dict[str, Tuple[bool, str]]:
    """
    Check if system meets all requirements for running the application
    
    Returns:
        Dictionary with check results: {check_name: (passed, message)}
    """
    checks = {}
    
    # Check Python version
    checks['python_version'] = check_python_version()
    
    # Check CUDA availability
    checks['cuda_available'] = check_cuda()
    
    # Check GPU memory
    checks['gpu_memory'] = check_gpu_memory()
    
    # Check disk space
    checks['disk_space'] = check_disk_space()
    
    return checks


def check_python_version() -> Tuple[bool, str]:
    """Check if Python version is 3.10 or higher"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        return True, f"Python {version.major}.{version.minor}.{version.micro}"
    return False, f"Python 3.10+ required (found {version.major}.{version.minor}.{version.micro})"


def check_cuda() -> Tuple[bool, str]:
    """Check if CUDA is available"""
    if torch.cuda.is_available():
        cuda_version = torch.version.cuda
        device_name = torch.cuda.get_device_name(0)
        return True, f"CUDA {cuda_version} - {device_name}"
    return False, "CUDA not available. Please install NVIDIA drivers and CUDA toolkit."


def check_gpu_memory() -> Tuple[bool, str]:
    """Check if GPU has sufficient memory (16GB+)"""
    if torch.cuda.is_available():
        props = torch.cuda.get_device_properties(0)
        memory_gb = props.total_memory / (1024**3)
        if memory_gb >= 16:
            return True, f"{memory_gb:.1f}GB VRAM available"
        return False, f"Only {memory_gb:.1f}GB VRAM (16GB+ recommended)"
    return False, "No GPU detected"


def check_disk_space(path: str = '.', required_gb: float = 50) -> Tuple[bool, str]:
    """Check if sufficient disk space is available"""
    stat = shutil.disk_usage(path)
    free_gb = stat.free / (1024**3)
    if free_gb >= required_gb:
        return True, f"{free_gb:.1f}GB free"
    return False, f"Only {free_gb:.1f}GB free ({required_gb}GB+ required)"


def setup_logging(log_dir: str = 'logs', log_level: str = 'INFO') -> logging.Logger:
    """
    Setup logging configuration
    
    Args:
        log_dir: Directory to store log files
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logger instance
    """
    # Create logs directory
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    
    # Configure logging
    log_file = Path(log_dir) / 'app.log'
    
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logger = logging.getLogger('OCR')
    return logger


def sanitize_log_message(message: str) -> str:
    """
    Remove sensitive information from log messages
    
    Args:
        message: Original log message
    
    Returns:
        Sanitized message
    """
    # Remove API tokens and keys
    message = re.sub(
        r'(token|key|password|api_key|secret)[\s=:]+[^\s]+',
        r'\1=***',
        message,
        flags=re.IGNORECASE
    )
    
    # Remove file paths that might contain usernames
    message = re.sub(r'C:\\Users\\[^\\]+', r'C:\\Users\\***', message)
    message = re.sub(r'/home/[^/]+', r'/home/***', message)
    
    return message


def get_gpu_memory_info() -> Dict[str, float]:
    """
    Get current GPU memory usage
    
    Returns:
        Dictionary with memory information in GB
    """
    if not torch.cuda.is_available():
        return {'allocated': 0, 'reserved': 0, 'free': 0, 'total': 0}
    
    allocated = torch.cuda.memory_allocated() / (1024**3)
    reserved = torch.cuda.memory_reserved() / (1024**3)
    total = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    free = total - allocated
    
    return {
        'allocated_gb': round(allocated, 2),
        'reserved_gb': round(reserved, 2),
        'free_gb': round(free, 2),
        'total_gb': round(total, 2)
    }


def clear_gpu_memory():
    """Clear unused GPU memory"""
    import gc
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.synchronize()


def create_directory_structure():
    """Create all necessary directories for the application"""
    directories = [
        'models',
        'datasets',
        'experiments',
        'logs',
        'cache',
        'configs',
        'configs/presets'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        # Create .gitkeep to preserve empty directories
        gitkeep = Path(directory) / '.gitkeep'
        if not gitkeep.exists():
            gitkeep.touch()


def format_time(seconds: float) -> str:
    """
    Format seconds into human-readable time string
    
    Args:
        seconds: Time in seconds
    
    Returns:
        Formatted string (e.g., "2h 30m 15s")
    """
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours}h {minutes}m {secs}s"


def format_size(bytes_size: int) -> str:
    """
    Format bytes into human-readable size string
    
    Args:
        bytes_size: Size in bytes
    
    Returns:
        Formatted string (e.g., "1.5 GB")
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} PB"


if __name__ == "__main__":
    # Test system requirements
    print("Checking system requirements...")
    print("=" * 50)
    
    checks = check_system_requirements()
    all_passed = True
    
    for check_name, (passed, message) in checks.items():
        status = "✓" if passed else "✗"
        print(f"{status} {check_name}: {message}")
        if not passed:
            all_passed = False
    
    print("=" * 50)
    if all_passed:
        print("All checks passed! System is ready.")
    else:
        print("Some checks failed. Please fix the issues above.")
