from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class QuizBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, examples=["Basic Maths - Addition"])
    description: Optional[str] = Field(None, examples=["Test for JSS1 students on addition and subtraction"])
    created_by: int = Field(..., examples=[2])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "title": "Basic Maths - Addition",
                    "description": "Test for JSS1 students on addition and subtraction",
                    "created_by": 2
                }
            ]
        }
    )

class QuizCreate(QuizBase):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "title": "Basic Maths - Addition",
                    "description": "Test for JSS1 students on addition and subtraction",
                    "created_by": 2
                }
            ]
        }
    )

class QuizUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200, examples=["Basic Maths - Updated"])
    description: Optional[str] = Field(None, examples=["Updated description for JSS1"])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "title": "Basic Maths - Updated",
                    "description": "Updated description for JSS1"
                }
            ]
        }
    )

class QuizListView(BaseModel):
    id: int = Field(..., examples=[1])
    title: str = Field(..., examples=["Basic Maths - Addition"])
    description: Optional[str] = Field(None, examples=["Test for JSS1 students"])
    created_by: int = Field(..., examples=[2])
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "title": "Basic Maths - Addition",
                    "description": "Test for JSS1 students",
                    "created_by": 2,
                    "created_at": "2026-01-01T10:00:00"
                }
            ]
        }
    )

class QuizDetailView(QuizListView):
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "title": "Basic Maths - Addition",
                    "description": "Test for JSS1 students",
                    "created_by": 2,
                    "created_at": "2026-01-01T10:00:00",
                    "updated_at": "2026-01-01T10:00:00"
                }
            ]
        }
    )

class QuizTakeView(BaseModel):
    id: int = Field(..., examples=[1])
    title: str = Field(..., examples=["Basic Maths - Addition"])
    description: Optional[str] = Field(None, examples=["Test for JSS1 students"])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "title": "Basic Maths -
