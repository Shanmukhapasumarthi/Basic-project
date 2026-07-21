from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
from typing import Optional

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:8002",
        "http://localhost:8002",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.mount("/frontend", StaticFiles(directory="../frontend", html=True), name="frontend")
DB_NAME = "../database/database.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/")
def serve_dashboard():
    return FileResponse("../frontend/index.html")

@app.get("/students")
def get_students():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students")
    rows = cursor.fetchall()
    students = [dict(row) for row in rows]
    conn.close()
    return students

class Student(BaseModel):
    name : str
    age : int
    education : str
    id : int

@app.post("/students")
def add_student(student: Student):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO students (name, age, education, id) 
        VALUES (?, ?, ?, ?)
        """,
        (student.name, student.age, student.education, student.id)
        )
    conn.commit()
    conn.close()
    return {"message": "Student added successfully"}

@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM students WHERE id = ?", 
        (student_id,)
        )
    conn.commit()
    conn.close()
    return {"message": "Student deleted successfully"}

@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE students 
        SET name = ?, age = ?, education = ? 
        WHERE id = ?
        """,
        (student.name, student.age, student.education, student_id)
        )
    conn.commit()
    conn.close()
    return {"message": "Student updated successfully"}

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    education: Optional[str] = None
    id: Optional[int] = None

@app.patch("/students/{id}")
def patch_student(id: int, student: StudentUpdate):
    # Read the existing student,
    # update only the fields that are not None,
    # then save the changes.
    return {"message": "Partially Updated"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8002, reload=True)
