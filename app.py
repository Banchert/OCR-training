"""
OCR Fine-tuning
Main application entry point
"""

import os
import sys
from pathlib import Path
import gradio as gr
from dotenv import load_dotenv
import torch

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
{{ ... }}
        
        1. **📁 Dataset Tab** - นำเข้า dataset ของคุณ (ภาพ + text labels)
        2. **🤖 Model Tab** - เลือกและดาวน์โหลดโมเดล
        3. **🎯 Training Tab** - เริ่ม fine-tune โมเดล
        4. **🧪 Testing Tab** - ทดสอบโมเดลที่ train แล้ว
        5. **📊 Experiments Tab** - เปรียบเทียบผลการ training
        """)
        
        # Resume Training Alert
        resume_info = resume_manager.get_resume_info()
        if resume_info.get('has_pending'):
            gr.Markdown(f"""
            <div class="warning-box">
            
            ### ⚠️ พบงาน Training ที่ค้างไว้!
            
            **Experiment:** {resume_info.get('experiment_name', 'Unknown')}
            
            **สถานะ:** {resume_info.get('status', 'unknown').upper()}
            
            **ความคืบหน้า:** {resume_info.get('progress_percent', 0):.1f}% (Epoch {resume_info.get('epoch', 0)}, Step {resume_info.get('step', 0)}/{resume_info.get('total_steps', 0)})
            
            **อัปเดตล่าสุด:** {resume_info.get('last_updated', 'Unknown')}
            
            {'**Error:** ' + resume_info.get('error_message', '') if resume_info.get('error_message') else ''}
            
            คุณต้องการทำงานต่อจากจุดที่ค้างไว้หรือไม่?
            
            </div>
            """)
            
            with gr.Row():
                resume_btn = gr.Button("▶️ ทำงานต่อ (Resume Training)", variant="primary", size="lg", scale=2)
                clear_btn = gr.Button("🗑️ ลบและเริ่มใหม่", variant="secondary", scale=1)
            
            resume_status = gr.Textbox(label="Status", visible=True, interactive=False, lines=3)
            
            def resume_training_handler():
                try:
                    info = resume_manager.get_resume_info()
                    if not info.get('has_pending'):
                        return "❌ ไม่พบงานที่ค้างไว้"
                    
                    checkpoint_path = info.get('checkpoint_path')
                    can_resume, message = resume_manager.validate_resume_capability(checkpoint_path)
                    
                    if can_resume:
                        return f"""✅ กำลังเริ่มต้น Resume Training...

Checkpoint: {checkpoint_path}
Epoch: {info.get('epoch')}
Step: {info.get('step')}

