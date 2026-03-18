from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from typing import List

from models.course import CourseModel, CourseCreate, CourseUpdate, Course, CourseWithDetails
from models.instructor import InstructorModel
from services.auth import get_current_student, get_current_instructor

router = APIRouter(prefix="/courses", tags=["courses"])
security = HTTPBearer()

@router.post("/", response_model=dict)
async def create_course(
    course_data: CourseCreate,
    current_user: dict = Depends(get_current_instructor)
):
    # Verify instructor exists
    instructor = InstructorModel.get_instructor_by_id(course_data.InstructorID)
    if not instructor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Instructor not found"
        )
    
    # Instructors can only create courses for themselves
    if current_user["InstructorID"] != course_data.InstructorID:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to create course for this instructor"
        )
    
    course_id = CourseModel.create_course(course_data)
    if course_id == 0:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create course"
        )
    
    return {"message": "Course created successfully", "course_id": course_id}

@router.get("/", response_model=List[CourseWithDetails])
async def get_all_courses():
    courses = CourseModel.get_courses_with_details()
    return courses

@router.get("/{course_id}", response_model=CourseWithDetails)
async def get_course_by_id(course_id: int):
    course = CourseModel.get_course_with_details(course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    return course

@router.put("/{course_id}", response_model=dict)
async def update_course(
    course_id: int,
    course_data: CourseUpdate,
    current_user: dict = Depends(get_current_instructor)
):
    # Check if course exists and belongs to current instructor
    course = CourseModel.get_course_by_id(course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    if current_user["InstructorID"] != course.InstructorID:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this course"
        )
    
    success = CourseModel.update_course(course_id, course_data)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update course"
        )
    
    return {"message": "Course updated successfully"}

@router.delete("/{course_id}", response_model=dict)
async def delete_course(
    course_id: int,
    current_user: dict = Depends(get_current_instructor)
):
    # Check if course exists and belongs to current instructor
    course = CourseModel.get_course_by_id(course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    if current_user["InstructorID"] != course.InstructorID:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this course"
        )
    
    success = CourseModel.delete_course(course_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete course"
        )
    
    return {"message": "Course deleted successfully"}

@router.get("/instructor/{instructor_id}", response_model=List[Course])
async def get_courses_by_instructor(
    instructor_id: int,
    current_user: dict = Depends(get_current_instructor)
):
    # Instructors can only view their own courses
    if current_user["InstructorID"] != instructor_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view courses for this instructor"
        )
    
    courses = CourseModel.get_courses_by_instructor(instructor_id)
    return courses

@router.get("/student/enrolled", response_model=List[CourseWithDetails])
async def get_student_enrolled_courses(current_user: dict = Depends(get_current_student)):
    courses = CourseModel.get_student_courses(current_user["StudentID"])
    return courses
