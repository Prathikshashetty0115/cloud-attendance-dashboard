from flask import Flask, render_template, request
import sqlite3
from datetime import date

app = Flask(__name__)

# Create database and tables
conn = sqlite3.connect('attendance.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS students(
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS attendance(
id INTEGER PRIMARY KEY AUTOINCREMENT,
student_name TEXT,
status TEXT,
date TEXT
)
''')

conn.commit()
conn.close()


@app.route('/')
def login():
    return render_template('login.html')


@app.route('/dashboard', methods=['POST'])
def dashboard():
    return render_template('dashboard.html')


@app.route('/student')
def student():

    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    conn.close()

    return render_template(
        'student.html',
        students=students
    )


@app.route('/add_student', methods=['POST'])
def add_student():

    name = request.form['name']

    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO students(name) VALUES(?)",
        (name,)
    )

    conn.commit()
    conn.close()

    return student()


@app.route('/attendance')
def attendance():

    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    cursor.execute(
        "SELECT student_name,status,date FROM attendance"
    )
    records = cursor.fetchall()

    conn.close()

    return render_template(
        'attendance.html',
        students=students,
        attendance=records
    )


@app.route('/submit_attendance', methods=['POST'])
def submit_attendance():

    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    today = str(date.today())

    for student in students:

        status = request.form.get(student[1])

        # Check if attendance already exists for today
        cursor.execute(
            "SELECT * FROM attendance WHERE student_name=? AND date=?",
            (student[1], today)
        )

        existing = cursor.fetchone()

        if existing:
            cursor.execute(
                "UPDATE attendance SET status=? WHERE student_name=? AND date=?",
                (status, student[1], today)
            )
        else:
            cursor.execute(
                "INSERT INTO attendance(student_name,status,date) VALUES(?,?,?)",
                (student[1], status, today)
            )

    conn.commit()
    conn.close()

    return attendance()


@app.route('/analytics')
def analytics():

    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM attendance WHERE status='Present'"
    )
    present = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM attendance WHERE status='Absent'"
    )
    absent = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'analytics.html',
        present=present,
        absent=absent
    )


if __name__ == '__main__':
    app.run(debug=True)