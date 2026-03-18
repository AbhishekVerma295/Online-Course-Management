from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from .database import db

class ProgressBase(BaseModel):
    ProgressStatus: str
    CompletedTimestamp: Optional[datetime] = None

class ProgressCreate(BaseModel):
    StudentID: int
    LessonID: int
    ProgressStatus: str = "Not Started"

class ProgressUpdate(BaseModel):
    ProgressStatus: str

class Progress(ProgressBase):
    ProgressID: int
    StudentID: int
    LessonID: int
    
    class Config:
        from_attributes = True

class ProgressWithDetails(Progress):
    StudentName: str
    LessonTitle: str
    CourseTitle: str
    ModuleTitle: str

class ProgressModel:
    @staticmethod
    def create_or_update_progress(student_id: int, lesson_id: int, status: str) -> bool:
        # Check if progress record exists
        query = "SELECT ProgressID FROM Progress WHERE StudentID = %s AND LessonID = %s"
        result = db.execute_query(query, (student_id, lesson_id))
        
        if result:
            # Update existing progress
            if status == "Completed":
                update_query = """
                UPDATE Progress 
                SET ProgressStatus = %s, CompletedTimestamp = NOW() 
                WHERE StudentID = %s AND LessonID = %s
                """
            else:
                update_query = """
                UPDATE Progress 
                SET ProgressStatus = %s 
                WHERE StudentID = %s AND LessonID = %s
                """
            
            return db.execute_update(update_query, (status, student_id, lesson_id))
        else:
            # Create new progress record
            if status == "Completed":
                insert_query = """
                INSERT INTO Progress (StudentID, LessonID, ProgressStatus, CompletedTimestamp)
                VALUES (%s, %s, %s, NOW())
                """
            else:
                insert_query = """
                INSERT INTO Progress (StudentID, LessonID, ProgressStatus)
                VALUES (%s, %s, %s)
                """
            
            return db.execute_write(insert_query, (student_id, lesson_id, status)) > 0
    
    @staticmethod
    def get_progress_by_id(progress_id: int) -> Optional[Progress]:
        query = "SELECT * FROM Progress WHERE ProgressID = %s"
        result = db.execute_query(query, (progress_id,))
        return Progress(**result[0]) if result else None
    
    @staticmethod
    def get_student_progress(student_id: int, lesson_id: int) -> Optional[Progress]:
        query = "SELECT * FROM Progress WHERE StudentID = %s AND LessonID = %s"
        result = db.execute_query(query, (student_id, lesson_id))
        return Progress(**result[0]) if result else None
    
    @staticmethod
    def get_student_course_progress(student_id: int, course_id: int) -> List[ProgressWithDetails]:
        query = """
        SELECT p.*, s.FirstName, s.LastName, l.LessonTitle, c.Title, m.ModuleTitle
        FROM Progress p
        JOIN Student s ON p.StudentID = s.StudentID
        JOIN Lesson l ON p.LessonID = l.LessonID
        JOIN Module m ON l.ModuleID = m.ModuleID
        JOIN Course c ON m.CourseID = c.CourseID
        WHERE p.StudentID = %s AND c.CourseID = %s
        ORDER BY m.ModuleOrder, l.LessonNumber
        """
        results = db.execute_query(query, (student_id, course_id))
        
        progress_list = []
        for result in results:
            result['StudentName'] = f"{result['FirstName']} {result['LastName']}"
            result['CourseTitle'] = result['Title']
            progress_list.append(ProgressWithDetails(**result))
        
        return progress_list
    
    @staticmethod
    def get_student_all_progress(student_id: int) -> List[ProgressWithDetails]:
        query = """
        SELECT p.*, s.FirstName, s.LastName, l.LessonTitle, c.Title, m.ModuleTitle
        FROM Progress p
        JOIN Student s ON p.StudentID = s.StudentID
        JOIN Lesson l ON p.LessonID = l.LessonID
        JOIN Module m ON l.ModuleID = m.ModuleID
        JOIN Course c ON m.CourseID = c.CourseID
        WHERE p.StudentID = %s
        ORDER BY c.Title, m.ModuleOrder, l.LessonNumber
        """
        results = db.execute_query(query, (student_id,))
        
        progress_list = []
        for result in results:
            result['StudentName'] = f"{result['FirstName']} {result['LastName']}"
            result['CourseTitle'] = result['Title']
            progress_list.append(ProgressWithDetails(**result))
        
        return progress_list
    
    @staticmethod
    def get_lesson_progress(lesson_id: int) -> List[ProgressWithDetails]:
        query = """
        SELECT p.*, s.FirstName, s.LastName, l.LessonTitle, c.Title, m.ModuleTitle
        FROM Progress p
        JOIN Student s ON p.StudentID = s.StudentID
        JOIN Lesson l ON p.LessonID = l.LessonID
        JOIN Module m ON l.ModuleID = m.ModuleID
        JOIN Course c ON m.CourseID = c.CourseID
        WHERE p.LessonID = %s
        ORDER BY s.LastName, s.FirstName
        """
        results = db.execute_query(query, (lesson_id,))
        
        progress_list = []
        for result in results:
            result['StudentName'] = f"{result['FirstName']} {result['LastName']}"
            result['CourseTitle'] = result['Title']
            progress_list.append(ProgressWithDetails(**result))
        
        return progress_list
    
    @staticmethod
    def get_course_progress_summary(student_id: int, course_id: int) -> dict:
        query = """
        SELECT 
            COUNT(*) as total_lessons,
            SUM(CASE WHEN p.ProgressStatus = 'Completed' THEN 1 ELSE 0 END) as completed_lessons,
            SUM(CASE WHEN p.ProgressStatus = 'In Progress' THEN 1 ELSE 0 END) as in_progress_lessons,
            SUM(CASE WHEN p.ProgressStatus = 'Not Started' THEN 1 ELSE 0 END) as not_started_lessons
        FROM Lesson l
        JOIN Module m ON l.ModuleID = m.ModuleID
        LEFT JOIN Progress p ON l.LessonID = p.LessonID AND p.StudentID = %s
        WHERE m.CourseID = %s
        """
        result = db.execute_query(query, (student_id, course_id))
        
        if result:
            summary = result[0]
            total = summary['total_lessons']
            completed = summary['completed_lessons'] or 0
            progress_percentage = (completed / total * 100) if total > 0 else 0
            
            return {
                'total_lessons': total,
                'completed_lessons': completed,
                'in_progress_lessons': summary['in_progress_lessons'] or 0,
                'not_started_lessons': summary['not_started_lessons'] or 0,
                'progress_percentage': round(progress_percentage, 2)
            }
        
        return {
            'total_lessons': 0,
            'completed_lessons': 0,
            'in_progress_lessons': 0,
            'not_started_lessons': 0,
            'progress_percentage': 0
        }
    
    @staticmethod
    def mark_lesson_completed(student_id: int, lesson_id: int) -> bool:
        return ProgressModel.create_or_update_progress(student_id, lesson_id, "Completed")
    
    @staticmethod
    def mark_lesson_in_progress(student_id: int, lesson_id: int) -> bool:
        return ProgressModel.create_or_update_progress(student_id, lesson_id, "In Progress")
    
    @staticmethod
    def is_lesson_completed(student_id: int, lesson_id: int) -> bool:
        query = """
        SELECT ProgressStatus FROM Progress 
        WHERE StudentID = %s AND LessonID = %s
        """
        result = db.execute_query(query, (student_id, lesson_id))
        return result[0]['ProgressStatus'] == 'Completed' if result else False
    
    @staticmethod
    def is_course_completed(student_id: int, course_id: int) -> bool:
        query = """
        SELECT COUNT(*) as total,
               SUM(CASE WHEN p.ProgressStatus = 'Completed' THEN 1 ELSE 0 END) as completed
        FROM Lesson l
        JOIN Module m ON l.ModuleID = m.ModuleID
        LEFT JOIN Progress p ON l.LessonID = p.LessonID AND p.StudentID = %s
        WHERE m.CourseID = %s
        """
        result = db.execute_query(query, (student_id, course_id))
        
        if result:
            total = result[0]['total']
            completed = result[0]['completed'] or 0
            return total > 0 and total == completed
        
        return False
