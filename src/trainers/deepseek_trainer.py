"""DeepSeek-OCR specific trainer"""

import torch
import torch.nn as nn
from typing import Dict, Any
from .base import BaseModelTrainer
import logging

logger = logging.getLogger(__name__)


class DeepSeekOCRTrainer(BaseModelTrainer):
    """Trainer for DeepSeek-OCR with two-stage training"""
    
    def setup_optimizer(self) -> None:
        """Initialize optimizer"""
        self.optimizer = torch.optim.AdamW(
            self.model.parameters(),
            lr=self.config.get('learning_rate', 2e-5),
            weight_decay=self.config.get('weight_decay', 0.01)
        )
        
        from transformers import get_cosine_schedule_with_warmup
        self.scheduler = get_cosine_schedule_with_warmup(
            self.optimizer,
            num_warmup_steps=self.config.get('warmup_steps', 100),
            num_training_steps=self.config.get('total_steps', 1000)
        )
    
    def compute_loss(self, outputs: Dict[str, torch.Tensor], labels: torch.Tensor) -> torch.Tensor:
        """Compute hybrid CTC + CE loss"""
        ce_loss = outputs.get('loss', torch.tensor(0.0))
        
        if self.config.get('use_ctc_loss', True):
            # Placeholder for CTC loss
            ctc_loss = torch.tensor(0.0, device=ce_loss.device)
            return 0.7 * ce_loss + 0.3 * ctc_loss
        
        return ce_loss
    
    def training_step(self, batch: Dict[str, torch.Tensor], batch_idx: int) -> Dict[str, Any]:
        """Training step"""
        outputs = self.model(batch['pixel_values'], labels=batch['labels'])
        loss = self.compute_loss(outputs, batch['labels'])
        
        return {'loss': loss, 'logits': outputs.get('logits')}
    
    def validation_step(self, batch: Dict[str, torch.Tensor], batch_idx: int) -> Dict[str, Any]:
        """Validation step"""
        with torch.no_grad():
            outputs = self.model(batch['pixel_values'], labels=batch['labels'])
            loss = self.compute_loss(outputs, batch['labels'])
        
        return {'loss': loss, 'logits': outputs.get('logits')}
