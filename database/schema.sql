-- Online Learning Management System Database Schema
-- Based on ER Diagram Analysis

-- Create Database
CREATE DATABASE IF NOT EXISTS learning_management_system;
USE learning_management_system;

-- STUDENT Table
CREATE TABLE Student (
    StudentID INT PRIMARY KEY AUTO_INCREMENT,
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    Email VARCHAR(100) UNIQUE NOT NULL,
    Phone VARCHAR(15),
    RegDate DATE NOT NULL
);

-- STUDENT_LOGIN Table
CREATE TABLE Student_Login (
    StudentLoginID INT PRIMARY KEY AUTO_INCREMENT,
    StudentID INT UNIQUE NOT NULL,
    Email VARCHAR(100) UNIQUE NOT NULL,
    Password VARCHAR(255) NOT NULL,
    LastLogin DATETIME,
    FOREIGN KEY (StudentID) REFERENCES Student(StudentID) ON DELETE CASCADE
);

-- INSTRUCTOR Table
CREATE TABLE Instructor (
    InstructorID INT PRIMARY KEY AUTO_INCREMENT,
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    Email VARCHAR(100) UNIQUE NOT NULL,
    Bio TEXT
);

-- INSTRUCTOR_LOGIN Table
CREATE TABLE Instructor_Login (
    InstructorLoginID INT PRIMARY KEY AUTO_INCREMENT,
    InstructorID INT UNIQUE NOT NULL,
    Email VARCHAR(100) UNIQUE NOT NULL,
    Password VARCHAR(255) NOT NULL,
    LastLogin DATETIME,
    FOREIGN KEY (InstructorID) REFERENCES Instructor(InstructorID) ON DELETE CASCADE
);

-- COURSE Table
CREATE TABLE Course (
    CourseID INT PRIMARY KEY AUTO_INCREMENT,
    InstructorID INT NOT NULL,
    Title VARCHAR(200) NOT NULL,
    Description TEXT,
    Level VARCHAR(50) NOT NULL CHECK (Level IN ('Beginner', 'Intermediate', 'Advanced')),
    CreatedDate DATE NOT NULL,
    FOREIGN KEY (InstructorID) REFERENCES Instructor(InstructorID) ON DELETE CASCADE
);

-- MODULE Table
CREATE TABLE Module (
    ModuleID INT PRIMARY KEY AUTO_INCREMENT,
    CourseID INT NOT NULL,
    ModuleTitle VARCHAR(200) NOT NULL,
    ModuleOrder INT NOT NULL,
    FOREIGN KEY (CourseID) REFERENCES Course(CourseID) ON DELETE CASCADE,
    UNIQUE KEY (CourseID, ModuleOrder)
);

-- LESSON Table
CREATE TABLE Lesson (
    LessonID INT PRIMARY KEY AUTO_INCREMENT,
    ModuleID INT NOT NULL,
    LessonTitle VARCHAR(200) NOT NULL,
    LessonNumber INT NOT NULL,
    ContentURL VARCHAR(500),
    DurationMinutes INT NOT NULL CHECK (DurationMinutes > 0),
    FOREIGN KEY (ModuleID) REFERENCES Module(ModuleID) ON DELETE CASCADE,
    UNIQUE KEY (ModuleID, LessonNumber)
);

-- ENROLLMENT Table
CREATE TABLE Enrollment (
    EnrollmentID INT PRIMARY KEY AUTO_INCREMENT,
    StudentID INT NOT NULL,
    CourseID INT NOT NULL,
    EnrollmentDate DATE NOT NULL,
    CourseStatus VARCHAR(50) NOT NULL DEFAULT 'Active' CHECK (CourseStatus IN ('Active', 'Completed', 'Dropped')),
    FOREIGN KEY (StudentID) REFERENCES Student(StudentID) ON DELETE CASCADE,
    FOREIGN KEY (CourseID) REFERENCES Course(CourseID) ON DELETE CASCADE,
    UNIQUE KEY (StudentID, CourseID)
);

-- PROGRESS Table
CREATE TABLE Progress (
    ProgressID INT PRIMARY KEY AUTO_INCREMENT,
    StudentID INT NOT NULL,
    LessonID INT NOT NULL,
    ProgressStatus VARCHAR(50) NOT NULL DEFAULT 'Not Started' CHECK (ProgressStatus IN ('Not Started', 'In Progress', 'Completed')),
    CompletedTimestamp DATETIME,
    FOREIGN KEY (StudentID) REFERENCES Student(StudentID) ON DELETE CASCADE,
    FOREIGN KEY (LessonID) REFERENCES Lesson(LessonID) ON DELETE CASCADE,
    UNIQUE KEY (StudentID, LessonID)
);

-- CERTIFICATE Table
CREATE TABLE Certificate (
    CertificateID INT PRIMARY KEY AUTO_INCREMENT,
    StudentID INT NOT NULL,
    CourseID INT NOT NULL,
    IssueDate DATE NOT NULL,
    CertificateURL VARCHAR(500),
    FOREIGN KEY (StudentID) REFERENCES Student(StudentID) ON DELETE CASCADE,
    FOREIGN KEY (CourseID) REFERENCES Course(CourseID) ON DELETE CASCADE,
    UNIQUE KEY (StudentID, CourseID)
);

-- Create Indexes for Performance
CREATE INDEX idx_student_email ON Student(Email);
CREATE INDEX idx_instructor_email ON Instructor(Email);
CREATE INDEX idx_course_instructor ON Course(InstructorID);
CREATE INDEX idx_module_course ON Module(CourseID);
CREATE INDEX idx_lesson_module ON Lesson(ModuleID);
CREATE INDEX idx_enrollment_student ON Enrollment(StudentID);
CREATE INDEX idx_enrollment_course ON Enrollment(CourseID);
CREATE INDEX idx_progress_student ON Progress(StudentID);
CREATE INDEX idx_progress_lesson ON Progress(LessonID);
CREATE INDEX idx_certificate_student ON Certificate(StudentID);
CREATE INDEX idx_certificate_course ON Certificate(CourseID);
