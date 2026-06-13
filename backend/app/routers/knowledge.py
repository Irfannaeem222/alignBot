from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import KnowledgeBaseEntry
from app.schemas import KnowledgeBaseEntryResponse

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.get("", response_model=list[KnowledgeBaseEntryResponse])
def list_knowledge(db: Session = Depends(get_db)):
    return db.query(KnowledgeBaseEntry).all()
