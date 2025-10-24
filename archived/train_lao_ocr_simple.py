"""
🚀 OCR Fine-tuning for Lao Language
ການຝຶກອົບຮົມ OCR ສຳລັບພາສາລາວ

Simple script to fine-tune OCR model for Lao text
"""

import os
import sys
import torch
from pathlib import Path
from PIL import Image
from tqdm import tqdm
import random

print("=" * 70)
print("🚀 OCR Fine-tuning for Lao Language")
print("   ການຝຶກອົບຮົມ OCR ສຳລັບພາສາລາວ")
print("=" * 70)
print()

# ===== ປັບແຕ່ງຕົວແປເຫຼົ່ານີ້ =====
DATASET_PATH = "path/to/your/dataset"  # ປ່ຽນເປັນ path ຂອງທ່ານ
MODEL_NAME = "Qwen/Qwen2-VL-2B-Instruct"
OUTPUT_DIR = "./models/lao-ocr-finetuned"
LEARNING_RATE = 2e-4
BATCH_SIZE = 4
NUM_EPOCHS = 3
# =====================================

print("📋 Configuration:")
print(f"   Dataset: {DATASET_PATH}")
print(f"   Model: {MODEL_NAME}")
print(f"   Output: {OUTPUT_DIR}")
print(f"   Batch size: {BATCH_SIZE}")
print(f"   Epochs: {NUM_EPOCHS}")
print()

# Check system
print("🔍 Checking system...")
print(f"   Python: {sys.version.split()[0]}")
print(f"   PyTorch: {torch.__version__}")
print(f"   CUDA available: {torch.cuda.is_available()}")

if torch.cuda.is_available():
    print(f"   GPU: {torch.cuda.get_device_name(0)}")
    vram = torch.cuda.get_device_properties(0).total_memory / 1024**3
    print(f"   VRAM: {vram:.1f} GB")
else:
    print("   ⚠️ WARNING: No GPU detected!")
    response = input("   Continue anyway? (y/n): ")
    if response.lower() != 'y':
        sys.exit(1)

print()

# Load dataset
print("📁 Loading dataset...")
dataset_path = Path(DATASET_PATH)

if not dataset_path.exists():
    print(f"❌ Error: Dataset path not found: {DATASET_PATH}")
    print()
    print("💡 Please:")
    print("   1. Extract your ZIP file")
    print("   2. Update DATASET_PATH in this script")
    print("   3. Make sure you have this structure:")
    print("      dataset/")
    print("      ├── images/")
    print("      │   ├── 001.png")
    print("      │   └── ...")
    print("      └── labels/")
    print("          ├── 001.txt")
    print("          └── ...")
    sys.exit(1)

images_dir = dataset_path / 'images'
labels_dir = dataset_path / 'labels'

if not images_dir.exists() or not labels_dir.exists():
    print(f"❌ Error: Missing images/ or labels/ folder")
    print(f"   Looking in: {dataset_path}")
    sys.exit(1)

# Scan for images
image_files = list(images_dir.glob('*.png')) + list(images_dir.glob('*.jpg'))
print(f"   Found {len(image_files)} images")

# Match with labels
data = []
missing = []

for img_path in tqdm(image_files, desc="Scanning"):
    label_path = labels_dir / f"{img_path.stem}.txt"
    
    if not label_path.exists():
        missing.append(img_path.name)
        continue
    
    try:
        with open(label_path, 'r', encoding='utf-8') as f:
            text = f.read().strip()
        
        if text:
            data.append({
                'image_path': str(img_path),
                'text': text
            })
    except Exception as e:
        print(f"   ⚠️ Error reading {label_path.name}: {e}")

print(f"✅ Loaded {len(data)} valid pairs")

if missing:
    print(f"⚠️ Missing labels for {len(missing)} images")
    if len(missing) <= 5:
        print(f"   {missing}")

if len(data) == 0:
    print("❌ No valid data found!")
    sys.exit(1)

# Show samples
print()
print("📝 Sample data:")
for i, item in enumerate(data[:3]):
    print(f"   {i+1}. {Path(item['image_path']).name}")
    print(f"      Text: {item['text'][:60]}...")

print()

# Split dataset
random.seed(42)
random.shuffle(data)

n_train = int(len(data) * 0.8)
n_val = int(len(data) * 0.1)

train_data = data[:n_train]
val_data = data[n_train:n_train+n_val]
test_data = data[n_train+n_val:]

print(f"📊 Dataset split:")
print(f"   Train: {len(train_data)} samples")
print(f"   Validation: {len(val_data)} samples")
print(f"   Test: {len(test_data)} samples")
print()

# Install required packages
print("📦 Checking dependencies...")
try:
    from transformers import AutoProcessor, AutoModelForVision2Seq, TrainingArguments, Trainer
    print("   ✅ transformers installed")
