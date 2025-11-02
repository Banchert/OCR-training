"""Training orchestrator"""

import logging
from pathlib import Path
from typing import Dict, Any
from src.models.model_manager import ModelManager
from src.tokenizers.tokenizer_manager import TokenizerManager
from src.dataset.dataset_manager import DatasetManager
from src.dataset.preprocessing import ImagePreprocessor
from src.dataset.augmentation import ImageAugmentor
from src.trainers.training_engine import TrainingEngine
from src.trainers.deepseek_trainer import DeepSeekOCRTrainer
from src.trainers.qwen_trainer import QwenVLTrainer

logger = logging.getLogger(__name__)


class TrainingOrchestrator:
    """Orchestrates the entire training workflow"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model_manager = ModelManager()
        self.tokenizer_manager = TokenizerManager()
        self.dataset_manager = None
    
    def start_training(self, training_config: Dict[str, Any]) -> str:
        """Start training session"""
        logger.info("Starting training session")
        
        # Load tokenizer
        tokenizer = self.tokenizer_manager.load_base_tokenizer(
            training_config['base_model'],
            training_config['model_type']
        )
        
        # Extend tokenizer if needed
        if training_config.get('custom_vocab_file'):
            self.tokenizer_manager.extend_tokenizer(vocab_file=training_config['custom_vocab_file'])
        
        # Load model
        model = self.model_manager.load_base_model(
            training_config['model_type'],
            training_config['base_model']
        )
        
        # Apply LoRA if needed
        if training_config['training_strategy'] == 'lora':
            self.model_manager.apply_lora(training_config)
        
        # Load dataset
        self.dataset_manager = DatasetManager(training_config['dataset_path'])
        dataset = self.dataset_manager.load_dataset({
            'train': training_config['train_split'],
            'val': training_config['val_split'],
            'test': training_config['test_split']
        })
        
        # Create dataloaders
        preprocessor = ImagePreprocessor()
        augmentor = ImageAugmentor() if training_config['enable_augmentation'] else None
        
        dataloaders = self.dataset_manager.create_dataloaders(
            dataset,
            tokenizer,
            preprocessor,
            augmentor,
            training_config['batch_size']
        )
        
        # Create trainer
        if training_config['model_type'] == 'deepseek-ocr':
            trainer = DeepSeekOCRTrainer(model.model, tokenizer, training_config, model.device)
        else:
            trainer = QwenVLTrainer(model.model, tokenizer, training_config, model.device)
        
        # Create training engine
        engine = TrainingEngine(model.model, tokenizer, training_config, trainer)
        
        # Train
        result = engine.train(dataloaders['train'], dataloaders['val'])
        
        logger.info(f"Training completed. Best CER: {result['best_cer']:.4f}")
        
        return "training_session_001"
