import mysql.connector

# Connect to database
db = mysql.connector.connect(
    host='127.0.0.1',
    user='root',
    password='root',
    database='course_platform'
)
cursor = db.cursor(dictionary=True)

# Check students
print("=== STUDENT_LOGIN ===")
cursor.execute("SELECT StudentID, Email FROM STUDENT_LOGIN")
for row in cursor.fetchall():
    print(f"  {row['StudentID']}: {row['Email']}")

# Check instructors
print("\n=== INSTRUCTOR_LOGIN ===")
cursor.execute("SELECT InstructorID, Email FROM INSTRUCTOR_LOGIN")
for row in cursor.fetchall():
    print(f"  {row['InstructorID']}: {row['Email']}")

# Verify john.smith login
print("\n=== Testing john.smith login ===")
cursor.execute("SELECT s.*, sl.Password as hashed_password FROM STUDENT s JOIN STUDENT_LOGIN sl ON s.StudentID=sl.StudentID WHERE s.Email='john.smith@email.com'")
user = cursor.fetchone()
if user:
    print(f"Found: {user['Email']}")
    print(f"Password hash: {user['hashed_password'][:20]}...")
else:
    print("NOT FOUND - email doesn't exist!")

# Test bcrypt
import bcrypt
if user:
    test_password = "password123"
    is_valid = bcrypt.checkpw(test_password.encode('utf-8'), user['hashed_password'].encode('utf-8'))
    print(f"Password 'password123' matches: {is_valid}")

db.close()
