from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.db.database import get_db
from app.schemas.questions import QuestionCreate, QuestionUpdate, QuestionView
from app.services import questions as question_service

router = APIRouter(prefix="/questions", tags=["Questions"])

@router.post("/", response_model=QuestionView, status_code=201)
def create_question(
    question_data: QuestionCreate,
    requester_id: int = Query(..., examples=[2]),
    db: Session = Depends(get_db)
):
    return question_service.create_question(db, question_data, requester_id)

@router.get("/quiz/{quiz_id}", response_model=list[QuestionView])
def list_questions_for_quiz(
    quiz_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return question_service.get_questions_by_quiz(db, quiz_id, skip=skip, limit=limit)

@router.put("/{question_id}", response_model=QuestionView)
def update_one_question(
    question_id: int,
    question_data: QuestionUpdate,
    requester_id: int = Query(..., examples=[2]),
    db: Session = Depends(get_db)
):
    return question_service.update_question(db, question_id, question_data, requester_id)

@router.delete("/{question_id}")
def delete_one_question(
    question_id: int,
    requester_id: int = Query(..., examples=[2]),
    db: Session = Depends(get_db)
):
    question_service.delete_question(db, question_id, requester_id)
    return {"message": "Question deleted successfully"}
