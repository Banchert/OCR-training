"""
🚀 GPU-Optimized Training Script
Fine-tune โมเดล OCR ด้วย GPU optimization แบบเต็มรูปแบบ
"""

import os
import sys
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from pathlib import Path
import argparse
from tqdm import tqdm
import time
from datetime import datetime
import json

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.utils import setup_logging
from src.dataset_manager import DatasetManager
from src.model_manager import ModelManager

logger = setup_logging()

class GPUOptimizer:
    """GPU Optimization Manager"""
    
    def __init__(self, enable_cudnn_benchmark=True, enable_amp=True):
        """
        Initialize GPU Optimizer
        
        Args:
            enable_cudnn_benchmark: เปิด cuDNN benchmark
            enable_amp: เปิด Automatic Mixed Precision
        """
        self.device = self._setup_device()
        self.enable_amp = enable_amp and torch.cuda.is_available()
        
        # Enable cuDNN optimizations
        if enable_cudnn_benchmark and torch.cuda.is_available():
            torch.backends.cudnn.benchmark = True
            torch.backends.cudnn.enabled = True
            logger.info("✅ cuDNN benchmark enabled")
        
        # Setup AMP
        if self.enable_amp:
            self.scaler = torch.cuda.amp.GradScaler()
            logger.info("✅ Automatic Mixed Precision enabled")
        else:
            self.scaler = None
        
        self._log_gpu_info()
    
    def _setup_device(self):
        """ตั้งค่า device"""
        if torch.cuda.is_available():
            device = torch.device("cuda")
            logger.info(f"✅ Using GPU: {torch.cuda.get_device_name(0)}")
            logger.info(f"   CUDA Version: {torch.version.cuda}")
            logger.info(f"   GPU Count: {torch.cuda.device_count()}")
            return device
        else:
            logger.warning("⚠️  CUDA not available, using CPU")
            return torch.device("cpu")
    
    def _log_gpu_info(self):
        """แสดงข้อมูล GPU"""
        if torch.cuda.is_available():
            for i in range(torch.cuda.device_count()):
                props = torch.cuda.get_device_properties(i)
                total_memory = props.total_memory / (1024**3)
                logger.info(f"   GPU {i}: {total_memory:.1f} GB VRAM")
    
    def wrap_model(self, model, use_multi_gpu=True, parallel_mode="data_parallel"):
        """
        Wrap model สำหรับ multi-GPU
        
        Args:
            model: PyTorch model
            use_multi_gpu: ใช้ multi-GPU หรือไม่
            parallel_mode: "data_parallel" หรือ "distributed"
        
        Returns:
            Wrapped model
        """
        if not torch.cuda.is_available():
            return model
        
        # Move to GPU
        model = model.to(self.device)
        
        # Multi-GPU
        if use_multi_gpu and torch.cuda.device_count() > 1:
            if parallel_mode == "data_parallel":
                model = nn.DataParallel(model)
                logger.info(f"✅ Using DataParallel on {torch.cuda.device_count()} GPUs")
            elif parallel_mode == "distributed":
                # TODO: Implement DistributedDataParallel
                logger.warning("⚠️  DistributedDataParallel not implemented yet, using DataParallel")
                model = nn.DataParallel(model)
        
        return model
    
    def create_dataloader(self, dataset, batch_size, num_workers=4, 
                         pin_memory=True, shuffle=True):
        """
        สร้าง DataLoader ที่ optimize แล้ว
        
        Args:
            dataset: PyTorch Dataset
            batch_size: batch size
            num_workers: จำนวน worker threads
            pin_memory: ใช้ pinned memory หรือไม่
            shuffle: shuffle data หรือไม่
        
        Returns:
            DataLoader
        """
        # Adjust num_workers based on CPU cores
        import multiprocessing
        max_workers = multiprocessing.cpu_count()
        num_workers = min(num_workers, max_workers)
        
        dataloader = DataLoader(
            dataset,
            batch_size=batch_size,
            shuffle=shuffle,
            num_workers=num_workers,
            pin_memory=pin_memory and torch.cuda.is_available(),
            persistent_workers=num_workers > 0,
            prefetch_factor=2 if num_workers > 0 else None
        )
        
        logger.info(f"✅ DataLoader created:")
        logger.info(f"   Batch size: {batch_size}")
        logger.info(f"   Num workers: {num_workers}")
        logger.info(f"   Pin memory: {pin_memory and torch.cuda.is_available()}")
        
        return dataloader
    
    def training_step(self, model, batch, optimizer, criterion):
        """
        Training step with AMP
        
        Args:
            model: model
            batch: batch data
            optimizer: optimizer
            criterion: loss function
        
        Returns:
            loss value
        """
        if self.enable_amp:
            with torch.cuda.amp.autocast():
                outputs = model(batch['input'])
                loss = criterion(outputs, batch['target'])
            
            self.scaler.scale(loss).backward()
            self.scaler.step(optimizer)
            self.scaler.update()
        else:
            outputs = model(batch['input'])
            loss = criterion(outputs, batch['target'])
            loss.backward()
            optimizer.step()
        
        return loss.item()
    
    def clear_cache(self):
        """ล้าง GPU cache"""
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            torch.cuda.synchronize()
    
    def get_memory_stats(self):
        """ดูสถานะ memory"""
        if not torch.cuda.is_available():
            return {}
        
        allocated = torch.cuda.memory_allocated() / (1024**3)
        reserved = torch.cuda.memory_reserved() / (1024**3)
        max_allocated = torch.cuda.max_memory_allocated() / (1024**3)
        
        return {
            'allocated_gb': allocated,
            'reserved_gb': reserved,
            'max_allocated_gb': max_allocated
        }


