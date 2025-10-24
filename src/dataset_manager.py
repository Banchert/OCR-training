"""
Dataset Manager for loading, validating, and processing OCR datasets
"""

import os
import pickle
import hashlib
import json
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, field
import logging
from PIL import Image
import numpy as np
from tqdm import tqdm
import torch
from torch.utils.data import Dataset
import albumentations as A
from albumentations.pytorch import ToTensorV2

logger = logging.getLogger('OCR.DatasetManager')


@dataclass
class DatasetItem:
    """Single dataset item with image and label (supports Rich Metadata)"""
    image_path: str
    label_path: str
    text: str
    language: str = "unknown"
    # Rich Metadata fields (optional)
    metadata_path: Optional[str] = None
    font: Optional[str] = None
    style: Optional[str] = None
    test_mode: bool = False
    generated_at: Optional[str] = None
    metadata: Optional[Dict] = None  # Store full metadata
    
    def __post_init__(self):
        """Validate paths exist"""
        if not os.path.exists(self.image_path):
            raise FileNotFoundError(f"Image not found: {self.image_path}")
        if not os.path.exists(self.label_path):
            raise FileNotFoundError(f"Label not found: {self.label_path}")
        
        # If metadata_path exists, validate it
        if self.metadata_path and not os.path.exists(self.metadata_path):
            logger.warning(f"Metadata file not found: {self.metadata_path}")
            self.metadata_path = None


@dataclass
class ValidationResult:
    """Dataset validation results"""
    valid_pairs: int
    missing_images: List[str]
    missing_labels: List[str]
    corrupted_files: List[str]
    total_size_gb: float
    avg_text_length: float
    language_distribution: Dict[str, int]


