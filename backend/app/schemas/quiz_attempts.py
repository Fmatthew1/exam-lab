from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class QuizAttemptBase(BaseModel):
    user_id: int = Field(..., examples=[3])
    quiz_id: int = Field(..., examples=[1])
    total_questions: int = Field(..., examples=[10])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "user_id": 3,
                    "quiz_id": 1,
                    "total_questions": 10
                }
            ]
        }
    )

class QuizAttemptCreate(QuizAttemptBase):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "user_id": 3,
                    "quiz_id": 1,
                    "total_questions": 10
                }
            ]
        }
    )

class QuizAttemptView(QuizAttemptBase):
    id: int = Field(..., examples=[1])
    score: int = Field(..., examples=[7])
    completed_at: Optional[datetime] = Field(None, examples=["2026-12-06T14:00:00"])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "user_id": 3,
                    "quiz_id": 1,
                    "score": 7,
                    "total_questions": 10,
                    "completed_at": "2026-12-06T14:00:00"
                }
            ]
        }
  )
