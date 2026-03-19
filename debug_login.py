import mysql.connector
import bcrypt

# Connect to database
db = mysql.connector.connect(
    host='127.0.0.1',
    user='root',
    password='root',
    database='course_platform'
)
cursor = db.cursor(dictionary=True)

# Simple test - check if email exists
test_email = 'john.smith@email.com'
print(f"Looking for: {test_email}")

# Check all student emails
print("\n=== All Students ===")
cursor.execute("SELECT Email FROM STUDENT")
for row in cursor.fetchall():
    print(f"  '{row['Email']}'")
    if row['Email'] == test_email:
        print(f"    ^^ MATCH!")

# Check login table
print("\n=== All Student Logins ===")
cursor.execute("SELECT Email FROM STUDENT_LOGIN")
for row in cursor.fetchall():
    print(f"  '{row['Email']}'")
    if row['Email'] == test_email:
        print(f"    ^^ MATCH!")

# Try exact match
print(f"\n=== Query test ===")
cursor.execute("SELECT s.* FROM STUDENT s WHERE s.Email = %s", (test_email,))
result = cursor.fetchone()
print(f"Student found: {result}")

# Try login query
cursor.execute("SELECT s.*, sl.Password as hashed_password FROM STUDENT s JOIN STUDENT_LOGIN sl ON s.StudentID=sl.StudentID WHERE s.Email=%s", (test_email,))
user = cursor.fetchone()
print(f"Login query result: {user}")

if user:
    print(f"\nUser: {user['FirstName']} {user['LastName']}")
    print(f"Email: {user['Email']}")
    print(f"Hash: {user['hashed_password'][:30]}...")
    test_pw = "password123"
    is_valid = bcrypt.checkpw(test_pw.encode('utf-8'), user['hashed_password'].encode('utf-8'))
    print(f"Password 'password123' valid: {is_valid}")

db.close()
