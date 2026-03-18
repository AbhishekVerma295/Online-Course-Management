-- Sample Seed Data for Online Learning Management System
USE learning_management_system;

-- Insert Sample Students
INSERT INTO Student (FirstName, LastName, Email, Phone, RegDate) VALUES
('John', 'Smith', 'john.smith@email.com', '555-0101', '2024-01-15'),
('Sarah', 'Johnson', 'sarah.johnson@email.com', '555-0102', '2024-01-20'),
('Michael', 'Brown', 'michael.brown@email.com', '555-0103', '2024-02-01'),
('Emily', 'Davis', 'emily.davis@email.com', '555-0104', '2024-02-10'),
('David', 'Wilson', 'david.wilson@email.com', '555-0105', '2024-02-15');

-- Insert Sample Student Login Credentials
INSERT INTO Student_Login (StudentID, Email, Password, LastLogin) VALUES
(1, 'john.smith@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6ukx.LFvO.', '2024-03-18 10:30:00'),
(2, 'sarah.johnson@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6ukx.LFvO.', '2024-03-18 09:15:00'),
(3, 'michael.brown@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6ukx.LFvO.', '2024-03-17 14:20:00'),
(4, 'emily.davis@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6ukx.LFvO.', '2024-03-18 11:45:00'),
(5, 'david.wilson@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6ukx.LFvO.', '2024-03-16 16:30:00');

-- Insert Sample Instructors
INSERT INTO Instructor (FirstName, LastName, Email, Bio) VALUES
('Dr. Robert', 'Anderson', 'robert.anderson@university.edu', 'Professor of Computer Science with 15 years of experience in software engineering and distributed systems.'),
('Prof. Lisa', 'Martinez', 'lisa.martinez@university.edu', 'Expert in web development and modern JavaScript frameworks. Industry experience of 10 years before joining academia.'),
('Dr. James', 'Taylor', 'james.taylor@university.edu', 'Specialist in database systems and data analytics. Author of several books on SQL and NoSQL databases.');

-- Insert Sample Instructor Login Credentials
INSERT INTO Instructor_Login (InstructorID, Email, Password, LastLogin) VALUES
(1, 'robert.anderson@university.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6ukx.LFvO.', '2024-03-18 08:00:00'),
(2, 'lisa.martinez@university.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6ukx.LFvO.', '2024-03-18 12:30:00'),
(3, 'james.taylor@university.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6ukx.LFvO.', '2024-03-17 15:45:00');

-- Insert Sample Courses
INSERT INTO Course (InstructorID, Title, Description, Level, CreatedDate) VALUES
(1, 'Introduction to Python Programming', 'Learn the fundamentals of Python programming from scratch. This course covers variables, data types, control structures, functions, and basic object-oriented programming concepts.', 'Beginner', '2024-01-10'),
(2, 'Advanced React Development', 'Master React.js with advanced concepts including hooks, context API, performance optimization, and building scalable applications.', 'Advanced', '2024-01-15'),
(3, 'Database Design and SQL', 'Comprehensive course on database design principles, SQL queries, normalization, and practical database management.', 'Intermediate', '2024-01-20'),
(1, 'Web Development Fundamentals', 'Learn HTML, CSS, and JavaScript basics to build modern responsive websites from scratch.', 'Beginner', '2024-02-01'),
(2, 'Node.js Backend Development', 'Build scalable backend applications using Node.js, Express, and MongoDB. Learn RESTful API design and authentication.', 'Intermediate', '2024-02-10');

-- Insert Sample Modules
INSERT INTO Module (CourseID, ModuleTitle, ModuleOrder) VALUES
(1, 'Getting Started with Python', 1),
(1, 'Variables and Data Types', 2),
(1, 'Control Structures', 3),
(1, 'Functions and Modules', 4),
(1, 'Object-Oriented Programming', 5),
(2, 'React Fundamentals Review', 1),
(2, 'Advanced Hooks Patterns', 2),
(2, 'State Management with Context', 3),
(2, 'Performance Optimization', 4),
(2, 'Testing React Applications', 5),
(3, 'Database Design Principles', 1),
(3, 'SQL Fundamentals', 2),
(3, 'Advanced Queries and Joins', 3),
(3, 'Database Normalization', 4),
(3, 'Indexing and Performance', 5);

