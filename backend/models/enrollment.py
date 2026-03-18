from pydantic import BaseModel
from typing import Optional, List
from datetime import date
from .database import db

class EnrollmentBase(BaseModel):
    EnrollmentDate: date
    CourseStatus: str

class EnrollmentCreate(BaseModel):
    StudentID: int
    CourseID: int

class EnrollmentUpdate(BaseModel):
    CourseStatus: Optional[str] = None

class Enrollment(EnrollmentBase):
    EnrollmentID: int
    StudentID: int
    CourseID: int
    
    class Config:
        from_attributes = True

class EnrollmentWithDetails(Enrollment):
    StudentName: str
    CourseTitle: str
    InstructorName: str

class EnrollmentModel:
    @staticmethod
    def enroll_student(student_id: int, course_id: int) -> int:
        query = """
        INSERT INTO Enrollment (StudentID, CourseID, EnrollmentDate, CourseStatus)
        VALUES (%s, %s, CURDATE(), 'Active')
        """
        params = (student_id, course_id)
        return db.execute_write(query, params)
    
    @staticmethod
    def get_enrollment_by_id(enrollment_id: int) -> Optional[Enrollment]:
        query = "SELECT * FROM Enrollment WHERE EnrollmentID = %s"
        result = db.execute_query(query, (enrollment_id,))
        return Enrollment(**result[0]) if result else None
    
    @staticmethod
    def get_student_enrollment(student_id: int, course_id: int) -> Optional[Enrollment]:
        query = "SELECT * FROM Enrollment WHERE StudentID = %s AND CourseID = %s"
        result = db.execute_query(query, (student_id, course_id))
        return Enrollment(**result[0]) if result else None
    
    @staticmethod
    def get_student_enrollments(student_id: int) -> List[EnrollmentWithDetails]:
        query = """
        SELECT e.*, s.FirstName, s.LastName, c.Title, 
               i.FirstName as InstructorFirstName, i.LastName as InstructorLastName
        FROM Enrollment e
        JOIN Student s ON e.StudentID = s.StudentID
        JOIN Course c ON e.CourseID = c.CourseID
        JOIN Instructor i ON c.InstructorID = i.InstructorID
        WHERE e.StudentID = %s
        ORDER BY e.EnrollmentDate DESC
        """
        results = db.execute_query(query, (student_id,))
        
        enrollments = []
        for result in results:
            result['StudentName'] = f"{result['FirstName']} {result['LastName']}"
            result['CourseTitle'] = result['Title']
            result['InstructorName'] = f"{result['InstructorFirstName']} {result['InstructorLastName']}"
            enrollments.append(EnrollmentWithDetails(**result))
        
        return enrollments
    
    @staticmethod
    def get_course_enrollments(course_id: int) -> List[EnrollmentWithDetails]:
        query = """
        SELECT e.*, s.FirstName, s.LastName, c.Title, 
               i.FirstName as InstructorFirstName, i.LastName as InstructorLastName
        FROM Enrollment e
        JOIN Student s ON e.StudentID = s.StudentID
        JOIN Course c ON e.CourseID = c.CourseID
        JOIN Instructor i ON c.InstructorID = i.InstructorID
        WHERE e.CourseID = %s
        ORDER BY e.EnrollmentDate DESC
        """
        results = db.execute_query(query, (course_id,))
        
        enrollments = []
        for result in results:
            result['StudentName'] = f"{result['FirstName']} {result['LastName']}"
            result['CourseTitle'] = result['Title']
            result['InstructorName'] = f"{result['InstructorFirstName']} {result['InstructorLastName']}"
            enrollments.append(EnrollmentWithDetails(**result))
        
        return enrollments
    
    @staticmethod
    def get_all_enrollments() -> List[EnrollmentWithDetails]:
        query = """
        SELECT e.*, s.FirstName, s.LastName, c.Title, 
               i.FirstName as InstructorFirstName, i.LastName as InstructorLastName
        FROM Enrollment e
        JOIN Student s ON e.StudentID = s.StudentID
        JOIN Course c ON e.CourseID = c.CourseID
        JOIN Instructor i ON c.InstructorID = i.InstructorID
        ORDER BY e.EnrollmentDate DESC
        """
        results = db.execute_query(query)
        
        enrollments = []
        for result in results:
            result['StudentName'] = f"{result['FirstName']} {result['LastName']}"
            result['CourseTitle'] = result['Title']
            result['InstructorName'] = f"{result['InstructorFirstName']} {result['InstructorLastName']}"
            enrollments.append(EnrollmentWithDetails(**result))
        
        return enrollments
    
    @staticmethod
    def update_enrollment_status(enrollment_id: int, status: str) -> bool:
        query = "UPDATE Enrollment SET CourseStatus = %s WHERE EnrollmentID = %s"
        return db.execute_update(query, (status, enrollment_id))
    
    @staticmethod
    def update_student_course_status(student_id: int, course_id: int, status: str) -> bool:
        query = "UPDATE Enrollment SET CourseStatus = %s WHERE StudentID = %s AND CourseID = %s"
        return db.execute_update(query, (status, student_id, course_id))
    
    @staticmethod
    def drop_course(student_id: int, course_id: int) -> bool:
        query = "UPDATE Enrollment SET CourseStatus = 'Dropped' WHERE StudentID = %s AND CourseID = %s"
        return db.execute_update(query, (student_id, course_id))
    
    @staticmethod
    def complete_course(student_id: int, course_id: int) -> bool:
        query = "UPDATE Enrollment SET CourseStatus = 'Completed' WHERE StudentID = %s AND CourseID = %s"
        return db.execute_update(query, (student_id, course_id))
    
    @staticmethod
    def is_student_enrolled(student_id: int, course_id: int) -> bool:
        query = "SELECT COUNT(*) as count FROM Enrollment WHERE StudentID = %s AND CourseID = %s"
        result = db.execute_query(query, (student_id, course_id))
        return result[0]['count'] > 0 if result else False
