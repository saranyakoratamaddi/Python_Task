# ============================================================
# STUDENT MANAGEMENT SYSTEM - FastAPI + MySQL (Backend API)
#
# Install:
#   pip install fastapi uvicorn sqlalchemy pymysql
#
# MySQL setup:
#   CREATE DATABASE student_db;
#
# Update the database settings below, then run:
#   uvicorn server:app --reload
#
# API documentation:
#   http://127.0.0.1:8000/docs
# ============================================================

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
from urllib.parse import quote_plus


# ------------------------------------------------------------
# 1. FastAPI application
# ------------------------------------------------------------
app = FastAPI(title="Student Management System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this to trusted origins in production.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ------------------------------------------------------------
# 2. MySQL configuration
# Change these values to match your local MySQL installation.
# ------------------------------------------------------------
MYSQL_USER = "root"
MYSQL_PASSWORD = "123456"
MYSQL_HOST = "localhost"
MYSQL_PORT = "3306"
MYSQL_DATABASE = "student_db"

DATABASE_URL = "mysql+pymysql://root:123456@localhost:3306/student_db"


engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ------------------------------------------------------------
# 3. MySQL table model
# ------------------------------------------------------------
class StudentDB(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String(100), nullable=False)
    marks = Column(Float, nullable=False)


# Create the students table automatically if it does not exist.
Base.metadata.create_all(bind=engine)


# ------------------------------------------------------------
# 4. Pydantic request and response schemas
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
# 5. Database dependency
# ------------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ------------------------------------------------------------
# 6. Home
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "Student Management System API is running"}


# ------------------------------------------------------------
# 7. CREATE - Add a student
# POST /students
# ------------------------------------------------------------
@app.post("/students", response_model=StudentResponse, status_code=201)
def add_student(student: StudentCreate, db: Session = Depends(get_db)):
    try:
        new_student = StudentDB(
            name=student.name.strip(),
            age=student.age,
            course=student.course.strip(),
            marks=student.marks,
        )
        db.add(new_student)
        db.commit()
        db.refresh(new_student)
        return new_student
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not add student")


# ------------------------------------------------------------
# 8. READ ALL - Get all students
# GET /students
# ------------------------------------------------------------
@app.get("/students", response_model=list[StudentResponse])
def get_all_students(db: Session = Depends(get_db)):
    return db.query(StudentDB).order_by(StudentDB.id).all()


# ------------------------------------------------------------
# 9. READ ONE - Get student by ID
# GET /students/{student_id}
# ------------------------------------------------------------
# ------------------------------------------------------------
# SEARCH - Find students by name (case-insensitive partial match)
# GET /students/search?name=...
# Keep this route BEFORE /students/{student_id}.
# ------------------------------------------------------------
@app.get("/students/search", response_model=list[StudentResponse])
def search_students(name: str, db: Session = Depends(get_db)):
    search_text = name.strip()
    if not search_text:
        return []
    return (
        db.query(StudentDB)
        .filter(StudentDB.name.ilike(f"%{search_text}%"))
        .order_by(StudentDB.id)
        .all()
    )


@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student_by_id(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    return student


# ------------------------------------------------------------
# 10. UPDATE - Update student details
# PUT /students/{student_id}
# ------------------------------------------------------------
@app.put("/students/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: int,
    updated_student: StudentCreate,
    db: Session = Depends(get_db),
):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    student.name = updated_student.name.strip()
    student.age = updated_student.age
    student.course = updated_student.course.strip()
    student.marks = updated_student.marks

    try:
        db.commit()
        db.refresh(student)
        return student
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not update student")


# ------------------------------------------------------------
# 11. DELETE - Delete student
# DELETE /students/{student_id}
# ------------------------------------------------------------
@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    try:
        db.delete(student)
        db.commit()
        return {"message": "Student deleted successfully"}
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not delete student")
