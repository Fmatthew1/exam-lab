from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.db.database import get_db
from app.schemas.student_answers import StudentAnswerCreate, StudentAnswerView
from app.services import student_answers as answer_service

router = APIRouter(prefix="/student-answers", tags=["StudentAnswers"])

@router.post("/", response_model=StudentAnswerView, status_code=201)
def submit_answer(
    answer_data: StudentAnswerCreate,
    requester_id: int = Query(..., examples=[3]),
    db: Session = Depends(get_db)
):
    return answer_service.submit_answer(db, answer_data, requester_id)

@router.get("/attempt/{attempt_id}", response_model=list[StudentAnswerView])
def list_answers_for_attempt(
    attempt_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return answer_service.get_answers_by_attempt(db, attempt_id, skip=skip, limit=limit)
