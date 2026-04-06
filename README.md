# 📘 EduLex – Dyslexia-Aware Learning Assistant

EduLex is an AI-powered educational tool that helps dyslexic learners by automatically simplifying difficult words in text. It uses a fine-tuned BERT model to classify word difficulty and provides intelligent word simplification through synonyms and syllable breaking.

## ✨ Features

- **Word Difficulty Classification**: Uses BERT to classify words into three categories:
  - `EASY`: Common, simple words
  - `DIFF_PHONOLOGICAL`: Phonetically complex words → simplified using smart synonyms
  - `DIFF_LONG_WORD`: Long/unfamiliar words → broken into syllables

- **Smart Synonym Replacement**: Finds shorter, simpler synonyms based on:
  - Syllable count (fewer is better)
  - Word length (shorter is easier)
  - Frequency/commonality

- **Syllable Breaking**: Hyphenates difficult words for better pronunciation

- **🎨 AI Image Generation** (NEW!): Generates educational illustrations for difficult words
  - Intelligent prompt engineering based on word type
  - Supports Stable Diffusion SDXL
  - GPU acceleration with CPU fallback
  - Automatic model caching for performance
  - Safe error handling

- **Interactive Streamlit UI**: Paste any text and get instant word-by-word analysis with visual aids

## 🏗️ Architecture

### Core Components

| File | Purpose |
|------|---------|
| `app.py` | Streamlit UI with word analysis and image display |
| `edulex_pipeline.py` | Analysis pipeline with word-by-word breakdown |
| `inference.py` | Standalone prediction script |
| `simplification.py` | NLP utilities for word simplification |
| `image_generator.py` | 🎨 AI image generation module (NEW!) |
| `Bert_training/train_bert.py` | Model training script |

### Word Simplification Logic

1. **EASY words**: Returned unchanged
2. **DIFF_PHONOLOGICAL words**: 
   - Find shortest, simplest synonym using WordNet
   - Fall back to syllable breaking if no synonym found
3. **DIFF_LONG_WORD words**: 
   - Break into syllables for easier pronunciation

### 🎨 Image Generation Pipeline (NEW!)

For each difficult word:
1. **Intelligent Prompt Engineering**
   - Analyzes word type and length
   - Selects appropriate template (science, abstract, phonological, etc.)
   - Generates context-specific prompts
   
2. **Image Generation**
   - Uses Stable Diffusion SDXL
   - GPU accelerated (with CPU fallback)
   - Generates 512x512 educational illustrations
   - Limits to 3 images per analysis for performance
   
3. **Display & Caching**
   - Caches model using `@st.cache_resource`
   - Shows loading spinners during generation
   - Displays images alongside word analysis

## 📁 Project Structure

```
EduLex/
├── app.py                  # 🎯 Main Streamlit UI
├── edulex_pipeline.py      # Pipeline script with analysis
├── inference.py            # Standalone inference script
├── simplification.py       # Word simplification utilities
├── requirements.txt        # Dependencies
├── README.md              # This file
│
├── Bert_training/
│   └── train_bert.py      # Model training script
│
├── Dataset/
│   ├── train.csv          # Training data
│   ├── val.csv            # Validation data
│   └── test.csv           # Test data
│
├── bert_results/          # Trained model checkpoints
│   └── checkpoint-2112/   # Final trained model
│
└── edulex_env/            # Python virtual environment
```

## 🚀 Quick Start

### 1. Setup

Clone and navigate to the project:
```bash
cd d:\Projects\EduLex
```

### 2. Install Dependencies

```bash
edulex_env\Scripts\pip install -r requirements.txt
```

### 3. Run the App

**Streamlit Web UI** (recommended):
```bash
edulex_env\Scripts\streamlit run app.py
```

**Command-line inference**:
```bash
edulex_env\Scripts\python inference.py
```

**Pipeline analysis**:
```bash
edulex_env\Scripts\python edulex_pipeline.py
```

## 📊 Model Architecture

The BERT model is fine-tuned for 3-class classification:

- **Input**: Text with target word in context ("Students learn the word {word}.")
- **Output**: Word difficulty label (EASY / DIFF_PHONOLOGICAL / DIFF_LONG_WORD)
- **Training**:
  - Batch size: 16
  - Learning rate: 2e-5
  - Epochs: 3
  - Max sequence length: 32 tokens

## 🎨 Usage Example

**Input text:**
```
Photosynthesis occurs in plants.
```

**Output analysis:**
```
Photosynthesis → DIFF_LONG_WORD → pho-to-syn-the-sis
occurs → EASY → occurs
in → EASY → in
plants → EASY → plants
```

**Simplified output:**
```
Pho-to-syn-the-sis happens in plants.
```

## � Streamlit UI Features

### Main Application (`app.py`)