def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='GPU-Optimized OCR Fine-tuning')
    
    # Dataset
    parser.add_argument('--dataset', type=str, required=True,
                       help='Path to dataset folder')
    parser.add_argument('--train_ratio', type=float, default=0.8,
                       help='Train split ratio')
    parser.add_argument('--val_ratio', type=float, default=0.1,
                       help='Validation split ratio')
    
    # Model
    parser.add_argument('--model', type=str, 
                       default='Qwen/Qwen2-VL-2B-Instruct',
                       help='Base model name')
    parser.add_argument('--model_path', type=str, default=None,
                       help='Local model path (if already downloaded)')
    
    # Training
    parser.add_argument('--epochs', type=int, default=3,
                       help='Number of epochs')
    parser.add_argument('--batch_size', type=int, default=4,
                       help='Batch size per GPU')
    parser.add_argument('--learning_rate', type=float, default=2e-4,
                       help='Learning rate')
    parser.add_argument('--gradient_accumulation_steps', type=int, default=1,
                       help='Gradient accumulation steps')
    
    # GPU Optimization
    parser.add_argument('--num_workers', type=int, default=4,
                       help='DataLoader num workers')
    parser.add_argument('--pin_memory', action='store_true', default=True,
                       help='Use pinned memory')
    parser.add_argument('--enable_amp', action='store_true', default=True,
                       help='Enable Automatic Mixed Precision')
    parser.add_argument('--enable_cudnn_benchmark', action='store_true', default=True,
                       help='Enable cuDNN benchmark')
    parser.add_argument('--use_multi_gpu', action='store_true', default=True,
                       help='Use multi-GPU if available')
    parser.add_argument('--parallel_mode', type=str, default='data_parallel',
                       choices=['data_parallel', 'distributed'],
                       help='Parallel mode')
    
    # Output
    parser.add_argument('--output_dir', type=str, 
                       default='./models/lora_adapters/gpu_optimized',
                       help='Output directory')
    parser.add_argument('--save_steps', type=int, default=100,
                       help='Save checkpoint every N steps')
    
    return parser.parse_args()


