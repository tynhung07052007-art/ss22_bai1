from fastapi import APIRouter, status, Depends
from app.schemas.user import UserCreate, UserResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
import app.services.user_service as user_service
from app.schemas.user import Token
from app.cores.security import verify_token
router_auth = APIRouter(
    prefix="/api",
    tags=["Authentication"]
)
@router_auth.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    data = user_service.create_user(db, user)
    return data

@router_auth.post("/login", response_model=Token)
def login(user: UserCreate, db: Session = Depends(get_db)):
    """Phần 2 & 3: Đăng nhập và nhận Token"""
    return user_service.login_user(db, user)

@router_auth.get("/profile")
def get_profile(username: str = Depends(verify_token)):
    """Phần 4: API Thử nghiệm (Yêu cầu phải có Token hợp lệ ở Header)"""
    return {"message": f"Welcome, {username}!"}