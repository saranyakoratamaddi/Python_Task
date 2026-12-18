# ============================================================
# STUDENT MANAGEMENT SYSTEM - FastAPI + MySQL
# Install:
# pip install fastapi uvicorn sqlalchemy pymysql
#
# Before running:
# 1. Create a MySQL database:
#       CREATE DATABASE student_db;
# 2. Update MYSQL_USER and MYSQL_PASSWORD below.
# 3. Run:
#       uvicorn student_mysql:app --reload
# 4. Open:
#       http://127.0.0.1:8000/docs
# ============================================================

import os

from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker, Session


# ------------------------------------------------------------
# 1. Create FastAPI Application
# ------------------------------------------------------------
app = FastAPI(title="Student Management System")


# ------------------------------------------------------------
# 2. MySQL Configuration
# ------------------------------------------------------------
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "your_password")
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "student_db")

DATABASE_URL = "mysql+pymysql://root:123456@localhost:3306/student_db"


engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ------------------------------------------------------------
# 3. MySQL Table Model
# ------------------------------------------------------------
class StudentDB(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String(100), nullable=False)
    marks = Column(Float, nullable=False)


# Create the table automatically if it does not exist
Base.metadata.create_all(bind=engine)


# ------------------------------------------------------------
# 4. Pydantic Schema
# ------------------------------------------------------------
class StudentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    age: int = Field(gt=0)
    course: str = Field(min_length=1, max_length=100)
    marks: float = Field(ge=0, le=100)


class StudentResponse(StudentCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


# ------------------------------------------------------------
# 5. Database Dependency
# ------------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ------------------------------------------------------------
# 6. Home API
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "Student Management System API is running"}


# ------------------------------------------------------------
# 7. CREATE - Add Student
# POST /students
# ------------------------------------------------------------
@app.post("/students", response_model=StudentResponse, status_code=201)
def add_student(student: StudentCreate, db: Session = Depends(get_db)):
    new_student = StudentDB(
        name=student.name,
        age=student.age,
        course=student.course,
        marks=student.marks
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return new_student


# ------------------------------------------------------------
# 8. READ ALL - Get All Students
# GET /students
# ------------------------------------------------------------
@app.get("/students", response_model=list[StudentResponse])
def get_all_students(db: Session = Depends(get_db)):
    students = db.query(StudentDB).all()
    return students


# ------------------------------------------------------------
# 9. READ ONE - Get Student By ID
# GET /students/{student_id}
# ------------------------------------------------------------
@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student_by_id(student_id: int, db: Session = Depends(get_db)):
    student = (
        db.query(StudentDB)
        .filter(StudentDB.id == student_id)
        .first()
    )

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    return student


# ------------------------------------------------------------
# 10. UPDATE - Update Student
# PUT /students/{student_id}
# ------------------------------------------------------------
@app.put("/students/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: int,
    updated_student: StudentCreate,
    db: Session = Depends(get_db)
):
    student = (
        db.query(StudentDB)
        .filter(StudentDB.id == student_id)
        .first()
    )

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    student.name = updated_student.name
    student.age = updated_student.age
    student.course = updated_student.course
    student.marks = updated_student.marks

    db.commit()
    db.refresh(student)

    return student


# ------------------------------------------------------------
# 11. DELETE - Delete Student
# DELETE /students/{student_id}
# ------------------------------------------------------------
@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = (
        db.query(StudentDB)
        .filter(StudentDB.id == student_id)
        .first()
    )

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)
    db.commit()

    return {"message": "Student deleted successfully"}
