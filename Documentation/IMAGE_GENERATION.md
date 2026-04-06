# 🎨 Image Generation Feature

EduLex now includes AI-powered educational image generation using Stable Diffusion SDXL!

## Overview

For each difficult word detected by the BERT model, EduLex can automatically generate contextual educational illustrations using Stable Diffusion SDXL. This helps dyslexic learners better understand complex vocabulary through visual aids.

## Features

✅ **Smart Prompt Engineering** – Dynamically generates context-specific prompts based on word type  
✅ **GPU Acceleration** – Automatically uses CUDA if available, falls back to CPU  
✅ **Model Caching** – Loads model once using Streamlit's `@st.cache_resource`  
✅ **Rate Limiting** – Generates max 3 images per request to save resources  
✅ **Error Handling** – Gracefully handles failures without crashing  
✅ **Educational Focus** – Prioritizes simplicity and clarity over photorealism  

## Image Generation Templates

The `image_generator.py` module uses intelligent prompt selection based on word characteristics:

### Template 1: Science/Technical Concepts
For words like "photosynthesis", "enzyme", "respiration":
```
"Simple educational diagram showing {word}, labeled parts, 
bright colors, scientific accuracy, for school students, 
white background, diagram style, high clarity, no text overlays"
```

### Template 2: Abstract Concepts
For words like "democracy", "justice", "metaphor":
```
"Visual metaphor illustrating the concept of {word}, 
cartoon educational style, simple shapes, bright colors, 
for elementary school, white background, no text, easy to understand"
```

### Template 3: Long Complex Words
For words ≥10 characters:
```
"Educational illustration of {word}, simple diagram style, 
colorful, child-friendly, labeled clearly, white background, 
no text, high clarity, bright and cheerful"
```

### Template 4: Phonologically Complex Words
For shorter phonetically difficult words:
```
"Educational icon of {word}, simple graphic, colorful, 
symbolic representation, emoji-style illustration, 
white background, no text, clear and simple"
```

## Architecture

### `image_generator.py` Components

#### `load_pipeline()`
```python
@st.cache_resource
def load_pipeline():
    """
    Load Stable Diffusion SDXL pipeline with optimizations
    - Uses float16 on GPU, float32 on CPU
    - Enables attention slicing & model CPU offload
    - Returns cached pipeline for reuse
    """
```

#### `get_prompt_template(word, label)`
```python
def get_prompt_template(word: str, label: str) -> str:
    """
    Intelligently select prompt template based on:
    - Word length (long words → diagram style)
    - Word content (science keywords → technical diagrams)
    - Difficulty label (phonological → icons)
    - Semantic analysis
    """
```

#### `generate_image(word, label, ...)`
```python
def generate_image(
    word: str,
    label: str,
    guidance_scale: float = 7.5
) -> Optional[Image.Image]:
    """
    Generate single educational image
    - Prompt engineering
    - GPU/CPU handling
    - Error catching
    - Adds word label to corner
    """
```

#### `batch_generate_images(words, labels, max_images=3)`
```python
def batch_generate_images(
    words: list,
    labels: list,
    max_images: int = 3
) -> dict:
    """
    Generate images for multiple words
    - Prioritizes DIFF_LONG_WORD over DIFF_PHONOLOGICAL
    - Enforces max_images limit
    - Returns word→image mapping
    """
```

## Usage in Streamlit App

### Basic Integration

```python
from image_generator import load_pipeline, generate_image

# Load pipeline (cached)
pipeline = load_pipeline()

# Generate image for a word
image = generate_image("photosynthesis", "DIFF_LONG_WORD")

# Display in Streamlit
st.image(image, use_column_width=True)
```

### In app.py

The image generation is controlled via sidebar settings:

1. **Enable/Disable**: Toggle "🎨 Generate Images" checkbox
2. **Max Images**: Slider to set 1-5 images per analysis (default: 3)
3. **Guidance Scale**: Adjust how strictly to follow prompt (1-20, default: 7.5)

When text is analyzed:
- Words labeled `DIFF_PHONOLOGICAL` get images
- Words labeled `DIFF_LONG_WORD` get prioritized images
- `EASY` words are skipped
- Only top N images are generated (respects max limit)

### UI Display

Images are shown in a 4-column layout:
```
[Original Word] [Difficulty] [Simplified] [Image]
```

With loading spinners showing progress:
```
🎨 Generating educational images for 3 words...
⏳ Creating image for 'photosynthesis'...
✅ Generated 1/3 images
```

## Performance Optimization

### Model Loading
- **First run**: Downloads ~6GB SDXL model (one-time)
- **Subsequent runs**: Uses cached pipeline (instant)

