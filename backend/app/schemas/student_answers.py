from pydantic import BaseModel, Field, ConfigDict

class StudentAnswerBase(BaseModel):
    attempt_id: int = Field(..., examples=[1])
    question_id: int = Field(..., examples=[1])
    selected_option_id: int = Field(..., examples=[2])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "attempt_id": 1,
                    "question_id": 1,
                    "selected_option_id": 2
                }
            ]
        }
    )

class StudentAnswerCreate(StudentAnswerBase):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "attempt_id": 1,
                    "question_id": 1,
                    "selected_option_id": 2
                }
            ]
        }
    )

class StudentAnswerView(StudentAnswerBase):
    id: int = Field(..., examples=[1])
    is_correct: bool = Field(..., examples=[True])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "attempt_id": 1,
                    "question_id": 1,
                    "selected_option_id": 2,
                    "is_correct": True
                }
            ]
        }
)
