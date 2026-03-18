from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from typing import List
from pydantic import BaseModel

from models.progress import ProgressModel, ProgressWithDetails
from services.auth import get_current_student, get_current_instructor

router = APIRouter(prefix="/progress", tags=["progress"])
security = HTTPBearer()

class ProgressUpdate(BaseModel):
    status: str

@router.post("/student/{student_id}/lesson/{lesson_id}", response_model=dict)
async def update_progress(
    student_id: int,
    lesson_id: int,
    progress_data: ProgressUpdate,
    current_user: dict = Depends(get_current_student)
):
    # Students can only update their own progress
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update progress for this student"
        )
    
    # Validate status
    valid_statuses = ['Not Started', 'In Progress', 'Completed']
    if progress_data.status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
        )
    
    success = ProgressModel.create_or_update_progress(student_id, lesson_id, progress_data.status)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update progress"
        )
    
    return {"message": "Progress updated successfully"}

@router.post("/student/{student_id}/lesson/{lesson_id}/complete", response_model=dict)
async def mark_lesson_completed(
    student_id: int,
    lesson_id: int,
    current_user: dict = Depends(get_current_student)
):
    # Students can only update their own progress
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update progress for this student"
        )
    
    success = ProgressModel.mark_lesson_completed(student_id, lesson_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark lesson as completed"
        )
    
    return {"message": "Lesson marked as completed"}

@router.post("/student/{student_id}/lesson/{lesson_id}/start", response_model=dict)
async def mark_lesson_in_progress(
    student_id: int,
    lesson_id: int,
    current_user: dict = Depends(get_current_student)
):
    # Students can only update their own progress
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update progress for this student"
        )
    
    success = ProgressModel.mark_lesson_in_progress(student_id, lesson_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark lesson as in progress"
        )
    
    return {"message": "Lesson marked as in progress"}

@router.get("/student/{student_id}/course/{course_id}", response_model=List[ProgressWithDetails])
async def get_student_course_progress(
    student_id: int,
    course_id: int,
    current_user: dict = Depends(get_current_student)
):
    # Students can only view their own progress
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view progress for this student"
        )
    
    progress = ProgressModel.get_student_course_progress(student_id, course_id)
    return progress

@router.get("/student/{student_id}/all", response_model=List[ProgressWithDetails])
async def get_student_all_progress(
    student_id: int,
    current_user: dict = Depends(get_current_student)
):
    # Students can only view their own progress
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view progress for this student"
        )
    
    progress = ProgressModel.get_student_all_progress(student_id)
    return progress

@router.get("/student/{student_id}/course/{course_id}/summary", response_model=dict)
async def get_course_progress_summary(
    student_id: int,
    course_id: int,
    current_user: dict = Depends(get_current_student)
):
    # Students can only view their own progress
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view progress for this student"
        )
    
    summary = ProgressModel.get_course_progress_summary(student_id, course_id)
    return summary

@router.get("/lesson/{lesson_id}", response_model=List[ProgressWithDetails])
async def get_lesson_progress(
    lesson_id: int,
    current_user: dict = Depends(get_current_instructor)
):
    # Instructors can view progress for lessons in their courses
    # This would require additional validation to ensure the lesson belongs to the instructor's course
    progress = ProgressModel.get_lesson_progress(lesson_id)
    return progress

@router.get("/student/{student_id}/lesson/{lesson_id}/status", response_model=dict)
async def get_lesson_completion_status(
    student_id: int,
    lesson_id: int,
    current_user: dict = Depends(get_current_student)
):
    # Students can only check their own progress
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view progress for this student"
        )
    
    is_completed = ProgressModel.is_lesson_completed(student_id, lesson_id)
    return {"lesson_id": lesson_id, "is_completed": is_completed}

@router.get("/student/{student_id}/course/{course_id}/completed", response_model=dict)
async def is_course_completed(
    student_id: int,
    course_id: int,
    current_user: dict = Depends(get_current_student)
):
    # Students can only check their own progress
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view progress for this student"
        )
    
    is_completed = ProgressModel.is_course_completed(student_id, course_id)
    return {"course_id": course_id, "is_completed": is_completed}
