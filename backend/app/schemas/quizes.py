from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class QuizBase(BaseModel):
    title: str = Field(..., max_length=200, examples=["Basic Maths"])
    description: Optional[str] = Field(None, examples=["Addition and subtraction for beginners"])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "title": "Basic Maths",
                    "description": "Addition and subtraction for beginners"
                }
            ]
        }
    )

class QuizCreate(QuizBase):
    created_by: int = Field(..., examples=[2])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "title": "Basic Maths",
                    "description": "Addition and subtraction for beginners",
                    "created_by": 2
                }
            ]
        }
    )

class QuizUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200, examples=["Basic Maths - Updated"])
    description: Optional[str] = Field(None, examples=["Updated description"])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "title": "Basic Maths - Updated",
                    "description": "Updated description"
                }
            ]
        }
    )

class QuizListView(BaseModel):
    id: int = Field(..., examples=[1])
    title: str = Field(..., examples=["Basic Maths"])
    description: Optional[str] = Field(None, examples=["Addition and subtraction"])
    created_by: int = Field(..., examples=[2])
    created_at: Optional[datetime] = Field(None, examples=["2026-12-06T14:00:00"])
    updated_at: Optional[datetime] = Field(None, examples=["2026-12-06T14:00:00"])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "title": "Basic Maths",
                    "description": "Addition and subtraction",
                    "created_by": 2,
                    "created_at": "2026-12-06T14:00:00",
                    "updated_at": "2026-12-06T14:00:00"
                }
            ]
        }
    )

class QuizDetailView(QuizListView):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "title": "Basic Maths",
                    "description": "Addition and subtraction",
                    "created_by": 2,
                    "created_at": "2026-12-06T14:00:00",
                    "updated_at": "2026-12-06T14:00:00"
                }
            ]
        }
    )

class QuizTakeView(QuizListView):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "title": "Basic Maths",
                    "description": "Addition and subtraction",
                    "created_by": 2,
                    "created_at": "2026-12-06T14:00:00",
                    "updated_at": "2026-12-06T14:00:00"
                }
            ]
        }
    )
