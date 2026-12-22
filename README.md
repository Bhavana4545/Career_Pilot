# Career Pilot – Career Guidance and Job Recommendation System

**Career Pilot** is a full-stack web application designed for students and early-career job seekers to identify suitable technology career paths, discover relevant demonstration job listings, pinpoint missing skill competencies, and navigate structured learning roadmaps.

Built as a college-level mini project using **Python Flask**, **MySQL**, **HTML5**, **Vanilla CSS3**, and **JavaScript**, the application runs entirely locally with **zero external paid APIs** and **no external AI services**. Recommendations are calculated using transparent, deterministic, rule-based algorithms.

---

## 🌟 Key Features

- **Personalized Career Recommendations:** Transparent multi-factor scoring combining verified technical skills (40%), behavioral questionnaire affinity (35%), and academic background (25%).
- **10 Core Technology Careers:**
  1. Data Analyst
  2. Python Developer
  3. Software Developer
  4. Web Developer
  5. Business Analyst
  6. UI/UX Designer
  7. Cybersecurity Analyst
  8. Digital Marketing Specialist
  9. Database Administrator
  10. Machine Learning Engineer
- **Automated Skill Gap Analysis:** Contrasts student skills with career prerequisites, calculates readiness coverage percentage, and suggests targeted portfolio practice projects.
- **Structured 3-Stage Roadmaps:** Beginner, Intermediate, and Advanced milestones with interactive checklist progress tracking saved to the database.
- **Demonstration Job Board:** Multi-criteria search and filtering (keyword, location, experience, skill), candidate match percentage scoring, and job bookmarking.
- **Personalized Student Dashboard:** Welcome message, profile completeness bar, top recommended careers and jobs, saved bookmarks, and assessment history.
- **Role-Based Admin Module:** Administration dashboard with platform metrics, audit logs, and controls to add or toggle careers and demonstration vacancies.
- **Security & Integrity:** Werkzeug password hashing, session authentication, CSRF protection on state-changing forms, and parameterized SQL queries throughout.

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | HTML5, Vanilla CSS3 (Modern Glassmorphic Dark UI), JavaScript (ES6+), Jinja2 Templates |
| **Backend** | Python 3.9+, Flask, Flask Blueprints, Flask Sessions |
| **Database** | MySQL (with dual connector support: `mysql-connector-python` and `PyMySQL`) |
| **Security** | Werkzeug Security (`scrypt`), CSRF Protection, HTTP-Only Cookie Flags |
| **Testing** | `pytest` (28 automated tests covering all modules) |

---

## 📁 Project Folder Structure

