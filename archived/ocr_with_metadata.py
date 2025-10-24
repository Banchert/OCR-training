"""
🔍 OCR with Metadata Extraction
ตัวอย่างการใช้งานโมเดล OCR สำหรับแยก metadata จากเอกสาร
"""

import torch
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
from PIL import Image
import json
from pathlib import Path
from typing import Dict, List, Optional
import sys


class OCRMetadataExtractor:
    """Class สำหรับ OCR และแยก metadata"""
    
    def __init__(self, model_path: str):
        """
        Initialize OCR model
        
        Args:
            model_path: Path to fine-tuned model
        """
        print(f"Loading model from: {model_path}")
        
        self.processor = AutoProcessor.from_pretrained(
            model_path,
            trust_remote_code=True
        )
        
        self.model = Qwen2VLForConditionalGeneration.from_pretrained(
            model_path,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True
        )
        
        self.model.eval()
        print("✅ Model loaded successfully")
    
    def _run_inference(self, image_path: str, prompt: str) -> str:
        """Run OCR inference"""
        
        messages = [{
            "role": "user",
            "content": [
                {"type": "image", "image": image_path},
                {"type": "text", "text": prompt}
            ]
        }]
        
        # Process
        text = self.processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        
        image_inputs, video_inputs = self.processor.process_vision_info(messages)
        
        inputs = self.processor(
            text=[text],
            images=image_inputs,
            videos=video_inputs,
            padding=True,
            return_tensors="pt",
        )
        inputs = inputs.to(self.model.device)
        
        # Generate
        with torch.no_grad():
            generated_ids = self.model.generate(
                **inputs,
                max_new_tokens=1024,
                do_sample=False
            )
        
        # Decode
        generated_ids_trimmed = [
            out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
        ]
        
        output_text = self.processor.batch_decode(
            generated_ids_trimmed,
            skip_special_tokens=True,
            clean_up_tokenization_spaces=False
        )[0]
        
        return output_text
    
    def extract_id_card(self, image_path: str) -> Dict:
        """
        Extract metadata from Lao ID card
        
        Args:
            image_path: Path to ID card image
            
        Returns:
            Dictionary with extracted metadata
        """
        
        prompt = """Extract all information from this Lao ID card.

Required fields (use Lao language keys):
- ຊື່ (First Name)
- ນາມສະກຸນ (Last Name)
- ເລກບັດປະຈຳຕົວ (ID Number - 13 digits)
- ວັນເດືອນປີເກີດ (Date of Birth - DD/MM/YYYY)
- ບ້ານ (Village)
- ເມືອງ (District)
- ແຂວງ (Province)
- ວັນອອກບັດ (Issue Date - DD/MM/YYYY)
- ວັນໝົດອາຍຸ (Expiry Date - DD/MM/YYYY)

Return ONLY valid JSON format with these exact keys."""
        
        result = self._run_inference(image_path, prompt)
        
        try:
            # Parse JSON
            data = json.loads(result)
            return data
        except json.JSONDecodeError:
            # If not valid JSON, try to extract manually
            print("⚠️  Could not parse as JSON, returning raw text")
            return {"raw_text": result}
    
    def extract_invoice(self, image_path: str) -> Dict:
        """
        Extract metadata from invoice/receipt
        
        Args:
            image_path: Path to invoice image
            
        Returns:
            Dictionary with invoice data
        """
        
        prompt = """Extract invoice information from this image.

Required fields:
- invoice_number: string
- date: string (DD/MM/YYYY)
- vendor_name: string
- vendor_address: string
- items: array of {description: string, quantity: number, unit_price: number, total: number}
- subtotal: number
- tax: number
- total: number
- currency: string

Return ONLY valid JSON format."""
        
        result = self._run_inference(image_path, prompt)
        
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return {"raw_text": result}
    
    def extract_table(self, image_path: str) -> Dict:
        """
        Extract table from image
        
        Args:
            image_path: Path to image with table
            
        Returns:
            Dictionary with headers and rows
        """
        
        prompt = """Extract the table from this image.

Return as JSON with:
- headers: array of column names
- rows: array of arrays (each row's values)

Example:
{
  "headers": ["Name", "Age", "City"],
  "rows": [
    ["John", "25", "Vientiane"],
    ["Mary", "30", "Luang Prabang"]
  ]
}

Return ONLY valid JSON format."""
        
        result = self._run_inference(image_path, prompt)
        
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return {"raw_text": result}
    
    def extract_form(self, image_path: str, fields: List[str]) -> Dict:
        """
        Extract specific fields from form
        
        Args:
            image_path: Path to form image
            fields: List of field names to extract
            
        Returns:
            Dictionary with extracted fields
        """
        
        fields_str = "\n".join([f"- {field}" for field in fields])
        
        prompt = f"""Extract the following information from this form:

{fields_str}

Return as JSON with these exact field names as keys.
Return ONLY valid JSON format."""
        
        result = self._run_inference(image_path, prompt)
        
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return {"raw_text": result}
    
    def extract_custom(self, image_path: str, prompt: str) -> str:
        """
        Custom extraction with user-defined prompt
        
        Args:
            image_path: Path to image
            prompt: Custom prompt
            
        Returns:
            Extracted text
        """
        return self._run_inference(image_path, prompt)


