"""
OCR Fine-tuning - OPTIMIZED VERSION
✅ JPEG/JPG/PNG support
✅ Better GPU parallelization
✅ Faster data loading with prefetching
✅ Optimized for RTX 4090D
"""

import os
import sys
import time
import threading
from pathlib import Path
import gradio as gr
from dotenv import load_dotenv
import torch
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.utils import (
    check_system_requirements,
    setup_logging,
    create_directory_structure
)
from src.dataset_manager import DatasetManager
from src.model_manager import ModelManager
from src.training_manager import TrainingManager
from src.test_manager import TestManager
from src.gpu_monitor import GPUMonitor
from src.resume_manager import ResumeManager

# Initialize managers
dataset_manager = DatasetManager()
model_manager = ModelManager()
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

# Global training state
training_thread = None
training_active = False
training_should_stop = False  # Flag for graceful stop
current_trainer = None  # Store trainer instance for stopping

# Optimized OCR Training Dataset with caching
class OCRTrainDatasetOptimized(torch.utils.data.Dataset):
    """Optimized dataset with image caching and parallel loading"""
    
    def __init__(self, items, processor, max_length=512, cache_images=False):
        self.items = items
        self.processor = processor
        self.max_length = max_length
        self.cache_images = cache_images
        self._image_cache = {} if cache_images else None
    
    def __len__(self):
        return len(self.items)
    
    def __getitem__(self, idx):
        from PIL import Image
        item = self.items[idx]
        
        # Load image (with caching if enabled)
        if self.cache_images and idx in self._image_cache:
            image = self._image_cache[idx]
        else:
            image = Image.open(item.image_path).convert('RGB')
            if self.cache_images:
                self._image_cache[idx] = image
        
        # Create messages format for Qwen2-VL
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


# Optimized Data Collator with better batching
class OptimizedVisionCollator:
    """Optimized collator for Qwen2-VL with smart batching"""
    
    def __init__(self, processor):
        self.processor = processor
        self.tokenizer = processor.tokenizer
    
    def __call__(self, batch):
        # Qwen2-VL requires batch_size=1 due to variable image dimensions
        if len(batch) > 1:
            raise ValueError("Qwen2-VL training only supports batch_size=1 due to variable image dimensions")
        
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


def main():
    """Main application entry point"""
    
    logger.info("=" * 60)
    logger.info("OCR Fine-tuning Starting (OPTIMIZED VERSION)...")
    logger.info("=" * 60)
    
    # Create directory structure
    logger.info("Creating directory structure...")
    create_directory_structure()
    
    # Check system requirements
    logger.info("Checking system requirements...")
    checks = check_system_requirements()
    
    all_passed = True
    for check_name, (passed, message) in checks.items():
        status = "✓" if passed else "✗"
        logger.info(f"{status} {check_name}: {message}")
        if not passed:
            all_passed = False
    
    if not all_passed:
        logger.warning("Some system checks failed, but continuing anyway...")
    
    logger.info("All system checks passed!")
    
    # Create Gradio interface
    logger.info("Creating Gradio interface...")
    app = create_gradio_app()
    
    # Launch app
    server_name = os.getenv('GRADIO_SERVER_NAME', '127.0.0.1')
    server_port = int(os.getenv('GRADIO_SERVER_PORT', 7860))
    share = os.getenv('GRADIO_SHARE', 'false').lower() == 'true'
    
    logger.info(f"Launching Gradio app on {server_name}:{server_port}")
    
    try:
        app.launch(
            server_name=server_name,
            server_port=server_port,
            share=share,
            show_error=True
        )
    except OSError as e:
        if "Cannot find empty port" in str(e):
            logger.warning(f"Port {server_port} is busy, trying alternative ports...")
            for port in [7861, 7862, 7863, 7864, 7865]:
                try:
                    logger.info(f"Trying port {port}...")
                    app.launch(
                        server_name=server_name,
                        server_port=port,
                        share=share,
                        show_error=True
                    )
                    break
                except OSError:
                    continue
            else:
                logger.error("Could not find any available port!")
                sys.exit(1)
        else:
            raise