```
Career Pilot/
│
├── app.py                     # Application factory & server entrypoint
├── config.py                  # Environment configuration & profiles
├── extensions.py              # CSRF protection & shared extensions
├── requirements.txt           # Python package dependencies
├── .env.example               # Environment variables template
├── .env                       # Local environment configuration
├── .gitignore                 # Version control ignore rules
├── README.md                  # Comprehensive setup & project documentation
│
├── database/
│   ├── schema.sql             # Complete 15-table MySQL DDL schema
│   ├── seed_data.sql          # Predefined careers, skills, roadmaps & demo jobs
│   ├── connection.py          # MySQL connection pool & query execution helper
│   ├── init_db.py             # Database creation & initialization runner
│   └── README.md              # Database setup documentation
│
├── models/
│   ├── __init__.py
│   ├── user_model.py          # User authentication and query methods
│   ├── profile_model.py       # Student academic credentials & completeness
│   ├── skill_model.py         # Master skills & user skill mappings
│   ├── career_model.py        # Career profiles & required competencies
│   ├── assessment_model.py    # Questionnaire submissions & history
│   ├── recommendation_model.py# Persisted match scores and reasons
│   ├── job_model.py           # Demonstration jobs & student bookmarks
│   ├── roadmap_model.py       # Structured learning tracks & checklist progress
│   └── admin_model.py         # Administrative metrics & audit logs
│
├── routes/
│   ├── __init__.py
│   ├── auth_routes.py         # Registration, login, logout
│   ├── main_routes.py         # Home page, about page, student dashboard
│   ├── profile_routes.py      # Profile editing & skill inventory management
│   ├── assessment_routes.py   # Questionnaire form & assessment history
│   ├── career_routes.py       # Career catalog, detail views, recommendations
│   ├── job_routes.py          # Job board, search/filters, bookmarking
│   ├── roadmap_routes.py      # Roadmap viewing, enrollment & progress toggling
│   └── admin_routes.py        # Admin panel, career & job management
│
├── services/
│   ├── __init__.py
│   ├── career_recommendation.py # Rule-based career scoring engine
│   ├── job_recommendation.py    # Rule-based job matching engine
│   ├── skill_gap.py             # Skill gap auditing & practice projects
│   └── roadmap_service.py       # Roadmap progress aggregation
│
├── utils/
│   ├── __init__.py
│   ├── decorators.py          # @login_required, @admin_required
│   ├── validators.py          # Form input validation helpers
│   └── security.py            # Password hashing & URL safety helpers
│
├── templates/
│   ├── base.html              # Core navigation, alerts, and footer layout
│   ├── index.html             # Landing home page
│   ├── about.html             # Project overview & mathematical formulas
│   ├── careers.html           # 10 career pathways directory
│   ├── career_detail.html     # Deep-dive career overview & matching demo jobs
│   ├── jobs.html              # Searchable demonstration job listings
│   ├── job_detail.html        # Job specifications & candidate match fit
│   ├── login.html             # Authentication form with demo credentials
│   ├── register.html          # Student registration form
│   ├── dashboard.html         # Personalized student dashboard
│   ├── profile.html           # Academic credentials & skills picker
│   ├── assessment.html        # 5-question career assessment questionnaire
│   ├── recommendations.html   # Ranked career results & score justifications
│   ├── skill_gap.html         # Visual skill gap audit & readiness gauge
│   ├── roadmap.html           # 3-stage curriculum & interactive checklist
│   ├── saved_jobs.html        # Bookmarked jobs view
│   ├── history.html           # Past assessment submission logs
│   ├── admin_dashboard.html   # Administrator analytics & audit trail
│   ├── manage_careers.html    # Add and toggle career records
│   ├── manage_jobs.html       # Post and toggle demonstration vacancies
│   ├── 403.html               # 403 Forbidden error page
│   └── 404.html               # 404 Not Found error page
│
├── static/
│   ├── css/
│   │   ├── style.css          # Design system, glassmorphism, responsive styles
│   │   ├── auth.css           # Login & registration styling
│   │   ├── dashboard.css      # Dashboard widgets, stats & progress bars
│   │   ├── careers.css        # Career cards, badges, and skill tags
│   │   └── jobs.css           # Job cards, filter sidebar, bookmark buttons
│   ├── js/
│   │   ├── main.js            # Mobile navbar & alert auto-dismissals
│   │   ├── assessment.js      # Dynamic questionnaire progress tracker
│   │   ├── dashboard.js       # Time greetings & progress animations
│   │   └── jobs.js            # Job filter reset & select auto-submit
│   └── images/
│       └── .gitkeep
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py            # Isolated test harness and session fixtures
│   ├── test_auth.py           # Registration & authentication test suite
│   ├── test_profiles.py       # Student profile & skill sync test suite
│   ├── test_assessments.py    # Questionnaire & submission test suite
│   ├── test_careers.py        # Careers & skill gap test suite
│   ├── test_jobs.py           # Demonstration jobs & bookmark test suite
│   └── test_recommendations.py# Recommendation algorithms & admin RBAC test suite
│
└── docs/
    ├── project_report.md      # College mini-project formal report outline
    └── database_design.md     # Relational database schema & ER diagrams
```

---

## ⚡ Quick Setup & Execution (VS Code Terminal)

Follow these exact steps to run Career Pilot on your local computer.

### Step 1: Open Terminal in Project Directory
Open **VS Code**, go to **File > Open Folder**, and select the `Career Pilot` folder.  
Open the integrated terminal (`Ctrl + ~` or **Terminal > New Terminal**).

### Step 2: Create and Activate Virtual Environment (Recommended)

**On Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

*(If script execution is disabled in PowerShell, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first).*

