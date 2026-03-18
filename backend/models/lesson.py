from pydantic import BaseModel
from typing import Optional, List
from .database import db

class LessonBase(BaseModel):
    LessonTitle: str
    LessonNumber: int
    ContentURL: Optional[str] = None
    DurationMinutes: int

class LessonCreate(BaseModel):
    ModuleID: int
    LessonTitle: str
    LessonNumber: int
    ContentURL: Optional[str] = None
    DurationMinutes: int

class LessonUpdate(BaseModel):
    LessonTitle: Optional[str] = None
    LessonNumber: Optional[int] = None
    ContentURL: Optional[str] = None
    DurationMinutes: Optional[int] = None

class Lesson(LessonBase):
    LessonID: int
    ModuleID: int
    
    class Config:
        from_attributes = True

class LessonWithProgress(Lesson):
    ProgressStatus: Optional[str] = None
    CompletedTimestamp: Optional[str] = None

class LessonModel:
    @staticmethod
    def create_lesson(lesson_data: LessonCreate) -> int:
        query = """
        INSERT INTO Lesson (ModuleID, LessonTitle, LessonNumber, ContentURL, DurationMinutes)
        VALUES (%s, %s, %s, %s, %s)
        """
        params = (lesson_data.ModuleID, lesson_data.LessonTitle, lesson_data.LessonNumber,
                 lesson_data.ContentURL, lesson_data.DurationMinutes)
        return db.execute_write(query, params)
    
    @staticmethod
    def get_lesson_by_id(lesson_id: int) -> Optional[Lesson]:
        query = "SELECT * FROM Lesson WHERE LessonID = %s"
        result = db.execute_query(query, (lesson_id,))
        return Lesson(**result[0]) if result else None
    
    @staticmethod
    def get_lessons_by_module(module_id: int) -> List[Lesson]:
        query = "SELECT * FROM Lesson WHERE ModuleID = %s ORDER BY LessonNumber"
        results = db.execute_query(query, (module_id,))
        return [Lesson(**result) for result in results]
    
    @staticmethod
    def get_lessons_with_progress(module_id: int, student_id: int) -> List[LessonWithProgress]:
        query = """
        SELECT l.*, p.ProgressStatus, p.CompletedTimestamp
        FROM Lesson l
        LEFT JOIN Progress p ON l.LessonID = p.LessonID AND p.StudentID = %s
        WHERE l.ModuleID = %s
        ORDER BY l.LessonNumber
        """
        results = db.execute_query(query, (student_id, module_id))
        return [LessonWithProgress(**result) for result in results]
    
    @staticmethod
    def update_lesson(lesson_id: int, lesson_data: LessonUpdate) -> bool:
        set_clauses = []
        params = []
        
        for key, value in lesson_data.dict(exclude_unset=True).items():
            set_clauses.append(f"{key} = %s")
            params.append(value)
        
        if not set_clauses:
            return False
        
        params.append(lesson_id)
        query = f"UPDATE Lesson SET {', '.join(set_clauses)} WHERE LessonID = %s"
        return db.execute_update(query, tuple(params))
    
    @staticmethod
    def delete_lesson(lesson_id: int) -> bool:
        query = "DELETE FROM Lesson WHERE LessonID = %s"
        return db.execute_update(query, (lesson_id,))
    
    @staticmethod
    def get_next_lesson_number(module_id: int) -> int:
        query = "SELECT COALESCE(MAX(LessonNumber), 0) + 1 FROM Lesson WHERE ModuleID = %s"
        result = db.execute_query(query, (module_id,))
        return result[0]['COALESCE(MAX(LessonNumber), 0) + 1'] if result else 1
    
    @staticmethod
    def get_course_lessons(course_id: int) -> List[Lesson]:
        query = """
        SELECT l.* FROM Lesson l
        JOIN Module m ON l.ModuleID = m.ModuleID
        WHERE m.CourseID = %s
        ORDER BY m.ModuleOrder, l.LessonNumber
        """
        results = db.execute_query(query, (course_id,))
        return [Lesson(**result) for result in results]
