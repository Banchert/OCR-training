# OCR Fine-Tuning System

A comprehensive system for fine-tuning OCR models (DeepSeek-OCR and Qwen-VL) for Thai/Lao scripts and decorative text.

## Features

- **Multi-Model Support**: Fine-tune Qwen3-VL-2B model for OCR tasks
- **Flexible Training**: Full fine-tuning or Parameter-Efficient Fine-Tuning (LoRA)
- **Thai/Lao Support**: Extended tokenizer for Thai and Lao characters
- **Data Augmentation**: Built-in image augmentation pipeline
- **Web UI**: Gradio-based interface for training and inference
- **Model Registry**: Track and manage multiple trained models
- **Resume Training**: Automatic checkpoint saving and resume capability

## Installation

```bash
# Clone repository
git clone <repository-url>
cd ocr-finetuning-system

# Install dependencies
pip install -r requirements.txt

# Or install as package
pip install -e .
```

## Quick Start

### 1. Prepare Dataset

Organize your dataset in one of these formats:

**Directory Format:**
```
dataset/
├── images/
│   ├── sample_001.jpg
│   └── sample_002.png
└── transcripts/
    ├── sample_001.txt
    └── sample_002.txt
```

**JSON Format:**
```json
[
  {
    "image_path": "images/sample_001.jpg",
    "text": "ข้อความภาษาไทย"
  }
]
```

### 2. Launch Web UI

```bash
python src/ui/gradio_app.py
```

### 3. Configure Training

- Select model type (Qwen3-VL-2B)
- Choose training strategy (LoRA or Full)
- Set dataset path and hyperparameters
- Click "Start Training"

## Hardware Requirements

### Qwen3-VL-2B (LoRA)
- GPU: 8GB+ VRAM (RTX 3070, RTX 4060 Ti, RTX 3080)
- RAM: 16GB
- Storage: 20GB

## Configuration

Example training configuration:

```python
config = {
    'model_type': 'qwen3-vl',
    'base_model': 'Qwen/Qwen3-VL-2B-Instruct',
    'training_strategy': 'lora',
    'dataset_path': './dataset',
    'learning_rate': 2e-5,
    'batch_size': 4,
    'num_epochs': 3,
    'lora_r': 8,
    'lora_alpha': 16,
    'enable_augmentation': True
}
```

## Project Structure

```
src/
├── models/          # Model wrappers and factory
├── trainers/        # Training strategies
├── tokenizers/      # Tokenizer management
├── dataset/         # Dataset loading and preprocessing
├── config/          # Configuration system
├── utils/           # Utility functions
├── registry/        # Model registry
└── ui/              # Gradio web interface
```

## License

MIT License

## Citation

If you use this system, please cite:
- Qwen3-VL: https://github.com/QwenLM/Qwen3-VL
