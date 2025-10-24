#!/usr/bin/env python3
"""
Resume Training Script
ทำงานต่อจาก checkpoint ที่ค้างไว้
"""

import sys
from pathlib import Path
sys.path.append('.')

from src.resume_manager import ResumeManager
from src.model_manager import ModelManager
from src.dataset_manager import DatasetManager
from src.training_manager import TrainingManager
from src.utils import setup_logging
import logging

def main():
    """Resume training from checkpoint"""
    setup_logging()
    logger = logging.getLogger('OCR.Resume')
    
    print("🔄 Resume Training System")
    print("=" * 50)
    
    # ตรวจสอบงานที่ค้างไว้
    resume_manager = ResumeManager()
    info = resume_manager.get_resume_info()
    
    if not info.get('has_pending'):
        print("❌ ไม่พบงาน training ที่ค้างไว้")
        print("💡 ใช้ train_lao_ocr.py เพื่อเริ่ม training ใหม่")
        return
    
    print(f"✅ พบงาน training ที่ค้างไว้:")
    print(f"   Experiment: {info.get('experiment_name')}")
    print(f"   Progress: {info.get('progress_percent', 0):.1f}%")
    print(f"   Status: {info.get('status')}")
    print(f"   Checkpoint: {info.get('checkpoint_path')}")
    
    # ตรวจสอบว่าสามารถ resume ได้
    checkpoint_path = info.get('checkpoint_path')
    can_resume, message = resume_manager.validate_resume_capability(checkpoint_path)
    
    if not can_resume:
        print(f"❌ ไม่สามารถ resume ได้: {message}")
        return
    
    print(f"✅ {message}")
    
    # ถามยืนยัน
    response = input("\n🤔 ต้องการทำงานต่อหรือไม่? (y/n): ")
    if not response.lower().startswith('y'):
        print("❌ ยกเลิกการ resume")
        return
    
    try:
        print("\n🚀 กำลังเริ่ม resume training...")
        
        # โหลด config จาก checkpoint
        config = info.get('config', {})
        
        # โหลดโมเดล
        model_manager = ModelManager()
        model_name = config.get('model_name', 'Qwen/Qwen2-VL-2B-Instruct')
        
        print(f"📥 Loading model: {model_name}")
        model, processor = model_manager.load_model(model_name)
        
        # โหลด dataset (ใช้ path จาก config)
        dataset_manager = DatasetManager()
        dataset_path = config.get('dataset_path', './datasets/sample_lao')
        
        print(f"📁 Loading dataset: {dataset_path}")
        dataset = dataset_manager.load_dataset(dataset_path)
        train_data, val_data, test_data = dataset_manager.split_dataset(dataset)
        
        # Setup training manager
        training_manager = TrainingManager()
        training_config = training_manager.create_config_from_dict({
            'model_name': model_name,
            'dataset_path': dataset_path,
            'output_dir': str(Path(checkpoint_path).parent),
            'learning_rate': config.get('learning_rate', 2e-4),
            'batch_size': config.get('batch_size', 4),
            'num_epochs': config.get('num_epochs', 3),
            'max_seq_length': config.get('max_seq_length', 512),
        })
        
        # Setup trainer with resume
        print(f"⚙️ Setting up trainer...")
        trainer = training_manager.setup_training(
            model=model,
            processor=processor,
            train_dataset=train_data,
            eval_dataset=val_data,
            resume_from_checkpoint=checkpoint_path
        )
        
        # เริ่ม training
        print(f"🎯 Starting training from checkpoint...")
        results = training_manager.start_training()
        
        # Mark as completed
        resume_manager.mark_training_completed(info.get('experiment_name'))
        
        print("\n🎉 Training completed successfully!")
        print(f"Final loss: {results.get('train_loss', 0):.4f}")
        
        # บันทึกโมเดล
        output_path = training_manager.save_model(model, processor)
        print(f"💾 Model saved to: {output_path}")
        
    except Exception as e:
        logger.error(f"Resume training failed: {e}")
        print(f"\n❌ Resume training failed: {e}")
        
        # Mark as failed
        resume_manager.mark_training_failed(
            info.get('experiment_name'), 
            str(e)
        )

if __name__ == "__main__":
    main()