def demo_id_card():
    """Demo: ID Card extraction"""
    
    print("\n" + "=" * 80)
    print("Demo 1: ID Card Metadata Extraction")
    print("=" * 80 + "\n")
    
    # Initialize
    model_path = "./models/lora_adapters/lao_ocr_20251005_214543"
    extractor = OCRMetadataExtractor(model_path)
    
    # Extract
    image_path = "examples/lao_id_card.jpg"
    
    if not Path(image_path).exists():
        print(f"⚠️  Example image not found: {image_path}")
        print("Please provide your own ID card image")
        return
    
    print(f"Processing: {image_path}")
    data = extractor.extract_id_card(image_path)
    
    # Display
    print("\n📊 Extracted Metadata:")
    print(json.dumps(data, ensure_ascii=False, indent=2))
    
    # Save
    output_file = "id_card_metadata.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Saved to: {output_file}")


def demo_invoice():
    """Demo: Invoice extraction"""
    
    print("\n" + "=" * 80)
    print("Demo 2: Invoice Metadata Extraction")
    print("=" * 80 + "\n")
    
    model_path = "./models/lora_adapters/lao_ocr_20251005_214543"
    extractor = OCRMetadataExtractor(model_path)
    
    image_path = "examples/invoice.jpg"
    
    if not Path(image_path).exists():
        print(f"⚠️  Example image not found: {image_path}")
        return
    
    print(f"Processing: {image_path}")
    data = extractor.extract_invoice(image_path)
    
    print("\n📊 Extracted Invoice Data:")
    print(json.dumps(data, ensure_ascii=False, indent=2))
    
    # Calculate summary
    if 'items' in data:
        print("\n📋 Summary:")
        print(f"   Total items: {len(data['items'])}")
        print(f"   Subtotal: {data.get('subtotal', 0)}")
        print(f"   Tax: {data.get('tax', 0)}")
        print(f"   Total: {data.get('total', 0)}")


def demo_table():
    """Demo: Table extraction"""
    
    print("\n" + "=" * 80)
    print("Demo 3: Table Extraction")
    print("=" * 80 + "\n")
    
    model_path = "./models/lora_adapters/lao_ocr_20251005_214543"
    extractor = OCRMetadataExtractor(model_path)
    
    image_path = "examples/table.jpg"
    
    if not Path(image_path).exists():
        print(f"⚠️  Example image not found: {image_path}")
        return
    
    print(f"Processing: {image_path}")
    data = extractor.extract_table(image_path)
    
    print("\n📊 Extracted Table:")
    print(json.dumps(data, ensure_ascii=False, indent=2))
    
    # Convert to pandas DataFrame
    try:
        import pandas as pd
        if 'headers' in data and 'rows' in data:
            df = pd.DataFrame(data['rows'], columns=data['headers'])
            print("\n📋 DataFrame:")
            print(df)
            
            # Save to CSV
            df.to_csv('extracted_table.csv', index=False, encoding='utf-8-sig')
            print("\n✅ Saved to: extracted_table.csv")
    except ImportError:
        print("\n⚠️  pandas not installed, skipping DataFrame conversion")


def demo_batch_processing():
    """Demo: Batch processing"""
    
    print("\n" + "=" * 80)
    print("Demo 4: Batch Processing")
    print("=" * 80 + "\n")
    
    model_path = "./models/lora_adapters/lao_ocr_20251005_214543"
    extractor = OCRMetadataExtractor(model_path)
    
    # Process multiple images
    image_folder = Path("examples/batch")
    
    if not image_folder.exists():
        print(f"⚠️  Batch folder not found: {image_folder}")
        print("Creating example structure...")
        image_folder.mkdir(parents=True, exist_ok=True)
        return
    
    results = []
    
    for image_path in image_folder.glob('*.jpg'):
        print(f"Processing: {image_path.name}")
        
        try:
            data = extractor.extract_id_card(str(image_path))
            results.append({
                'file': image_path.name,
                'data': data,
                'status': 'success'
            })
        except Exception as e:
            results.append({
                'file': image_path.name,
                'error': str(e),
                'status': 'failed'
            })
    
    # Save results
    output_file = 'batch_results.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Processed {len(results)} images")
    print(f"✅ Results saved to: {output_file}")


def main():
    """Main function"""
    
    print("\n" + "=" * 80)
    print("  🔍 OCR with Metadata Extraction - Examples")
    print("=" * 80)
    
    if len(sys.argv) < 2:
        print("\nUsage:")
        print("  python ocr_with_metadata.py <demo_number>")
        print("\nAvailable demos:")
        print("  1 - ID Card extraction")
        print("  2 - Invoice extraction")
        print("  3 - Table extraction")
        print("  4 - Batch processing")
        print("\nExample:")
        print("  python ocr_with_metadata.py 1")
        return
    
    demo_num = sys.argv[1]
    
    if demo_num == '1':
        demo_id_card()
    elif demo_num == '2':
        demo_invoice()
    elif demo_num == '3':
        demo_table()
    elif demo_num == '4':
        demo_batch_processing()
    else:
        print(f"❌ Invalid demo number: {demo_num}")
        print("Please choose 1, 2, 3, or 4")


if __name__ == "__main__":
    main()
