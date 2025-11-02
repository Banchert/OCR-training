"""
Model Manager - จัดการการโหลดและดาวน์โหลดโมเดล
"""

import os
import torch
from pathlib import Path
from typing import Optional, Tuple
import logging
from dataclasses import dataclass

logger = logging.getLogger('OCR.ModelManager')

@dataclass
class ModelInfo:
    """ข้อมูลโมเดล"""
    name: str
    path: str
    size_gb: float
    architecture: str
    is_loaded: bool = False

class ModelManager:
    """จัดการโมเดล OCR"""
    
    def __init__(self, models_dir: str = "./models"):
        """
        Initialize ModelManager
        
        Args:
            models_dir: โฟลเดอร์เก็บโมเดล
        """
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(parents=True, exist_ok=True)
        
        self.current_model = None
        self.current_processor = None
        
        logger.info(f"ModelManager initialized with models_dir: {models_dir}")
    
    def check_model_availability(self, model_name: str) -> bool:
        """
        ตรวจสอบว่าโมเดลมีในเครื่องหรือไม่
        
        Args:
            model_name: ชื่อโมเดล
            
        Returns:
            True ถ้ามีโมเดลในเครื่อง
        """
        model_path = self.models_dir / model_name.replace('/', '_')
        return model_path.exists() and (model_path / 'config.json').exists()
    
    def download_model(self, model_name: str) -> str:
        """
        ดาวน์โหลดโมเดลจาก Hugging Face
        
        Args:
            model_name: ชื่อโมเดล เช่น "Qwen/Qwen2.5-VL-2B-Instruct"
            
        Returns:
            path ของโมเดลที่ดาวน์โหลด
        """
        logger.info(f"Downloading model: {model_name}")
        
        try:
            from transformers import AutoProcessor, AutoModelForVision2Seq
            
            # ดาวน์โหลด processor
            logger.info("Downloading processor...")
            processor = AutoProcessor.from_pretrained(model_name)
            
            # ดาวน์โหลด model
            logger.info("Downloading model...")
            model = AutoModelForVision2Seq.from_pretrained(
                model_name,
                torch_dtype=torch.float32,
                device_map="auto"
            )
            
            # บันทึกลงเครื่อง
            local_path = self.models_dir / model_name.replace('/', '_')
            local_path.mkdir(parents=True, exist_ok=True)
            
            logger.info(f"Saving model to: {local_path}")
            processor.save_pretrained(local_path)
            model.save_pretrained(local_path)
            
            logger.info("Model downloaded successfully!")
            return str(local_path)
            
        except Exception as e:
            logger.error(f"Failed to download model: {e}")
            raise
    
    def _load_deepseek_ocr(self, model_name: str) -> Tuple[object, object]:
        """
        Load DeepSeek-OCR model (special handling)
        
        Args:
            model_name: ชื่อโมเดล DeepSeek-OCR
            
        Returns:
            Tuple ของ (model, processor)
        """
        logger.info(f"Loading DeepSeek-OCR model: {model_name}")
        
        try:
            from transformers import AutoProcessor, AutoModelForCausalLM
            
            # DeepSeek-OCR ใช้ AutoModelForCausalLM แทน AutoModelForVision2Seq
            logger.info("Loading DeepSeek-OCR processor...")
            processor = AutoProcessor.from_pretrained(model_name, trust_remote_code=True)
            
            logger.info("Loading DeepSeek-OCR model...")
            model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float32,
                device_map="auto",
                trust_remote_code=True
            )
            
            # GPU memory info
            if torch.cuda.is_available():
                memory_used = torch.cuda.memory_allocated() / 1024**3
                logger.info(f"GPU Memory used: {memory_used:.2f} GB")
            
            logger.info("DeepSeek-OCR model loaded successfully!")
            
            self.current_model = model
            self.current_processor = processor
            
            return model, processor
            
        except Exception as e:
            logger.error(f"Failed to load DeepSeek-OCR model: {e}")
            raise

    def load_model(self, model_name: str) -> Tuple[object, object]:
        """
        โหลดโมเดลเข้า memory
        
        Args:
            model_name: ชื่อโมเดล
            
        Returns:
            Tuple ของ (model, processor)
        """
        logger.info(f"Loading model: {model_name}")
        
        # Check if this is DeepSeek-OCR model
        if 'deepseek' in model_name.lower() and 'ocr' in model_name.lower():
            return self._load_deepseek_ocr(model_name)
        
        try:
            from transformers import AutoProcessor, AutoModelForVision2Seq
            
            # ตรวจสอบว่ามีโมเดลในเครื่องหรือไม่
            if not self.check_model_availability(model_name):
                logger.info("Model not found locally, downloading...")
                self.download_model(model_name)
            
            # โหลดจากเครื่อง
            local_path = self.models_dir / model_name.replace('/', '_')
            
            logger.info("Loading processor...")
            processor = AutoProcessor.from_pretrained(local_path)
            
            logger.info("Loading model...")
            model = AutoModelForVision2Seq.from_pretrained(
                local_path,
                torch_dtype=torch.float32,
                device_map="auto"
            )
            
            self.current_model = model
            self.current_processor = processor
            
            # ตรวจสอบ GPU memory
            if torch.cuda.is_available():
                allocated = torch.cuda.memory_allocated() / (1024**3)
                logger.info(f"GPU Memory used: {allocated:.2f} GB")
            
            logger.info("Model loaded successfully!")
            return model, processor
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def get_model_info(self, model_name: str) -> ModelInfo:
        """
        ดึงข้อมูลโมเดล
        
        Args:
            model_name: ชื่อโมเดล
            
        Returns:
            ModelInfo object
        """
        local_path = self.models_dir / model_name.replace('/', '_')
        
        # คำนวณขนาด
        size_gb = 0
        if local_path.exists():
            for file_path in local_path.rglob('*'):
                if file_path.is_file():
                    size_gb += file_path.stat().st_size
            size_gb = size_gb / (1024**3)
        
        return ModelInfo(
            name=model_name,
            path=str(local_path),
            size_gb=round(size_gb, 2),
            architecture="Vision2Seq",
            is_loaded=self.current_model is not None
        )
    
    def estimate_memory_usage(self, model_name: str, batch_size: int = 4) -> float:
        """
        ประเมิน GPU memory ที่ต้องใช้
        
        Args:
            model_name: ชื่อโมเดล
            batch_size: ขนาด batch
            
        Returns:
            ประมาณการ memory ใน GB
        """
        # ประมาณการสำหรับ Qwen2.5-VL-2B
        base_memory = 8.0  # GB สำหรับโมเดล
        batch_memory = batch_size * 0.5  # GB ต่อ batch
        optimizer_memory = 4.0  # GB สำหรับ optimizer
        
        total = base_memory + batch_memory + optimizer_memory
        
        logger.info(f"Estimated memory usage: {total:.2f} GB")
        return total
    
    def test_inference(self, image_path: str) -> str:
        """
        ทดสอบ inference
        
        Args:
            image_path: path ของภาพ
            
        Returns:
            ข้อความที่อ่านได้
        """
        if self.current_model is None or self.current_processor is None:
            raise ValueError("Model not loaded. Call load_model() first.")
        
        try:
            from PIL import Image
            
            # โหลดภาพ
            image = Image.open(image_path).convert('RGB')
            
            # Process
            inputs = self.current_processor(
                images=image, 
                return_tensors="pt"
            ).to(self.current_model.device)
            
            # Generate
            with torch.no_grad():
                outputs = self.current_model.generate(
                    **inputs, 
                    max_length=512,
                    do_sample=False
                )
            
            # Decode
            text = self.current_processor.decode(
                outputs[0], 
                skip_special_tokens=True
            )
            
            logger.info(f"Inference result: {text[:100]}...")
            return text
            
        except Exception as e:
            logger.error(f"Inference failed: {e}")
            raise


if __name__ == "__main__":
    # ทดสอบ ModelManager
    import sys
    sys.path.append('.')
    from src.utils import setup_logging
    
    setup_logging()
    
    print("Testing ModelManager...")
    
    manager = ModelManager()
    
    # ทดสอบการตรวจสอบโมเดล
    model_name = "Qwen/Qwen2.5-VL-2B-Instruct"
    print(f"Model available: {manager.check_model_availability(model_name)}")
    
    # ทดสอบการประเมิน memory
    memory = manager.estimate_memory_usage(model_name, batch_size=4)
    print(f"Estimated memory: {memory} GB")
    
    # ทดสอบข้อมูลโมเดล
    info = manager.get_model_info(model_name)
    print(f"Model info: {info}")
    
    print("ModelManager test completed!")
