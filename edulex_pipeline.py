import torch
from transformers import BertTokenizer, BertForSequenceClassification
from simplification import simplify_word
import os

# Determine device and model path
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "bert_results", "checkpoint-2112"))

if not os.path.exists(model_path):
    raise FileNotFoundError(f"Model path not found: {model_path}")

tokenizer = BertTokenizer.from_pretrained("bert-base-uncased")
model = BertForSequenceClassification.from_pretrained(model_path)
model = model.to(device)
model.eval()

label_map = {
    0: "EASY",
    1: "DIFF_PHONOLOGICAL",
    2: "DIFF_LONG_WORD"
}

def predict_label(word):
    text = f"Students learn the word {word}."
    inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=32)
    inputs = {k: v.to(device) for k, v in inputs.items()}
    with torch.no_grad():
        outputs = model(**inputs)
    pred = torch.argmax(outputs.logits, dim=1).item()
    return label_map[pred]

def simplify_sentence(sentence):
    words = sentence.split()
    simplified = []

    print("\nWORD ANALYSIS:")
    for w in words:
        label = predict_label(w)
        new_word = simplify_word(w, label, context=sentence)
        print(f"{w:15} → {label:18} → {new_word}")
        simplified.append(new_word)

    return " ".join(simplified)


# TEST
sentence = "Photosynthesis occurs in plants"
print("\nORIGINAL:", sentence)
print("SIMPLIFIED:", simplify_sentence(sentence))
