import torch
from transformers import BertTokenizer, BertForSequenceClassification
import os

# Determine device
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Using device: {device}")

model_path = "D:\\Projects\\EduLex\\bert_results\\checkpoint-2112"  # Use final checkpoint

# Check if model path exists
if not os.path.exists(model_path):
    raise FileNotFoundError(f"Model path does not exist: {model_path}")

tokenizer = BertTokenizer.from_pretrained("bert-base-uncased")
model = BertForSequenceClassification.from_pretrained(model_path)
model = model.to(device)
model.eval()

label_map = {
    0: "EASY",
    1: "DIFF_PHONOLOGICAL",
    2: "DIFF_LONG_WORD"
}

def predict_word(word):
    text = f"Students learn the word {word}."
    inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=32)
    inputs = {k: v.to(device) for k, v in inputs.items()}
    with torch.no_grad():
        outputs = model(**inputs)
    prediction = torch.argmax(outputs.logits, dim=1).item()
    return label_map[prediction]

sentence = "Photosynthesis occurs in plants"
words = sentence.split()

for w in words:
    print(w, "→", predict_word(w))
