#!/usr/bin/env python
"""
Quick file structure verification.
No imports - just verify critical files exist.
"""

from pathlib import Path

print("=" * 60)
print("EduLex File Structure Verification")
print("=" * 60)

root = Path(__file__).parent
checks = [
    ("BERT Model", root / "bert_results" / "checkpoint-2112" / "model.safetensors"),
    ("BERT Config", root / "bert_results" / "checkpoint-2112" / "config.json"),
    ("App Script", root / "app.py"),
    ("Image Generator", root / "image_generator.py"),
    ("Simplification", root / "simplification.py"),
    ("Pipeline Script", root / "edulex_pipeline.py"),
    ("Inference Script", root / "inference.py"),
    ("Training Data", root / "Dataset" / "train.csv"),
    ("Val Data", root / "Dataset" / "val.csv"),
    ("Test Data", root / "Dataset" / "test.csv"),
]

all_good = True
for name, path in checks:
    exists = path.exists()
    symbol = "✅" if exists else "❌"
    print(f"{symbol} {name:<20} {path.name}")
    if not exists:
        all_good = False

print("\n" + "=" * 60)
if all_good:
    print("✅ All critical files present!")
    print("\nTo start EduLex:")
    print("  1. Activate venv: .\\edulex_env\\Scripts\\activate")
    print("  2. Run: streamlit run app.py")
    print("\nNotes:")
    print("  - BERT model will load on startup (~2-3 min first time)")
    print("  - Image pipeline loads only when enabled in sidebar (~5-10 min first time)")
    print("=" * 60)
else:
    print("❌ Some files are missing!")
    print("=" * 60)
