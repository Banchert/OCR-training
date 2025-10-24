"""
Resume Manager - จัดการการทำงานต่อจากจุดที่ค้างไว้
"""

import os
import json
import torch
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger('OCR.ResumeManager')


class ResumeManager:
    """จัดการการ Resume Training"""
    
    def __init__(self, checkpoint_dir: str = "./checkpoints", state_dir: str = "./training_states"):
        """
        Initialize ResumeManager
        
        Args:
            checkpoint_dir: โฟลเดอร์เก็บ checkpoints
            state_dir: โฟลเดอร์เก็บ training states
        """
        self.checkpoint_dir = Path(checkpoint_dir)
        self.state_dir = Path(state_dir)
        
        # สร้าง directories
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        
        self.current_state_file = self.state_dir / "current_training.json"
        
        logger.info(f"ResumeManager initialized")
    
    def save_training_state(
        self,
        experiment_name: str,
        epoch: int,
        step: int,
        total_steps: int,
        metrics: Dict,
        config: Dict,
        checkpoint_path: str
    ):
        """
        บันทึกสถานะการ training
        
        Args:
            experiment_name: ชื่อ experiment
            epoch: epoch ปัจจุบัน
            step: step ปัจจุบัน
            total_steps: จำนวน steps ทั้งหมด
            metrics: metrics ปัจจุบัน
            config: training configuration
            checkpoint_path: path ของ checkpoint ล่าสุด
        """
        state = {
            'experiment_name': experiment_name,
            'status': 'in_progress',
            'epoch': epoch,
            'step': step,
            'total_steps': total_steps,
            'progress_percent': (step / total_steps * 100) if total_steps > 0 else 0,
            'metrics': metrics,
            'config': config,
            'checkpoint_path': checkpoint_path,
            'last_updated': datetime.now().isoformat(),
            'can_resume': True
        }
        
        # บันทึกเป็น current state
        with open(self.current_state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
        
        # บันทึกเป็น history
        history_file = self.state_dir / f"{experiment_name}_state.json"
        with open(history_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Training state saved: {experiment_name} (epoch={epoch}, step={step})")
    
    def mark_training_completed(self, experiment_name: str):
        """
        ทำเครื่องหมายว่า training เสร็จสมบูรณ์
        
        Args:
            experiment_name: ชื่อ experiment
        """
        if self.current_state_file.exists():
            with open(self.current_state_file, 'r', encoding='utf-8') as f:
                state = json.load(f)
            
            if state.get('experiment_name') == experiment_name:
                state['status'] = 'completed'
                state['can_resume'] = False
                state['completed_at'] = datetime.now().isoformat()
                
                with open(self.current_state_file, 'w', encoding='utf-8') as f:
                    json.dump(state, f, indent=2, ensure_ascii=False)
                
                logger.info(f"Training marked as completed: {experiment_name}")
    
    def mark_training_failed(self, experiment_name: str, error_message: str = ""):
        """
        ทำเครื่องหมายว่า training ล้มเหลว
        
        Args:
            experiment_name: ชื่อ experiment
            error_message: ข้อความ error
        """
        if self.current_state_file.exists():
            with open(self.current_state_file, 'r', encoding='utf-8') as f:
                state = json.load(f)
            
            if state.get('experiment_name') == experiment_name:
                state['status'] = 'failed'
                state['can_resume'] = True  # ยังสามารถ resume ได้
                state['error_message'] = error_message
                state['failed_at'] = datetime.now().isoformat()
                
                with open(self.current_state_file, 'w', encoding='utf-8') as f:
                    json.dump(state, f, indent=2, ensure_ascii=False)
                
                logger.warning(f"Training marked as failed: {experiment_name}")
    
    def check_pending_training(self) -> Optional[Dict]:
        """
        ตรวจสอบว่ามี training ที่ค้างไว้หรือไม่
        1. ตรวจสอบจาก current_training.json ก่อน
        2. ถ้าไม่มี ให้ scan checkpoint folders อัตโนมัติ
        
        Returns:
            Dict ของ training state ที่ค้างไว้ หรือ None
        """
        # ตรวจสอบจาก current_training.json ก่อน
        if self.current_state_file.exists():
            try:
                with open(self.current_state_file, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                
                # ตรวจสอบว่าสามารถ resume ได้หรือไม่
                if state.get('can_resume') and state.get('status') in ['in_progress', 'failed']:
                    # ตรวจสอบว่า checkpoint ยังอยู่หรือไม่
                    checkpoint_path = state.get('checkpoint_path')
                    if checkpoint_path and Path(checkpoint_path).exists():
                        # อัปเดตข้อมูลจาก trainer_state.json ที่แท้จริง
                        updated_state = self.update_state_from_checkpoint(state)
                        if updated_state:
                            self.save_auto_detected_state(updated_state)
                            return updated_state
                        return state
                    else:
                        logger.warning(f"Checkpoint not found: {checkpoint_path}")
                
            except Exception as e:
                logger.error(f"Failed to read state file: {e}")
        
        # ถ้าไม่มี state file หรือ checkpoint หาย ให้ scan folders อัตโนมัติ
        logger.info("Scanning for incomplete training checkpoints...")
        auto_detected = self.auto_detect_pending_training()
        if auto_detected:
            logger.info(f"Auto-detected pending training: {auto_detected.get('experiment_name')}")
            # บันทึก state ที่ตรวจพบอัตโนมัติ
            self.save_auto_detected_state(auto_detected)
            return auto_detected
        
        return None
    
    def auto_detect_pending_training(self) -> Optional[Dict]:
        """
        ตรวจสอบ checkpoint folders อัตโนมัติเพื่อหางาน training ที่ค้างไว้
        
        Returns:
            Dict ของ training state ที่ตรวจพบ หรือ None
        """
        try:
            # ตรวจสอบ lora_adapters folder
            lora_dir = Path("./models/lora_adapters")
            if not lora_dir.exists():
                return None
            
            # หา experiment folders ที่มี checkpoint
            pending_experiments = []
            
            for exp_dir in lora_dir.iterdir():
                if not exp_dir.is_dir() or exp_dir.name.startswith('.'):
                    continue
                
                # หา checkpoint folders
                checkpoint_dirs = [d for d in exp_dir.iterdir() if d.is_dir() and d.name.startswith('checkpoint-')]
                
                if checkpoint_dirs:
                    # เรียงตาม checkpoint number
                    checkpoint_dirs.sort(key=lambda x: int(x.name.split('-')[1]))
                    latest_checkpoint = checkpoint_dirs[-1]
                    
                    # ตรวจสอบว่ามี trainer_state.json
                    trainer_state_file = latest_checkpoint / "trainer_state.json"
                    if trainer_state_file.exists():
                        try:
                            # อ่าน trainer_state.json
                            with open(trainer_state_file, 'r', encoding='utf-8') as f:
                                trainer_state = json.load(f)
                            
                            # ตรวจสอบว่า training ยังไม่เสร็จ
                            current_step = trainer_state.get('global_step', 0)
                            max_steps = trainer_state.get('max_steps', 0)
                            
                            # ตรวจสอบว่า training เสร็จสมบูรณ์หรือไม่
                            is_completed = current_step >= max_steps and max_steps > 0
                            
                            if not is_completed and max_steps > 0:
                                # พบงาน training ที่ยังไม่เสร็จ (ถูกยกเลิก/หยุดกลางคัน)
                                pending_experiments.append({
                                    'exp_dir': exp_dir,
                                    'checkpoint_dir': latest_checkpoint,
                                    'trainer_state': trainer_state,
                                    'current_step': current_step,
                                    'max_steps': max_steps,
                                    'is_completed': False
                                })
                            elif is_completed:
                                # Training เสร็จสมบูรณ์แล้ว - เก็บไว้แยก
                                pending_experiments.append({
                                    'exp_dir': exp_dir,
                                    'checkpoint_dir': latest_checkpoint,
                                    'trainer_state': trainer_state,
                                    'current_step': current_step,
                                    'max_steps': max_steps,
                                    'is_completed': True
                                })
                                
                        except Exception as e:
                            logger.warning(f"Failed to read trainer_state.json in {latest_checkpoint}: {e}")
            
            # ถ้ามีหลาย experiment ให้เลือกที่ใหม่ที่สุด
            if pending_experiments:
                # แยก completed และ incomplete
                incomplete = [e for e in pending_experiments if not e.get('is_completed', False)]
                completed = [e for e in pending_experiments if e.get('is_completed', False)]
                
                # ถ้ามี incomplete ให้เลือก incomplete ก่อน (งานที่ถูกยกเลิก)
                if incomplete:
                    incomplete.sort(key=lambda x: x['checkpoint_dir'].stat().st_mtime, reverse=True)
                    latest_exp = incomplete[0]
                    return self.create_state_from_checkpoint(latest_exp)
                
                # ถ้าทั้งหมด completed ให้ return completed พร้อมข้อมูลเพิ่มเติม
                elif completed:
                    completed.sort(key=lambda x: x['checkpoint_dir'].stat().st_mtime, reverse=True)
                    latest_exp = completed[0]
                    state = self.create_state_from_checkpoint(latest_exp)
                    if state:
                        state['status'] = 'completed'
                        state['can_resume'] = False
                    return state
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to auto-detect pending training: {e}")
            return None
            
    def update_state_from_checkpoint(self, state: Dict) -> Optional[Dict]:
        """
        อัปเดตข้อมูลใน state จาก trainer_state.json ใน checkpoint
        
        Args:
            state: state ที่ต้องการอัปเดต
            
        Returns:
            อัปเดต state หรือ None ถ้าไม่สามารถอัปเดตได้
        """
        try:
            checkpoint_path = state.get('checkpoint_path')
            if not checkpoint_path or not Path(checkpoint_path).exists():
                return None
            
            # อ่าน trainer_state.json จาก checkpoint
            trainer_state_file = Path(checkpoint_path) / "trainer_state.json"
            if not trainer_state_file.exists():
                return None
                
            with open(trainer_state_file, 'r', encoding='utf-8') as f:
                trainer_state = json.load(f)
            
            # อัปเดตข้อมูลที่สำคัญ
            current_step = trainer_state.get('global_step', 0)
            max_steps = trainer_state.get('max_steps', state.get('total_steps', 0))
            
            # อัปเดต progress
            progress_percent = (current_step / max_steps * 100) if max_steps > 0 else 0
            
            # อัปเดตข้อมูลจาก log_history ถ้ามี
            log_history = trainer_state.get('log_history', [])
            if log_history:
                latest_log = log_history[-1]
                train_loss = latest_log.get('loss', state.get('metrics', {}).get('train_loss', 0.0))
                eval_loss = latest_log.get('eval_loss', state.get('metrics', {}).get('eval_loss', 0.0))
                learning_rate = latest_log.get('learning_rate', state.get('metrics', {}).get('learning_rate', 0.0))
            else:
                # ใช้ข้อมูลเดิมถ้าไม่มี log_history
                train_loss = state.get('metrics', {}).get('train_loss', 0.0)
                eval_loss = state.get('metrics', {}).get('eval_loss', 0.0)
                learning_rate = state.get('metrics', {}).get('learning_rate', 0.0)
            
            # อัปเดต epoch
            epoch = latest_log.get('epoch', state.get('epoch', 0)) if log_history else state.get('epoch', 0)
            
            # อัปเดต state
            state.update({
                'epoch': epoch,
                'step': current_step,
                'total_steps': max_steps,
                'progress_percent': progress_percent,
                'metrics': {
                    'train_loss': train_loss,
                    'eval_loss': eval_loss,
                    'learning_rate': learning_rate
                },
                'last_updated': datetime.now().isoformat(),
                'can_resume': current_step < max_steps
            })
            
            logger.info(f"Updated state from checkpoint: step={current_step}, loss={train_loss}, lr={learning_rate}")
            return state
            
        except Exception as e:
            logger.error(f"Failed to update state from checkpoint: {e}")
            return None
    
    def create_state_from_checkpoint(self, exp_data: Dict) -> Dict:
        """
        สร้าง training state จาก checkpoint data
        
        Args:
            exp_data: ข้อมูล experiment ที่ตรวจพบ
            
        Returns:
            Dict ของ training state
        """
        try:
            exp_dir = exp_data['exp_dir']
            checkpoint_dir = exp_data['checkpoint_dir']
            trainer_state = exp_data['trainer_state']
            current_step = exp_data['current_step']
            max_steps = exp_data['max_steps']
            
            # ดึงข้อมูลจาก trainer_state
            log_history = trainer_state.get('log_history', [])
            latest_log = log_history[-1] if log_history else {}
            
            # คำนวณ progress
            progress_percent = (current_step / max_steps * 100) if max_steps > 0 else 0
            
            # ดึง epoch จาก log
            epoch = latest_log.get('epoch', 0)
            train_loss = latest_log.get('loss', 0.0)
            eval_loss = latest_log.get('eval_loss', 0.0)
            learning_rate = latest_log.get('learning_rate', 0.0)
            
            # ตรวจสอบสถานะ
            is_completed = exp_data.get('is_completed', False)
            status = 'completed' if is_completed else 'in_progress'
            can_resume = not is_completed
            
            # สร้าง state
            state = {
                'experiment_name': exp_dir.name,
                'status': status,
                'epoch': epoch,
                'step': current_step,
                'total_steps': max_steps,
                'progress_percent': progress_percent,
                'metrics': {
                    'train_loss': train_loss,
                    'eval_loss': eval_loss,
                    'learning_rate': learning_rate
                },
                'config': {
                    'batch_size': trainer_state.get('train_batch_size', 1),
                    'learning_rate': trainer_state.get('learning_rate', 1e-5),
                    'num_epochs': trainer_state.get('num_train_epochs', 3),
                    'max_steps': max_steps,
                    'save_steps': trainer_state.get('save_steps', 1000),
                    'logging_steps': trainer_state.get('logging_steps', 10)
                },
                'checkpoint_path': str(checkpoint_dir),
                'last_updated': datetime.fromtimestamp(checkpoint_dir.stat().st_mtime).isoformat(),
                'can_resume': can_resume,
                'auto_detected': True,  # บอกว่าตรวจพบอัตโนมัติ
                'is_completed': is_completed
            }
            
            return state
            
        except Exception as e:
            logger.error(f"Failed to create state from checkpoint: {e}")
            return None
    
    def save_auto_detected_state(self, state: Dict):
        """
        บันทึก state ที่ตรวจพบอัตโนมัติ
        
        Args:
            state: training state ที่ตรวจพบ
        """
        try:
            # บันทึกเป็น current state
            with open(self.current_state_file, 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2, ensure_ascii=False)
            
            # บันทึกเป็น history
            history_file = self.state_dir / f"{state['experiment_name']}_state.json"
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Auto-detected state saved: {state['experiment_name']}")
            
        except Exception as e:
            logger.error(f"Failed to save auto-detected state: {e}")
    
    def get_resume_info(self) -> Dict:
        """
        ดึงข้อมูลสำหรับการ resume
        
        Returns:
            Dict ของข้อมูล resume
        """
        pending = self.check_pending_training()
        
        if pending:
            is_completed = pending.get('is_completed', False) or pending.get('status') == 'completed'
            
            return {
                'has_pending': True,
                'is_completed': is_completed,
                'experiment_name': pending.get('experiment_name', 'Unknown'),
                'status': pending.get('status', 'unknown'),
                'epoch': pending.get('epoch', 0),
                'step': pending.get('step', 0),
                'total_steps': pending.get('total_steps', 0),
                'progress_percent': pending.get('progress_percent', 0),
                'last_updated': pending.get('last_updated', ''),
                'checkpoint_path': pending.get('checkpoint_path', ''),
                'metrics': pending.get('metrics', {}),
                'config': pending.get('config', {}),
                'error_message': pending.get('error_message', '')
            }
        else:
            return {
                'has_pending': False,
                'is_completed': False,
                'message': 'No pending training found'
            }
    
    def clear_pending_training(self):
        """ลบข้อมูล pending training"""
        if self.current_state_file.exists():
            try:
                self.current_state_file.unlink()
                logger.info("Pending training cleared")
            except Exception as e:
                logger.error(f"Failed to clear pending training: {e}")
    
    def get_all_training_history(self) -> List[Dict]:
        """
        ดึงประวัติการ training ทั้งหมด
        
        Returns:
            List ของ training states
        """
        history = []
        
        for state_file in self.state_dir.glob("*_state.json"):
            try:
                with open(state_file, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                    history.append(state)
            except Exception as e:
                logger.warning(f"Failed to read state file {state_file}: {e}")
        
        # เรียงตาม last_updated
        history.sort(key=lambda x: x.get('last_updated', ''), reverse=True)
        
        return history
    
    def create_resume_checkpoint_info(self, checkpoint_path: str) -> Dict:
        """
        สร้างข้อมูล checkpoint สำหรับการ resume
        
        Args:
            checkpoint_path: path ของ checkpoint
            
        Returns:
            Dict ของข้อมูล checkpoint
        """
        try:
            checkpoint = torch.load(checkpoint_path, map_location='cpu')
            
            return {
                'path': checkpoint_path,
                'epoch': checkpoint.get('epoch', 0),
                'step': checkpoint.get('step', 0),
                'metrics': checkpoint.get('metrics', {}),
                'config': checkpoint.get('config', {}),
                'timestamp': checkpoint.get('timestamp', ''),
                'can_resume': True
            }
        except Exception as e:
            logger.error(f"Failed to load checkpoint info: {e}")
            return {
                'path': checkpoint_path,
                'can_resume': False,
                'error': str(e)
            }
    
    def validate_resume_capability(self, checkpoint_path: str) -> Tuple[bool, str]:
        """
        ตรวจสอบว่าสามารถ resume จาก checkpoint ได้หรือไม่
        
        Args:
            checkpoint_path: path ของ checkpoint
            
        Returns:
            (can_resume, message)
        """
        checkpoint_file = Path(checkpoint_path)
        
        # ตรวจสอบว่าไฟล์มีอยู่
        if not checkpoint_file.exists():
            return False, f"Checkpoint directory not found: {checkpoint_path}"
        
        # ตรวจสอบว่าเป็น directory ที่มีไฟล์ที่จำเป็น
        if not checkpoint_file.is_dir():
            return False, f"Checkpoint path is not a directory: {checkpoint_path}"
        
        # ตรวจสอบไฟล์ที่จำเป็นสำหรับ HuggingFace checkpoint
        required_files = [
            'config.json',
            'trainer_state.json',
            'training_args.bin'
        ]
        
        missing_files = []
        for file_name in required_files:
            file_path = checkpoint_file / file_name
            if not file_path.exists():
                missing_files.append(file_name)
        
        if missing_files:
            return False, f"Missing required files: {missing_files}"
        
        # ตรวจสอบว่าสามารถอ่าน trainer_state.json ได้
        try:
            trainer_state_file = checkpoint_file / "trainer_state.json"
            with open(trainer_state_file, 'r', encoding='utf-8') as f:
                trainer_state = json.load(f)
            
            # ตรวจสอบข้อมูลพื้นฐาน
            if 'global_step' not in trainer_state:
                return False, "Invalid trainer_state.json: missing global_step"
            
            if 'max_steps' not in trainer_state:
                return False, "Invalid trainer_state.json: missing max_steps"
            
            current_step = trainer_state.get('global_step', 0)
            max_steps = trainer_state.get('max_steps', 0)
            
            if current_step >= max_steps:
                return False, f"Training already completed: {current_step}/{max_steps} steps"
            
            return True, f"Checkpoint is valid and can be resumed (Step {current_step}/{max_steps})"
            
        except Exception as e:
            logger.warning(f"Failed to validate trainer_state.json: {e}")
            # ถ้าอ่าน trainer_state ไม่ได้ แต่มีไฟล์ที่จำเป็น ให้ถือว่าใช้ได้
            return True, "Checkpoint directory exists with required files (validation skipped)"


if __name__ == "__main__":
    # ทดสอบ ResumeManager
    import sys
    sys.path.append('.')
    from src.utils import setup_logging
    
    setup_logging()
    
    print("Testing ResumeManager...")
    
    manager = ResumeManager()
    
    # ทดสอบ check pending
    pending = manager.check_pending_training()
    if pending:
        print(f"\nFound pending training:")
        print(f"  Experiment: {pending.get('experiment_name')}")
        print(f"  Progress: {pending.get('progress_percent'):.1f}%")
        print(f"  Status: {pending.get('status')}")
    else:
        print("\nNo pending training found")
    
    # ทดสอบ get resume info
    info = manager.get_resume_info()
    print(f"\nResume info: {json.dumps(info, indent=2, ensure_ascii=False)}")
    
    print("\nResumeManager test completed!")
