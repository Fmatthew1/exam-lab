from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class AnswerOptionBase(BaseModel):
    question_id: int = Field(..., examples=[1])
    option_text: str = Field(..., max_length=255, examples=["4"])
    is_correct: bool = Field(default=False, examples=[True])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "question_id": 1,
                    "option_text": "4",
                    "is_correct": True
                }
            ]
        }
    )

class AnswerOptionCreate(AnswerOptionBase):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "question_id": 1,
                    "option_text": "4",
                    "is_correct": True
                }
            ]
        }
    )

class AnswerOptionUpdate(BaseModel):
    option_text: Optional[str] = Field(None, max_length=255, examples=["5"])
    is_correct: Optional[bool] = Field(None, examples=[False])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "option_text": "5",
                    "is_correct": False
                }
            ]
        }
    )

class AnswerOptionView(AnswerOptionBase):
    id: int = Field(..., examples=[1])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "question_id": 1,
                    "option_text": "4",
                    "is_correct": True
                }
            ]
        }
    )
