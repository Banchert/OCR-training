"""
Checkpoint Manager - จัดการ checkpoints และ recovery
"""

import os
import torch
import json
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger('OCR.CheckpointManager')


class CheckpointManager:
    """จัดการ checkpoints"""
    
    def __init__(self, checkpoint_dir: str = "./checkpoints", keep_last_n: int = 3):
        """
        Initialize CheckpointManager
        
        Args:
            checkpoint_dir: โฟลเดอร์เก็บ checkpoints
            keep_last_n: เก็บ checkpoint กี่ตัวล่าสุด
        """
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        self.keep_last_n = keep_last_n
        
        logger.info(f"CheckpointManager initialized: {checkpoint_dir}")
    
    def save_checkpoint(
        self,
        model,
        optimizer,
        scheduler,
        epoch: int,
        step: int,
        metrics: Dict,
        config: Dict,
        is_best: bool = False
    ) -> str:
        """
        บันทึก checkpoint
        
        Args:
            model: โมเดล
            optimizer: optimizer
            scheduler: learning rate scheduler
            epoch: epoch ปัจจุบัน
            step: step ปัจจุบัน
            metrics: metrics ปัจจุบัน
            config: training configuration
            is_best: เป็น best checkpoint หรือไม่
            
        Returns:
            path ของ checkpoint ที่บันทึก
        """
        logger.info(f"Saving checkpoint: epoch={epoch}, step={step}")
        
        try:
            # สร้างชื่อไฟล์
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"checkpoint_epoch{epoch}_step{step}_{timestamp}.pt"
            checkpoint_path = self.checkpoint_dir / filename
            
            # เตรียมข้อมูล
            checkpoint = {
                'epoch': epoch,
                'step': step,
                'model_state_dict': model.state_dict(),
                'optimizer_state_dict': optimizer.state_dict(),
                'scheduler_state_dict': scheduler.state_dict() if scheduler else None,
                'metrics': metrics,
                'config': config,
                'timestamp': timestamp,
                'random_states': {
                    'torch': torch.get_rng_state(),
                    'cuda': torch.cuda.get_rng_state_all() if torch.cuda.is_available() else None,
                }
            }
            
            # บันทึก
            torch.save(checkpoint, checkpoint_path)
            logger.info(f"Checkpoint saved: {checkpoint_path}")
            
            # บันทึก metadata
            self._save_metadata(checkpoint_path, epoch, step, metrics)
            
            # ถ้าเป็น best checkpoint
            if is_best:
                best_path = self.checkpoint_dir / "checkpoint_best.pt"
                shutil.copy2(checkpoint_path, best_path)
                logger.info(f"Best checkpoint updated: {best_path}")
            
            # ลบ checkpoint เก่า
            self._cleanup_old_checkpoints()
            
            return str(checkpoint_path)
            
        except Exception as e:
            logger.error(f"Failed to save checkpoint: {e}")
            raise
    
    def load_checkpoint(self, checkpoint_path: str) -> Dict:
        """
        โหลด checkpoint
        
        Args:
            checkpoint_path: path ของ checkpoint
            
        Returns:
            checkpoint dictionary
        """
        logger.info(f"Loading checkpoint: {checkpoint_path}")
        
        try:
            checkpoint = torch.load(checkpoint_path, map_location='cpu')
            logger.info(f"Checkpoint loaded: epoch={checkpoint['epoch']}, step={checkpoint['step']}")
            return checkpoint
            
        except Exception as e:
            logger.error(f"Failed to load checkpoint: {e}")
            raise
    
    def restore_checkpoint(
        self,
        checkpoint_path: str,
        model,
        optimizer=None,
        scheduler=None
    ) -> Tuple[int, int, Dict]:
        """
        Restore model และ optimizer จาก checkpoint
        
        Args:
            checkpoint_path: path ของ checkpoint
            model: โมเดลที่จะ restore
            optimizer: optimizer (optional)
            scheduler: scheduler (optional)
            
        Returns:
            (epoch, step, metrics)
        """
        logger.info(f"Restoring from checkpoint: {checkpoint_path}")
        
        try:
            checkpoint = self.load_checkpoint(checkpoint_path)
            
            # Restore model
            model.load_state_dict(checkpoint['model_state_dict'])
            logger.info("Model state restored")
            
            # Restore optimizer
            if optimizer and 'optimizer_state_dict' in checkpoint:
                optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
                logger.info("Optimizer state restored")
            
            # Restore scheduler
            if scheduler and checkpoint.get('scheduler_state_dict'):
                scheduler.load_state_dict(checkpoint['scheduler_state_dict'])
                logger.info("Scheduler state restored")
            
            # Restore random states
            if 'random_states' in checkpoint:
                torch.set_rng_state(checkpoint['random_states']['torch'])
                if torch.cuda.is_available() and checkpoint['random_states']['cuda']:
                    torch.cuda.set_rng_state_all(checkpoint['random_states']['cuda'])
                logger.info("Random states restored")
            
            epoch = checkpoint['epoch']
            step = checkpoint['step']
            metrics = checkpoint.get('metrics', {})
            
            logger.info(f"Checkpoint restored successfully: epoch={epoch}, step={step}")
            return epoch, step, metrics
            
        except Exception as e:
            logger.error(f"Failed to restore checkpoint: {e}")
            raise
    
    def list_checkpoints(self) -> List[Dict]:
        """
        แสดงรายการ checkpoints ทั้งหมด
        
        Returns:
            List ของ checkpoint info
        """
        checkpoints = []
        
        for checkpoint_file in self.checkpoint_dir.glob("checkpoint_*.pt"):
            if checkpoint_file.name == "checkpoint_best.pt":
                continue
            
            try:
                # โหลด metadata
                metadata_file = checkpoint_file.with_suffix('.json')
                if metadata_file.exists():
                    with open(metadata_file, 'r') as f:
                        metadata = json.load(f)
                else:
                    # ถ้าไม่มี metadata ให้โหลดจาก checkpoint
                    checkpoint = torch.load(checkpoint_file, map_location='cpu')
                    metadata = {
                        'epoch': checkpoint['epoch'],
                        'step': checkpoint['step'],
                        'metrics': checkpoint.get('metrics', {}),
                        'timestamp': checkpoint.get('timestamp', ''),
                    }
                
                metadata['path'] = str(checkpoint_file)
                metadata['size_mb'] = checkpoint_file.stat().st_size / (1024**2)
                checkpoints.append(metadata)
                
            except Exception as e:
                logger.warning(f"Failed to read checkpoint {checkpoint_file}: {e}")
        
        # เรียงตาม timestamp
        checkpoints.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        
        return checkpoints
    
    def get_latest_checkpoint(self) -> Optional[str]:
        """
        หา checkpoint ล่าสุด
        
        Returns:
            path ของ checkpoint ล่าสุด หรือ None
        """
        checkpoints = self.list_checkpoints()
        if checkpoints:
            return checkpoints[0]['path']
        return None
    
    def get_best_checkpoint(self) -> Optional[str]:
        """
        หา best checkpoint
        
        Returns:
            path ของ best checkpoint หรือ None
        """
        best_path = self.checkpoint_dir / "checkpoint_best.pt"
        if best_path.exists():
            return str(best_path)
        return None
    
    def delete_checkpoint(self, checkpoint_path: str):
        """ลบ checkpoint"""
        try:
            checkpoint_file = Path(checkpoint_path)
            if checkpoint_file.exists():
                checkpoint_file.unlink()
                logger.info(f"Checkpoint deleted: {checkpoint_path}")
                
                # ลบ metadata ด้วย
                metadata_file = checkpoint_file.with_suffix('.json')
                if metadata_file.exists():
                    metadata_file.unlink()
        except Exception as e:
            logger.error(f"Failed to delete checkpoint: {e}")
    
    def _save_metadata(self, checkpoint_path: Path, epoch: int, step: int, metrics: Dict):
        """บันทึก metadata แยกไฟล์"""
        metadata_path = checkpoint_path.with_suffix('.json')
        
        metadata = {
            'epoch': epoch,
            'step': step,
            'metrics': metrics,
            'timestamp': datetime.now().isoformat(),
            'checkpoint_path': str(checkpoint_path),
        }
        
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def _cleanup_old_checkpoints(self):
        """ลบ checkpoint เก่าที่เกิน keep_last_n"""
        checkpoints = self.list_checkpoints()
        
        # เก็บแค่ N ตัวล่าสุด (ไม่นับ best checkpoint)
        if len(checkpoints) > self.keep_last_n:
            to_delete = checkpoints[self.keep_last_n:]
            for checkpoint in to_delete:
                self.delete_checkpoint(checkpoint['path'])
            logger.info(f"Cleaned up {len(to_delete)} old checkpoints")


if __name__ == "__main__":
    # ทดสอบ CheckpointManager
    import sys
    sys.path.append('.')
    from src.utils import setup_logging
    
    setup_logging()
    
    print("Testing CheckpointManager...")
    
    manager = CheckpointManager(checkpoint_dir="./test_checkpoints", keep_last_n=3)
    
    # ทดสอบ list checkpoints
    checkpoints = manager.list_checkpoints()
    print(f"\nFound {len(checkpoints)} checkpoints")
    
    # ทดสอบ get latest
    latest = manager.get_latest_checkpoint()
    if latest:
        print(f"Latest checkpoint: {latest}")
    else:
        print("No checkpoints found")
    
    # ทดสอบ get best
    best = manager.get_best_checkpoint()
    if best:
        print(f"Best checkpoint: {best}")
    else:
        print("No best checkpoint found")
    
    print("\nCheckpointManager test completed!")
