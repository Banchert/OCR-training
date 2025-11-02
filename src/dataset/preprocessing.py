"""Image preprocessing pipeline"""

import torch
from torchvision import transforms
from PIL import Image
from typing import Tuple, Optional
import numpy as np


class ImagePreprocessor:
    """Handles image preprocessing for OCR models"""
    
    def __init__(
        self,
        image_size: Tuple[int, int] = (224, 224),
        normalize_mean: Tuple[float, float, float] = (0.485, 0.456, 0.406),
        normalize_std: Tuple[float, float, float] = (0.229, 0.224, 0.225),
        keep_aspect_ratio: bool = True
    ):
        self.image_size = image_size
        self.normalize_mean = normalize_mean
        self.normalize_std = normalize_std
        self.keep_aspect_ratio = keep_aspect_ratio
        
        # Build transform pipeline
        self.transform = self._build_transform()
    
    def _build_transform(self) -> transforms.Compose:
        """Build torchvision transform pipeline"""
        transform_list = []
        
        if self.keep_aspect_ratio:
            transform_list.append(transforms.Lambda(self._resize_with_padding))
        else:
            transform_list.append(transforms.Resize(self.image_size))
        
        transform_list.extend([
            transforms.ToTensor(),
            transforms.Normalize(mean=self.normalize_mean, std=self.normalize_std)
        ])
        
        return transforms.Compose(transform_list)
    
    def _resize_with_padding(self, img: Image.Image) -> Image.Image:
        """Resize image while maintaining aspect ratio with padding"""
        target_w, target_h = self.image_size
        img_w, img_h = img.size
        
        # Calculate scaling factor
        scale = min(target_w / img_w, target_h / img_h)
        new_w = int(img_w * scale)
        new_h = int(img_h * scale)
        
        # Resize image
        img = img.resize((new_w, new_h), Image.LANCZOS)
        
        # Create padded image
        padded_img = Image.new('RGB', self.image_size, (255, 255, 255))
        
        # Calculate padding
        paste_x = (target_w - new_w) // 2
        paste_y = (target_h - new_h) // 2
        
        # Paste resized image onto padded canvas
        padded_img.paste(img, (paste_x, paste_y))
        
        return padded_img
    
    def __call__(self, image: Image.Image) -> torch.Tensor:
        """Preprocess image"""
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        return self.transform(image)
    
    def preprocess_batch(self, images: list) -> torch.Tensor:
        """Preprocess batch of images"""
        processed = [self(img) for img in images]
        return torch.stack(processed)
