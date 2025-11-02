"""Main training engine"""

import torch
from torch.utils.data import DataLoader
from typing import Dict, Any
import logging
from tqdm import tqdm
import editdistance

logger = logging.getLogger(__name__)


class TrainingEngine:
    """Main training engine coordinating training process"""
    
    def __init__(self, model, tokenizer, config, trainer):
        self.model = model
        self.tokenizer = tokenizer
        self.config = config
        self.trainer = trainer
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.best_cer = float('inf')
    
    def train(self, train_loader: DataLoader, val_loader: DataLoader) -> Dict[str, Any]:
        """Main training loop"""
        logger.info("Starting training")
        
        self.trainer.setup_optimizer()
        num_epochs = self.config.get('num_epochs', 3)
        
        for epoch in range(num_epochs):
            logger.info(f"Epoch {epoch+1}/{num_epochs}")
            
            train_loss = self._train_epoch(train_loader, epoch)
            val_metrics = self.validate(val_loader)
            
            logger.info(f"Train loss: {train_loss:.4f}, Val CER: {val_metrics['cer']:.4f}")
            
            if val_metrics['cer'] < self.best_cer:
                self.best_cer = val_metrics['cer']
                self.save_checkpoint(f"checkpoint_epoch_{epoch+1}.pt", {'epoch': epoch, 'cer': val_metrics['cer']})
        
        return {'best_cer': self.best_cer}
    
    def _train_epoch(self, train_loader: DataLoader, epoch: int) -> float:
        """Train one epoch"""
        self.model.train()
        total_loss = 0
        
        for batch_idx, batch in enumerate(tqdm(train_loader, desc=f"Training")):
            batch = {k: v.to(self.device) for k, v in batch.items()}
            
            result = self.trainer.training_step(batch, batch_idx)
            loss = result['loss']
            
            loss.backward()
            
            if (batch_idx + 1) % self.config.get('gradient_accumulation_steps', 1) == 0:
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), self.config.get('max_grad_norm', 1.0))
                self.trainer.optimizer.step()
                self.trainer.scheduler.step()
                self.trainer.optimizer.zero_grad()
            
            total_loss += loss.item()
        
        return total_loss / len(train_loader)
    
    def validate(self, val_loader: DataLoader) -> Dict[str, float]:
        """Validation loop"""
        self.model.eval()
        total_loss = 0
        predictions = []
        references = []
        
        with torch.no_grad():
            for batch in val_loader:
                batch = {k: v.to(self.device) for k, v in batch.items()}
                result = self.trainer.validation_step(batch, 0)
                total_loss += result['loss'].item()
        
        cer, wer = self.calculate_cer_wer(predictions, references)
        
        return {'loss': total_loss / len(val_loader), 'cer': cer, 'wer': wer}
    
    def calculate_cer_wer(self, predictions: list, references: list) -> tuple:
        """Calculate CER and WER"""
        if not predictions or not references:
            return 0.0, 0.0
        
        total_cer = 0
        total_wer = 0
        
        for pred, ref in zip(predictions, references):
            cer = editdistance.eval(pred, ref) / max(len(ref), 1)
            wer = editdistance.eval(pred.split(), ref.split()) / max(len(ref.split()), 1)
            total_cer += cer
            total_wer += wer
        
        return total_cer / len(predictions), total_wer / len(predictions)
    
    def save_checkpoint(self, path: str, metadata: dict) -> None:
        """Save checkpoint"""
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.trainer.optimizer.state_dict(),
            'metadata': metadata
        }, path)
        logger.info(f"Saved checkpoint: {path}")
    
    def load_checkpoint(self, path: str) -> dict:
        """Load checkpoint"""
        checkpoint = torch.load(path)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.trainer.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
        logger.info(f"Loaded checkpoint: {path}")
        return checkpoint['metadata']
