from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, EmailStr, ConfigDict

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, examples=["john_doe"])
    email_address: EmailStr = Field(..., examples=["john@gmail.com"])
    first_name: str = Field(..., min_length=1, max_length=100, examples=["John"])
    last_name: str = Field(..., min_length=1, max_length=100, examples=["Doe"])
    sex: str = Field(..., examples=["male"])
    status: str = Field(default="active", examples=["active"])

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=72, examples=["my_password_123"])

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email_address: Optional[EmailStr] = None
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    sex: Optional[str] = None
    status: Optional[str] = None
    password: Optional[str] = Field(None, min_length=8, max_length=72)
  
class UserView(UserBase):
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class UserLogin(BaseModel):
    username: str = Field(..., examples=["john_doe"])
    password: str = Field(..., examples=["my_password_123"])
