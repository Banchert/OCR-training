"""Image augmentation pipeline for OCR training"""

import albumentations as A
from albumentations.pytorch import ToTensorV2
from PIL import Image
import numpy as np
from typing import Optional


class ImageAugmentor:
    """Handles image augmentation for training"""
    
    def __init__(
        self,
        augmentation_prob: float = 0.5,
        rotation_limit: int = 5,
        brightness_limit: float = 0.2,
        contrast_limit: float = 0.2,
        blur_limit: int = 5,
        noise_std: float = 0.03
    ):
        self.augmentation_prob = augmentation_prob
        self.transform = self._build_augmentation_pipeline(
            rotation_limit,
            brightness_limit,
            contrast_limit,
            blur_limit,
            noise_std
        )
    
    def _build_augmentation_pipeline(
        self,
        rotation_limit: int,
        brightness_limit: float,
        contrast_limit: float,
        blur_limit: int,
        noise_std: float
    ) -> A.Compose:
        """Build albumentations augmentation pipeline"""
        return A.Compose([
            A.Rotate(
                limit=rotation_limit,
                p=self.augmentation_prob,
                border_mode=0,
                value=(255, 255, 255)
            ),
            A.RandomBrightnessContrast(
                brightness_limit=brightness_limit,
                contrast_limit=contrast_limit,
                p=self.augmentation_prob
            ),
            A.GaussianBlur(
                blur_limit=(3, blur_limit),
                p=self.augmentation_prob
            ),
            A.GaussNoise(
                var_limit=(10.0, 50.0),
                p=self.augmentation_prob
            ),
            A.ImageCompression(
                quality_lower=70,
                quality_upper=95,
                p=self.augmentation_prob
            )
        ])
    
    def __call__(self, image: Image.Image) -> Image.Image:
        """Apply augmentation to image"""
        # Convert PIL to numpy
        image_np = np.array(image)
        
        # Apply augmentation
        try:
            augmented = self.transform(image=image_np)
            image_np = augmented['image']
        except Exception as e:
            # If augmentation fails, return original
            pass
        
        # Convert back to PIL
        return Image.fromarray(image_np)
