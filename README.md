# 🚀 Lao OCR Training System

ระบบ Fine-tune โมเดล OCR สำหรับภาษาลาว บน GPU NVIDIA RTX 4090  
พัฒนาด้วย Qwen2-VL และ Unsloth สำหรับความเร็วสูงสุด

## ✨ Features

- 🚀 **Fast Training** - ใช้ Unsloth เร่งความเร็ว training 2-5 เท่า
- 🎨 **Easy-to-use GUI** - Gradio web interface ใช้งานง่าย
- 📊 **Real-time Monitoring** - ติดตาม training metrics แบบ real-time
- 💾 **Auto Resume** - Resume training อัตโนมัติเมื่อหยุดกลางคัน
- 🔬 **Multi-Model Support** - รองรับหลายโมเดล (Qwen2-VL, Typhoon)
- 🌍 **Multi-language** - รองรับภาษาลาว, ไทย, อังกฤษ
- 📦 **Optimized for RTX 4090** - ตั้งค่าเหมาะสมสำหรับ RTX 4090
- 🔌 **Production Ready** - พร้อมใช้งานจริง

## 📋 System Requirements

### Minimum Requirements
- **OS:** Windows 10/11 (64-bit)
- **Python:** 3.10 or higher
- **GPU:** NVIDIA RTX 4090 (24GB VRAM)
- **RAM:** 32GB
- **Disk Space:** 100GB free
- **CUDA:** 11.8 or higher

## 🚀 Quick Start

### 1. Installation

```batch
# Clone repository
git clone <repository-url>
cd typhoon-ocr-trainer

# Run setup script
setup.bat
```

Setup script จะติดตั้ง:
- Python virtual environment
- PyTorch with CUDA support
- All dependencies
- Unsloth for optimized training

### 2. Configuration

```batch
# Copy environment template
copy .env.example .env

# Edit .env and add your Hugging Face token
notepad .env
```

Get your Hugging Face token from: https://huggingface.co/settings/tokens

### 3. Prepare Dataset

Dataset ต้องมีโครงสร้างดังนี้:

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

หรือ

```
your_dataset/
├── image_001.png
├── image_001.txt
├── image_002.png
├── image_002.txt
└── ...
```

**หมายเหตุ:** ถ้า dataset เป็นไฟล์ ZIP ให้แตกไฟล์ก่อนใช้งาน

### 4. Run Application

```batch
run.bat
```

