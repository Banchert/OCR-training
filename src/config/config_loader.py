"""Configuration loading, saving, and validation utilities"""

import json
import yaml
from pathlib import Path
from typing import Any, Dict, Union
from .training_config import TrainingConfig
from .model_config import ModelConfig


def load_config(config_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Load configuration from YAML or JSON file
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Dictionary containing configuration
    """
    config_path = Path(config_path)
    
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    
    with open(config_path, 'r', encoding='utf-8') as f:
        if config_path.suffix in ['.yaml', '.yml']:
            config = yaml.safe_load(f)
        elif config_path.suffix == '.json':
            config = json.load(f)
        else:
            raise ValueError(f"Unsupported config format: {config_path.suffix}")
    
    return config


def save_config(config: Union[Dict[str, Any], TrainingConfig, ModelConfig], output_path: Union[str, Path]) -> None:
    """
    Save configuration to YAML or JSON file
    
    Args:
        config: Configuration dictionary or dataclass
        output_path: Path to save configuration
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Convert dataclass to dict if needed
    if hasattr(config, '__dataclass_fields__'):
        from dataclasses import asdict
        config_dict = asdict(config)
    else:
        config_dict = config
    
    with open(output_path, 'w', encoding='utf-8') as f:
        if output_path.suffix in ['.yaml', '.yml']:
            yaml.dump(config_dict, f, default_flow_style=False, allow_unicode=True)
        elif output_path.suffix == '.json':
            json.dump(config_dict, f, indent=2, ensure_ascii=False)
        else:
            raise ValueError(f"Unsupported config format: {output_path.suffix}")



def validate_config(config: TrainingConfig) -> bool:
    """
    Validate training configuration
    
    Args:
        config: TrainingConfig instance
        
    Returns:
        True if valid, raises ValueError otherwise
    """
    # Validate learning rate
    if config.learning_rate <= 0:
        raise ValueError(f"learning_rate must be positive, got {config.learning_rate}")
    
    # Validate batch size
    if config.batch_size <= 0:
        raise ValueError(f"batch_size must be positive, got {config.batch_size}")
    
    # Validate epochs
    if config.num_epochs <= 0:
        raise ValueError(f"num_epochs must be positive, got {config.num_epochs}")
    
    # Validate splits
    total_split = config.train_split + config.val_split + config.test_split
    if not (0.99 <= total_split <= 1.01):
        raise ValueError(f"train/val/test splits must sum to 1.0, got {total_split}")
    
    # Validate dataset path
    if not config.dataset_path:
        raise ValueError("dataset_path cannot be empty")
    
    # Validate LoRA settings if using LoRA
    if config.training_strategy == "lora":
        if config.lora_r <= 0:
            raise ValueError(f"lora_r must be positive, got {config.lora_r}")
        if config.lora_alpha <= 0:
            raise ValueError(f"lora_alpha must be positive, got {config.lora_alpha}")
        if not (0 <= config.lora_dropout < 1):
            raise ValueError(f"lora_dropout must be in [0, 1), got {config.lora_dropout}")
    
    # Validate DeepSeek-specific settings
    if config.model_type == "deepseek-ocr" and config.enable_two_stage_training:
        if config.stage1_epochs <= 0:
            raise ValueError(f"stage1_epochs must be positive, got {config.stage1_epochs}")
        if config.stage2_epochs <= 0:
            raise ValueError(f"stage2_epochs must be positive, got {config.stage2_epochs}")
    
    return True
