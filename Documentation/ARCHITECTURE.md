# 🏗️ EduLex Architecture (v2.0 - With Streamlit Timeout Fix)

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    EduLex Application (v2.0)               │
│                  Streamlit Web Interface                    │
└─────────────────────────────────────────────────────────────┘
        │
        ├─────────────────┬──────────────────┬─────────────────┐
        │                 │                  │                 │
        ▼                 ▼                  ▼                 ▼
    ┌────────┐      ┌──────────┐      ┌──────────┐      ┌──────────┐
    │  BERT  │      │ Word     │      │ Optional │      │ Settings │
    │ Model  │      │Simplify  │      │ Images   │      │ Sidebar  │
    │(LOADS) │      │(INSTANT) │      │(ON-DEMAND)│     │(INSTANT) │
    └────────┘      └──────────┘      └──────────┘      └──────────┘
        │                 │                  │
        │                 │                  └─────────────┐
        │                 │                                │
        │                 │         ┌─────────────────────└───┐
        │                 │         │                         │
        │                 │         ▼                         ▼
        │                 │    ┌─────────────┐      ┌──────────────────┐
        │                 │    │ User checks │      │ Only loads when   │
        │                 │    │ "🎨 Enable" │      │ checkbox enabled  │
        │                 │    │ checkbox    │      │ (⏳5-10 min first  │
        │                 │    │ [Default:OFF]      │ time, 10-30 sec   │
        │                 │    └─────────────┘      │ cached after)     │
        │                 │         │               └──────────────────┘
        │                 └─────────┼──────────────────────────┐
        │                           │                          │
        ▼                           ▼                          ▼
   ┌──────────┐            ┌────────────────┐          ┌────────────────┐
   │Bert-base │            │ Simplification │          │ Stable Diffusion│
   │-uncased  │            │ Engine         │          │ XL Pipeline     │
   │(checkpoint           │ • WordNet      │          │ (5.5GB model)   │
   │-2112)    │            │ • NLTK         │          │                 │
   │          │            │ • wordfreq     │          │ Cached in:      │
   │ 11B      │            │ • pyphen       │ Cache    │ ~/.cache/       │
   │ params   │            │ • syllapy      │ ────────▶│ huggingface/    │
   └──────────┘            └────────────────┘          │ diffusers/      │
        │                           │                  └────────────────┘
        │ Predicts difficulty       │ Generates synonyms    │ Generates
        │ (EASY / PHONO /           │ or syllables          │ 5-6 sec
        │ LONG_WORD)                │                       │ per image
        │                           │                       │
        └───────────┬───────────────┴───────────┬───────────┘
                    │                           │
                    ▼                           ▼
            ┌────────────────┐        ┌─────────────────┐
            │ Word Analysis  │        │ Educational     │
            │ Results        │        │ Images          │
            │                │        │ (Optional)      │
            │ Word │ Class   │        │                 │
            │ Simp │ Output  │        │ Only if:        │
            │      │         │        │ • User enabled  │
            └────────────────┘        │ • Difficult     │
                                      │   word detected │
                                      └─────────────────┘
```

## Data Flow

### ✅ Path 1: Text-Only Mode (Default, Instant)

```
User Input Text
    │
    ▼
Split into words
    │
    ▼
For each word:
    │
    ├─→ BERT Classification (10-50ms per word)
    │   └─→ Predict: EASY / DIFF_PHONO / DIFF_LONG
    │
    └─→ Simplification (instant, if difficult)
        ├─→ WordNet synonym search
        └─→ Or syllable breaking
    │
    ▼
