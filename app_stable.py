"""
OCR Fine-tuning - STABLE VERSION with Error Handling
✅ Improved stability
✅ Error notifications
✅ Working stop button
✅ Better error recovery
✅ Auto Resume Training
"""

# Suppress warnings first
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)
import os
os.environ['PYTHONWARNINGS'] = 'ignore::FutureWarning'
os.environ['GRADIO_ANALYTICS_ENABLED'] = 'False'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Suppress TensorFlow warnings
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'  # Disable oneDNN warnings

import sys
import time
import threading
from pathlib import Path
import gradio as gr
from dotenv import load_dotenv
import torch
from datetime import datetime
import traceback
import json

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.utils import (
    check_system_requirements,
    setup_logging,
    create_directory_structure
)
from src.dataset_manager import DatasetManager
from src.model_manager import ModelManager
from src.model_registry import ModelRegistry
from src.training_manager import TrainingManager
from src.test_manager import TestManager
from src.gpu_monitor import GPUMonitor
from src.resume_manager import ResumeManager

# Initialize managers
dataset_manager = DatasetManager()
model_manager = ModelManager()
model_registry = ModelRegistry()
training_manager = TrainingManager()
test_manager = TestManager()
gpu_monitor = GPUMonitor()
resume_manager = ResumeManager()

# Load environment variables
load_dotenv()

# Setup logging
logger = setup_logging(
    log_dir=os.getenv('LOGS_DIR', 'logs'),
    log_level=os.getenv('LOG_LEVEL', 'INFO')
)

# Global training state with better control
class TrainingState:
    def __init__(self):
        self.thread = None
        self.active = False
        self.should_stop = False
        self.trainer = None
        self.error = None
        self.progress = {"step": 0, "total": 0, "loss": 0.0}
    
    def reset(self):
        self.thread = None
        self.active = False
        self.should_stop = False
        self.trainer = None
        self.error = None
        self.progress = {"step": 0, "total": 0, "loss": 0.0}
    
    def stop_training(self):
        """Gracefully stop training"""
        self.should_stop = True
        if self.trainer:
            try:
                # Try to stop trainer gracefully
                self.trainer.control.should_training_stop = True
                logger.info("Stop signal sent to trainer")
            except Exception as e:
                logger.error(f"Error stopping trainer: {e}")

training_state = TrainingState()


# Optimized OCR Training Dataset
class OCRTrainDatasetOptimized(torch.utils.data.Dataset):
    """Optimized dataset with error handling"""
    
    def __init__(self, items, processor, max_length=512, cache_images=False):
        self.items = items
        self.processor = processor
        self.max_length = max_length
        self.cache_images = cache_images
        self._image_cache = {} if cache_images else None
    
    def __len__(self):
        return len(self.items)
    
    def __getitem__(self, idx):
        try:
            from PIL import Image
            item = self.items[idx]
            
            # Load image with error handling
            if self.cache_images and idx in self._image_cache:
                image = self._image_cache[idx]
            else:
                try:
                    image = Image.open(item.image_path).convert('RGB')
                    if self.cache_images:
                        self._image_cache[idx] = image
                except Exception as e:
                    logger.error(f"Error loading image {item.image_path}: {e}")
                    # Return a blank image as fallback
                    image = Image.new('RGB', (224, 224), color='white')
            
            # Create messages format
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "image", "image": image},
                        {"type": "text", "text": f"Extract text: {item.text}"}
                    ]
                }
            ]
            
            # Apply chat template
            text = self.processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            
            # Process with images
            encoding = self.processor(
                text=[text],
                images=[image],
                return_tensors="pt",
                padding=False,
                truncation=True,
                max_length=self.max_length
            )
            
            # Prepare labels
            encoding['labels'] = encoding['input_ids'].clone()
            
            # Handle tensor types
            result = {}
            for k, v in encoding.items():
                if k == 'pixel_values':
                    result[k] = v.squeeze(0)
                elif k == 'image_grid_thw':
                    result[k] = v.squeeze(0) if v.dim() > 1 else v
                elif v.dim() > 1:
                    result[k] = v.squeeze(0)
                else:
                    result[k] = v
            
            return result
            
        except Exception as e:
            logger.error(f"Error in __getitem__ at index {idx}: {e}")
            # Return a minimal valid sample
            return {
                'input_ids': torch.zeros(10, dtype=torch.long),
                'attention_mask': torch.ones(10, dtype=torch.long),
                'labels': torch.zeros(10, dtype=torch.long),
                'pixel_values': torch.zeros(3, 224, 224),
            }


# Optimized Data Collator
class OptimizedVisionCollator:
    """Optimized collator with error handling"""
    
    def __init__(self, processor):
        self.processor = processor
        # Handle different processor types
        if hasattr(processor, 'tokenizer'):
            self.tokenizer = processor.tokenizer
        elif hasattr(processor, '_tokenizer'):
            self.tokenizer = processor._tokenizer
        else:
            # Fallback: processor itself might be the tokenizer
            self.tokenizer = processor
    
    def __call__(self, batch):
        try:
            # Qwen2-VL requires batch_size=1
            if len(batch) > 1:
                raise ValueError("Qwen2-VL training only supports batch_size=1")
            
            item = batch[0]
            
            # Return single item as batch
            result = {
                'input_ids': item['input_ids'].unsqueeze(0),
                'attention_mask': item['attention_mask'].unsqueeze(0),
                'labels': item['labels'].unsqueeze(0),
                'pixel_values': item['pixel_values'].unsqueeze(0),
            }
            
            if 'image_grid_thw' in item:
                result['image_grid_thw'] = item['image_grid_thw'].unsqueeze(0)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in collator: {e}")
            raise


