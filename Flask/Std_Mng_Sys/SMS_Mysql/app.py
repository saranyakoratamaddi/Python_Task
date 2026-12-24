# ============================================================
# STUDENT MANAGEMENT SYSTEM - Flask Frontend
#
# Install:
#   pip install flask requests
#
# First start the FastAPI backend in another terminal:
#   uvicorn server:app --reload
#
# Then start this Flask application:
#   python app.py
#
# Open:
#   http://127.0.0.1:5001
# ============================================================

from flask import Flask, request, redirect, url_for, render_template_string, flash
import requests

app = Flask(__name__)
app.secret_key = "student-management-local-secret"

# FastAPI backend URL. Keep server.py running while using this app.
API_URL = "http://127.0.0.1:8000"


PAGE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Management System</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 35px; background: #f4f6f9; color: #222; }
        h1 { color: #183b65; }
        .panel { background: white; padding: 22px; margin: 18px 0; border-radius: 9px;
                 box-shadow: 0 2px 8px #00000012; }
        input { padding: 10px; margin: 5px; border: 1px solid #bbb; border-radius: 5px; }
        button, .button { padding: 10px 14px; border: 0; border-radius: 5px;
                          background: #1769aa; color: white; cursor: pointer; text-decoration: none; }
        .delete { background: #b83232; }
        table { width: 100%; border-collapse: collapse; background: white; }
        th, td { padding: 11px; border-bottom: 1px solid #ddd; text-align: left; }
        th { background: #eaf1f8; }
        .message { padding: 10px; background: #e6f4ea; border-radius: 5px; }
        .error { padding: 10px; background: #fde8e7; border-radius: 5px; }
        form.inline { display: inline; }
        .actions { white-space: nowrap; }
    </style>
</head>
<body>
    <h1>Student Management System</h1>
    {% with messages = get_flashed_messages(with_categories=true) %}
      {% for category, message in messages %}
        <p class="{{ 'error' if category == 'error' else 'message' }}">{{ message }}</p>
      {% endfor %}
    {% endwith %}

    <section class="panel">
        <h2>{{ "Update Student" if student else "Add Student" }}</h2>
        <form method="post" action="{{ url_for('update_student', student_id=student.id) if student else url_for('add_student') }}">
            <input name="name" placeholder="Student name" required maxlength="100"
                   value="{{ student.name if student else '' }}">
            <input name="age" type="number" placeholder="Age" min="1" required
                   value="{{ student.age if student else '' }}">
            <input name="course" placeholder="Course" required maxlength="100"
                   value="{{ student.course if student else '' }}">
            <input name="marks" type="number" placeholder="Marks (0-100)" min="0" max="100"
                   step="0.01" required value="{{ student.marks if student else '' }}">
            <button type="submit">{{ "Save Changes" if student else "Add Student" }}</button>
            {% if student %}<a class="button" href="{{ url_for('index') }}">Cancel</a>{% endif %}
        </form>
        <p>Student ID is generated automatically by the database.</p>
    </section>

    <section class="panel">
        <h2>Student Records</h2>
        {% if students %}
        <table>
            <thead>
                <tr><th>ID</th><th>Name</th><th>Age</th><th>Course</th><th>Marks</th><th>Actions</th></tr>
            </thead>
            <tbody>
            {% for s in students %}
                <tr>
                    <td>{{ s.id }}</td><td>{{ s.name }}</td><td>{{ s.age }}</td>
                    <td>{{ s.course }}</td><td>{{ s.marks }}</td>
                    <td class="actions">
                        <a class="button" href="{{ url_for('edit_student', student_id=s.id) }}">Edit</a>
                        <form class="inline" method="post" action="{{ url_for('delete_student', student_id=s.id) }}"
                              onsubmit="return confirm('Delete this student?');">
                            <button class="delete" type="submit">Delete</button>
                        </form>
                    </td>
                </tr>
            {% endfor %}
            </tbody>
        </table>
        {% else %}
            <p>No student records found.</p>
        {% endif %}
    </section>
</body>
</html>
"""


def api_error_message(response):
    """Return a readable error from a FastAPI response."""
    try:
        data = response.json()
        if isinstance(data, dict):
            return data.get("detail", data.get("message", "Request failed"))
    except ValueError:
        pass
    return "Request failed. Check that the FastAPI server is running."


def fetch_students():
    try:
        response = requests.get(f"{API_URL}/students", timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        flash("Cannot connect to FastAPI. Start it with: uvicorn server:app --reload", "error")
        return []


@app.route("/")
def index():
    students = fetch_students()
    return render_template_string(PAGE, students=students, student=None)


@app.route("/students/add", methods=["POST"])
def add_student():
    try:
        payload = {
            "name": request.form["name"].strip(),
            "age": int(request.form["age"]),
            "course": request.form["course"].strip(),
            "marks": float(request.form["marks"]),
        }
        response = requests.post(f"{API_URL}/students", json=payload, timeout=5)
        if response.status_code == 201:
            flash("Student added successfully.")
        else:
            flash(str(api_error_message(response)), "error")
    except (ValueError, KeyError):
        flash("Please enter valid student details.", "error")
    except requests.RequestException:
        flash("Cannot connect to the FastAPI server.", "error")
    return redirect(url_for("index"))


@app.route("/students/<int:student_id>/edit")
def edit_student(student_id):
    try:
        response = requests.get(f"{API_URL}/students/{student_id}", timeout=5)
        if response.status_code == 404:
            flash("Student not found.", "error")
            return redirect(url_for("index"))
        response.raise_for_status()
        student = response.json()
        students = fetch_students()
        return render_template_string(PAGE, students=students, student=student)
    except requests.RequestException:
        flash("Cannot connect to the FastAPI server.", "error")
        return redirect(url_for("index"))


@app.route("/students/<int:student_id>/update", methods=["POST"])
def update_student(student_id):
    try:
        payload = {
            "name": request.form["name"].strip(),
            "age": int(request.form["age"]),
            "course": request.form["course"].strip(),
            "marks": float(request.form["marks"]),
        }
        response = requests.put(
            f"{API_URL}/students/{student_id}", json=payload, timeout=5
        )
        if response.ok:
            flash("Student updated successfully.")
        else:
            flash(str(api_error_message(response)), "error")
    except (ValueError, KeyError):
        flash("Please enter valid student details.", "error")
    except requests.RequestException:
        flash("Cannot connect to the FastAPI server.", "error")
    return redirect(url_for("index"))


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
    return redirect(url_for("index"))


if __name__ == "__main__":
    # Flask presentation layer runs on port 5001.
    app.run(host="127.0.0.1", port=5001, debug=True)
