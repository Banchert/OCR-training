"""Model management and lifecycle"""

import torch
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from peft import LoraConfig, get_peft_model, PeftModel
from .model_factory import ModelFactory
from .model_utils import resize_model_embeddings, freeze_model_layers

logger = logging.getLogger(__name__)


class ModelManager:
    """Manages model loading, LoRA application, and export"""
    
    def __init__(self):
        self.model = None
        self.model_type = None
        self.lora_applied = False
    
    def load_base_model(self, model_type: str, model_name: str, config: Optional[Dict] = None) -> Any:
        """Load base model"""
        logger.info(f"Loading {model_type} model: {model_name}")
        
        if config is None:
            config = ModelFactory.get_default_config(model_type)
        
        config['model_name'] = model_name
        
        self.model = ModelFactory.create_model(model_type, config)
        self.model.load_model(model_name)
        self.model_type = model_type
        
        return self.model
    
    def apply_lora(self, lora_config: Dict[str, Any]) -> Any:
        """Apply LoRA adapters to model"""
        if self.model is None:
            raise ValueError("Model not loaded")
        
        logger.info("Applying LoRA adapters")
        
        peft_config = LoraConfig(
            r=lora_config.get('lora_r', 8),
            lora_alpha=lora_config.get('lora_alpha', 16),
            lora_dropout=lora_config.get('lora_dropout', 0.05),
            target_modules=lora_config.get('lora_target_modules', ['q_proj', 'v_proj']),
            bias="none",
            task_type="CAUSAL_LM"
        )
        
        try:
            self.model.model = get_peft_model(self.model.model, peft_config)
            self.lora_applied = True
            
            trainable_params = sum(p.numel() for p in self.model.model.parameters() if p.requires_grad)
            total_params = sum(p.numel() for p in self.model.model.parameters())
            logger.info(f"LoRA applied: {trainable_params:,} / {total_params:,} trainable ({trainable_params/total_params*100:.2f}%)")
            
        except Exception as e:
            logger.warning(f"Failed to apply LoRA: {e}")
            logger.info("Continuing without LoRA")
        
        return self.model
    
    def merge_lora_weights(self) -> Any:
        """Merge LoRA weights into base model"""
        if not self.lora_applied:
            logger.warning("No LoRA adapters to merge")
            return self.model
        
        logger.info("Merging LoRA weights")
        
        if isinstance(self.model.model, PeftModel):
            self.model.model = self.model.model.merge_and_unload()
            self.lora_applied = False
        
        return self.model
    
    def export_model(self, output_dir: str, export_format: str = "full", tokenizer: Any = None) -> None:
        """Export model"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Exporting model to {output_dir} (format: {export_format})")
        
        if export_format == "lora_only" and self.lora_applied:
            self.model.model.save_pretrained(output_dir)
        elif export_format == "merged":
            merged_model = self.merge_lora_weights()
            torch.save(merged_model.model.state_dict(), output_path / "pytorch_model.bin")
        else:
            torch.save(self.model.model.state_dict(), output_path / "pytorch_model.bin")
        
        if tokenizer:
            tokenizer.save_pretrained(output_dir)
        
        logger.info(f"Model exported to {output_dir}")