def main():
    """Main function"""
    
    args = parse_args()
    
    print()
    print("=" * 80)
    print("  🚀 GPU-Optimized OCR Fine-tuning")
    print("=" * 80)
    print()
    
    # 1. Setup GPU Optimizer
    logger.info("Setting up GPU optimizer...")
    gpu_opt = GPUOptimizer(
        enable_cudnn_benchmark=args.enable_cudnn_benchmark,
        enable_amp=args.enable_amp
    )
    
    print()
    
    # 2. Load Dataset
    logger.info(f"Loading dataset from: {args.dataset}")
    dataset_manager = DatasetManager()
    
    try:
        dataset = dataset_manager.load_dataset(args.dataset)
        logger.info(f"✅ Loaded {len(dataset)} samples")
        
        # Split dataset
        train_data, val_data, test_data = dataset_manager.split_dataset(
            dataset, args.train_ratio, args.val_ratio
        )
        logger.info(f"   Train: {len(train_data)} samples")
        logger.info(f"   Val: {len(val_data)} samples")
        logger.info(f"   Test: {len(test_data)} samples")
        
    except Exception as e:
        logger.error(f"❌ Failed to load dataset: {e}")
        return
    
    print()
    
    # 3. Load Model
    logger.info(f"Loading model: {args.model}")
    model_manager = ModelManager()
    
    try:
        if args.model_path:
            model_path = args.model_path
        else:
            # Try to find in base_models
            model_name_clean = args.model.replace("/", "_")
            model_path = f"./models/base_models/{model_name_clean}"
            
            if not Path(model_path).exists():
                logger.error(f"❌ Model not found at: {model_path}")
                logger.info("💡 Download model first:")
                logger.info(f"   python download_and_setup_model.py")
                return
        
        logger.info(f"   Loading from: {model_path}")
        # TODO: Implement actual model loading
        logger.info("✅ Model loaded (placeholder)")
        
    except Exception as e:
        logger.error(f"❌ Failed to load model: {e}")
        return
    
    print()
    
    # 4. Show Configuration
    logger.info("Training Configuration:")
    logger.info(f"   Epochs: {args.epochs}")
    logger.info(f"   Batch size: {args.batch_size}")
    logger.info(f"   Learning rate: {args.learning_rate}")
    logger.info(f"   Gradient accumulation: {args.gradient_accumulation_steps}")
    logger.info(f"   Num workers: {args.num_workers}")
    logger.info(f"   Pin memory: {args.pin_memory}")
    logger.info(f"   AMP: {args.enable_amp}")
    logger.info(f"   Multi-GPU: {args.use_multi_gpu}")
    logger.info(f"   Output: {args.output_dir}")
    
    print()
    
    # 5. Calculate effective batch size
    effective_batch_size = args.batch_size * args.gradient_accumulation_steps
    if args.use_multi_gpu and torch.cuda.device_count() > 1:
        effective_batch_size *= torch.cuda.device_count()
    
    logger.info(f"📊 Effective batch size: {effective_batch_size}")
    logger.info(f"   Per GPU: {args.batch_size}")
    logger.info(f"   Accumulation: {args.gradient_accumulation_steps}")
    if args.use_multi_gpu and torch.cuda.device_count() > 1:
        logger.info(f"   GPUs: {torch.cuda.device_count()}")
    
    print()
    
    # 6. Show memory stats
    mem_stats = gpu_opt.get_memory_stats()
    if mem_stats:
        logger.info("💾 GPU Memory:")
        logger.info(f"   Allocated: {mem_stats['allocated_gb']:.2f} GB")
        logger.info(f"   Reserved: {mem_stats['reserved_gb']:.2f} GB")
    
    print()
    
    # 7. Ready to train
    logger.info("=" * 80)
    logger.info("✅ Setup complete! Ready to train")
    logger.info("=" * 80)
    print()
    
    logger.info("💡 To start training, implement the training loop")
    logger.info("   This script demonstrates GPU optimization setup")
    print()
    
    # Save configuration
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    config = {
        'model': args.model,
        'dataset': args.dataset,
        'training': {
            'epochs': args.epochs,
            'batch_size': args.batch_size,
            'effective_batch_size': effective_batch_size,
            'learning_rate': args.learning_rate,
            'gradient_accumulation_steps': args.gradient_accumulation_steps,
        },
        'gpu_optimization': {
            'num_workers': args.num_workers,
            'pin_memory': args.pin_memory,
            'enable_amp': args.enable_amp,
            'enable_cudnn_benchmark': args.enable_cudnn_benchmark,
            'use_multi_gpu': args.use_multi_gpu,
            'parallel_mode': args.parallel_mode,
            'gpu_count': torch.cuda.device_count() if torch.cuda.is_available() else 0,
        },
        'timestamp': datetime.now().isoformat()
    }
    
    config_file = output_dir / 'training_config.json'
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    logger.info(f"📝 Configuration saved to: {config_file}")
    print()


if __name__ == "__main__":
    main()
