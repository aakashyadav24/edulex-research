import streamlit as st
import torch
from transformers import BertTokenizer, BertForSequenceClassification
from simplification import simplify_word
import os
import logging

# Try to import image generator
try:
    from image_generator import load_pipeline, generate_image
    IMAGES_ENABLED = True
except ImportError as e:
    IMAGES_ENABLED = False
    logging.warning(f"Image generation not available: {e}")

logging.getLogger("transformers").setLevel(logging.ERROR)

# Model paths and device
MODEL_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "bert_results", "checkpoint-2112"))
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

if not os.path.exists(MODEL_PATH):
    st.error(f"Model path not found: {MODEL_PATH}")
    st.stop()

@st.cache_resource
def load_model():
    """Load fine-tuned BERT model."""
    tokenizer = BertTokenizer.from_pretrained("bert-base-uncased")
    model = BertForSequenceClassification.from_pretrained(MODEL_PATH)
    model = model.to(device)
    model.eval()
    return tokenizer, model

@st.cache_resource
def load_image_pipeline():
    """Load and cache image generation pipeline."""
    if IMAGES_ENABLED:
        try:
            st.info("⏳ Loading image generation model (first time: 2-3 min, please wait...)")
            pipeline = load_pipeline()
            st.success("✅ Image generation ready!")
            return pipeline
        except Exception as e:
            st.error(f"❌ Could not load image generator: {str(e)}")
            st.warning("🔧 Image generation disabled. Using word simplification only.")
            return None
    return None

tokenizer, model = load_model()

label_map = {
    0: "EASY",
    1: "DIFF_PHONOLOGICAL",
    2: "DIFF_LONG_WORD"
}

