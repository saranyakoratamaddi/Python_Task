#Each student should contain: 
#● id 
#● name 
#● age 
#● course 
#● marks 
#Use proper HTTP methods and return JSON responses

#1. Create FastAPI Application 
#Create a basic FastAPI application and run the server successfully. 



from fastapi import FastAPI
from pydantic import BaseModel
app=FastAPI(title="Student Management")#creating fatapi application
class Student(BaseModel):#Defining the student model baed on requirements
    id:int
    name:str
    age:int
    course:str
    marks:float
students_db:list[Student]=[]#Temporary storage
@app.get("/")
def home():
    return{"message":"student management system API is running"}



"""""
2. Create API – Add Student 
Create an API endpoint to add a new student. 
Endpoint 
POST /students
Input Example 
{ 

"name": "Rahul", 
"age": 21, 
"course": "Python", 
"marks": 85
}
"""""
@app.post("/Student")
def add_student(student:Student):
    students_db.append(student)
    return{"message":"student added successfully"}
#get students
@app.get("/Student")
def get_student():
    return students_db
#4. Create API – Get Student By ID 
#Create an API endpoint to fetch a student using student ID.
@app.get("/students/{student_id}")
def get_student_by_id(student_id:int):
    for student in students_db:
        if student.id==student_id:
            return student
    return{"errors":"Student not found"}
#5. Create API – Update Student 
#Create an API endpoint to update student details. 
#Endpoint 
#PUT /students/{id}
@app.put("/student/{id}")
def update_student(id:int,updated_student:Student):
    for index,student in enumerate(students_db):
        if student.id==id:
            student_db[index]=updated_student
            return{"message":"student updated successfully"}
        return{"error":"student not found"}
#6. Create API – Delete Student 
#Create an API endpoint to delete a student record. 
#Endpoint 
#DELETE /students/{id}
@app.delete("/student/{id}")
def delete_student(id:int):
    for index,student in enumerate(students_db):
        if student.id==id:
            student_db.pop(index)
            return{"message":"student deleted successfully"}
        return{"error":"student not found"}


    