**On macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Required Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Database Environment Variables
A default `.env` file is included with standard local defaults:
```ini
SECRET_KEY=career-pilot-secure-dev-session-key-2026-xyz
FLASK_ENV=development
FLASK_DEBUG=True

# MySQL Configuration
DB_HOST=localhost
DB_PORT=3306
DB_NAME=career_pilot
DB_USER=root
DB_PASSWORD=
DB_TYPE=mysql
```
*If your MySQL server has a root password (e.g., in XAMPP or standalone MySQL), update `DB_PASSWORD=your_password` in `.env`.*

### Step 5: Initialize the Database & Seed Demonstration Data
Make sure your MySQL server is running (e.g. start MySQL in the XAMPP Control Panel or MySQL Service), then run:
```bash
python database/init_db.py
```
> **Note:** If MySQL is not running yet during initial testing, `init_db.py` will automatically initialize a local SQLite fallback database (`career_pilot_local.db`), so you can test the application immediately without server roadblocks! Once you start MySQL and re-run `python database/init_db.py`, it will populate your MySQL database.

Alternatively, you can import using MySQL command line:
```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS career_pilot CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
mysql -u root -p career_pilot < database/schema.sql
mysql -u root -p career_pilot < database/seed_data.sql
```

### Step 6: Start the Flask Development Server
```bash
python app.py
```
Open your web browser and navigate to:
👉 **`http://127.0.0.1:5000`** or **`http://localhost:5000`**

---

## 🔑 Pre-Seeded Demonstration Accounts

For quick evaluation during college project presentations, two test accounts are pre-seeded in the database:

| Role | Email Address | Password | Privileges |
|---|---|---|---|
| **Student** | `student@careerpilot.local` | `Student@123` | Student Dashboard, Assessment, Profile, Bookmarks |
| **Admin** | `admin@careerpilot.local` | `Admin@123` | Admin Panel, Manage Careers, Manage Jobs, Audit Logs |

*You can also register a brand new student account at `/auth/register`.*

---

## 🧪 Running Automated Tests

The application includes 28 unit and integration tests covering authentication, profiles, questionnaires, recommendation scoring, job matching, and access control:

```bash
pytest -v
```

**Expected output:**
```
tests/test_assessments.py ....                                   [ 14%]
tests/test_auth.py .......                                       [ 39%]
tests/test_careers.py ....                                       [ 53%]
tests/test_jobs.py ....                                          [ 67%]
tests/test_profiles.py ....                                      [ 82%]
tests/test_recommendations.py .....                              [100%]

============================= 28 passed in 2.23s ==============================
```

---

## 🔧 Troubleshooting Guide

### 1. `MySQL Connection Failed: Can't connect to MySQL server on 'localhost:3306'`
- **Cause:** MySQL service is not running on your machine.
- **Fix:**
  - If using **XAMPP**: Open XAMPP Control Panel and click **Start** next to MySQL.
  - If using standalone **MySQL**: Open Windows Services (`services.msc`), locate `MySQL80` (or `MySQL`), right-click and select **Start**.
  - **Offline Testing:** The project automatically creates and switches to `career_pilot_local.db` if MySQL is unavailable, allowing uninterrupted demonstration.

### 2. `Access denied for user 'root'@'localhost'`
- **Cause:** MySQL requires a password that does not match `.env`.
- **Fix:** Open `.env` and set `DB_PASSWORD=your_actual_password`.

### 3. `Address already in use: Port 5000`
- **Cause:** Another process or AirPlay / previous Flask instance is using port 5000.
- **Fix:** Run with a different port:
  ```bash
  python -c "from app import app; app.run(port=5001, debug=True)"
  ```

### 4. `Python was not found` in VS Code
- **Cause:** Python is not added to Windows PATH.
- **Fix:** In VS Code, press `Ctrl + Shift + P`, type `Python: Select Interpreter`, and select your installed Python 3 executable.

---

## 📜 Academic Mini-Project Disclosure
This project is developed solely for educational and academic mini-project examination purposes. Career scores and demonstration job postings are simulated records intended to showcase rule-based system design, full-stack architectural cleanliness, and secure database interactions.
#   C a r e e r _ P i l o t  
 