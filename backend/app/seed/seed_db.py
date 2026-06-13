"""Seed knowledge base and optionally load mock positions."""

from sqlalchemy.orm import Session

from app.models import KnowledgeBaseEntry, Position
from app.seed.loader import load_knowledge_base, load_mock_positions


def seed_knowledge_base(db: Session) -> int:
    existing = db.query(KnowledgeBaseEntry).count()
    if existing > 0:
        return existing

    entries = load_knowledge_base()
    for item in entries:
        db.add(
            KnowledgeBaseEntry(
                id=item["id"],
                title=item["title"],
                conflict_type=item["conflict_type"],
                resolution_text=item["resolution_text"],
                source=item["source"],
                is_mock=item.get("is_mock", "true"),
            )
        )
    db.commit()
    return len(entries)


def seed_mock_positions(db: Session, limit: int | None = None) -> int:
    """Load mock positions without triggering detection (for manual testing)."""
    positions = load_mock_positions()
    if limit:
        positions = positions[:limit]

    count = 0
    for item in positions:
        existing = (
            db.query(Position)
            .filter(
                Position.element == item["element"],
                Position.role == item["role_a"],
            )
            .first()
        )
        if existing:
            continue
        db.add(
            Position(
                role=item["role_a"],
                element=item["element"],
                domain=item["domain"],
                text=item["text_a"],
            )
        )
        db.add(
            Position(
                role=item["role_b"],
                element=item["element"],
                domain=item["domain"],
                text=item["text_b"],
            )
        )
        count += 2

    db.commit()
    return count
