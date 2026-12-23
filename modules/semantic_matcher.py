from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer


# Lightweight pretrained sentence embedding model.
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def load_semantic_model():
    """
    Load the semantic model only once.

    The first execution downloads the model.
    Later executions reuse the cached model.
    """

    print("Loading semantic matching model...")

    model = SentenceTransformer(MODEL_NAME)

    print("Semantic model loaded successfully.")

    return model


def semantic_similarity(text1, text2, model=None):
    """
    Calculate semantic similarity between two clauses.

    Returns a similarity score between 0 and 100.
    """

    if not text1 or not text2:
        return 0.0

    text1 = text1.strip()
    text2 = text2.strip()

    if not text1 or not text2:
        return 0.0

    if model is None:
        model = load_semantic_model()

    embeddings = model.encode(
        [text1, text2],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    # Normalized embeddings allow cosine similarity
    # to be calculated using the dot product.
    score = float(np.dot(embeddings[0], embeddings[1]))

    # Convert cosine similarity into a 0–100 score.
    score = max(0.0, min(100.0, score * 100))

    return round(score, 2)