def predict_label(word):
    """Predict word difficulty using BERT."""
    text = f"Students learn the word {word}."
    inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=32)
    inputs = {k: v.to(device) for k, v in inputs.items()}
    with torch.no_grad():
        outputs = model(**inputs)
    pred = torch.argmax(outputs.logits, dim=1).item()
    return label_map[pred]

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="EduLex – Dyslexia Assistant",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .word-analysis-row {
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 15px;
        margin: 10px 0;
        padding: 10px;
        border-left: 4px solid #EEE;
    }
    .word-cell {
        padding: 8px;
    }
    .image-cell {
        text-align: center;
        border-top: 1px solid #DDD;
        margin-top: 10px;
        padding-top: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("📘 EduLex – Dyslexia-Aware Learning Assistant")
st.markdown("Simplifies difficult words **and** generates visual aids")

# ============================================================================
# SIDEBAR CONTROLS
# ============================================================================

with st.sidebar:
    st.header("⚙️ Settings")
    
    if IMAGES_ENABLED:
        st.info("💡 Tip: Image generation takes 2-3 min on first use (then cached). Plan accordingly!")
        
        enable_images = st.checkbox(
            "🎨 Enable Image Generation",
            value=False,  # Default OFF to avoid timeout
            help="⚠️ Requires 2-3 min for first download. After that: ~5 sec/image"
        )
        
        if enable_images:
            st.warning("⏳ **Loading image model (first time only)...** This may take 2-3 minutes.")
            _ = load_image_pipeline()  # Pre-load pipeline
            st.success("✅ Ready to generate images!")
            
            max_images = st.slider(
                "Max images to generate",
                min_value=1,
                max_value=3,
                value=1,  # Default to 1 for speed
                help="Fewer = faster"
            )
            
            guidance_scale = st.slider(
                "Image generation guidance",
                min_value=1.0,
                max_value=15.0,
                value=7.5,
                step=0.5,
                help="Higher = stricter adherence to prompt"
            )
        else:
            max_images = 0
            guidance_scale = 7.5
    else:
        st.warning("⚠️ Image generation not available (diffusers not installed)")
        enable_images = False
        max_images = 0
        guidance_scale = 7.5

# ============================================================================
# MAIN APP
# ============================================================================

st.subheader("📝 Enter Text")
user_text = st.text_area(
    "Paste learning material here:",
    height=120,
    placeholder="E.g., 'Photosynthesis is the process by which plants convert sunlight into chemical energy...'"
)

if st.button("🔍 Analyze & Simplify", use_container_width=True):
    if not user_text.strip():
        st.warning("⚠️ Please enter some text to analyze.")
    else:
        st.divider()
        
        words = user_text.split()
        analysis = []
        
        # Progress tracking
        progress_bar = st.progress(0)
        status = st.empty()
        
        # STEP 1: Analyze all words
        st.info("📊 Analyzing words...")
        
        for idx, word in enumerate(words):
            label = predict_label(word)
            new_word = simplify_word(word, label, context=user_text)
            analysis.append((word, label, new_word))
            
            progress_bar.progress((idx + 1) / len(words))
            status.text(f"Analyzing: '{word}' ({idx + 1}/{len(words)})")
        
        progress_bar.empty()
        status.empty()
        
        # STEP 2: Collect difficult words for image generation
        difficult_words = []
        difficult_labels = []
        difficult_indices = []
        
        for idx, (w, label, _) in enumerate(analysis):
            if label in ["DIFF_PHONOLOGICAL", "DIFF_LONG_WORD"]:
                difficult_words.append(w)
                difficult_labels.append(label)
                difficult_indices.append(idx)
        
        word_to_image = {}
        
        # STEP 3: Generate images only if enabled and difficult words exist
        if enable_images and IMAGES_ENABLED and difficult_words:
            st.info(f"🎨 Generating images for {min(max_images, len(difficult_words))} words...")
            
            image_placeholder = st.empty()
            count = 0
            
            for word, label in zip(difficult_words[:max_images], difficult_labels[:max_images]):
                try:
                    image_placeholder.info(f"⏳ Creating image for '{word}'...")
                    
                    image = generate_image(word, label, guidance_scale=guidance_scale)
                    
                    if image is not None:
                        word_to_image[word] = image
                        count += 1
                        image_placeholder.success(f"✅ Generated {count}/{min(max_images, len(difficult_words))} images")
                    else:
                        image_placeholder.warning(f"⚠️ Image generation failed for '{word}'")
                        
                except Exception as e:
                    image_placeholder.error(f"❌ Error generating image: {str(e)}")
            
            image_placeholder.empty()
        
        # STEP 4: Display results
        st.divider()
        st.subheader("📋 Analysis Results")
        
        # Display as structured list
        for idx, (orig_word, label, simp_word) in enumerate(analysis):
            col1, col2, col3 = st.columns([2, 2, 2])
            
            with col1:
                st.text(orig_word)
            
            with col2:
                if label == "EASY":
                    st.markdown("🟢 EASY")
                elif label == "DIFF_PHONOLOGICAL":
                    st.markdown("🟡 PHONOLOGICAL")
                else:
                    st.markdown("🔴 LONG WORD")
            
            with col3:
                st.text(simp_word)
            
            # Display image inline if available
            if orig_word in word_to_image:
                st.image(
                    word_to_image[orig_word],
                    caption=f"Educational illustration of '{orig_word}'",
                    width=400
                )
            elif enable_images and IMAGES_ENABLED and label in ["DIFF_PHONOLOGICAL", "DIFF_LONG_WORD"]:
                st.caption("📸 *Image unavailable*")
        
        # STEP 5: Simplified output
        st.divider()
        st.subheader("✅ Simplified Text")
        
        simplified_text = " ".join(item[2] for item in analysis)
        st.success(simplified_text)
        
        # Stats
        st.divider()
        st.subheader("📊 Statistics")
        
        easy_count = sum(1 for _, label, _ in analysis if label == "EASY")
        phono_count = sum(1 for _, label, _ in analysis if label == "DIFF_PHONOLOGICAL")
        long_count = sum(1 for _, label, _ in analysis if label == "DIFF_LONG_WORD")
        
        metric_cols = st.columns(4)
        with metric_cols[0]:
            st.metric("Total Words", len(analysis))
        with metric_cols[1]:
            st.metric("🟢 Easy", easy_count)
        with metric_cols[2]:
            st.metric("🟡 Phonological", phono_count)
        with metric_cols[3]:
            st.metric("🔴 Long Word", long_count)

# Footer
st.divider()
st.markdown(
    """
    <div style='text-align: center; color: #999; font-size: 0.9em;'>
    EduLex • AI dyslexia-aware learning assistant<br>
    Fine-tuned BERT + educational image generation
    </div>
    """,
    unsafe_allow_html=True
)
