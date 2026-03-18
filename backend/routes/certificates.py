from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from fastapi.responses import FileResponse
from typing import List
import os

from models.certificate import CertificateModel, CertificateCreate, CertificateWithDetails
from services.auth import get_current_student, get_current_instructor

router = APIRouter(prefix="/certificates", tags=["certificates"])
security = HTTPBearer()

@router.post("/", response_model=dict)
async def generate_certificate(
    certificate_data: CertificateCreate,
    current_user: dict = Depends(get_current_student)
):
    # Students can only generate certificates for themselves
    if current_user["StudentID"] != certificate_data.StudentID:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to generate certificate for this student"
        )
    
    # Check if certificate already exists
    existing_certificate = CertificateModel.get_certificate(
        certificate_data.StudentID, 
        certificate_data.CourseID
    )
    if existing_certificate:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Certificate already exists for this student and course"
        )
    
    certificate_id = CertificateModel.generate_certificate(
        certificate_data.StudentID, 
        certificate_data.CourseID
    )
    
    if certificate_id == 0:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate certificate"
        )
    
    return {"message": "Certificate generated successfully", "certificate_id": certificate_id}

@router.get("/student/{student_id}", response_model=List[CertificateWithDetails])
async def get_student_certificates(
    student_id: int,
    current_user: dict = Depends(get_current_student)
):
    # Students can only view their own certificates
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view certificates for this student"
        )
    
    certificates = CertificateModel.get_student_certificates(student_id)
    return certificates

@router.get("/course/{course_id}", response_model=List[CertificateWithDetails])
async def get_course_certificates(
    course_id: int,
    current_user: dict = Depends(get_current_instructor)
):
    # Check if course belongs to current instructor
    from models.course import CourseModel
    course = CourseModel.get_course_by_id(course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    if current_user["InstructorID"] != course.InstructorID:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view certificates for this course"
        )
    
    certificates = CertificateModel.get_course_certificates(course_id)
    return certificates

@router.get("/{certificate_id}", response_model=CertificateWithDetails)
async def get_certificate_by_id(certificate_id: int):
    certificate = CertificateModel.get_certificate_by_id(certificate_id)
    if not certificate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Certificate not found"
        )
    
    # Get additional details
    from models.student import StudentModel
    from models.course import CourseModel
    
    student = StudentModel.get_student_by_id(certificate.StudentID)
    course = CourseModel.get_course_by_id(certificate.CourseID)
    
    if student and course:
        certificate_with_details = CertificateWithDetails(**certificate.dict())
        certificate_with_details.StudentName = f"{student.FirstName} {student.LastName}"
        certificate_with_details.CourseTitle = course.Title
        return certificate_with_details
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Certificate details not found"
    )

@router.get("/student/{student_id}/course/{course_id}", response_model=CertificateWithDetails)
async def get_student_course_certificate(
    student_id: int,
    course_id: int,
    current_user: dict = Depends(get_current_student)
):
    # Students can only view their own certificates
    if current_user["StudentID"] != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view certificate for this student"
        )
    
    certificate = CertificateModel.get_certificate(student_id, course_id)
    if not certificate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Certificate not found"
        )
    
    # Get additional details
    from models.student import StudentModel
    from models.course import CourseModel
    
    student = StudentModel.get_student_by_id(student_id)
    course = CourseModel.get_course_by_id(course_id)
    
    if student and course:
        certificate_with_details = CertificateWithDetails(**certificate.dict())
        certificate_with_details.StudentName = f"{student.FirstName} {student.LastName}"
        certificate_with_details.CourseTitle = course.Title
        return certificate_with_details
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Certificate details not found"
    )

@router.get("/{certificate_id}/download")
async def download_certificate(certificate_id: int):
    certificate = CertificateModel.get_certificate_by_id(certificate_id)
    if not certificate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Certificate not found"
        )
    
    if certificate.CertificateURL:
        # In a real application, this would serve the actual PDF file
        # For now, we'll return a placeholder response
        return {
            "message": "Certificate download link",
            "certificate_id": certificate_id,
            "download_url": certificate.CertificateURL,
            "note": "In production, this would serve the actual PDF file"
        }
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Certificate file not available"
    )

@router.get("/stats", response_model=dict)
async def get_certificate_stats():
    stats = CertificateModel.get_certificate_stats()
    return stats
