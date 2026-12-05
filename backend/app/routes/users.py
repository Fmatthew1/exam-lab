from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.db.database import get_db
from app.schemas.user import UserCreate, UserUpdate, UserView, UserLogin
from app.services import users as user_service

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/register", response_model=UserView, status_code=201)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    return user_service.create_user(db, user_data)

@router.post("/login")
def login_user(login_data: UserLogin, db: Session = Depends(get_db)):
    return user_service.login_user(db, login_data.username, login_data.password)

@router.get("/", response_model=list[UserView])
def list_users(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=100), db: Session = Depends(get_db)):
    return user_service.get_all_users(db, skip=skip, limit=limit)

@router.get("/{user_id}", response_model=UserView)
def get_one_user(user_id: int, db: Session = Depends(get_db)):
    user = user_service.get_user_by_id(db, user_id)
    if not user:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@router.put("/{user_id}", response_model=UserView)
def update_one_user(user_id: int, user_data: UserUpdate, db: Session = Depends(get_db)):
    return user_service.update_user(db, user_id, user_data)

@router.delete("/{user_id}")
def delete_one_user(user_id: int, db: Session = Depends(get_db)):
    user_service.delete_user(db, user_id)
    return {"message": "User deleted successfully"}
