# EduLex: A Dyslexia-Aware Multimodal Learning Assistant

> **Using Generative AI and Cognitive Simplification to support learners with dyslexia**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red)](https://streamlit.io)
[![HuggingFace](https://img.shields.io/badge/Model-BERT-yellow)](https://huggingface.co/bert-base-uncased)
[![Stable Diffusion](https://img.shields.io/badge/Image-SDXL%20Turbo-purple)](https://huggingface.co/stabilityai/sdxl-turbo)
[![License](https://img.shields.io/badge/License-MIT-green)](#license)

---

## 📖 Overview

**EduLex** is an AI-powered multimodal learning assistant designed specifically for learners with dyslexia. Dyslexia affects approximately **10–15% of the world's population**, causing difficulties in phonological processing, rapid visual information processing, and word recognition.

Unlike existing solutions that rely on generic text-to-speech (TTS) systems — which treat all words as equally complex — EduLex uses a **fine-tuned BERT model** to detect phonologically irregular and structurally complex words, and generates rich multimodal educational content including simplified text, instant AI images, and dynamic educational videos, all tailored to the individual learner's needs.

> *Research by: Aakash Yadav, Akash Kukreti, Bhawani Singh, Sandeep Kumar, Shivansh Gupta, Dr. Neelu Jyoti Ahuja*
> *Department of Computer Science, University of Petroleum & Energy Studies (UPES), Dehradun, India*

---

## ✨ Features

- **🧠 Dyslexia-Aware Word Classification** — Fine-tuned BERT classifies every token into `EASY`, `DIFF_PHONOLOGICAL`, or `DIFF_LONG_WORD` based on phonological and structural complexity — not just word frequency
- **📝 Smart Text Simplification** — Synonym replacement via WordNet + syllable hyphenation for terms that can't be substituted (e.g., `pho-to-syn-the-sis`)
- **🎨 Instant AI Image Generation** — SDXL Turbo generates a 512×512 educational illustration in ~1.8 seconds per difficult word
- **🎬 Dynamic Video Synthesis** — Stable Video Diffusion (SVD) animates the anchor image in the background for deeper conceptual engagement
- **🔊 Neural Text-to-Speech** — Sentence-level Edge-TTS narration with adjustable speech rate and progressive token highlighting
- **👁️ Line Focus Mode** — Hides surrounding lines to reduce visual crowding
- **🔤 OpenDyslexic Font** — Weighted letter bottoms prevent common letter-flipping errors (b/d, p/q)
- **⚡ Adaptive VRAM Routing** — Automatically selects SVD or SVD-XT based on available GPU memory

---

## 🏗️ System Architecture

EduLex operates as a **parallel processing pipeline** — fast synchronous modules deliver immediate feedback while heavy generative tasks run asynchronously in the background.

```
User Input Text
      │
      ▼
┌─────────────────────────────────┐
│   Module A: BERT Difficulty     │  ← Token classification
│   Detection (inference.py)      │     θ = 0.75 threshold
│   EASY / DIFF_PHONOLOGICAL /    │
│   DIFF_LONG_WORD                │
└─────────────┬───────────────────┘
              │
      ┌───────▼────────────────┐
      │  Module B: Text        │  ← simplification.py
      │  Simplification        │     WordNet synonyms
      │                        │     + syllable splitting
      └───────┬────────────────┘
              │
    ┌─────────┴────────────────────┐
    │                              │
    ▼  (Synchronous, ~1.8s)        ▼  (Asynchronous, 8–14s)
┌──────────────────┐     ┌──────────────────────┐
│  Module C        │     │  Module C             │
│  Tier 1:         │     │  Tier 2:              │
│  SDXL Turbo      │     │  Stable Video         │
│  (image_         │     │  Diffusion            │
│  generator.py)   │     │  SVD / SVD-XT         │
└────────┬─────────┘     └──────────┬────────────┘
         │                          │
         └─────────┬────────────────┘
                   ▼
       ┌───────────────────────────┐
       │  Module D: Cognitive      │  ← app.py (Streamlit)
       │  Support Interface        │     Line Focus, OpenDyslexic
       │                           │     Font, Edge-TTS, Progressive
       │                           │     Reveal
       └───────────────────────────┘
```

---

## 📊 Performance Results

### BERT Difficulty Detection

| Model | Precision | Recall | F1-Score |
|-------|-----------|--------|----------|
| TF-IDF Baseline | 0.65 | 0.58 | 0.61 |
| EduLex BERT (Initial, 3 epochs) | 0.81 | 0.81 | 0.80 |
| **EduLex BERT (Optimized)** | **0.84** | **0.85** | **0.84** |

### User Study Results (N=20, ages 10–15)

| Metric | Text-Only | EduLex (AI) |
|--------|-----------|-------------|
| Readability | 3.2 / 5 | 4.5 / 5 |
| Engagement | 2.8 / 5 | **4.8 / 5** |
| Comprehension | 3.0 / 5 | 4.2 / 5 |

### Hardware Resource Benchmarks

| Pipeline Module | Deployment | Peak VRAM | Avg. Latency |
|----------------|------------|-----------|--------------|
| BERT Token Classifier | Synchronous | 1.8 GB | 150 ms |
| Edge-TTS Synthesis | Synchronous | N/A (API) | ~300 ms |
| SDXL Turbo (Static Image) | Tier-1 Instant | 7.2 GB | 1.8 s |
| SVD Base (14-frame video) | Tier-2 Async | 14.5 GB | 8.5 s |
| SVD-XT (25-frame video) | Tier-2 Async | 21.8 GB | 14.2 s |

---

## 🧩 Module Breakdown

### Module A — Dyslexia-Aware Keyword Extraction (`inference.py`)

Standard approaches like TF-IDF flag statistically rare words. EduLex instead flags **phonologically difficult** words — words like *rhythm* or *colonel* that are common but hard to decode. The fine-tuned BERT model assigns each token a difficulty label with a probability score; tokens above **θ = 0.75** are flagged for simplification and visualization.

**Labels:**
- `EASY` — standard readable tokens, returned as-is
- `DIFF_PHONOLOGICAL` — irregular spelling/pronunciation (e.g., silent letters, foreign phonetics)
- `DIFF_LONG_WORD` — structural complexity, 5+ letters

### Module B — Text Simplification (`simplification.py`)

1. **DIFF_PHONOLOGICAL words** → WordNet synonym lookup, selecting the shortest and most common alternative (e.g., *photosynthesis* → *plants making food*)
2. **DIFF_LONG_WORD words** → Syllable hyphenation via `pyphen` when no synonym is viable (e.g., `pho-to-syn-the-sis`)
3. **EASY words** → Returned unchanged

### Module C — Hybrid Multimodal Generation (`image_generator.py`)

Media is generated **only** for tokens tagged `DIFF_LONG_WORD` or `DIFF_PHONOLOGICAL`, conserving GPU resources.

**Tier 1 — Instant Visualization (SDXL Turbo):**
- Adversarial Diffusion Distillation (ADD) allows high-quality generation in just **4 inference steps**
- Guidance scale set to `0.0` for efficient inference
- Semantic category detection (science / concrete / abstract / general) for context-specific prompts
- Model loaded once and cached at module level to avoid re-initialization

**Tier 2 — Dynamic Video Synthesis (SVD / SVD-XT):**
- Anchor image from Tier-1 is passed asynchronously to SVD
- 3D U-Net backbone captures temporal relationships between frames
- Motion bucket value of **127** — balanced animation, not distracting
- Input resized to `1024×576`; output: 14–25 frames @ 7 FPS
- Chunked VAE decoding prevents CUDA OOM errors
- Adaptive VRAM routing:

```
Available VRAM ≥ 20 GB  →  SVD-XT  (25 frames, ~14.2s)
Available VRAM  8–19 GB  →  SVD     (14 frames,  ~8.5s)
```

### Module D — Cognitive Support Interface (`app.py`)

Built on **Streamlit** for rapid deployment and Python-native integration with the NLP and generation stack.

- **Line Focus Mode** — conditional rendering hides all lines outside the current focus line to address visual crowding
- **OpenDyslexic Font** — injected via custom CSS into all rendered text
- **Progressive Reveal + TTS** — sequential token highlighting synchronized with Edge-TTS narration, based on estimated speech duration
- **Sidebar controls** — toggle image generation, set max images (1–5), adjust guidance scale (1–20)

---

## 📁 Project Structure

```
EduLex/
├── app.py                    # Main Streamlit application & UI
├── edulex_pipeline.py        # Core orchestration pipeline
├── inference.py              # BERT token classification & inference
├── simplification.py         # WordNet synonyms + syllable splitting
├── image_generator.py        # SDXL Turbo image generation (Tier-1)
├── final_validation.py       # Model evaluation and validation scripts
├── data_Extraction           # NCERT PDF extraction utilities
├── verify_files.py           # File integrity checks
├── test_components.py        # Component-level unit tests
├── test_import.py            # Dependency/import tests
├── requirements.txt          # Python dependencies
├── README.md                 # This file
│
├── Bert_training/            # ← NOT in repo (training artifacts)
│   └── train_bert.py         # BERT fine-tuning script
│
├── Dataset/                  # ← NOT in repo (large data files)
│   ├── train.csv
│   ├── val.csv
│   └── test.csv
│
├── bert_results/             # ← NOT in repo (model weights)
│   └── checkpoint-2112/      # Final trained model checkpoint
│
├── Documentation/            # Research documentation and reports
└── venv/                     # ← NOT in repo (virtual environment)
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- CUDA-compatible GPU (minimum **8GB VRAM** recommended)
- pip

### 1. Clone the Repository

```bash
git clone https://github.com/aakashyadav24/edulex-research.git
cd edulex-research
```

### 2. Create a Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / Mac
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

NLTK data is downloaded automatically on first run.

### 4. Add Model Weights

Copy your trained BERT checkpoint into:
```
bert_results/checkpoint-2112/
```

If you are training from scratch, run:
```bash
python Bert_training/train_bert.py
```

### 5. Run the App

```bash
# Streamlit Web UI (recommended)
streamlit run app.py

# Command-line inference only
python inference.py

# Pipeline analysis
python edulex_pipeline.py
```

The app will open at `http://localhost:8501`

---

## 🎨 Usage Example

**Input:**
```
Photosynthesis is a process by which plants make their own food.
```

**Token Analysis Output:**

| Word | Label | Simplified |
|------|-------|------------|
| Photosynthesis | `DIFF_LONG_WORD` | `pho-to-syn-the-sis` |
| is | `EASY` | is |
| a | `EASY` | a |
| process | `DIFF_LONG_WORD` | `pro-cess` |
| by | `EASY` | by |
| which | `DIFF_PHONOLOGICAL` | which |
| plants | `DIFF_LONG_WORD` | plants |
| make | `EASY` | make |
| their | `EASY` | their |
| own | `EASY` | own |
| food | `EASY` | food |

**Simplified Output:**
```
Pho-to-syn-the-sis is a pro-cess by which plants make their own food.
```
*+ Educational image and animated video generated for flagged words*

---

## 🧠 Model Training

The BERT model was fine-tuned using HuggingFace Transformers on an annotated NCERT curriculum dataset:

| Parameter | Value |
|-----------|-------|
| Base model | `bert-base-uncased` |
| Task | Token classification (3 classes) |
| Batch size | 16 |
| Learning rate | 2e-5 |
| Epochs | 3 (initial) / extended with early stopping (optimized) |
| Max sequence length | 32 tokens |
| Loss | Class-weighted cross-entropy |
| Optimizer | AdamW + gradient clipping |
| Regularization | Dropout + early stopping on validation loss |
| Hardware | NVIDIA RTX A6000 (48GB VRAM) |

**Optimization steps applied:**
- Learning rate sweep between `2e-5` and `5e-5`
- Class-weighted loss to address `EASY` token majority bias
- All transformer layers unfrozen for full domain adaptation
- Best checkpoint selected per epoch rather than final epoch

---

## 🗃️ Dataset

The training dataset was constructed from **NCERT textbooks (Classes 1–10)** from the Government of India's official education portal.

**Annotation Pipeline:**
1. PDF text extraction and sentence segmentation
2. BERT WordPiece tokenization
3. Rule-based labeling:
   - `DIFF_PHONOLOGICAL` — silent letters, irregular spelling patterns
   - `DIFF_LONG_WORD` — 5+ letters with structural reading difficulty
   - `EASY` — all other tokens
4. Class balancing to prevent majority-class bias
5. Manual validation on random cross-grade samples

> The dataset is not included in this repository due to size. Use the `data_Extraction` utilities to rebuild it from NCERT PDFs.

---

## ⚙️ Configuration

### Image Generation (`image_generator.py`)

```python
NUM_INFERENCE_STEPS = 30    # Higher = better quality, slower (try 20 for speed)
IMAGE_SIZE = 512             # Resolution in pixels: 256 or 512
guidance_scale = 7.5         # Prompt adherence (1–20); also adjustable via sidebar
```

### Streamlit Sidebar Settings

| Setting | Default | Description |
|---------|---------|-------------|
| Generate Images | On | Toggle AI image generation |
| Maximum Images | 3 | Max images per analysis run (1–5) |
| Image Guidance | 7.5 | How strictly prompts are followed (1–20) |

---

## 📦 Dependencies

**Language Model & Classification**
- `torch` — PyTorch neural network backend
- `transformers` — HuggingFace BERT models and tokenizers
- `streamlit` — Web UI framework
- `scikit-learn` — Metrics and evaluation utilities

**Text Simplification**
- `nltk` — WordNet synonym lookup
- `wordfreq` — Word frequency scoring
- `pyphen` — Syllable hyphenation
- `syllapy` — Syllable counting

**Image & Video Generation**
- `diffusers` — SDXL Turbo + Stable Video Diffusion pipelines
- `Pillow` — Image processing
- `safetensors` — Model weight format
- `accelerate` — Optimized distributed inference

**Data Processing**
- `pandas` — Dataset handling
- `datasets` — HuggingFace dataset utilities

---

## 🐛 Troubleshooting

| Error | Fix |
|-------|-----|
| `OSError: no file named model.safetensors` | Ensure `bert_results/checkpoint-2112/` contains trained model weights |
| NLTK corpus not found | Run `python -c "import nltk; nltk.download('wordnet')"` |
| GPU memory error (BERT) | Set `device = torch.device("cpu")` in inference scripts |
| Image generation unavailable | Run `pip install diffusers pillow safetensors accelerate` |
| CUDA OOM during image generation | Set `NUM_INFERENCE_STEPS = 20` and `IMAGE_SIZE = 256` in `image_generator.py` |
| Images generating very slowly | On CPU, 30–60s per image is expected. Verify CUDA via `torch.cuda.is_available()` |
| Low image quality | Increase guidance scale in sidebar (7.5 → 12.0) or raise `NUM_INFERENCE_STEPS` to 50 |

---

## ⚠️ Known Limitations

- Pilot study limited to N=20; larger studies needed for statistical generalization
- BERT may misclassify short phonologically irregular words (e.g., *choir*, *subtle*) as `EASY` due to structural bias from the NCERT corpus
- Sentence-level TTS lacks word-level phonetic alignment
- SDXL Turbo can occasionally produce hallucinated visuals (floating numbers, abstract shapes) — human review is recommended before classroom deployment
- Long-term retention outcomes have not yet been measured

---

## 🔮 Future Work

- IPA transcription integration in BERT's embedding layer for true phonetic modeling
- ControlNet-guided generation for pedagogically accurate visuals
- Automated hallucination filtering pipeline
- Reinforcement learning for adaptive per-learner difficulty tuning
- Eye-tracking integration for dynamic line-of-sight pacing
- Multilingual support for broader educational access
- Lightweight diffusion optimization for edge devices
- Long-term classroom retention studies

---

## 📚 Citation

If you use EduLex in your research, please cite:

```bibtex
@article{yadav2024edulex,
  title   = {EduLex: A Dyslexia-Aware Multimodal Learning Assistant using Generative AI and Cognitive Simplification},
  author  = {Yadav, Aakash and Kukreti, Akash and Singh, Bhawani and Kumar, Sandeep and Gupta, Shivansh and Ahuja, Neelu Jyoti},
  school  = {University of Petroleum and Energy Studies, Dehradun},
  year    = {2024}
}
```

---

## 📄 References

1. Roitsch & Watson, "An overview of dyslexia," *Science Journal of Education*, 2019
2. Rahman, "Some difficulties in verbalizing English words and phrases," *Asian EFL Journal*, 2019
3. Wery & Diliberto, "The effect of a specialized dyslexia font on reading rate and accuracy," *Annals of Dyslexia*, 2017
4. Xu et al., "MSR-VTT: A Large Video Description Dataset," *CVPR*, 2016
5. Krishnan et al., "DyslexiEase: Enhancing Dyslexic Learning Through Deep Learning-Based Multimedia Content Generation," *ICCTA*, 2025
6. Rombach et al., "High-Resolution Image Synthesis with Latent Diffusion Models," *CVPR*, 2022
7. Blattmann et al., "Stable Video Diffusion: Scaling Latent Video Diffusion Models to Large Datasets," *arXiv:2311.15127*, 2023
8. Sauer et al., "Adversarial Diffusion Distillation," *arXiv:2311.17042*, 2023
9. Radford et al., "Learning Transferable Visual Models From Natural Language Supervision," *ICML*, 2021

---

## 👥 Contributors

| Name | Role |
|------|------|
| Aakash Yadav | Lead Developer & Researcher |
| Akash Kukreti | Research Contributor |
| Bhawani Singh | Research Contributor |
| Sandeep Kumar | Research Contributor |
| Shivansh Gupta | Research Contributor |
| Dr. Neelu Jyoti Ahuja | Faculty Advisor |

📧 Contact: aakashyadav24@gmail.com

---

## 📝 License

EduLex is developed for educational and research purposes to support neurodiverse learners.

---

*EduLex — Making learning accessible, one word at a time.*