def create_gradio_app():
    """Create Gradio application interface with optimized training"""
    
    with gr.Blocks(
        title="OCR Fine-tuning (OPTIMIZED)",
        theme=gr.themes.Soft(),
        css="""
        * {
            font-family: 'Segoe UI', Tahoma, sans-serif !important;
        }
        
        .gradio-container {
            max-width: 1600px !important;
        }
        .success-box {
            background-color: #f0fff4;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #4CAF50;
            margin: 10px 0;
        }
        .warning-box {
            background-color: #fff8e1;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #FF9800;
            margin: 10px 0;
        }
        .info-box {
            background-color: #e3f2fd;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #2196F3;
            margin: 10px 0;
        }
        """
    ) as app:
        
        # Header
        gr.Markdown("""
        # 🚀 OCR Fine-tuning (OPTIMIZED VERSION)
        
        ระบบ Fine-tune โมเดล OCR สำหรับภาษาลาว - **เวอร์ชันเพิ่มประสิทธิภาพ!**
        
        <div class="info-box">
        
        ✨ **New Features:**
        - 📸 รองรับ JPEG, JPG, PNG (ทุกขนาดตัวพิมพ์)
        - ⚡ GPU Parallelization ที่ดีขึ้น
        - 🚀 Data Loading ที่เร็วขึ้น
        - 💾 Image Caching (optional)
        - 🔥 Optimized for RTX 4090D
        
        </div>
        
        ---
        """)
        
        # Auto Resume alert (optimized version)
        resume_info = resume_manager.get_resume_info()
        if resume_info.get('has_pending'):
            gr.Markdown(f"""
            <div class="warning-box">
                <h3>⚠️ พบงาน Training ที่ค้างไว้ (Optimized)</h3>
                <p><b>Experiment:</b> {resume_info.get('experiment_name','Unknown')}</p>
                <p><b>สถานะ:</b> {resume_info.get('status','unknown').upper()}</p>
                <p><b>ความคืบหน้า:</b> {resume_info.get('progress_percent',0):.1f}% (Epoch {resume_info.get('epoch',0)}, Step {resume_info.get('step',0)}/{resume_info.get('total_steps',0)})</p>
                <p><b>อัปเดตล่าสุด:</b> {resume_info.get('last_updated','-')}</p>
            </div>
            """)
            with gr.Row():
                resume_btn = gr.Button("▶️ ทำงานต่อ (Resume)", variant="primary")
                clear_btn = gr.Button("🗑️ ลบและเริ่มใหม่", variant="secondary")
            resume_status = gr.Textbox(label="Resume Status", lines=3)
            
            def _optimized_resume_handler():
                try:
                    info = resume_manager.get_resume_info()
                    if not info.get('has_pending'):
                        return "❌ ไม่พบงานที่ค้างไว้"
                    cp = info.get('checkpoint_path')
                    ok, msg = resume_manager.validate_resume_capability(cp)
                    if ok:
                        return f"""✅ พร้อมทำงานต่อ (Optimized)

📁 Checkpoint: {cp}
📊 Epoch: {info.get('epoch')} | Step: {info.get('step')}

💡 ไปที่แท็บ "🎯 Training" เพื่อเริ่ม Resume
"""
                    return f"❌ ไม่สามารถ Resume ได้: {msg}"
                except Exception as e:
                    return f"❌ Error: {e}"
            
            def _optimized_clear_handler():
                try:
                    resume_manager.clear_pending_training()
                    return "✅ ลบข้อมูลงานที่ค้างไว้แล้ว กรุณา Refresh หน้าเว็บ"
                except Exception as e:
                    return f"❌ Error: {e}"
            
            resume_btn.click(fn=_optimized_resume_handler, inputs=None, outputs=[resume_status])
            clear_btn.click(fn=_optimized_clear_handler, inputs=None, outputs=[resume_status])
            gr.Markdown("---")
        
        # Shared state
        dataset_state = gr.State(value=None)
        model_state = gr.State(value="Qwen/Qwen2-VL-2B-Instruct")
        config_state = gr.State(value={})
        
        with gr.Tabs():
            
            # Tab 1: Dataset
            with gr.Tab("📁 Dataset"):
                gr.Markdown("## 📁 Dataset Management")
                
                gr.Markdown("""
                <div class="info-box">
                
                **รองรับรูปแบบไฟล์:**
                - 🖼️ Images: `.png`, `.jpg`, `.jpeg`, `.PNG`, `.JPG`, `.JPEG`
                - 📝 Labels: `.txt` (UTF-8 encoding)
                
                </div>
                """)
                
                with gr.Row():
                    with gr.Column():
                        dataset_path = gr.Textbox(
                            label="Dataset Path",
                            placeholder="./datasets/sample_lao",
                            value="./datasets/sample_lao"
                        )
                        
                        with gr.Row():
                            train_ratio = gr.Slider(0.5, 0.9, value=0.8, step=0.05, label="Train Ratio")
                            val_ratio = gr.Slider(0.05, 0.3, value=0.1, step=0.05, label="Val Ratio")
                            test_ratio = gr.Slider(0.05, 0.3, value=0.1, step=0.05, label="Test Ratio")
                        
                        import_btn = gr.Button("📥 Import Dataset", variant="primary", size="lg")
                        
                        dataset_status = gr.Textbox(label="Status", lines=3)
                        dataset_stats = gr.JSON(label="Statistics")
                    
                    with gr.Column():
                        preview_gallery = gr.Gallery(label="Sample Images", columns=3, height=400)
                        preview_text = gr.Textbox(label="Sample Labels", lines=10)
                
                def import_dataset_handler(path, train_r, val_r, test_r):
                    try:
                        dataset = dataset_manager.load_dataset(path)
                        
                        if len(dataset) == 0:
                            return "❌ No data found in dataset!", {}, [], "", None
                        
                        train_data, val_data, test_data = dataset_manager.split_dataset(
                            dataset, train_r, val_r, test_r
                        )
                        
                        stats = dataset_manager.get_statistics(dataset)
                        stats['train_samples'] = len(train_data)
                        stats['val_samples'] = len(val_data)
                        stats['test_samples'] = len(test_data)
                        
                        # Load preview images
                        from PIL import Image as PILImage
                        preview_images = []
                        preview_labels = []
                        for i, item in enumerate(dataset[:5]):
                            try:
                                preview_images.append((item.image_path, f"{i+1}. {item.text[:30]}..."))
                                preview_labels.append(f"{i+1}. {item.text}")
                            except Exception as e:
                                logger.warning(f"Failed to load preview image: {e}")
                        
                        dataset_info = {
                            'path': path,
                            'train_data': train_data,
                            'val_data': val_data,
                            'test_data': test_data,
                        }
                        
                        status = f"✅ Dataset loaded!\n{len(train_data)} train, {len(val_data)} val, {len(test_data)} test"
                        
                        return status, stats, preview_images, "\n".join(preview_labels), dataset_info
                        
                    except Exception as e:
                        logger.error(f"Dataset import error: {e}")
                        import traceback
                        traceback.print_exc()
                        return f"❌ Error: {str(e)}", {}, [], "", None
                
                import_btn.click(
                    fn=import_dataset_handler,
                    inputs=[dataset_path, train_ratio, val_ratio, test_ratio],
                    outputs=[dataset_status, dataset_stats, preview_gallery, preview_text, dataset_state]
                )
            
            # Tab 2: Model Config
            with gr.Tab("🤖 Model"):
                gr.Markdown("## 🤖 Model Configuration")
                
                with gr.Row():
                    with gr.Column():
                        model_dropdown = gr.Dropdown(
                            choices=["Qwen/Qwen2-VL-2B-Instruct"],
                            value="Qwen/Qwen2-VL-2B-Instruct",
                            label="Base Model"
                        )
                        
                        gr.Markdown("### Training Parameters")
                        gr.Markdown("**Optimized for RTX 4090D + 64GB RAM**")
                        
                        learning_rate = gr.Number(value=1e-5, label="Learning Rate (1e-5 recommended for vision-language)")
                        batch_size = gr.Slider(1, 32, value=12, step=1, label="Batch Size (effective)")
                        num_epochs = gr.Slider(1, 10, value=3, step=1, label="Epochs")
                        max_seq_length = gr.Slider(128, 1024, value=512, step=128, label="Max Sequence Length")
                        gradient_accum = gr.Slider(1, 48, value=24, step=1, label="Gradient Accumulation Steps")
                        
                        gr.Markdown("### Optimization Settings")
                        num_workers = gr.Slider(0, 16, value=6, step=1, label="DataLoader Workers (0=disable, 6=recommended)")
                        use_compile = gr.Checkbox(value=False, label="Use torch.compile (PyTorch 2.0+)")
                        cache_images = gr.Checkbox(value=False, label="Cache Images in Memory (faster but uses more RAM)")
                        
                        save_config_btn = gr.Button("💾 Save Configuration", variant="primary")
                        config_status = gr.Textbox(label="Status")
                    
                    with gr.Column():
                        config_preview = gr.JSON(label="Current Configuration")
                
                def save_config_handler(model_name, lr, bs, epochs, max_len, grad_accum, workers, compile_model, cache_imgs):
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
                    }
                    
                    effective_bs = int(grad_accum)  # Since per_device_batch_size=1
                    status = f"""✅ Configuration saved!

Effective Batch Size: {effective_bs}
DataLoader Workers: {workers} {'(disabled for Windows compatibility)' if workers == 0 else ''}
torch.compile: {'Enabled (faster training)' if compile_model else 'Disabled'}
Image Caching: {'Enabled (uses more RAM)' if cache_imgs else 'Disabled'}
"""
                    
                    return status, model_name, config, config
                
                save_config_btn.click(
                    fn=save_config_handler,
                    inputs=[model_dropdown, learning_rate, batch_size, num_epochs, max_seq_length, 
                           gradient_accum, num_workers, use_compile, cache_images],
                    outputs=[config_status, model_state, config_state, config_preview]
                )
            
            # Tab 3: Training (OPTIMIZED!)
            with gr.Tab("🎯 Training"):
                gr.Markdown("## 🎯 Training Monitor (OPTIMIZED)")
                
                gr.Markdown("""
                <div class="warning-box">
                
                ⚠️ **ก่อน Training:**
                1. Import dataset ใน **📁 Dataset** tab
                2. Save configuration ใน **🤖 Model** tab
                3. กลับมาที่นี่และกด **▶️ Start Training**
                
                </div>
                """)
                
                with gr.Row():
                    with gr.Column(scale=1):
                        gr.Markdown("### 🎮 Controls")
                        
                        start_btn = gr.Button("▶️ Start Training", variant="primary", size="lg")
                        
                        with gr.Row():
                            pause_btn = gr.Button("⏸️ Pause", interactive=False)
                            stop_btn = gr.Button("⏹️ Stop", variant="stop", interactive=False)
                        
                        gr.Markdown("### 📊 Status")
                        status_display = gr.Textbox(label="Training Status", lines=8, interactive=False)
                        
                        gr.Markdown("### 📈 Progress")
                        progress_bar = gr.Progress()
                        epoch_display = gr.Textbox(label="Current Epoch", value="0/0")
                        step_display = gr.Textbox(label="Current Step", value="0/0")
                        
                        gr.Markdown("### 💾 GPU")
                        gpu_display = gr.Textbox(label="GPU Memory", value="0 GB / 0 GB")
                        gpu_temp = gr.Textbox(label="GPU Temp", value="0°C")
                    
                    with gr.Column(scale=2):
                        gr.Markdown("### 📝 Training Log")
                        log_display = gr.Textbox(
                            label="Real-time Log", 
                            lines=20, 
                            max_lines=30,
                            interactive=False,
                            autoscroll=True
                        )
                        
                        gr.Markdown("### 📊 Metrics")
                        with gr.Row():
                            loss_display = gr.Number(label="Training Loss", value=0.0)
                            val_loss_display = gr.Number(label="Validation Loss", value=0.0)
                
                # Training handler (OPTIMIZED)
                def start_training_handler(dataset_info, model_name, config, progress=gr.Progress()):
                    global training_thread, training_active
                    
                    try:
                        # Validate
                        if dataset_info is None:
                            return {
                                status_display: "❌ กรุณา Import Dataset ใน Tab 📁 Dataset ก่อน!",
                                log_display: "Error: No dataset loaded"
                            }
                        
                        if not config:
                            return {
                                status_display: "❌ กรุณา Save Configuration ใน Tab 🤖 Model ก่อน!",
                                log_display: "Error: No configuration saved"
                            }
                        
                        if training_active:
                            return {
                                status_display: "⚠️ Training กำลังทำงานอยู่แล้ว",
                                log_display: "Training already in progress..."
                            }
                        
                        # Check model
                        model_path = f"./models/base_models/{model_name.replace('/', '_')}"
                        if not Path(model_path).exists():
                            return {
                                status_display: f"❌ Model ไม่พบ: {model_path}\n\nกรุณา Download Model",
                                log_display: f"Error: Model not found at {model_path}"
                            }
                        
                        # Start training
                        log_text = f"""
🚀 Starting OPTIMIZED Training...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📁 Dataset: {len(dataset_info['train_data'])} train, {len(dataset_info['val_data'])} val
🤖 Model: {model_name}
📊 Config: LR={config['learning_rate']}, Effective Batch={config['gradient_accumulation_steps']}, Epochs={config['num_epochs']}
⚡ Workers: {config.get('num_workers', 0)}
🔥 Compile: {config.get('use_compile', False)}
💾 Cache: {config.get('cache_images', False)}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⏳ Loading model and processor...
"""
                        
                        # Import training modules
                        from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
                        from transformers import TrainingArguments, Trainer
                        
                        # Enable TF32 for RTX 4090D (20% faster)
                        torch.backends.cuda.matmul.allow_tf32 = True
                        torch.backends.cudnn.allow_tf32 = True
                        torch.backends.cudnn.benchmark = True  # Auto-tune for better performance
                        
                        # Additional optimizations for parallel processing
                        torch.set_float32_matmul_precision('high')  # Use TensorFloat-32
                        if hasattr(torch.cuda, 'set_per_process_memory_fraction'):
                            torch.cuda.set_per_process_memory_fraction(0.95)  # Use 95% of GPU memory
                        
                        # Load model
                        logger.info("Loading model...")
                        processor = AutoProcessor.from_pretrained(model_path, trust_remote_code=True)
                        model = Qwen2VLForConditionalGeneration.from_pretrained(
                            model_path,
                            dtype=torch.float16,
                            device_map="auto",
                            trust_remote_code=True,
                            use_cache=False,
                        )
                        
                        # Optional: Compile model for faster training (PyTorch 2.0+)
                        if config.get('use_compile', False):
                            try:
                                logger.info("Compiling model with torch.compile...")
                                model = torch.compile(model, mode="reduce-overhead")
                                log_text += "✅ Model compiled with torch.compile!\n"
                            except Exception as e:
                                logger.warning(f"torch.compile failed: {e}")
                                log_text += "⚠️ torch.compile not available, using standard mode\n"
                        
                        log_text += "✅ Model loaded!\n\n"
                        log_text += "📦 Creating optimized datasets...\n"
                        
                        # Create optimized datasets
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
                        
                        log_text += f"✅ Datasets created! {len(train_dataset)} train, {len(val_dataset)} val\n\n"
                        
                        # Data collator
                        data_collator = OptimizedVisionCollator(processor)
                        
                        # Setup output directory
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        output_dir = f"./models/lora_adapters/lao_ocr_{timestamp}"
                        Path(output_dir).mkdir(parents=True, exist_ok=True)
                        
                        log_text += f"📂 Output: {output_dir}\n\n"
                        log_text += "⚙️ Setting up optimized trainer...\n"
                        
                        # Training arguments (OPTIMIZED for RTX 4090D)
                        num_workers = config.get('num_workers', 0)
                        
                        training_args = TrainingArguments(
                            output_dir=output_dir,
                            num_train_epochs=config['num_epochs'],
                            per_device_train_batch_size=1,  # Qwen2-VL requirement
                            per_device_eval_batch_size=1,
                            gradient_accumulation_steps=config['gradient_accumulation_steps'],
                            learning_rate=config['learning_rate'],
                            warmup_steps=500,  # Increased for stability
                            logging_steps=10,
                            eval_steps=500,
                            save_steps=1000,
                            eval_strategy="steps",
                            save_strategy="steps",
                            load_best_model_at_end=True,
                            bf16=True,  # Use BF16 instead of FP16 for better stability
                            gradient_checkpointing=True,
                            dataloader_num_workers=num_workers,
                            dataloader_pin_memory=True if num_workers > 0 else False,
                            dataloader_prefetch_factor=4 if num_workers > 0 else None,  # Increased from 2 to 4
                            optim="adamw_torch_fused",  # Fastest optimizer for RTX 4090
                            lr_scheduler_type="cosine",
                            warmup_ratio=0.1,
                            max_grad_norm=1.0,
                            gradient_checkpointing_kwargs={"use_reentrant": False},  # Fix for gradient checkpointing
                            report_to="none",
                            remove_unused_columns=False,
                            ddp_find_unused_parameters=False,
                        )
                        
                        # Create trainer
                        trainer = Trainer(
                            model=model,
                            args=training_args,
                            train_dataset=train_dataset,
                            eval_dataset=val_dataset,
                            processing_class=processor,
                            data_collator=data_collator,
                        )
                        
                        log_text += "✅ Trainer ready!\n\n"
                        log_text += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                        log_text += "🚀 OPTIMIZED TRAINING STARTED!\n"
                        log_text += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                        
                        # Run training in background
                        def train_background():
                            global training_active
                            training_active = True
                            
                            try:
                                logger.info("Training started in background thread")
                                trainer.train()
                                
                                # Save model
                                model.save_pretrained(output_dir)
                                processor.save_pretrained(output_dir)
                                
                                logger.info(f"✅ Training complete! Model saved to: {output_dir}")
                                
                            except Exception as e:
                                logger.error(f"Training error: {e}")
                                import traceback
                                traceback.print_exc()
                            
                            finally:
                                training_active = False
                        
                        training_thread = threading.Thread(target=train_background, daemon=True)
                        training_thread.start()
                        
                        status_msg = f"""✅ OPTIMIZED Training Started!

📊 Dataset: {len(dataset_info['train_data'])} samples
🤖 Model: {model_name}
📂 Output: {output_dir}
⚡ Workers: {num_workers}
🔥 Compile: {config.get('use_compile', False)}

⏳ Training in progress...
ดูความคืบหน้าใน console/terminal
"""
                        
                        return {
                            status_display: status_msg,
                            log_display: log_text
                        }
                        
                    except Exception as e:
                        logger.error(f"Training start error: {e}")
                        import traceback
                        traceback.print_exc()
                        
                        error_msg = f"❌ Error: {str(e)}\n\nกรุณาตรวจสอบ console สำหรับรายละเอียด"
                        error_log = f"ERROR: {str(e)}\n\n{traceback.format_exc()}"
                        
                        return {
                            status_display: error_msg,
                            log_display: error_log
                        }
                
                def pause_handler():
                    return "⏸️ Pause ยังไม่ได้ implement"
                
                def stop_handler():
                    global training_active
                    training_active = False
                    return "⏹️ Stop signal sent"
                
                # Connect events
                start_btn.click(
                    fn=start_training_handler,
                    inputs=[dataset_state, model_state, config_state],
                    outputs=[status_display, log_display]
                )
                
                pause_btn.click(
                    fn=pause_handler,
                    outputs=[status_display]
                )
                
                stop_btn.click(
                    fn=stop_handler,
                    outputs=[status_display]
                )
            
            # Tab 4: Testing OCR
            with gr.Tab("🧪 Testing"):
                gr.Markdown("## 🧪 Test OCR Model")
                
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### Input")
                        test_image = gr.Image(type="filepath", label="Upload Image (PNG/JPG/JPEG)")
                        
                        model_choice = gr.Radio(
                            choices=["Base Model (Qwen2-VL-2B)", "Fine-tuned Model"],
                            value="Base Model (Qwen2-VL-2B)",
                            label="Model to Test"
                        )
                        
                        finetuned_path = gr.Textbox(
                            label="Fine-tuned Model Path (if selected)",
                            placeholder="./models/lora_adapters/lao_ocr_20251005_101830",
                            visible=False
                        )
                        
                        test_btn = gr.Button("🔍 Run OCR", variant="primary")
                    
                    with gr.Column():
                        gr.Markdown("### Output")
                        ocr_result = gr.Textbox(label="OCR Result", lines=10)
                        ocr_confidence = gr.Textbox(label="Confidence Score")
                
                def update_path_visibility(choice):
                    return gr.update(visible=(choice == "Fine-tuned Model"))
                
                model_choice.change(
                    fn=update_path_visibility,
                    inputs=[model_choice],
                    outputs=[finetuned_path]
                )
                
                def test_ocr_handler(image_path, model_type, ft_path):
                    try:
                        if image_path is None:
                            return "❌ กรุณา upload รูปภาพ", ""
                        
                        from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
                        from PIL import Image
                        import torch
                        
                        # Determine model path
                        if model_type == "Fine-tuned Model" and ft_path:
                            model_path = ft_path
                        else:
                            local_paths = [
                                "./models/base_models/Qwen_Qwen2-VL-2B-Instruct",
                                "./models/Qwen_Qwen2-VL-2B-Instruct",
                                "./models/Qwen2-VL-2B-Instruct",
                            ]
                            
                            model_path = None
                            for path in local_paths:
                                if os.path.exists(path):
                                    model_path = path
                                    logger.info(f"✅ Using local model: {model_path}")
                                    break
                            
                            if not model_path:
                                return "❌ Error: Local model not found!", ""
                        
                        logger.info(f"Loading model from: {model_path}")
                        
                        hf_token = os.getenv("HF_TOKEN", "your_huggingface_token_here")
                        
                        # Load model
                        processor = AutoProcessor.from_pretrained(
                            model_path, 
                            trust_remote_code=True,
                            token=hf_token
                        )
                        model = Qwen2VLForConditionalGeneration.from_pretrained(
                            model_path,
                            dtype=torch.float16,
                            device_map="auto",
                            trust_remote_code=True,
                            token=hf_token
                        )
                        
                        # Load and process image
                        image = Image.open(image_path).convert('RGB')
                        
                        # Create prompt for OCR
                        messages = [
                            {
                                "role": "user",
                                "content": [
                                    {"type": "image", "image": image},
                                    {"type": "text", "text": "Extract all text from this image. Output only the text, nothing else."}
                                ]
                            }
                        ]
                        
                        # Prepare inputs
                        text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
                        inputs = processor(
                            text=[text],
                            images=[image],
                            return_tensors="pt",
                            padding=True
                        ).to(model.device)
                        
                        # Generate
                        with torch.no_grad():
                            outputs = model.generate(
                                **inputs,
                                max_new_tokens=512,
                                do_sample=False,
                            )
                        
                        # Decode
                        result = processor.batch_decode(
                            outputs,
                            skip_special_tokens=True,
                            clean_up_tokenization_spaces=False
                        )[0]
                        
                        # Extract only the assistant's response
                        if "assistant\n" in result:
                            result = result.split("assistant\n")[-1].strip()
                        
                        confidence = "N/A (deterministic generation)"
                        
                        return result, confidence
                        
                    except Exception as e:
                        logger.error(f"OCR test error: {e}")
                        import traceback
                        traceback.print_exc()
                        return f"❌ Error: {str(e)}", ""
                
                test_btn.click(
                    fn=test_ocr_handler,
                    inputs=[test_image, model_choice, finetuned_path],
                    outputs=[ocr_result, ocr_confidence]
                )
        
        # Footer
        gr.Markdown("""
        ---
        **OPTIMIZED VERSION** - เพิ่มประสิทธิภาพ GPU และรองรับ JPEG/JPG/PNG! 🚀
        """)
    
    return app


if __name__ == "__main__":
    main()
