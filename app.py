from flask import Flask, send_from_directory, jsonify, request, redirect
import mysql.connector
from datetime import date
from dotenv import load_dotenv
import os
from flask_cors import CORS
import bcrypt

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Database connection
db = mysql.connector.connect(
    host=os.getenv("DB_HOST", "127.0.0.1"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", "root"),
    database=os.getenv("DB_NAME", "course_platform")
)
cursor = db.cursor(dictionary=True)

# Serve static HTML/CSS/JS files
@app.route('/')
def index():
    return send_from_directory('frontend_plain', 'index.html')

@app.route('/<path:filename>')
def serve_file(filename):
    return send_from_directory('frontend_plain', filename)

# API Routes
@app.route("/debug-users")
def debug_users():
    try:
        cursor.execute("SELECT StudentID, Email FROM STUDENT_LOGIN")
        students = cursor.fetchall()
        cursor.execute("SELECT InstructorID, Email FROM INSTRUCTOR_LOGIN")
        instructors = cursor.fetchall()
        return jsonify({
            "students": students,
            "instructors": instructors,
            "db_name": os.getenv("DB_NAME")
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
def db_status():
    try:
        cursor.execute("SELECT 1")
        cursor.fetchone()
        return jsonify({"status": "connected", "database": os.getenv("DB_NAME")})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/courses")
def get_courses():
    try:
        cursor.execute("""
            SELECT c.*, i.FirstName, i.LastName,
                   (SELECT COUNT(*) FROM ENROLLMENT e WHERE e.CourseID = c.CourseID AND e.CourseStatus = 'Active') as EnrollmentCount
            FROM COURSE c 
            JOIN INSTRUCTOR i ON c.InstructorID = i.InstructorID
        """)
        courses = cursor.fetchall()
        for course in courses:
            course['InstructorName'] = f"{course['FirstName']} {course['LastName']}"
        return jsonify(courses)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/courses/<int:course_id>")
def get_course(course_id):
    try:
        cursor.execute("SELECT * FROM COURSE WHERE CourseID=%s", (course_id,))
        course = cursor.fetchone()
        if not course:
            return jsonify({"error": "Course not found"}), 404
        
        cursor.execute("SELECT FirstName, LastName FROM INSTRUCTOR WHERE InstructorID=%s", (course['InstructorID'],))
        instructor = cursor.fetchone()
        course['InstructorName'] = f"{instructor['FirstName']} {instructor['LastName']}" if instructor else "Unknown"
        
        cursor.execute("SELECT COUNT(*) as count FROM MODULE WHERE CourseID=%s", (course_id,))
        course['ModuleCount'] = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM ENROLLMENT WHERE CourseID=%s AND CourseStatus='Active'", (course_id,))
        course['EnrollmentCount'] = cursor.fetchone()['count']
        
        return jsonify(course)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/students/login", methods=["POST"])
def student_login():
    data = request.get_json()
    email = data.get('Email')
    password = data.get('Password')
    
    cursor.execute("SELECT s.*, sl.Password as hashed_password FROM STUDENT s JOIN STUDENT_LOGIN sl ON s.StudentID=sl.StudentID WHERE s.Email=%s", (email,))
    user = cursor.fetchone()
    
    if user and bcrypt.checkpw(password.encode('utf-8'), user['hashed_password'].encode('utf-8')):
        return jsonify({
            "access_token": "student_token",
            "user_type": "student",
            "StudentID": user['StudentID'],
            "FirstName": user['FirstName'],
            "LastName": user['LastName'],
            "Email": user['Email']
        })
    return jsonify({"detail": "Invalid credentials"}), 401

@app.route("/instructors/login", methods=["POST"])
def instructor_login():
    data = request.get_json()
    email = data.get('Email')
    password = data.get('Password')
    
    cursor.execute("SELECT i.*, il.Password as hashed_password FROM INSTRUCTOR i JOIN INSTRUCTOR_LOGIN il ON i.InstructorID=il.InstructorID WHERE i.Email=%s", (email,))
    user = cursor.fetchone()
    
    if user and bcrypt.checkpw(password.encode('utf-8'), user['hashed_password'].encode('utf-8')):
        return jsonify({
            "access_token": "instructor_token",
            "user_type": "instructor",
            "InstructorID": user['InstructorID'],
            "FirstName": user['FirstName'],
            "LastName": user['LastName'],
            "Email": user['Email']
        })
    return jsonify({"detail": "Invalid credentials"}), 401

@app.route("/students/register", methods=["POST"])
def student_register():
    data = request.get_json()
    
    try:
        cursor.execute("SELECT * FROM STUDENT WHERE Email=%s", (data['Email'],))
        if cursor.fetchone():
            return jsonify({"detail": "Email already registered"}), 400
        
        cursor.execute(
            "INSERT INTO STUDENT (FirstName, LastName, Email, Phone, RegDate) VALUES (%s, %s, %s, %s, CURDATE())",
            (data['FirstName'], data['LastName'], data['Email'], data.get('Phone', ''))
        )
        student_id = cursor.lastrowid
        
        cursor.execute(
            "INSERT INTO STUDENT_LOGIN (StudentID, Email, Password) VALUES (%s, %s, %s)",
            (student_id, data['Email'], bcrypt.hashpw(data['Password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8'))
        )
        
        db.commit()
        return jsonify({"message": "Student registered successfully", "StudentID": student_id})
    except Exception as e:
        db.rollback()
        return jsonify({"detail": str(e)}), 500

@app.route("/instructors/register", methods=["POST"])
def instructor_register():
    data = request.get_json()
    
    try:
        cursor.execute("SELECT * FROM INSTRUCTOR WHERE Email=%s", (data['Email'],))
        if cursor.fetchone():
            return jsonify({"detail": "Email already registered"}), 400
        
        cursor.execute(
            "INSERT INTO INSTRUCTOR (FirstName, LastName, Email, Bio) VALUES (%s, %s, %s, %s)",
            (data['FirstName'], data['LastName'], data['Email'], data.get('Bio', ''))
        )
        instructor_id = cursor.lastrowid
        
        cursor.execute(
            "INSERT INTO INSTRUCTOR_LOGIN (InstructorID, Email, Password) VALUES (%s, %s, %s)",
            (instructor_id, data['Email'], bcrypt.hashpw(data['Password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8'))
        )
        
        db.commit()
        return jsonify({"message": "Instructor registered successfully", "InstructorID": instructor_id})
    except Exception as e:
        db.rollback()
        return jsonify({"detail": str(e)}), 500

@app.route("/enrollments/", methods=["POST"])
def create_enrollment():
    data = request.get_json()
    student_id = data.get('StudentID')
    course_id = data.get('CourseID')
    
    cursor.execute("SELECT * FROM ENROLLMENT WHERE StudentID=%s AND CourseID=%s", (student_id, course_id))
    if cursor.fetchone():
        return jsonify({"detail": "Already enrolled"}), 400
    
    cursor.execute(
        "INSERT INTO ENROLLMENT (StudentID, CourseID, EnrollmentDate, CourseStatus) VALUES (%s, %s, CURDATE(), 'Active')",
        (student_id, course_id)
    )
    db.commit()
    return jsonify({"message": "Enrolled successfully", "EnrollmentID": cursor.lastrowid})

@app.route("/students/<int:student_id>/enrollments")
def get_student_enrollments(student_id):
    try:
        cursor.execute("""
            SELECT e.*, c.Title, c.Description, c.Level, c.InstructorID,
                   i.FirstName, i.LastName 
            FROM ENROLLMENT e
            JOIN COURSE c ON e.CourseID = c.CourseID
            JOIN INSTRUCTOR i ON c.InstructorID = i.InstructorID
            WHERE e.StudentID = %s AND e.CourseStatus = 'Active'
        """, (student_id,))
        enrollments = cursor.fetchall()
        for e in enrollments:
            e['InstructorName'] = f"{e['FirstName']} {e['LastName']}"
        return jsonify(enrollments)
    except Exception as err:
        return jsonify({"error": str(err)}), 500

@app.route("/students/<int:student_id>/courses/<int:course_id>/enrollment")
def check_enrollment(student_id, course_id):
    try:
        cursor.execute(
            "SELECT * FROM ENROLLMENT WHERE StudentID=%s AND CourseID=%s AND CourseStatus='Active'",
            (student_id, course_id)
        )
        enrollment = cursor.fetchone()
        if enrollment:
            return jsonify({"enrolled": True, "enrollment": enrollment})
        return jsonify({"enrolled": False})
    except Exception as err:
        return jsonify({"error": str(err)}), 500

@app.route("/courses/<int:course_id>/modules")
def get_course_modules(course_id):
    try:
        cursor.execute(
            "SELECT * FROM MODULE WHERE CourseID=%s ORDER BY ModuleOrder",
            (course_id,)
        )
        modules = cursor.fetchall()
        return jsonify(modules)
    except Exception as err:
        return jsonify({"error": str(err)}), 500

@app.route("/modules/<int:module_id>/lessons")
def get_module_lessons(module_id):
    try:
        cursor.execute(
            "SELECT * FROM LESSON WHERE ModuleID=%s ORDER BY LessonNumber",
            (module_id,)
        )
        lessons = cursor.fetchall()
        return jsonify(lessons)
    except Exception as err:
        return jsonify({"error": str(err)}), 500

# Lesson Completion API - Uses PROGRESS table
@app.route("/students/<int:student_id>/lessons/<int:lesson_id>/completion")
def get_lesson_completion(student_id, lesson_id):
    try:
        cursor.execute(
            "SELECT * FROM PROGRESS WHERE StudentID=%s AND LessonID=%s AND ProgressStatus='Completed'",
            (student_id, lesson_id)
        )
        completion = cursor.fetchone()
        if completion:
            return jsonify({"completed": True, "completion_date": completion['CompletedTimestamp']})
        return jsonify({"completed": False})
    except Exception as err:
        return jsonify({"error": str(err)}), 500

@app.route("/students/<int:student_id>/lessons/<int:lesson_id>/complete", methods=["POST"])
def complete_lesson(student_id, lesson_id):
    try:
        # Check if already completed
        cursor.execute(
            "SELECT * FROM PROGRESS WHERE StudentID=%s AND LessonID=%s",
            (student_id, lesson_id)
        )
        existing = cursor.fetchone()
        
        if existing:
            # Update existing record
            cursor.execute(
                "UPDATE PROGRESS SET ProgressStatus='Completed', CompletedTimestamp=NOW() WHERE StudentID=%s AND LessonID=%s",
                (student_id, lesson_id)
            )
        else:
            # Insert new record
            cursor.execute(
                "INSERT INTO PROGRESS (StudentID, LessonID, ProgressStatus, CompletedTimestamp) VALUES (%s, %s, 'Completed', NOW())",
                (student_id, lesson_id)
            )
        
        db.commit()
        return jsonify({"message": "Lesson marked as completed", "completed": True})
    except Exception as err:
        db.rollback()
        return jsonify({"error": str(err)}), 500

@app.route("/students/<int:student_id>/lessons/<int:lesson_id>/complete", methods=["DELETE"])
def uncomplete_lesson(student_id, lesson_id):
    try:
        cursor.execute(
            "UPDATE PROGRESS SET ProgressStatus='Not Started', CompletedTimestamp=NULL WHERE StudentID=%s AND LessonID=%s",
            (student_id, lesson_id)
        )
        db.commit()
        return jsonify({"message": "Lesson marked as incomplete", "completed": False})
    except Exception as err:
        db.rollback()
        return jsonify({"error": str(err)}), 500

@app.route("/students/<int:student_id>/courses/<int:course_id>/progress")
def get_course_progress(student_id, course_id):
    try:
        # Get all lessons for this course with completion status
        cursor.execute("""
            SELECT l.LessonID, l.ModuleID, m.ModuleName, l.LessonTitle, l.LessonNumber,
                   CASE WHEN p.StudentID IS NOT NULL AND p.ProgressStatus='Completed' THEN TRUE ELSE FALSE END as completed,
                   p.CompletedTimestamp
            FROM LESSON l
            JOIN MODULE m ON l.ModuleID = m.ModuleID
            LEFT JOIN PROGRESS p ON l.LessonID = p.LessonID AND p.StudentID = %s
            WHERE m.CourseID = %s
            ORDER BY m.ModuleOrder, l.LessonNumber
        """, (student_id, course_id))
        lessons = cursor.fetchall()
        
        # Calculate module completion
        modules_data = {}
        for lesson in lessons:
            module_id = lesson['ModuleID']
            if module_id not in modules_data:
                modules_data[module_id] = {
                    'module_id': module_id,
                    'module_name': lesson['ModuleName'],
                    'total_lessons': 0,
                    'completed_lessons': 0,
                    'lessons': []
                }
            modules_data[module_id]['total_lessons'] += 1
            if lesson['completed']:
                modules_data[module_id]['completed_lessons'] += 1
            modules_data[module_id]['lessons'].append({
                'lesson_id': lesson['LessonID'],
                'lesson_title': lesson['LessonTitle'],
                'lesson_order': lesson['LessonNumber'],
                'completed': bool(lesson['completed']),
                'completion_date': lesson['CompletedTimestamp']
            })
        
        # Calculate module completion status
        completed_modules = 0
        for module_id in modules_data:
            m = modules_data[module_id]
            m['completed'] = m['total_lessons'] > 0 and m['completed_lessons'] == m['total_lessons']
            if m['completed']:
                completed_modules += 1
        
        # Calculate course completion status
        total_modules = len(modules_data)
        course_completed = total_modules > 0 and completed_modules == total_modules
        completion_percentage = (completed_modules / total_modules * 100) if total_modules > 0 else 0
        
        # Check if course is already marked as completed in enrollment
        cursor.execute(
            "SELECT CourseStatus FROM ENROLLMENT WHERE StudentID=%s AND CourseID=%s",
            (student_id, course_id)
        )
        enrollment = cursor.fetchone()
        enrollment_status = enrollment['CourseStatus'] if enrollment else 'Active'
        
        # Check if certificate already exists
        cursor.execute(
            "SELECT * FROM CERTIFICATE WHERE StudentID=%s AND CourseID=%s",
            (student_id, course_id)
        )
        certificate = cursor.fetchone()
        
        return jsonify({
            'course_id': course_id,
            'student_id': student_id,
            'modules': list(modules_data.values()),
            'total_lessons': len(lessons),
            'completed_lessons': sum(1 for l in lessons if l['completed']),
            'total_modules': total_modules,
            'completed_modules': completed_modules,
            'completion_percentage': completion_percentage,
            'course_completed': course_completed,
            'enrollment_status': enrollment_status,
            'certificate': certificate
        })
    except Exception as err:
        return jsonify({"error": str(err)}), 500

# Course Completion API
@app.route("/students/<int:student_id>/courses/<int:course_id>/complete", methods=["POST"])
def complete_course(student_id, course_id):
    try:
        # Update enrollment status to completed
        cursor.execute(
            "UPDATE ENROLLMENT SET CourseStatus='Completed' WHERE StudentID=%s AND CourseID=%s",
            (student_id, course_id)
        )
        db.commit()
        return jsonify({"message": "Course marked as completed", "completed": True})
    except Exception as err:
        db.rollback()
        return jsonify({"error": str(err)}), 500

# Certificate Generation API
@app.route("/students/<int:student_id>/courses/<int:course_id>/certificate", methods=["POST"])
def generate_certificate(student_id, course_id):
    try:
        # Check if certificate already exists
        cursor.execute(
            "SELECT * FROM CERTIFICATE WHERE StudentID=%s AND CourseID=%s",
            (student_id, course_id)
        )
        if cursor.fetchone():
            return jsonify({"error": "Certificate already generated"}), 400
        
        # Get student and course details
        cursor.execute("SELECT FirstName, LastName FROM STUDENT WHERE StudentID=%s", (student_id,))
        student = cursor.fetchone()
        
        cursor.execute("SELECT Title FROM COURSE WHERE CourseID=%s", (course_id,))
        course = cursor.fetchone()
        
        if not student or not course:
            return jsonify({"error": "Student or course not found"}), 404
        
        # Generate certificate code
        import random
        import string
        certificate_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        
        # Create certificate
        cursor.execute(
            "INSERT INTO CERTIFICATE (StudentID, CourseID, IssueDate, CertificateURL) VALUES (%s, %s, CURDATE(), %s)",
            (student_id, course_id, certificate_code)
        )
        db.commit()
        
        return jsonify({
            "message": "Certificate generated successfully",
            "certificate_id": cursor.lastrowid,
            "student_name": f"{student['FirstName']} {student['LastName']}",
            "course_name": course['Title'],
            "certificate_code": certificate_code
        })
    except Exception as err:
        db.rollback()
        return jsonify({"error": str(err)}), 500

@app.route("/students/<int:student_id>/certificates")
def get_student_certificates(student_id):
    try:
        cursor.execute("""
            SELECT c.CertificateID, c.IssueDate, c.CertificateURL, 
                   co.Title as course_title, s.FirstName, s.LastName
            FROM CERTIFICATE c
            JOIN COURSE co ON c.CourseID = co.CourseID
            JOIN STUDENT s ON c.StudentID = s.StudentID
            WHERE c.StudentID = %s
            ORDER BY c.IssueDate DESC
        """, (student_id,))
        certificates = cursor.fetchall()
        
        # Format certificates
        formatted_certificates = []
        for cert in certificates:
            formatted_certificates.append({
                'certificate_id': cert['CertificateID'],
                'course_title': cert['course_title'],
                'student_name': f"{cert['FirstName']} {cert['LastName']}",
                'issue_date': cert['IssueDate'],
                'certificate_code': cert['CertificateURL']
            })
        
        return jsonify(formatted_certificates)
    except Exception as err:
        return jsonify({"error": str(err)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
