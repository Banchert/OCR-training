"""
OCR Fine-tuning with Auto Resume
Main application entry point with resume capability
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
logger = setup_logging(
    log_dir=os.getenv('LOGS_DIR', 'logs'),
    log_level=os.getenv('LOG_LEVEL', 'INFO')
)

def main():
    """Main application entry point"""
    
    logger.info("=" * 60)
    logger.info("OCR Fine-tuning Starting...")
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
        logger.error("System requirements not met! Please fix the issues above.")
        print("\n" + "=" * 60)
        print("ERROR: System requirements not met!")
        print("=" * 60)
        for check_name, (passed, message) in checks.items():
            if not passed:
                print(f"✗ {check_name}: {message}")
        print("=" * 60)
        input("\nPress Enter to exit...")
        sys.exit(1)
    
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
            # Try alternative ports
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
                print("\n" + "=" * 60)
                print("ERROR: All ports are busy!")
                print("=" * 60)
                print("\nPlease close other Gradio applications and try again.")
                print("Or specify a different port:")
                print("  set GRADIO_SERVER_PORT=7870")
                print("  python app.py")
                sys.exit(1)
        else:
            raise


def create_gradio_app():
    """Create Gradio application interface with Resume capability"""
    
    with gr.Blocks(
        title="OCR Fine-tuning with Auto Resume",
        theme=gr.themes.Soft(),
        css="""
        @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Lao:wght@400;700&family=Noto+Sans+Thai:wght@400;700&display=swap');
        
        * {
            font-family: 'Noto Sans Thai', 'Noto Sans Lao', 'Segoe UI', Tahoma, sans-serif !important;
        }
        
        .gradio-container {
            max-width: 1600px !important;
        }
        .instruction-box {
            background-color: #f0f7ff;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #2196F3;
            margin: 10px 0;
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
        
        /* OCR Result Text */
        textarea, .output-text {
            font-family: 'Noto Sans Thai', 'Noto Sans Lao', monospace !important;
            font-size: 16px !important;
            line-height: 1.6 !important;
        }
        """
    ) as app:
        
        # Header
        gr.Markdown("""
        # 🚀 OCR Fine-tuning (Auto Resume Enabled)
        
        ระบบ Fine-tune โมเดล OCR สำหรับภาษาลาว บน GPU NVIDIA RTX 4090
        
        **Features:** Fast Training • Real-time Monitoring • Auto Checkpoint • Experiment Tracking • **🔄 Auto Resume**
        
        ---
        """)
        
        # Check for pending training
        resume_info = resume_manager.get_resume_info()
        
        if resume_info.get('has_pending'):
            # Show Resume Alert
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
        
        # Quick Start Guide
        gr.Markdown("""
        ### 📖 Quick Start Guide
        
        1. **📁 Dataset Tab** - นำเข้า dataset ของคุณ (ภาพ + text labels)
        2. **🤖 Model Tab** - เลือกและดาวน์โหลดโมเดล
        3. **🎯 Training Tab** - เริ่ม fine-tune โมเดล
        4. **🧪 Testing Tab** - ทดสอบโมเดลที่ train แล้ว
        5. **📊 Experiments Tab** - เปรียบเทียบผลการ training
        """)
        
        with gr.Tabs() as tabs:
            
            # Tab 1: Resume Info
            with gr.Tab("🔄 Resume Info"):
                create_resume_tab()
            
            # Tab 2: Training
            with gr.Tab("🎯 Training"):
                gr.Markdown("## Training Tab")
                gr.Markdown("*Training functionality will be integrated here*")
        
        # Footer
        gr.Markdown("""
        ---
        Made with ❤️ for Lao OCR | Auto Resume Feature Enabled
        """)
    
    return app


def create_resume_tab():
    """Create Resume Information Tab"""
    
    gr.Markdown("""
    ## 🔄 Resume Training Information
    
    <div class="instruction-box">
    
    ### 📖 ระบบ Auto Resume
    
    ระบบจะตรวจสอบและบันทึกสถานะการ training อัตโนมัติ:
    
    - ✅ **Auto Save:** บันทึก checkpoint ทุก N steps
    - ✅ **Auto Detect:** ตรวจจับงานที่ค้างไว้เมื่อเปิดโปรแกรม
    - ✅ **One-Click Resume:** กดปุ่มเดียวเพื่อทำงานต่อ
    - ✅ **Error Recovery:** กู้คืนงานที่ล้มเหลว
    
    </div>
    """)
    
    with gr.Row():
        check_btn = gr.Button("🔍 ตรวจสอบงานที่ค้างไว้", variant="primary")
        refresh_btn = gr.Button("🔄 Refresh", variant="secondary")
    
    resume_info_display = gr.JSON(label="Resume Information")
    history_display = gr.JSON(label="Training History")
    
    def check_resume_info():
        return resume_manager.get_resume_info()
    
    def get_training_history():
        history = resume_manager.get_all_training_history()
        return history[:10]  # Show last 10
    
    check_btn.click(
        fn=check_resume_info,
        inputs=None,
        outputs=[resume_info_display]
    )
    
    refresh_btn.click(
        fn=get_training_history,
        inputs=None,
        outputs=[history_display]
    )


if __name__ == "__main__":
    main()
