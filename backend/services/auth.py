from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None

def get_current_student(token: str) -> Optional[dict]:
    payload = verify_token(token)
    if payload is None:
        return None
    
    student_id = payload.get("sub")
    if student_id is None or payload.get("type") != "student":
        return None
    
    from models.student import StudentModel
    student = StudentModel.get_student_by_id(student_id)
    if student is None:
        return None
    
    return {
        "StudentID": student.StudentID,
        "Email": student.Email,
        "FirstName": student.FirstName,
        "LastName": student.LastName
    }

def get_current_instructor(token: str) -> Optional[dict]:
    payload = verify_token(token)
    if payload is None:
        return None
    
    instructor_id = payload.get("sub")
    if instructor_id is None or payload.get("type") != "instructor":
        return None
    
    from models.instructor import InstructorModel
    instructor = InstructorModel.get_instructor_by_id(instructor_id)
    if instructor is None:
        return None
    
    return {
        "InstructorID": instructor.InstructorID,
        "Email": instructor.Email,
        "FirstName": instructor.FirstName,
        "LastName": instructor.LastName
    }
