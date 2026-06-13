from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import (
    AgreeRequest,
    ConflictResponse,
    DecideRequest,
    DisagreeRequest,
    StakeholderSuggestionCreate,
    SuggestionResponse,
)
from app.services.conflicts import (
    add_stakeholder_suggestion,
    agree_to_resolution,
    choose_resolution,
    conflict_to_dict,
    disagree_with_resolution,
    get_conflict,
    get_conflicts,
    project_owner_decide,
)

router = APIRouter(prefix="/conflicts", tags=["conflicts"])


def _to_response(conflict) -> ConflictResponse:
    return ConflictResponse(**conflict_to_dict(conflict))


@router.get("", response_model=list[ConflictResponse])
def list_conflicts(
    status: str | None = None,
    role: str | None = None,
    db: Session = Depends(get_db),
):
    conflicts = get_conflicts(db, status=status, role=role)
    return [_to_response(c) for c in conflicts]


@router.get("/{conflict_id}", response_model=ConflictResponse)
def get_conflict_detail(conflict_id: str, db: Session = Depends(get_db)):
    conflict = get_conflict(db, conflict_id)
    if not conflict:
        raise HTTPException(status_code=404, detail="Conflict not found")
    return _to_response(conflict)


@router.post("/{conflict_id}/suggestions", response_model=SuggestionResponse)
def propose_suggestion(
    conflict_id: str,
    payload: StakeholderSuggestionCreate,
    db: Session = Depends(get_db),
):
    suggestion = add_stakeholder_suggestion(
        db, conflict_id, payload.role, payload.text
    )
    if not suggestion:
        raise HTTPException(status_code=400, detail="Cannot add suggestion")
    import json
    agreed = json.loads(suggestion.agreed_by or "[]")
    return SuggestionResponse(
        id=suggestion.id,
        conflict_id=suggestion.conflict_id,
        text=suggestion.text,
        source=suggestion.source,
        author_role=suggestion.author_role,
        retrieved_from=suggestion.retrieved_from,
        similarity_score=suggestion.similarity_score,
        agreed_by=agreed,
    )


@router.post("/{conflict_id}/choose", response_model=ConflictResponse)
def choose_conflict_resolution(
    conflict_id: str,
    payload: AgreeRequest,
    db: Session = Depends(get_db),
):
    conflict = choose_resolution(
        db,
        conflict_id,
        payload.role,
        suggestion_id=payload.suggestion_id,
        resolution_text=payload.resolution_text,
    )
    if not conflict:
        raise HTTPException(status_code=400, detail="Cannot choose resolution")
    return _to_response(conflict)


@router.post("/{conflict_id}/agree", response_model=ConflictResponse)
def agree_conflict(
    conflict_id: str,
    payload: AgreeRequest,
    db: Session = Depends(get_db),
):
    conflict = agree_to_resolution(
        db,
        conflict_id,
        payload.role,
        suggestion_id=payload.suggestion_id,
        resolution_text=payload.resolution_text,
    )
    if not conflict:
        raise HTTPException(status_code=400, detail="Cannot agree to resolution")
    return _to_response(conflict)


@router.post("/{conflict_id}/disagree", response_model=ConflictResponse)
def disagree_conflict(
    conflict_id: str,
    payload: DisagreeRequest,
    db: Session = Depends(get_db),
):
    conflict = disagree_with_resolution(
        db, conflict_id, payload.role, payload.reason
    )
    if not conflict:
        raise HTTPException(status_code=400, detail="Cannot disagree")
    return _to_response(conflict)


@router.post("/{conflict_id}/decide", response_model=ConflictResponse)
def decide_conflict(
    conflict_id: str,
    payload: DecideRequest,
    db: Session = Depends(get_db),
):
    conflict = project_owner_decide(db, conflict_id, payload.resolution_text)
    if not conflict:
        raise HTTPException(status_code=400, detail="Cannot decide on conflict")
    return _to_response(conflict)
