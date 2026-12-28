# Archivo: test_imports.py
import sys
print("Python path:", sys.path)
print("\nTrying imports...")

try:
    from clases.MathProcessor import MathProcessor
    print("✓ MathProcessor OK")
except Exception as e:
    print(f"✗ MathProcessor: {e}")

try:
    from clases.UltraAdvancedAniaChatbot import UltraAdvancedAniaChatbot
    print("✓ UltraAdvancedAniaChatbot OK")
except Exception as e:
    print(f"✗ UltraAdvancedAniaChatbot: {e}")

print("\nDirectory contents:")
import os
for item in os.listdir('.'):
    print(f"  {item}")