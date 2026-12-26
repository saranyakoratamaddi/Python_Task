# ============================================================
# STUDENT MANAGEMENT SYSTEM - Flask Frontend
# Landing page + Registration page + Registered Students page
#
# Install: pip install flask requests
# Backend: uvicorn server:app --reload
# Frontend: python app.py
# Open: http://127.0.0.1:5001
# ============================================================

from flask import Flask, request, redirect, url_for, render_template_string, flash
import requests

app = Flask(__name__)
app.secret_key = "student-management-local-secret"
API_URL = "http://127.0.0.1:8000"

BASE_STYLE = r"""
<style>
*{box-sizing:border-box}body{margin:0;font-family:Arial,sans-serif;background:#f4f7fc;color:#17243a}
nav{height:70px;background:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 7%;box-shadow:0 2px 12px #10204012}
.brand{font-size:20px;font-weight:700;color:#174a83;text-decoration:none}.navlinks a{margin-left:24px;color:#30445f;text-decoration:none;font-weight:600}
.wrap{width:min(1100px,90%);margin:38px auto}.card{background:#fff;padding:28px;border-radius:15px;box-shadow:0 8px 28px #18365a12;margin-bottom:22px}
h1,h2{color:#173e6b}.btn{display:inline-block;border:0;border-radius:8px;padding:12px 19px;background:#1769aa;color:white;text-decoration:none;font-weight:700;cursor:pointer}
.btn.alt{background:#e8f1fb;color:#174a83}.btn.danger{background:#b83232}.field{display:flex;flex-direction:column;gap:7px;margin-bottom:17px}.field input{width:100%;padding:12px;border:1px solid #cbd5e1;border-radius:8px;font-size:15px}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 18px}.notice{padding:12px 15px;border-radius:8px;background:#e7f6eb;margin:15px 0}.notice.error{background:#fde9e7}
table{width:100%;border-collapse:collapse;background:#fff}th,td{padding:13px;text-align:left;border-bottom:1px solid #e4eaf1}th{background:#edf4fb;color:#1b416d}
.actions{white-space:nowrap}.actions form{display:inline}.searchline{display:flex;gap:8px;flex-wrap:wrap}.searchline input{flex:1;min-width:190px;padding:11px;border:1px solid #cbd5e1;border-radius:8px}
dialog{border:0;border-radius:14px;padding:25px;width:min(430px,90vw);box-shadow:0 10px 40px #0004}dialog::backdrop{background:#0b1b2e99}
@media(max-width:650px){nav{padding:0 5%;height:auto;min-height:70px;flex-wrap:wrap}.navlinks a{margin:0 0 0 12px;font-size:13px}.grid{grid-template-columns:1fr}.wrap{margin:22px auto}.card{padding:20px}table{font-size:13px}.actions .btn{padding:8px}}
</style>
"""

NAV = r"""
<nav><a class="brand" href="{{ url_for('home') }}">Student Portal</a>
<div class="navlinks"><a href="{{ url_for('home') }}">Home</a><a href="{{ url_for('register') }}">Registration</a><a href="{{ url_for('students') }}">Students</a></div></nav>
"""

