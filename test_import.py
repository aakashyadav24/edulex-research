#!/usr/bin/env python
"""Test script to verify simplification module import works"""

try:
    from simplification import simplify_word
    print("✓ SUCCESS: simplification module imported successfully!")
    print(f"✓ simplify_word function available: {callable(simplify_word)}")
except ModuleNotFoundError as e:
    print(f"✗ ERROR: {e}")
    exit(1)
except Exception as e:
    print(f"✗ UNEXPECTED ERROR: {e}")
    exit(1)
