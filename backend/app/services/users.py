from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional

from app.models.users import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.auth.security import hash_password, verify_password

def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()

def get_user_by_email(db: Session, email_address: str):
    return db.query(User).filter(User.email_address == email_address).first()

def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def get_all_users(db: Session, skip: int = 0, limit: int = 100, role: Optional[str] = None):
    query = db.query(User)
    if role:
        query = query.filter(User.role == role)
    return query.offset(skip).limit(limit).all()

def create_user(db: Session, user_data: UserCreate):
    # 1. Check duplicates - username must be unique
    if get_user_by_username(db, user_data.username):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")

    # 2. Check duplicates - email must be unique
    if get_user_by_email(db, user_data.email_address):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")

    # 3. Hash password
    hashed = hash_password(user_data.password)

    # 4. Create User model - copy all fields except password, add hashed_password
    new_user = User(
        username=user_data.username,
        email_address=user_data.email_address,
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        sex=user_data.sex,
        status=user_data.status,
        role=user_data.role,
        hashed_password=hashed
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

def update_user(db: Session, user_id: int, user_data: UserUpdate):
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    # Only update fields that were actually sent (not None)
    data = user_data.model_dump(exclude_unset=True)

    # If password was sent, hash it
    if "password" in data:
        data["hashed_password"] = hash_password(data.pop("password"))

    for key, value in data.items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)
    return user

def delete_user(db: Session, user_id: int):
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    db.delete(user)
    db.commit()
    return user


def login_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    if not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    return {
        "message": "Login successful",
        "user_id": user.id,
        "username": user.username,
        "email_address": user.email_address,
        "status": user.status,
        "role": user.role,
        "access_token": str(user.id),
        "token_type": "bearer"
                            }
                  
