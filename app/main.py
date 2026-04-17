from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.models.models import Base
from app.repositories.moderation_repository import ModerationRepository
from app.schemas.schemas import CheckDetailsResponse, CheckRequest, CheckResponse
from app.services.moderation_service import ModerationService

DATABASE_URL = "sqlite:///./moderation.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Python Content Moderation", version="1.0.0")
service = ModerationService()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.exception_handler(ValueError)
async def value_error_handler(_, exc: ValueError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/v1/moderation/engines")
def engines():
    return [{"id": "procedural"}, {"id": "oop"}]


@app.get("/api/v1/moderation/rules")
def rules():
    return service.rule_names()


@app.post("/api/v1/moderation/check", response_model=CheckResponse)
def check_text(payload: CheckRequest, db: Session = Depends(get_db)):
    result = service.check(payload.text, payload.engine_type)
    repo = ModerationRepository(db)
    entry, _rule_hits = repo.create_check(payload.text, payload.engine_type, result)
    return CheckResponse(
        id=entry.id,
        status=entry.status,
        engine_type=entry.engine_type,
        confidence=entry.confidence,
        matched_rules=result.matched_rules,
        explanation=entry.explanation,
        created_at=entry.created_at,
    )


@app.get("/api/v1/moderation/checks")
def list_checks(db: Session = Depends(get_db)):
    repo = ModerationRepository(db)
    return repo.list_checks()


@app.get("/api/v1/moderation/checks/{check_id}", response_model=CheckDetailsResponse)
def get_check(check_id: int, db: Session = Depends(get_db)):
    repo = ModerationRepository(db)
    check_data = repo.get_check(check_id)
    if not check_data:
        raise HTTPException(status_code=404, detail="check not found")
    return check_data
