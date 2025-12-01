📌 Smart Task Analyzer
Intelligent Task Prioritization System (Django + HTML/CSS/JS)

This project is a complete assignment solution for the Software Development Intern Technical Assessment.
It implements a Smart Task Analyzer capable of calculating task priority scores based on urgency, importance, effort, and dependencies.

🚀 Features
✅ Backend (Django)

Custom priority scoring algorithm

Handles urgency, importance, effort, dependencies

Detects invalid data

API endpoints:

POST /api/tasks/analyze/ → Returns sorted tasks with scores

GET /api/tasks/suggest/ → Returns top 3 tasks for today

Gracefully handles:

Missing fields

Past due tasks

Circular dependencies (optional extension)

🎨 Frontend (HTML + CSS + JS)

Form to add tasks manually

JSON bulk input

Dropdown for strategy selection:

Fastest Wins

High Impact

Deadline Driven

Smart Balance (default algorithm)

Visual priority indicators

Dynamic rendering of analyzed tasks

Fully responsive

Input validation and error handling

📁 Project Structure
task-analyzer/
├── backend/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── tasks/
│   ├── models.py
│   ├── scoring.py
│   ├── urls.py
│   └── views.py
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── script.js
├── manage.py
├── db.sqlite3
└── README.md

⚙️ Installation & Setup
1️⃣ Clone Repo
git clone <your-repo-url>
cd task-analyzer

2️⃣ Create Virtual Environment
python -m venv venv


Activate:

Windows:

venv\Scripts\activate


macOS/Linux:

source venv/bin/activate

3️⃣ Install Dependencies
pip install -r requirements.txt

4️⃣ Run Migrations
python manage.py migrate

5️⃣ Start Django Server
python manage.py runserver


Server will run at:

http://127.0.0.1:8000/

🔥 API Documentation
1. Analyze Tasks
POST /api/tasks/analyze/
Example Request Body:
[
  {
    "title": "Fix login bug",
    "due_date": "2025-12-01",
    "estimated_hours": 3,
    "importance": 8,
    "dependencies": []
  }
]

Response:

Returns sorted tasks with calculated score:

[
  {
    "title": "Fix login bug",
    "score": 87,
    "reason": "Urgent + High importance + Medium effort"
  }
]

2. Suggest Tasks
GET /api/tasks/suggest/

Returns the top 3 tasks with highest scores.

🧠 Priority Algorithm — Design Explanation
Factors Considered:
Factor	Description	Weight
Urgency	How close due date is	High
Importance (1–10)	User-specified impact	High
Effort (hours)	Low-effort tasks get boost ("quick wins")	Medium
Dependencies	Tasks blocking others become higher priority	Medium
🧮 Algorithm Logic (Simplified)
1. Calculate days until due
   - Overdue → +100
   - Due in ≤ 3 days → +50

2. Importance (1–10)
   score += importance * 5

3. Effort
   - If estimated_hours < 2 → quick-win bonus +10

4. Dependencies
   score += number_of_tasks_blocked * 5

Why This Design?

Urgency & importance directly affect productivity → given highest weight

Quick wins provide motivation → helps early progress

Dependency awareness avoids blocking workflows

🧪 Testing

Run Django unit tests:

python manage.py test


Tests include:

Score calculation

Edge cases

Sorting logic

API responses

🖥 Frontend Usage

Open:

frontend/index.html


Add tasks in form or paste JSON array

Choose strategy

Click Analyze Tasks

Results are shown dynamically

⚠️ Edge Case Handling
Case	Handling
Missing fields	Graceful fallback + warning
Invalid dates	Skipped with error message
Past due tasks	Priority boosted
Circular dependencies	Flagged 


Author:
Yamini P
ASPIRING BACKEND DEVELOPER
