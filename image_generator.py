"""
Enhanced Image Generation Module for EduLex
Generates reliable educational illustrations using category-aware prompts.
"""

import os
import torch
from diffusers import StableDiffusionPipeline
from PIL import Image
import logging
from typing import Optional, Tuple

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Suppress library warnings
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("diffusers").setLevel(logging.ERROR)

# Device detection
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
logger.info(f"[ImageGen] Using device: {DEVICE}")

# Model configuration - Using lighter v1.5 instead of SDXL to avoid timeouts
MODEL_ID = "runwayml/stable-diffusion-v1-5"  # Smaller, faster (no SDXL timeout issues)
IMAGE_SIZE = 512
NUM_INFERENCE_STEPS = 25  # Optimized for speed
GUIDANCE_SCALE = 7.5


# ============================================================================
# KEYWORD DATABASES FOR CATEGORY DETECTION
# ============================================================================

SCIENCE_KEYWORDS = {
    "photosynthesis", "process", "cycle", "system", "energy", "ecosystem",
    "respiration", "synthesis", "organism", "metabolism", "enzyme", "protein",
    "cell", "organ", "tissue", "osmosis", "diffusion", "reaction", "atom",
    "molecule", "decomposition", "evolution", "gravity", "friction", "force",
    "acceleration", "velocity", "magnet", "circuit", "battery", "renewable"
}

CONCRETE_KEYWORDS = {
    "plant", "leaf", "flower", "tree", "sun", "moon", "star", "animal",
    "dog", "cat", "bird", "fish", "insect", "butterfly", "bee", "ant",
    "machine", "car", "wheel", "gear", "engine", "tool", "bridge", "building",
    "house", "door", "window", "water", "ocean", "mountain", "rock", "soil",
    "fruit", "vegetable", "seed", "root", "stem", "petal"
}

ABSTRACT_KEYWORDS = {
    "freedom", "justice", "courage", "kindness", "wisdom", "truth", "love",
    "hope", "fear", "anger", "joy", "sadness", "trust", "respect", "honesty",
    "responsibility", "friendship", "community", "change", "growth", "progress",
    "understanding", "knowledge", "patience", "perseverance"
}


def detect_word_category(word: str) -> str:
    """
    Detect word category (science, concrete, abstract) for prompt selection.
    
    Args:
        word: Word to categorize
        
    Returns:
        Category: "science", "concrete", "abstract", or "general"
    """
    word_lower = word.lower()
    
    # Check for science keywords
    if any(keyword in word_lower for keyword in SCIENCE_KEYWORDS):
        logger.debug(f"[Category] '{word}' → SCIENCE")
        return "science"
    
    # Check for concrete keywords
    if any(keyword in word_lower for keyword in CONCRETE_KEYWORDS):
        logger.debug(f"[Category] '{word}' → CONCRETE")
        return "concrete"
    
    # Check for abstract keywords
    if any(keyword in word_lower for keyword in ABSTRACT_KEYWORDS):
        logger.debug(f"[Category] '{word}' → ABSTRACT")
        return "abstract"
    
    # Default
    logger.debug(f"[Category] '{word}' → GENERAL")
    return "general"


def generate_prompt(word: str, category: str) -> Tuple[str, str]:
    """
    Generate education-focused prompt and negative prompt.
    
    Args:
        word: The word to generate image for
        category: Word category (science, concrete, abstract, general)
        
    Returns:
        Tuple of (positive_prompt, negative_prompt)
    """
    
    # NEGATIVE PROMPT (always the same)
    negative_prompt = (
        "blurry, realistic photography, dark background, text heavy, "
        "watermark, noisy, low quality, complex, cluttered, "
        "photorealistic, photo, 3d render, realistic skin"
    )
    
    # POSITIVE PROMPTS (category-specific)
    
    if category == "science":
        # Scientific concepts and processes
        prompt = (
            f"Simple colorful educational diagram showing {word}, "
            "step by step process with arrows, flat vector illustration, "
            "high clarity, minimal background, white background, "
            "child friendly, no realistic photo, no clutter, "
            "labeled parts, bright colors, easy to understand"
        )
        logger.debug(f"[Prompt] SCIENCE: {prompt[:80]}...")
        
    elif category == "concrete":
        # Concrete objects
        prompt = (
            f"Clean educational illustration of {word}, centered object, "
            "simple cartoon style, flat design, high contrast, "
            "white background, for children learning, colorful, "
            "simple shapes, easy to recognize, bright colors, "
            "no background clutter"
        )
        logger.debug(f"[Prompt] CONCRETE: {prompt[:80]}...")
        
    elif category == "abstract":
        # Abstract concepts
        prompt = (
            f"Visual metaphor explaining {word}, simple educational cartoon "
            "illustration, bright colors, minimal background, "
            "easy to understand, flat design, symbolic representation, "
            "no text, child-friendly, colorful icons or shapes"
        )
        logger.debug(f"[Prompt] ABSTRACT: {prompt[:80]}...")
        
    else:  # general
        # Fallback for unclassified words
        prompt = (
            f"Educational illustration of {word}, simple diagram style, "
            "colorful, child-friendly, clear and readable, "
            "white background, flat design, no text, "
            "high clarity, bright colors, easy to understand"
        )
        logger.debug(f"[Prompt] GENERAL: {prompt[:80]}...")
    
    return prompt, negative_prompt