-- Insert Sample Lessons
INSERT INTO Lesson (ModuleID, LessonTitle, LessonNumber, ContentURL, DurationMinutes) VALUES
-- Python Course Lessons
(1, 'Course Introduction and Setup', 1, 'https://example.com/python/intro', 15),
(1, 'Installing Python and IDE', 2, 'https://example.com/python/setup', 20),
(2, 'Variables and Constants', 1, 'https://example.com/python/variables', 25),
(2, 'Data Types in Python', 2, 'https://example.com/python/datatypes', 30),
(2, 'Type Conversion', 3, 'https://example.com/python/conversion', 20),
(3, 'If Statements and Conditions', 1, 'https://example.com/python/if', 25),
(3, 'Loops in Python', 2, 'https://example.com/python/loops', 30),
(3, 'Exception Handling', 3, 'https://example.com/python/exceptions', 25),
(4, 'Defining Functions', 1, 'https://example.com/python/functions', 30),
(4, 'Function Parameters and Return Values', 2, 'https://example.com/python/params', 25),
(4, 'Modules and Packages', 3, 'https://example.com/python/modules', 20),
(5, 'Classes and Objects', 1, 'https://example.com/python/classes', 35),
(5, 'Inheritance and Polymorphism', 2, 'https://example.com/python/inheritance', 30),
-- React Course Lessons
(6, 'React Quick Review', 1, 'https://example.com/react/review', 20),
(6, 'Modern React Features', 2, 'https://example.com/react/features', 25),
(7, 'Custom Hooks Deep Dive', 1, 'https://example.com/react/hooks', 40),
(7, 'useReducer and useCallback', 2, 'https://example.com/react/advanced-hooks', 35),
(8, 'Context API Patterns', 1, 'https://example.com/react/context', 30),
(8, 'Advanced State Management', 2, 'https://example.com/react/state', 35),
-- Database Course Lessons
(11, 'Introduction to Databases', 1, 'https://example.com/db/intro', 20),
(11, 'Entity-Relationship Modeling', 2, 'https://example.com/db/er-modeling', 30),
(12, 'Basic SQL SELECT Queries', 1, 'https://example.com/db/select', 25),
(12, 'INSERT, UPDATE, DELETE', 2, 'https://example.com/db/modification', 20),
(13, 'INNER and OUTER JOINs', 1, 'https://example.com/db/joins', 35),
(13, 'Subqueries and CTEs', 2, 'https://example.com/db/subqueries', 30);

-- Insert Sample Enrollments
INSERT INTO Enrollment (StudentID, CourseID, EnrollmentDate, CourseStatus) VALUES
(1, 1, '2024-01-20', 'Active'),
(1, 3, '2024-01-25', 'Active'),
(2, 1, '2024-01-22', 'Active'),
(2, 2, '2024-02-05', 'Active'),
(3, 1, '2024-02-02', 'Completed'),
(3, 4, '2024-02-10', 'Active'),
(4, 2, '2024-02-08', 'Active'),
(4, 5, '2024-02-15', 'Active'),
(5, 3, '2024-02-12', 'Active'),
(5, 1, '2024-02-18', 'Active');

-- Insert Sample Progress
INSERT INTO Progress (StudentID, LessonID, ProgressStatus, CompletedTimestamp) VALUES
-- John Smith's Progress
(1, 1, 'Completed', '2024-01-21 10:00:00'),
(1, 2, 'Completed', '2024-01-21 10:30:00'),
(1, 3, 'Completed', '2024-01-22 14:00:00'),
(1, 4, 'In Progress', NULL),
(1, 11, 'Completed', '2024-01-26 09:00:00'),
(1, 12, 'Completed', '2024-01-26 10:30:00'),
-- Sarah Johnson's Progress
(2, 1, 'Completed', '2024-01-23 11:00:00'),
(2, 2, 'Completed', '2024-01-23 11:45:00'),
(2, 3, 'In Progress', NULL),
(2, 16, 'Completed', '2024-02-06 15:00:00'),
(2, 17, 'In Progress', NULL),
-- Michael Brown's Progress (Completed Python Course)
(3, 1, 'Completed', '2024-02-03 09:00:00'),
(3, 2, 'Completed', '2024-02-03 09:30:00'),
(3, 3, 'Completed', '2024-02-04 10:00:00'),
(3, 4, 'Completed', '2024-02-04 11:00:00'),
(3, 5, 'Completed', '2024-02-05 14:00:00'),
(3, 6, 'Completed', '2024-02-06 10:00:00'),
(3, 7, 'Completed', '2024-02-07 11:00:00'),
(3, 8, 'Completed', '2024-02-08 09:00:00'),
(3, 9, 'Completed', '2024-02-09 10:30:00'),
(3, 10, 'Completed', '2024-02-10 14:00:00'),
(3, 11, 'Completed', '2024-02-11 09:00:00'),
(3, 12, 'Completed', '2024-02-12 10:00:00'),
(3, 13, 'Completed', '2024-02-13 11:00:00'),
(3, 14, 'Completed', '2024-02-14 09:30:00'),
(3, 15, 'Completed', '2024-02-15 10:00:00');

-- Insert Sample Certificates
INSERT INTO Certificate (StudentID, CourseID, IssueDate, CertificateURL) VALUES
(3, 1, '2024-02-15', 'https://example.com/certificates/python_michael_brown.pdf');

-- Note: Passwords are hashed using bcrypt. The plain text password for all test accounts is "password123"
