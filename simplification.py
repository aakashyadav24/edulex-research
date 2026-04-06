import pyphen
import syllapy
from nltk.corpus import wordnet as wn
from wordfreq import zipf_frequency
import warnings

warnings.filterwarnings('ignore')

dic = pyphen.Pyphen(lang='en')

# Initialize NLTK wordnet safely
try:
    wn.synsets("test")  # Lazy load wordnet
except:
    import nltk
    try:
        nltk.download('wordnet', quiet=True)
        nltk.download('wordnet_ic', quiet=True)
        nltk.download('averaged_perceptron_tagger', quiet=True)
    except:
        pass

# ---------- SYLLABLE SPLITTING ----------
def split_syllables(word):
    hyphenated = dic.inserted(word)
    if hyphenated:
        return hyphenated
    return "-".join([word])  # fallback


# ---------- FIND SIMPLE SYNONYM ----------
def get_simple_synonym(word, context=None):
    """
    Find a simpler synonym based on: syllable count, word length, and frequency.
    Prioritizes shorter, simpler words that are still reasonably common.
    
    Args:
        word: The word to find a synonym for
        context: Optional - the sentence or learning prompt for semantic filtering
                 Helps avoid picking wrong sense of ambiguous words
                 (e.g., "reflection of light in mirror" avoids "musing" for "reflection")
    """
    try:
        synonyms = set()
        word_lower = word.lower()

        # Get synsets with error handling
        try:
            synsets_list = wn.synsets(word_lower)
        except Exception as e:
            return None
        
        if not synsets_list:
            return None
        
        # If context is provided, prioritize synsets relevant to the context
        relevant_synsets = synsets_list
        if context:
            try:
                context_lower = context.lower()
                # Score synsets by how well they match the context
                scored_synsets = []
                for syn in synsets_list:
                    # Count keyword matches in definition and examples
                    definition = syn.definition().lower() if syn.definition() else ""
                    examples = " ".join([ex.lower() for ex in syn.examples()]) if syn.examples() else ""
                    context_text = definition + " " + examples
                    
                    # Simple scoring: more matching words = better
                    context_words = set(context_lower.split())
                    matches = sum(1 for w in context_words if w in context_text)
                    scored_synsets.append((matches, syn))
                
                # Sort by match score and use top synsets
                if scored_synsets:
                    scored_synsets.sort(reverse=True, key=lambda x: x[0])
                    # Use top matching synsets (at least 1, up to all if they match)
                    relevant_synsets = [syn for _, syn in scored_synsets[:max(1, len(scored_synsets) // 2)]]
            except:
                # If context filtering fails, fall back to all synsets
                relevant_synsets = synsets_list

        for syn in relevant_synsets:
            try:
                for lemma in syn.lemmas():
                    s = lemma.name().replace("_", " ").lower().strip()
                    # Skip multi-word synonyms, original word, and words with special chars
                    if s != word_lower and " " not in s and len(s) > 0:
                        synonyms.add(s)
            except:
                continue

        if not synonyms:
            return None

        # Filter and score synonyms by simplicity
        def simplicity_score(candidate):
            try:
                # Count syllables
                syllables = len(split_syllables(candidate).split("-"))
                # Get frequency (higher is more common, max ~8)
                freq = zipf_frequency(candidate, "en")
                # Prefer shorter words with fewer syllables
                length_score = len(candidate)
                
                # Weighted score: prioritize syllables, then length, then frequency
                # Lower is better for syllables and length
                score = (syllables * 3) + (length_score * 1.5) - (freq * 0.5)
                
                # Also filter: only consider if shorter or has fewer syllables than original
                original_syllables = len(split_syllables(word_lower).split("-"))
                if syllables <= original_syllables and len(candidate) <= len(word_lower) + 1:
                    return score
                return float('inf')  # penalize if not simpler
            except:
                return float('inf')

        # Find the best (lowest score = simplest)
        try:
            best = min(synonyms, key=simplicity_score)
            
            # Validate the best choice
            if simplicity_score(best) != float('inf'):
                return best
        except:
            pass
        
        return None
    except Exception as e:
        return None


# ---------- FIND MULTIPLE SIMPLE SYNONYMS (for phonological difficulty) ----------
def get_simple_synonyms(word, context=None, max_synonyms=5):
    """
    Find multiple simple synonyms based on: syllable count, word length, and frequency.
    Returns a list of synonyms sorted by simplicity (easiest first).
    Used only for DIFF_PHONOLOGICAL words.
    
    Args:
        word: The word to find synonyms for
        context: Optional - the sentence or learning prompt for semantic filtering
        max_synonyms: Maximum number of synonyms to return (default: 5)
    
    Returns:
        List of simple synonyms sorted by simplicity score (easiest first), or empty list if none found
    """
    try:
        synonyms = set()
        word_lower = word.lower()

        # Get synsets with error handling
        try:
            synsets_list = wn.synsets(word_lower)
        except Exception as e:
            return []
        
        if not synsets_list:
            return []
        
        # If context is provided, prioritize synsets relevant to the context
        relevant_synsets = synsets_list
        if context:
            try:
                context_lower = context.lower()
                scored_synsets = []
                for syn in synsets_list:
                    definition = syn.definition().lower() if syn.definition() else ""
                    examples = " ".join([ex.lower() for ex in syn.examples()]) if syn.examples() else ""
                    context_text = definition + " " + examples
                    
                    context_words = set(context_lower.split())
                    matches = sum(1 for w in context_words if w in context_text)
                    scored_synsets.append((matches, syn))
                
                if scored_synsets:
                    scored_synsets.sort(reverse=True, key=lambda x: x[0])
                    relevant_synsets = [syn for _, syn in scored_synsets[:max(1, len(scored_synsets) // 2)]]
            except:
                relevant_synsets = synsets_list

        for syn in relevant_synsets:
            try:
                for lemma in syn.lemmas():
                    s = lemma.name().replace("_", " ").lower().strip()
                    if s != word_lower and " " not in s and len(s) > 0:
                        synonyms.add(s)
            except:
                continue

        if not synonyms:
            return []

        # Filter and score synonyms by simplicity
        def simplicity_score(candidate):
            try:
                syllables = len(split_syllables(candidate).split("-"))
                freq = zipf_frequency(candidate, "en")
                length_score = len(candidate)
                
                score = (syllables * 3) + (length_score * 1.5) - (freq * 0.5)
                
                original_syllables = len(split_syllables(word_lower).split("-"))
                if syllables <= original_syllables and len(candidate) <= len(word_lower) + 1:
                    return score
                return float('inf')
            except:
                return float('inf')

        # Score all valid synonyms and sort by simplicity
        scored_synonyms = []
        for syn in synonyms:
            score = simplicity_score(syn)
            if score != float('inf'):
                scored_synonyms.append((score, syn))
        
        if not scored_synonyms:
            return []
        
        # Sort by score (lower = simpler) and return top ones
        scored_synonyms.sort(key=lambda x: x[0])
        return [syn for _, syn in scored_synonyms[:max_synonyms]]
        
    except Exception as e:
        return []


# ---------- MAIN SIMPLIFICATION ----------
def simplify_word(word, label, context=None, return_list=False):
    """
    Simplify a word based on its difficulty label.
    
    Args:
        word: The word to simplify
        label: Difficulty label (EASY, DIFF_PHONOLOGICAL, DIFF_LONG_WORD)
        context: Optional - the sentence or learning prompt for better synonym selection
        return_list: If True and label is DIFF_PHONOLOGICAL, returns list of alternatives; otherwise single word
    """
    if label == "EASY":
        return word

    if label == "DIFF_PHONOLOGICAL":
        try:
            if return_list:
                # Return list of simple synonyms
                synonyms = get_simple_synonyms(word.lower(), context=context, max_synonyms=5)
                if synonyms:
                    return synonyms
            else:
                # Return single best synonym
                simple = get_simple_synonym(word.lower(), context=context)
                if simple:
                    return simple
        except:
            pass
        return split_syllables(word)

    if label == "DIFF_LONG_WORD":
        try:
            return split_syllables(word)
        except:
            return word

    return word
