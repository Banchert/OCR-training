"""Model utility functions"""

import torch
from torch import nn
import logging

logger = logging.getLogger(__name__)


def resize_model_embeddings(model: nn.Module, new_vocab_size: int) -> nn.Module:
    """
    Resize model embedding layers to accommodate new vocabulary
    
    Args:
        model: Model to resize
        new_vocab_size: New vocabulary size
        
    Returns:
        Model with resized embeddings
    """
    logger.info(f"Resizing model embeddings to vocab size: {new_vocab_size}")
    
    # Get current embedding layer
    if hasattr(model, 'resize_token_embeddings'):
        # Hugging Face models have this method
        model.resize_token_embeddings(new_vocab_size)
        logger.info("Resized embeddings using model's resize_token_embeddings method")
    else:
        # Manual resizing for custom models
        _resize_embeddings_manual(model, new_vocab_size)
    
    return model


def _resize_embeddings_manual(model: nn.Module, new_vocab_size: int) -> None:
    """Manually resize embedding layers"""
    
    # Find embedding layers
    for name, module in model.named_modules():
        if isinstance(module, nn.Embedding):
            old_vocab_size, embedding_dim = module.weight.shape
            
            if old_vocab_size == new_vocab_size:
                continue
            
            logger.info(f"Resizing {name}: {old_vocab_size} -> {new_vocab_size}")
            
            # Create new embedding layer
            new_embedding = nn.Embedding(new_vocab_size, embedding_dim)
            
            # Copy old weights
            with torch.no_grad():
                new_embedding.weight[:old_vocab_size] = module.weight
                
                # Initialize new embeddings with mean of existing embeddings
                if new_vocab_size > old_vocab_size:
                    mean_embedding = module.weight.mean(dim=0)
                    new_embedding.weight[old_vocab_size:] = mean_embedding
            
            # Replace old embedding
            parent_name = '.'.join(name.split('.')[:-1])
            child_name = name.split('.')[-1]
            
            if parent_name:
                parent = dict(model.named_modules())[parent_name]
                setattr(parent, child_name, new_embedding)
            else:
                setattr(model, child_name, new_embedding)


def freeze_model_layers(model: nn.Module, freeze_vision: bool = True, freeze_lm: bool = False) -> nn.Module:
    """
    Freeze specific model layers
    
    Args:
        model: Model to freeze layers
        freeze_vision: Whether to freeze vision encoder
        freeze_lm: Whether to freeze language model
        
    Returns:
        Model with frozen layers
    """
    if freeze_vision:
        logger.info("Freezing vision encoder")
        for name, param in model.named_parameters():
            if 'vision' in name.lower() or 'encoder' in name.lower():
                param.requires_grad = False
    
    if freeze_lm:
        logger.info("Freezing language model")
        for name, param in model.named_parameters():
            if 'lm' in name.lower() or 'decoder' in name.lower():
                param.requires_grad = False
    
    # Count trainable parameters
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total_params = sum(p.numel() for p in model.parameters())
    
    logger.info(f"Trainable parameters: {trainable_params:,} / {total_params:,} ({trainable_params/total_params*100:.2f}%)")
    
    return model


def get_model_memory_usage(model: nn.Module) -> dict:
    """
    Calculate model memory usage
    
    Args:
        model: Model to analyze
        
    Returns:
        Dict with memory statistics
    """
    param_size = 0
    buffer_size = 0
    
    for param in model.parameters():
        param_size += param.nelement() * param.element_size()
    
    for buffer in model.buffers():
        buffer_size += buffer.nelement() * buffer.element_size()
    
    total_size = param_size + buffer_size
    
    return {
        'param_size_mb': param_size / 1024 / 1024,
        'buffer_size_mb': buffer_size / 1024 / 1024,
        'total_size_mb': total_size / 1024 / 1024,
        'total_size_gb': total_size / 1024 / 1024 / 1024
    }
