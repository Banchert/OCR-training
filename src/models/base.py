"""Base abstract classes for model-agnostic design"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Tuple
import torch
from torch import nn


class BaseModel(ABC):
    """Abstract base class for OCR models"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model: Optional[nn.Module] = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    @abstractmethod
    def load_model(self, model_name: str) -> None:
        """Load the base model from Hugging Face or local path"""
        pass
    
    @abstractmethod
    def forward(self, images: torch.Tensor, labels: Optional[torch.Tensor] = None) -> Dict[str, torch.Tensor]:
        """Forward pass through the model"""
        pass
    
    @abstractmethod
    def generate(self, images: torch.Tensor, max_length: int = 512) -> torch.Tensor:
        """Generate text from images"""
        pass
    
    @abstractmethod
    def get_vision_encoder(self) -> nn.Module:
        """Get the vision encoder component"""
        pass
    
    @abstractmethod
    def get_language_model(self) -> nn.Module:
        """Get the language model component"""
        pass
    
    def to(self, device: torch.device) -> 'BaseModel':
        """Move model to device"""
        if self.model is not None:
            self.model.to(device)
        self.device = device
        return self
    
    def eval(self) -> 'BaseModel':
        """Set model to evaluation mode"""
        if self.model is not None:
            self.model.eval()
        return self
    
    def train(self) -> 'BaseModel':
        """Set model to training mode"""
        if self.model is not None:
            self.model.train()
        return self
