"""Tokenizer management and extension"""

import logging
from pathlib import Path
from typing import List, Optional, Union
from transformers import AutoTokenizer
import json

logger = logging.getLogger(__name__)


class TokenizerManager:
    """Manages tokenizer loading, extension, and saving"""
    
    def __init__(self):
        self.tokenizer = None
        self.model_type = None
        self.original_vocab_size = 0
    
    def load_base_tokenizer(self, model_name: str, model_type: str) -> any:
        """
        Load base tokenizer from Hugging Face
        
        Args:
            model_name: Model name or path
            model_type: "deepseek-ocr" or "qwen-vl"
            
        Returns:
            Loaded tokenizer
        """
        logger.info(f"Loading tokenizer for {model_type} from {model_name}")
        
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(
                model_name,
                trust_remote_code=True
            )
            self.model_type = model_type
            self.original_vocab_size = len(self.tokenizer)
            
            logger.info(f"Loaded tokenizer with vocab size: {self.original_vocab_size}")
            
            return self.tokenizer
            
        except Exception as e:
            logger.error(f"Failed to load tokenizer: {e}")
            raise
    
    def extend_tokenizer(
        self,
        vocab_file: Optional[str] = None,
        tokens: Optional[List[str]] = None
    ) -> int:
        """
        Extend tokenizer with custom vocabulary
        
        Args:
            vocab_file: Path to vocabulary file (text or JSON)
            tokens: List of tokens to add
            
        Returns:
            Number of tokens added
        """
        if self.tokenizer is None:
            raise ValueError("Tokenizer not loaded. Call load_base_tokenizer first.")
        
        new_tokens = []
        
        # Load from file if provided
        if vocab_file:
            new_tokens.extend(self._load_vocab_file(vocab_file))
        
        # Add tokens from list if provided
        if tokens:
            new_tokens.extend(tokens)
        
        # Remove duplicates and existing tokens
        existing_vocab = set(self.tokenizer.get_vocab().keys())
        new_tokens = [t for t in set(new_tokens) if t not in existing_vocab]
        
        if not new_tokens:
            logger.info("No new tokens to add")
            return 0
        
        # Add tokens to tokenizer
        num_added = self.tokenizer.add_tokens(new_tokens)
        
        logger.info(f"Added {num_added} new tokens to tokenizer")
        logger.info(f"New vocab size: {len(self.tokenizer)}")
        
        return num_added

    
    def _load_vocab_file(self, vocab_file: str) -> List[str]:
        """Load vocabulary from file"""
        vocab_path = Path(vocab_file)
        
        if not vocab_path.exists():
            raise FileNotFoundError(f"Vocabulary file not found: {vocab_file}")
        
        tokens = []
        
        if vocab_path.suffix == '.json':
            with open(vocab_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    tokens = data
                elif isinstance(data, dict):
                    tokens = list(data.keys())
        else:
            # Text file, one token per line
            with open(vocab_path, 'r', encoding='utf-8') as f:
                tokens = [line.strip() for line in f if line.strip()]
        
        logger.info(f"Loaded {len(tokens)} tokens from {vocab_file}")
        return tokens
    
    def save_tokenizer(self, output_dir: str) -> None:
        """
        Save tokenizer to directory
        
        Args:
            output_dir: Directory to save tokenizer
        """
        if self.tokenizer is None:
            raise ValueError("No tokenizer to save")
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        self.tokenizer.save_pretrained(output_dir)
        
        # Save metadata
        metadata = {
            'model_type': self.model_type,
            'original_vocab_size': self.original_vocab_size,
            'current_vocab_size': len(self.tokenizer),
            'tokens_added': len(self.tokenizer) - self.original_vocab_size
        }
        
        with open(output_path / 'tokenizer_metadata.json', 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved tokenizer to {output_dir}")
    
    def load_tokenizer(self, tokenizer_dir: str) -> any:
        """
        Load tokenizer from directory
        
        Args:
            tokenizer_dir: Directory containing saved tokenizer
            
        Returns:
            Loaded tokenizer
        """
        tokenizer_path = Path(tokenizer_dir)
        
        if not tokenizer_path.exists():
            raise FileNotFoundError(f"Tokenizer directory not found: {tokenizer_dir}")
        
        self.tokenizer = AutoTokenizer.from_pretrained(
            tokenizer_dir,
            trust_remote_code=True
        )
        
        # Load metadata if available
        metadata_path = tokenizer_path / 'tokenizer_metadata.json'
        if metadata_path.exists():
            with open(metadata_path, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
                self.model_type = metadata.get('model_type')
                self.original_vocab_size = metadata.get('original_vocab_size', len(self.tokenizer))
        
        logger.info(f"Loaded tokenizer from {tokenizer_dir}")
        return self.tokenizer
    
    def validate_tokenizer_coverage(
        self,
        texts: List[str]
    ) -> dict:
        """
        Validate tokenizer coverage for given texts
        
        Args:
            texts: List of texts to check
            
        Returns:
            Dict with coverage statistics
        """
        if self.tokenizer is None:
            raise ValueError("Tokenizer not loaded")
        
        all_chars = set(''.join(texts))
        vocab = set(self.tokenizer.get_vocab().keys())
        
        supported = all_chars & vocab
        unsupported = all_chars - vocab - {' ', '\n', '\t', '\r'}
        
        coverage = len(supported) / len(all_chars) * 100 if all_chars else 0
        
        result = {
            'total_unique_chars': len(all_chars),
            'supported_chars': len(supported),
            'unsupported_chars': list(unsupported),
            'coverage_percentage': coverage
        }
        
        if unsupported:
            logger.warning(f"Unsupported characters found: {list(unsupported)[:20]}")
        
        return result
