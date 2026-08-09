from flask import Flask, request, jsonify
import json
import os
from datetime import datetime

# Initialize Flask application
app = Flask(__name__)

# Configuration
DATA_FILE = 'courses.json'
VALID_STATUSES = ['Not Started', 'In Progress', 'Completed']

# ============================================
# HELPER FUNCTIONS FOR FILE OPERATIONS
# ============================================

def initialize_data_file():
    """
    Create the courses.json file if it doesn't exist.
    This ensures the app works even on first run.
    """
    if not os.path.exists(DATA_FILE):
        initial_data = {"courses": []}
        try:
            with open(DATA_FILE, 'w') as f:
                json.dump(initial_data, f, indent=2)
            print(f"✓ Created {DATA_FILE}")
        except IOError as e:
            print(f"✗ Error creating {DATA_FILE}: {e}")

def load_courses():
    """
    Load all courses from the JSON file.
    
    Returns:
        dict: Dictionary containing list of courses
        Returns empty list if file doesn't exist or is invalid
    """
    # Ensure file exists
    initialize_data_file()
    
    try:
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
        return data
    except json.JSONDecodeError:
        # If JSON is corrupted, return empty structure
        print(f"Warning: {DATA_FILE} contains invalid JSON. Returning empty list.")
        return {"courses": []}
    except IOError as e:
        # If file can't be read, return empty structure
        print(f"Warning: Cannot read {DATA_FILE}: {e}")
        return {"courses": []}

def save_courses(data):
    """
    Save courses to the JSON file.
    
    Args:
        data (dict): Dictionary containing list of courses
        
    Raises:
        IOError: If file cannot be written
    """
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except IOError as e:
        print(f"Error saving to {DATA_FILE}: {e}")
        return False

def get_next_id():
    """
    Generate the next available ID for a new course.
    IDs are auto-incremented starting from 1.
    
    Returns:
        int: Next available ID
    """
    data = load_courses()
    courses = data.get('courses', [])
    
    if not courses:
        return 1
    
    # Find the maximum ID and add 1
    max_id = max(course['id'] for course in courses)
    return max_id + 1

def validate_course_data(data):
    """
    Validate course data before saving.
    
    Args:
        data (dict): Course data to validate
        
    Returns:
        tuple: (is_valid: bool, message: str)
    """
    required_fields = ['name', 'description', 'target_date', 'status']

    for field in required_fields:
        if field not in data:
            return False, f"Missing required field: '{field}'"

        # Only treat blank strings as empty payload violations for textual fields
        if isinstance(data[field], str) and data[field].strip() == '':
            if field == 'description':
                return False, "Field 'description' cannot be empty"
            if field == 'name':
                return False, "Course name cannot be empty"
            return False, f"Missing required field: '{field}'"

    # Validate status value
    if data['status'] not in VALID_STATUSES:
        return False, f"Status must be one of: {VALID_STATUSES}"
    
    # Validate date format (YYYY-MM-DD)
    try:
        datetime.strptime(data['target_date'], '%Y-%m-%d')
    except ValueError:
        return False, "Invalid date format. Use YYYY-MM-DD (e.g., 2024-03-15)"
    
    # Validate that name and description are not just whitespace
    if not str(data['name']).strip():
        return False, "Course name cannot be empty"
    
    if not str(data['description']).strip():
        return False, "Field 'description' cannot be empty"

    return True, ""


def validate_course_update_data(data):
    """
    Validate a partial course update payload.

    Allows the same course fields as a full course document, but makes each
    field optional as long as the incoming payload is a JSON object and all
    present fields are valid.
    """
    allowed_fields = {'name', 'description', 'target_date', 'status'}

    for field in data.keys():
        if field not in allowed_fields:
            return False, f"Invalid field: '{field}'"

    if 'name' in data:
        if not isinstance(data['name'], str) or not str(data['name']).strip():
            return False, "Course name cannot be empty"

    if 'description' in data:
        if not isinstance(data['description'], str) or not str(data['description']).strip():
            return False, "Field 'description' cannot be empty"

    if 'status' in data:
        if data['status'] not in VALID_STATUSES:
            return False, f"Status must be one of: {VALID_STATUSES}"

    if 'target_date' in data:
        try:
            datetime.strptime(data['target_date'], '%Y-%m-%d')
        except ValueError:
            return False, "Invalid date format. Use YYYY-MM-DD (e.g., 2024-03-15)"

    return True, ""

