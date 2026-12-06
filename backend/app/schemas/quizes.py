from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class QuizBase(BaseModel):
    title: str = Field(examples=["Basic Maths - Addition"])
    description: Optional[str] = Field(default=None, examples=["Test for JSS1 students on addition and subtraction"])
    created_by: int = Field(examples=[2])


class QuizCreate(QuizBase):
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "Basic Maths - Addition",
                    "description": "Test for JSS1 students on addition and subtraction",
                    "created_by": 2
                }
            ]
        }
    }


class QuizUpdate(BaseModel):
    title: Optional[str] = Field(default=None, examples=["Basic Maths - Updated"])
    description: Optional[str] = Field(default=None, examples=["Updated description for JSS1"])

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "Basic Maths - Updated",
                    "description": "Updated description for JSS1"
                }
            ]
        }
    }


class QuizListView(BaseModel):
    id: int = Field(examples=[1])
    title: str = Field(examples=["Basic Maths - Addition"])
    description: Optional[str] = Field(default=None, examples=["Test for JSS1 students"])
    created_by: int = Field(examples=[2])
    created_at: datetime

    class Config:
        from_attributes = True


class QuizDetailView(QuizListView):
    updated_at: datetime


class QuizTakeView(BaseModel):
    id: int = Field(examples=[1])
    title: str = Field(examples=["Basic Maths - Addition"])
    description: Optional[str] = Field(default=None, examples=["Test for JSS1 students"])

    class Config:
        from_attributes = True
