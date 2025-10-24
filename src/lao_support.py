"""
Lao Language Support Module
โมดูลรองรับภาษาลาวสำหรับ OCR Fine-tuning
"""

import re
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger('OCR.LaoSupport')

class LaoLanguageSupport:
    """รองรับภาษาลาว"""
    
    # Lao Unicode ranges
    LAO_CONSONANTS = 'ກຂຄງຈສຊຍດຕຖທນບປຜຝພຟມຢຣລວຫອຮ'
    LAO_VOWELS = 'ະັາຳິີຶືຸູົຼຽ'
    LAO_TONE_MARKS = '່້໊໋'
    LAO_NUMBERS = '໐໑໒໓໔໕໖໗໘໙'
    LAO_SPECIAL = 'ຯໆໃໄ'
    
    # All Lao characters
    LAO_CHARS = LAO_CONSONANTS + LAO_VOWELS + LAO_TONE_MARKS + LAO_NUMBERS + LAO_SPECIAL
    
    # Common character confusions
    SIMILAR_CHARS = {
        'ສ': ['ຊ'],
        'ຊ': ['ສ'],
        'ດ': ['ຕ'],
        'ຕ': ['ດ'],
        'ບ': ['ປ'],
        'ປ': ['ບ'],
        'ຍ': ['ຢ'],
        'ຢ': ['ຍ'],
    }
    
    def __init__(self):
        """Initialize Lao language support"""
        logger.info("Lao language support initialized")
    
    def is_lao_text(self, text: str) -> bool:
        """
        ตรวจสอบว่าข้อความเป็นภาษาลาวหรือไม่
        
        Args:
            text: ข้อความที่ต้องการตรวจสอบ
            
        Returns:
            True ถ้าเป็นภาษาลาว
        """
        if not text:
            return False
        
        # นับจำนวน Lao characters
        lao_count = sum(1 for char in text if char in self.LAO_CHARS)
        total_chars = len([c for c in text if not c.isspace()])
        
        if total_chars == 0:
            return False
        
        # ถ้ามากกว่า 50% เป็น Lao characters
        return (lao_count / total_chars) > 0.5
    
    def validate_lao_text(self, text: str) -> Dict:
        """
        ตรวจสอบความถูกต้องของข้อความภาษาลาว
        
        Args:
            text: ข้อความที่ต้องการตรวจสอบ
            
        Returns:
            Dictionary ของผลการตรวจสอบ
        """
        result = {
            'valid': True,
            'is_lao': self.is_lao_text(text),
            'char_count': len(text),
            'lao_char_count': 0,
            'consonant_count': 0,
            'vowel_count': 0,
            'tone_mark_count': 0,
            'issues': []
        }
        
        # นับ characters แต่ละประเภท
        for char in text:
            if char in self.LAO_CHARS:
                result['lao_char_count'] += 1
                
                if char in self.LAO_CONSONANTS:
                    result['consonant_count'] += 1
                elif char in self.LAO_VOWELS:
                    result['vowel_count'] += 1
                elif char in self.LAO_TONE_MARKS:
                    result['tone_mark_count'] += 1
        
        # ตรวจสอบปัญหา
        if not result['is_lao']:
            result['valid'] = False
            result['issues'].append('Text is not primarily Lao')
        
        if result['consonant_count'] == 0:
            result['valid'] = False
            result['issues'].append('No Lao consonants found')
        
        return result
    
    def normalize_lao_text(self, text: str) -> str:
        """
        Normalize ข้อความภาษาลาว
        
        Args:
            text: ข้อความที่ต้องการ normalize
            
        Returns:
            ข้อความที่ normalize แล้ว
        """
        # ลบ whitespace ที่ไม่จำเป็น
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        # ลบ characters ที่ไม่ใช่ Lao และไม่ใช่ whitespace
        # (เก็บเฉพาะ Lao chars และ space)
        normalized = ''.join(
            char for char in text 
            if char in self.LAO_CHARS or char.isspace()
        )
        
        return normalized
    
    def get_character_info(self, char: str) -> Dict:
        """
        ดึงข้อมูลของ character
        
        Args:
            char: ตัวอักษร
            
        Returns:
            Dictionary ของข้อมูล character
        """
        info = {
            'char': char,
            'unicode': f'U+{ord(char):04X}',
            'type': 'unknown',
            'is_lao': char in self.LAO_CHARS
        }
        
        if char in self.LAO_CONSONANTS:
            info['type'] = 'consonant'
        elif char in self.LAO_VOWELS:
            info['type'] = 'vowel'
        elif char in self.LAO_TONE_MARKS:
            info['type'] = 'tone_mark'
        elif char in self.LAO_NUMBERS:
            info['type'] = 'number'
        elif char in self.LAO_SPECIAL:
            info['type'] = 'special'
        
        return info
    
    def get_similar_characters(self, char: str) -> List[str]:
        """
        ดึงตัวอักษรที่คล้ายกัน
        
        Args:
            char: ตัวอักษร
            
        Returns:
            List ของตัวอักษรที่คล้ายกัน
        """
        return self.SIMILAR_CHARS.get(char, [])
    
    def create_lao_prompt(self, task: str = "ocr") -> str:
        """
        สร้าง prompt สำหรับภาษาลาว
        
        Args:
            task: ประเภทของ task (ocr, translation, etc.)
            
        Returns:
            Prompt string
        """
        if task == "ocr":
            return """
You are an expert OCR system specialized in Lao language (ພາສາລາວ).

Task: Extract text from the image with 100% accuracy.

Important guidelines for Lao text:
1. Recognize all Lao characters correctly:
   - Consonants: ກ ຂ ຄ ງ ຈ ສ ຊ ຍ ດ ຕ ຖ ທ ນ ບ ປ ຜ ຝ ພ ຟ ມ ຢ ຣ ລ ວ ຫ ອ ຮ
   - Vowels: ະ ັ າ ຳ ິ ີ ຶ ື ຸ ູ ົ ຼ ຽ
   - Tone marks: ່ ້ ໊ ໋

2. Pay special attention to similar characters:
   - ສ vs ຊ (different characters!)
   - ດ vs ຕ (different characters!)
   - ບ vs ປ (different characters!)

3. Preserve all tone marks (່ ້ ໊ ໋)

4. Maintain proper word spacing

5. Output only the extracted Lao text, nothing else.

Image:
"""
        else:
            return "Extract text from this image in Lao language."
    
    def calculate_cer(self, reference: str, hypothesis: str) -> float:
        """
        คำนวณ Character Error Rate (CER) สำหรับภาษาลาว
        
        Args:
            reference: ข้อความที่ถูกต้อง
            hypothesis: ข้อความที่ predict
            
        Returns:
            CER (0-100)
        """
        # Normalize ทั้งสอง
        ref = self.normalize_lao_text(reference)
        hyp = self.normalize_lao_text(hypothesis)
        
        # คำนวณ Levenshtein distance
        distance = self._levenshtein_distance(ref, hyp)
        
        # CER = distance / length of reference
        if len(ref) == 0:
            return 0.0 if len(hyp) == 0 else 100.0
        
        cer = (distance / len(ref)) * 100
        return round(cer, 2)
    
    def _levenshtein_distance(self, s1: str, s2: str) -> int:
        """คำนวณ Levenshtein distance"""
        if len(s1) < len(s2):
            return self._levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                # Cost of insertions, deletions, or substitutions
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]
    
    def analyze_errors(self, reference: str, hypothesis: str) -> Dict:
        """
        วิเคราะห์ errors ระหว่าง reference และ hypothesis
        
        Args:
            reference: ข้อความที่ถูกต้อง
            hypothesis: ข้อความที่ predict
            
        Returns:
            Dictionary ของ error analysis
        """
        ref = self.normalize_lao_text(reference)
        hyp = self.normalize_lao_text(hypothesis)
        
        analysis = {
            'cer': self.calculate_cer(reference, hypothesis),
            'reference_length': len(ref),
            'hypothesis_length': len(hyp),
            'errors': [],
            'error_types': {
                'substitution': 0,
                'deletion': 0,
                'insertion': 0
            }
        }
        
        # Simple character-by-character comparison
        max_len = max(len(ref), len(hyp))
        for i in range(max_len):
            ref_char = ref[i] if i < len(ref) else ''
            hyp_char = hyp[i] if i < len(hyp) else ''
            
            if ref_char != hyp_char:
                if ref_char and hyp_char:
                    # Substitution
                    analysis['errors'].append({
                        'type': 'substitution',
                        'position': i,
                        'expected': ref_char,
                        'got': hyp_char
                    })
                    analysis['error_types']['substitution'] += 1
                elif ref_char:
                    # Deletion
                    analysis['errors'].append({
                        'type': 'deletion',
                        'position': i,
                        'expected': ref_char,
                        'got': ''
                    })
                    analysis['error_types']['deletion'] += 1
                else:
                    # Insertion
                    analysis['errors'].append({
                        'type': 'insertion',
                        'position': i,
                        'expected': '',
                        'got': hyp_char
                    })
                    analysis['error_types']['insertion'] += 1
        
        return analysis


