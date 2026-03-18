from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from typing import List

from models.enrollment import EnrollmentModel, EnrollmentCreate, EnrollmentWithDetails
from models.course import CourseModel
from services.auth import get_current_student, get_current_instructor

router = APIRouter(prefix="/enrollments", tags=["enrollments"])
security = HTTPBearer()

@router.post("/", response_model=dict)
async def enroll_student(
    enrollment_data: EnrollmentCreate,
    current_user: dict = Depends(get_current_student)
):
    # Students can only enroll themselves
    if current_user["StudentID"] != enrollment_data.StudentID:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to enroll this student"
        )
    
    # Check if course exists
    course = CourseModel.get_course_by_id(enrollment_data.CourseID)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    # Check if already enrolled
    if EnrollmentModel.is_student_enrolled(enrollment_data.StudentID, enrollment_data.CourseID):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student already enrolled in this course"
        )
    
    enrollment_id = EnrollmentModel.enroll_student(enrollment_data.StudentID, enrollment_data.CourseID)
    if enrollment_id == 0:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to enroll student"
        )
    
    return {"message": "Student enrolled successfully", "enrollment_id": enrollment_id}

@router.get("/student/{student_id}", response_model=List[EnrollmentWithDetails])
async def get_student_enrollments(
    student_id: int,
    current_user: dict = Depends(get_current_student)
):
    # Students can only view their own enrollments
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view enrollments for this student"
        )
    
    enrollments = EnrollmentModel.get_student_enrollments(student_id)
    return enrollments

@router.get("/course/{course_id}", response_model=List[EnrollmentWithDetails])
async def get_course_enrollments(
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
            detail="Not authorized to view enrollments for this course"
        )
    
    enrollments = EnrollmentModel.get_course_enrollments(course_id)
    return enrollments

@router.put("/student/{student_id}/course/{course_id}/status", response_model=dict)
async def update_enrollment_status(
    student_id: int,
    course_id: int,
    status: str,
    current_user: dict = Depends(get_current_student)
):
    # Students can only update their own enrollment status
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update enrollment for this student"
        )
    
    # Validate status
    valid_statuses = ['Active', 'Completed', 'Dropped']
    if status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
        )
    
    success = EnrollmentModel.update_student_course_status(student_id, course_id, status)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update enrollment status"
        )
    
    return {"message": "Enrollment status updated successfully"}

@router.delete("/student/{student_id}/course/{course_id}", response_model=dict)
async def drop_course(
    student_id: int,
    course_id: int,
    current_user: dict = Depends(get_current_student)
):
    # Students can only drop their own courses
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to drop course for this student"
        )
    
    success = EnrollmentModel.drop_course(student_id, course_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to drop course"
        )
    
    return {"message": "Course dropped successfully"}

@router.post("/student/{student_id}/course/{course_id}/complete", response_model=dict)
async def complete_course(
    student_id: int,
    course_id: int,
    current_user: dict = Depends(get_current_student)
):
    # Students can only mark their own courses as completed
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to complete course for this student"
        )
    
    success = EnrollmentModel.complete_course(student_id, course_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark course as completed"
        )
    
    # Auto-generate certificate if course is completed
    from models.certificate import CertificateModel
    certificate_id = CertificateModel.auto_generate_certificate(student_id, course_id)
    
    message = "Course marked as completed successfully"
    if certificate_id:
        message += f". Certificate generated with ID: {certificate_id}"
    
    return {"message": message}
