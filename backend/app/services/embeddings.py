"""Lazy-loaded sentence-transformers embedding service."""

from functools import lru_cache

import numpy as np

MODEL_NAME = "all-MiniLM-L6-v2"

_model = None
_model_error: str | None = None


def _load_model():
    global _model, _model_error
    if _model is not None or _model_error is not None:
        return
    try:
        from sentence_transformers import SentenceTransformer

        _model = SentenceTransformer(MODEL_NAME)
    except Exception as exc:
        _model_error = str(exc)


def is_available() -> bool:
    _load_model()
    return _model is not None


def get_model_error() -> str | None:
    _load_model()
    return _model_error


def encode(texts: list[str]) -> np.ndarray:
    _load_model()
    if _model is None:
        raise RuntimeError(
            f"Embedding model unavailable: {_model_error}. "
            "Install sentence-transformers and ensure the model can download."
        )
    return _model.encode(texts, convert_to_numpy=True)


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))