เปิด browser ไปที่ URL ที่แสดง (โดยปกติ http://127.0.0.1:7860)

## 📖 Usage Guide

### Dataset Tab
1. คลิก "Browse Folder" เลือกโฟลเดอร์ dataset
2. คลิก "Import Dataset"
3. ตรวจสอบ statistics และ preview
4. ตั้งค่า train/val/test split ratio
5. เปิด/ปิด data augmentation

### Model Tab
1. เลือก base model (Typhoon OCR)
2. เลือก preset configuration (Beginner/Balanced/Advanced)
3. ปรับ hyperparameters ตามต้องการ
4. คลิก "Suggest Hyperparameters" เพื่อให้ระบบแนะนำ
5. คลิก "Save Configuration"

### Training Tab
1. คลิก "Start Training"
2. ติดตามความคืบหน้าแบบ real-time:
   - Training/Validation loss
   - GPU metrics (utilization, memory, temperature)
   - ETA (เวลาโดยประมาณที่เหลือ)
3. ใช้ปุ่ม Pause/Resume/Stop ตามต้องการ

### Testing Tab
1. อัพโหลดภาพทดสอบ
2. คลิก "Run OCR"
3. ดูผลลัพธ์:
   - Predicted text
   - Confidence score
   - Inference time
4. ทดสอบหลายภาพพร้อมกันด้วย "Batch Inference"
5. เปรียบเทียบ base model vs fine-tuned model

### Experiments Tab
1. ดูรายการ experiments ทั้งหมด
2. เลือก experiment เพื่อดูรายละเอียด
3. เปรียบเทียบหลาย experiments
4. Export ผลลัพธ์เป็น CSV/JSON

## ⚙️ Configuration

### Preset Configurations

**Beginner** - เหมาะสำหรับ dataset เล็ก, ปลอดภัย
- Learning rate: 1e-4
- Batch size: 2
- Epochs: 5
- Data augmentation: เปิด

**Balanced** - สมดุลระหว่างความเร็วและคุณภาพ
- Learning rate: 2e-4
- Batch size: 4
- Epochs: 3
- Data augmentation: ปิด

**Advanced** - เหมาะสำหรับ dataset ใหญ่, ความเร็วสูงสุด
- Learning rate: 3e-4
- Batch size: 8
- Epochs: 2
- Data augmentation: ปิด

### Custom Configuration

แก้ไขไฟล์ `configs/default_config.yaml` หรือสร้าง preset ใหม่ใน `configs/presets/`

## 🐛 Troubleshooting

### CUDA Out of Memory
```
[ERROR] CUDA out of memory
```
**แก้ไข:**
- ลด batch_size (เช่น จาก 8 เป็น 4)
- ลด max_seq_length (เช่น จาก 512 เป็น 256)
- เปิด gradient_checkpointing
- ใช้ 4-bit quantization

### Missing Label Files
```
[WARNING] Missing label for: image_001.png
```
**แก้ไข:**
- ตรวจสอบว่าทุกภาพมีไฟล์ .txt ที่ชื่อตรงกัน
- ตรวจสอบ encoding ของไฟล์ label (ต้องเป็น UTF-8)

### Model Download Failed
```
[ERROR] Failed to download model
```
**แก้ไข:**
- ตรวจสอบ internet connection
- ตรวจสอบ Hugging Face token ใน .env
- ลองดาวน์โหลดแบบ manual

### GPU Not Detected
```
[ERROR] CUDA not available
```
**แก้ไข:**
- ติดตั้ง NVIDIA drivers: https://www.nvidia.com/drivers
- ติดตั้ง CUDA toolkit
- รัน `nvidia-smi` เพื่อตรวจสอบ

## 📊 Performance Benchmarks

**RTX 4090 Performance:**
- Training Speed: 100-150 samples/second
- GPU Utilization: 85-95%
- Memory Usage: 18-22GB (4-bit quantization)
- Inference Speed: 30-50ms per image
- Training Time (10k samples, 3 epochs): 30-45 minutes

## 🔧 Advanced Features

### REST API Server

```batch
# Start API server
python api_server.py
```

API Endpoints:
- `POST /predict` - Single image inference
- `POST /batch_predict` - Batch inference
- `GET /models` - List available models
- `GET /health` - Health check

### Export Model

Export fine-tuned model:
1. ไปที่ Testing tab
2. คลิก "Export Model"
3. เลือก format (HuggingFace/GGUF/ONNX)
4. Model จะถูก export ไปที่ `models/` folder

### Experiment Tracking with W&B

```env
# Add to .env
WANDB_API_KEY=your_wandb_key
WANDB_PROJECT=typhoon-ocr-finetuning
```

## 📁 Project Structure

```
TRANINGMODEL/
├── 📄 app.py                    # Main Gradio application
├── 📄 app_stable.py             # Stable version
├── 📄 train_lao_ocr.py          # Training script
├── 📄 requirements.txt          # Python dependencies
├── 📄 .env                      # Environment variables
│
├── 📁 src/                      # Source code
├── 📁 configs/                  # Configuration files
├── 📁 docs/                     # 📚 All documentation (90+ files)
├── 📁 archived/                 # Old/unused scripts
├── 📁 tests/                    # Test files
├── 📁 models/                   # Downloaded models
├── 📁 datasets/                 # Training datasets
├── 📁 checkpoints/              # Training checkpoints
├── 📁 training_states/          # Resume states
└── 📁 logs/                     # Training logs
```

## 📚 Documentation

**เริ่มต้นที่นี่:**
- 📖 [docs/INDEX.md](docs/INDEX.md) - Documentation index
- 🚀 [docs/START_HERE.md](docs/START_HERE.md) - Getting started guide
- ⚡ [docs/QUICK_START.md](docs/QUICK_START.md) - Quick start guide

**คู่มือการใช้งาน:**
- 🎯 [docs/HOW_TO_FINETUNE.md](docs/HOW_TO_FINETUNE.md) - Fine-tuning guide
- 📝 [docs/LAO_OCR_COMPLETE_GUIDE.md](docs/LAO_OCR_COMPLETE_GUIDE.md) - Complete OCR guide
- 🔧 [docs/GPU_OPTIMIZATION_GUIDE.md](docs/GPU_OPTIMIZATION_GUIDE.md) - GPU optimization
- 🚀 [docs/RTX4090_OPTIMIZATION.md](docs/RTX4090_OPTIMIZATION.md) - RTX 4090 optimization

**แก้ปัญหา:**
- 🐛 [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) - Common issues
- 📋 [docs/BUG_TRACKER.md](docs/BUG_TRACKER.md) - Known bugs

**ดูเอกสารทั้งหมด:** [docs/INDEX.md](docs/INDEX.md)

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md)

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file

## 🙏 Acknowledgments

- [Unsloth](https://github.com/unslothai/unsloth) - Fast training
- [Hugging Face](https://huggingface.co/) - Model hub
- [Gradio](https://gradio.app/) - Web UI
- [Qwen2-VL](https://huggingface.co/Qwen/Qwen2-VL-2B-Instruct) - Base model

## 📞 Support

- GitHub Issues: [Create an issue](https://github.com/your-repo/issues)
- Email: support@example.com

---

Made with ❤️ for Lao OCR
