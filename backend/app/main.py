from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine, get_db
from app.routers import conflicts, evaluation, knowledge, positions
from app.seed.seed_db import seed_knowledge_base
from app.services.embeddings import get_model_error, is_available


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        count = seed_knowledge_base(db)
        print(f"Knowledge base seeded: {count} entries")
    finally:
        db.close()

    if is_available():
        print("Embedding model loaded: all-MiniLM-L6-v2")
    else:
        print(f"WARNING: Embedding model unavailable — {get_model_error()}")

    yield


app = FastAPI(
    title="AlignBot API",
    description="Conflict detection, RAG suggestions, and resolution routing",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(positions.router)
app.include_router(conflicts.router)
app.include_router(knowledge.router)
app.include_router(evaluation.router)


@app.get("/escalated")
def list_escalated(db: Session = Depends(get_db)):
    from app.services.conflicts import conflict_to_dict, get_conflicts

    conflicts_list = get_conflicts(db, status="escalated")
    return [conflict_to_dict(c) for c in conflicts_list]


@app.get("/health")
def health():
    return {
        "status": "ok",
        "embeddings_available": is_available(),
        "embeddings_error": get_model_error(),
    }