**Sidebar Settings:**
- 🎨 **Generate Images**: Toggle AI image generation on/off
- **Maximum images**: Slider (1-5, default: 3) to limit generation per analysis
- **Image guidance**: Slider (1-20, default: 7.5) to control prompt adherence

**Analysis Output:**
- Real-time word-by-word analysis with color-coded difficulty
- Generated educational images displayed alongside analyses
- Loading spinners showing generation progress
- Statistics dashboard with word counts by difficulty

### Image Generation Panel

When enabled, the app generates contextual educational images for:
- 🔴 **DIFF_LONG_WORD**: Priority generation
- 🟡 **DIFF_PHONOLOGICAL**: Secondary generation
- 🟢 **EASY words**: Skipped (no images)

**Display Format:**
```
[Original Word] [Difficulty] [Simplified] [Educational Image]
```

---

## 🎨 Image Generation Feature

EduLex now includes AI-powered educational image generation! 

**For detailed information about the image generation system, see [IMAGE_GENERATION.md](IMAGE_GENERATION.md)**

Key highlights:
- ✅ Intelligent prompt engineering based on word type
- ✅ GPU accelerated with CPU fallback
- ✅ Model caching for performance
- ✅ 3 images max per request (configurable)
- ✅ Educational focus (no photorealism)
- ✅ Graceful error handling

### Quick Configuration

**Enable/Disable in app.py:**
```python
# Sidebar toggle automatically enables/disables
generate_images = st.checkbox("🎨 Generate Images", value=IMAGES_ENABLED)
```

**Adjust quality in image_generator.py:**
```python
NUM_INFERENCE_STEPS = 30  # Higher = better quality (slower)
IMAGE_SIZE = 512  # Resolution (256 or 512)
guidance_scale = 7.5  # Prompt adherence (1-20)
```

For comprehensive configuration and troubleshooting, refer to [IMAGE_GENERATION.md](IMAGE_GENERATION.md).

---

## 📦 Dependencies

**Language Model & Classification:**
- `streamlit` – Web UI framework
- `torch` – PyTorch neural network library
- `transformers` – Hugging Face BERT models
- `scikit-learn` – Metrics and utilities

**Text Simplification:**
- `nltk` – Natural language toolkit (WordNet)
- `wordfreq` – Word frequency data
- `pyphen` – Syllable hyphenation
- `syllapy` – Syllable counting

**Image Generation** 🎨 (NEW!):
- `diffusers` – Stable Diffusion SDXL models
- `Pillow` – Image processing and labeling
- `safetensors` – Model format
- `accelerate` – Distributed inference

**Data Processing:**
- `pandas` – Data processing
- `datasets` – Dataset utilities

## 🛠️ File Descriptions

| File | Purpose |
|------|---------|
| `app.py` | Streamlit UI for interactive text simplification |
| `edulex_pipeline.py` | Analysis pipeline with word-by-word breakdown |
| `inference.py` | Standalone prediction script |
| `simplification.py` | Core NLP utilities for word simplification |
| `Bert_training/train_bert.py` | Model training script |

## ⚙️ Configuration

To change model behavior, edit:
- Model path: `app.py` line ~10
- Max sequence length: `simplification.py` or tokenizer calls
- Device (GPU/CPU): Automatically detected; set `device` manually if needed

## 🐛 Troubleshooting

**Model not found error:**
```
OSError: Error no file named model.safetensors or pytorch_model.bin
```
→ Ensure `bert_results/checkpoint-2112/` exists with trained model

**NLTK corpus error:**
→ The app auto-downloads required NLTK data on first run

**GPU memory error (BERT or general):**
→ Set `device = torch.device("cpu")` in scripts to use CPU

**Image generation not available:**
→ Install missing dependencies: `pip install diffusers pillow safetensors accelerate`

**CUDA out of memory during image generation:**
→ Reduce settings in `image_generator.py`:
```python
NUM_INFERENCE_STEPS = 20  # Instead of 30
IMAGE_SIZE = 256  # Instead of 512
```

**Images generating too slowly:**
→ Ensure GPU is being used (check console output for "Using device: cuda")
→ On CPU: Image generation takes 30-60 seconds per image (normal)

**Images look low quality:**
→ Increase guidance scale via Streamlit sidebar (7.5 → 12.0 for stricter prompts)
→ Increase NUM_INFERENCE_STEPS in `image_generator.py` (30 → 50)

For more image generation troubleshooting, see [IMAGE_GENERATION.md](IMAGE_GENERATION.md#troubleshooting).

## 📝 License

EduLex is designed for educational purposes to support dyslexic learners.

## 👥 Contributors

Developed as an AI-driven educational assistant project.

---

**For questions or issues**, check the troubleshooting section or review the error logs.

