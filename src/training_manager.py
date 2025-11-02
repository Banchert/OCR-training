"""
Training Manager - จัดการการ training และ fine-tuning
"""

import os
import torch
import yaml
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging
from dataclasses import dataclass
from datetime import datetime
import json
import sys
sys.path.append('.')
# from enhanced_training_dataset import create_enhanced_qwen_datasets
# from deepseek_ocr_dataset import create_deepseek_ocr_datasets
# from deepseek_lao_dataset import create_deepseek_lao_datasets
from custom_data_collator import create_qwen2vl_data_collator

logger = logging.getLogger('OCR.TrainingManager')

@dataclass
class TrainingConfig:
    """การตั้งค่า training"""
    model_name: str
    dataset_path: str
    output_dir: str
    learning_rate: float = 2e-4
    batch_size: int = 4
    num_epochs: int = 3
    max_seq_length: int = 512
    warmup_steps: int = 10
    save_steps: int = 100
    eval_steps: int = 50
    logging_steps: int = 10
    fp16: bool = True
    gradient_checkpointing: bool = True
    # GPU Optimization
    dataloader_num_workers: int = 4
    dataloader_pin_memory: bool = True
    gradient_accumulation_steps: int = 1
    use_multi_gpu: bool = True
    parallel_mode: str = "data_parallel"  # data_parallel or distributed
    enable_cudnn_benchmark: bool = True

@dataclass
class TrainingState:
    """สถานะการ training"""
    is_training: bool = False
    current_epoch: int = 0
    current_step: int = 0
    total_steps: int = 0
    train_loss: float = 0.0
    eval_loss: float = 0.0
    learning_rate: float = 0.0
    samples_per_second: float = 0.0
    eta_seconds: float = 0.0

