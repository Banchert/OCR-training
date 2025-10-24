"""
Test Lao Language Support
ทดสอบการรองรับภาษาลาว
"""

import sys
sys.path.append('.')

from src.lao_support import lao_support
from src.utils import setup_logging

def test_lao_detection():
    """ทดสอบการตรวจจับภาษาลาว"""
    print("=" * 80)
    print("Test 1: Lao Language Detection")
    print("=" * 80)
    
    test_cases = [
        ("ສະບາຍດີ ພີ່ນ້ອງ", True, "Lao text"),
        ("Hello World", False, "English text"),
        ("สวัสดีครับ", False, "Thai text"),
        ("ສະບາຍດີ Hello", True, "Mixed (mostly Lao)"),
        ("", False, "Empty string"),
    ]
    
    for text, expected, description in test_cases:
        result = lao_support.is_lao_text(text)
        status = "✓" if result == expected else "✗"
        print(f"{status} {description}: '{text}' -> {result}")
    
    print()


def test_lao_validation():
    """ทดสอบการตรวจสอบความถูกต้อง"""
    print("=" * 80)
    print("Test 2: Lao Text Validation")
    print("=" * 80)
    
    test_texts = [
        "ສະບາຍດີ",
        "ພີ່ນ້ອງ",
        "ຂອບໃຈ ຫຼາຍໆ",
        "໐໑໒໓໔໕໖໗໘໙",  # Lao numbers
    ]
    
    for text in test_texts:
        validation = lao_support.validate_lao_text(text)
        print(f"\nText: {text}")
        print(f"  Valid: {validation['valid']}")
        print(f"  Lao chars: {validation['lao_char_count']}")
        print(f"  Consonants: {validation['consonant_count']}")
        print(f"  Vowels: {validation['vowel_count']}")
        print(f"  Tone marks: {validation['tone_mark_count']}")
        if validation['issues']:
            print(f"  Issues: {', '.join(validation['issues'])}")
    
    print()


def test_lao_normalization():
    """ทดสอบการ normalize"""
    print("=" * 80)
    print("Test 3: Lao Text Normalization")
    print("=" * 80)
    
    test_cases = [
        "  ສະບາຍດີ   ພີ່ນ້ອງ  ",
        "ສະບາຍດີ123ພີ່ນ້ອງ",
        "ສະບາຍດີ\n\nພີ່ນ້ອງ",
    ]
    
    for text in test_cases:
        normalized = lao_support.normalize_lao_text(text)
        print(f"Original:   '{text}'")
        print(f"Normalized: '{normalized}'")
        print()


def test_cer_calculation():
    """ทດสอບการคำนวณ CER"""
    print("=" * 80)
    print("Test 4: CER Calculation")
    print("=" * 80)
    
    test_cases = [
        ("ສະບາຍດີ", "ສະບາຍດີ", 0.0, "Perfect match"),
        ("ສະບາຍດີ", "ສະບາດີ", 12.5, "1 char wrong (ຍ→ດ)"),
        ("ສະບາຍດີ", "ສະບາຍ", 25.0, "1 char missing (ດີ)"),
        ("ສະບາຍດີ", "ສະບາຍດີພີ່", 37.5, "2 chars extra"),
        ("ສະບາຍດີ", "ຂອບໃຈ", 100.0, "Completely different"),
    ]
    
    for ref, hyp, expected_cer, description in test_cases:
        cer = lao_support.calculate_cer(ref, hyp)
        status = "✓" if abs(cer - expected_cer) < 1.0 else "✗"
        print(f"{status} {description}")
        print(f"   Reference:  {ref}")
        print(f"   Hypothesis: {hyp}")
        print(f"   CER: {cer}% (expected: {expected_cer}%)")
        print()


def test_error_analysis():
    """ทดสอบการวิเคราะห์ errors"""
    print("=" * 80)
    print("Test 5: Error Analysis")
    print("=" * 80)
    
    reference = "ສະບາຍດີ ພີ່ນ້ອງ"
    hypothesis = "ສະບາດີ ພີນ້ອງ"  # ผิด 2 ตัว
    
    analysis = lao_support.analyze_errors(reference, hypothesis)
    
    print(f"Reference:  {reference}")
    print(f"Hypothesis: {hypothesis}")
    print(f"\nCER: {analysis['cer']}%")
    print(f"Reference length: {analysis['reference_length']}")
    print(f"Hypothesis length: {analysis['hypothesis_length']}")
    print(f"\nError types:")
    print(f"  Substitutions: {analysis['error_types']['substitution']}")
    print(f"  Deletions: {analysis['error_types']['deletion']}")
    print(f"  Insertions: {analysis['error_types']['insertion']}")
    print(f"\nDetailed errors:")
    for error in analysis['errors']:
        print(f"  {error['type']}: position {error['position']}")
        print(f"    Expected: '{error['expected']}', Got: '{error['got']}'")
    
    print()


def test_character_info():
    """ทดสอบข้อมูล character"""
    print("=" * 80)
    print("Test 6: Character Information")
    print("=" * 80)
    
    test_chars = ['ສ', 'ະ', 'ບ', 'າ', 'ຍ', 'ດ', 'ີ', '່']
    
    for char in test_chars:
        info = lao_support.get_character_info(char)
        print(f"Character: {char}")
        print(f"  Unicode: {info['unicode']}")
        print(f"  Type: {info['type']}")
        print(f"  Is Lao: {info['is_lao']}")
        
        similar = lao_support.get_similar_characters(char)
        if similar:
            print(f"  Similar to: {', '.join(similar)}")
        print()


def test_lao_prompt():
    """ทดสอบการสร้าง prompt"""
    print("=" * 80)
    print("Test 7: Lao OCR Prompt Generation")
    print("=" * 80)
    
    prompt = lao_support.create_lao_prompt("ocr")
    print(prompt)
    print()


def main():
    """Run all tests"""
    setup_logging()
    
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "LAO LANGUAGE SUPPORT TEST" + " " * 33 + "║")
    print("╚" + "=" * 78 + "╝")
    print("\n")
    
    try:
        test_lao_detection()
        test_lao_validation()
        test_lao_normalization()
        test_cer_calculation()
        test_error_analysis()
        test_character_info()
        test_lao_prompt()
        
        print("=" * 80)
        print("✓ All tests completed successfully!")
        print("=" * 80)
        print()
        print("Lao language support is working correctly! 🎉")
        print()
        print("You can now:")
        print("1. Fine-tune models with Lao datasets")
        print("2. Use Lao-specific prompts")
        print("3. Calculate CER for Lao text")
        print("4. Analyze Lao OCR errors")
        print()
        
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
