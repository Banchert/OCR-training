"""
Merge and Optimize Model
รวมและลดขนาดโมเดล

วิธีใช้:
    # Merge LoRA adapter
    python merge_and_optimize.py merge \
        --adapter ./models/lao_adapter \
        --output ./models/lao_ocr_merged

    # Quantize เป็น INT8
    python merge_and_optimize.py quantize \
        --model ./models/lao_ocr_merged \
        --output ./models/lao_ocr_int8 \
        --bits 8

    # Quantize เป็น INT4
    python merge_and_optimize.py quantize \
        --model ./models/lao_ocr_merged \
        --output ./models/lao_ocr_int4 \
        --bits 4

    # ทำทั้งหมด (merge + quantize)
    python merge_and_optimize.py all \
        --adapter ./models/lao_adapter \
        --output ./models/lao_ocr_optimized
"""

import argparse
import os
import sys
from pathlib import Path
import torch

sys.path.append('.')

from transformers import AutoModelForVision2Seq, AutoProcessor, BitsAndBytesConfig
from peft import PeftModel


def get_model_size(path: str) -> float:
    """คำนวณขนาดโมเดล (GB)"""
    if not os.path.exists(path):
        return 0.0
    
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(path):
        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            total_size += os.path.getsize(filepath)
    
    return total_size / (1024**3)


def merge_adapter(
    base_model_name: str,
    adapter_path: str,
    output_path: str
):
    """
    Merge LoRA adapter เข้ากับ base model
    
    Args:
        base_model_name: ชื่อ base model
        adapter_path: path ของ adapter
        output_path: path สำหรับบันทึก merged model
    """
    print("\n" + "=" * 80)
    print("MERGE LORA ADAPTER")
    print("=" * 80)
    
    print(f"\nBase model: {base_model_name}")
    print(f"Adapter: {adapter_path}")
    print(f"Output: {output_path}")
    
    # โหลด base model
    print("\n[1/4] Loading base model...")
    base_model = AutoModelForVision2Seq.from_pretrained(
        base_model_name,
        torch_dtype=torch.float16,
        device_map="auto"
    )
    print("✓ Base model loaded")
    
    # โหลด adapter
    print("\n[2/4] Loading LoRA adapter...")
    model = PeftModel.from_pretrained(base_model, adapter_path)
    print("✓ Adapter loaded")
    
    # Merge
    print("\n[3/4] Merging adapter with base model...")
    merged_model = model.merge_and_unload()
    print("✓ Merge completed")
    
    # Save
    print("\n[4/4] Saving merged model...")
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)
    
    merged_model.save_pretrained(output_path)
    
    # Save processor
    processor = AutoProcessor.from_pretrained(base_model_name)
    processor.save_pretrained(output_path)
    
    print(f"✓ Saved to: {output_path}")
    
    # แสดงขนาด
    size = get_model_size(str(output_path))
    print(f"\n✓ Merged model size: {size:.2f} GB")
    
    print("\n" + "=" * 80)
    print("MERGE COMPLETED! 🎉")
    print("=" * 80)
    
    return str(output_path)


def quantize_model(
    model_path: str,
    output_path: str,
    bits: int = 8
):
    """
    Quantize โมเดล
    
    Args:
        model_path: path ของโมเดล
        output_path: path สำหรับบันทึก
        bits: 8 (INT8) or 4 (INT4)
    """
    print("\n" + "=" * 80)
    print(f"QUANTIZE MODEL TO INT{bits}")
    print("=" * 80)
    
    print(f"\nInput model: {model_path}")
    print(f"Output: {output_path}")
    print(f"Quantization: INT{bits}")
    
    # ขนาดเดิม
    original_size = get_model_size(model_path)
    print(f"\nOriginal size: {original_size:.2f} GB")
    
    # Quantization config
    print(f"\n[1/3] Creating quantization config (INT{bits})...")
    if bits == 8:
        quantization_config = BitsAndBytesConfig(
            load_in_8bit=True,
            llm_int8_threshold=6.0
        )
    elif bits == 4:
        quantization_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_quant_type="nf4"
        )
    else:
        raise ValueError("bits must be 8 or 4")
    
    print("✓ Config created")
    
    # โหลดและ quantize
    print(f"\n[2/3] Loading and quantizing model...")
    model = AutoModelForVision2Seq.from_pretrained(
        model_path,
        quantization_config=quantization_config,
        device_map="auto"
    )
    print("✓ Model quantized")
    
    # Save
    print(f"\n[3/3] Saving quantized model...")
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)
    
    model.save_pretrained(output_path)
    
    # Copy processor
    processor = AutoProcessor.from_pretrained(model_path)
    processor.save_pretrained(output_path)
    
    print(f"✓ Saved to: {output_path}")
    
    # แสดงขนาด
    new_size = get_model_size(str(output_path))
    reduction = ((original_size - new_size) / original_size) * 100
    
    print(f"\n✓ Quantized model size: {new_size:.2f} GB")
    print(f"✓ Size reduction: {reduction:.1f}%")
    
    print("\n" + "=" * 80)
    print("QUANTIZATION COMPLETED! 🎉")
    print("=" * 80)
    
    return str(output_path)


