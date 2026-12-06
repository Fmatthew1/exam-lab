from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from sqlalchemy.sql import func
from app.models.quiz_attempts import QuizAttempt
from app.models.quizes import Quiz
from app.models.users import User
from app.schemas.quiz_attempts import QuizAttemptCreate

def get_attempt_by_id(db: Session, attempt_id: int):
    return db.query(QuizAttempt).filter(QuizAttempt.id == attempt_id).first()

def get_attempts_by_user(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    return db.query(QuizAttempt).filter(QuizAttempt.user_id == user_id).offset(skip).limit(limit).all()

def get_attempts_by_quiz(db: Session, quiz_id: int, skip: int = 0, limit: int = 100):
    return db.query(QuizAttempt).filter(QuizAttempt.quiz_id == quiz_id).offset(skip).limit(limit).all()

def create_attempt(db: Session, attempt_data: QuizAttemptCreate, requester_id: int):
    # Only student can start attempt for themselves, or teacher can view
    requester = db.query(User).filter(User.id == requester_id).first()
    if not requester:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Requester not found")
    if requester.role != "student" or attempt_data.user_id != requester_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Students can only start their own attempt")
    quiz = db.query(Quiz).filter(Quiz.id == attempt_data.quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found")
    new_attempt = QuizAttempt(
        user_id=attempt_data.user_id,
        quiz_id=attempt_data.quiz_id,
        score=0,
        total_questions=attempt_data.total_questions
    )
    db.add(new_attempt)
    db.commit()
    db.refresh(new_attempt)
    return new_attempt

def finish_attempt(db: Session, attempt_id: int, requester_id: int):
    attempt = get_attempt_by_id(db, attempt_id)
    if not attempt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attempt not found")
    if attempt.user_id != requester_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only finish your own attempt")
    # Score = count of correct student_answers
    from app.models.student_answers import StudentAnswer
    correct_count = db.query(StudentAnswer).filter(
        StudentAnswer.attempt_id == attempt_id,
        StudentAnswer.is_correct == True
    ).count()
    attempt.score = correct_count
    attempt.completed_at = func.now()
    db.commit()
    db.refresh(attempt)
    return attempt
