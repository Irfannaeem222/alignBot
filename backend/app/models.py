import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Position(Base):
    __tablename__ = "positions"

    id = Column(String, primary_key=True, default=_uuid)
    role = Column(String, nullable=False)
    element = Column(String, nullable=False)
    domain = Column(String, nullable=False)
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=_utcnow)


class Conflict(Base):
    __tablename__ = "conflicts"

    id = Column(String, primary_key=True, default=_uuid)
    element = Column(String, nullable=False)
    domain = Column(String, nullable=False)
    position_a_role = Column(String, nullable=False)
    position_a_text = Column(Text, nullable=False)
    position_b_role = Column(String, nullable=False)
    position_b_text = Column(Text, nullable=False)
    detection_method = Column(String, nullable=False)
    divergence_score = Column(Float, nullable=True)
    severity = Column(String, nullable=False)
    status = Column(String, default="open")
    chosen_resolution = Column(Text, nullable=True)
    chosen_by_role = Column(String, nullable=True)
    resolution_source = Column(String, nullable=True)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)

    suggestions = relationship(
        "Suggestion", back_populates="conflict", cascade="all, delete-orphan"
    )


class Suggestion(Base):
    __tablename__ = "suggestions"

    id = Column(String, primary_key=True, default=_uuid)
    conflict_id = Column(String, ForeignKey("conflicts.id"), nullable=False)
    text = Column(Text, nullable=False)
    source = Column(String, nullable=False)
    author_role = Column(String, nullable=True)
    retrieved_from = Column(String, nullable=True)
    similarity_score = Column(Float, nullable=True)
    agreed_by = Column(Text, default="[]")

    conflict = relationship("Conflict", back_populates="suggestions")


class KnowledgeBaseEntry(Base):
    __tablename__ = "knowledge_base"

    id = Column(String, primary_key=True, default=_uuid)
    title = Column(String, nullable=False)
    conflict_type = Column(String, nullable=False)
    resolution_text = Column(Text, nullable=False)
    source = Column(String, nullable=False)
    is_mock = Column(String, default="true")