# ============================================
# ROOT / HELLO ROUTE
# ============================================

@app.route('/', methods=['GET'])
def home():
    """Simple API landing message for browser/health checks."""
    return jsonify({
        "success": True,
        "message": "Course API is running",
        "endpoints": {
            "GET /api/courses": "List all courses",
            "POST /api/courses": "Create one course",
            "GET /api/courses/<id>": "Get one course",
            "PUT /api/courses/<id>": "Update one course",
            "DELETE /api/courses/<id>": "Delete one course"
        }
    }), 200

# ============================================
# API ROUTES
# ============================================

@app.route('/api/courses', methods=['GET'])
def get_courses():
    """Return all stored courses."""
    data = load_courses()
    courses = data.get('courses', [])
    return jsonify({"success": True, "courses": courses}), 200

@app.route('/api/courses', methods=['POST'])
def create_course():
    """Create a course record."""
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({"success": False, "error": "Request body must be a JSON object"}), 400

    is_valid, message = validate_course_data(payload)
    if not is_valid:
        return jsonify({"success": False, "error": message}), 400

    data = load_courses()
    courses = data.get('courses', [])

    course_id = get_next_id()

    new_course = {
        "id": course_id,
        "name": payload['name'].strip(),
        "description": payload['description'].strip(),
        "target_date": payload['target_date'],
        "status": payload['status'],
        "created_at": datetime.now().isoformat()
    }

    courses.append(new_course)
    data['courses'] = courses

    save_courses(data)

    return jsonify({"success": True, "message": "Course created successfully", "course": new_course}), 201

@app.route('/api/courses/<int:course_id>', methods=['GET'])
def get_course(course_id):
    data = load_courses()
    courses = data.get('courses', [])

    course = next((c for c in courses if c.get('id') == course_id), None)
    if course is None:
        return jsonify({"success": False, "error": "Course not found"}), 404

    return jsonify({"success": True, "course": course}), 200

@app.route('/api/courses/<int:course_id>', methods=['PUT'])
def update_course(course_id):
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({"success": False, "error": "Request body must be a JSON object"}), 400

    if not payload:
        return jsonify({"success": False, "error": "No fields provided for update"}), 400

    is_valid, message = validate_course_update_data(payload)
    if not is_valid:
        return jsonify({"success": False, "error": message}), 400

    data = load_courses()
    courses = data.get('courses', [])

    course = next((c for c in courses if c.get('id') == course_id), None)
    if course is None:
        return jsonify({"success": False, "error": "Course not found"}), 404

    if 'name' in payload:
        course['name'] = payload['name'].strip()
    if 'description' in payload:
        course['description'] = payload['description'].strip()
    if 'target_date' in payload:
        course['target_date'] = payload['target_date']
    if 'status' in payload:
        course['status'] = payload['status']

    save_courses(data)

    return jsonify({"success": True, "message": "Course updated successfully", "course": course}), 200

@app.route('/api/courses/<int:course_id>', methods=['DELETE'])
def delete_course(course_id):
    data = load_courses()
    courses = data.get('courses', [])

    course = next((c for c in courses if c.get('id') == course_id), None)
    if course is None:
        return jsonify({"success": False, "error": "Course not found"}), 404

    courses = [c for c in courses if c.get('id') != course_id]
    data['courses'] = courses
    save_courses(data)

    return jsonify({"success": True, "message": "Course deleted successfully"}), 200

# ============================================
# APP STARTUP
# ============================================

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)