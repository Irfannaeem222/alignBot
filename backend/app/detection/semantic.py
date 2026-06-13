"""Semantic conflict detection using sentence embeddings."""

from dataclasses import dataclass
from typing import Optional

from app.services.embeddings import cosine_similarity, encode

# Same element with low similarity = semantic conflict
SIMILARITY_THRESHOLD = 0.65
HIGH_DIVERGENCE = 0.45
MEDIUM_DIVERGENCE = 0.55

CONTRADICTING_PAIRS = [
    ("wall-mounted", "floor-standing"),
    ("internal", "external"),
    ("natural", "mechanical"),
    ("single", "dual"),
    ("surface", "basement"),
    ("solid", "perforated"),
    ("retain", "modify"),
    ("no internal", "internal insulation"),
]


@dataclass
class SemanticDetectionResult:
    is_conflict: bool
    divergence_score: Optional[float] = None
    severity: Optional[str] = None
    similarity: Optional[float] = None
    reason: Optional[str] = None


def _severity_from_divergence(divergence: float) -> str:
    if divergence >= HIGH_DIVERGENCE:
        return "High"
    if divergence >= MEDIUM_DIVERGENCE:
        return "Medium"
    return "Low"


def _has_contradicting_attributes(text_a: str, text_b: str) -> bool:
    lower_a = text_a.lower()
    lower_b = text_b.lower()
    for term_a, term_b in CONTRADICTING_PAIRS:
        if (term_a in lower_a and term_b in lower_b) or (
            term_b in lower_a and term_a in lower_b
        ):
            return True
    return False


def detect_semantic_conflict(text_a: str, text_b: str) -> SemanticDetectionResult:
    """Detect meaning-based conflicts via embedding similarity."""
    embeddings = encode([text_a, text_b])
    similarity = cosine_similarity(embeddings[0], embeddings[1])
    divergence = 1.0 - similarity

    has_contradiction = _has_contradicting_attributes(text_a, text_b)

    if similarity < SIMILARITY_THRESHOLD or (
        has_contradiction and similarity < 0.85
    ):
        return SemanticDetectionResult(
            is_conflict=True,
            divergence_score=round(divergence, 4),
            severity=_severity_from_divergence(divergence),
            similarity=round(similarity, 4),
            reason=(
                f"Semantic divergence {divergence:.2f} (similarity {similarity:.2f})"
                + (" with contradicting attributes" if has_contradiction else "")
            ),
        )

    return SemanticDetectionResult(
        is_conflict=False,
        divergence_score=round(divergence, 4),
        similarity=round(similarity, 4),
    )
