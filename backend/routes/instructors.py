from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from datetime import timedelta
from typing import List

from models.instructor import InstructorModel, InstructorCreate, InstructorLogin, InstructorLoginResponse, Instructor
from services.auth import create_access_token, get_current_instructor
from config import settings

router = APIRouter(prefix="/instructors", tags=["instructors"])
security = HTTPBearer()

@router.post("/register", response_model=dict)
async def register_instructor(instructor_data: InstructorCreate):
    # Check if instructor already exists
    existing_instructor = InstructorModel.get_instructor_by_email(instructor_data.Email)
    if existing_instructor:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new instructor
    instructor_id = InstructorModel.create_instructor(instructor_data)
    if instructor_id == 0:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create instructor"
        )
    
    return {"message": "Instructor registered successfully", "instructor_id": instructor_id}

@router.post("/login", response_model=InstructorLoginResponse)
async def login_instructor(login_data: InstructorLogin):
    # Authenticate instructor
    instructor = InstructorModel.authenticate_instructor(login_data.Email, login_data.Password)
    if not instructor:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(instructor["InstructorID"]), "type": "instructor"},
        expires_delta=access_token_expires
    )
    
    return InstructorLoginResponse(
        InstructorID=instructor["InstructorID"],
        Email=instructor["Email"],
        FirstName=instructor["FirstName"],
        LastName=instructor["LastName"],
        access_token=access_token
    )

@router.get("/profile", response_model=Instructor)
async def get_instructor_profile(current_user: dict = Depends(get_current_instructor)):
    instructor = InstructorModel.get_instructor_by_id(current_user["InstructorID"])
    if not instructor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Instructor not found"
        )
    return instructor

@router.put("/profile", response_model=dict)
async def update_instructor_profile(
    instructor_data: dict,
    current_user: dict = Depends(get_current_instructor)
):
    success = InstructorModel.update_instructor(current_user["InstructorID"], instructor_data)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update instructor profile"
        )
    return {"message": "Profile updated successfully"}

@router.get("/", response_model=List[Instructor])
async def get_all_instructors():
    instructors = InstructorModel.get_all_instructors()
    return instructors

@router.get("/{instructor_id}", response_model=Instructor)
async def get_instructor_by_id(
    instructor_id: int,
    current_user: dict = Depends(get_current_instructor)
):
    # Instructors can view their own profile
    if current_user["InstructorID"] != instructor_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this instructor's profile"
        )
    
    instructor = InstructorModel.get_instructor_by_id(instructor_id)
    if not instructor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Instructor not found"
        )
    return instructor
