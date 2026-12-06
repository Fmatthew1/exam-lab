from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.quizes import Quiz
from app.models.users import User
from app.schemas.quizes import QuizCreate, QuizUpdate

def get_quiz_by_id(db: Session, quiz_id: int):
    return db.query(Quiz).filter(Quiz.id == quiz_id).first()

def get_all_quizes(db: Session, skip: int = 0, limit: int = 100, created_by: int | None = None):
    query = db.query(Quiz)
    if created_by is not None:
        query = query.filter(Quiz.created_by == created_by)
    return query.offset(skip).limit(limit).all()

def _check_teacher(db: Session, requester_id: int):
    requester = db.query(User).filter(User.id == requester_id).first()
    if not requester:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Requester not found")
    if requester.role != "teacher":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only teachers can create quizzes")
    return requester

def create_quiz(db: Session, quiz_data: QuizCreate):
    _check_teacher(db, quiz_data.created_by)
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
    requester = db.query(User).filter(User.id == requester_id).first()
    if not requester:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Requester not found")
    if requester.role != "teacher" or quiz.created_by != requester_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only update your own quiz")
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
    requester = db.query(User).filter(User.id == requester_id).first()
    if not requester:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Requester not found")
    if requester.role != "teacher" or quiz.created_by != requester_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only delete your own quiz")
    db.delete(quiz)
    db.commit()
    return quiz
