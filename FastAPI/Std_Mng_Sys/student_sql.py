# ============================================================
# STUDENT MANAGEMENT SYSTEM - FastAPI + SQLite CRUD
# ============================================================

from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# ------------------------------------------------------------
# 1. CREATE FASTAPI APPLICATION
# ------------------------------------------------------------
app = FastAPI(title="Student Management System", version="1.0.0")

# ------------------------------------------------------------
# 2. DATABASE CONFIGURATION
# ------------------------------------------------------------
DATABASE_URL = "sqlite:///./students.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ------------------------------------------------------------
# 3. DATABASE MODEL
# ------------------------------------------------------------
class StudentDB(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String, nullable=False)
    marks = Column(Float, nullable=False)


# Create the students table automatically
Base.metadata.create_all(bind=engine)


# ------------------------------------------------------------
# 4. PYDANTIC SCHEMAS
# ------------------------------------------------------------
class StudentCreate(BaseModel):
    name: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)
    course: str = Field(..., min_length=1)
    marks: float = Field(..., ge=0, le=100)


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    age: int
    course: str
    marks: float


# ------------------------------------------------------------
# 5. DATABASE SESSION DEPENDENCY
# ------------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ------------------------------------------------------------
# 6. HOME ROUTE
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "Student Management System API is running"}


# ------------------------------------------------------------
# 7. CREATE / ADD STUDENT
# POST /students
# ------------------------------------------------------------
@app.post(
    "/students",
    response_model=StudentResponse,
    status_code=status.HTTP_201_CREATED
)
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
# 8. READ / GET ALL STUDENTS
# GET /students
# ------------------------------------------------------------
@app.get("/students", response_model=list[StudentResponse])
def get_all_students(db: Session = Depends(get_db)):
    return db.query(StudentDB).order_by(StudentDB.id).all()


# ------------------------------------------------------------
# 9. GET STUDENT BY ID
# GET /students/{student_id}
# ------------------------------------------------------------
@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student_by_id(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(
        StudentDB.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    return student


# ------------------------------------------------------------
# 10. UPDATE STUDENT
# PUT /students/{student_id}
# ------------------------------------------------------------
@app.put("/students/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: int,
    updated_student: StudentCreate,
    db: Session = Depends(get_db)
):
    student = db.query(StudentDB).filter(
        StudentDB.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    student.name = updated_student.name
    student.age = updated_student.age
    student.course = updated_student.course
    student.marks = updated_student.marks

    db.commit()
    db.refresh(student)

    return student


# ------------------------------------------------------------
# 11. DELETE STUDENT
# DELETE /students/{student_id}
# ------------------------------------------------------------
@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(
        StudentDB.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    db.delete(student)
    db.commit()

    return {"message": "Student deleted successfully", "student_id": student_id}


# ------------------------------------------------------------
# 12. RUN THE SERVER
# Run from the terminal with: uvicorn student_management:app --reload
# ------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("student_management:app", host="127.0.0.1", port=8000, reload=True)
