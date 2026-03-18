from pydantic import BaseModel
from typing import Optional, List
from datetime import date
from .database import db

class CourseBase(BaseModel):
    Title: str
    Description: Optional[str] = None
    Level: str
    CreatedDate: date

class CourseCreate(BaseModel):
    Title: str
    Description: Optional[str] = None
    Level: str
    InstructorID: int

class CourseUpdate(BaseModel):
    Title: Optional[str] = None
    Description: Optional[str] = None
    Level: Optional[str] = None

class Course(CourseBase):
    CourseID: int
    InstructorID: int
    
    class Config:
        from_attributes = True

class CourseWithDetails(Course):
    InstructorName: str
    ModuleCount: int
    EnrollmentCount: int

class CourseModel:
    @staticmethod
    def create_course(course_data: CourseCreate) -> int:
        query = """
        INSERT INTO Course (InstructorID, Title, Description, Level, CreatedDate)
        VALUES (%s, %s, %s, %s, CURDATE())
        """
        params = (course_data.InstructorID, course_data.Title, 
                 course_data.Description, course_data.Level)
        return db.execute_write(query, params)
    
    @staticmethod
    def get_course_by_id(course_id: int) -> Optional[Course]:
        query = "SELECT * FROM Course WHERE CourseID = %s"
        result = db.execute_query(query, (course_id,))
        return Course(**result[0]) if result else None
    
    @staticmethod
    def get_course_with_details(course_id: int) -> Optional[CourseWithDetails]:
        query = """
        SELECT c.*, i.FirstName, i.LastName,
               (SELECT COUNT(*) FROM Module WHERE CourseID = c.CourseID) as ModuleCount,
               (SELECT COUNT(*) FROM Enrollment WHERE CourseID = c.CourseID) as EnrollmentCount
        FROM Course c
        JOIN Instructor i ON c.InstructorID = i.InstructorID
        WHERE c.CourseID = %s
        """
        result = db.execute_query(query, (course_id,))
        
        if result:
            course_data = result[0]
            course_data['InstructorName'] = f"{course_data['FirstName']} {course_data['LastName']}"
            return CourseWithDetails(**course_data)
        
        return None
    
    @staticmethod
    def get_all_courses() -> List[Course]:
        query = "SELECT * FROM Course ORDER BY CreatedDate DESC"
        results = db.execute_query(query)
        return [Course(**result) for result in results]
    
    @staticmethod
    def get_courses_by_instructor(instructor_id: int) -> List[Course]:
        query = "SELECT * FROM Course WHERE InstructorID = %s ORDER BY CreatedDate DESC"
        results = db.execute_query(query, (instructor_id,))
        return [Course(**result) for result in results]
    
    @staticmethod
    def get_courses_with_details() -> List[CourseWithDetails]:
        query = """
        SELECT c.*, i.FirstName, i.LastName,
               (SELECT COUNT(*) FROM Module WHERE CourseID = c.CourseID) as ModuleCount,
               (SELECT COUNT(*) FROM Enrollment WHERE CourseID = c.CourseID) as EnrollmentCount
        FROM Course c
        JOIN Instructor i ON c.InstructorID = i.InstructorID
        ORDER BY c.CreatedDate DESC
        """
        results = db.execute_query(query)
        
        courses_with_details = []
        for result in results:
            result['InstructorName'] = f"{result['FirstName']} {result['LastName']}"
            courses_with_details.append(CourseWithDetails(**result))
        
        return courses_with_details
    
    @staticmethod
    def update_course(course_id: int, course_data: CourseUpdate) -> bool:
        set_clauses = []
        params = []
        
        for key, value in course_data.dict(exclude_unset=True).items():
            set_clauses.append(f"{key} = %s")
            params.append(value)
        
        if not set_clauses:
            return False
        
        params.append(course_id)
        query = f"UPDATE Course SET {', '.join(set_clauses)} WHERE CourseID = %s"
        return db.execute_update(query, tuple(params))
    
    @staticmethod
    def delete_course(course_id: int) -> bool:
        query = "DELETE FROM Course WHERE CourseID = %s"
        return db.execute_update(query, (course_id,))
    
    @staticmethod
    def get_student_courses(student_id: int) -> List[CourseWithDetails]:
        query = """
        SELECT c.*, i.FirstName, i.LastName,
               (SELECT COUNT(*) FROM Module WHERE CourseID = c.CourseID) as ModuleCount,
               e.EnrollmentDate, e.CourseStatus
        FROM Course c
        JOIN Instructor i ON c.InstructorID = i.InstructorID
        JOIN Enrollment e ON c.CourseID = e.CourseID
        WHERE e.StudentID = %s
        ORDER BY e.EnrollmentDate DESC
        """
        results = db.execute_query(query, (student_id,))
        
        courses = []
        for result in results:
            result['InstructorName'] = f"{result['FirstName']} {result['LastName']}"
            courses.append(CourseWithDetails(**result))
        
        return courses
