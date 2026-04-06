#!/usr/bin/env python
"""
Quick test to verify all components load correctly.
Run this BEFORE starting the Streamlit app.
"""

import sys
import torch
from pathlib import Path

print("=" * 60)
print("EduLex Component Test")
print("=" * 60)

# Test 1: BERT Model
print("\n[1/4] Testing BERT Model loading...")
try:
    from transformers import BertTokenizer, BertForSequenceClassification
    
    model_path = Path(__file__).parent / "bert_results" / "checkpoint-2112"
    if not model_path.exists():
        print(f"❌ Model path not found: {model_path}")
        sys.exit(1)
    
    print(f"  Loading from: {model_path}")
    tokenizer = BertTokenizer.from_pretrained("bert-base-uncased")
    model = BertForSequenceClassification.from_pretrained(str(model_path))
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)
    model.eval()
    
    # Test prediction
    test_word = "photosynthesis"
    text = f"Students learn the word {test_word}."
    inputs = tokenizer(text, return_tensors="pt", max_length=32, truncation=True, padding=True)
    inputs = {k: v.to(device) for k, v in inputs.items()}
    
    with torch.no_grad():
        outputs = model(**inputs)
    
    label_map = {0: "EASY", 1: "DIFF_PHONOLOGICAL", 2: "DIFF_LONG_WORD"}
    pred = label_map[torch.argmax(outputs.logits, dim=1).item()]
    
    print(f"  ✅ BERT loaded successfully (test: '{test_word}' -> {pred})")
    
except Exception as e:
    print(f"  ❌ BERT loading failed: {e}")
    sys.exit(1)

# Test 2: Word Simplification
print("\n[2/4] Testing Word Simplification...")
try:
    from simplification import simplify_word
    
    test_word = "photosynthesis"
    test_label = "DIFF_LONG_WORD"
    simplified = simplify_word(test_word, test_label)
    
    print(f"  '{test_word}' ({test_label}) -> '{simplified}'")
    print(f"  ✅ Simplification working")
    
except Exception as e:
    print(f"  ❌ Simplification failed: {e}")
    sys.exit(1)

# Test 3: Image Generator (check if available, but don't load pipeline yet)
print("\n[3/4] Testing Image Generator availability...")
try:
    from image_generator import detect_word_category, generate_prompt
    
    test_word = "photosynthesis"
    category = detect_word_category(test_word)
    prompt, neg_prompt = generate_prompt(test_word, category)
    
    print(f"  Word: '{test_word}'")
    print(f"  Category: {category}")
    print(f"  Prompt: {prompt[:60]}...")
    print(f"  ✅ Image generator utilities working (pipeline not loaded yet)")
    
except Exception as e:
    print(f"  ⚠️  Image generator not available: {e}")
    print(f"     Install diffusers to enable: pip install diffusers")

# Test 4: Summary
print("\n[4/4] System Check Summary")
print(f"  Device: {device}")
print(f"  CUDA Available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"  GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")

print("\n" + "=" * 60)
print("✅ All essential components ready!")
print("=" * 60)
print("\nTo start the app:")
print("  streamlit run app.py")
print("\nNote: Image generation pipeline will load on first checkbox enable.")
print("=" * 60 + "\n")
