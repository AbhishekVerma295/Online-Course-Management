import mysql.connector

db = mysql.connector.connect(host='127.0.0.1', user='root', password='root', database='course_platform')
cursor = db.cursor(dictionary=True)

# Clear login tables
cursor.execute("DELETE FROM STUDENT_LOGIN")
cursor.execute("DELETE FROM INSTRUCTOR_LOGIN")

# Re-insert with correct IDs from STUDENT and INSTRUCTOR tables

# Get actual student IDs
cursor.execute("SELECT StudentID, Email FROM STUDENT")
students = cursor.fetchall()
print("Students found:", len(students))

# Get password hash for 'password123'
import bcrypt
password_hash = bcrypt.hashpw('password123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

for student in students:
    cursor.execute(
        "INSERT INTO STUDENT_LOGIN (StudentID, Email, Password, LastLogin) VALUES (%s, %s, %s, NOW())",
        (student['StudentID'], student['Email'], password_hash)
    )
    print(f"  Added login for: {student['Email']} (ID: {student['StudentID']})")

# Get actual instructor IDs
cursor.execute("SELECT InstructorID, Email FROM INSTRUCTOR")
instructors = cursor.fetchall()
print("\nInstructors found:", len(instructors))

for instructor in instructors:
    cursor.execute(
        "INSERT INTO INSTRUCTOR_LOGIN (InstructorID, Email, Password, LastLogin) VALUES (%s, %s, %s, NOW())",
        (instructor['InstructorID'], instructor['Email'], password_hash)
    )
    print(f"  Added login for: {instructor['Email']} (ID: {instructor['InstructorID']})")

db.commit()
print("\n✅ Login data fixed!")
db.close()
