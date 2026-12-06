from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.student_answers import StudentAnswer
from app.models.answer_options import AnswerOption
from app.models.quiz_attempts import QuizAttempt
from app.models.questions import Question
from app.schemas.student_answers import StudentAnswerCreate

def get_answers_by_attempt(db: Session, attempt_id: int, skip: int = 0, limit: int = 100):
    return db.query(StudentAnswer).filter(StudentAnswer.attempt_id == attempt_id).offset(skip).limit(limit).all()

def submit_answer(db: Session, answer_data: StudentAnswerCreate, requester_id: int):
    # 1. Attempt exists and belongs to requester
    attempt = db.query(QuizAttempt).filter(QuizAttempt.id == answer_data.attempt_id).first()
    if not attempt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attempt not found")
    if attempt.user_id != requester_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only answer your own attempt")

    # 2. Question exists and belongs to this attempt's quiz
    question = db.query(Question).filter(Question.id == answer_data.question_id).first()
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")
    if question.quiz_id != attempt.quiz_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Question does not belong to this quiz")

    # 3. Option exists and belongs to this question
    option = db.query(AnswerOption).filter(AnswerOption.id == answer_data.selected_option_id).first()
    if not option:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Option not found")
    if option.question_id != answer_data.question_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Option does not belong to this question")

    # 4. If already answered, update it (because of UniqueConstraint)
    existing = db.query(StudentAnswer).filter(
        StudentAnswer.attempt_id == answer_data.attempt_id,
        StudentAnswer.question_id == answer_data.question_id
    ).first()
    if existing:
        existing.selected_option_id = answer_data.selected_option_id
        existing.is_correct = option.is_correct
        db.commit()
        db.refresh(existing)
        return existing

    # 5. Create new - is_correct comes from option, not from student
    new_answer = StudentAnswer(
        attempt_id=answer_data.attempt_id,
        question_id=answer_data.question_id,
        selected_option_id=answer_data.selected_option_id,
        is_correct=option.is_correct
    )
    db.add(new_answer)
    db.commit()
    db.refresh(new_answer)
    return new_answer