LANDING_PAGE = r"""
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Student Portal</title>""" + BASE_STYLE + r"""</head><body>""" + NAV + r"""
<main class="wrap" style="margin-top:55px"><section class="card" style="display:grid;grid-template-columns:1.1fr .9fr;gap:30px;align-items:center;padding:45px">
<div><p style="color:#1769aa;font-weight:700;letter-spacing:2px">WELCOME TO YOUR CAMPUS</p><h1 style="font-size:clamp(34px,5vw,54px);line-height:1.12;margin:12px 0">Student Management System</h1>
<p style="font-size:18px;line-height:1.7;color:#52647b">A simple place to register students and manage their academic information. Get started by registering a student or viewing existing records.</p>
<a class="btn" href="{{ url_for('register') }}">Register a Student</a> <a class="btn alt" href="{{ url_for('students') }}">View Students</a></div>
<div style="text-align:center"><svg viewBox="0 0 440 340" role="img" aria-label="Illustration of students studying" style="width:100%;max-width:440px;height:auto">
<circle cx="220" cy="165" r="145" fill="#e8f2ff"/><path d="M60 290 Q220 250 380 290" fill="none" stroke="#b9d2ef" stroke-width="8" stroke-linecap="round"/>
<rect x="115" y="205" width="210" height="16" rx="8" fill="#2d659c"/><path d="M145 220 L130 286 M295 220 L310 286" stroke="#2d659c" stroke-width="10" stroke-linecap="round"/>
<circle cx="165" cy="112" r="31" fill="#b97850"/><path d="M134 108 Q135 65 169 73 Q199 78 195 111 Q177 91 153 96Z" fill="#26364d"/>
<path d="M126 199 Q126 145 165 145 Q205 145 205 199Z" fill="#f0b64c"/><path d="M148 159 L165 181 L182 159" fill="none" stroke="#fff" stroke-width="6"/>
<circle cx="278" cy="113" r="30" fill="#8c563d"/><path d="M248 108 Q251 70 282 78 Q309 83 307 112 Q285 91 263 98Z" fill="#202b3c"/>
<path d="M236 199 Q238 146 278 146 Q318 146 320 199Z" fill="#4d91c9"/><path d="M259 160 L278 180 L297 160" fill="none" stroke="#fff" stroke-width="6"/>
<rect x="188" y="186" width="66" height="48" rx="5" fill="#fff" stroke="#b8cce2" stroke-width="3"/><path d="M198 198 H242 M198 208 H235 M198 218 H226" stroke="#7ca4ce" stroke-width="3" stroke-linecap="round"/>
<path d="M88 82 L102 57 L116 82Z" fill="#f0b64c"/><path d="M335 80 l10 -20 l10 20Z" fill="#4d91c9"/><circle cx="350" cy="160" r="7" fill="#f0b64c"/><circle cx="91" cy="170" r="6" fill="#4d91c9"/>
</svg></div></section></main></body></html>
"""

FORM_PAGE = r"""
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{{ 'Edit Student' if student else 'Student Registration' }}</title>""" + BASE_STYLE + r"""</head><body>""" + NAV + r"""
<main class="wrap"><section class="card" style="max-width:760px;margin:auto"><h1>{{ 'Update Student Details' if student else 'Student Registration' }}</h1>
<p style="color:#607086">Enter the student's information below.</p>
{% with messages=get_flashed_messages(with_categories=true) %}{% for category,message in messages %}<div class="notice {{ 'error' if category=='error' else '' }}">{{ message }}</div>{% endfor %}{% endwith %}
<form method="post" action="{{ url_for('update_student',student_id=student.id) if student else url_for('add_student') }}">
<div class="grid"><div class="field"><label>Student Name</label><input name="name" placeholder="Enter full name" required maxlength="100" value="{{ student.name if student else '' }}"></div>
<div class="field"><label>Age</label><input name="age" type="number" min="1" placeholder="Enter age" required value="{{ student.age if student else '' }}"></div>
<div class="field"><label>Course</label><input name="course" placeholder="Enter course" required maxlength="100" value="{{ student.course if student else '' }}"></div>
<div class="field"><label>Marks</label><input name="marks" type="number" min="0" max="100" step="0.01" placeholder="Enter marks (0-100)" required value="{{ student.marks if student else '' }}"></div></div>
<button class="btn" type="submit">{{ 'Save Changes' if student else 'Submit Registration' }}</button> <a class="btn alt" href="{{ url_for('students') if student else url_for('home') }}">Cancel</a>
</form><p style="color:#607086;font-size:13px">Student ID is generated automatically by the database.</p></section></main></body></html>
"""

STUDENTS_PAGE = r"""
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Registered Students</title>""" + BASE_STYLE + r"""</head><body>""" + NAV + r"""
<main class="wrap"><section class="card"><div style="display:flex;justify-content:space-between;align-items:center;gap:15px;flex-wrap:wrap"><div><h1>Registered Students</h1><p style="color:#607086">View and manage student registration details.</p></div><a class="btn" href="{{ url_for('register') }}">+ Register Student</a></div>
{% with messages=get_flashed_messages(with_categories=true) %}{% for category,message in messages %}<div class="notice {{ 'error' if category=='error' else '' }}">{{ message }}</div>{% endfor %}{% endwith %}
<form class="searchline" method="get" action="{{ url_for('search_students') }}" style="margin:22px 0"><input name="name" placeholder="Search by student name..." value="{{ search_name }}" required><button class="btn" type="submit">Search</button><a class="btn alt" href="{{ url_for('students') }}">Show All</a></form>
{% if search_name %}<p>Search results for <strong>{{ search_name }}</strong></p>{% endif %}
{% if student_list %}<div style="overflow-x:auto"><table><thead><tr><th>ID</th><th>Student Name</th><th>Age</th><th>Course</th><th>Marks</th><th>Actions</th></tr></thead><tbody>
{% for s in student_list %}<tr><td>{{ s.id }}</td><td>{{ s.name }}</td><td>{{ s.age }}</td><td>{{ s.course }}</td><td>{{ s.marks }}</td><td class="actions"><a class="btn" href="{{ url_for('edit_student',student_id=s.id) }}">Edit</a>
<form method="post" action="{{ url_for('delete_student',student_id=s.id) }}" onsubmit="return confirm('Delete this student?')"><button class="btn danger" type="submit">Delete</button></form></td></tr>{% endfor %}
</tbody></table></div>{% else %}<p style="padding:20px 0">{{ 'No student found with that name.' if search_name else 'No students registered yet.' }}</p>{% endif %}
</section></main></body></html>
"""


