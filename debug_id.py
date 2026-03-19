import mysql.connector

db = mysql.connector.connect(host='127.0.0.1', user='root', password='root', database='course_platform')
cursor = db.cursor(dictionary=True)

print("=== STUDENT table ===")
cursor.execute("SELECT StudentID, Email FROM STUDENT WHERE Email='john.smith@email.com'")
for row in cursor.fetchall():
    print(f"  ID={row['StudentID']}, Email={row['Email']}")

print("\n=== STUDENT_LOGIN table ===")
cursor.execute("SELECT StudentID, Email FROM STUDENT_LOGIN WHERE Email='john.smith@email.com'")
for row in cursor.fetchall():
    print(f"  ID={row['StudentID']}, Email={row['Email']}")

print("\n=== Check ID match ===")
cursor.execute("SELECT s.StudentID as s_id, s.Email as s_email, sl.StudentID as sl_id, sl.Email as sl_email FROM STUDENT s LEFT JOIN STUDENT_LOGIN sl ON s.StudentID=sl.StudentID WHERE s.Email='john.smith@email.com'")
for row in cursor.fetchall():
    print(f"  STUDENT.ID={row['s_id']}, STUDENT_LOGIN.ID={row['sl_id']}")
    print(f"  Match: {row['s_id'] == row['sl_id']}")

db.close()