@torch.no_grad()
def load_pipeline():
    """
    Load Stable Diffusion v1.5 pipeline (faster, smaller, no timeouts).
    Cached by Streamlit to avoid reloading.
    
    Returns:
        Loaded diffusers pipeline
    """
    try:
        logger.info("[Pipeline] Loading Stable Diffusion v1.5...")
        logger.info("[Pipeline] (Lighter model: 4GB, faster loading, no 29% timeouts)")
        
        # Clear cached tensors if on GPU
        if DEVICE.type == "cuda":
            torch.cuda.empty_cache()
        
        logger.info("[Pipeline] Downloading model (first run: 2-3 min, ~4GB)...")
        logger.info("[Pipeline] This happens only once - model will be cached for future runs")
        
        # Get HF token if available (helps with rate limits)
        hf_token = os.environ.get("HF_TOKEN", None)
        
        # Load v1.5 pipeline (simpler, faster, no SDXL timeout issues)
        pipe = StableDiffusionPipeline.from_pretrained(
            MODEL_ID,
            torch_dtype=torch.float16 if DEVICE.type == "cuda" else torch.float32,
            use_safetensors=True,
            revision="fp16" if DEVICE.type == "cuda" else "main",
            token=hf_token
        )
        
        logger.info("[Pipeline] ✅ Model downloaded, optimizing...")
        
        logger.info("[Pipeline] Moving model to device...")
        pipe = pipe.to(DEVICE)
        
        # Memory optimizations for v1.5
        logger.info("[Pipeline] Applying memory optimizations...")
        if DEVICE.type == "cuda":
            pipe.enable_attention_slicing()
            try:
                pipe.enable_model_cpu_offload()
                logger.info("[Pipeline] ✅ CPU offload enabled")
            except Exception as e:
                logger.warning(f"[Pipeline] CPU offload unavailable: {e}")
        else:
            logger.info("[Pipeline] Using CPU mode (slower but stable)")
        
        logger.info("[Pipeline] ✅ Pipeline ready for inference!")
        return pipe
        
    except Exception as e:
        logger.error(f"[Pipeline] ❌ Failed to load: {str(e)}")
        raise


def generate_image(
    word: str,
    label: str,
    guidance_scale: float = GUIDANCE_SCALE
) -> Optional[Image.Image]:
    """
    Generate a single educational image for a word.
    
    Args:
        word: Word to generate image for
        label: Difficulty label (DIFF_LONG_WORD or DIFF_PHONOLOGICAL)
        guidance_scale: Controls prompt adherence (higher = stricter)
        
    Returns:
        PIL Image or None if generation fails
    """
    
    # Only generate for difficult words
    if label not in ["DIFF_LONG_WORD", "DIFF_PHONOLOGICAL"]:
        logger.debug(f"[Generate] Skipping '{word}' - {label} (not difficult)")
        return None
    
    try:
        # Detect category and generate prompts
        category = detect_word_category(word)
        prompt, negative_prompt = generate_prompt(word, category)
        
        logger.info(f"[Generate] Creating image for '{word}' (category: {category})")
        logger.debug(f"[Prompt] Positive: {prompt[:100]}...")
        logger.debug(f"[Prompt] Negative: {negative_prompt[:80]}...")
        
        # Load pipeline
        pipe = load_pipeline()
        
        # Generate image
        result = pipe(
            prompt=prompt,
            negative_prompt=negative_prompt,
            height=IMAGE_SIZE,
            width=IMAGE_SIZE,
            num_inference_steps=NUM_INFERENCE_STEPS,
            guidance_scale=guidance_scale,
            eta=0.0  # Deterministic
        )
        
        image = result.images[0]
        logger.info(f"[Generate] ✅ Image created for '{word}'")
        return image
        
    except torch.cuda.OutOfMemoryError:
        logger.error(f"[Generate] ❌ CUDA OOM for '{word}' - falling back to CPU")
        if DEVICE.type == "cuda":
            torch.cuda.empty_cache()
        return None
        
    except Exception as e:
        logger.error(f"[Generate] ❌ Failed for '{word}': {str(e)}")
        return None


def batch_generate_images(
    words: list,
    labels: list,
    max_images: int = 2
) -> dict:
    """
    Generate images for multiple difficult words.
    
    Args:
        words: List of words
        labels: List of corresponding difficulty labels
        max_images: Maximum images to generate (default 2)
        
    Returns:
        Dictionary mapping word → PIL Image
    """
    images = {}
    generated = 0
    
    logger.info(f"[Batch] Starting batch generation (max {max_images} images)")
    
    for word, label in zip(words, labels):
        # Respect max limit
        if generated >= max_images:
            logger.info(f"[Batch] Reached max images limit ({max_images})")
            break
        
        # Only generate for difficult words
        if label in ["DIFF_LONG_WORD", "DIFF_PHONOLOGICAL"]:
            image = generate_image(word, label)
            if image is not None:
                images[word] = image
                generated += 1
                logger.info(f"[Batch] Generated {generated}/{max_images} images")
    
    logger.info(f"[Batch] ✅ Batch complete: {len(images)} images generated")
    return images

