"""System utilities for checking requirements and setup"""

import os
import sys
import torch
import logging
from pathlib import Path
from typing import Dict, Tuple

logger = logging.getLogger(__name__)


def check_system_requirements() -> Dict[str, Tuple[bool, str]]:
    """
    Check system requirements for OCR fine-tuning
    
    Returns:
        Dict with check results: {check_name: (passed, message)}
    """
    checks = {}
    
    # Check Python version
    python_version = sys.version_info
    if python_version >= (3, 10):
        checks['python'] = (True, f"Python {python_version.major}.{python_version.minor}.{python_version.micro}")
    else:
        checks['python'] = (False, f"Python {python_version.major}.{python_version.minor} (requires 3.10+)")
    
    # Check PyTorch
    try:
        torch_version = torch.__version__
        checks['pytorch'] = (True, f"PyTorch {torch_version}")
    except:
        checks['pytorch'] = (False, "PyTorch not installed")
    
    # Check CUDA
    if torch.cuda.is_available():
        cuda_version = torch.version.cuda
        gpu_name = torch.cuda.get_device_name(0)
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
        checks['cuda'] = (True, f"CUDA {cuda_version} - {gpu_name} ({gpu_memory:.1f}GB)")
    else:
        checks['cuda'] = (False, "CUDA not available")
    
    # Check disk space
    try:
        import shutil
        total, used, free = shutil.disk_usage("/")
        free_gb = free / (1024**3)
        if free_gb > 50:
            checks['disk'] = (True, f"{free_gb:.1f}GB free")
        else:
            checks['disk'] = (False, f"Only {free_gb:.1f}GB free (need 50GB+)")
    except:
        checks['disk'] = (False, "Cannot check disk space")
    
    # Check RAM
    try:
        import psutil
        ram = psutil.virtual_memory()
        ram_gb = ram.total / (1024**3)
        if ram_gb >= 16:
            checks['ram'] = (True, f"{ram_gb:.1f}GB RAM")
        else:
            checks['ram'] = (False, f"Only {ram_gb:.1f}GB RAM (need 16GB+)")
    except:
        checks['ram'] = (False, "Cannot check RAM")
    
    return checks


def create_directory_structure(base_dir: str = ".") -> None:
    """
    Create necessary directory structure
    
    Args:
        base_dir: Base directory path
    """
    base_path = Path(base_dir)
    
    directories = [
        "datasets",
        "models",
        "checkpoints",
        "outputs",
        "logs",
        "configs",
        "experiments"
    ]
    
    for dir_name in directories:
        dir_path = base_path / dir_name
        dir_path.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Created directory: {dir_path}")
    
    logger.info("Directory structure created")


def get_gpu_info() -> Dict[str, any]:
    """Get GPU information"""
    if not torch.cuda.is_available():
        return {
            'available': False,
            'message': 'CUDA not available'
        }
    
    return {
        'available': True,
        'device_count': torch.cuda.device_count(),
        'current_device': torch.cuda.current_device(),
        'device_name': torch.cuda.get_device_name(0),
        'memory_total': torch.cuda.get_device_properties(0).total_memory / 1024**3,
        'memory_allocated': torch.cuda.memory_allocated(0) / 1024**3,
        'memory_reserved': torch.cuda.memory_reserved(0) / 1024**3,
    }


def check_dependencies() -> Dict[str, bool]:
    """Check if required dependencies are installed"""
    dependencies = {}
    
    # Core dependencies
    try:
        import torch
        dependencies['torch'] = True
    except ImportError:
        dependencies['torch'] = False
    
    try:
        import transformers
        dependencies['transformers'] = True
    except ImportError:
        dependencies['transformers'] = False
    
    try:
        import peft
        dependencies['peft'] = True
    except ImportError:
        dependencies['peft'] = False
    
    try:
        import gradio
        dependencies['gradio'] = True
    except ImportError:
        dependencies['gradio'] = False
    
    try:
        import PIL
        dependencies['pillow'] = True
    except ImportError:
        dependencies['pillow'] = False
    
    try:
        import albumentations
        dependencies['albumentations'] = True
    except ImportError:
        dependencies['albumentations'] = False
    
    return dependencies
