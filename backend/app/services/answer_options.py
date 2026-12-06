from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.answer_options import AnswerOption
from app.models.questions import Question
from app.models.quizes import Quiz
from app.models.users import User
from app.schemas.answer_options import AnswerOptionCreate, AnswerOptionUpdate

def get_option_by_id(db: Session, option_id: int):
    return db.query(AnswerOption).filter(AnswerOption.id == option_id).first()

def get_options_by_question(db: Session, question_id: int, skip: int = 0, limit: int = 100):
    return db.query(AnswerOption).filter(AnswerOption.question_id == question_id).offset(skip).limit(limit).all()

def _check_can_edit_quiz_by_question(db: Session, question_id: int, requester_id: int):
    # 1. Question exists?
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")
    # 2. Quiz exists?
    quiz = db.query(Quiz).filter(Quiz.id == question.quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found")
    # 3. Requester exists?
    requester = db.query(User).filter(User.id == requester_id).first()
    if not requester:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Requester not found")
    # 4. Only teacher owner can edit
    if requester.role != "teacher" or quiz.created_by != requester_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only edit your own quiz")
    return question

def _set_only_one_correct(db: Session, question_id: int, correct_option_id: int):
    # Set all other options for this question to False
    db.query(AnswerOption).filter(
        AnswerOption.question_id == question_id,
        AnswerOption.id != correct_option_id
    ).update({"is_correct": False})

def create_option(db: Session, option_data: AnswerOptionCreate, requester_id: int):
    _check_can_edit_quiz_by_question(db, option_data.question_id, requester_id)
    new_option = AnswerOption(
        question_id=option_data.question_id,
        option_text=option_data.option_text,
        is_correct=option_data.is_correct
    )
    db.add(new_option)
    db.flush()  # get new_option.id without committing yet

    # If this new option is correct, unmark all others
    if new_option.is_correct:
        _set_only_one_correct(db, new_option.question_id, new_option.id)

    db.commit()
    db.refresh(new_option)
    return new_option

def update_option(db: Session, option_id: int, option_data: AnswerOptionUpdate, requester_id: int):
    option = get_option_by_id(db, option_id)
    if not option:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Option not found")
    _check_can_edit_quiz_by_question(db, option.question_id, requester_id)
    data = option_data.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(option, key, value)

    # If this option is now marked correct, unmark all others
    if data.get("is_correct") is True:
        _set_only_one_correct(db, option.question_id, option.id)

    db.commit()
    db.refresh(option)
    return option

def delete_option(db: Session, option_id: int, requester_id: int):
    option = get_option_by_id(db, option_id)
    if not option:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Option not found")
    _check_can_edit_quiz_by_question(db, option.question_id, requester_id)
    db.delete(option)
    db.commit()
    return option
