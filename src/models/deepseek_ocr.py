"""DeepSeek-OCR model wrapper"""

import torch
from torch import nn
from typing import Dict, Any, Optional
from transformers import AutoModel, AutoProcessor
import logging
from .base import BaseModel

logger = logging.getLogger(__name__)


class DeepSeekOCRModel(BaseModel):
    """Wrapper for DeepSeek-OCR model"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.processor = None
    
    def load_model(self, model_name: str) -> None:
        """Load DeepSeek-OCR model from Hugging Face"""
        logger.info(f"Loading DeepSeek-OCR model: {model_name}")
        
        try:
            self.model = AutoModel.from_pretrained(
                model_name,
                trust_remote_code=True,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
            )
            self.processor = AutoProcessor.from_pretrained(
                model_name,
                trust_remote_code=True
            )
            
            self.model.to(self.device)
            logger.info(f"Loaded DeepSeek-OCR model on {self.device}")
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            logger.warning("Using placeholder model for development")
            self._create_placeholder_model()
    
    def _create_placeholder_model(self):
        """Create a simple placeholder model for development"""
        class PlaceholderModel(nn.Module):
            def __init__(self):
                super().__init__()
                self.vision_encoder = nn.Sequential(
                    nn.Conv2d(3, 64, 3, padding=1),
                    nn.ReLU(),
                    nn.AdaptiveAvgPool2d((1, 1)),
                    nn.Flatten()
                )
                self.lm = nn.Linear(64, 512)
            
            def forward(self, pixel_values, labels=None):
                features = self.vision_encoder(pixel_values)
                logits = self.lm(features)
                loss = None
                if labels is not None:
                    loss = torch.nn.functional.cross_entropy(
                        logits.view(-1, logits.size(-1)),
                        labels.view(-1)
                    )
                return {'loss': loss, 'logits': logits}
        
        self.model = PlaceholderModel().to(self.device)
    
    def forward(self, images: torch.Tensor, labels: Optional[torch.Tensor] = None) -> Dict[str, torch.Tensor]:
        """Forward pass"""
        return self.model(pixel_values=images, labels=labels)
    
    def generate(self, images: torch.Tensor, max_length: int = 512) -> torch.Tensor:
        """Generate text from images"""
        if hasattr(self.model, 'generate'):
            return self.model.generate(pixel_values=images, max_length=max_length)
        return torch.zeros((images.size(0), max_length), dtype=torch.long, device=self.device)
    
    def get_vision_encoder(self) -> nn.Module:
        """Get vision encoder"""
        if hasattr(self.model, 'vision_encoder'):
            return self.model.vision_encoder
        return self.model.vision_encoder if hasattr(self.model, 'vision_encoder') else None
    
    def get_language_model(self) -> nn.Module:
        """Get language model"""
        if hasattr(self.model, 'language_model'):
            return self.model.language_model
        return self.model.lm if hasattr(self.model, 'lm') else None
