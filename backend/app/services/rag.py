"""RAG-based suggestion generation from knowledge base."""

from dataclasses import dataclass

import numpy as np
from sqlalchemy.orm import Session

from app.models import KnowledgeBaseEntry
from app.services.embeddings import cosine_similarity, encode

TOP_K = 3


@dataclass
class RetrievedEntry:
    entry: KnowledgeBaseEntry
    similarity: float


@dataclass
class AISuggestion:
    text: str
    retrieved_from: str
    similarity_score: float


def _embed_kb_entries(entries: list[KnowledgeBaseEntry]) -> np.ndarray:
    texts = [
        f"{e.title}. {e.conflict_type}. {e.resolution_text}" for e in entries
    ]
    return encode(texts)


def retrieve_relevant_entries(
    db: Session, query_text: str, top_k: int = TOP_K
) -> list[RetrievedEntry]:
    entries = db.query(KnowledgeBaseEntry).all()
    if not entries:
        return []

    query_embedding = encode([query_text])[0]
    kb_embeddings = _embed_kb_entries(entries)

    scored = []
    for entry, emb in zip(entries, kb_embeddings):
        sim = cosine_similarity(query_embedding, emb)
        scored.append(RetrievedEntry(entry=entry, similarity=sim))

    scored.sort(key=lambda x: x.similarity, reverse=True)
    return scored[:top_k]


def generate_ai_suggestions(
    db: Session,
    element: str,
    position_a_text: str,
    position_b_text: str,
    top_k: int = TOP_K,
) -> list[AISuggestion]:
    """
    Retrieve top-k KB entries and produce 2-3 grounded suggestions.
    No LLM — suggestions are phrased directly from retrieved resolution_text.
    """
    query = (
        f"Conflict on {element}: "
        f"Position A: {position_a_text}. "
        f"Position B: {position_b_text}."
    )
    retrieved = retrieve_relevant_entries(db, query, top_k=top_k)

    if not retrieved:
        return [
            AISuggestion(
                text="No relevant knowledge base entry found for this conflict. "
                "Please propose a stakeholder resolution or consult project documentation.",
                retrieved_from="none",
                similarity_score=0.0,
            )
        ]

    suggestions: list[AISuggestion] = []
    min_similarity = 0.25

    for item in retrieved:
        if item.similarity < min_similarity:
            continue
        entry = item.entry
        text = (
            f"Based on '{entry.title}' ({entry.source}): "
            f"{entry.resolution_text}"
        )
        suggestions.append(
            AISuggestion(
                text=text,
                retrieved_from=f"{entry.id}: {entry.title}",
                similarity_score=round(item.similarity, 4),
            )
        )

    if not suggestions:
        return [
            AISuggestion(
                text="No sufficiently relevant knowledge base entry found "
                f"(best match similarity: {retrieved[0].similarity:.2f}). "
                "Please propose a stakeholder resolution.",
                retrieved_from=f"{retrieved[0].entry.id}: {retrieved[0].entry.title}",
                similarity_score=round(retrieved[0].similarity, 4),
            )
        ]

    return suggestions[:3]
