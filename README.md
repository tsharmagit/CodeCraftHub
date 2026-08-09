CodeCraftHub - Simple Learning Platform
A beginner-friendly REST API project to learn Flask, JSON file handling, and REST API basics. Track your coding courses and monitor your learning progress!

Table of Contents
Project Overview
Features
Installation
Running the Application
Project Structure
API Endpoints Documentation
Testing Instructions
Troubleshooting
Learning Resources
Project Overview
CodeCraftHub is a simple learning platform that helps developers track and manage courses they want to learn. Instead of using a complex database, it stores all data in a simple JSON file, making it perfect for beginners to understand how data persistence works.

Why This Project?
This project teaches you:

✅ REST API basics (CRUD operations)
✅ Flask web framework fundamentals
✅ Reading and writing JSON files
✅ HTTP methods and status codes
✅ Request/response handling
✅ Error handling in APIs
Features
📚 Create Courses: Add new courses to your learning list
🔍 View Courses: Get all courses or find a specific one
✏️ Update Courses: Modify course details and status
🗑️ Delete Courses: Remove courses from your list
📅 Track Progress: Monitor course status (Not Started, In Progress, Completed)
⏰ Set Deadlines: Add target completion dates
💾 Simple Storage: Uses JSON file (no database needed)
🛡️ Data Validation: Ensures data integrity
Installation
Step 1: Check Python Installation
First, verify you have Python 3.7 or higher installed:

python --version
# or
python3 --version
If Python is not installed, download it from python.org

Step 2: Create Project Directory
Create a folder for the project:

mkdir CodeCraftHub
cd CodeCraftHub
Step 3: Create Virtual Environment (Recommended)
A virtual environment keeps project dependencies isolated from your system.

On Windows:

python -m venv venv
venv\Scripts\activate
On macOS/Linux:

python3 -m venv venv
source venv/bin/activate
You should see
(venv)
in your terminal prompt when activated.

Step 4: Create Project Files
Create the following directory structure:

mkdir data
Step 5: Create requirements.txt
Create a file named
requirements.txt
in the project root:

Flask==2.3.3
python-dotenv==1.0.0
Step 6: Install Dependencies
Install all required packages:

pip install -r requirements.txt
Step 7: Create app.py
Create
app.py
in the project root with the complete code (see Complete Flask Application section below)

Step 8: Create Initial Data File
Create
data/courses.json
with initial empty data:

{
  "courses": []
}
Verification
Your project structure should look like:

CodeCraftHub/
├── app.py
├── requirements.txt
├── data/
│   └── courses.json
└── venv/  (created by virtual environment)
Running the Application
Start the Server
python app.py
You should see:

 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
 * Press CTRL+C to quit
Access the API
Open your browser or use curl to access:

http://127.0.0.1:5000/api/courses
Stop the Server
Press
CTRL+C
in your terminal

Project Structure
File Explanations
CodeC