Display Results
    │
    ├─→ Word | Difficulty | Simplified Word
    ├─→ Statistics (# easy, # phono, # long)
    └─→ Full simplified text

Total Time: ~1-5 sec for 10+ words
```

### ⏳ Path 2: With Images (On-Demand, First Time: 5-10 min)

```
User Input Text
    │
    ▼
[From Path 1: Get difficulty analysis]
    │
    ▼
Filter difficult words:
    └─→ Keep only DIFF_PHONO + DIFF_LONG_WORD
    │
    ▼
For each difficult word (up to max_images):
    │
    ├─→ Category Detection
    │   └─→ SCIENCE / CONCRETE / ABSTRACT
    │
    ├─→ Prompt Generation
    │   └─→ Category-specific prompt crafting
    │
    └─→ Image Generation (via Stable Diffusion SDXL)
        └─→ 5-6 sec per image on GPU
    │
    ▼
Display Results:
    ├─→ Word | Difficulty | Simplified Word
    ├─→ [Educational Image] (if generated)
    └─→ Statistics + Simplified Text

Time:
  - First run: ~1 min setup + 5 min model download = ~6 min total
  - Cached: ~1-2 sec for 10 words + 30 sec to 2 min for images
```

## Component Dependencies

```
┌─────────────────────────────────────────────────────────────┐
│                        app.py                               │
│                  (Main Streamlit Entry)                     │
└──────────────────┬──────────────────────────────────────────┘
                   │
        ┌──────────┴────────────┬────────────────┐
        │                       │                │
        ▼                       ▼                ▼
   ┌─────────┐         ┌──────────────┐   ┌──────────────┐
   │Transformers        │simplification│   │image_generator
   │• BertTokenizer     │.py           │   │.py
   │• BertForSequence   │              │   │
   │  Classification    │ Dependencies:│   │ Dependencies:
   │                    │• NLTK        │   │• diffusers
   │ Loading:           │• wordfreq    │   │• torch
   │ bert-base-uncased  │• pyphen      │   │• Pillow
   │ checkpoint-2112    │• syllapy     │   │• safetensors
   │                    │              │   │
   │ First load:        │ First load:  │   │ First load:
   │ ~2-3 min           │ Instant      │   │ ~5-10 min
   │ (cached)           │ (cached)     │   │ (cached)
   └─────────┘         └──────────────┘   └──────────────┘
```

## Caching Strategy

```
┌──────────────────────────────────────────────────────────┐
│    Streamlit @st.cache_resource Decorators               │
└──────────────────────────────────────────────────────────┘
    │
    ├─ load_model() ──────────────┐
    │  @st.cache_resource         │ Cache across all sessions
    │  → BertTokenizer + Model    │ Key: Function signature
    │  → Loaded ONCE per run      │ Duration: Until app restart
    │
    ├─ load_image_pipeline() ─────┤
    │  @st.cache_resource         │ Cache across all sessions
    │  → Diffusers Pipeline       │ Key: Function signature
    │  → Loaded WHEN USER ENABLES │ Duration: Until app restart
    │
    └─ Hugging Face Model Cache ──┘
       ~/.cache/huggingface/
       ├─ transformers/
       │  └─ bert-base-uncased/
       │     ├─ pytorch_model.bin (424MB)
       │     ├─ config.json
       │     └─ vocab.txt
       └─ diffusers/
          └─ stable-diffusion-xl-base-1.0/
             ├─ model.safetensors (5.5GB) ⬅️ LARGE!
             ├─ config.json
             └─ safety_checker/
```

## User Interface Layout

```
┌──────────────────────────────────────────────────────────────┐
│ 📘 EduLex - Dyslexia-Aware Learning Assistant              │
│ Simplifies difficult words **and** generates visual aids    │
└──────────────────────────────────────────────────────────────┘

┌────────────────────────────────┬──────────────────────────────┐
│         SIDEBAR                │        MAIN AREA             │
│  ⚙️ Settings                   │                              │
│                                │ 📝 Enter Text                │
│ 💡 Image generation takes      │ ┌──────────────────────────┐ │
│    5-10 min on first use       │ │ Paste learning material  │ │
│                                │ │ here:                    │ │
│ 🎨 Enable Image Generation     │ │                          │ │
│    ☐ [Checkbox OFF by default] │ │ [Text textarea 120px]    │ │
│                                │ │                          │ │
│ (If checked:)                  │ └──────────────────────────┘ │
│ Max images: [1]    (1-3)       │                              │
│ Guidance:   [7.5]  (1-15)      │ 🔍 Analyze & Simplify      │
│                                │ [Blue Button, full width]   │
│                                │                              │
│                                │ ─────────────────────────── │
│                                │ 📊 Analyzing words...      │
│                                │ Progress: [████░░░░░░]     │
│                                │                              │
│                                │ ─────────────────────────── │
│                                │ 📋 Analysis Results         │
│                                │                              │
│                                │ ┌──────┬──────┬──────────┐  │
│                                │ │Word  │Class │Simplified│  │
│                                │ ├──────┼──────┼──────────┤  │
│                                │ │Photo │🔴    │photo     │  │
│                                │ │synthesis     │process   │  │
│                                │ │      │LONG  │of making │  │
│                                │ │      │WORD  │...       │  │
│                                │ │      │      │          │  │
│                                │ │      │      │[Image]   │  │
│                                │ │      │      │(if enabled)  │
│                                │ └──────┴──────┴──────────┘  │
│                                │                              │
│                                │ ✅ Simplified Text          │
│                                │ "photo process of making..." │
│                                │                              │
│                                │ 📊 Statistics               │
│                                │ Total: 10 | 🟢: 5 | 🟡: 3 │  │
│                                │                   | 🔴: 2    │
└────────────────────────────────┴──────────────────────────────┘
```

## Key Design Improvements in v2.0

| Aspect | v1.0 | v2.0 |
|--------|------|------|
| **Image Load** | Auto-load on startup | On-demand (opt-in) |
| **Default State** | Images enabled | Images disabled |
| **Timeout Risk** | High (5-10 min wait) | None (instant startup) |
| **User Control** | Limited | Full (sidebar toggle) |
| **Feedback** | Unclear | Clear progress logs |
| **Performance** | Slow first run | Instant + optional |
| **Target Users** | Power users only | Everyone |

## Summary

✅ **EduLex v2.0** is production-ready with:
- Instant app startup (no timeout)
- Optional image generation (user chooses)
- Clear user feedback and progress tracking
- Smart caching for fast subsequent runs
- Graceful error handling and fallbacks

The architecture now prioritizes **speed** and **user control** while maintaining full functionality.