except ImportError:
    print("   ❌ transformers not installed")
    print("   Installing...")
    os.system("pip install transformers accelerate peft bitsandbytes -q")

print()

# Load model
print("📥 Loading model...")
print("   (This may take 5-10 minutes on first run)")

try:
    from transformers import AutoProcessor, AutoModelForVision2Seq
    
    processor = AutoProcessor.from_pretrained(MODEL_NAME)
    print("   ✅ Processor loaded")
    
    model = AutoModelForVision2Seq.from_pretrained(
        MODEL_NAME,
        torch_dtype=torch.float16,
        device_map="auto"
    )
    print("   ✅ Model loaded")
    
    if torch.cuda.is_available():
        allocated = torch.cuda.memory_allocated() / 1024**3
        print(f"   💾 GPU Memory used: {allocated:.2f} GB")
    
except Exception as e:
    print(f"   ❌ Error loading model: {e}")
    print()
    print("💡 This might be because:")
    print("   1. No internet connection")
    print("   2. Hugging Face token needed")
    print("   3. Not enough GPU memory")
    sys.exit(1)

print()
print("=" * 70)
print("🎉 Setup complete! Ready to train!")
print("=" * 70)
print()
print("⚠️ IMPORTANT:")
print("   Training will take several hours depending on your dataset size")
print("   Make sure your computer won't go to sleep")
print()

response = input("Start training now? (y/n): ")
if response.lower() != 'y':
    print("Training cancelled.")
    sys.exit(0)

print()
print("🚀 Starting training...")
print("   You can monitor progress below")
print()

# Create dataset class
from torch.utils.data import Dataset as TorchDataset

class LaoOCRDataset(TorchDataset):
    def __init__(self, data, processor, max_length=512):
        self.data = data
        self.processor = processor
        self.max_length = max_length
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        item = self.data[idx]
        image = Image.open(item['image_path']).convert('RGB')
        
        encoding = self.processor(
            images=image,
            text=item['text'],
            return_tensors="pt",
            padding="max_length",
            truncation=True,
            max_length=self.max_length
        )
        
        return {k: v.squeeze(0) for k, v in encoding.items()}

# Create datasets
train_dataset = LaoOCRDataset(train_data, processor)
val_dataset = LaoOCRDataset(val_data, processor)

# Training arguments
from transformers import TrainingArguments, Trainer

training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,
    num_train_epochs=NUM_EPOCHS,
    per_device_train_batch_size=BATCH_SIZE,
    per_device_eval_batch_size=BATCH_SIZE,
    learning_rate=LEARNING_RATE,
    warmup_steps=10,
    logging_steps=10,
    eval_steps=50,
    save_steps=100,
    evaluation_strategy="steps",
    save_strategy="steps",
    load_best_model_at_end=True,
    fp16=True,
    gradient_checkpointing=True,
    report_to="none",
)

# Create trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
)

# Train!
try:
    trainer.train()
    print()
    print("=" * 70)
    print("✅ Training complete!")
    print("=" * 70)
    
    # Save model
    model.save_pretrained(OUTPUT_DIR)
    processor.save_pretrained(OUTPUT_DIR)
    print(f"💾 Model saved to: {OUTPUT_DIR}")
    
    # Test
    if test_data:
        print()
        print("🧪 Testing model...")
        
        def test_ocr(image_path):
            image = Image.open(image_path).convert('RGB')
            inputs = processor(images=image, return_tensors="pt").to(model.device)
            
            with torch.no_grad():
                outputs = model.generate(**inputs, max_length=512)
            
            return processor.decode(outputs[0], skip_special_tokens=True)
        
        for i, item in enumerate(test_data[:3]):
            print(f"\nExample {i+1}:")
            print(f"   Image: {Path(item['image_path']).name}")
            print(f"   Ground truth: {item['text']}")
            
            predicted = test_ocr(item['image_path'])
            print(f"   Predicted: {predicted}")
    
    print()
    print("🎉 All done! Your model is ready to use!")
    print()
    print("To use your model:")
    print(f"   from transformers import AutoProcessor, AutoModelForVision2Seq")
    print(f"   processor = AutoProcessor.from_pretrained('{OUTPUT_DIR}')")
    print(f"   model = AutoModelForVision2Seq.from_pretrained('{OUTPUT_DIR}')")
    
except KeyboardInterrupt:
    print()
    print("⚠️ Training interrupted by user")
    print(f"   Partial model saved in: {OUTPUT_DIR}")
    
except Exception as e:
    print()
    print(f"❌ Error during training: {e}")
    print()
    print("💡 Common issues:")
    print("   - GPU out of memory: Reduce BATCH_SIZE to 2 or 1")
    print("   - CUDA error: Restart and try again")
    sys.exit(1)
