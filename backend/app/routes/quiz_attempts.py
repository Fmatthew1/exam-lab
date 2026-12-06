from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.db.database import get_db
from app.schemas.quiz_attempts import QuizAttemptCreate, QuizAttemptView
from app.services import quiz_attempts as attempt_service

router = APIRouter(prefix="/quiz-attempts", tags=["QuizAttempts"])

@router.post("/", response_model=QuizAttemptView, status_code=201)
def create_attempt(
    attempt_data: QuizAttemptCreate,
    requester_id: int = Query(..., examples=[3]),
    db: Session = Depends(get_db)
):
    return attempt_service.create_attempt(db, attempt_data, requester_id)

@router.get("/user/{user_id}", response_model=list[QuizAttemptView])
def list_attempts_by_user(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return attempt_service.get_attempts_by_user(db, user_id, skip=skip, limit=limit)

@router.get("/quiz/{quiz_id}", response_model=list[QuizAttemptView])
def list_attempts_by_quiz(
    quiz_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return attempt_service.get_attempts_by_quiz(db, quiz_id, skip=skip, limit=limit)

@router.post("/{attempt_id}/finish", response_model=QuizAttemptView)
def finish_attempt(
    attempt_id: int,
    requester_id: int = Query(..., examples=[3]),
    db: Session = Depends(get_db)
):
    return attempt_service.finish_attempt(db, attempt_id, requester_id)