# Singleton instance
lao_support = LaoLanguageSupport()


if __name__ == "__main__":
    # ทดสอบ Lao support
    print("Testing Lao Language Support...")
    print()
    
    # Test 1: ตรวจสอบข้อความ
    text = "ສະບາຍດີ ພີ່ນ້ອງ"
    print(f"Text: {text}")
    print(f"Is Lao: {lao_support.is_lao_text(text)}")
    
    validation = lao_support.validate_lao_text(text)
    print(f"Validation: {validation}")
    print()
    
    # Test 2: Normalize
    messy_text = "  ສະບາຍດີ   ພີ່ນ້ອງ  "
    normalized = lao_support.normalize_lao_text(messy_text)
    print(f"Original: '{messy_text}'")
    print(f"Normalized: '{normalized}'")
    print()
    
    # Test 3: CER calculation
    reference = "ສະບາຍດີ"
    hypothesis = "ສະບາດີ"  # ผิด 1 ตัว
    cer = lao_support.calculate_cer(reference, hypothesis)
    print(f"Reference: {reference}")
    print(f"Hypothesis: {hypothesis}")
    print(f"CER: {cer}%")
    print()
    
    # Test 4: Error analysis
    analysis = lao_support.analyze_errors(reference, hypothesis)
    print(f"Error analysis: {analysis}")
    print()
    
    # Test 5: Prompt generation
    prompt = lao_support.create_lao_prompt("ocr")
    print(f"Lao OCR Prompt:")
    print(prompt)
    
    print("\nLao Language Support test completed!")
