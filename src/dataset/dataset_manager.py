"""Dataset management for OCR training"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from PIL import Image
import numpy as np
from torch.utils.data import DataLoader

logger = logging.getLogger(__name__)


@dataclass
class ValidationReport:
    """Report from dataset validation"""
    total_samples: int
    valid_samples: int
    invalid_samples: int
    missing_images: List[str]
    missing_transcripts: List[str]
    corrupted_images: List[str]
    unsupported_chars: Dict[str, List[str]]
    warnings: List[str]
    
    def is_valid(self) -> bool:
        """Check if dataset is valid for training"""
        return self.valid_samples > 0 and len(self.corrupted_images) == 0


@dataclass
class CoverageReport:
    """Report from character coverage analysis"""
    total_chars: int
    unique_chars: int
    supported_chars: int
    unsupported_chars: List[str]
    coverage_percentage: float
    char_frequency: Dict[str, int]


class DatasetManager:
    """Manages dataset loading, validation, and preprocessing"""
    
    def __init__(self, dataset_path: str):
        # Clean path - remove extra quotes and normalize
        dataset_path_clean = str(dataset_path).strip('"').strip("'")
        self.dataset_path = Path(dataset_path_clean)
        self.samples: List[Dict[str, str]] = []
        
    def load_dataset(
        self,
        split_ratios: Optional[Dict[str, float]] = None
    ) -> Dict[str, List[Dict[str, str]]]:
        """
        Load dataset from directory or JSON file
        
        Args:
            split_ratios: Dict with 'train', 'val', 'test' ratios
            
        Returns:
            Dict with 'train', 'val', 'test' splits
        """
        if split_ratios is None:
            split_ratios = {'train': 0.8, 'val': 0.1, 'test': 0.1}
        
        logger.info(f"Loading dataset from {self.dataset_path}")
        
        # Check if JSON format
        if self.dataset_path.is_file() and self.dataset_path.suffix == '.json':
            self.samples = self._load_json_format()
        else:
            self.samples = self._load_directory_format()
        
        logger.info(f"Loaded {len(self.samples)} samples")
        
        # Split dataset
        splits = self._split_dataset(self.samples, split_ratios)
        
        return splits

    
    def _load_json_format(self) -> List[Dict[str, str]]:
        """Load dataset from JSON file"""
        with open(self.dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        samples = []
        for item in data:
            if 'image_path' in item and 'text' in item:
                # Make image path absolute
                image_path = Path(item['image_path'])
                if not image_path.is_absolute():
                    image_path = self.dataset_path.parent / image_path
                
                samples.append({
                    'image_path': str(image_path),
                    'text': item['text'],
                    'metadata': item.get('metadata', {})
                })
        
        return samples
    
    def _load_directory_format(self) -> List[Dict[str, str]]:
        """Load dataset from directory structure - supports multiple formats"""
        # Clean path - remove extra quotes
        dataset_path_str = str(self.dataset_path).strip('"').strip("'")
        dataset_path_clean = Path(dataset_path_str)
        
        samples = []
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}
        
        # Format 1: images/ and transcripts/ (or labels/) folders
        images_dir = dataset_path_clean / 'images'
        transcripts_dir = dataset_path_clean / 'transcripts'
        labels_dir = dataset_path_clean / 'labels'
        
        # Try transcripts first, then labels
        text_dir = None
        if images_dir.exists() and transcripts_dir.exists():
            text_dir = transcripts_dir
            logger.info("Loading from images/ and transcripts/ folders")
        elif images_dir.exists() and labels_dir.exists():
            text_dir = labels_dir
            logger.info("Loading from images/ and labels/ folders")
        
        if text_dir is not None:
            for image_path in images_dir.iterdir():
                if image_path.suffix.lower() not in image_extensions:
                    continue
                
                # Find corresponding text file
                text_path = text_dir / f"{image_path.stem}.txt"
                
                if text_path.exists():
                    with open(text_path, 'r', encoding='utf-8') as f:
                        text = f.read().strip()
                    
                    if text:  # Only add if text is not empty
                        samples.append({
                            'image_path': str(image_path),
                            'text': text,
                            'metadata': {}
                        })
        
        # Format 2: All files in root directory (image + .txt pairs)
        elif dataset_path_clean.exists():
            logger.info("Loading from root directory (image + .txt pairs)")
            for image_path in dataset_path_clean.iterdir():
                if image_path.suffix.lower() not in image_extensions:
                    continue
                
                # Find corresponding .txt file
                transcript_path = image_path.with_suffix('.txt')
                
                if transcript_path.exists():
                    with open(transcript_path, 'r', encoding='utf-8') as f:
                        text = f.read().strip()
                    
                    samples.append({
                        'image_path': str(image_path),
                        'text': text,
                        'metadata': {}
                    })
        
        else:
            raise FileNotFoundError(
                f"Dataset directory not found: {dataset_path_clean}\n\n"
                f"Supported formats:\n"
                f"1. dataset/images/ + dataset/transcripts/ (or labels/)\n"
                f"2. dataset/ with image.jpg + image.txt pairs"
            )
        
        if len(samples) == 0:
            raise ValueError(
                f"No valid image-text pairs found in {dataset_path_clean}\n\n"
                f"Please ensure:\n"
                f"- Images have extensions: {', '.join(image_extensions)}\n"
                f"- Each image has a corresponding .txt file with the same name"
            )
        
        return samples
    
    def _split_dataset(
        self,
        samples: List[Dict[str, str]],
        split_ratios: Dict[str, float]
    ) -> Dict[str, List[Dict[str, str]]]:
        """Split dataset into train/val/test"""
        import random
        
        # Shuffle samples
        samples_copy = samples.copy()
        random.shuffle(samples_copy)
        
        total = len(samples_copy)
        train_size = int(total * split_ratios['train'])
        val_size = int(total * split_ratios['val'])
        
        splits = {
            'train': samples_copy[:train_size],
            'val': samples_copy[train_size:train_size + val_size],
            'test': samples_copy[train_size + val_size:]
        }
        
        logger.info(f"Split: train={len(splits['train'])}, val={len(splits['val'])}, test={len(splits['test'])}")
        
        return splits

    
    def validate_dataset(
        self,
        dataset: Dict[str, List[Dict[str, str]]],
        tokenizer: Optional[any] = None
    ) -> ValidationReport:
        """
        Validate dataset for training
        
        Args:
            dataset: Dataset splits
            tokenizer: Optional tokenizer for character validation
            
        Returns:
            ValidationReport with validation results
        """
        all_samples = []
        for split in dataset.values():
            all_samples.extend(split)
        
        total_samples = len(all_samples)
        valid_samples = 0
        missing_images = []
        missing_transcripts = []
        corrupted_images = []
        unsupported_chars = {}
        warnings = []
        
        for sample in all_samples:
            image_path = Path(sample['image_path'])
            text = sample['text']
            
            # Check image exists
            if not image_path.exists():
                missing_images.append(str(image_path))
                continue
            
            # Check text is not empty
            if not text or not text.strip():
                missing_transcripts.append(str(image_path))
                continue
            
            # Try to load image
            try:
                img = Image.open(image_path)
                img.verify()
                valid_samples += 1
            except Exception as e:
                corrupted_images.append(str(image_path))
                warnings.append(f"Corrupted image {image_path}: {str(e)}")
                continue
            
            # Check character support if tokenizer provided
            if tokenizer is not None:
                unsupported = self._check_unsupported_chars(text, tokenizer)
                if unsupported:
                    unsupported_chars[str(image_path)] = unsupported
        
        invalid_samples = total_samples - valid_samples
        
        report = ValidationReport(
            total_samples=total_samples,
            valid_samples=valid_samples,
            invalid_samples=invalid_samples,
            missing_images=missing_images,
            missing_transcripts=missing_transcripts,
            corrupted_images=corrupted_images,
            unsupported_chars=unsupported_chars,
            warnings=warnings
        )
        
        # Log summary
        logger.info(f"Validation: {valid_samples}/{total_samples} valid samples")
        if missing_images:
            logger.warning(f"Missing images: {len(missing_images)}")
        if corrupted_images:
            logger.error(f"Corrupted images: {len(corrupted_images)}")
        if unsupported_chars:
            logger.warning(f"Files with unsupported characters: {len(unsupported_chars)}")
        
        return report
    
    def _check_unsupported_chars(self, text: str, tokenizer: any) -> List[str]:
        """Check for characters not in tokenizer vocabulary"""
        unsupported = []
        vocab = set(tokenizer.get_vocab().keys()) if hasattr(tokenizer, 'get_vocab') else set()
        
        for char in set(text):
            if char not in vocab and char not in [' ', '\n', '\t']:
                unsupported.append(char)
        
        return unsupported

    
    def get_character_coverage(
        self,
        dataset: Dict[str, List[Dict[str, str]]],
        tokenizer: any
    ) -> CoverageReport:
        """
        Analyze character coverage in dataset
        
        Args:
            dataset: Dataset splits
            tokenizer: Tokenizer to check coverage against
            
        Returns:
            CoverageReport with coverage statistics
        """
        all_text = []
        for split in dataset.values():
            for sample in split:
                all_text.append(sample['text'])
        
        combined_text = ''.join(all_text)
        unique_chars = set(combined_text)
        
        # Count character frequency
        char_frequency = {}
        for char in combined_text:
            char_frequency[char] = char_frequency.get(char, 0) + 1
        
        # Check tokenizer support
        vocab = set(tokenizer.get_vocab().keys()) if hasattr(tokenizer, 'get_vocab') else set()
        supported_chars = unique_chars & vocab
        unsupported_chars = list(unique_chars - vocab - {' ', '\n', '\t'})
        
        coverage_percentage = (len(supported_chars) / len(unique_chars) * 100) if unique_chars else 0
        
        report = CoverageReport(
            total_chars=len(combined_text),
            unique_chars=len(unique_chars),
            supported_chars=len(supported_chars),
            unsupported_chars=unsupported_chars,
            coverage_percentage=coverage_percentage,
            char_frequency=char_frequency
        )
        
        logger.info(f"Character coverage: {coverage_percentage:.2f}%")
        if unsupported_chars:
            logger.warning(f"Unsupported characters: {unsupported_chars[:20]}")
        
        return report

    
    def create_dataloaders(
        self,
        dataset: Dict[str, List[Dict[str, str]]],
        tokenizer: any,
        preprocessor: any,
        augmentor: Optional[any] = None,
        batch_size: int = 4,
        num_workers: int = 4,
        max_length: int = 512
    ) -> Dict[str, DataLoader]:
        """
        Create PyTorch DataLoaders for train/val/test splits
        
        Args:
            dataset: Dataset splits
            tokenizer: Tokenizer instance
            preprocessor: Image preprocessor
            augmentor: Optional image augmentor (only for training)
            batch_size: Batch size
            num_workers: Number of data loading workers
            max_length: Maximum sequence length
            
        Returns:
            Dict with 'train', 'val', 'test' DataLoaders
        """
        from .ocr_dataset import OCRDataset, collate_fn
        
        dataloaders = {}
        
        for split_name, samples in dataset.items():
            is_training = (split_name == 'train')
            
            dataset_obj = OCRDataset(
                samples=samples,
                tokenizer=tokenizer,
                preprocessor=preprocessor,
                augmentor=augmentor if is_training else None,
                max_length=max_length,
                is_training=is_training
            )
            
            dataloaders[split_name] = DataLoader(
                dataset_obj,
                batch_size=batch_size,
                shuffle=is_training,
                num_workers=num_workers,
                collate_fn=collate_fn,
                pin_memory=True
            )
            
            logger.info(f"Created {split_name} DataLoader: {len(dataset_obj)} samples")
        
        return dataloaders
