from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import PositionResponse, PositionSubmit
from app.services.conflicts import submit_position
from app.services.embeddings import get_model_error, is_available

router = APIRouter(prefix="/positions", tags=["positions"])


@router.post("", response_model=PositionResponse)
def create_position(payload: PositionSubmit, db: Session = Depends(get_db)):
    if not is_available():
        raise HTTPException(
            status_code=503,
            detail=f"Embedding model unavailable: {get_model_error()}",
        )
    result = submit_position(
        db, role=payload.role, element=payload.element,
        domain=payload.domain, text=payload.text,
    )
    return PositionResponse(**result)
