from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.db.database import get_db
from app.schemas.answer_options import AnswerOptionCreate, AnswerOptionUpdate, AnswerOptionView
from app.services import answer_options as option_service

router = APIRouter(prefix="/answer-options", tags=["AnswerOptions"])

@router.post("/", response_model=AnswerOptionView, status_code=201)
def create_option(
    option_data: AnswerOptionCreate,
    requester_id: int = Query(..., examples=[2]),
    db: Session = Depends(get_db)
):
    return option_service.create_option(db, option_data, requester_id)

@router.get("/question/{question_id}", response_model=list[AnswerOptionView])
def list_options_for_question(
    question_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return option_service.get_options_by_question(db, question_id, skip=skip, limit=limit)

@router.put("/{option_id}", response_model=AnswerOptionView)
def update_one_option(
    option_id: int,
    option_data: AnswerOptionUpdate,
    requester_id: int = Query(..., examples=[2]),
    db: Session = Depends(get_db)
):
    return option_service.update_option(db, option_id, option_data, requester_id)

@router.delete("/{option_id}")
def delete_one_option(
    option_id: int,
    requester_id: int = Query(..., examples=[2]),
    db: Session = Depends(get_db)
):
    option_service.delete_option(db, option_id, requester_id)
    return {"message": "Option deleted successfully"}
