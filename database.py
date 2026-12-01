
import sqlite3

# Connect to Database
def connect_db():
    conn = sqlite3.connect("attendance.db")
    return conn


# Create Student Table
def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_number TEXT UNIQUE NOT NULL,
            branch TEXT,
            year TEXT
        )
    """)

    conn.commit()
    conn.close()


# Add Student
def add_student(name, roll_number, branch, year):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO students (name, roll_number, branch, year)
        VALUES (?, ?, ?, ?)
    """, (name, roll_number, branch, year))

    conn.commit()
    conn.close()

# View All Students
def get_students():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")

    students = cursor.fetchall()

    conn.close()

    return students

# Create Attendance Table
def create_attendance_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            attendance_date TEXT,
            status TEXT,
            UNIQUE(student_id, attendance_date)
        )
    """)

    conn.commit()
    conn.close()


# Mark Student Attendance
def mark_attendance(student_id, attendance_date, status):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO attendance
        (student_id, attendance_date, status)
        VALUES (?, ?, ?)
    """, (student_id, attendance_date, status))

    conn.commit()
    conn.close()
# View Attendance History
def get_attendance():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            students.name,
            students.roll_number,
            attendance.attendance_date,
            attendance.status
        FROM attendance
        JOIN students
        ON attendance.student_id = students.id
        ORDER BY attendance.attendance_date DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return records
# Calculate Attendance Percentage
def get_attendance_summary():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            students.name,
            students.roll_number,
            COUNT(attendance.id),
            SUM(CASE WHEN attendance.status = 'Present' THEN 1 ELSE 0 END),
            SUM(CASE WHEN attendance.status = 'Absent' THEN 1 ELSE 0 END)
        FROM students
        LEFT JOIN attendance
        ON students.id = attendance.student_id
        GROUP BY students.id
    """)

    records = cursor.fetchall()
    conn.close()

    return records




