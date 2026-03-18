from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from datetime import timedelta
from typing import List

from models.student import StudentModel, StudentCreate, StudentLogin, StudentLoginResponse, Student
from services.auth import create_access_token, get_current_student
from config import settings

router = APIRouter(prefix="/students", tags=["students"])
security = HTTPBearer()

@router.post("/register", response_model=dict)
async def register_student(student_data: StudentCreate):
    # Check if student already exists
    existing_student = StudentModel.get_student_by_email(student_data.Email)
    if existing_student:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new student
    student_id = StudentModel.create_student(student_data)
    if student_id == 0:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create student"
        )
    
    return {"message": "Student registered successfully", "student_id": student_id}

@router.post("/login", response_model=StudentLoginResponse)
async def login_student(login_data: StudentLogin):
    # Authenticate student
    student = StudentModel.authenticate_student(login_data.Email, login_data.Password)
    if not student:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(student["StudentID"]), "type": "student"},
        expires_delta=access_token_expires
    )
    
    return StudentLoginResponse(
        StudentID=student["StudentID"],
        Email=student["Email"],
        FirstName=student["FirstName"],
        LastName=student["LastName"],
        access_token=access_token
    )

@router.get("/profile", response_model=Student)
async def get_student_profile(current_user: dict = Depends(get_current_student)):
    student = StudentModel.get_student_by_id(current_user["StudentID"])
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    return student

@router.put("/profile", response_model=dict)
async def update_student_profile(
    student_data: dict,
    current_user: dict = Depends(get_current_student)
):
    success = StudentModel.update_student(current_user["StudentID"], student_data)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update student profile"
        )
    return {"message": "Profile updated successfully"}

@router.get("/", response_model=List[Student])
async def get_all_students(current_user: dict = Depends(get_current_student)):
    # This endpoint would typically be admin-only
    students = StudentModel.get_all_students()
    return students

@router.get("/{student_id}", response_model=Student)
async def get_student_by_id(
    student_id: int,
    current_user: dict = Depends(get_current_student)
):
    # Students can only view their own profile
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this student's profile"
        )
    
    student = StudentModel.get_student_by_id(student_id)
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    return student
