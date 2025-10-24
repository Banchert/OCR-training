"""
Model Selector - เลือกโมเดลสำหรับ Fine-tune
รองรับ: โมเดลใหม่, โมเดลเดิม, โมเดลที่เพิ่ง fine-tune
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger('OCR.ModelSelector')


class ModelSelector:
    """จัดการการเลือกโมเดลสำหรับ Fine-tune"""
    
    def __init__(self, models_dir: str = "./models"):
        """
        Initialize ModelSelector
        
        Args:
            models_dir: โฟลเดอร์เก็บโมเดล
        """
        self.models_dir = Path(models_dir)
        self.lora_dir = self.models_dir / "lora_adapters"
        
        # สร้าง directories
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.lora_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("ModelSelector initialized")
    
    def get_available_base_models(self) -> List[Dict]:
        """
        ดึงรายการ base models ที่มี
        
        Returns:
            List ของ base model info
        """
        base_models = [
            {
                'id': 'Qwen/Qwen2-VL-2B-Instruct',
                'name': 'Qwen2-VL-2B (แนะนำ)',
                'description': 'โมเดล Vision-Language ขนาด 2B parameters',
                'size': '~4GB',
                'type': 'base',
                'recommended': True
            },
            {
                'id': 'Qwen/Qwen2-VL-7B-Instruct',
                'name': 'Qwen2-VL-7B',
                'description': 'โมเดล Vision-Language ขนาด 7B parameters (ต้องการ VRAM มาก)',
                'size': '~14GB',
                'type': 'base',
                'recommended': False
            },
            {
                'id': 'scb10x/typhoon-v1.5-instruct',
                'name': 'Typhoon v1.5',
                'description': 'โมเดลภาษาไทย (ไม่รองรับ Vision)',
                'size': '~8GB',
                'type': 'base',
                'recommended': False
            }
        ]
        
        return base_models
    
    def get_finetuned_models(self) -> List[Dict]:
        """
        ดึงรายการโมเดลที่ fine-tune แล้ว
        
        Returns:
            List ของ fine-tuned model info
        """
        finetuned_models = []
        
        try:
            if not self.lora_dir.exists():
                return []
            
            # สแกนโฟลเดอร์ lora_adapters
            for exp_dir in self.lora_dir.iterdir():
                if not exp_dir.is_dir() or exp_dir.name.startswith('.'):
                    continue
                
                # หา checkpoint folders
                checkpoint_dirs = [d for d in exp_dir.iterdir() 
                                 if d.is_dir() and d.name.startswith('checkpoint-')]
                
                if checkpoint_dirs:
                    # เรียงตาม checkpoint number
                    checkpoint_dirs.sort(key=lambda x: int(x.name.split('-')[1]))
                    latest_checkpoint = checkpoint_dirs[-1]
                    
                    # อ่านข้อมูลจาก trainer_state.json
                    trainer_state_file = latest_checkpoint / "trainer_state.json"
                    if trainer_state_file.exists():
                        try:
                            with open(trainer_state_file, 'r', encoding='utf-8') as f:
                                trainer_state = json.load(f)
                            
                            current_step = trainer_state.get('global_step', 0)
                            max_steps = trainer_state.get('max_steps', 0)
                            is_completed = current_step >= max_steps and max_steps > 0
                            
                            # ดึงข้อมูล loss
                            log_history = trainer_state.get('log_history', [])
                            latest_log = log_history[-1] if log_history else {}
                            train_loss = latest_log.get('loss', 0.0)
                            
                            # ดึงข้อมูล config
                            config_file = latest_checkpoint / "config.json"
                            base_model = "Unknown"
                            if config_file.exists():
                                with open(config_file, 'r', encoding='utf-8') as f:
                                    config = json.load(f)
                                    base_model = config.get('_name_or_path', 'Unknown')
                            
                            finetuned_models.append({
                                'id': str(latest_checkpoint),
                                'name': exp_dir.name,
                                'description': f'Fine-tuned model (Step {current_step}/{max_steps})',
                                'base_model': base_model,
                                'checkpoint_path': str(latest_checkpoint),
                                'type': 'finetuned',
                                'is_completed': is_completed,
                                'status': 'completed' if is_completed else 'incomplete',
                                'current_step': current_step,
                                'max_steps': max_steps,
                                'train_loss': train_loss,
                                'last_modified': datetime.fromtimestamp(
                                    latest_checkpoint.stat().st_mtime
                                ).strftime('%Y-%m-%d %H:%M:%S'),
                                'recommended': is_completed  # แนะนำถ้าเทรนเสร็จแล้ว
                            })
                            
                        except Exception as e:
                            logger.warning(f"Failed to read model info from {latest_checkpoint}: {e}")
            
            # เรียงตาม modification time (ใหม่สุดก่อน)
            finetuned_models.sort(key=lambda x: x['last_modified'], reverse=True)
            
        except Exception as e:
            logger.error(f"Failed to get finetuned models: {e}")
        
        return finetuned_models
    
    def get_all_models(self) -> Dict[str, List[Dict]]:
        """
        ดึงรายการโมเดลทั้งหมด
        
        Returns:
            Dict แยกตาม type: {'base': [...], 'finetuned': [...]}
        """
        return {
            'base': self.get_available_base_models(),
            'finetuned': self.get_finetuned_models()
        }
    
    def get_model_info(self, model_id: str) -> Optional[Dict]:
        """
        ดึงข้อมูลโมเดลจาก ID
        
        Args:
            model_id: ID ของโมเดล
            
        Returns:
            Dict ของข้อมูลโมเดล หรือ None
        """
        all_models = self.get_all_models()
        
        # ค้นหาใน base models
        for model in all_models['base']:
            if model['id'] == model_id:
                return model
        
        # ค้นหาใน finetuned models
        for model in all_models['finetuned']:
            if model['id'] == model_id or model['checkpoint_path'] == model_id:
                return model
        
        return None
    
    def format_model_choices(self) -> Tuple[List[str], Dict[str, str]]:
        """
        จัดรูปแบบ choices สำหรับ Gradio Dropdown
        
        Returns:
            (choices, mapping) - choices สำหรับแสดง, mapping จาก choice -> model_id
        """
        all_models = self.get_all_models()
        choices = []
        mapping = {}
        
        # Base Models
        choices.append("=== 🆕 โมเดลใหม่ (Base Models) ===")
        for model in all_models['base']:
            label = f"{'⭐ ' if model.get('recommended') else ''}{model['name']} - {model['description']}"
            choices.append(label)
            mapping[label] = model['id']
        
        # Fine-tuned Models
        if all_models['finetuned']:
            choices.append("=== 🔬 โมเดลที่ Fine-tune แล้ว ===")
            for model in all_models['finetuned']:
                status_icon = "✅" if model['is_completed'] else "⚠️"
                label = f"{status_icon} {model['name']} - {model['description']} ({model['last_modified']})"
                choices.append(label)
                mapping[label] = model['checkpoint_path']
        
        return choices, mapping
    
    def get_recommended_model(self) -> str:
        """
        ดึงโมเดลที่แนะนำ
        
        Returns:
            model_id ของโมเดลที่แนะนำ
        """
        all_models = self.get_all_models()
        
        # ถ้ามี fine-tuned model ที่เสร็จแล้ว ให้แนะนำตัวล่าสุด
        completed_models = [m for m in all_models['finetuned'] if m['is_completed']]
        if completed_models:
            return completed_models[0]['checkpoint_path']
        
        # ถ้าไม่มี ให้แนะนำ base model
        for model in all_models['base']:
            if model.get('recommended'):
                return model['id']
        
        # default
        return 'Qwen/Qwen2-VL-2B-Instruct'
    
    def validate_model(self, model_id: str) -> Tuple[bool, str]:
        """
        ตรวจสอบว่าโมเดลใช้งานได้หรือไม่
        
        Args:
            model_id: ID ของโมเดล
            
        Returns:
            (is_valid, message)
        """
        model_info = self.get_model_info(model_id)
        
        if not model_info:
            return False, f"Model not found: {model_id}"
        
        # ถ้าเป็น base model ให้ผ่านเลย
        if model_info['type'] == 'base':
            return True, f"Base model: {model_info['name']}"
        
        # ถ้าเป็น finetuned model ให้ตรวจสอบว่าไฟล์มีอยู่
        if model_info['type'] == 'finetuned':
            checkpoint_path = Path(model_info['checkpoint_path'])
            if not checkpoint_path.exists():
                return False, f"Checkpoint not found: {checkpoint_path}"
            
            # ตรวจสอบไฟล์ที่จำเป็น
            required_files = ['config.json', 'adapter_config.json']
            missing_files = []
            for file_name in required_files:
                if not (checkpoint_path / file_name).exists():
                    missing_files.append(file_name)
            
            if missing_files:
                return False, f"Missing files: {missing_files}"
            
            status = "completed" if model_info['is_completed'] else "incomplete"
            return True, f"Fine-tuned model ({status}): {model_info['name']}"
        
        return False, "Unknown model type"


if __name__ == "__main__":
    # ทดสอบ ModelSelector
    import sys
    sys.path.append('.')
    from src.utils import setup_logging
    
    setup_logging()
    
    print("Testing ModelSelector...")
    
    selector = ModelSelector()
    
    # ทดสอบ get all models
    all_models = selector.get_all_models()
    print(f"\n=== Base Models ({len(all_models['base'])}) ===")
    for model in all_models['base']:
        print(f"  - {model['name']}: {model['description']}")
    
    print(f"\n=== Fine-tuned Models ({len(all_models['finetuned'])}) ===")
    for model in all_models['finetuned']:
        print(f"  - {model['name']}: {model['description']}")
        print(f"    Status: {model['status']}, Loss: {model['train_loss']:.4f}")
    
    # ทดสอบ format choices
    choices, mapping = selector.format_model_choices()
    print(f"\n=== Dropdown Choices ({len(choices)}) ===")
    for choice in choices:
        print(f"  {choice}")
    
    # ทดสอบ recommended model
    recommended = selector.get_recommended_model()
    print(f"\n=== Recommended Model ===")
    print(f"  {recommended}")
    
    print("\nModelSelector test completed!")