def api_error_message(response):
    try:
        data = response.json()
        if isinstance(data, dict):
            return data.get("detail", data.get("message", "Request failed"))
    except ValueError:
        pass
    return "Request failed. Check that the FastAPI server is running."


def fetch_students():
    response = requests.get(f"{API_URL}/students", timeout=5)
    response.raise_for_status()
    return response.json()


@app.route("/")
def home():
    return render_template_string(LANDING_PAGE)


@app.route("/register")
def register():
    return render_template_string(FORM_PAGE, student=None)


@app.route("/students")
def students():
    try:
        student_list = fetch_students()
    except requests.RequestException:
        student_list = []
        flash("Cannot connect to FastAPI. Start it with: uvicorn server:app --reload", "error")
    return render_template_string(STUDENTS_PAGE, student_list=student_list, search_name="")


@app.route("/students/search")
def search_students():
    name = request.args.get("name", "").strip()
    if not name:
        return redirect(url_for("students"))
    try:
        response = requests.get(f"{API_URL}/students/search", params={"name": name}, timeout=5)
        response.raise_for_status()
        return render_template_string(STUDENTS_PAGE, student_list=response.json(), search_name=name)
    except requests.RequestException:
        flash("Could not search students. Check that the FastAPI server is running.", "error")
        return redirect(url_for("students"))


@app.route("/students/add", methods=["POST"])
def add_student():
    try:
        payload = {"name": request.form["name"].strip(), "age": int(request.form["age"]),
                   "course": request.form["course"].strip(), "marks": float(request.form["marks"])}
        response = requests.post(f"{API_URL}/students", json=payload, timeout=5)
        if response.status_code == 201:
            flash("Student registered successfully.")
        else:
            flash(str(api_error_message(response)), "error")
    except (ValueError, KeyError):
        flash("Please enter valid student details.", "error")
    except requests.RequestException:
        flash("Cannot connect to the FastAPI server.", "error")
    return redirect(url_for("students"))


@app.route("/students/<int:student_id>/edit")
def edit_student(student_id):
    try:
        response = requests.get(f"{API_URL}/students/{student_id}", timeout=5)
        if response.status_code == 404:
            flash("Student not found.", "error")
            return redirect(url_for("students"))
        response.raise_for_status()
        return render_template_string(FORM_PAGE, student=response.json())
    except requests.RequestException:
        flash("Cannot connect to the FastAPI server.", "error")
        return redirect(url_for("students"))


@app.route("/students/<int:student_id>/update", methods=["POST"])
def update_student(student_id):
    try:
        payload = {"name": request.form["name"].strip(), "age": int(request.form["age"]),
                   "course": request.form["course"].strip(), "marks": float(request.form["marks"])}
        response = requests.put(f"{API_URL}/students/{student_id}", json=payload, timeout=5)
        if response.ok:
            flash("Student details updated successfully.")
        else:
            flash(str(api_error_message(response)), "error")
    except (ValueError, KeyError):
        flash("Please enter valid student details.", "error")
    except requests.RequestException:
        flash("Cannot connect to the FastAPI server.", "error")
    return redirect(url_for("students"))


@app.route("/students/<int:student_id>/delete", methods=["POST"])
def delete_student(student_id):
    try:
        response = requests.delete(f"{API_URL}/students/{student_id}", timeout=5)
        if response.ok:
            flash("Student deleted successfully.")
        else:
            flash(str(api_error_message(response)), "error")
    except requests.RequestException:
        flash("Cannot connect to the FastAPI server.", "error")
    return redirect(url_for("students"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)
