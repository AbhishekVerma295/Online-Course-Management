from pydantic import BaseModel
from typing import Optional, List
from datetime import date
from .database import db

class CertificateBase(BaseModel):
    IssueDate: date
    CertificateURL: Optional[str] = None

class CertificateCreate(BaseModel):
    StudentID: int
    CourseID: int

class Certificate(CertificateBase):
    CertificateID: int
    StudentID: int
    CourseID: int
    
    class Config:
        from_attributes = True

class CertificateWithDetails(Certificate):
    StudentName: str
    CourseTitle: str
    InstructorName: str

class CertificateModel:
    @staticmethod
    def generate_certificate(student_id: int, course_id: int) -> int:
        # Check if certificate already exists
        if CertificateModel.get_certificate(student_id, course_id):
            return 0  # Certificate already exists
        
        # Generate certificate URL (placeholder - in real app would generate PDF)
        certificate_url = f"/certificates/student_{student_id}_course_{course_id}.pdf"
        
        query = """
        INSERT INTO Certificate (StudentID, CourseID, IssueDate, CertificateURL)
        VALUES (%s, %s, CURDATE(), %s)
        """
        params = (student_id, course_id, certificate_url)
        return db.execute_write(query, params)
    
    @staticmethod
    def get_certificate_by_id(certificate_id: int) -> Optional[Certificate]:
        query = "SELECT * FROM Certificate WHERE CertificateID = %s"
        result = db.execute_query(query, (certificate_id,))
        return Certificate(**result[0]) if result else None
    
    @staticmethod
    def get_certificate(student_id: int, course_id: int) -> Optional[Certificate]:
        query = "SELECT * FROM Certificate WHERE StudentID = %s AND CourseID = %s"
        result = db.execute_query(query, (student_id, course_id))
        return Certificate(**result[0]) if result else None
    
    @staticmethod
    def get_student_certificates(student_id: int) -> List[CertificateWithDetails]:
        query = """
        SELECT c.*, s.FirstName, s.LastName, co.Title, 
               i.FirstName as InstructorFirstName, i.LastName as InstructorLastName
        FROM Certificate c
        JOIN Student s ON c.StudentID = s.StudentID
        JOIN Course co ON c.CourseID = co.CourseID
        JOIN Instructor i ON co.InstructorID = i.InstructorID
        WHERE c.StudentID = %s
        ORDER BY c.IssueDate DESC
        """
        results = db.execute_query(query, (student_id,))
        
        certificates = []
        for result in results:
            result['StudentName'] = f"{result['FirstName']} {result['LastName']}"
            result['CourseTitle'] = result['Title']
            result['InstructorName'] = f"{result['InstructorFirstName']} {result['InstructorLastName']}"
            certificates.append(CertificateWithDetails(**result))
        
        return certificates
    
    @staticmethod
    def get_course_certificates(course_id: int) -> List[CertificateWithDetails]:
        query = """
        SELECT c.*, s.FirstName, s.LastName, co.Title, 
               i.FirstName as InstructorFirstName, i.LastName as InstructorLastName
        FROM Certificate c
        JOIN Student s ON c.StudentID = s.StudentID
        JOIN Course co ON c.CourseID = co.CourseID
        JOIN Instructor i ON co.InstructorID = i.InstructorID
        WHERE c.CourseID = %s
        ORDER BY c.IssueDate DESC
        """
        results = db.execute_query(query, (course_id,))
        
        certificates = []
        for result in results:
            result['StudentName'] = f"{result['FirstName']} {result['LastName']}"
            result['CourseTitle'] = result['Title']
            result['InstructorName'] = f"{result['InstructorFirstName']} {result['InstructorLastName']}"
            certificates.append(CertificateWithDetails(**result))
        
        return certificates
    
    @staticmethod
    def get_all_certificates() -> List[CertificateWithDetails]:
        query = """
        SELECT c.*, s.FirstName, s.LastName, co.Title, 
               i.FirstName as InstructorFirstName, i.LastName as InstructorLastName
        FROM Certificate c
        JOIN Student s ON c.StudentID = s.StudentID
        JOIN Course co ON c.CourseID = co.CourseID
        JOIN Instructor i ON co.InstructorID = i.InstructorID
        ORDER BY c.IssueDate DESC
        """
        results = db.execute_query(query)
        
        certificates = []
        for result in results:
            result['StudentName'] = f"{result['FirstName']} {result['LastName']}"
            result['CourseTitle'] = result['Title']
            result['InstructorName'] = f"{result['InstructorFirstName']} {result['InstructorLastName']}"
            certificates.append(CertificateWithDetails(**result))
        
        return certificates
    
    @staticmethod
    def update_certificate_url(certificate_id: int, url: str) -> bool:
        query = "UPDATE Certificate SET CertificateURL = %s WHERE CertificateID = %s"
        return db.execute_update(query, (url, certificate_id))
    
    @staticmethod
    def delete_certificate(certificate_id: int) -> bool:
        query = "DELETE FROM Certificate WHERE CertificateID = %s"
        return db.execute_update(query, (certificate_id,))
    
    @staticmethod
    def auto_generate_certificate(student_id: int, course_id: int) -> Optional[int]:
        from .progress import ProgressModel
        
        # Check if course is completed
        if ProgressModel.is_course_completed(student_id, course_id):
            # Check if certificate doesn't already exist
            if not CertificateModel.get_certificate(student_id, course_id):
                return CertificateModel.generate_certificate(student_id, course_id)
        
        return None
    
    @staticmethod
    def get_certificate_stats() -> dict:
        query = """
        SELECT 
            COUNT(*) as total_certificates,
            COUNT(DISTINCT StudentID) as unique_students,
            COUNT(DISTINCT CourseID) as unique_courses
        FROM Certificate
        """
        result = db.execute_query(query)
        
        if result:
            return {
                'total_certificates': result[0]['total_certificates'],
                'unique_students': result[0]['unique_students'],
                'unique_courses': result[0]['unique_courses']
            }
        
        return {
            'total_certificates': 0,
            'unique_students': 0,
            'unique_courses': 0
        }
