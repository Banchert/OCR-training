"""Training configuration dataclass"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class TrainingConfig:
    """Configuration for training OCR models"""
    
    # Model settings
    model_type: str = "deepseek-ocr"  # "deepseek-ocr" or "qwen-vl"
    base_model: str = "deepseek-ai/deepseek-ocr"
    training_strategy: str = "lora"  # "full" or "lora"
    
    # DeepSeek-specific settings
    enable_two_stage_training: bool = True
    stage1_epochs: int = 2
    stage2_epochs: int = 3
    use_ctc_loss: bool = True
    curriculum_learning: bool = True
    
    # LoRA settings
    lora_r: int = 8
    lora_alpha: int = 16
    lora_dropout: float = 0.05
    lora_target_modules: Optional[List[str]] = None
    
    # Training hyperparameters
    learning_rate: float = 2e-5
    batch_size: int = 4
    num_epochs: int = 3
    gradient_accumulation_steps: int = 4
    warmup_steps: int = 100
    weight_decay: float = 0.01
    max_grad_norm: float = 1.0
    
    # Optimization
    optimizer: str = "adamw"
    lr_scheduler: str = "cosine"
    mixed_precision: str = "fp16"
    
    # Validation
    eval_steps: int = 500
    save_steps: int = 500
    logging_steps: int = 10
    
    # Dataset
    dataset_path: str = ""
    train_split: float = 0.8
    val_split: float = 0.1
    test_split: float = 0.1
    
    # Augmentation
    enable_augmentation: bool = True
    augmentation_prob: float = 0.5
    
    # Tokenizer
    custom_vocab_file: Optional[str] = None
    max_seq_length: int = 512
    
    # Output
    output_dir: str = "./outputs"
    checkpoint_dir: str = "./checkpoints"
    log_dir: str = "./logs"
    
    # Resume
    resume_from_checkpoint: Optional[str] = None
    
    def __post_init__(self):
        """Validate configuration after initialization"""
        if self.lora_target_modules is None:
            self.lora_target_modules = ["q_proj", "v_proj"]
        
        if self.model_type not in ["deepseek-ocr", "qwen-vl"]:
            raise ValueError(f"Invalid model_type: {self.model_type}")
        
        if self.training_strategy not in ["full", "lora"]:
            raise ValueError(f"Invalid training_strategy: {self.training_strategy}")
        
        if self.mixed_precision not in ["no", "fp16", "bf16"]:
            raise ValueError(f"Invalid mixed_precision: {self.mixed_precision}")
