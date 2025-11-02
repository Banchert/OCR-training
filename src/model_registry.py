#!/usr/bin/env python3
"""
🎯 Model Registry - จัดการและค้นหาโมเดลทั้งหมดในระบบ
รองรับ DeepSeek-OCR และโมเดลอื่นๆ สำหรับ UI dropdown
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
import logging

logger = logging.getLogger('OCR.ModelRegistry')

@dataclass
class ModelEntry:
    """ข้อมูลโมเดลสำหรับ UI"""
    id: str                    # ID สำหรับ UI (เช่น "deepseek-ai/DeepSeek-OCR")
    display_name: str          # ชื่อแสดงใน UI (เช่น "DeepSeek-OCR (Official)")
    model_type: str           # ประเภท: "deepseek-ocr", "qwen2-vl", "other"
    local_path: str           # path ในเครื่อง
    size_gb: float            # ขนาดไฟล์
    status: str               # "available", "downloading", "error"
    architecture: str         # สถาปัตยกรรม
    description: str          # คำอธิบาย
    recommended: bool = False # แนะนำหรือไม่
    ready_for_training: bool = False  # พร้อม training หรือไม่

class ModelRegistry:
    """จัดการรายการโมเดลทั้งหมดในระบบ"""
    
    def __init__(self, models_dir: str = "./models"):
        """
        Initialize Model Registry
        
        Args:
            models_dir: โฟลเดอร์หลักของโมเดล
        """
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(parents=True, exist_ok=True)
        
        # Registry file
        self.registry_file = self.models_dir / "model_registry.json"
        
        # Built-in models (ที่รองรับ)
        self.builtin_models = {
            "Qwen/Qwen2-VL-2B-Instruct": {
                "display_name": "Qwen2-VL-2B-Instruct",
                "model_type": "qwen2-vl",
                "architecture": "Vision2Seq",
                "description": "Vision-language model for OCR fine-tuning",
                "recommended": True
            }
        }
        
        logger.info(f"ModelRegistry initialized with models_dir: {models_dir}")
    
    def scan_local_models(self) -> List[ModelEntry]:
        """
        สแกนหาโมเดลที่มีในเครื่อง
        
        Returns:
            รายการโมเดลที่พบ
        """
        models = []
        
        # 1. สแกน DeepSeek models
        deepseek_dir = self.models_dir / "deepseek_models"
        if deepseek_dir.exists():
            models.extend(self._scan_deepseek_models(deepseek_dir))
        
        # 2. สแกน Qwen models
        models.extend(self._scan_qwen_models())
        
        # 3. สแกน models อื่นๆ
        models.extend(self._scan_other_models())
        
        logger.info(f"Found {len(models)} local models")
        return models
    
    def _scan_deepseek_models(self, deepseek_dir: Path) -> List[ModelEntry]:
        """สแกน DeepSeek-OCR models"""
        models = []
        
        for model_dir in deepseek_dir.iterdir():
            if not model_dir.is_dir():
                continue
                
            # ตรวจสอบไฟล์สำคัญ
            config_file = model_dir / "config.json"
            weights_file = model_dir / "model-00001-of-000001.safetensors"
            info_file = model_dir / "download_info.json"
            
            if not config_file.exists():
                continue
            
            # อ่านข้อมูล
            model_info = {}
            if info_file.exists():
                try:
                    with open(info_file, 'r', encoding='utf-8') as f:
                        model_info = json.load(f)
                except:
                    pass
            
            # คำนวณขนาด
            size_gb = self._calculate_size(model_dir)
            
            # สร้าง ModelEntry
            if "deepseek-ai" in model_dir.name:
                model_id = "deepseek-ai/DeepSeek-OCR"
                display_name = "🔥 DeepSeek-OCR (Official)"
                description = "Official DeepSeek-OCR model - High accuracy for complex documents"
            elif "kp-forks" in model_dir.name:
                model_id = "kp-forks/DeepSeek-OCR"
                display_name = "🔧 DeepSeek-OCR (KP-Fork)"
                description = "Community fork of DeepSeek-OCR with optimizations"
            else:
                model_id = f"local/{model_dir.name}"
                display_name = f"DeepSeek-OCR ({model_dir.name})"
                description = "Local DeepSeek-OCR model"
            
            # ตรวจสอบสถานะ
            has_weights = weights_file.exists()
            ready_for_training = has_weights and config_file.exists()
            
            model_entry = ModelEntry(
                id=model_id,
                display_name=display_name,
                model_type="deepseek-ocr",
                local_path=str(model_dir),
                size_gb=size_gb,
                status="available" if ready_for_training else "incomplete",
                architecture="DeepSeek-V2",
                description=description,
                recommended=False,  # DeepSeek ยังไม่ stable
                ready_for_training=ready_for_training
            )
            
            models.append(model_entry)
            logger.info(f"Found DeepSeek model: {display_name} ({size_gb:.2f} GB)")
        
        return models
    
    def _scan_qwen_models(self) -> List[ModelEntry]:
        """สแกน Qwen models"""
        models = []
        
        for model_id, info in self.builtin_models.items():
            # ตรวจสอบว่ามีในเครื่องหรือไม่
            local_path = self.models_dir / model_id.replace('/', '_')
            
            if local_path.exists() and (local_path / "config.json").exists():
                size_gb = self._calculate_size(local_path)
                status = "available"
                ready = True
            else:
                size_gb = 0.0
                status = "not_downloaded"
                ready = False
            
            model_entry = ModelEntry(
                id=model_id,
                display_name=info["display_name"],
                model_type=info["model_type"],
                local_path=str(local_path),
                size_gb=size_gb,
                status=status,
                architecture=info["architecture"],
                description=info["description"],
                recommended=info["recommended"],
                ready_for_training=ready
            )
            
            models.append(model_entry)
        
        return models
    
    def _scan_other_models(self) -> List[ModelEntry]:
        """สแกนโมเดลอื่นๆ"""
        models = []
        
        # สแกนโฟลเดอร์อื่นๆ ใน models directory
        for item in self.models_dir.iterdir():
            if not item.is_dir() or item.name in ["deepseek_models"]:
                continue
            
            # ข้าม builtin models
            if any(builtin.replace('/', '_') == item.name for builtin in self.builtin_models.keys()):
                continue
            
            config_file = item / "config.json"
            if config_file.exists():
                size_gb = self._calculate_size(item)
                
                model_entry = ModelEntry(
                    id=f"local/{item.name}",
                    display_name=f"📁 {item.name}",
                    model_type="other",
                    local_path=str(item),
                    size_gb=size_gb,
                    status="available",
                    architecture="Unknown",
                    description=f"Local model: {item.name}",
                    recommended=False,
                    ready_for_training=True
                )
                
                models.append(model_entry)
        
        return models
    
    def _calculate_size(self, path: Path) -> float:
        """คำนวณขนาดโฟลเดอร์ใน GB"""
        total_size = 0
        try:
            for file_path in path.rglob('*'):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
        except:
            pass
        return round(total_size / (1024**3), 2)
    
    def get_available_models(self) -> List[Dict]:
        """
        ดึงรายการโมเดลสำหรับ UI dropdown
        
        Returns:
            รายการโมเดลในรูปแบบ dict
        """
        models = self.scan_local_models()
        
        # เรียงลำดับ: recommended -> available -> not_downloaded
        def sort_key(model):
            if model.recommended and model.status == "available":
                return (0, model.display_name)
            elif model.status == "available":
                return (1, model.display_name)
            else:
                return (2, model.display_name)
        
        models.sort(key=sort_key)
        
        # แปลงเป็น dict
        result = []
        for model in models:
            result.append({
                "id": model.id,
                "display_name": model.display_name,
                "model_type": model.model_type,
                "size_gb": model.size_gb,
                "status": model.status,
                "description": model.description,
                "recommended": model.recommended,
                "ready_for_training": model.ready_for_training
            })
        
        return result
    
    def get_model_by_id(self, model_id: str) -> Optional[ModelEntry]:
        """
        ดึงข้อมูลโมเดลจาก ID
        
        Args:
            model_id: ID ของโมเดล
            
        Returns:
            ModelEntry หรือ None
        """
        models = self.scan_local_models()
        for model in models:
            if model.id == model_id:
                return model
        return None
    
    def save_registry(self):
        """บันทึก registry ลงไฟล์"""
        models = self.scan_local_models()
        data = {
            "last_updated": str(Path().cwd()),
            "models": [asdict(model) for model in models]
        }
        
        with open(self.registry_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Registry saved to {self.registry_file}")
    
    def get_model_choices_for_ui(self) -> List[Tuple[str, str]]:
        """
        ดึงรายการโมเดลสำหรับ Gradio dropdown
        
        Returns:
            List of (display_name, model_id) tuples
        """
        models = self.get_available_models()
        
        choices = []
        for model in models:
            # เพิ่ม status indicator
            status_icon = {
                "available": "✅",
                "incomplete": "⚠️",
                "not_downloaded": "📥"
            }.get(model["status"], "❓")
            
            display = f"{status_icon} {model['display_name']}"
            if model["size_gb"] > 0:
                display += f" ({model['size_gb']:.1f}GB)"
            
            choices.append((display, model["id"]))
        
        return choices
    
    def print_model_summary(self):
        """พิมพ์สรุปโมเดลทั้งหมด"""
        models = self.scan_local_models()
        
        print("\n🎯 Model Registry Summary")
        print("=" * 50)
        
        available_count = sum(1 for m in models if m.status == "available")
        total_size = sum(m.size_gb for m in models if m.status == "available")
        
        print(f"📊 Total Models: {len(models)}")
        print(f"✅ Available: {available_count}")
        print(f"💾 Total Size: {total_size:.2f} GB")
        print()
        
        # แยกตามประเภท
        by_type = {}
        for model in models:
            if model.model_type not in by_type:
                by_type[model.model_type] = []
            by_type[model.model_type].append(model)
        
        for model_type, type_models in by_type.items():
            print(f"📂 {model_type.upper()}:")
            for model in type_models:
                status_icon = {
                    "available": "✅",
                    "incomplete": "⚠️", 
                    "not_downloaded": "📥"
                }.get(model.status, "❓")
                
                print(f"   {status_icon} {model.display_name}")
                print(f"      📁 {model.local_path}")
                print(f"      💾 {model.size_gb:.2f} GB")
                if model.recommended:
                    print(f"      ⭐ Recommended")
                print()


if __name__ == "__main__":
    # ทดสอบ ModelRegistry
    import sys
    sys.path.append('.')
    
    print("🎯 Testing Model Registry...")
    
    registry = ModelRegistry()
    
    # สแกนโมเดล
    print("\n📊 Scanning models...")
    models = registry.scan_local_models()
    
    # แสดงสรุป
    registry.print_model_summary()
    
    # ทดสอบ UI choices
    print("🎨 UI Choices:")
    choices = registry.get_model_choices_for_ui()
    for display, model_id in choices:
        print(f"   {display} -> {model_id}")
    
    # บันทึก registry
    registry.save_registry()
    
    print("\n✅ Model Registry test completed!")