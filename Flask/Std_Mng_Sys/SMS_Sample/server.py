from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# In-memory storage for student records
students = []
current_id = 1


@app.route('/api/students', methods=['GET'])
def get_students():
    """Retrieve all student records."""
    return jsonify(students)


@app.route('/api/students', methods=['POST'])
def add_student():
    """Add a new student record."""
    global current_id
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Student details are required'}), 400

    required_fields = ['name', 'age', 'course', 'marks']
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return jsonify({
            'error': 'Missing required fields',
            'fields': missing_fields
        }), 400

    try:
        age = int(data['age'])
        marks = float(data['marks'])
    except (TypeError, ValueError):
        return jsonify({'error': 'Age must be an integer and marks must be a number'}), 400

    if age <= 0:
        return jsonify({'error': 'Age must be greater than zero'}), 400

    if not 0 <= marks <= 100:
        return jsonify({'error': 'Marks must be between 0 and 100'}), 400

    student = {
        'id': current_id,
        'name': str(data['name']),
        'age': age,
        'course': str(data['course']),
        'marks': marks
    }

    students.append(student)
    current_id += 1

    return jsonify(student), 201


@app.route('/api/students/<int:student_id>', methods=['GET'])
def get_student_by_id(student_id):
    """Retrieve a student by ID."""
    for student in students:
        if student['id'] == student_id:
            return jsonify(student)

    return jsonify({'error': 'Student not found'}), 404


@app.route('/api/students/<int:student_id>', methods=['PUT', 'PATCH'])
def update_student(student_id):
    """Update student details."""
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Student details are required'}), 400

    for student in students:
        if student['id'] == student_id:
            updated = student.copy()

            for field in ['name', 'age', 'course', 'marks']:
                if field in data:
                    updated[field] = data[field]

            try:
                updated['age'] = int(updated['age'])
                updated['marks'] = float(updated['marks'])
            except (TypeError, ValueError):
                return jsonify({'error': 'Age must be an integer and marks must be a number'}), 400

            if updated['age'] <= 0:
                return jsonify({'error': 'Age must be greater than zero'}), 400

            if not 0 <= updated['marks'] <= 100:
                return jsonify({'error': 'Marks must be between 0 and 100'}), 400

            student.update(updated)
            return jsonify(student)

    return jsonify({'error': 'Student not found'}), 404


@app.route('/api/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Delete a student record by ID."""
    for index, student in enumerate(students):
        if student['id'] == student_id:
            deleted_student = students.pop(index)
            return jsonify({
                'message': 'Student deleted successfully',
                'student': deleted_student
            })

    return jsonify({'error': 'Student not found'}), 404


if __name__ == '__main__':
    # Run the API server on port 5000
    app.run(port=5000, debug=True)
