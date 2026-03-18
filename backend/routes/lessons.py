from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from typing import List

from models.lesson import LessonModel, LessonCreate, LessonUpdate, Lesson, LessonWithProgress
from models.module import ModuleModel
from models.course import CourseModel
from services.auth import get_current_student, get_current_instructor

router = APIRouter(prefix="/lessons", tags=["lessons"])
security = HTTPBearer()

@router.post("/", response_model=dict)
async def create_lesson(
    lesson_data: LessonCreate,
    current_user: dict = Depends(get_current_instructor)
):
    # Check if module exists and belongs to current instructor
    module = ModuleModel.get_module_by_id(lesson_data.ModuleID)
    if not module:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Module not found"
        )
    
    # Check if course belongs to current instructor
    course = CourseModel.get_course_by_id(module.CourseID)
    if current_user["InstructorID"] != course.InstructorID:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to add lessons to this module"
        )
    
    # Auto-assign lesson number if not provided
    if lesson_data.LessonNumber == 0:
        lesson_data.LessonNumber = LessonModel.get_next_lesson_number(lesson_data.ModuleID)
    
    lesson_id = LessonModel.create_lesson(lesson_data)
    if lesson_id == 0:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create lesson"
        )
    
    return {"message": "Lesson created successfully", "lesson_id": lesson_id}

@router.get("/module/{module_id}", response_model=List[LessonWithProgress])
async def get_lessons_by_module(
    module_id: int,
    current_user: dict = Depends(get_current_student)
):
    # Students get lessons with their progress
    lessons = LessonModel.get_lessons_with_progress(module_id, current_user["StudentID"])
    return lessons

@router.get("/module/{module_id}/instructor", response_model=List[Lesson])
async def get_lessons_by_module_for_instructor(
    module_id: int,
    current_user: dict = Depends(get_current_instructor)
):
    # Instructors get lessons without progress
    # Verify module belongs to instructor
    module = ModuleModel.get_module_by_id(module_id)
    if not module:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Module not found"
        )
    
    course = CourseModel.get_course_by_id(module.CourseID)
    if current_user["InstructorID"] != course.InstructorID:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view lessons for this module"
        )
    
    lessons = LessonModel.get_lessons_by_module(module_id)
    return lessons

@router.get("/{lesson_id}", response_model=Lesson)
async def get_lesson_by_id(lesson_id: int):
    lesson = LessonModel.get_lesson_by_id(lesson_id)
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    return lesson

@router.put("/{lesson_id}", response_model=dict)
async def update_lesson(
    lesson_id: int,
    lesson_data: LessonUpdate,
    current_user: dict = Depends(get_current_instructor)
):
    # Check if lesson exists and belongs to current instructor
    lesson = LessonModel.get_lesson_by_id(lesson_id)
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    # Check if module belongs to current instructor
    module = ModuleModel.get_module_by_id(lesson.ModuleID)
    course = CourseModel.get_course_by_id(module.CourseID)
    if current_user["InstructorID"] != course.InstructorID:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this lesson"
        )
    
    success = LessonModel.update_lesson(lesson_id, lesson_data)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update lesson"
        )
    
    return {"message": "Lesson updated successfully"}

@router.delete("/{lesson_id}", response_model=dict)
async def delete_lesson(
    lesson_id: int,
    current_user: dict = Depends(get_current_instructor)
):
    # Check if lesson exists and belongs to current instructor
    lesson = LessonModel.get_lesson_by_id(lesson_id)
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    # Check if module belongs to current instructor
    module = ModuleModel.get_module_by_id(lesson.ModuleID)
    course = CourseModel.get_course_by_id(module.CourseID)
    if current_user["InstructorID"] != course.InstructorID:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this lesson"
        )
    
    success = LessonModel.delete_lesson(lesson_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete lesson"
        )
    
    return {"message": "Lesson deleted successfully"}
