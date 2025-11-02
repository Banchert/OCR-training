"""Model registry for tracking trained models"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class ModelRegistry:
    """Registry for managing trained models"""
    
    def __init__(self, registry_path: str = "./model_registry.json"):
        self.registry_path = Path(registry_path)
        self.models = self._load_registry()
    
    def _load_registry(self) -> Dict:
        """Load registry from disk"""
        if self.registry_path.exists():
            with open(self.registry_path, 'r') as f:
                return json.load(f)
        return {'models': []}
    
    def _save_registry(self) -> None:
        """Save registry to disk"""
        with open(self.registry_path, 'w') as f:
            json.dump(self.models, f, indent=2)
    
    def register_model(self, model_info: Dict) -> str:
        """Register a new model"""
        model_id = f"model_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        model_info['id'] = model_id
        model_info['created_at'] = datetime.now().isoformat()
        
        self.models['models'].append(model_info)
        self._save_registry()
        
        logger.info(f"Registered model: {model_id}")
        return model_id
    
    def list_models(self, filter_criteria: Optional[Dict] = None) -> List[Dict]:
        """List all models"""
        models = self.models['models']
        
        if filter_criteria:
            if 'model_type' in filter_criteria:
                models = [m for m in models if m.get('model_type') == filter_criteria['model_type']]
        
        return models
    
    def get_model_info(self, model_id: str) -> Optional[Dict]:
        """Get model information"""
        for model in self.models['models']:
            if model['id'] == model_id:
                return model
        return None
    
    def delete_model(self, model_id: str, delete_files: bool = False) -> bool:
        """Delete model from registry"""
        for i, model in enumerate(self.models['models']):
            if model['id'] == model_id:
                if delete_files and 'checkpoint_path' in model:
                    path = Path(model['checkpoint_path'])
                    if path.exists():
                        import shutil
                        shutil.rmtree(path)
                
                self.models['models'].pop(i)
                self._save_registry()
                logger.info(f"Deleted model: {model_id}")
                return True
        
        return False
