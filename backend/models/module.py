from pydantic import BaseModel
from typing import Optional, List
from .database import db

class ModuleBase(BaseModel):
    ModuleTitle: str
    ModuleOrder: int

class ModuleCreate(BaseModel):
    CourseID: int
    ModuleTitle: str
    ModuleOrder: int

class ModuleUpdate(BaseModel):
    ModuleTitle: Optional[str] = None
    ModuleOrder: Optional[int] = None

class Module(ModuleBase):
    ModuleID: int
    CourseID: int
    
    class Config:
        from_attributes = True

class ModuleWithDetails(Module):
    LessonCount: int

class ModuleModel:
    @staticmethod
    def create_module(module_data: ModuleCreate) -> int:
        query = """
        INSERT INTO Module (CourseID, ModuleTitle, ModuleOrder)
        VALUES (%s, %s, %s)
        """
        params = (module_data.CourseID, module_data.ModuleTitle, module_data.ModuleOrder)
        return db.execute_write(query, params)
    
    @staticmethod
    def get_module_by_id(module_id: int) -> Optional[Module]:
        query = "SELECT * FROM Module WHERE ModuleID = %s"
        result = db.execute_query(query, (module_id,))
        return Module(**result[0]) if result else None
    
    @staticmethod
    def get_modules_by_course(course_id: int) -> List[Module]:
        query = "SELECT * FROM Module WHERE CourseID = %s ORDER BY ModuleOrder"
        results = db.execute_query(query, (course_id,))
        return [Module(**result) for result in results]
    
    @staticmethod
    def get_modules_with_details(course_id: int) -> List[ModuleWithDetails]:
        query = """
        SELECT m.*, (SELECT COUNT(*) FROM Lesson WHERE ModuleID = m.ModuleID) as LessonCount
        FROM Module m
        WHERE m.CourseID = %s
        ORDER BY m.ModuleOrder
        """
        results = db.execute_query(query, (course_id,))
        return [ModuleWithDetails(**result) for result in results]
    
    @staticmethod
    def update_module(module_id: int, module_data: ModuleUpdate) -> bool:
        set_clauses = []
        params = []
        
        for key, value in module_data.dict(exclude_unset=True).items():
            set_clauses.append(f"{key} = %s")
            params.append(value)
        
        if not set_clauses:
            return False
        
        params.append(module_id)
        query = f"UPDATE Module SET {', '.join(set_clauses)} WHERE ModuleID = %s"
        return db.execute_update(query, tuple(params))
    
    @staticmethod
    def delete_module(module_id: int) -> bool:
        query = "DELETE FROM Module WHERE ModuleID = %s"
        return db.execute_update(query, (module_id,))
    
    @staticmethod
    def get_next_module_order(course_id: int) -> int:
        query = "SELECT COALESCE(MAX(ModuleOrder), 0) + 1 FROM Module WHERE CourseID = %s"
        result = db.execute_query(query, (course_id,))
        return result[0]['COALESCE(MAX(ModuleOrder), 0) + 1'] if result else 1
