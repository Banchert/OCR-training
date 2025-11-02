"""Base abstract class for model-specific trainers"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import torch
from torch.utils.data import DataLoader


class BaseModelTrainer(ABC):
    """Abstract base class for model-specific training strategies"""
    
    def __init__(
        self,
        model: Any,
        tokenizer: Any,
        config: Dict[str, Any],
        device: torch.device
    ):
        self.model = model
        self.tokenizer = tokenizer
        self.config = config
        self.device = device
        self.optimizer: Optional[torch.optim.Optimizer] = None
        self.scheduler: Optional[Any] = None
    
    @abstractmethod
    def setup_optimizer(self) -> None:
        """Initialize optimizer and learning rate scheduler"""
        pass
    
    @abstractmethod
    def compute_loss(
        self,
        outputs: Dict[str, torch.Tensor],
        labels: torch.Tensor
    ) -> torch.Tensor:
        """Compute training loss"""
        pass
    
    @abstractmethod
    def training_step(
        self,
        batch: Dict[str, torch.Tensor],
        batch_idx: int
    ) -> Dict[str, Any]:
        """Execute single training step"""
        pass
    
    @abstractmethod
    def validation_step(
        self,
        batch: Dict[str, torch.Tensor],
        batch_idx: int
    ) -> Dict[str, Any]:
        """Execute single validation step"""
        pass