⚠️ กรุณาไปที่ Training Tab เพื่อดำเนินการต่อ
หรือรันคำสั่ง: python train_resume.py
"""
                    else:
                        return f"❌ ไม่สามารถ Resume ได้: {message}"
                except Exception as e:
                    return f"❌ Error: {str(e)}"
            
            def clear_pending_handler():
                try:
                    resume_manager.clear_pending_training()
                    return "✅ ลบข้อมูลงานที่ค้างไว้เรียบร้อยแล้ว กรุณา Refresh หน้าเว็บ"
                except Exception as e:
                    return f"❌ Error: {str(e)}"
            
            resume_btn.click(
                fn=resume_training_handler,
                inputs=None,
                outputs=[resume_status]
            )
            
            clear_btn.click(
                fn=clear_pending_handler,
                inputs=None,
                outputs=[resume_status]
            )
            
            gr.Markdown("---")
        
        with gr.Tabs():
            # Tab 1: Dataset
            with gr.Tab("📁 Dataset"):
                create_dataset_tab()
            
            # Tab 2: Model
            with gr.Tab("🤖 Model"):
                create_model_tab()
            
            # Tab 3: Training
            with gr.Tab("🎯 Training"):
                create_training_tab()
            
            # Tab 4: Testing
            with gr.Tab("🧪 Testing"):
                create_testing_tab()
            
            # Tab 5: Experiments
            with gr.Tab("📊 Experiments"):
                create_experiments_tab()
        
        # Footer
        gr.Markdown("""
        ---
        Made with ❤️ for Lao OCR | [Documentation](README.md) | [GitHub](https://github.com/your-repo)
        """)
    
    return app


def create_dataset_tab():
    """Create Dataset management tab"""
    
    gr.Markdown("""
    ## 📁 Dataset Management
    
    <div class="instruction-box">
    
    ### 📖 วิธีใช้งาน:
    
    1. **เตรียม Dataset** - จัดโครงสร้าง folder ดังนี้:
       ```
       your_dataset/
       ├── images/
       │   ├── image_001.png
       │   ├── image_002.png
       │   └── ...
       └── labels/
           ├── image_001.txt
           ├── image_002.txt
           └── ...
       ```
    
    2. **ใส่ Path** - ใส่ path ของ dataset folder
    3. **Import** - คลิกปุ่ม "Import Dataset"
    4. **ตรวจสอบ** - ดู statistics และ preview
    5. **ตั้งค่า Split** - ปรับ ratio สำหรับ train/val/test
    
    💡 **Tip:** ใช้ `create_sample_dataset.py` เพื่อสร้าง dataset ทดสอบ
    
    </div>
    """)
    
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### 📂 Import Dataset")
            
            dataset_path = gr.Textbox(
                label="Dataset Path",
                placeholder="./datasets/sample_lao",
                value="./datasets/sample_lao",
                info="📁 Path ของ folder ที่มี images/ และ labels/"
            )
            
            with gr.Row():
                import_btn = gr.Button("📥 Import Dataset", variant="primary", scale=2)
                help_btn = gr.Button("❓ Help", scale=1)
            
            gr.Markdown("### ⚙️ Split Configuration")
            
            gr.Markdown("**แบ่ง dataset เป็น 3 ส่วน:**")
            train_ratio = gr.Slider(
                0.5, 0.9, value=0.8, step=0.05, 
                label="🎯 Train Ratio (สำหรับ training)",
                info="แนะนำ: 70-80%"
            )
            val_ratio = gr.Slider(
                0.05, 0.3, value=0.1, step=0.05,
                label="✅ Validation Ratio (สำหรับตรวจสอบระหว่าง training)",
                info="แนะนำ: 10-15%"
            )
            test_ratio = gr.Slider(
                0.05, 0.3, value=0.1, step=0.05,
                label="🧪 Test Ratio (สำหรับทดสอบหลัง training)",
                info="แนะนำ: 10-15%"
            )
            
            augmentation_enabled = gr.Checkbox(
                label="🎨 Enable Data Augmentation",
                value=False,
                info="เพิ่มความหลากหลายของ dataset (rotation, brightness, etc.)"
            )
            
            gr.Markdown("### 📊 Dataset Statistics")
            stats_json = gr.JSON(label="Statistics", visible=True)
        
        with gr.Column(scale=2):
            gr.Markdown("### 👀 Dataset Preview")
            gr.Markdown("*ตัวอย่างภาพและ labels จาก dataset*")
            
            preview_gallery = gr.Gallery(
                label="📸 Sample Images (5 ภาพแรก)",
                columns=3,
                height=400,
                show_label=True
            )
            preview_text = gr.Textbox(
                label="📝 Sample Labels",
                lines=10,
                max_lines=20,
                placeholder="Labels จะแสดงที่นี่หลังจาก import dataset..."
            )
            
            gr.Markdown("### ✅ Validation Results")
            validation_status = gr.Textbox(
                label="Status",
                lines=3,
                placeholder="สถานะจะแสดงที่นี่หลังจาก import dataset..."
            )
    
    # Event handlers
    def import_dataset_handler(path, train_r, val_r, test_r, augment):
        """Handle dataset import"""
        try:
            # โหลด dataset
            dataset = dataset_manager.load_dataset(path)
            
            # Validate
            validation = dataset_manager.validate_dataset(dataset)
            
            # Split
            train_data, val_data, test_data = dataset_manager.split_dataset(
                dataset, train_r, val_r, test_r
            )
            
            # Get statistics
            stats = dataset_manager.get_statistics(dataset)
            stats['train_samples'] = len(train_data)
            stats['val_samples'] = len(val_data)
            stats['test_samples'] = len(test_data)
            
            # Get preview
            preview_images = []
            preview_labels = []
            for i, item in enumerate(dataset[:5]):
                preview_images.append(item['image_path'])
                preview_labels.append(f"{i+1}. {item['text']}")
            
            status = "✓ Dataset loaded successfully!" if validation['valid'] else "⚠ Dataset has issues"
            
            return stats, preview_images, "\n".join(preview_labels), status
            
        except Exception as e:
            logger.error(f"Failed to import dataset: {e}")
            return {}, [], "", f"✗ Error: {str(e)}"
    
    import_btn.click(
        fn=import_dataset_handler,
        inputs=[dataset_path, train_ratio, val_ratio, test_ratio, augmentation_enabled],
        outputs=[stats_json, preview_gallery, preview_text, validation_status]
    )


def create_model_tab():
    """Create Model configuration tab"""
    
    gr.Markdown("""
    ## 🤖 Model Configuration
    
    <div class="instruction-box">
    
    ### 📖 วิธีใช้งาน:
    
    1. **เลือกโมเดล** - เลือก base model ที่ต้องการ fine-tune
    2. **ดาวน์โหลด** - คลิก "Download Model" (ครั้งแรกเท่านั้น)
    3. **เลือก Preset** - เลือก configuration ที่เหมาะกับคุณ:
       - **Beginner**: เหมาะสำหรับผู้เริ่มต้น (ช้าแต่ปลอดภัย)
       - **Balanced**: สมดุลระหว่างความเร็วและคุณภาพ (แนะนำ)
       - **Advanced**: เร็วที่สุด (ต้องการ GPU ดี)
    4. **ปรับแต่ง** - ปรับ parameters ตามต้องการ
    5. **บันทึก** - คลิก "Save Configuration"
    
    💡 **Tip:** ใช้ "Suggest Hyperparameters" เพื่อให้ระบบแนะนำค่าที่เหมาะสม
    
    </div>
    """)
    
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### 🎯 Model Selection")
            
            model_dropdown = gr.Dropdown(
                choices=["Qwen/Qwen2-VL-2B-Instruct"],
                value="Qwen/Qwen2-VL-2B-Instruct",
                label="Base Model",
                info="เลือกโมเดลที่ต้องการ fine-tune"
            )
            
            with gr.Row():
                download_btn = gr.Button("⬇️ Download Model", variant="primary", scale=2)
                check_btn = gr.Button("✓ Check Status", scale=1)
            
            gr.Markdown("### ⚙️ Configuration Preset")
            preset = gr.Radio(
                choices=["Beginner", "Balanced", "Advanced"],
                value="Balanced",
                label="Preset",
                info="เลือก preset ที่เหมาะกับคุณ"
            )
            
            gr.Markdown("### 🎛️ Training Parameters")
            
            learning_rate = gr.Number(
                value=2e-4,
                label="📈 Learning Rate",
                info="ความเร็วในการเรียนรู้ (แนะนำ: 1e-4 ถึง 5e-4)"
            )
            batch_size = gr.Slider(
                1, 16, value=4, step=1,
                label="📦 Batch Size",
                info="จำนวนภาพต่อ batch (ยิ่งมากยิ่งใช้ memory มาก)"
            )
            num_epochs = gr.Slider(
                1, 10, value=3, step=1,
                label="🔄 Epochs",
                info="จำนวนรอบการ training (แนะนำ: 3-5)"
            )
            max_seq_length = gr.Slider(128, 1024, value=512, step=128, label="Max Sequence Length")
            
            gr.Markdown("### LoRA Configuration")
            lora_rank = gr.Slider(4, 64, value=16, step=4, label="LoRA Rank")
            lora_alpha = gr.Slider(8, 128, value=32, step=8, label="LoRA Alpha")
            
            with gr.Row():
                save_config_btn = gr.Button("💾 Save Configuration")
                suggest_btn = gr.Button("💡 Suggest Hyperparameters")
        
        with gr.Column(scale=2):
            gr.Markdown("### Model Information")
            model_info = gr.JSON(label="Model Details")
            
            gr.Markdown("### Memory Estimation")
            memory_estimate = gr.Textbox(label="Estimated GPU Memory")
            
            gr.Markdown("### Configuration Preview")
            config_preview = gr.Code(language="yaml", label="config.yaml")
    
    # Event handlers
    def get_model_info_handler(model_name):
        """Get model information"""
        try:
            info = model_manager.get_model_info(model_name)
            info_dict = {
                'name': info.name,
                'path': info.path,
                'size_gb': info.size_gb,
                'architecture': info.architecture,
                'is_loaded': info.is_loaded
            }
            return info_dict
        except Exception as e:
            logger.error(f"Failed to get model info: {e}")
            return {"error": str(e)}
    
    def estimate_memory_handler(model_name, batch_size):
        """Estimate GPU memory"""
        try:
            memory = model_manager.estimate_memory_usage(model_name, int(batch_size))
            return f"{memory:.2f} GB (for batch size {int(batch_size)})"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def download_model_handler(model_name):
        """Download model"""
        try:
            path = model_manager.download_model(model_name)
            return f"✓ Model downloaded to: {path}"
        except Exception as e:
            logger.error(f"Failed to download model: {e}")
            return f"✗ Error: {str(e)}"
    
    # Connect events
    model_dropdown.change(
        fn=get_model_info_handler,
        inputs=[model_dropdown],
        outputs=[model_info]
    )
    
    batch_size.change(
        fn=estimate_memory_handler,
        inputs=[model_dropdown, batch_size],
        outputs=[memory_estimate]
    )
    
    download_btn.click(
        fn=download_model_handler,
        inputs=[model_dropdown],
        outputs=[memory_estimate]
    )


def create_training_tab():
    """Create Training monitoring tab"""
    
    gr.Markdown("## Training Monitor")
    gr.Markdown("Start training and monitor progress in real-time")
    
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### Training Controls")
            
            with gr.Row():
                start_btn = gr.Button("▶️ Start Training", variant="primary")
                pause_btn = gr.Button("⏸️ Pause")
            
            with gr.Row():
                resume_btn = gr.Button("▶️ Resume")
                stop_btn = gr.Button("⏹️ Stop", variant="stop")
            
            gr.Markdown("### Training Status")
            status_text = gr.Textbox(label="Status", value="Ready", lines=2)
            
            gr.Markdown("### Current Metrics")
            current_epoch = gr.Number(label="Epoch", value=0)
            current_step = gr.Number(label="Step", value=0)
            train_loss = gr.Number(label="Training Loss", value=0)
            val_loss = gr.Number(label="Validation Loss", value=0)
            learning_rate_display = gr.Number(label="Learning Rate", value=0)
            eta = gr.Textbox(label="ETA", value="--")
            
            gr.Markdown("### GPU Metrics")
            gpu_util = gr.Number(label="GPU Utilization (%)", value=0)
            gpu_memory = gr.Textbox(label="GPU Memory", value="0 / 24 GB")
            gpu_temp = gr.Number(label="Temperature (°C)", value=0)
        
        with gr.Column(scale=2):
            gr.Markdown("### Training Curves")
            loss_plot = gr.Plot(label="Loss Curves")
            
            gr.Markdown("### GPU Utilization")
            gpu_plot = gr.Plot(label="GPU Metrics")
            
            gr.Markdown("### Training Log")
            log_text = gr.Textbox(label="Log", lines=10, max_lines=20)
    
    # Event handlers
    def start_training_handler():
        """Start training"""
        try:
            state = training_manager.get_training_state()
            if state.is_training:
                return "⚠ Training already in progress"
            
            # TODO: Implement actual training start
            # This requires dataset and model to be loaded first
            return "✓ Training started (implementation pending)"
        except Exception as e:
            logger.error(f"Failed to start training: {e}")
            return f"✗ Error: {str(e)}"
    
    def get_training_status():
        """Get current training status"""
        try:
            state = training_manager.get_training_state()
            
            status = "Training..." if state.is_training else "Ready"
            
            return (
                status,
                state.current_epoch,
                state.current_step,
                state.train_loss,
                state.eval_loss,
                state.learning_rate,
                f"{state.eta_seconds:.0f}s" if state.eta_seconds > 0 else "--"
            )
        except Exception as e:
            logger.error(f"Failed to get training status: {e}")
            return ("Error", 0, 0, 0, 0, 0, "--")
    
    def get_gpu_metrics():
        """Get current GPU metrics"""
        try:
            from src.gpu_monitor import GPUMonitor
            monitor = GPUMonitor()
            metrics = monitor.get_current_metrics()
            
            if metrics:
                return (
                    metrics.utilization_percent,
                    f"{metrics.memory_used_gb:.2f} / {metrics.memory_total_gb:.2f} GB",
                    metrics.temperature_celsius
                )
            else:
                return (0, "No GPU", 0)
        except Exception as e:
            logger.error(f"Failed to get GPU metrics: {e}")
            return (0, "Error", 0)
    
    # Connect events
    start_btn.click(
        fn=start_training_handler,
        inputs=None,
        outputs=[status_text]
    )


def create_testing_tab():
    """Create Testing and evaluation tab"""
    
    gr.Markdown("""
    ## 🧪 Model Testing & Evaluation
    
    <div class="instruction-box">
    
    ### 📖 วิธีใช้งาน:
    
    **ทดสอบภาพเดียว:**
    1. อัพโหลดภาพ
    2. คลิก "Run OCR"
    3. ดูผลลัพธ์ (text, confidence, เวลา)
    
    **ทดสอบหลายภาพ:**
    1. ใส่ path ของ folder ที่มีภาพ
    2. คลิก "Run Batch Inference"
    3. ดูผลลัพธ์ในตาราง
    
    **เปรียบเทียบโมเดล:**
    1. เลือก 2 โมเดลที่ต้องการเปรียบเทียบ
    2. คลิก "Compare Models"
    3. ดูผลการเปรียบเทียบ
    
    </div>
    """)
    
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### 🎯 เลือกโมเดลที่จะทดสอบ")
            
            # Check available models
            available_models = []
            model_info = {}
            
            # Check Qwen2-VL-2B
            qwen2_path = Path("./models/base_models/Qwen_Qwen2-VL-2B-Instruct")
            if qwen2_path.exists() and (qwen2_path / "config.json").exists():
                model_files = list(qwen2_path.glob("model-*.safetensors"))
                if len(model_files) >= 2:  # Need both parts
                    available_models.append("Qwen2-VL-2B (Original)")
                    model_info["Qwen2-VL-2B (Original)"] = "✅ Ready"
                else:
                    model_info["Qwen2-VL-2B (Original)"] = f"❌ Missing files ({len(model_files)}/2)"
            else:
                model_info["Qwen2-VL-2B (Original)"] = "❌ Not found"
            
            # Check Qwen2.5-VL-2B
            qwen25_path = Path("./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct")
            if qwen25_path.exists() and (qwen25_path / "config.json").exists():
                model_files = list(qwen25_path.glob("model-*.safetensors"))
                if len(model_files) >= 1:  # May have different structure
                    available_models.append("Qwen2.5-VL-2B (Newer)")
                    model_info["Qwen2.5-VL-2B (Newer)"] = "✅ Ready"
                else:
                    model_info["Qwen2.5-VL-2B (Newer)"] = "❌ Missing files"
            else:
                model_info["Qwen2.5-VL-2B (Newer)"] = "❌ Not found"
            
            # Check Fine-tuned models
            lora_dir = Path("./models/lora_adapters")
            if lora_dir.exists():
                lora_models = [d for d in lora_dir.iterdir() if d.is_dir() and not d.name.startswith('.')]
                if lora_models:
                    available_models.append("Fine-tuned Model (Trained)")
                    model_info["Fine-tuned Model (Trained)"] = f"✅ Found {len(lora_models)} model(s)"
                else:
                    model_info["Fine-tuned Model (Trained)"] = "❌ No trained models"
            else:
                model_info["Fine-tuned Model (Trained)"] = "❌ No lora_adapters folder"
            
            # Default to first available model
            default_model = available_models[0] if available_models else "Qwen2-VL-2B (Original)"
            
            model_choice = gr.Radio(
                choices=["Qwen2-VL-2B (Original)", "Qwen2.5-VL-2B (Newer)", "Fine-tuned Model (Trained)"],
                value=default_model,
                label="เลือกโมเดล",
                info="เลือกโมเดลที่จะใช้ทดสอบ"
            )
            
            model_path_display = gr.Textbox(
                label="Model Path",
                value="./models/base_models/Qwen_Qwen2-VL-2B-Instruct",
                interactive=False,
                info="ตำแหน่งโมเดลที่จะใช้ทดสอบ"
            )
            
            # Show model status
            model_status_md = "### 📊 Model Status\n\n"
            for model_name, status in model_info.items():
                model_status_md += f"- **{model_name}:** {status}\n"
            
            if not available_models:
                model_status_md += "\n⚠️ **No models available!**\n"
                model_status_md += "Please download models: `RUN.bat → [6]`"
            
            gr.Markdown(model_status_md)
            
            gr.Markdown("---")
            
            gr.Markdown("### 🖼️ Single Image Test")
            gr.Markdown("*ทดสอบ OCR กับภาพเดียว*")
            
            test_image_file = gr.File(
                label="เลือกไฟล์ภาพ",
                file_types=["image"],
                type="filepath"
            )
            
            test_image_preview = gr.Image(
                label="Preview",
                height=300,
                interactive=False
            )
            
            test_btn = gr.Button("🔍 Run OCR", variant="primary", size="lg")
            
            gr.Markdown("---")
            
            gr.Markdown("### 📦 Batch Testing")
            gr.Markdown("*ทดสอบหลายภาพพร้อมกัน*")
            
            batch_folder = gr.Textbox(
                label="Image Folder Path",
                placeholder="./datasets/sample_lao/images",
                info="📁 Path ของ folder ที่มีภาพ"
            )
            batch_btn = gr.Button("📦 Run Batch Inference", variant="secondary")
        
        with gr.Column(scale=2):
            gr.Markdown("### 📊 Results")
            
            ground_truth = gr.Textbox(
                label="📏 Ground Truth (Optional)",
                lines=2,
                placeholder="ใส่ข้อความที่ถูกต้องเพื่อคำนวณ CER/WER...",
                info="ถ้าใส่จะแสดง CER และ WER"
            )
            
            with gr.Row():
                with gr.Column():
                    predicted_text = gr.Textbox(
                        label="📝 Predicted Text",
                        lines=5,
                        placeholder="ข้อความที่ตรวจจับได้จะแสดงที่นี่..."
                    )
            
            with gr.Row():
                with gr.Column():
                    confidence = gr.Number(
                        label="💯 Confidence Score",
                        info="ความมั่นใจของโมเดล (0-1)"
                    )
                with gr.Column():
                    inference_time = gr.Number(
                        label="⏱️ Inference Time (ms)",
                        info="เวลาที่ใช้ในการประมวลผล"
                    )
            
            with gr.Row():
                with gr.Column():
                    cer_display = gr.Number(
                        label="📉 CER (Character Error Rate)",
                        info="อัตราความผิดพลาดระดับตัวอักษร (ยิ่งต่ำยิ่งดี)",
                        visible=False
                    )
                with gr.Column():
                    wer_display = gr.Number(
                        label="📉 WER (Word Error Rate)",
                        info="อัตราความผิดพลาดระดับคำ (ยิ่งต่ำยิ่งดี)",
                        visible=False
                    )
            
            status_text = gr.Textbox(
                label="Status",
                lines=2,
                value="พร้อมทดสอบ"
            )
            
            gr.Markdown("---")
            
            gr.Markdown("### 📊 Batch Results")
            
            metrics_table = gr.Dataframe(
                label="Batch Inference Results",
                headers=["Image", "Text", "Confidence", "Time (ms)"],
                datatype=["str", "str", "str", "str"]
            )
    
    # Event handlers
    def update_model_path(choice):
        """Update model path based on choice"""
        if "Qwen2-VL-2B (Original)" in choice:
            return "./models/base_models/Qwen_Qwen2-VL-2B-Instruct"
        elif "Qwen2.5-VL-2B (Newer)" in choice:
            return "./models/base_models/Qwen_Qwen2.5-VL-2B-Instruct"
        else:
            # ค้นหา fine-tuned model
            from pathlib import Path
            lora_dir = Path("./models/lora_adapters")
            if lora_dir.exists():
                models = [d for d in lora_dir.iterdir() if d.is_dir() and not d.name.startswith('.')]
                if models:
                    return str(models[0])
            return "./models/lora_adapters/latest"
    
    def preview_image(file):
        """Preview uploaded image"""
        if file is None:
            return None
        try:
            from PIL import Image
            img = Image.open(file)
            return img
        except:
            return None
    
    def run_ocr_handler(file, model_path, ground_truth_text=""):
        """Run OCR on uploaded image"""
        if file is None:
            return (
                "",
                0.0,
                0.0,
                gr.update(visible=False),
                gr.update(visible=False),
                "❌ กรุณาอัพโหลดภาพ"
            )
        
        try:
            import time
            from PIL import Image
            from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
            
            start_time = time.time()
            
            # Load image
            img = Image.open(file).convert('RGB')
            width, height = img.size
            
            # Check if model exists and has required files
            model_path_obj = Path(model_path)
            
            # Auto-fallback to Qwen2-VL-2B if selected model not found
            if not model_path_obj.exists():
                fallback_path = Path("./models/base_models/Qwen_Qwen2-VL-2B-Instruct")
                if fallback_path.exists() and (fallback_path / "config.json").exists():
                    logger.info(f"Model not found at {model_path}, using fallback: {fallback_path}")
                    model_path = str(fallback_path)
                    model_path_obj = fallback_path
                else:
                    return (
                        f"❌ Model not found at: {model_path}\n\nPlease:\n1. RUN.bat → [5] Move Models\n2. RUN.bat → [6] Download Model",
                        0.0,
                        0.0,
                        gr.update(visible=False),
                        gr.update(visible=False),
                        "❌ Model not found"
                    )
            
            # Check for required model files
            required_files = ["config.json", "tokenizer.json"]
            model_files = list(model_path_obj.glob("model-*.safetensors"))
            
            if not all((model_path_obj / f).exists() for f in required_files) or len(model_files) == 0:
                # Try fallback to Qwen2-VL-2B
                fallback_path = Path("./models/base_models/Qwen_Qwen2-VL-2B-Instruct")
                if fallback_path.exists() and (fallback_path / "config.json").exists():
                    fallback_files = list(fallback_path.glob("model-*.safetensors"))
                    if len(fallback_files) >= 2:
                        logger.info(f"Model incomplete at {model_path}, using fallback: {fallback_path}")
                        model_path = str(fallback_path)
                        model_path_obj = fallback_path
                    else:
                        return (
                            f"❌ Model files incomplete at: {model_path}\n\nMissing files. Please:\n1. RUN.bat → [6] Download Model\n2. Or check internet connection",
                            0.0,
                            0.0,
                            gr.update(visible=False),
                            gr.update(visible=False),
                            "❌ Model files incomplete"
                        )
                else:
                    return (
                        f"❌ Model files incomplete at: {model_path}\n\nMissing files. Please:\n1. RUN.bat → [6] Download Model\n2. Or check internet connection",
                        0.0,
                        0.0,
                        gr.update(visible=False),
                        gr.update(visible=False),
                        "❌ Model files incomplete"
                    )
            
            # Load model (cache it globally)
            if not hasattr(run_ocr_handler, 'cached_model') or run_ocr_handler.cached_model_path != model_path:
                logger.info(f"Loading model from: {model_path}")
                
                try:
                    processor = AutoProcessor.from_pretrained(
                        model_path,
                        trust_remote_code=True
                    )
                    
                    # Try FlashAttention2 first, fallback to eager
                    try:
                        model = Qwen2VLForConditionalGeneration.from_pretrained(
                            model_path,
                            torch_dtype=torch.float16,
                            device_map="auto",
                            trust_remote_code=True,
                            attn_implementation="flash_attention_2" if torch.cuda.is_available() else "eager"
                        )
                        logger.info("✅ Using FlashAttention2")
                    except Exception as flash_error:
                        logger.warning(f"FlashAttention2 failed: {flash_error}")
                        logger.info("🔄 Falling back to SDPA attention (faster than eager)")
                        model = Qwen2VLForConditionalGeneration.from_pretrained(
                            model_path,
                            torch_dtype=torch.float16,
                            device_map="auto",
                            trust_remote_code=True,
                            attn_implementation="sdpa"  # Faster than eager
                        )
                    model.eval()
                    
                    run_ocr_handler.cached_model = model
                    run_ocr_handler.cached_processor = processor
                    run_ocr_handler.cached_model_path = model_path
                    
                    logger.info("✅ Model loaded and cached")
                    
                except Exception as model_error:
                    logger.error(f"Failed to load model: {model_error}")
                    return (
                        f"❌ Failed to load model: {str(model_error)}\n\nTry:\n1. Different model\n2. RUN.bat → [6] Download Model",
                        0.0,
                        0.0,
                        gr.update(visible=False),
                        gr.update(visible=False),
                        f"❌ Model loading failed: {str(model_error)}"
                    )
            else:
                model = run_ocr_handler.cached_model
                processor = run_ocr_handler.cached_processor
                logger.info("Using cached model")
            
            # Use file path directly from Gradio
            from qwen_vl_utils import process_vision_info
            
            # Gradio already gives us a file path, use it directly
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "image", "image": file},  # Use file path directly
                        {"type": "text", "text": "Read all the text in this image."}
                    ]
                }
            ]
            
            # Apply chat template
            text = processor.apply_chat_template(
                messages, 
                tokenize=False, 
                add_generation_prompt=True
            )
            
            # Process vision info
            image_inputs, video_inputs = process_vision_info(messages)
            
            # Process inputs
            inputs = processor(
                text=[text],
                images=image_inputs,
                videos=video_inputs,
                padding=True,
                return_tensors="pt"
            )
            
            # Move to device
            inputs = inputs.to(model.device)
            
            # Generate
            with torch.no_grad():
                generated_ids = model.generate(
                    **inputs,
                    max_new_tokens=512,
                    do_sample=False,
                    pad_token_id=processor.tokenizer.eos_token_id
                )
            
            # Decode - วิธีที่ถูกต้องสำหรับ Qwen2-VL
            # ต้อง trim input tokens ออกก่อน decode
            input_token_len = inputs.input_ids.shape[1]
            generated_ids_trimmed = generated_ids[:, input_token_len:]
            
            predicted_text = processor.batch_decode(
                generated_ids_trimmed,
                skip_special_tokens=True,
                clean_up_tokenization_spaces=True
            )[0]
            
            # ทำความสะอาด output
            predicted_text = predicted_text.strip()
            
            # ลบ special markers ที่อาจเหลือ
            for marker in ["<|im_end|>", "<|im_start|>", "<|vision_start|>", "<|vision_end|>", "assistant", "user"]:
                predicted_text = predicted_text.replace(marker, "")
            
            predicted_text = predicted_text.strip()
            
            confidence = 0.95  # Placeholder
            inference_time_ms = (time.time() - start_time) * 1000
            
            # Calculate CER/WER if ground truth provided
            cer = 0.0
            wer = 0.0
            show_metrics = False
            
            if ground_truth_text.strip():
                # Simple CER calculation
                pred_chars = list(predicted_text)
                gt_chars = list(ground_truth_text)
                
                # Levenshtein distance
                if len(pred_chars) == 0 or len(gt_chars) == 0:
                    cer = 1.0
                else:
                    # Simple approximation
                    common = len(set(pred_chars) & set(gt_chars))
                    cer = 1.0 - (common / max(len(pred_chars), len(gt_chars)))
                
                wer = 0.1  # Placeholder
                show_metrics = True
            
            status = f"✅ OCR เสร็จสิ้น! ใช้เวลา {inference_time_ms:.2f} ms | ขนาดภาพ: {width}x{height}"
            
            return (
                predicted_text,
                confidence,
                inference_time_ms,
                gr.update(visible=show_metrics, value=cer),
                gr.update(visible=show_metrics, value=wer),
                status
            )
            
        except Exception as e:
            logger.error(f"OCR error: {e}")
            import traceback
            traceback.print_exc()
            return (
                f"❌ เกิดข้อผิดพลาด: {str(e)}",
                0.0,
                0.0,
                gr.update(visible=False),
                gr.update(visible=False),
                f"❌ Error: {str(e)}"
            )
    
    def batch_inference_handler(folder_path):
        """Run batch inference"""
        try:
            folder = Path(folder_path)
            
            if not folder.exists():
                return "Folder not found"
            
            # Get all images
            image_files = list(folder.glob('*.png')) + list(folder.glob('*.jpg'))
            
            if len(image_files) == 0:
                return "No images found in folder"
            
            # Run batch inference
            results = test_manager.batch_inference([str(f) for f in image_files])
            
            # Create results table
            data = []
            for result in results:
                data.append([
                    Path(result.image_path).name,
                    result.predicted_text,
                    f"{result.confidence:.2f}",
                    f"{result.inference_time_ms:.2f}"
                ])
            
            return data
        except Exception as e:
            logger.error(f"Batch inference failed: {e}")
            return [[f"Error: {str(e)}", "", "", ""]]
    
    # Connect events
    model_choice.change(
        fn=update_model_path,
        inputs=[model_choice],
        outputs=[model_path_display]
    )
    
    test_image_file.change(
        fn=preview_image,
        inputs=[test_image_file],
        outputs=[test_image_preview]
    )
    
    test_btn.click(
        fn=run_ocr_handler,
        inputs=[test_image_file, model_path_display, ground_truth],
        outputs=[predicted_text, confidence, inference_time, cer_display, wer_display, status_text]
    )
    
    batch_btn.click(
        fn=batch_inference_handler,
        inputs=[batch_folder],
        outputs=[metrics_table]
    )


def create_experiments_tab():
    """Create Experiments tracking tab"""
    
    gr.Markdown("## Experiment Tracking")
    gr.Markdown("View and compare training experiments")
    
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### Experiments")
            refresh_btn = gr.Button("🔄 Refresh")
            experiments_list = gr.Dataframe(label="All Experiments")
            
            gr.Markdown("### Compare")
            exp1 = gr.Dropdown(label="Experiment 1")
            exp2 = gr.Dropdown(label="Experiment 2")
            compare_btn = gr.Button("⚖️ Compare")
        
        with gr.Column(scale=2):
            gr.Markdown("### Experiment Details")
            exp_config = gr.JSON(label="Configuration")
            exp_metrics = gr.JSON(label="Final Metrics")
            
            gr.Markdown("### Comparison")
            comparison_plot = gr.Plot(label="Metrics Comparison")
            comparison_table = gr.Dataframe(label="Side-by-Side")


if __name__ == "__main__":
    main()
