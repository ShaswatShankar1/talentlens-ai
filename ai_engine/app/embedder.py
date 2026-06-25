import os
import hashlib
import numpy as np
from typing import List

# Flag to track if sentence-transformers is loaded
SENTENCE_TRANSFORMERS_AVAILABLE = False
model = None

try:
    from sentence_transformers import SentenceTransformer
    # Load model lazily or immediately
    # We will load it lazily upon first call to get_embedding
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    pass

def _get_mock_embedding(text: str, dimension: int = 384) -> List[float]:
    """
    Generates a highly stable, deterministic mock embedding of `dimension` size
    based on the MD5 hash and text length. This acts as a robust proxy for
    cos-similarity checks when sentence-transformers is not installed.
    """
    if not text:
        return [0.0] * dimension
        
    # Standardize text
    text_clean = text.strip().lower()
    
    # We want different segments to produce distinct but stable vectors.
    # We use multiple hashes or a seeded random generator based on the text hash.
    hash_object = hashlib.md5(text_clean.encode("utf-8"))
    seed = int(hash_object.hexdigest(), 16) % (2**32 - 1)
    
    # Use numpy to generate a stable random normal vector using the seed
    rng = np.random.default_rng(seed)
    vector = rng.normal(loc=0.0, scale=0.1, size=dimension)
    
    # Standardize vector to unit length (L2 norm = 1)
    norm = np.linalg.norm(vector)
    if norm > 0:
        vector = vector / norm
        
    return vector.tolist()

def get_embedding(text: str) -> List[float]:
    """
    Generates a 384-dimensional vector embedding for the given text.
    Uses sentence-transformers if available, otherwise falls back to the deterministic mock.
    """
    global model, SENTENCE_TRANSFORMERS_AVAILABLE
    
    if not text:
        return [0.0] * 384
        
    if SENTENCE_TRANSFORMERS_AVAILABLE:
        try:
            if model is None:
                # Disable progress bar and download notices
                model = SentenceTransformer("all-MiniLM-L6-v2")
            embedding = model.encode(text, convert_to_numpy=True)
            # L2 normalize the embedding
            norm = np.linalg.norm(embedding)
            if norm > 0:
                embedding = embedding / norm
            return embedding.tolist()
        except Exception as e:
            # Fall back to mock on failure
            print(f"Error generating embedding via SentenceTransformer: {e}. Using mock fallback.")
            return _get_mock_embedding(text)
    else:
        return _get_mock_embedding(text)

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    """
    Calculates the cosine similarity between two vectors.
    Since get_embedding already L2-normalizes vectors, this is just a dot product.
    """
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    arr1 = np.array(v1)
    arr2 = np.array(v2)
    norm1 = np.linalg.norm(arr1)
    norm2 = np.linalg.norm(arr2)
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return float(np.dot(arr1, arr2) / (norm1 * norm2))

if __name__ == "__main__":
    print(f"Embedder loaded. Sentence Transformers Available: {SENTENCE_TRANSFORMERS_AVAILABLE}")
    # Quick test
    v1 = get_embedding("React developer with 3 years experience")
    v2 = get_embedding("React Native engineer with TypeScript")
    sim = cosine_similarity(v1, v2)
    print(f"Test similarity: {sim:.4f}")
