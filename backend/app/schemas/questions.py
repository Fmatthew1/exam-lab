from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class QuestionBase(BaseModel):
    quiz_id: int = Field(..., examples=[1])
    question_text: str = Field(..., max_length=500, examples=["What is 2 + 2?"])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "quiz_id": 1,
                    "question_text": "What is 2 + 2?"
                }
            ]
        }
    )

class QuestionCreate(QuestionBase):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "quiz_id": 1,
                    "question_text": "What is 2 + 2?"
                }
            ]
        }
    )

class QuestionUpdate(BaseModel):
    question_text: Optional[str] = Field(None, max_length=500, examples=["What is 3 + 3?"])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "question_text": "What is 3 + 3?"
                }
            ]
        }
    )

class QuestionView(QuestionBase):
    id: int = Field(..., examples=[1])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "quiz_id": 1,
                    "question_text": "What is 2 + 2?"
                }
            ]
        }
  )