### Inference Speed
- **GPU (RTX 3080+)**: ~5-8 seconds per image
- **GPU (RTX 4090)**: ~3-5 seconds per image  
- **CPU**: ~30-60 seconds per image
- **Batched**: Slightly faster due to pipeline reuse

### Memory Usage
- **GPU**: ~8-10GB VRAM for SDXL
- **CPU**: ~16GB RAM (fallback)
- **Tensor optimization**: Uses float16 on GPU, float32 on CPU

### Limits
- Max images per request: **3** (configurable)
- Max resolution: **512x512** (memory efficient)
- Inference steps: **30** (quality/speed balance)

## Configuration

### Adjust Generation Quality

In `image_generator.py`:

```python
# Number of denoising steps (higher = better quality, slower)
NUM_INFERENCE_STEPS = 30  # Range: 20-50

# Model resolution (affects VRAM usage)
IMAGE_SIZE = 512  # Options: 256, 512

# Guidance scale (how strictly to follow prompt)
guidance_scale = 7.5  # Range: 1-20
```

### Negative Prompts

Customize what NOT to include:

```python
negative_prompt = (
    "text, watermark, blurry, low quality, distorted, "
    "violent, inappropriate, scary, dark, gory, "
    "photorealistic, photo, realistic"
)
```

## Error Handling

The system gracefully handles errors:

1. **Model not available** → Gracefully disables image generation in UI
2. **CUDA out of memory** → Automatically falls back to CPU
3. **Generation timeout** → Shows warning, continues analysis
4. **Corrupted image** → Skips that word, continues batch

Example:
```python
try:
    image = generate_image(word, label)
    if image:
        word_to_image[word] = image
except Exception as e:
    logging.error(f"Failed to generate image for {word}: {e}")
    continue  # Skip, don't crash
```

## Hardware Requirements

### Minimum
- **GPU**: Any CUDA-compatible GPU (RTX 2080 or better recommended)
- **VRAM**: 6GB (with optimizations)
- **RAM**: 16GB
- **Disk**: ~10GB for model download + cache

### Recommended
- **GPU**: RTX 3080 Ti or RTX 4090
- **VRAM**: 12GB+
- **RAM**: 32GB
- **SSD**: Fast storage for model cache

### CPU-Only (Not Recommended)
- Requires ~30-60 seconds per image
- High CPU usage
- 32GB+ RAM required

## Troubleshooting

### "No module named 'diffusers'"
```bash
pip install diffusers pillow safetensors accelerate
```

### CUDA Out of Memory
```python
# In image_generator.py, reduce steps:
NUM_INFERENCE_STEPS = 20  # Instead of 30

# Or reduce resolution:
IMAGE_SIZE = 256  # Instead of 512
```

### Images look low quality
- Increase `guidance_scale` (7.5 → 10.0) for stricter adherence to prompt
- Increase `NUM_INFERENCE_STEPS` (30 → 50) for more iterations
- Use `sd-xl-1-0` model instead of base (higher quality, more VRAM)

### Images generation is slow
- Use GPU instead of CPU (massive speedup)
- Reduce `IMAGE_SIZE` to 256x256
- Reduce `NUM_INFERENCE_STEPS` to 20
- Disable image generation for EASY words

## Advanced Usage

### Custom Prompt Templates

Modify `get_prompt_template()` to add custom logic:

```python
def get_prompt_template(word: str, label: str) -> str:
    # Add your custom keywords
    medical_keywords = ["disease", "diagnosis", "symptom"]
    
    if any(med in word.lower() for med in medical_keywords):
        return f"""Medical illustration of {word}, anatomical accuracy, 
        labeled diagram, educational, bright colors, white background"""
    
    # Fall back to default
    return default_prompt
```

### Batch Generation with Custom Settings

```python
from image_generator import batch_generate_images

images = batch_generate_images(
    words=["photosynthesis", "osmosis", "enzyme"],
    labels=["DIFF_LONG_WORD", "DIFF_LONG_WORD", "DIFF_PHONOLOGICAL"],
    max_images=5  # Override default
)

for word, image in images.items():
    st.image(image, caption=word)
```

### Seed-Based Reproducibility

```python
# Generate same image every time
image = generate_image("photosynthesis", "DIFF_LONG_WORD", seed=42)
```

## Future Enhancements

- [ ] Support multiple model architectures (SDXL, SD 1.5, TurboSD)
- [ ] Fine-tuned models for educational content
- [ ] Image caching to disk for reuse
- [ ] User-customizable prompt templates
- [ ] Image quality filtering (auto-reject low quality outputs)
- [ ] Integration with vector databases for semantic prompts
- [ ] Real-time image previews during generation

## License & Credits

- **Stable Diffusion**: Stability AI
- **Model Weights**: Hugging Face Diffusers
- **Integration**: EduLex Team
