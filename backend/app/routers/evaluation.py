from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.evaluation import build_evaluation_report, run_detection_evaluation

router = APIRouter(prefix="/evaluation", tags=["evaluation"])


@router.get("/report")
def evaluation_report(db: Session = Depends(get_db)):
    return build_evaluation_report(db)


@router.get("/detection")
def detection_evaluation(db: Session = Depends(get_db)):
    return run_detection_evaluation(db)
