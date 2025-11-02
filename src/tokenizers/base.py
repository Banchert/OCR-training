"""Base abstract class for tokenizers"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union


class BaseTokenizer(ABC):
    """Abstract base class for tokenizer wrappers"""
    
    def __init__(self, tokenizer: Any):
        self.tokenizer = tokenizer
        self._vocab_size = len(tokenizer) if hasattr(tokenizer, '__len__') else 0
    
    @abstractmethod
    def encode(
        self,
        text: Union[str, List[str]],
        add_special_tokens: bool = True,
        max_length: Optional[int] = None,
        padding: bool = False,
        truncation: bool = False
    ) -> Dict[str, Any]:
        """Encode text to token IDs"""
        pass
    
    @abstractmethod
    def decode(
        self,
        token_ids: Union[List[int], List[List[int]]],
        skip_special_tokens: bool = True
    ) -> Union[str, List[str]]:
        """Decode token IDs to text"""
        pass
    
    @abstractmethod
    def add_tokens(self, tokens: List[str]) -> int:
        """Add new tokens to vocabulary"""
        pass
    
    @abstractmethod
    def save(self, path: str) -> None:
        """Save tokenizer to disk"""
        pass
    
    @abstractmethod
    def load(self, path: str) -> None:
        """Load tokenizer from disk"""
        pass
    
    @property
    def vocab_size(self) -> int:
        """Get vocabulary size"""
        return self._vocab_size
    
    def __len__(self) -> int:
        return self.vocab_size
