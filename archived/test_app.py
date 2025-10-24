"""
Quick test to verify app can be imported
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

print("Testing imports...")

try:
    from src.utils import check_system_requirements
    print("✓ src.utils imported")
except Exception as e:
    print(f"✗ src.utils failed: {e}")
    sys.exit(1)

try:
    from src.dataset_manager import DatasetManager
    print("✓ src.dataset_manager imported")
except Exception as e:
    print(f"✗ src.dataset_manager failed: {e}")
    sys.exit(1)

try:
    import gradio as gr
    print("✓ gradio imported")
except Exception as e:
    print(f"✗ gradio not installed: {e}")
    print("  Run: pip install gradio")
    sys.exit(1)

print("\n" + "="*60)
print("✓ All core modules can be imported!")
print("="*60)
print("\nYou can now run: python app.py")
