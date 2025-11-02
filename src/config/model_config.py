"""Model configuration dataclass"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ModelConfig:
    """Configuration for model-specific settings"""
    
    model_type: str
    model_name: str
    
    # Vision encoder settings
    freeze_vision_encoder: bool = True
    vision_encoder_lr: Optional[float] = None
    
    # Language model settings
    freeze_language_model: bool = False
    language_model_lr: Optional[float] = None
    
    # Model architecture
    hidden_size: int = 768
    num_layers: int = 12
    num_attention_heads: int = 12
    intermediate_size: int = 3072
    
    # Image processing
    image_size: int = 224
    patch_size: int = 16
    num_channels: int = 3
    
    # Text processing
    vocab_size: int = 50000
    max_position_embeddings: int = 512
    
    # Dropout
    hidden_dropout_prob: float = 0.1
    attention_probs_dropout_prob: float = 0.1
    
    def __post_init__(self):
        """Validate configuration"""
        if self.model_type not in ["deepseek-ocr", "qwen-vl"]:
            raise ValueError(f"Invalid model_type: {self.model_type}")
