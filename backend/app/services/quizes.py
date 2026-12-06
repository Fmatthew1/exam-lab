from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional

from app.models.quizes import Quiz
from app.models.users import User
from app.schemas.quizes import QuizCreate, QuizUpdate

def get_quiz_by_id(db: Session, quiz_id: int):
    return db.query(Quiz).filter(Quiz.id == quiz_id).first()

def get_all_quizes(db: Session, skip: int = 0, limit: int = 100, created_by: Optional[int] = None):
    query = db.query(Quiz)
    if created_by:
        query = query.filter(Quiz.created_by == created_by)
    return query.offset(skip).limit(limit).all()

def create_quiz(db: Session, quiz_data: QuizCreate):
    # 1. Check creator exists
    creator = db.query(User).filter(User.id == quiz_data.created_by).first()
    if not creator:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Creator not found")

    # 2. Only teacher can create a quiz
    if creator.role != "teacher":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only teacher can create a quiz")

    # 3. Create Quiz model
    new_quiz = Quiz(
        title=quiz_data.title,
        description=quiz_data.description,
        created_by=quiz_data.created_by
    )
    db.add(new_quiz)
    db.commit()
    db.refresh(new_quiz)
    return new_quiz

def update_quiz(db: Session, quiz_id: int, quiz_data: QuizUpdate, requester_id: int):
    quiz = get_quiz_by_id(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found")

    # 1. Check requester exists
    requester = db.query(User).filter(User.id == requester_id).first()
    if not requester:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Requester not found")

    # 2. Only teacher can update
    if requester.role != "teacher":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only teacher can update a quiz")

    # 3. Only the teacher who created this quiz can update it
    if quiz.created_by != requester_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only update your own quiz")

    # 4. Only update fields that were actually sent (not None)
    data = quiz_data.model_dump(exclude_unset=True)

    for key, value in data.items():
        setattr(quiz, key, value)

    db.commit()
    db.refresh(quiz)
    return quiz

def delete_quiz(db: Session, quiz_id: int, requester_id: int):
    quiz = get_quiz_by_id(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found")

    # 1. Check requester exists
    requester = db.query(User).filter(User.id == requester_id).first()
    if not requester:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Requester not found")

    # 2. Only teacher can delete
    if requester.role != "teacher":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only teacher can delete a quiz")

    # 3. Only the teacher who created this quiz can delete it
    if quiz.created_by != requester_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only delete your own quiz")

    db.delete(quiz)
    db.commit()
    return quiz