class TrainingManager:
    """จัดการการ training"""
    
    def __init__(self, output_dir: str = "./experiments"):
        """
        Initialize TrainingManager
        
        Args:
            output_dir: โฟลเดอร์เก็บผลการ training
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.config = None
        self.trainer = None
        self.state = TrainingState()
        self.resume_checkpoint = None
        
        logger.info(f"TrainingManager initialized with output_dir: {output_dir}")
    
    def load_config(self, config_path: str) -> TrainingConfig:
        """
        โหลด configuration จากไฟล์
        
        Args:
            config_path: path ของไฟล์ config
            
        Returns:
            TrainingConfig object
        """
        logger.info(f"Loading config from: {config_path}")
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config_dict = yaml.safe_load(f)
        
        # แปลงเป็น TrainingConfig
        training_config = config_dict.get('training', {})
        model_config = config_dict.get('model', {})
        
        self.config = TrainingConfig(
            model_name=model_config.get('name', 'Qwen/Qwen2-VL-2B-Instruct'),
            dataset_path=training_config.get('dataset_path', ''),
            output_dir=training_config.get('output_dir', './models/finetuned'),
            learning_rate=training_config.get('learning_rate', 2e-4),
            batch_size=training_config.get('batch_size', 4),
            num_epochs=training_config.get('num_epochs', 3),
            max_seq_length=training_config.get('max_seq_length', 512),
            warmup_steps=training_config.get('warmup_steps', 10),
            save_steps=training_config.get('save_steps', 100),
            eval_steps=training_config.get('eval_steps', 50),
            logging_steps=training_config.get('logging_steps', 10),
            fp16=training_config.get('fp16', True),
            gradient_checkpointing=training_config.get('gradient_checkpointing', True)
        )
        
        logger.info("Config loaded successfully")
        return self.config
    
    def create_config_from_dict(self, config_dict: Dict) -> TrainingConfig:
        """
        สร้าง config จาก dictionary
        
        Args:
            config_dict: dictionary ของ config
            
        Returns:
            TrainingConfig object
        """
        self.config = TrainingConfig(**config_dict)
        return self.config
    
    def setup_training(self, model, processor, train_dataset, eval_dataset, resume_from_checkpoint=None) -> object:
        """
        ตั้งค่า training
        
        Args:
            model: โมเดลที่จะ train
            processor: processor สำหรับ data
            train_dataset: training dataset
            eval_dataset: evaluation dataset
            resume_from_checkpoint: path ของ checkpoint ที่จะ resume (optional)
            
        Returns:
            Trainer object
        """
        if self.config is None:
            raise ValueError("Config not loaded. Call load_config() first.")
        
        logger.info("Setting up training...")
        
        if resume_from_checkpoint:
            logger.info(f"Will resume from checkpoint: {resume_from_checkpoint}")
        
        try:
            from transformers import TrainingArguments, Trainer
            
            # สร้าง output directory
            output_path = Path(self.config.output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            # Training arguments
            training_args = TrainingArguments(
                output_dir=str(output_path),
                num_train_epochs=self.config.num_epochs,
                per_device_train_batch_size=self.config.batch_size,
                per_device_eval_batch_size=self.config.batch_size,
                learning_rate=self.config.learning_rate,
                warmup_steps=self.config.warmup_steps,
                logging_steps=self.config.logging_steps,
                eval_steps=self.config.eval_steps,
                save_steps=self.config.save_steps,
                eval_strategy="steps",  # เปลี่ยนจาก evaluation_strategy
                save_strategy="steps",
                load_best_model_at_end=True,
                fp16=False,  # Disable FP16 for stability
                gradient_checkpointing=False,  # Disable gradient checkpointing
                report_to="none",  # ไม่ส่งไป wandb
                remove_unused_columns=False,
                dataloader_pin_memory=False,
            )
            
            # Check if this is DeepSeek-OCR model
            model_name = getattr(self.config, 'model_name', '')
            if 'deepseek' in model_name.lower() and 'ocr' in model_name.lower():
                # Convert to DeepSeek-OCR Lao dataset format (optimized)
                logger.info("Converting datasets to DeepSeek-OCR Lao format with 2D optical mapping...")
                
                # DeepSeek-OCR specific settings
                compression_mode = 'balanced'  # 15x compression, ~80% accuracy
                max_vision_tokens = 400       # Efficient token usage
                
                # Use batch size to determine compression strategy
                if self.config.batch_size == 1:
                    compression_mode = 'high_accuracy'  # 10x compression, 97% accuracy
                    max_vision_tokens = 800
                elif self.config.batch_size >= 4:
                    compression_mode = 'high_compression'  # 20x compression, 60% accuracy
                    max_vision_tokens = 100
                
                logger.info(f"DeepSeek-OCR settings: {compression_mode} mode, {max_vision_tokens} tokens")
                
                qwen_train_dataset, qwen_eval_dataset = create_deepseek_lao_datasets(
                    train_dataset, eval_dataset, processor, 
                    compression_mode=compression_mode,
                    max_vision_tokens=max_vision_tokens,
                    use_metadata=True
                )
            else:
                # Convert to enhanced Qwen2-VL dataset format with metadata support
                logger.info("Converting datasets to enhanced Qwen2-VL format with metadata...")
                qwen_train_dataset, qwen_eval_dataset = create_enhanced_qwen_datasets(
                    train_dataset, eval_dataset, processor, use_metadata=True
                )
            
            # Create custom data collator
            data_collator = create_qwen2vl_data_collator(processor)
            
            # สร้าง Trainer
            self.trainer = Trainer(
                model=model,
                args=training_args,
                train_dataset=qwen_train_dataset,
                eval_dataset=qwen_eval_dataset,
                processing_class=processor,
                data_collator=data_collator,
            )
            
            # เก็บ checkpoint path สำหรับ resume
            self.resume_checkpoint = resume_from_checkpoint
            
            # คำนวณ total steps
            self.state.total_steps = len(train_dataset) // self.config.batch_size * self.config.num_epochs
            
            logger.info(f"Training setup complete. Total steps: {self.state.total_steps}")
            return self.trainer
            
        except Exception as e:
            logger.error(f"Failed to setup training: {e}")
            raise
    
    def start_training(self) -> Dict:
        """
        เริ่ม training
        
        Returns:
            ผลการ training
        """
        if self.trainer is None:
            raise ValueError("Trainer not setup. Call setup_training() first.")
        
        logger.info("Starting training...")
        
        try:
            self.state.is_training = True
            
            # เริ่ม training (with resume support)
            if hasattr(self, 'resume_checkpoint') and self.resume_checkpoint:
                logger.info(f"Resuming training from: {self.resume_checkpoint}")
                train_result = self.trainer.train(resume_from_checkpoint=self.resume_checkpoint)
            else:
                logger.info("Starting training from scratch")
                train_result = self.trainer.train()
            
            self.state.is_training = False
            
            # บันทึกผลลัพธ์
            results = {
                'train_loss': train_result.training_loss,
                'train_runtime': train_result.metrics.get('train_runtime', 0),
                'train_samples_per_second': train_result.metrics.get('train_samples_per_second', 0),
                'total_steps': self.state.total_steps,
            }
            
            logger.info(f"Training completed! Final loss: {results['train_loss']:.4f}")
            
            # บันทึก results
            self._save_training_results(results)
            
            return results
            
        except Exception as e:
            self.state.is_training = False
            logger.error(f"Training failed: {e}")
            raise
    
    def save_model(self, model, processor) -> str:
        """
        บันทึกโมเดลที่ train แล้ว
        
        Args:
            model: โมเดลที่ train แล้ว
            processor: processor
            
        Returns:
            path ที่บันทึกโมเดล
        """
        if self.config is None:
            raise ValueError("Config not loaded")
        
        output_path = Path(self.config.output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Saving model to: {output_path}")
        
        try:
            # บันทึกโมเดล
            model.save_pretrained(output_path)
            processor.save_pretrained(output_path)
            
            # บันทึก config
            config_path = output_path / 'training_config.yaml'
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump({
                    'model': {'name': self.config.model_name},
                    'training': {
                        'learning_rate': self.config.learning_rate,
                        'batch_size': self.config.batch_size,
                        'num_epochs': self.config.num_epochs,
                        'max_seq_length': self.config.max_seq_length,
                    }
                }, f, default_flow_style=False)
            
            logger.info("Model saved successfully!")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Failed to save model: {e}")
            raise
    
    def _save_training_results(self, results: Dict):
        """บันทึกผลการ training"""
        if self.config is None:
            return
        
        results_path = Path(self.config.output_dir) / 'training_results.json'
        
        # เพิ่มข้อมูลเพิ่มเติม
        results.update({
            'timestamp': datetime.now().isoformat(),
            'config': {
                'model_name': self.config.model_name,
                'learning_rate': self.config.learning_rate,
                'batch_size': self.config.batch_size,
                'num_epochs': self.config.num_epochs,
            }
        })
        
        with open(results_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Training results saved to: {results_path}")
    
    def get_training_state(self) -> TrainingState:
        """
        ดึงสถานะการ training ปัจจุบัน
        
        Returns:
            TrainingState object
        """
        return self.state


if __name__ == "__main__":
    # ทดสอบ TrainingManager
    import sys
    sys.path.append('.')
    from src.utils import setup_logging
    
    setup_logging()
    
    print("Testing TrainingManager...")
    
    manager = TrainingManager()
    
    # ทดสอบการสร้าง config
    config_dict = {
        'model_name': 'Qwen/Qwen2-VL-2B-Instruct',
        'dataset_path': './datasets/test',
        'output_dir': './models/test_output',
        'learning_rate': 2e-4,
        'batch_size': 4,
        'num_epochs': 1,
    }
    
    config = manager.create_config_from_dict(config_dict)
    print(f"Config created: {config}")
    
    # ทดสอบสถานะ
    state = manager.get_training_state()
    print(f"Training state: {state}")
    
    print("TrainingManager test completed!")
