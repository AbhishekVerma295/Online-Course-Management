from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from .database import db

class InstructorBase(BaseModel):
    FirstName: str
    LastName: str
    Email: EmailStr
    Bio: Optional[str] = None

class InstructorCreate(BaseModel):
    FirstName: str
    LastName: str
    Email: EmailStr
    Bio: Optional[str] = None
    Password: str

class InstructorLogin(BaseModel):
    Email: EmailStr
    Password: str

class Instructor(InstructorBase):
    InstructorID: int
    
    class Config:
        from_attributes = True

class InstructorLoginResponse(BaseModel):
    InstructorID: int
    Email: EmailStr
    FirstName: str
    LastName: str
    access_token: str

class InstructorModel:
    @staticmethod
    def create_instructor(instructor_data: InstructorCreate) -> int:
        query = """
        INSERT INTO Instructor (FirstName, LastName, Email, Bio)
        VALUES (%s, %s, %s, %s)
        """
        params = (instructor_data.FirstName, instructor_data.LastName, 
                 instructor_data.Email, instructor_data.Bio)
        
        instructor_id = db.execute_write(query, params)
        
        if instructor_id:
            # Create login credentials
            login_query = """
            INSERT INTO Instructor_Login (InstructorID, Email, Password)
            VALUES (%s, %s, %s)
            """
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            hashed_password = pwd_context.hash(instructor_data.Password)
            
            login_params = (instructor_id, instructor_data.Email, hashed_password)
            db.execute_write(login_query, login_params)
        
        return instructor_id
    
    @staticmethod
    def get_instructor_by_id(instructor_id: int) -> Optional[Instructor]:
        query = "SELECT * FROM Instructor WHERE InstructorID = %s"
        result = db.execute_query(query, (instructor_id,))
        return Instructor(**result[0]) if result else None
    
    @staticmethod
    def get_instructor_by_email(email: str) -> Optional[Instructor]:
        query = "SELECT * FROM Instructor WHERE Email = %s"
        result = db.execute_query(query, (email,))
        return Instructor(**result[0]) if result else None
    
    @staticmethod
    def authenticate_instructor(email: str, password: str) -> Optional[dict]:
        query = """
        SELECT i.*, il.Password, il.InstructorLoginID
        FROM Instructor i
        JOIN Instructor_Login il ON i.InstructorID = il.InstructorID
        WHERE i.Email = %s
        """
        result = db.execute_query(query, (email,))
        
        if result:
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            
            if pwd_context.verify(password, result[0]['Password']):
                # Update last login
                update_query = "UPDATE Instructor_Login SET LastLogin = NOW() WHERE InstructorLoginID = %s"
                db.execute_update(update_query, (result[0]['InstructorLoginID'],))
                
                return {
                    'InstructorID': result[0]['InstructorID'],
                    'Email': result[0]['Email'],
                    'FirstName': result[0]['FirstName'],
                    'LastName': result[0]['LastName']
                }
        
        return None
    
    @staticmethod
    def get_all_instructors() -> List[Instructor]:
        query = "SELECT * FROM Instructor ORDER BY InstructorID"
        results = db.execute_query(query)
        return [Instructor(**result) for result in results]
    
    @staticmethod
    def update_instructor(instructor_id: int, instructor_data: dict) -> bool:
        set_clauses = []
        params = []
        
        for key, value in instructor_data.items():
            if key != 'InstructorID' and value is not None:
                set_clauses.append(f"{key} = %s")
                params.append(value)
        
        if not set_clauses:
            return False
        
        params.append(instructor_id)
        query = f"UPDATE Instructor SET {', '.join(set_clauses)} WHERE InstructorID = %s"
        return db.execute_update(query, tuple(params))
    
    @staticmethod
    def delete_instructor(instructor_id: int) -> bool:
        query = "DELETE FROM Instructor WHERE InstructorID = %s"
        return db.execute_update(query, (instructor_id,))
