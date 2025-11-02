"""Model factory for creating model instances"""

import logging
from typing import Dict, Any
from .base import BaseModel

logger = logging.getLogger(__name__)


class ModelFactory:
    """Factory for creating model-specific instances"""
    
    @staticmethod
    def create_model(model_type: str, config: Dict[str, Any]) -> BaseModel:
        """
        Create model instance based on type
        
        Args:
            model_type: "deepseek-ocr" or "qwen-vl"
            config: Model configuration
            
        Returns:
            BaseModel instance
        """
        if model_type == "deepseek-ocr":
            from .deepseek_ocr import DeepSeekOCRModel
            return DeepSeekOCRModel(config)
        elif model_type == "qwen-vl":
            from .qwen_vl import QwenVLModel
            return QwenVLModel(config)
        else:
            raise ValueError(f"Unsupported model type: {model_type}")
    
    @staticmethod
    def get_default_config(model_type: str) -> Dict[str, Any]:
        """Get default configuration for model type"""
        if model_type == "deepseek-ocr":
            return {
                'model_name': 'deepseek-ai/deepseek-ocr',
                'image_size': 224,
                'max_length': 512,
                'freeze_vision_encoder': True
            }
        elif model_type == "qwen-vl":
            return {
                'model_name': 'Qwen/Qwen-VL',
                'image_size': 224,
                'max_length': 512,
                'freeze_vision_encoder': False
            }
        else:
            raise ValueError(f"Unsupported model type: {model_type}")
