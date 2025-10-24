"""
Suppress warnings for cleaner output
"""

import warnings
import os

# Suppress FutureWarning about pynvml
warnings.filterwarnings("ignore", category=FutureWarning, module="torch.cuda")

# Set environment variable to suppress torch warnings
os.environ['PYTHONWARNINGS'] = 'ignore::FutureWarning'

# Suppress other common warnings
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)

print("✅ Warnings suppressed for cleaner output")
