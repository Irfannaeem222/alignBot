from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class PositionSubmit(BaseModel):
    role: str
    element: str
    domain: str
    text: str


class PositionResponse(BaseModel):
    id: str
    role: str
    element: str
    domain: str
    text: str
    created_at: datetime
    conflict_detected: bool = False
    conflict_id: Optional[str] = None
    detection_method: Optional[str] = None
    divergence_score: Optional[float] = None
    severity: Optional[str] = None

    model_config = {"from_attributes": True}


class SuggestionResponse(BaseModel):
    id: str
    conflict_id: str
    text: str
    source: str
    author_role: Optional[str] = None
    retrieved_from: Optional[str] = None
    similarity_score: Optional[float] = None
    agreed_by: list[str] = []

    model_config = {"from_attributes": True}


class ConflictResponse(BaseModel):
    id: str
    element: str
    domain: str
    position_a: dict
    position_b: dict
    detection_method: str
    divergence_score: Optional[float] = None
    severity: str
    status: str
    chosen_resolution: Optional[str] = None
    chosen_by_role: Optional[str] = None
    resolution_source: Optional[str] = None
    suggestions: list[SuggestionResponse] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class StakeholderSuggestionCreate(BaseModel):
    role: str
    text: str


class AgreeRequest(BaseModel):
    role: str
    suggestion_id: Optional[str] = None
    resolution_text: Optional[str] = None


class DisagreeRequest(BaseModel):
    role: str
    reason: Optional[str] = None


class DecideRequest(BaseModel):
    resolution_text: str


class KnowledgeBaseEntryResponse(BaseModel):
    id: str
    title: str
    conflict_type: str
    resolution_text: str
    source: str
    is_mock: str

    model_config = {"from_attributes": True}


class DetectionLogEntry(BaseModel):
    conflict_id: str
    element: str
    detection_method: str
    divergence_score: Optional[float] = None
    severity: str
    position_a_role: str
    position_b_role: str


class EvaluationReport(BaseModel):
    detection_logs: list[DetectionLogEntry]
    total_conflicts: int
    by_method: dict[str, int]
    by_severity: dict[str, int]
    by_status: dict[str, int]
    role_flag_counts: dict[str, int]
    retrieval_logs: list[dict]
