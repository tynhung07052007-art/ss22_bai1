import bcrypt
import jwt
from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException, status, Header


SECRET_KEY = "khoa-bi-mat"
ALGORITHM = "HS256"
def hash_password(password: str, cost_factor: int = 12) -> str:
    # chuyển đổi pass từ string sang byte
    password_byte = password.encode('utf-8')
    # sinh ra 1 đoạn salt ngẫu nhiên
    salt = bcrypt.gensalt(rounds=cost_factor)
    hashed_password = bcrypt.hashpw(password_byte,salt)
    # trả về mật khẩu sau khi băm
    return hashed_password.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Đối chiếu mật khẩu người dùng nhập với mã băm trong DB"""
    password_bytes = plain_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_bytes, hashed_bytes)

def create_access_token(data: dict) -> str:
    """Tạo Access Token sống trong 30 phút"""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=30)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(authorization: str = Header(None)):
    """Hàng rào bảo vệ: Tự lấy Token từ Header và kiểm tra"""
    
    # 1. Kiểm tra xem khách có gửi cái Header tên là 'Authorization' không?
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Không tìm thấy thẻ Authorization trong Header!"
        )
    
    # 2. Khách sẽ gửi lên chuỗi có dạng: "Bearer eyJhbGci..."
    # Chúng ta dùng hàm split() để cắt chuỗi ra thành 2 phần dựa vào dấu cách
    parts = authorization.split()
    
    # Kiểm tra xem có đúng chữ Bearer ở đầu, và có mã Token ở phía sau không
    if parts[0].lower() != "bearer" or len(parts) != 2:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Định dạng Token không đúng (Cần phải là: Bearer <token>)"
        )
    
    # 3. Lấy ra phần Token (là phần thứ 2 trong mảng)
    token = parts[1]
    
    # 4. Đưa Token vào máy soi giải mã (Giống hệt lúc nãy)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("sub") # Trả về username nếu vé xịn
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token đã hết hạn!")
    except Exception: # Tớ dùng Exception chung ở đây cho quen thuộc với cậu
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token không hợp lệ!")