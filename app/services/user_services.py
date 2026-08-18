from sqlalchemy.orm import Session
from app.schemas.user import UserCreate
from app.models.user import User
from fastapi import HTTPException, status
from app.cores.security import hash_password
from app.cores.security import verify_password, create_access_token

def create_user(db: Session, user:UserCreate):
    exist_user = db.query(User).filter(User.username == user.username).first()
    if exist_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username da ton tai")

    hashed_pw = hash_password(user.password)
    new_user = User(
        username = user.username,
        hashed_password = hashed_pw
    )
        
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

def login_user(db: Session, user: UserCreate):
    # 1. Tìm kiếm User trong Database
    db_user = db.query(User).filter(User.username == user.username).first()
    
    # 2. Nếu không thấy User HOẶC sai mật khẩu -> Báo lỗi chung chung
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Invalid username or password"
        )

# 3. Hợp lệ -> In thẻ Token
    access_token = create_access_token(data={"sub": db_user.username})
    return {"access_token": access_token, "token_type": "bearer"}
    