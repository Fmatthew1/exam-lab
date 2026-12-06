from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from app.core.db.database import get_db
from app.schemas.quizes import QuizCreate, QuizUpdate, QuizListView, QuizDetailView, QuizTakeView
from app.services import quizes as quiz_service

router = APIRouter(prefix="/quizes", tags=["Quizes"])

@router.post("/", response_model=QuizDetailView, status_code=201)
def create_quiz(quiz_data: QuizCreate, db: Session = Depends(get_db)):
    return quiz_service.create_quiz(db, quiz_data)

@router.get("/", response_model=list[QuizListView])
def list_quizes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    created_by: Optional[int] = Query(None, examples=[2]),
    db: Session = Depends(get_db)
):
    return quiz_service.get_all_quizes(db, skip=skip, limit=limit, created_by=created_by)

@router.get("/{quiz_id}", response_model=QuizDetailView)
def get_one_quiz(quiz_id: int, db: Session = Depends(get_db)):
    quiz = quiz_service.get_quiz_by_id(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found")
    return quiz

@router.get("/{quiz_id}/take", response_model=QuizTakeView)
def take_quiz(quiz_id: int, db: Session = Depends(get_db)):
    quiz = quiz_service.get_quiz_by_id(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found")
    return quiz

@router.put("/{quiz_id}", response_model=QuizDetailView)
def update_one_quiz(
    quiz_id: int,
    quiz_data: QuizUpdate,
    requester_id: int = Query(..., examples=[2]),
    db: Session = Depends(get_db)
):
    return quiz_service.update_quiz(db, quiz_id, quiz_data, requester_id)

@router.delete("/{quiz_id}")
def delete_one_quiz(
    quiz_id: int,
    requester_id: int = Query(..., examples=[2]),
    db: Session = Depends(get_db)
):
    quiz_service.delete_quiz(db, quiz_id, requester_id)
    return {"message": "Quiz deleted successfully"}
