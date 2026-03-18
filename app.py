from flask import Flask, render_template
import mysql.connector
from datetime import date
from flask import redirect
from dotenv import load_dotenv
import os
from flask_cors import CORS

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
CORS(app, origins=["http://localhost:3000", "http://127.0.0.1:3000"])

db = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", "root"),
    database=os.getenv("DB_NAME", "course_platform")
)

cursor = db.cursor()

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/db-status")
def db_status():
    try:
        cursor.execute("SELECT 1")
        cursor.fetchone()
        return {
            "status": "connected",
            "database": os.getenv("DB_NAME", "course_platform"),
            "host": os.getenv("DB_HOST", "localhost")
        }
    except Exception as e:
        return {
            "status": "disconnected",
            "error": str(e)
        }, 500


@app.route("/courses")
def courses():

    cursor.execute("SELECT CourseID, Title, Level FROM COURSE")
    data = cursor.fetchall()

    return render_template("courses.html", courses=data)


@app.route("/course/<int:course_id>")
def course_details(course_id):

    # Get course title
    cursor.execute("SELECT Title FROM COURSE WHERE CourseID=%s", (course_id,))
    course = cursor.fetchone()

    # Get modules
    cursor.execute("SELECT ModuleID, ModuleTitle FROM MODULE WHERE CourseID=%s", (course_id,))
    modules_data = cursor.fetchall()

    modules = []

    for module in modules_data:

        module_id = module[0]
        module_title = module[1]

        # Get lessons for each module
        cursor.execute("SELECT LessonTitle FROM LESSON WHERE ModuleID=%s", (module_id,))
        lessons = cursor.fetchall()

        lesson_list = [lesson[0] for lesson in lessons]

        modules.append({
            "module_title": module_title,
            "lessons": lesson_list
        })

    return render_template(
    "course_details.html",
    course_title=course[0],
    modules=modules,
    course_id=course_id
)

@app.route("/enroll/<int:course_id>", methods=["POST"])
def enroll(course_id):

    student_id = 1

    # Check if already enrolled
    cursor.execute(
        "SELECT * FROM ENROLLMENT WHERE StudentID=%s AND CourseID=%s",
        (student_id, course_id)
    )

    existing = cursor.fetchone()

    if existing:
        return "You are already enrolled in this course."

    cursor.execute(
        "INSERT INTO ENROLLMENT (StudentID, CourseID, EnrollmentDate, CourseStatus) VALUES (%s,%s,CURDATE(),'In Progress')",
        (student_id, course_id)
    )

    db.commit()

    return "Enrollment Successful!"

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "True").lower() == "true", port=5000)