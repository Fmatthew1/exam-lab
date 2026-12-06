from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.questions import Question
from app.models.quizes import Quiz
from app.models.users import User
from app.schemas.questions import QuestionCreate, QuestionUpdate

def get_question_by_id(db: Session, question_id: int):
    return db.query(Question).filter(Question.id == question_id).first()

def get_questions_by_quiz(db: Session, quiz_id: int, skip: int = 0, limit: int = 100):
    return db.query(Question).filter(Question.quiz_id == quiz_id).offset(skip).limit(limit).all()

def _check_can_edit_quiz(db: Session, quiz_id: int, requester_id: int):
    # 1. Quiz exists?
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found")
    # 2. Requester exists?
    requester = db.query(User).filter(User.id == requester_id).first()
    if not requester:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Requester not found")
      
    # 3. Only teacher owner can edit
    if requester.role != "teacher" or quiz.created_by != requester_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only edit your own quiz")
    return quiz

def create_question(db: Session, question_data: QuestionCreate, requester_id: int):
    _check_can_edit_quiz(db, question_data.quiz_id, requester_id)
    new_question = Question(
        quiz_id=question_data.quiz_id,
        question_text=question_data.question_text
    )
    db.add(new_question)
    db.commit()
    db.refresh(new_question)
    return new_question

def update_question(db: Session, question_id: int, question_data: QuestionUpdate, requester_id: int):
    question = get_question_by_id(db, question_id)
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")
    _check_can_edit_quiz(db, question.quiz_id, requester_id)
    data = question_data.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(question, key, value)
    db.commit()
    db.refresh(question)
    return question

def delete_question(db: Session, question_id: int, requester_id: int):
    question = get_question_by_id(db, question_id)
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")
    _check_can_edit_quiz(db, question.quiz_id, requester_id)
    db.delete(question)
    db.commit()
    return question
