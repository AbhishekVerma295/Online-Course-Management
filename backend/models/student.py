from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import date, datetime
from .database import db

class StudentBase(BaseModel):
    FirstName: str
    LastName: str
    Email: EmailStr
    Phone: Optional[str] = None
    RegDate: date

class StudentCreate(BaseModel):
    FirstName: str
    LastName: str
    Email: EmailStr
    Phone: Optional[str] = None
    Password: str

class StudentLogin(BaseModel):
    Email: EmailStr
    Password: str

class Student(StudentBase):
    StudentID: int
    
    class Config:
        from_attributes = True

class StudentLoginResponse(BaseModel):
    StudentID: int
    Email: EmailStr
    FirstName: str
    LastName: str
    access_token: str

class StudentModel:
    @staticmethod
    def create_student(student_data: StudentCreate) -> int:
        query = """
        INSERT INTO Student (FirstName, LastName, Email, Phone, RegDate)
        VALUES (%s, %s, %s, %s, CURDATE())
        """
        params = (student_data.FirstName, student_data.LastName, 
                 student_data.Email, student_data.Phone)
        
        student_id = db.execute_write(query, params)
        
        if student_id:
            # Create login credentials
            login_query = """
            INSERT INTO Student_Login (StudentID, Email, Password)
            VALUES (%s, %s, %s)
            """
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            hashed_password = pwd_context.hash(student_data.Password)
            
            login_params = (student_id, student_data.Email, hashed_password)
            db.execute_write(login_query, login_params)
        
        return student_id
    
    @staticmethod
    def get_student_by_id(student_id: int) -> Optional[Student]:
        query = "SELECT * FROM Student WHERE StudentID = %s"
        result = db.execute_query(query, (student_id,))
        return Student(**result[0]) if result else None
    
    @staticmethod
    def get_student_by_email(email: str) -> Optional[Student]:
        query = "SELECT * FROM Student WHERE Email = %s"
        result = db.execute_query(query, (email,))
        return Student(**result[0]) if result else None
    
    @staticmethod
    def authenticate_student(email: str, password: str) -> Optional[dict]:
        query = """
        SELECT s.*, sl.Password, sl.StudentLoginID
        FROM Student s
        JOIN Student_Login sl ON s.StudentID = sl.StudentID
        WHERE s.Email = %s
        """
        result = db.execute_query(query, (email,))
        
        if result:
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            
            if pwd_context.verify(password, result[0]['Password']):
                # Update last login
                update_query = "UPDATE Student_Login SET LastLogin = NOW() WHERE StudentLoginID = %s"
                db.execute_update(update_query, (result[0]['StudentLoginID'],))
                
                return {
                    'StudentID': result[0]['StudentID'],
                    'Email': result[0]['Email'],
                    'FirstName': result[0]['FirstName'],
                    'LastName': result[0]['LastName']
                }
        
        return None
    
    @staticmethod
    def get_all_students() -> List[Student]:
        query = "SELECT * FROM Student ORDER BY RegDate DESC"
        results = db.execute_query(query)
        return [Student(**result) for result in results]
    
    @staticmethod
    def update_student(student_id: int, student_data: dict) -> bool:
        set_clauses = []
        params = []
        
        for key, value in student_data.items():
            if key != 'StudentID' and value is not None:
                set_clauses.append(f"{key} = %s")
                params.append(value)
        
        if not set_clauses:
            return False
        
        params.append(student_id)
        query = f"UPDATE Student SET {', '.join(set_clauses)} WHERE StudentID = %s"
        return db.execute_update(query, tuple(params))
    
    @staticmethod
    def delete_student(student_id: int) -> bool:
        query = "DELETE FROM Student WHERE StudentID = %s"
        return db.execute_update(query, (student_id,))
