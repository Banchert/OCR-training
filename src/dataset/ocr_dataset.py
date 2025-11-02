"""PyTorch Dataset for OCR training"""

import torch
from torch.utils.data import Dataset, DataLoader
from PIL import Image
from typing import Dict, List, Optional, Callable
import logging

logger = logging.getLogger(__name__)


class OCRDataset(Dataset):
    """PyTorch Dataset for OCR image-text pairs"""
    
    def __init__(
        self,
        samples: List[Dict[str, str]],
        tokenizer: any,
        preprocessor: Callable,
        augmentor: Optional[Callable] = None,
        max_length: int = 512,
        is_training: bool = True
    ):
        self.samples = samples
        self.tokenizer = tokenizer
        self.preprocessor = preprocessor
        self.augmentor = augmentor
        self.max_length = max_length
        self.is_training = is_training
    
    def __len__(self) -> int:
        return len(self.samples)
    
    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        sample = self.samples[idx]
        
        # Load image
        image = Image.open(sample['image_path']).convert('RGB')
        
        # Apply augmentation if training
        if self.is_training and self.augmentor is not None:
            image = self.augmentor(image)
        
        # Preprocess image
        pixel_values = self.preprocessor(image)
        
        # Tokenize text
        text = sample['text']
        encoding = self.tokenizer(
            text,
            max_length=self.max_length,
            padding='max_length',
            truncation=True,
            return_tensors='pt'
        )
        
        return {
            'pixel_values': pixel_values,
            'input_ids': encoding['input_ids'].squeeze(0),
            'attention_mask': encoding['attention_mask'].squeeze(0),
            'labels': encoding['input_ids'].squeeze(0)
        }


def collate_fn(batch: List[Dict[str, torch.Tensor]]) -> Dict[str, torch.Tensor]:
    """Custom collate function for variable-length sequences"""
    pixel_values = torch.stack([item['pixel_values'] for item in batch])
    input_ids = torch.stack([item['input_ids'] for item in batch])
    attention_mask = torch.stack([item['attention_mask'] for item in batch])
    labels = torch.stack([item['labels'] for item in batch])
    
    return {
        'pixel_values': pixel_values,
        'input_ids': input_ids,
        'attention_mask': attention_mask,
        'labels': labels
    }
