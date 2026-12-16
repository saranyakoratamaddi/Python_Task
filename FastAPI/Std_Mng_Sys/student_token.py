# ============================================================
# 🔐 FastAPI Student Management System + JWT Authentication
# ============================================================

# ============================================================
# 🚀 WHAT WE ARE BUILDING
# ============================================================

'''
This project includes:

✅ FastAPI
✅ JWT Authentication
✅ CRUD Operations (Add, Get All, Get By ID, Update, Delete)
✅ Temporary Storage using Python List
✅ Protected APIs using Token

No Database used here.
Data will be stored temporarily in array/list.
'''

# ============================================================
# 🚀 INSTALL REQUIRED PACKAGES
# ============================================================

'''
pip install fastapi uvicorn python-jose
'''

# ============================================================
# 📦 IMPORTS
# ============================================================

from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
from typing import List

# ============================================================
# 🚀 CREATE FASTAPI APP
# ============================================================

app = FastAPI()

# ============================================================
# 🔐 JWT CONFIGURATION
# ============================================================

'''
SECRET_KEY
-----------
Used to sign the token.

Think:
JWT Token = Locked Box
SECRET_KEY = Key to lock/unlock
'''

SECRET_KEY = "mysecretkey"

# ------------------------------------------------------------

'''
ALGORITHM
-----------
HS256 = Most commonly used JWT algorithm
'''

ALGORITHM = "HS256"

# ------------------------------------------------------------

'''
TOKEN EXPIRY TIME
------------------
Defines how long token stays valid.

timedelta(minutes=5)  -> 5 minutes
'''

ACCESS_TOKEN_EXPIRE = timedelta(minutes=5)

# ============================================================
# 🧾 Pydantic Models
# ============================================================

'''
Used for:
- Request validation
- Data structure
- Auto API documentation
'''

class StudentIn(BaseModel):

    # Data sent by the client (id is NOT sent, it is auto-generated)
    name: str
    age: int
    course: str
    marks: float

# ------------------------------------------------------------

class Student(StudentIn):

    # Data stored in the list (same fields + id)
    id: int

# ------------------------------------------------------------

class Login(BaseModel):

    username: str
    password: str

# ============================================================
# 🗃️ TEMPORARY DATABASE (LIST)
# ============================================================

'''
Temporary array/list storage

⚠️ Data will be lost when server restarts
'''

students: List[Student] = []

# Counter used to generate a unique id for every new student
next_id = 1

# ============================================================
# 🔐 CREATE JWT TOKEN
# ============================================================

def create_access_token(data: dict):

    '''
    Steps:
    1. Copy incoming data
    2. Add expiry time
    3. Encode token using secret key
    4. Return generated JWT token
    '''

    # Copy data
    to_encode = data.copy()

    # Create expiry time
    expire = datetime.now(timezone.utc) + ACCESS_TOKEN_EXPIRE

    # Add expiry into payload
    to_encode.update({"exp": expire})

    # Generate encoded JWT token
    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return encoded_jwt

# ============================================================
# 🔐 TOKEN VALIDATION
# ============================================================

'''
OAuth2PasswordBearer
---------------------

Automatically:
- Reads Authorization header
- Extracts Bearer token

Example Header:

Authorization: Bearer eyJhbGc...
'''

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# ------------------------------------------------------------

def verify_token(token: str = Depends(oauth2_scheme)):

    '''
    This function validates token.

    Steps:
    1. Read token
    2. Decode token
    3. Verify secret key
    4. Verify expiry time
    5. Extract user info
    '''

    try:

        '''
        jwt.decode() automatically checks:

        ✅ Secret key
        ✅ Token expiry
        ✅ Algorithm

        If expired:
            JWTError occurs
        '''

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        # Extract username
        username = payload.get("sub")

        # Check username exists
        if username is None:

            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        return username

    except JWTError:

        '''
        Happens when:
        - Token expired
        - Wrong secret key
        - Invalid token
        '''

        raise HTTPException(
            status_code=401,
            detail="Token expired or invalid"
        )

# ============================================================
# 🔐 LOGIN API
# ============================================================

@app.post("/login")
def login(user: Login):

    '''
    Dummy Login

    Username = admin
    Password = admin123
    '''

    if user.username != "admin" or user.password != "admin123":

        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    '''
    Create token with username
    "sub" = subject/user
    '''

    access_token = create_access_token(
        data={"sub": user.username}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": "5 minutes"
    }

# ============================================================
# ✅ CREATE STUDENT   (POST /students)
# ============================================================

@app.post("/students")
def add_student(
    student: StudentIn,
    user: str = Depends(verify_token)
):

    '''
    Depends(verify_token)

    Means:
    Before API executes:
        verify_token() runs first

    If token invalid:
        API stops immediately
    '''

    global next_id

    # Create student with auto-generated id
    new_student = Student(
        id=next_id,
        name=student.name,
        age=student.age,
        course=student.course,
        marks=student.marks
    )

    # Add student into list
    students.append(new_student)

    next_id += 1

    return {
        "message": "Student added successfully"
    }

# ============================================================
# ✅ READ ALL STUDENTS   (GET /students)
# ============================================================

@app.get("/students")
def get_all_students(
    user: str = Depends(verify_token)
):

    return students

# ============================================================
# ✅ READ SINGLE STUDENT   (GET /students/{id})
# ============================================================

@app.get("/students/{id}")
def get_student_by_id(
    id: int,
    user: str = Depends(verify_token)
):

    for student in students:

        if student.id == id:

            return student

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )

# ============================================================
# ✅ UPDATE STUDENT   (PUT /students/{id})
# ============================================================

@app.put("/students/{id}")
def update_student(
    id: int,
    updated: StudentIn,
    user: str = Depends(verify_token)
):

    for index, student in enumerate(students):

        if student.id == id:

            # Replace old data with new data (id stays the same)
            students[index] = Student(
                id=id,
                name=updated.name,
                age=updated.age,
                course=updated.course,
                marks=updated.marks
            )

            return {
                "message": "Student updated successfully"
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )

# ============================================================
# ✅ DELETE STUDENT   (DELETE /students/{id})
# ============================================================

@app.delete("/students/{id}")
def delete_student(
    id: int,
    user: str = Depends(verify_token)
):

    for index, student in enumerate(students):

        if student.id == id:

            students.pop(index)

            return {
                "message": "Student deleted successfully"
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )

# ============================================================
# 🔥 FINAL JWT FLOW
# ============================================================

'''
LOGIN FLOW
------------

Client Login
    ↓
Generate JWT Token
    ↓
Return Token to Client


API ACCESS FLOW
----------------

Client Calls API
    ↓
Send Token in Header

Authorization: Bearer eyJhbGc...

    ↓
verify_token() runs
    ↓
jwt.decode() validates:
    ✅ Secret Key
    ✅ Expiry Time
    ✅ Algorithm

    ↓
If Valid:
    Continue API

If Expired:
    Return 401 Error
'''

# ============================================================
# 🌐 RUN SERVER
# ============================================================

'''
py -m uvicorn student_jwt:app --reload
'''

# ============================================================
# 🌐 TEST USING POSTMAN
# ============================================================

'''
1. POST http://127.0.0.1:8000/login
   Body (raw, JSON): {"username": "admin", "password": "admin123"}
   Copy the access_token

2. For every /students request:
   Authorization tab -> Bearer Token -> paste the token
'''
