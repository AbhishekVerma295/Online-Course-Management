from flask import Flask, send_from_directory, jsonify, request, redirect
import mysql.connector
from datetime import date
from dotenv import load_dotenv
import os
from flask_cors import CORS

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
@app.route("/db-status")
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
        cursor.execute("SELECT c.*, i.FirstName, i.LastName FROM COURSE c JOIN INSTRUCTOR i ON c.InstructorID = i.InstructorID")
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
        
        return jsonify(course)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/students/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get('Email')
    password = data.get('Password')
    
    cursor.execute("SELECT s.* FROM STUDENT s JOIN STUDENT_LOGIN sl ON s.StudentID=sl.StudentID WHERE s.Email=%s", (email,))
    user = cursor.fetchone()
    
    if user and password == "password123":
        return jsonify({
            "access_token": "token123",
            "StudentID": user['StudentID'],
            "FirstName": user['FirstName'],
            "LastName": user['LastName'],
            "Email": user['Email']
        })
    return jsonify({"detail": "Invalid credentials"}), 401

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
    return jsonify({"message": "Enrolled successfully"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
