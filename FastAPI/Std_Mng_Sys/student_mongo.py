# ============================================================
# STUDENT MANAGEMENT SYSTEM
# FastAPI + MongoDB Atlas + MongoEngine
#
# Install required packages:
# pip install fastapi uvicorn mongoengine pymongo certifi
#
# Run:
# uvicorn student_mongo:app --reload
#
# Open Swagger UI:
# http://127.0.0.1:8000/docs
# ============================================================

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from mongoengine import (
    connect,
    Document,
    IntField,
    StringField,
    FloatField,
)
import certifi


# ------------------------------------------------------------
# 1. CREATE FASTAPI APPLICATION
# ------------------------------------------------------------

app = FastAPI(title="Student Management System")


# ------------------------------------------------------------
# 2. CONNECT TO MONGODB ATLAS
# ------------------------------------------------------------
# Replace the connection string below with your MongoDB Atlas
# connection string. Keep your password private.
#
# Example format:
# mongodb+srv://USERNAME:PASSWORD@CLUSTER.mongodb.net/student_db?retryWrites=true&w=majority
#
# If your password contains special characters, URL-encode them.

MONGO_URL = (
    "mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/"
    "student_db?retryWrites=true&w=majority"
)

connect(
    db="student_db",
    host=MONGO_URL,
    tlsCAFile=certifi.where(),
)


# ------------------------------------------------------------
# 3. MONGODB STUDENT MODEL
# ------------------------------------------------------------

class StudentDB(Document):
    id = IntField(primary_key=True)
    name = StringField(required=True)
    age = IntField(required=True)
    course = StringField(required=True)
    marks = FloatField(required=True)

    meta = {
        "collection": "students"
    }


# ------------------------------------------------------------
# 4. PYDANTIC STUDENT SCHEMA
# ------------------------------------------------------------

class Student(BaseModel):
    id: int
    name: str
    age: int
    course: str
    marks: float


# ------------------------------------------------------------
# 5. HOME ROUTE
# GET /
# ------------------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "FastAPI + MongoDB Student Management System is running"
    }


# ------------------------------------------------------------
# 6. CREATE STUDENT
# POST /students
# ------------------------------------------------------------

@app.post("/students")
def create_student(student: Student):
    existing = StudentDB.objects(id=student.id).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Student ID already exists"
        )

    new_student = StudentDB(
        id=student.id,
        name=student.name,
        age=student.age,
        course=student.course,
        marks=student.marks
    )
    new_student.save()

    return {
        "message": "Student added successfully",
        "data": student.model_dump()
    }


# ------------------------------------------------------------
# 7. READ ALL STUDENTS
# GET /students
# ------------------------------------------------------------

@app.get("/students")
def get_all_students():
    students = StudentDB.objects()
    data = []

    for student in students:
        data.append({
            "id": student.id,
            "name": student.name,
            "age": student.age,
            "course": student.course,
            "marks": student.marks
        })

    return {
        "count": len(data),
        "data": data
    }


# ------------------------------------------------------------
# 8. READ STUDENT BY ID
# GET /students/{student_id}
# ------------------------------------------------------------

@app.get("/students/{student_id}")
def get_student_by_id(student_id: int):
    student = StudentDB.objects(id=student_id).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "id": student.id,
        "name": student.name,
        "age": student.age,
        "course": student.course,
        "marks": student.marks
    }


# ------------------------------------------------------------
# 9. UPDATE STUDENT
# PUT /students/{student_id}
# ------------------------------------------------------------

@app.put("/students/{student_id}")
def update_student(student_id: int, updated_student: Student):
    student = StudentDB.objects(id=student_id).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    if updated_student.id != student_id:
        raise HTTPException(
            status_code=400,
            detail="Student ID cannot be changed"
        )

    student.name = updated_student.name
    student.age = updated_student.age
    student.course = updated_student.course
    student.marks = updated_student.marks
    student.save()

    return {
        "message": "Student updated successfully"
    }


# ------------------------------------------------------------
# 10. DELETE STUDENT
# DELETE /students/{student_id}
# ------------------------------------------------------------

@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    student = StudentDB.objects(id=student_id).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    student.delete()

    return {
        "message": "Student deleted successfully"
    }