def merge_and_quantize(
    base_model_name: str,
    adapter_path: str,
    output_path: str,
    bits: int = 8
):
    """
    Merge และ quantize ในคำสั่งเดียว
    
    Args:
        base_model_name: ชื่อ base model
        adapter_path: path ของ adapter
        output_path: path สำหรับบันทึก
        bits: 8 (INT8) or 4 (INT4)
    """
    print("\n" + "=" * 80)
    print("MERGE AND QUANTIZE")
    print("=" * 80)
    
    # Step 1: Merge
    merged_path = str(Path(output_path) / "merged")
    merge_adapter(base_model_name, adapter_path, merged_path)
    
    # Step 2: Quantize
    quantized_path = str(Path(output_path) / f"int{bits}")
    quantize_model(merged_path, quantized_path, bits)
    
    print("\n" + "=" * 80)
    print("ALL DONE! 🎉")
    print("=" * 80)
    print(f"\nMerged model: {merged_path}")
    print(f"Quantized model: {quantized_path}")
    print()
    
    return merged_path, quantized_path


def compare_models(models: list):
    """เปรียบเทียบขนาดโมเดล"""
    print("\n" + "=" * 80)
    print("MODEL SIZE COMPARISON")
    print("=" * 80)
    print()
    
    print(f"{'Model':<30} {'Size (GB)':<15} {'Reduction':<15}")
    print("-" * 80)
    
    base_size = None
    for model_info in models:
        name = model_info['name']
        path = model_info['path']
        
        if os.path.exists(path):
            size = get_model_size(path)
            
            if base_size is None:
                base_size = size
                reduction = "-"
            else:
                reduction = f"{((base_size - size) / base_size) * 100:.1f}%"
            
            print(f"{name:<30} {size:<15.2f} {reduction:<15}")
        else:
            print(f"{name:<30} {'Not found':<15} {'-':<15}")
    
    print()


def main():
    parser = argparse.ArgumentParser(
        description='Merge and Optimize Model',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to run')
    
    # Merge command
    merge_parser = subparsers.add_parser('merge', help='Merge LoRA adapter')
    merge_parser.add_argument('--base_model', type=str, default='Qwen/Qwen2-VL-2B-Instruct',
                              help='Base model name')
    merge_parser.add_argument('--adapter', type=str, required=True,
                              help='Path to LoRA adapter')
    merge_parser.add_argument('--output', type=str, required=True,
                              help='Output path')
    
    # Quantize command
    quantize_parser = subparsers.add_parser('quantize', help='Quantize model')
    quantize_parser.add_argument('--model', type=str, required=True,
                                 help='Path to model')
    quantize_parser.add_argument('--output', type=str, required=True,
                                 help='Output path')
    quantize_parser.add_argument('--bits', type=int, choices=[4, 8], default=8,
                                 help='Quantization bits (4 or 8)')
    
    # All command
    all_parser = subparsers.add_parser('all', help='Merge and quantize')
    all_parser.add_argument('--base_model', type=str, default='Qwen/Qwen2-VL-2B-Instruct',
                            help='Base model name')
    all_parser.add_argument('--adapter', type=str, required=True,
                            help='Path to LoRA adapter')
    all_parser.add_argument('--output', type=str, required=True,
                            help='Output path')
    all_parser.add_argument('--bits', type=int, choices=[4, 8], default=8,
                            help='Quantization bits (4 or 8)')
    
    # Compare command
    compare_parser = subparsers.add_parser('compare', help='Compare model sizes')
    compare_parser.add_argument('--models', type=str, nargs='+', required=True,
                                help='Paths to models')
    
    args = parser.parse_args()
    
    if args.command == 'merge':
        merge_adapter(args.base_model, args.adapter, args.output)
        
    elif args.command == 'quantize':
        quantize_model(args.model, args.output, args.bits)
        
    elif args.command == 'all':
        merge_and_quantize(args.base_model, args.adapter, args.output, args.bits)
        
    elif args.command == 'compare':
        models = [
            {'name': f'Model {i+1}', 'path': path}
            for i, path in enumerate(args.models)
        ]
        compare_models(models)
        
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