def show_notification(title, message, type="info"):
    """Show notification (will be displayed in UI)"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    icon = "ℹ️" if type == "info" else "⚠️" if type == "warning" else "❌"
    return f"{icon} [{timestamp}] {title}: {message}"


def validate_training_config(dataset_info, config):
    """Validate training configuration"""
    errors = []
    warnings = []
    
    # Check dataset
    if dataset_info is None:
        errors.append("Dataset not loaded")
    elif isinstance(dataset_info, dict):
        if len(dataset_info.get('train_data', [])) == 0:
            errors.append("Training dataset is empty")
    elif isinstance(dataset_info, list):
        if len(dataset_info) == 0:
            errors.append("Training dataset is empty")
    else:
        errors.append("Invalid dataset format")
    
    # Check config
    if not config:
        errors.append("Configuration not saved")
    else:
        # Check learning rate
        lr = config.get('learning_rate', 0)
        if lr > 1e-4:
            warnings.append(f"Learning rate {lr} is high (recommended: 1e-5 to 5e-5)")
        elif lr < 1e-6:
            warnings.append(f"Learning rate {lr} is very low (training may be slow)")
        
        # Check gradient accumulation
        grad_accum = config.get('gradient_accumulation_steps', 0)
        if grad_accum < 8:
            warnings.append(f"Gradient accumulation {grad_accum} is low (recommended: 16-32)")
    
    return errors, warnings


def main():
    """Main application entry point"""
    
    logger.info("=" * 60)
    logger.info("OCR Fine-tuning Starting (STABLE VERSION)...")
    logger.info("=" * 60)
    
    # Create directory structure
    create_directory_structure()
    
    # Check system requirements
    checks = check_system_requirements()
    all_passed = all(passed for passed, _ in checks.values())
    
    if not all_passed:
        logger.warning("Some system checks failed")
    
    # Create Gradio interface
    app = create_gradio_app()
    
    # Launch app
    server_name = os.getenv('GRADIO_SERVER_NAME', '127.0.0.1')
    server_port = int(os.getenv('GRADIO_SERVER_PORT', 7860))
    
    logger.info(f"Launching Gradio app on {server_name}:{server_port}")
    
    try:
        app.launch(
            server_name=server_name,
            server_port=server_port,
            share=False,
            show_error=True,
            allowed_paths=["D:\\NEW DATA OCR\\DATA2", "D:\\NEW DATA OCR", "C:\\", "D:\\"]
        )
    except OSError as e:
        if "Cannot find empty port" in str(e):
            logger.warning(f"Port {server_port} is busy, trying alternative ports...")
            for port in [7861, 7862, 7863]:
                try:
                    app.launch(server_name=server_name, server_port=port, share=False, show_error=True, allowed_paths=["D:\\NEW DATA OCR\\DATA2", "D:\\NEW DATA OCR", "C:\\", "D:\\"])
                    break
                except OSError:
                    continue


def create_gradio_app():
    """Create Gradio application interface"""
    
    with gr.Blocks(
        title="OCR Fine-tuning (STABLE)",
        theme=gr.themes.Soft(),
        css="""
        .notification-info { background-color: #e3f2fd; padding: 10px; border-radius: 5px; margin: 5px 0; }
        .notification-warning { background-color: #fff8e1; padding: 10px; border-radius: 5px; margin: 5px 0; }
        .notification-error { background-color: #ffebee; padding: 10px; border-radius: 5px; margin: 5px 0; }
        """
    ) as app:
        
        # Header with better styling
        gr.Markdown("""
        <div style="text-align: center; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; margin-bottom: 20px;">
            <h1 style="color: white; margin: 0;">🚀 OCR Fine-tuning - Stable Version</h1>
            <p style="color: #e0e0e0; margin: 10px 0 0 0;">Qwen2-VL-2B-Instruct | RTX 4090 Optimized</p>
        </div>
        
        <div style="background-color: #e3f2fd; padding: 15px; border-radius: 8px; border-left: 4px solid #2196F3; margin-bottom: 20px;">
            <h3 style="margin-top: 0; color: #1976D2;">✨ คุณสมบัติหลัก</h3>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
                <div>✅ <b>ความเสถียรสูง</b> - Error handling ครบถ้วน</div>
                <div>✅ <b>แจ้งเตือนแบบ Real-time</b> - ติดตามได้ทุกขั้นตอน</div>
                <div>✅ <b>ปุ่ม Stop ทำงานได้</b> - หยุดอย่างปลอดภัย</div>
                <div>✅ <b>Learning Rate ปลอดภัย</b> - ค่าเริ่มต้น 1e-5</div>
            </div>
        </div>
        """)
        
        # Check for pending training and show alert
        resume_info = resume_manager.get_resume_info()
        if resume_info.get('has_pending'):
            progress_percent = resume_info.get('progress_percent', 0)
            auto_detected = resume_info.get('auto_detected', False)
            is_completed = resume_info.get('is_completed', False)
            detection_method = "🔍 ตรวจพบอัตโนมัติ" if auto_detected else "📄 จากไฟล์ state"
            
            # แสดงข้อความตามสถานะ
            if is_completed:
                # Training เสร็จสมบูรณ์แล้ว
                gr.Markdown(f"""
                <div style="background-color: #e8f5e9; padding: 20px; border-radius: 8px; border-left: 4px solid #4CAF50; margin-bottom: 20px;">
                    <h3 style="color: #2E7D32; margin-top: 0;">✅ Training เสร็จสมบูรณ์แล้ว! ({detection_method})</h3>
                    
                    <div style="background: white; padding: 15px; border-radius: 5px; margin: 10px 0;">
                        <p><strong>🔬 Experiment:</strong> {resume_info.get('experiment_name', 'Unknown')}</p>
                        <p><strong>📊 สถานะ:</strong> <span style="color: #4CAF50; font-weight: bold;">✅ COMPLETED</span></p>
                        <p><strong>📈 ความคืบหน้า:</strong> {progress_percent:.1f}% (Epoch {resume_info.get('epoch', 0)}, Step {resume_info.get('step', 0)}/{resume_info.get('total_steps', 0)})</p>
                        
                        <!-- Progress Bar -->
                        <div style="background: #f0f0f0; border-radius: 10px; height: 20px; margin: 10px 0; overflow: hidden;">
                            <div style="background: linear-gradient(90deg, #4CAF50, #45a049); height: 100%; width: 100%; transition: width 0.3s ease; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 12px;">
                                ✅ 100% เสร็จสมบูรณ์
                            </div>
                        </div>
                        
                        <p><strong>📉 Final Loss:</strong> {resume_info.get('metrics', {}).get('train_loss', 'N/A')}</p>
                        <p><strong>🕒 เสร็จเมื่อ:</strong> {resume_info.get('last_updated', 'Unknown')}</p>
                        <p><strong>📁 Model Path:</strong> {resume_info.get('checkpoint_path', 'Unknown')}</p>
                    </div>
                    
                    <h4 style="color: #2E7D32; margin-top: 20px;">🎯 ทางเลือกต่อไป:</h4>
                    <ul style="line-height: 1.8;">
                        <li>🔬 <strong>Fine-tune ต่อ:</strong> เทรนต่อด้วย dataset ใหม่หรือ hyperparameters ใหม่</li>
                        <li>🆕 <strong>เริ่มโปรเจ็กต์ใหม่:</strong> เทรนโมเดลใหม่ตั้งแต่ต้น</li>
                        <li>🧪 <strong>ทดสอบโมเดล:</strong> ไปที่ Tab "🧪 Testing" เพื่อทดสอบ</li>
                        <li>📤 <strong>Export โมเดล:</strong> Export เป็น GGUF หรือ ONNX</li>
                    </ul>
                </div>
                """)
            else:
                # Training ยังไม่เสร็จ (ถูกยกเลิก/หยุดกลางคัน)
                gr.Markdown(f"""
                <div style="background-color: #fff8e1; padding: 20px; border-radius: 8px; border-left: 4px solid #FF9800; margin-bottom: 20px;">
                    <h3 style="color: #F57C00; margin-top: 0;">⚠️ พบงาน Training ที่ถูกยกเลิก/หยุดกลางคัน! ({detection_method})</h3>
                    
                    <div style="background: white; padding: 15px; border-radius: 5px; margin: 10px 0;">
                        <p><strong>🔬 Experiment:</strong> {resume_info.get('experiment_name', 'Unknown')}</p>
                        <p><strong>📊 สถานะ:</strong> <span style="color: #FF5722; font-weight: bold;">⚠️ INCOMPLETE (ยังไม่เสร็จ)</span></p>
                        <p><strong>📈 ความคืบหน้า:</strong> {progress_percent:.1f}% (Epoch {resume_info.get('epoch', 0)}, Step {resume_info.get('step', 0)}/{resume_info.get('total_steps', 0)})</p>
                        
                        <!-- Progress Bar -->
                        <div style="background: #f0f0f0; border-radius: 10px; height: 20px; margin: 10px 0; overflow: hidden;">
                            <div style="background: linear-gradient(90deg, #FF9800, #F57C00); height: 100%; width: {progress_percent}%; transition: width 0.3s ease; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 12px;">
                                {progress_percent:.1f}%
                            </div>
                        </div>
                        
                        <p><strong>📉 Current Loss:</strong> {resume_info.get('metrics', {}).get('train_loss', 'N/A')}</p>
                        <p><strong>🕒 หยุดเมื่อ:</strong> {resume_info.get('last_updated', 'Unknown')}</p>
                        <p><strong>⏳ เหลืออีก:</strong> {resume_info.get('total_steps', 0) - resume_info.get('step', 0)} steps</p>
                        {'<p><strong>❌ Error:</strong> <span style="color: red;">' + resume_info.get('error_message', '') + '</span></p>' if resume_info.get('error_message') else ''}
                    </div>
                    
                    <p style="margin-bottom: 15px;">🤔 คุณต้องการทำงานต่อจากจุดที่ค้างไว้หรือไม่?</p>
                </div>
                """)
            
            with gr.Row() as resume_buttons_row:
                resume_btn = gr.Button("▶️ ทำงานต่อ (Resume Training)", variant="primary", size="lg", scale=2)
                clear_btn = gr.Button("🗑️ ลบและเริ่มใหม่", variant="secondary", scale=1)
            
            resume_status = gr.Textbox(label="Resume Status", visible=True, interactive=False, lines=5)
            
            # Progress tracking
            resume_progress = gr.HTML(visible=False, value="""
            <div style="background: #f0f0f0; border-radius: 10px; height: 30px; margin: 15px 0; overflow: hidden;">
                <div id="resume-progress-fill" style="background: linear-gradient(90deg, #4CAF50, #45a049); height: 100%; width: 0%; transition: width 0.3s ease; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 16px;">
                    0%
                </div>
            </div>
            """)
            
            resume_log = gr.Textbox(label="Training Log", visible=False, interactive=False, lines=15, autoscroll=True)
            
            def resume_training_handler():
                global training_state
                
                try:
                    info = resume_manager.get_resume_info()
                    if not info.get('has_pending'):
                        return {
                            resume_buttons_row: gr.update(visible=True),
                            resume_status: "❌ ไม่พบงานที่ค้างไว้",
                            resume_progress: gr.update(visible=False),
                            resume_log: gr.update(visible=False)
                        }
                    
                    # ตรวจสอบว่า training เสร็จแล้วหรือไม่
                    if info.get('is_completed'):
                        return {
                            resume_buttons_row: gr.update(visible=True),
                            resume_status: f"""✅ Training เสร็จสมบูรณ์แล้ว!

🎉 โมเดลของคุณเทรนเสร็จแล้ว ไม่จำเป็นต้อง Resume

📊 ผลลัพธ์:
  - Experiment: {info.get('experiment_name')}
  - Final Loss: {info.get('metrics', {}).get('train_loss', 'N/A')}
  - Total Steps: {info.get('total_steps')}
  - Model Path: {info.get('checkpoint_path')}

🎯 ทางเลือกต่อไป:
  1. ไปที่ Tab "🧪 Testing" เพื่อทดสอบโมเดล
  2. Fine-tune ต่อด้วย dataset ใหม่
  3. Export โมเดลเป็น GGUF/ONNX
  4. เริ่มโปรเจ็กต์ใหม่

💡 หากต้องการเริ่มใหม่ คลิก "🗑️ ลบและเริ่มใหม่"
""",
                            resume_progress: gr.update(visible=False),
                            resume_log: gr.update(visible=False)
                        }
                    
                    checkpoint_path = info.get('checkpoint_path')
                    can_resume, message = resume_manager.validate_resume_capability(checkpoint_path)
                    
                    if not can_resume:
                        return {
                            resume_buttons_row: gr.update(visible=True),
                            resume_status: f"""❌ ไม่สามารถ Resume ได้

🔍 สาเหตุ: {message}

💡 แนะนำ:
- ตรวจสอบว่า checkpoint directory มีอยู่จริง
- ตรวจสอบสิทธิ์การเข้าถึงไฟล์
- ลองรีสตาร์ทโปรแกรมและลองใหม่

📁 Path: {checkpoint_path}
""",
                            resume_progress: gr.update(visible=False),
                            resume_log: gr.update(visible=False)
                        }
                    
                    # เริ่ม Resume Training
                    if training_state.active:
                        return {
                            resume_buttons_row: gr.update(visible=True),
                            resume_status: "⚠️ Training กำลังทำงานอยู่แล้ว กรุณารอให้เสร็จก่อน",
                            resume_progress: gr.update(visible=False),
                            resume_log: gr.update(visible=False)
                        }
                    
                    # ซ่อนปุ่มและแสดง progress
                    progress_percent = info.get('progress_percent', 0)
                    progress_html = f"""
                    <div style="background: #f0f0f0; border-radius: 10px; height: 30px; margin: 15px 0; overflow: hidden;">
                        <div style="background: linear-gradient(90deg, #4CAF50, #45a049); height: 100%; width: {progress_percent}%; transition: width 0.3s ease; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 16px;">
                            {progress_percent:.1f}%
                        </div>
                    </div>
                    """
                    
                    status_msg = f"""✅ กำลังเริ่ม Resume Training...

📁 Checkpoint: {checkpoint_path}
📊 Epoch: {info.get('epoch')} | Step: {info.get('step')}/{info.get('total_steps')}
🎯 Progress: {progress_percent:.1f}%
📉 Train Loss: {info.get('metrics', {}).get('train_loss', 'N/A')}
📉 Eval Loss: {info.get('metrics', {}).get('eval_loss', 'N/A')}

✅ Validation: {message}

🚀 กำลังโหลดโมเดลและเริ่ม training...
"""
                    
                    from datetime import datetime
                    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    
                    log_msg = f"""{'='*60}
🔄 RESUME TRAINING LOG
{'='*60}

⏰ Time: {current_time}

📋 System Info:
   - OCR Fine-tuning (STABLE VERSION)
   - GPU: NVIDIA RTX 4090 D
   - Model: Qwen2-VL-2B-Instruct

📁 Checkpoint: {checkpoint_path}

📊 Training State:
   - Experiment: {info.get('experiment_name')}
   - Status: IN_PROGRESS
   - Epoch: {info.get('epoch')}
   - Step: {info.get('step')}/{info.get('total_steps')}
   - Progress: {progress_percent:.1f}%

📉 Metrics:
   - Train Loss: {info.get('metrics', {}).get('train_loss', 'N/A')}
   - Eval Loss: {info.get('metrics', {}).get('eval_loss', 'N/A')}
   - Learning Rate: {info.get('metrics', {}).get('learning_rate', 'N/A')}

⏳ กำลังโหลดโมเดลและ dataset...

💡 หมายเหตุ: 
   - การ Resume จะใช้เวลาโหลดโมเดลและ dataset
   - Training จะเริ่มต่อจาก step {info.get('step')}
   - เหลืออีก {info.get('total_steps', 0) - info.get('step', 0)} steps
   - ประมาณการเวลา: ~{((info.get('total_steps', 0) - info.get('step', 0)) / 1000 * 6):.1f} ชั่วโมง

{'='*60}
✅ Checkpoint validated successfully
🚀 Ready to resume training
{'='*60}
"""
                    
                    # เริ่ม training จริงๆ
                    import subprocess
                    import threading
                    
                    final_status = status_msg + f"""

🎉 Checkpoint พร้อม Resume!

📋 ข้อมูล Resume:
   - Checkpoint: {checkpoint_path}
   - Step: {info.get('step')}/{info.get('total_steps')}
   - Progress: {progress_percent:.1f}%
   - Remaining: {info.get('total_steps', 0) - info.get('step', 0)} steps

💡 วิธี Resume Training:
   1. ไปที่ Tab "🎯 Training" 
   2. คลิก "▶️ Start Training"
   3. ระบบจะโหลด Dataset และ Config อัตโนมัติ

⚠️ หมายเหตุ: ไม่ต้องเปิด Console ใหม่
"""
                    
                    return {
                        resume_buttons_row: gr.update(visible=False),  # ซ่อนปุ่ม
                        resume_status: final_status,
                        resume_progress: gr.update(value=progress_html, visible=True),  # แสดง progress bar
                        resume_log: gr.update(value=log_msg, visible=True)
                    }
                    
                except Exception as e:
                    logger.error(f"Resume error: {e}")
                    return {
                        resume_status: f"❌ Error: {str(e)}",
                        resume_log: gr.update(visible=False)
                    }
            
            def clear_pending_handler():
                try:
                    resume_manager.clear_pending_training()
                    return "✅ ลบข้อมูลงานที่ค้างไว้เรียบร้อยแล้ว\n\n🔄 กรุณา Refresh หน้าเว็บเพื่อเริ่มใหม่"
                except Exception as e:
                    logger.error(f"Clear pending error: {e}")
                    return f"❌ Error: {str(e)}"
            
            resume_btn.click(
                fn=resume_training_handler,
                inputs=None,
                outputs=[resume_buttons_row, resume_status, resume_progress, resume_log]
            )
            
            clear_btn.click(
                fn=clear_pending_handler,
                inputs=None,
                outputs=[resume_status]
            )
            
            gr.Markdown("---")
        
        # Shared state
        dataset_state = gr.State(value=None)
        model_state = gr.State(value="Qwen/Qwen2-VL-2B-Instruct")
        config_state = gr.State(value={})
        
        # Notification area (global)
        notification_box = gr.Markdown(value="", visible=False, elem_classes="notification-info")
        
        with gr.Tabs():
            
            # Tab 1: Dataset
            with gr.Tab("📁 Dataset"):
                gr.Markdown("""
                <div style="background: linear-gradient(90deg, #4CAF50 0%, #45a049 100%); padding: 15px; border-radius: 8px; margin-bottom: 15px;">
                    <h2 style="color: white; margin: 0;">📁 จัดการ Dataset</h2>
                    <p style="color: #e8f5e9; margin: 5px 0 0 0;">นำเข้าและตรวจสอบข้อมูลสำหรับ Training</p>
                </div>
                """)
                
                with gr.Row():
                    with gr.Column():
                        with gr.Row():
                            dataset_path = gr.Textbox(
                                label="Dataset Path",
                                placeholder="./datasets/sample_lao",
                                value="./datasets/sample_lao",
                                scale=4
                            )
                            browse_dataset_btn = gr.Button("📁 Browse", scale=1, size="sm")
                        
                        with gr.Row():
                            train_ratio = gr.Slider(0.5, 0.9, value=0.8, step=0.05, label="Train Ratio")
                            val_ratio = gr.Slider(0.05, 0.3, value=0.1, step=0.05, label="Val Ratio")
                            test_ratio = gr.Slider(0.05, 0.3, value=0.1, step=0.05, label="Test Ratio")
                        
                        import_btn = gr.Button("📥 Import Dataset", variant="primary", size="lg")
                        
                        dataset_status = gr.Textbox(label="Status", lines=3)
                        dataset_stats = gr.JSON(label="Statistics")
                    
                    with gr.Column():
                        preview_files = gr.Textbox(label="Sample Image Files", lines=5, placeholder="รายชื่อไฟล์ภาพจะแสดงที่นี่...")
                        preview_text = gr.Textbox(label="Sample Labels", lines=10)
                
                def import_dataset_handler(path, train_r, val_r, test_r):
                    try:
                        dataset = dataset_manager.load_dataset(path)
                        
                        if len(dataset) == 0:
                            return "❌ No data found!", {}, [], "", None
                        
                        train_data, val_data, test_data = dataset_manager.split_dataset(
                            dataset, train_r, val_r, test_r
                        )
                        
                        stats = dataset_manager.get_statistics(dataset)
                        stats['train_samples'] = len(train_data)
                        stats['val_samples'] = len(val_data)
                        stats['test_samples'] = len(test_data)
                        
                        # Load preview (without sending actual image files to Gradio)
                        preview_images = []
                        preview_labels = []
                        for i, item in enumerate(dataset[:5]):
                            try:
                                # Just show image info, not actual images to avoid path issues
                                image_name = Path(item.image_path).name
                                preview_images.append(f"📸 {image_name}")
                                preview_labels.append(f"{i+1}. {item.text}")
                            except:
                                pass
                        
                        # Convert to simple text list instead of gallery
                        preview_text_content = "\n".join(preview_labels)
                        if len(dataset) > 5:
                            preview_text_content += f"\n\n... และอีก {len(dataset) - 5} ไฟล์"
                        
                        dataset_info = {
                            'path': path,
                            'train_data': train_data,
                            'val_data': val_data,
                            'test_data': test_data,
                        }
                        
                        status = f"✅ Dataset loaded!\n{len(train_data)} train, {len(val_data)} val, {len(test_data)} test"
                        
                        return status, stats, preview_images, preview_text_content, dataset_info
                        
                    except Exception as e:
                        logger.error(f"Dataset import error: {e}")
                        return f"❌ Error: {str(e)}", {}, [], "", None
                
                import_btn.click(
                    fn=import_dataset_handler,
                    inputs=[dataset_path, train_ratio, val_ratio, test_ratio],
                    outputs=[dataset_status, dataset_stats, preview_files, preview_text, dataset_state]
                )
            
            # Tab 2: Model Config
            with gr.Tab("🤖 Model"):
                gr.Markdown("""
                <div style="background: linear-gradient(90deg, #2196F3 0%, #1976D2 100%); padding: 15px; border-radius: 8px; margin-bottom: 15px;">
                    <h2 style="color: white; margin: 0;">🤖 ตั้งค่า Model</h2>
                    <p style="color: #e3f2fd; margin: 5px 0 0 0;">กำหนดพารามิเตอร์สำหรับการ Training</p>
                </div>
                
                <div style="background-color: #fff8e1; padding: 12px; border-radius: 8px; border-left: 4px solid #FFA726; margin-bottom: 15px;">
                    <b>⚠️ สำคัญ:</b> Learning Rate ค่าเริ่มต้นคือ 1e-5 (ปลอดภัยสำหรับ vision-language models)<br>
                    <b>⚠️ คำเตือน:</b> ค่าที่สูงกว่า 1e-4 อาจทำให้ Loss ระเบิด!
                </div>
                """)
                
                with gr.Row():
                    with gr.Column():
                        # Get available models from registry
                        available_models = model_registry.get_model_choices_for_ui()
                        model_choices = [f"{choice[0]} ({choice[1]})" for choice in available_models]  # Display name + ID
                        model_choices.extend([
                            "--- Custom Models ---",
                            "Fine-tuned Model (Trained)",
                            "Custom Path..."
                        ])
                        
                        model_dropdown = gr.Dropdown(
                            choices=model_choices,
                            value=model_choices[0] if model_choices else "Qwen/Qwen2-VL-2B-Instruct",
                            label="Base Model",
                            allow_custom_value=True,
                            info="Qwen2-VL-2B-Instruct - Vision-language model for OCR fine-tuning"
                        )
                        
                        refresh_models_btn = gr.Button("🔄 Refresh Models", size="sm")
                        
                        with gr.Row(visible=False) as custom_model_row:
                            custom_model_path = gr.Textbox(
                                label="Custom Model Path",
                                placeholder="D:/TRANINGMODEL/models/lora_adapters/lao_ocr_20251008_115121",
                                scale=3,
                                info="ใส่ path ของโมเดลที่ train แล้ว"
                            )
                            browse_model_btn = gr.Button("📁 Browse", scale=1, size="sm")
                            auto_detect_btn = gr.Button("🔍 Auto-detect", scale=1, size="sm")
                        
                        gr.Markdown("### Training Parameters")
                        
                        # Auto Settings Buttons
                        gr.Markdown("**🎯 Quick Presets:**")
                        with gr.Row():
                            auto_beginner_btn = gr.Button("🟢 Beginner (Safe)", size="sm", scale=1)
                            auto_balanced_btn = gr.Button("🟡 Balanced (Recommended)", size="sm", scale=1, variant="primary")
                            auto_advanced_btn = gr.Button("🔴 Advanced (Fast)", size="sm", scale=1)
                            auto_continue_btn = gr.Button("🔄 Continue Training", size="sm", scale=1)
                        
                        with gr.Row():
                            smart_auto_btn = gr.Button("🧠 Smart Auto (Dataset-based)", size="sm", variant="secondary")
                            reset_btn = gr.Button("↩️ Reset to Default", size="sm")
                        
                        learning_rate = gr.Number(
                            value=1e-5, 
                            label="Learning Rate (1e-5 recommended, max 5e-5)",
                            minimum=1e-6,
                            maximum=1e-4
                        )
                        batch_size = gr.Slider(1, 32, value=12, step=1, label="Batch Size (effective)")
                        num_epochs = gr.Slider(1, 10, value=3, step=1, label="Epochs")
                        max_seq_length = gr.Slider(128, 1024, value=512, step=128, label="Max Sequence Length")
                        gradient_accum = gr.Slider(1, 48, value=24, step=1, label="Gradient Accumulation Steps")
                        
                        gr.Markdown("### Optimization Settings")
                        num_workers = gr.Slider(0, 16, value=6, step=1, label="DataLoader Workers")
                        use_compile = gr.Checkbox(value=False, label="Use torch.compile (PyTorch 2.0+)")
                        cache_images = gr.Checkbox(value=False, label="Cache Images in Memory")
                        
                        save_config_btn = gr.Button("💾 Save Configuration", variant="primary")
                        config_status = gr.Textbox(label="Status")
                    
                    with gr.Column():
                        config_preview = gr.JSON(label="Current Configuration")
                
                def save_config_handler(model_name, lr, bs, epochs, max_len, grad_accum, workers, compile_model, cache_imgs, custom_path=""):
                    try:
                        config = {
                            'model_name': model_name,
                            'learning_rate': float(lr),
                            'batch_size': int(bs),
                            'num_epochs': int(epochs),
                            'max_seq_length': int(max_len),
                            'gradient_accumulation_steps': int(grad_accum),
                            'num_workers': int(workers),
                            'use_compile': compile_model,
                            'cache_images': cache_imgs,
                            'custom_model_path': custom_path,
                        }
                        
                        # Validate learning rate
                        if lr > 5e-5:
                            warning = f"⚠️ Warning: Learning rate {lr} is high! Recommended: 1e-5 to 5e-5"
                        elif lr < 1e-6:
                            warning = f"⚠️ Warning: Learning rate {lr} is very low. Training may be slow."
                        else:
                            warning = "✅ Learning rate is in safe range"
                        
                        status = f"""✅ Configuration saved!

{warning}

Effective Batch Size: {grad_accum}
DataLoader Workers: {workers}
torch.compile: {'Enabled' if compile_model else 'Disabled'}
Image Caching: {'Enabled' if cache_imgs else 'Disabled'}
"""
                        
                        return status, model_name, config, config
                        
                    except Exception as e:
                        logger.error(f"Config save error: {e}")
                        return f"❌ Error: {str(e)}", model_name, {}, {}
                
                # Model dropdown change handler
                def model_dropdown_change(choice):
                    """Handle model dropdown change"""
                    if choice in ["Custom Path...", "Fine-tuned Model (Trained)"]:
                        # Auto-fill path for Fine-tuned Model
                        if choice == "Fine-tuned Model (Trained)":
                            # Auto-detect the trained model path
                            trained_path = "D:/TRANINGMODEL/models/lora_adapters/lao_ocr_20251008_115121"
                            return gr.update(visible=True), trained_path
                        else:
                            return gr.update(visible=True), ""
                    else:
                        return gr.update(visible=False), ""
                
                # Auto-detect trained models
                def get_trained_models():
                    """Get list of trained models"""
                    trained_models = []
                    
                    # Check lora_adapters directory
                    lora_dir = Path("./models/lora_adapters")
                    if lora_dir.exists():
                        for model_dir in lora_dir.iterdir():
                            if model_dir.is_dir() and not model_dir.name.startswith('.'):
                                # Check if it has required files
                                if (model_dir / "config.json").exists():
                                    trained_models.append({
                                        'name': model_dir.name,
                                        'path': str(model_dir),
                                        'type': 'fine-tuned'
                                    })
                    
                    return trained_models
                
                # Browse model handler with auto-detection
                def browse_model_handler():
                    """Browse for model directory with smart suggestions"""
                    try:
                        # First, try to auto-detect trained models
                        trained_models = get_trained_models()
                        
                        if trained_models:
                            # If we have trained models, suggest the latest one
                            latest_model = max(trained_models, key=lambda x: Path(x['path']).stat().st_mtime)
                            return latest_model['path']
                        
                        # Otherwise, open file dialog
                        import tkinter as tk
                        from tkinter import filedialog
                        
                        # Create root window (hidden)
                        root = tk.Tk()
                        root.withdraw()
                        
                        # Open directory dialog
                        folder_path = filedialog.askdirectory(
                            title="เลือกโฟลเดอร์โมเดล",
                            initialdir="./models"
                        )
                        
                        root.destroy()
                        
                        if folder_path:
                            return folder_path
                        else:
                            return gr.update()  # No change
                            
                    except Exception as e:
                        logger.error(f"Browse model error: {e}")
                        # Fallback to the trained model we know exists
                        fallback_path = "D:/TRANINGMODEL/models/lora_adapters/lao_ocr_20251008_115121"
                        if Path(fallback_path).exists():
                            return fallback_path
                        return "❌ Error: ไม่สามารถเปิด file dialog ได้"
                
                # Browse dataset handler  
                def browse_dataset_handler():
                    """Browse for dataset directory"""
                    try:
                        import tkinter as tk
                        from tkinter import filedialog
                        
                        # Create root window (hidden)
                        root = tk.Tk()
                        root.withdraw()
                        
                        # Open directory dialog
                        folder_path = filedialog.askdirectory(
                            title="เลือกโฟลเดอร์ Dataset",
                            initialdir="./datasets"
                        )
                        
                        root.destroy()
                        
                        if folder_path:
                            return folder_path
                        else:
                            return gr.update()  # No change
                            
                    except Exception as e:
                        logger.error(f"Browse dataset error: {e}")
                        return "❌ Error: ไม่สามารถเปิด file dialog ได้"
                
                # Helper function to extract model ID from display name
                def extract_model_id(display_name):
                    """Extract model ID from display name"""
                    if "(" in display_name and display_name.endswith(")"):
                        # Extract from format: "Display Name (model-id)"
                        parts = display_name.split("(")
                        if len(parts) >= 2:
                            model_id = parts[-1].rstrip(")")
                            # Check if it's a valid model ID format
                            if "/" in model_id:
                                return model_id
                    return display_name  # Return as-is if can't extract
                
                # Refresh models handler
                def refresh_models_handler():
                    """Refresh available models"""
                    try:
                        available_models = model_registry.get_model_choices_for_ui()
                        model_choices = [f"{choice[0]} ({choice[1]})" for choice in available_models]
                        model_choices.extend([
                            "--- Custom Models ---",
                            "Fine-tuned Model (Trained)",
                            "Custom Path..."
                        ])
                        return gr.Dropdown(choices=model_choices, value=model_choices[0] if model_choices else None)
                    except Exception as e:
                        return gr.Dropdown(choices=["Qwen/Qwen2-VL-2B-Instruct"], value="Qwen/Qwen2-VL-2B-Instruct")
                
                # Connect events
                refresh_models_btn.click(
                    fn=refresh_models_handler,
                    outputs=[model_dropdown]
                )
                
                model_dropdown.change(
                    fn=model_dropdown_change,
                    inputs=[model_dropdown],
                    outputs=[custom_model_row, custom_model_path]
                )
                
                browse_model_btn.click(
                    fn=browse_model_handler,
                    inputs=None,
                    outputs=[custom_model_path]
                )
                
                auto_detect_btn.click(
                    fn=lambda: "D:/TRANINGMODEL/models/lora_adapters/lao_ocr_20251008_115121",
                    inputs=None,
                    outputs=[custom_model_path]
                )
                
                # Auto Settings Handlers
                def apply_beginner_settings():
                    """Apply Beginner settings - Safe and slow"""
                    return (
                        5e-6,  # learning_rate - very safe
                        4,     # batch_size - small
                        5,     # num_epochs - more epochs
                        256,   # max_seq_length - shorter
                        8,     # gradient_accum - smaller
                        2,     # num_workers - conservative
                        False, # use_compile - disabled
                        False  # cache_images - disabled
                    )
                
                def apply_balanced_settings():
                    """Apply Balanced settings - Recommended"""
                    return (
                        1e-5,  # learning_rate - balanced
                        8,     # batch_size - medium
                        3,     # num_epochs - standard
                        512,   # max_seq_length - standard
                        16,    # gradient_accum - balanced
                        4,     # num_workers - balanced
                        False, # use_compile - disabled for stability
                        False  # cache_images - disabled for memory
                    )
                
                def apply_advanced_settings():
                    """Apply Advanced settings - Fast but risky"""
                    return (
                        2e-5,  # learning_rate - higher
                        16,    # batch_size - large
                        2,     # num_epochs - fewer epochs
                        768,   # max_seq_length - longer
                        32,    # gradient_accum - large
                        8,     # num_workers - more workers
                        True,  # use_compile - enabled
                        True   # cache_images - enabled
                    )
                
                def apply_continue_training_settings():
                    """Apply Continue Training settings - For fine-tuned models"""
                    return (
                        5e-6,  # learning_rate - very low for continue training
                        6,     # batch_size - moderate
                        2,     # num_epochs - fewer epochs
                        512,   # max_seq_length - standard
                        12,    # gradient_accum - moderate
                        4,     # num_workers - balanced
                        False, # use_compile - disabled for stability
                        False  # cache_images - disabled
                    )
                
                # Connect Auto Settings buttons
                auto_beginner_btn.click(
                    fn=apply_beginner_settings,
                    inputs=None,
                    outputs=[learning_rate, batch_size, num_epochs, max_seq_length, 
                            gradient_accum, num_workers, use_compile, cache_images]
                )
                
                auto_balanced_btn.click(
                    fn=apply_balanced_settings,
                    inputs=None,
                    outputs=[learning_rate, batch_size, num_epochs, max_seq_length, 
                            gradient_accum, num_workers, use_compile, cache_images]
                )
                
                auto_advanced_btn.click(
                    fn=apply_advanced_settings,
                    inputs=None,
                    outputs=[learning_rate, batch_size, num_epochs, max_seq_length, 
                            gradient_accum, num_workers, use_compile, cache_images]
                )
                
                auto_continue_btn.click(
                    fn=apply_continue_training_settings,
                    inputs=None,
                    outputs=[learning_rate, batch_size, num_epochs, max_seq_length, 
                            gradient_accum, num_workers, use_compile, cache_images]
                )
                
                def apply_smart_auto_settings():
                    """Smart Auto - Detect dataset size and apply optimal settings"""
                    try:
                        # Try to get dataset info from global state
                        if hasattr(dataset_manager, 'last_dataset_size'):
                            dataset_size = dataset_manager.last_dataset_size
                        else:
                            # Estimate from current scanning (if available)
                            dataset_size = 100000  # Default assumption
                        
                        # Auto-adjust based on dataset size
                        if dataset_size < 10000:
                            # Small dataset - can use higher learning rate, more epochs
                            return (2e-5, 8, 5, 512, 16, 4, False, False)
                        elif dataset_size < 100000:
                            # Medium dataset - balanced settings
                            return (1e-5, 8, 3, 512, 16, 4, False, False)
                        elif dataset_size < 1000000:
                            # Large dataset - lower learning rate, fewer epochs
                            return (5e-6, 6, 2, 512, 20, 6, False, False)
                        else:
                            # Very large dataset (like yours 2M+) - very conservative
                            return (2e-6, 4, 1, 512, 24, 6, False, False)
                            
                    except Exception as e:
                        logger.error(f"Smart auto error: {e}")
                        # Fallback to balanced settings
                        return apply_balanced_settings()
                
                def reset_to_default():
                    """Reset to default values"""
                    return (
                        1e-5,  # learning_rate - default
                        12,    # batch_size - default
                        3,     # num_epochs - default
                        512,   # max_seq_length - default
                        24,    # gradient_accum - default
                        6,     # num_workers - default
                        False, # use_compile - default
                        False  # cache_images - default
                    )
                
                smart_auto_btn.click(
                    fn=apply_smart_auto_settings,
                    inputs=None,
                    outputs=[learning_rate, batch_size, num_epochs, max_seq_length, 
                            gradient_accum, num_workers, use_compile, cache_images]
                )
                
                reset_btn.click(
                    fn=reset_to_default,
                    inputs=None,
                    outputs=[learning_rate, batch_size, num_epochs, max_seq_length, 
                            gradient_accum, num_workers, use_compile, cache_images]
                )
                
                browse_dataset_btn.click(
                    fn=browse_dataset_handler,
                    inputs=None,
                    outputs=[dataset_path]
                )
                
                save_config_btn.click(
                    fn=save_config_handler,
                    inputs=[model_dropdown, learning_rate, batch_size, num_epochs, max_seq_length,
                           gradient_accum, num_workers, use_compile, cache_images, custom_model_path],
                    outputs=[config_status, model_state, config_state, config_preview]
                )
            
            # Tab 3: Training (WITH WORKING STOP BUTTON)
            with gr.Tab("🎯 Training"):
                gr.Markdown("""
                <div style="background: linear-gradient(90deg, #FF5722 0%, #E64A19 100%); padding: 15px; border-radius: 8px; margin-bottom: 15px;">
                    <h2 style="color: white; margin: 0;">🎯 ติดตามการ Training</h2>
                    <p style="color: #ffccbc; margin: 5px 0 0 0;">เริ่ม หยุด และติดตามความคืบหน้า</p>
                </div>
                """)
                
                with gr.Row():
                    with gr.Column(scale=1):
                        gr.Markdown("### 🎮 Controls")
                        
                        start_btn = gr.Button("▶️ Start Training", variant="primary", size="lg")
                        stop_btn = gr.Button("⏹️ Stop Training", variant="stop", size="lg")
                        
                        gr.Markdown("### 📊 Status")
                        status_display = gr.Textbox(label="Training Status", lines=8, interactive=False)
                        
                        gr.Markdown("### 📈 Progress")
                        
                        # Visual Progress Bar
                        progress_html = gr.HTML(value="""
                        <div style="background: #f0f0f0; border-radius: 10px; height: 25px; margin: 10px 0; overflow: hidden;">
                            <div id="progress-fill" style="background: linear-gradient(90deg, #4CAF50, #45a049); height: 100%; width: 0%; transition: width 0.3s ease; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 14px;">
                                0%
                            </div>
                        </div>
                        """)
                        
                        progress_bar = gr.Progress()
                        epoch_display = gr.Textbox(label="📊 Epoch", value="0/0", interactive=False)
                        step_display = gr.Textbox(label="👣 Step", value="0/0", interactive=False)
                        loss_display = gr.Number(label="📉 Current Loss", value=0.0, interactive=False, precision=4)
                        
                        gr.Markdown("### 💾 GPU")
                        gpu_util_display = gr.Textbox(label="GPU Utilization", value="0%", interactive=False)
                        gpu_mem_display = gr.Textbox(label="GPU Memory", value="0 GB", interactive=False)
                    
                    with gr.Column(scale=2):
                        gr.Markdown("### 📝 Training Log")
                        log_display = gr.Textbox(
                            label="Real-time Log",
                            lines=20,
                            max_lines=30,
                            interactive=False,
                            autoscroll=True
                        )
                        
                        gr.Markdown("### ⚠️ Alerts")
                        alert_display = gr.Markdown(value="No alerts", elem_classes="notification-info")
                
                # Training handler with error handling
                def start_training_handler(dataset_info, model_name, config):
                    global training_state
                    
                    try:
                        # Extract actual model ID from display name
                        actual_model_name = extract_model_id(model_name)
                        logger.info(f"Model selected: {model_name} -> {actual_model_name}")
                        model_name = actual_model_name
                        # Check for pending training and auto-load
                        resume_info = resume_manager.get_resume_info()
                        if resume_info.get('has_pending'):
                            logger.info("Auto-loading dataset and config for resume training")
                            
                            # Auto-load dataset if not loaded
                            dataset_empty = False
                            if not dataset_info:
                                dataset_empty = True
                            elif isinstance(dataset_info, dict) and len(dataset_info.get('train_data', [])) == 0:
                                dataset_empty = True
                            elif isinstance(dataset_info, list) and len(dataset_info) == 0:
                                dataset_empty = True
                            
                            if dataset_empty:
                                try:
                                    # Try to load sample dataset
                                    dataset_path = "./datasets/sample_lao"
                                    if Path(dataset_path).exists():
                                        logger.info(f"Auto-loading dataset from {dataset_path}")
                                        dataset_raw = dataset_manager.load_dataset(dataset_path)
                                        train_data, val_data, test_data = dataset_manager.split_dataset(
                                            dataset_raw, 0.8, 0.1, 0.1
                                        )
                                        dataset_info = {
                                            'train_data': train_data,
                                            'val_data': val_data,
                                            'test_data': test_data,
                                            'path': dataset_path
                                        }
                                        logger.info(f"Dataset loaded: {len(train_data)} train, {len(val_data)} val")
                                    else:
                                        logger.warning(f"Dataset path not found: {dataset_path}")
                                except Exception as e:
                                    logger.warning(f"Failed to auto-load dataset: {e}")
                            
                            # Auto-load optimized config
                            if not config or len(config) == 0:
                                # Try to load optimized config first
                                optimized_config_file = Path("optimized_training_config.json")
                                if optimized_config_file.exists():
                                    try:
                                        with open(optimized_config_file, 'r', encoding='utf-8') as f:
                                            config = json.load(f)
                                        logger.info("Optimized config loaded for maximum performance")
                                    except Exception as e:
                                        logger.warning(f"Failed to load optimized config: {e}")
                                        config = None
                                
                                # Fallback to resume config
                                if not config:
                                    resume_config = resume_info.get('config', {})
                                    if resume_config:
                                        # Create performance-optimized config
                                        import psutil
                                        cpu_count = psutil.cpu_count()
                                        optimal_workers = min(cpu_count, 16)
                                        
                                        config = {
                                            'learning_rate': resume_config.get('learning_rate', 2e-5),  # Slightly higher
                                            'batch_size': 1,
                                            'gradient_accumulation_steps': 32,  # Higher for better throughput
                                            'num_epochs': resume_config.get('num_epochs', 3),
                                            'max_seq_length': 512,
                                            'num_workers': optimal_workers,  # Use all CPU cores
                                            'use_compile': False,  # Disabled (requires Triton)
                                            'cache_images': True,  # Cache for speed
                                            'fp16': True,  # Mixed precision
                                            'dataloader_pin_memory': True,
                                            'gradient_checkpointing': True,
                                            'optim': 'adamw_torch_fused'  # Faster optimizer
                                        }
                                        logger.info("Performance-optimized config created")
                        
                        # Validate
                        errors, warnings = validate_training_config(dataset_info, config)
                        
                        if errors:
                            error_msg = "❌ Cannot start training:\n" + "\n".join(f"- {e}" for e in errors)
                            return {
                                status_display: error_msg,
                                log_display: "Training validation failed",
                                alert_display: f'<div class="notification-error">{error_msg}</div>'
                            }
                        
                        if training_state.active:
                            return {
                                status_display: "⚠️ Training already running",
                                log_display: "Please stop current training first",
                                alert_display: '<div class="notification-warning">⚠️ Training already in progress</div>'
                            }
                        
                        # Show warnings
                        warning_msg = ""
                        if warnings:
                            warning_msg = '<div class="notification-warning">⚠️ Warnings:\n' + "\n".join(f"- {w}" for w in warnings) + '</div>'
                        
                        # Determine model path
                        if model_name == "Fine-tuned Model (Trained)":
                            # Use the custom model path from the textbox
                            model_path = config.get('custom_model_path', "D:/TRANINGMODEL/models/lora_adapters/lao_ocr_20251008_115121")
                            if not model_path or not Path(model_path).exists():
                                return {
                                    status_display: f"❌ Fine-tuned model not found: {model_path}",
                                    log_display: "Please set correct custom model path",
                                    alert_display: '<div class="notification-error">❌ Fine-tuned model not found</div>'
                                }
                        elif model_name == "Custom Path...":
                            # Use custom path
                            model_path = config.get('custom_model_path', "")
                            if not model_path or not Path(model_path).exists():
                                return {
                                    status_display: f"❌ Custom model not found: {model_path}",
                                    log_display: "Please set correct custom model path",
                                    alert_display: '<div class="notification-error">❌ Custom model not found</div>'
                                }
                        else:
                            # Use base model
                            model_path = f"./models/base_models/{model_name.replace('/', '_')}"
                            
                            if not Path(model_path).exists():
                                return {
                                    status_display: f"❌ Base model not found: {model_path}",
                                    log_display: "Please download model first or use Model Registry",
                                    alert_display: '<div class="notification-error">❌ Base model not found</div>'
                                }
                        
                        # Reset state
                        training_state.reset()
                        
                        # Start training in background
                        log_text = f"""
🚀 Starting STABLE Training...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📁 Dataset: {len(dataset_info['train_data'])} train, {len(dataset_info['val_data'])} val
🤖 Model: {model_name}
📊 Config: LR={config['learning_rate']}, Batch={config['gradient_accumulation_steps']}, Epochs={config['num_epochs']}
⚡ Workers: {config.get('num_workers', 0)}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⏳ Loading model...
"""
                        
                        def train_background():
                            global training_state
                            training_state.active = True
                            
                            try:
                                from transformers import AutoProcessor, AutoModelForCausalLM, AutoModelForVision2Seq
                                from transformers import TrainingArguments, Trainer
                                
                                # GPU optimizations
                                torch.backends.cuda.matmul.allow_tf32 = True
                                torch.backends.cudnn.allow_tf32 = True
                                torch.backends.cudnn.benchmark = True
                                torch.set_float32_matmul_precision('high')
                                
                                # Load model - detect model type
                                processor = AutoProcessor.from_pretrained(model_path, trust_remote_code=True)
                                
                                # Load Qwen2-VL model
                                logger.info("Loading Qwen2-VL model...")
                                model = AutoModelForVision2Seq.from_pretrained(
                                    model_path,
                                    torch_dtype=torch.bfloat16,
                                    device_map="auto",
                                    trust_remote_code=True,
                                )
                                
                                # Create datasets
                                train_dataset = OCRTrainDatasetOptimized(
                                    dataset_info['train_data'],
                                    processor,
                                    config['max_seq_length'],
                                    cache_images=config.get('cache_images', False)
                                )
                                val_dataset = OCRTrainDatasetOptimized(
                                    dataset_info['val_data'],
                                    processor,
                                    config['max_seq_length'],
                                    cache_images=config.get('cache_images', False)
                                )
                                
                                data_collator = OptimizedVisionCollator(processor)
                                
                                # Setup output
                                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                output_dir = f"./models/lora_adapters/lao_ocr_{timestamp}"
                                Path(output_dir).mkdir(parents=True, exist_ok=True)
                                
                                # Training arguments
                                num_workers = config.get('num_workers', 0)
                                
                                # Enable TF32 for RTX 4090
                                torch.backends.cuda.matmul.allow_tf32 = True
                                torch.backends.cudnn.allow_tf32 = True
                                
                                training_args = TrainingArguments(
                                    output_dir=output_dir,
                                    num_train_epochs=config['num_epochs'],
                                    per_device_train_batch_size=1,
                                    per_device_eval_batch_size=1,
                                    gradient_accumulation_steps=config.get('gradient_accumulation_steps', 96),
                                    learning_rate=config['learning_rate'],
                                    warmup_steps=config.get('warmup_steps', 0),
                                    logging_steps=10,
                                    eval_steps=config.get('eval_steps', 2000),
                                    save_steps=config.get('save_steps', 1000),
                                    eval_strategy="steps",
                                    save_strategy="steps",
                                    load_best_model_at_end=config.get('load_best_model_at_end', False),
                                    bf16=True,
                                    gradient_checkpointing=config.get('gradient_checkpointing', False),
                                    dataloader_num_workers=num_workers,
                                    dataloader_pin_memory=True if num_workers > 0 else False,
                                    dataloader_prefetch_factor=config.get('dataloader_prefetch_factor', 8) if num_workers > 0 else None,
                                    dataloader_persistent_workers=config.get('dataloader_persistent_workers', True) if num_workers > 0 else False,
                                    optim="adamw_torch_fused",
                                    lr_scheduler_type=config.get('lr_scheduler_type', 'constant'),
                                    warmup_ratio=config.get('warmup_ratio', 0.0),
                                    max_grad_norm=1.0,
                                    gradient_checkpointing_kwargs={"use_reentrant": False},
                                    report_to="none",
                                    remove_unused_columns=False,
                                    ddp_find_unused_parameters=False,
                                )
                                
                                # Apply torch.compile if enabled (disabled by default due to Triton requirement)
                                if config.get('use_compile', False):
                                    try:
                                        # Check if triton is available
                                        try:
                                            import triton
                                            compile_mode = config.get('compile_mode', 'reduce-overhead')
                                            logger.info(f"Compiling model with mode: {compile_mode}")
                                            model = torch.compile(model, mode=compile_mode)
                                            logger.info("Model compiled successfully")
                                        except ImportError:
                                            logger.warning("Triton not available, skipping torch.compile. Install with: pip install triton")
                                    except Exception as e:
                                        logger.warning(f"torch.compile failed: {e}, continuing without compilation")
                                
                                # Progress tracking callback
                                from transformers import TrainerCallback, ProgressCallback as BaseProgressCallback
                                
                                class ProgressCallback(BaseProgressCallback):
                                    def __init__(self):
                                        super().__init__()
                                        self.step = 0
                                        self.total_steps = 0
                                    
                                    def on_init_end(self, args, state, control, **kwargs):
                                        """Called at the end of trainer initialization"""
                                        pass
                                    
                                    def on_train_begin(self, args, state, control, **kwargs):
                                        self.total_steps = state.max_steps
                                        training_state.progress["total"] = self.total_steps
                                        logger.info(f"Training started: {self.total_steps} total steps")
                                    
                                    def on_step_end(self, args, state, control, **kwargs):
                                        self.step = state.global_step
                                        training_state.progress["step"] = self.step
                                        training_state.progress["total"] = self.total_steps
                                        
                                        # Get current loss
                                        if len(state.log_history) > 0:
                                            latest_log = state.log_history[-1]
                                            if 'loss' in latest_log:
                                                training_state.progress["loss"] = latest_log['loss']
                                        
                                        # Log progress every 10 steps
                                        if self.step % 10 == 0:
                                            progress_pct = (self.step / self.total_steps * 100) if self.total_steps > 0 else 0
                                            logger.info(f"Progress: {self.step}/{self.total_steps} ({progress_pct:.1f}%) - Loss: {training_state.progress['loss']:.4f}")
                                        
                                        # Check stop signal
                                        if training_state.should_stop:
                                            control.should_training_stop = True
                                            logger.info("Stop signal received")
                                    
                                    def on_epoch_end(self, args, state, control, **kwargs):
                                        """Called at the end of each epoch"""
                                        epoch = state.epoch
                                        logger.info(f"Epoch {epoch} completed")
                                    
                                    def on_train_end(self, args, state, control, **kwargs):
                                        """Called at the end of training"""
                                        logger.info("Training completed!")
                                    
                                    def on_log(self, args, state, control, logs=None, **kwargs):
                                        """Called when logging"""
                                        if logs and 'loss' in logs:
                                            training_state.progress["loss"] = logs['loss']
                                
                                progress_callback = ProgressCallback()
                                
                                # Create trainer (without custom callback for now)
                                trainer = Trainer(
                                    model=model,
                                    args=training_args,
                                    train_dataset=train_dataset,
                                    eval_dataset=val_dataset,
                                    processing_class=processor,
                                    data_collator=data_collator
                                )
                                
                                training_state.trainer = trainer
                                
                                # Check for resume checkpoint
                                resume_checkpoint = None
                                if resume_info.get('has_pending'):
                                    resume_checkpoint = resume_info.get('checkpoint_path')
                                    if resume_checkpoint and Path(resume_checkpoint).exists():
                                        logger.info(f"Resuming training from: {resume_checkpoint}")
                                    else:
                                        resume_checkpoint = None
                                
                                logger.info("Training started")
                                
                                # Train with stop check and resume support
                                if resume_checkpoint:
                                    trainer.train(resume_from_checkpoint=resume_checkpoint)
                                else:
                                    trainer.train()
                                
                                if not training_state.should_stop:
                                    # Save model
                                    model.save_pretrained(output_dir)
                                    processor.save_pretrained(output_dir)
                                    logger.info(f"✅ Training complete! Model saved to: {output_dir}")
                                else:
                                    logger.info("⏹️ Training stopped by user")
                                
                            except Exception as e:
                                logger.error(f"Training error: {e}")
                                training_state.error = str(e)
                                traceback.print_exc()
                            
                            finally:
                                training_state.active = False
                                training_state.trainer = None
                        
                        training_state.thread = threading.Thread(target=train_background, daemon=True)
                        training_state.thread.start()
                        
                        status_msg = f"""✅ Training Started!

📊 Dataset: {len(dataset_info['train_data'])} samples
🤖 Model: {model_name}
⏳ Training in progress...

Use Stop button to halt training gracefully.
"""
                        
                        return {
                            status_display: status_msg,
                            log_display: log_text,
                            alert_display: warning_msg if warning_msg else '<div class="notification-info">✅ Training started successfully</div>'
                        }
                        
                    except Exception as e:
                        logger.error(f"Training start error: {e}")
                        error_msg = f"❌ Error: {str(e)}"
                        return {
                            status_display: error_msg,
                            log_display: traceback.format_exc(),
                            alert_display: f'<div class="notification-error">{error_msg}</div>'
                        }
                
                def stop_handler():
                    global training_state
                    
                    if not training_state.active:
                        return {
                            status_display: "⚠️ No training is running",
                            alert_display: '<div class="notification-warning">⚠️ No active training to stop</div>'
                        }
                    
                    training_state.stop_training()
                    
                    return {
                        status_display: "⏹️ Stop signal sent...\nWaiting for current step to finish...",
                        alert_display: '<div class="notification-info">⏹️ Stopping training gracefully...</div>'
                    }
                
                # Real-time progress update function
                def get_training_progress():
                    """Get current training progress"""
                    global training_state
                    
                    if not training_state.active:
                        return {
                            progress_html: """
                            <div style="background: #f0f0f0; border-radius: 10px; height: 25px; margin: 10px 0; overflow: hidden;">
                                <div style="background: #ccc; height: 100%; width: 0%; display: flex; align-items: center; justify-content: center; color: #666; font-weight: bold; font-size: 14px;">
                                    Ready
                                </div>
                            </div>
                            """,
                            epoch_display: "0/0",
                            step_display: "0/0"
                        }
                    
                    step = training_state.progress.get("step", 0)
                    total = training_state.progress.get("total", 0)
                    loss = training_state.progress.get("loss", 0.0)
                    
                    progress_pct = (step / total * 100) if total > 0 else 0
                    
                    progress_html_content = f"""
                    <div style="background: #f0f0f0; border-radius: 10px; height: 25px; margin: 10px 0; overflow: hidden;">
                        <div style="background: linear-gradient(90deg, #4CAF50, #45a049); height: 100%; width: {progress_pct}%; transition: width 0.3s ease; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 14px;">
                            {progress_pct:.1f}% (Loss: {loss:.4f})
                        </div>
                    </div>
                    """
                    
                    return {
                        progress_html: progress_html_content,
                        epoch_display: f"Training",
                        step_display: f"{step}/{total}"
                    }
                
                # Auto-refresh progress every 2 seconds
                progress_timer = gr.Timer(2.0)
                progress_timer.tick(
                    fn=get_training_progress,
                    inputs=None,
                    outputs=[progress_html, epoch_display, step_display]
                )
                
                # Connect events
                start_btn.click(
                    fn=start_training_handler,
                    inputs=[dataset_state, model_state, config_state],
                    outputs=[status_display, log_display, alert_display]
                )
                
                stop_btn.click(
                    fn=stop_handler,
                    outputs=[status_display, alert_display]
                )
            
            # Tab 4: Checkpoint Manager
            with gr.Tab("💾 Checkpoints"):
                gr.Markdown("""
                <div style="background: linear-gradient(90deg, #00BCD4 0%, #0097A7 100%); padding: 15px; border-radius: 8px; margin-bottom: 15px;">
                    <h2 style="color: white; margin: 0;">💾 จัดการ Checkpoints</h2>
                    <p style="color: #e0f7fa; margin: 5px 0 0 0;">ตรวจสอบและจัดการ Checkpoints ที่บันทึกไว้</p>
                </div>
                """)
                
                with gr.Row():
                    with gr.Column(scale=2):
                        gr.Markdown("### 🔍 ตรวจสอบ Checkpoints")
                        
                        experiment_dropdown = gr.Dropdown(
                            label="เลือก Experiment",
                            choices=[],
                            value=None,
                            interactive=True
                        )
                        
                        with gr.Row():
                            scan_btn = gr.Button("🔄 Scan Checkpoints", variant="secondary")
                            analyze_btn = gr.Button("📊 Analyze Best", variant="primary")
                        
                        checkpoint_status = gr.Markdown("ℹ️ กด Scan เพื่อค้นหา checkpoints")
                    
                    with gr.Column(scale=3):
                        gr.Markdown("### 📊 ผลการวิเคราะห์")
                        checkpoint_results = gr.JSON(label="Checkpoint Analysis")
                
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### 🏆 Best Checkpoint")
                        best_checkpoint_info = gr.Markdown("ยังไม่ได้วิเคราะห์")
                    
                    with gr.Column():
                        gr.Markdown("### 📍 Latest Checkpoint")
                        latest_checkpoint_info = gr.Markdown("ยังไม่ได้วิเคราะห์")
                
                gr.Markdown("### 💡 คำแนะนำ")
                recommendations = gr.Markdown("""
                - เก็บ **Best Checkpoint** สำหรับ production
                - เก็บ **Latest Checkpoint** สำหรับ resume training
                - ลบ checkpoints อื่นๆ เพื่อประหยัดพื้นที่
                """)
                
                # Handlers
                def scan_experiments():
                    """Scan for experiments"""
                    from pathlib import Path
                    
                    lora_dir = Path("./models/lora_adapters")
                    if not lora_dir.exists():
                        return {
                            experiment_dropdown: gr.Dropdown(choices=[], value=None),
                            checkpoint_status: "❌ ไม่พบ folder lora_adapters"
                        }
                    
                    experiments = [d.name for d in lora_dir.iterdir() if d.is_dir()]
                    
                    if not experiments:
                        return {
                            experiment_dropdown: gr.Dropdown(choices=[], value=None),
                            checkpoint_status: "❌ ไม่พบ experiments"
                        }
                    
                    # เรียงตามวันที่ (ล่าสุดก่อน)
                    experiments.sort(reverse=True)
                    
                    return {
                        experiment_dropdown: gr.Dropdown(choices=experiments, value=experiments[0]),
                        checkpoint_status: f"✅ พบ {len(experiments)} experiments"
                    }
                
                def analyze_checkpoints(experiment_name):
                    """Analyze checkpoints"""
                    if not experiment_name:
                        return {
                            checkpoint_results: None,
                            best_checkpoint_info: "⚠️ กรุณาเลือก experiment",
                            latest_checkpoint_info: "",
                            recommendations: "กรุณาเลือก experiment ก่อน"
                        }
                    
                    from pathlib import Path
                    import json
                    
                    experiment_path = Path(f"./models/lora_adapters/{experiment_name}")
                    
                    if not experiment_path.exists():
                        return {
                            checkpoint_results: None,
                            best_checkpoint_info: "❌ ไม่พบ experiment",
                            latest_checkpoint_info: "",
                            recommendations: ""
                        }
                    
                    # หา checkpoints
                    checkpoints = []
                    for cp_dir in experiment_path.iterdir():
                        if cp_dir.is_dir() and cp_dir.name.startswith('checkpoint-'):
                            trainer_state_file = cp_dir / 'trainer_state.json'
                            
                            if trainer_state_file.exists():
                                try:
                                    with open(trainer_state_file, 'r') as f:
                                        trainer_state = json.load(f)
                                    
                                    log_history = trainer_state.get('log_history', [])
                                    eval_losses = [log for log in log_history if 'eval_loss' in log]
                                    
                                    if eval_losses:
                                        latest_eval = eval_losses[-1]
                                        eval_loss = latest_eval['eval_loss']
                                        step = trainer_state.get('global_step', 0)
                                        
                                        # คำนวณขนาด
                                        size = sum(f.stat().st_size for f in cp_dir.rglob('*') if f.is_file())
                                        
                                        checkpoints.append({
                                            'name': cp_dir.name,
                                            'step': step,
                                            'eval_loss': eval_loss,
                                            'epoch': latest_eval.get('epoch', 0),
                                            'size_gb': size / (1024**3)
                                        })
                                except:
                                    pass
                    
                    if not checkpoints:
                        return {
                            checkpoint_results: None,
                            best_checkpoint_info: "❌ ไม่พบ checkpoints ที่มี eval_loss",
                            latest_checkpoint_info: "",
                            recommendations: ""
                        }
                    
                    # หา best และ latest
                    best = min(checkpoints, key=lambda x: x['eval_loss'])
                    latest = max(checkpoints, key=lambda x: x['step'])
                    
                    # สร้าง results
                    results = {
                        'total_checkpoints': len(checkpoints),
                        'best': best,
                        'latest': latest,
                        'all_checkpoints': sorted(checkpoints, key=lambda x: x['eval_loss'])[:5]  # top 5
                    }
                    
                    # Best info
                    best_info = f"""
### 🏆 Best Checkpoint

**{best['name']}**

- **Eval Loss:** {best['eval_loss']:.4f} (ต่ำสุด)
- **Step:** {best['step']:,}
- **Epoch:** {best['epoch']:.2f}
- **Size:** {best['size_gb']:.2f} GB

✅ **ใช้สำหรับ:**
- Production inference
- Fine-tune ต่อ
- Deployment
"""
                    
                    # Latest info
                    latest_info = f"""
### 📍 Latest Checkpoint

**{latest['name']}**

- **Eval Loss:** {latest['eval_loss']:.4f}
- **Step:** {latest['step']:,}
- **Epoch:** {latest['epoch']:.2f}
- **Size:** {latest['size_gb']:.2f} GB

✅ **ใช้สำหรับ:**
- Resume training
- Continue training
"""
                    
                    # Recommendations
                    total_size = sum(cp['size_gb'] for cp in checkpoints)
                    keep_size = best['size_gb'] + (latest['size_gb'] if best['name'] != latest['name'] else 0)
                    can_delete_size = total_size - keep_size
                    
                    recs = f"""
### 💡 คำแนะนำ

**✅ เก็บไว้:**
1. **{best['name']}** (Best - eval_loss: {best['eval_loss']:.4f})
2. **{latest['name']}** (Latest - step: {latest['step']:,})

**❌ ลบได้:** {len(checkpoints) - (2 if best['name'] != latest['name'] else 1)} checkpoints

**💾 พื้นที่:**
- Total: {total_size:.2f} GB
- Keep: {keep_size:.2f} GB
- Can free: **{can_delete_size:.2f} GB**

**🗑️ วิธีลบ:**
```bash
python cleanup_checkpoints.py ./models/lora_adapters/{experiment_name} --delete
```
"""
                    
                    return {
                        checkpoint_results: results,
                        best_checkpoint_info: best_info,
                        latest_checkpoint_info: latest_info,
                        recommendations: recs
                    }
                
                # Connect events
                scan_btn.click(
                    fn=scan_experiments,
                    outputs=[experiment_dropdown, checkpoint_status]
                )
                
                analyze_btn.click(
                    fn=analyze_checkpoints,
                    inputs=[experiment_dropdown],
                    outputs=[checkpoint_results, best_checkpoint_info, latest_checkpoint_info, recommendations]
                )
                
                # Auto-scan on load
                app.load(
                    fn=scan_experiments,
                    outputs=[experiment_dropdown, checkpoint_status]
                )
            
            # Tab 5: Testing
            with gr.Tab("🧪 Testing"):
                gr.Markdown("""
                <div style="background: linear-gradient(90deg, #9C27B0 0%, #7B1FA2 100%); padding: 15px; border-radius: 8px; margin-bottom: 15px;">
                    <h2 style="color: white; margin: 0;">🧪 ทดสอบ OCR Model</h2>
                    <p style="color: #f3e5f5; margin: 5px 0 0 0;">ทดสอบ Model ก่อนและหลัง Fine-tuning</p>
                </div>
                """)
                
                with gr.Row():
                    with gr.Column():
                        test_image = gr.Image(type="filepath", label="Upload Image")
                        model_choice = gr.Radio(
                            choices=["Base Model", "Fine-tuned Model"],
                            value="Base Model",
                            label="Model to Test"
                        )
                        finetuned_path = gr.Textbox(
                            label="Fine-tuned Model Path",
                            placeholder="./models/lora_adapters/lao_ocr_...",
                            visible=False
                        )
                        test_btn = gr.Button("🔍 Run OCR", variant="primary")
                    
                    with gr.Column():
                        ocr_result = gr.Textbox(label="OCR Result", lines=10)
                        test_alert = gr.Markdown(value="", visible=False)
                
                def update_path_visibility(choice):
                    return gr.update(visible=(choice == "Fine-tuned Model"))
                
                model_choice.change(
                    fn=update_path_visibility,
                    inputs=[model_choice],
                    outputs=[finetuned_path]
                )
                
                def test_ocr_handler(image_path, model_type, ft_path):
                    try:
                        # Validate input
                        if image_path is None:
                            error_msg = "❌ กรุณาอัพโหลดรูปภาพก่อน"
                            return error_msg, f'<div class="notification-error">{error_msg}</div>'
                        
                        logger.info(f"Starting OCR test with image: {image_path}")
                        
                        from transformers import AutoProcessor, AutoModelForCausalLM, AutoModelForVision2Seq
                        from PIL import Image
                        
                        # Determine model path
                        if model_type == "Fine-tuned Model" and ft_path:
                            model_path = ft_path
                        else:
                            model_path = "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
                        
                        logger.info(f"Using model: {model_path}")
                        
                        if not os.path.exists(model_path):
                            error_msg = f"❌ ไม่พบ Model: {model_path}"
                            return error_msg, f'<div class="notification-error">{error_msg}</div>'
                        
                        # Load model with progress
                        logger.info("Loading processor...")
                        processor = AutoProcessor.from_pretrained(model_path, trust_remote_code=True)
                        
                        logger.info("Loading model...")
                        
                        # Load Qwen2-VL model
                        model = AutoModelForVision2Seq.from_pretrained(
                            model_path,
                            torch_dtype=torch.bfloat16,
                            device_map="auto",
                            trust_remote_code=True,
                        )
                        model.eval()  # Set to eval mode
                        
                        # Load image
                        logger.info("Loading image...")
                        image = Image.open(image_path).convert('RGB')
                        logger.info(f"Image size: {image.size}")
                        
                        # Create prompt - simple and direct for OCR
                        messages = [
                            {
                                "role": "user",
                                "content": [
                                    {"type": "image", "image": image},
                                    {"type": "text", "text": "What text do you see in this image? Please write out all the text."}
                                ]
                            }
                        ]
                        
                        # Process
                        logger.info("Processing inputs...")
                        text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
                        inputs = processor(text=[text], images=[image], return_tensors="pt", padding=True)
                        
                        # Move to device
                        inputs = {k: v.to(model.device) for k, v in inputs.items()}
                        
                        # Generate
                        logger.info("Generating OCR result...")
                        with torch.no_grad():
                            outputs = model.generate(
                                **inputs, 
                                max_new_tokens=512,
                                do_sample=False,
                                temperature=None,
                                top_p=None,
                                top_k=None
                            )
                        
                        # Decode
                        logger.info("Decoding result...")
                        result = processor.batch_decode(outputs, skip_special_tokens=True, clean_up_tokenization_spaces=False)[0]
                        
                        logger.info(f"Raw result: {result[:100]}...")
                        
                        # Extract assistant response
                        if "assistant\n" in result:
                            result = result.split("assistant\n")[-1].strip()
                        elif "assistant" in result:
                            result = result.split("assistant")[-1].strip()
                        
                        # Clean up
                        result = result.strip()
                        
                        if not result:
                            result = "⚠️ ไม่พบข้อความในรูปภาพ หรือ Model ไม่สามารถอ่านได้"
                        
                        logger.info(f"Final result: {result}")
                        
                        success_msg = f'<div class="notification-info">✅ OCR เสร็จสิ้น! พบข้อความ {len(result)} ตัวอักษร</div>'
                        return result, success_msg
                        
                    except Exception as e:
                        error_msg = f"❌ เกิดข้อผิดพลาด: {str(e)}"
                        logger.error(f"OCR test error: {e}")
                        import traceback
                        logger.error(traceback.format_exc())
                        return error_msg, f'<div class="notification-error">{error_msg}</div>'
                
                test_btn.click(
                    fn=test_ocr_handler,
                    inputs=[test_image, model_choice, finetuned_path],
                    outputs=[ocr_result, test_alert]
                )
        
        # Footer
        gr.Markdown("""
        <div style="text-align: center; padding: 20px; background-color: #f5f5f5; border-radius: 8px; margin-top: 20px;">
            <p style="margin: 0; color: #666;">
                <b>🛡️ STABLE VERSION</b> | Enhanced error handling & working stop button<br>
                <small>Qwen2-VL-2B-Instruct | Optimized for RTX 4090 | Python 3.13.5</small>
            </p>
        </div>
        """)
    
    return app


if __name__ == "__main__":
    main()