class DatasetManager:
    """Manages OCR dataset loading, validation, and preprocessing"""
    
    # Language Unicode ranges
    LANGUAGE_RANGES = {
        'lao': (0x0E80, 0x0EFF),
        'thai': (0x0E00, 0x0E7F),
        'english': (0x0041, 0x007A),
    }
    
    def __init__(self, cache_dir: str = 'cache'):
        """
        Initialize DatasetManager
        
        Args:
            cache_dir: Directory for caching dataset metadata
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"DatasetManager initialized with cache_dir: {cache_dir}")
    
    def load_dataset(self, dataset_path: str, use_cache: bool = True) -> List[DatasetItem]:
        """
        Load dataset from directory
        
        Args:
            dataset_path: Path to dataset folder
            use_cache: Whether to use cached metadata
        
        Returns:
            List of DatasetItem objects
        """
        dataset_path = Path(dataset_path)
        if not dataset_path.exists():
            raise FileNotFoundError(f"Dataset path not found: {dataset_path}")
        
        logger.info(f"Loading dataset from: {dataset_path}")
        
        # Check cache
        cache_file = self._get_cache_file(dataset_path)
        if use_cache and cache_file.exists():
            logger.info("Loading from cache...")
            try:
                with open(cache_file, 'rb') as f:
                    items = pickle.load(f)
                logger.info(f"Loaded {len(items)} items from cache")
                return items
            except Exception as e:
                logger.warning(f"Failed to load cache: {e}")
        
        # Scan directory for images and labels
        items = self._scan_directory(dataset_path)
        
        # Cache the results
        if use_cache:
            self._save_cache(cache_file, items)
        
        logger.info(f"Loaded {len(items)} dataset items")
        return items
    
    def _scan_directory(self, dataset_path: Path) -> List[DatasetItem]:
        """Scan directory and match image-label pairs (supports Rich Metadata)"""
        items = []
        
        # Check for subfolder structure (images/, labels/, metadata/)
        images_dir = dataset_path / 'images'
        labels_dir = dataset_path / 'labels'
        metadata_dir = dataset_path / 'metadata'
        
        has_metadata = metadata_dir.exists()
        if has_metadata:
            logger.info("Found metadata/ directory - Rich Metadata support enabled")
        
        if images_dir.exists() and labels_dir.exists():
            logger.info("Found images/ and labels/ subdirectories")
            # Support PNG, JPG, JPEG formats
            image_files = (
                list(images_dir.glob('*.png')) + 
                list(images_dir.glob('*.jpg')) + 
                list(images_dir.glob('*.jpeg')) +
                list(images_dir.glob('*.PNG')) +
                list(images_dir.glob('*.JPG')) +
                list(images_dir.glob('*.JPEG'))
            )
        else:
            logger.info("Scanning flat directory structure")
            # Support PNG, JPG, JPEG formats (case-insensitive)
            image_files = (
                list(dataset_path.glob('*.png')) + 
                list(dataset_path.glob('*.jpg')) + 
                list(dataset_path.glob('*.jpeg')) +
                list(dataset_path.glob('*.PNG')) +
                list(dataset_path.glob('*.JPG')) +
                list(dataset_path.glob('*.JPEG'))
            )
            images_dir = dataset_path
            labels_dir = dataset_path
            metadata_dir = dataset_path
        
        # Match image-label pairs (with optional metadata)
        for image_path in tqdm(image_files, desc="Scanning dataset"):
            # Find corresponding label file
            label_path = labels_dir / f"{image_path.stem}.txt"
            
            if not label_path.exists():
                logger.warning(f"Missing label for: {image_path.name}")
                continue
            
            # Find corresponding metadata file (if exists)
            metadata_path = metadata_dir / f"{image_path.stem}.json"
            
            # Read label text and metadata
            try:
                # Read label (support both plain text and JSON format)
                text, metadata = self._read_label_with_metadata(label_path, metadata_path)
                
                if not text:
                    logger.warning(f"Empty label: {label_path.name}")
                    continue
                
                # Detect language
                language = self.detect_language(text)
                
                # Create DatasetItem with metadata
                items.append(DatasetItem(
                    image_path=str(image_path),
                    label_path=str(label_path),
                    text=text,
                    language=language,
                    metadata_path=str(metadata_path) if metadata_path.exists() else None,
                    font=metadata.get('font') if metadata else None,
                    style=metadata.get('style') if metadata else None,
                    test_mode=metadata.get('test_mode', False) if metadata else False,
                    generated_at=metadata.get('generated_at') if metadata else None,
                    metadata=metadata
                ))
            except Exception as e:
                logger.error(f"Error reading label {label_path}: {e}")
                continue
        
        return items
    
    def validate_dataset(self, items: List[DatasetItem]) -> ValidationResult:
        """
        Validate dataset integrity
        
        Args:
            items: List of dataset items
        
        Returns:
            ValidationResult with statistics
        """
        logger.info("Validating dataset...")
        
        valid_pairs = 0
        missing_images = []
        missing_labels = []
        corrupted_files = []
        total_size = 0
        text_lengths = []
        language_dist = {}
        
        for item in tqdm(items, desc="Validating"):
            # Check if files exist
            if not os.path.exists(item.image_path):
                missing_images.append(item.image_path)
                continue
            
            if not os.path.exists(item.label_path):
                missing_labels.append(item.label_path)
                continue
            
            # Try to load image
            try:
                img = Image.open(item.image_path)
                img.verify()  # Verify it's a valid image
                total_size += os.path.getsize(item.image_path)
                valid_pairs += 1
            except Exception as e:
                logger.error(f"Corrupted image {item.image_path}: {e}")
                corrupted_files.append(item.image_path)
                continue
            
            # Track text length and language
            text_lengths.append(len(item.text))
            language_dist[item.language] = language_dist.get(item.language, 0) + 1
        
        avg_text_length = np.mean(text_lengths) if text_lengths else 0
        total_size_gb = total_size / (1024**3)
        
        result = ValidationResult(
            valid_pairs=valid_pairs,
            missing_images=missing_images,
            missing_labels=missing_labels,
            corrupted_files=corrupted_files,
            total_size_gb=total_size_gb,
            avg_text_length=avg_text_length,
            language_distribution=language_dist
        )
        
        logger.info(f"Validation complete: {valid_pairs} valid pairs")
        return result
    
    def split_dataset(
        self,
        items: List[DatasetItem],
        train_ratio: float = 0.8,
        val_ratio: float = 0.1,
        test_ratio: float = 0.1,
        random_seed: int = 42
    ) -> Tuple[List[DatasetItem], List[DatasetItem], List[DatasetItem]]:
        """
        Split dataset into train/val/test sets
        
        Args:
            items: List of dataset items
            train_ratio: Ratio for training set
            val_ratio: Ratio for validation set
            test_ratio: Ratio for test set
            random_seed: Random seed for reproducibility
        
        Returns:
            Tuple of (train_items, val_items, test_items)
        """
        assert abs(train_ratio + val_ratio + test_ratio - 1.0) < 1e-6, \
            "Ratios must sum to 1.0"
        
        # Shuffle with seed
        np.random.seed(random_seed)
        indices = np.random.permutation(len(items))
        
        # Calculate split points
        n_train = int(len(items) * train_ratio)
        n_val = int(len(items) * val_ratio)
        
        # Split
        train_items = [items[i] for i in indices[:n_train]]
        val_items = [items[i] for i in indices[n_train:n_train+n_val]]
        test_items = [items[i] for i in indices[n_train+n_val:]]
        
        logger.info(f"Dataset split: {len(train_items)} train, {len(val_items)} val, {len(test_items)} test")
        
        return train_items, val_items, test_items
    
    def get_statistics(self, items: List[DatasetItem]) -> Dict:
        """
        Get dataset statistics
        
        Args:
            items: List of dataset items
            
        Returns:
            Dictionary with statistics
        """
        total_size = 0
        text_lengths = []
        languages = {}
        
        for item in items:
            if os.path.exists(item.image_path):
                total_size += os.path.getsize(item.image_path)
            text_lengths.append(len(item.text))
            languages[item.language] = languages.get(item.language, 0) + 1
        
        return {
            'total_samples': len(items),
            'valid_pairs': len(items),
            'total_size_gb': total_size / (1024**3),
            'avg_text_length': np.mean(text_lengths) if text_lengths else 0,
            'languages': languages
        }
    
    def _read_label_with_metadata(self, label_path: Path, metadata_path: Path) -> Tuple[str, Optional[Dict]]:
        """
        Read label text and metadata (supports Rich Metadata)
        
        Args:
            label_path: Path to label file (.txt)
            metadata_path: Path to metadata file (.json)
        
        Returns:
            Tuple of (text, metadata_dict)
        """
        text = None
        metadata = None
        
        # Try to read label file
        try:
            with open(label_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            # Check if label file contains JSON
            if content.startswith('{') and content.endswith('}'):
                try:
                    # Label file is JSON format with metadata
                    data = json.loads(content)
                    text = data.get('text', '')
                    metadata = data
                    logger.debug(f"Loaded metadata from label file: {label_path.name}")
                except json.JSONDecodeError:
                    # Not valid JSON, treat as plain text
                    text = content
            else:
                # Plain text label
                text = content
        except Exception as e:
            logger.error(f"Error reading label file {label_path}: {e}")
            return "", None
        
        # Try to read separate metadata file if exists
        if metadata_path.exists() and not metadata:
            try:
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                    # If text is in metadata, use it
                    if 'text' in metadata and not text:
                        text = metadata['text']
                    logger.debug(f"Loaded metadata from separate file: {metadata_path.name}")
            except Exception as e:
                logger.warning(f"Error reading metadata file {metadata_path}: {e}")
        
        return text, metadata
    
    def detect_language(self, text: str) -> str:
        """
        Detect language from text using Unicode ranges
        
        Args:
            text: Input text
        
        Returns:
            Detected language name
        """
        if not text:
            return "unknown"
        
        # Count characters in each language range
        lang_counts = {lang: 0 for lang in self.LANGUAGE_RANGES}
        
        for char in text:
            code = ord(char)
            for lang, (start, end) in self.LANGUAGE_RANGES.items():
                if start <= code <= end:
                    lang_counts[lang] += 1
                    break
        
        # Return language with most characters
        if sum(lang_counts.values()) == 0:
            return "unknown"
        
        return max(lang_counts, key=lang_counts.get)
    
    def get_metadata_statistics(self, items: List[DatasetItem]) -> Dict:
        """
        Get statistics about metadata in dataset
        
        Args:
            items: List of dataset items
        
        Returns:
            Dictionary with metadata statistics
        """
        stats = {
            'total_items': len(items),
            'items_with_metadata': 0,
            'fonts': {},
            'styles': {},
            'test_mode_count': 0,
            'metadata_fields': set()
        }
        
        for item in items:
            if item.metadata:
                stats['items_with_metadata'] += 1
                
                # Count fonts
                if item.font:
                    stats['fonts'][item.font] = stats['fonts'].get(item.font, 0) + 1
                
                # Count styles
                if item.style:
                    stats['styles'][item.style] = stats['styles'].get(item.style, 0) + 1
                
                # Count test mode
                if item.test_mode:
                    stats['test_mode_count'] += 1
                
                # Track all metadata fields
                stats['metadata_fields'].update(item.metadata.keys())
        
        stats['metadata_fields'] = list(stats['metadata_fields'])
        stats['metadata_coverage'] = (stats['items_with_metadata'] / stats['total_items'] * 100) if stats['total_items'] > 0 else 0
        
        return stats
    
    def _get_cache_file(self, dataset_path: Path) -> Path:
        """Generate cache filename based on dataset path"""
        path_hash = hashlib.md5(str(dataset_path).encode()).hexdigest()
        return self.cache_dir / f"dataset_{path_hash}.pkl"
    
    def _save_cache(self, cache_file: Path, items: List[DatasetItem]):
        """Save dataset items to cache"""
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(items, f)
            logger.info(f"Saved cache: {cache_file}")
        except Exception as e:
            logger.warning(f"Failed to save cache: {e}")


class OCRDataset(Dataset):
    """PyTorch Dataset for OCR training"""
    
    def __init__(
        self,
        items: List[DatasetItem],
        processor,
        max_length: int = 512,
        augment: bool = False
    ):
        """
        Initialize OCR Dataset
        
        Args:
            items: List of dataset items
            processor: Image processor/tokenizer
            max_length: Maximum sequence length
            augment: Whether to apply data augmentation
        """
        self.items = items
        self.processor = processor
        self.max_length = max_length
        self.augment = augment
        
        # Setup augmentation pipeline
        if augment:
            self.transform = A.Compose([
                A.Rotate(limit=5, p=0.5),
                A.RandomBrightnessContrast(brightness_limit=0.2, contrast_limit=0.2, p=0.5),
                A.GaussNoise(var_limit=(10.0, 50.0), p=0.3),
            ])
        else:
            self.transform = None
    
    def __len__(self) -> int:
        return len(self.items)
    
    def __getitem__(self, idx: int) -> Dict:
        item = self.items[idx]
        
        # Load image
        image = Image.open(item.image_path).convert('RGB')
        
        # Apply augmentation if enabled
        if self.transform:
            image_np = np.array(image)
            augmented = self.transform(image=image_np)
            image = Image.fromarray(augmented['image'])
        
        # Process with processor (will be implemented with actual model)
        # For now, return basic dict
        return {
            'image': image,
            'text': item.text,
            'image_path': item.image_path
        }
