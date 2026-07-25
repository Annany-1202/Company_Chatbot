"""
Embedding model using sentence-transformers.
Uses all-MiniLM-L6-v2 for fast, high-quality embeddings.
"""

from sentence_transformers import SentenceTransformer
from typing import List

_model = None


def get_embedding_model() -> SentenceTransformer:
    """Lazy-load the embedding model singleton."""
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def generate_embeddings(texts: List[str]) -> List[List[float]]:
    """Generate embeddings for a list of text strings."""
    model = get_embedding_model()
    embeddings = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    return embeddings.tolist()


def generate_single_embedding(text: str) -> List[float]:
    """Generate embedding for a single text string."""
    model = get_embedding_model()
    embedding = model.encode(text, show_progress_bar=False, convert_to_numpy=True)
    return embedding.tolist()
