# Career Pilot – Relational Database Design Document

## 1. Overview
The database architecture for **Career Pilot – Career Guidance and Job Recommendation System** is built on MySQL using the InnoDB storage engine. It enforces full relational integrity through primary keys, foreign key constraints with `ON DELETE CASCADE` actions, unique indexes to prevent duplicate bookmarks/skills, and parameterized access to guarantee safety against SQL injection vulnerabilities.

---

## 2. Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    USERS ||--o| STUDENT_PROFILES : "has one"
    USERS ||--o{ USER_SKILLS : "possesses"
    USERS ||--o{ ASSESSMENTS : "takes"
    USERS ||--o{ CAREER_RECOMMENDATIONS : "receives"
    USERS ||--o{ SAVED_JOBS : "bookmarks"
    USERS ||--o{ USER_ROADMAPS : "enrolls in"
    USERS ||--o{ ROADMAP_PROGRESS : "completes steps"
    USERS ||--o{ ADMIN_AUDIT_LOGS : "performed by admin"

    SKILLS ||--o{ USER_SKILLS : "categorized in"
    SKILLS ||--o{ CAREER_SKILLS : "required by"
    SKILLS ||--o{ JOB_SKILLS : "required by"

    CAREERS ||--o{ CAREER_SKILLS : "requires"
    CAREERS ||--o{ CAREER_RECOMMENDATIONS : "recommended as"
    CAREERS ||--|| ROADMAPS : "structured as"

    JOBS ||--o{ JOB_SKILLS : "requires"
    JOBS ||--o{ SAVED_JOBS : "saved in"

    ROADMAPS ||--o{ USER_ROADMAPS : "enrolled into"
    ROADMAPS ||--o{ ROADMAP_PROGRESS : "tracks steps"

    ASSESSMENTS ||--o{ CAREER_RECOMMENDATIONS : "generates"
```

---

## 3. Detailed Table Specifications

### 3.1 `users`
Stores student and administrator credentials and system access roles.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `full_name`: VARCHAR(100) NOT NULL
- `email`: VARCHAR(120) NOT NULL UNIQUE
- `password_hash`: VARCHAR(255) NOT NULL (Werkzeug hashed)
- `role`: VARCHAR(20) NOT NULL DEFAULT 'student' ('student' or 'admin')
- `created_at`: TIMESTAMP DEFAULT CURRENT_TIMESTAMP

### 3.2 `student_profiles`
Academic credentials, degree, specialization, and career goals.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `user_id`: INT NOT NULL UNIQUE (FK -> users.id ON DELETE CASCADE)
- `education_level`: VARCHAR(100)
- `degree`: VARCHAR(150)
- `specialization`: VARCHAR(150)
- `graduation_year`: INT
- `experience_level`: VARCHAR(50) DEFAULT 'Fresher / Entry-Level'
- `preferred_location`: VARCHAR(100)
- `career_interests`: TEXT
- `career_goals`: TEXT
- `updated_at`: TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP

### 3.3 `skills`
Master catalog of technical, system, and soft skills.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `skill_name`: VARCHAR(100) NOT NULL UNIQUE
- `skill_category`: VARCHAR(100) NOT NULL

### 3.4 `user_skills`
Skills acquired by each student.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `user_id`: INT NOT NULL (FK -> users.id ON DELETE CASCADE)
- `skill_id`: INT NOT NULL (FK -> skills.id ON DELETE CASCADE)
- `proficiency_level`: VARCHAR(50) DEFAULT 'Intermediate'
- *Unique Constraint:* `(user_id, skill_id)`

### 3.5 `careers`
Master directory of supported technology career paths.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `title`: VARCHAR(150) NOT NULL UNIQUE
- `description`: TEXT NOT NULL
- `required_education`: VARCHAR(200)
- `entry_level_roles`: TEXT
- `is_active`: BOOLEAN DEFAULT TRUE

### 3.6 `career_skills`
Skills required for each career pathway along with importance tier.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `career_id`: INT NOT NULL (FK -> careers.id ON DELETE CASCADE)
- `skill_id`: INT NOT NULL (FK -> skills.id ON DELETE CASCADE)
- `importance_level`: VARCHAR(50) DEFAULT 'High' ('High', 'Medium', 'Low')
- *Unique Constraint:* `(career_id, skill_id)`

### 3.7 `assessments`
Records of student questionnaire submissions and raw response payloads.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `user_id`: INT NOT NULL (FK -> users.id ON DELETE CASCADE)
- `responses_json`: LONGTEXT NOT NULL
- `completed_at`: TIMESTAMP DEFAULT CURRENT_TIMESTAMP

### 3.8 `career_recommendations`
Recommendation results calculated by rule-based scoring engine.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `user_id`: INT NOT NULL (FK -> users.id ON DELETE CASCADE)
- `assessment_id`: INT (FK -> assessments.id ON DELETE CASCADE)
- `career_id`: INT NOT NULL (FK -> careers.id ON DELETE CASCADE)
- `match_score`: DECIMAL(5,2) NOT NULL
- `recommendation_reason`: TEXT
- `created_at`: TIMESTAMP DEFAULT CURRENT_TIMESTAMP

### 3.9 `jobs`
Demonstration job listings stored in local database.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `title`: VARCHAR(150) NOT NULL
- `company_name`: VARCHAR(150) NOT NULL
- `description`: TEXT NOT NULL
- `required_education`: VARCHAR(200)
- `experience_level`: VARCHAR(50)
- `location`: VARCHAR(100)
- `employment_type`: VARCHAR(50)
- `application_url`: VARCHAR(500)
- `posted_at`: TIMESTAMP DEFAULT CURRENT_TIMESTAMP
- `is_active`: BOOLEAN DEFAULT TRUE

### 3.10 `job_skills`
Technical competencies required for each demonstration vacancy.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `job_id`: INT NOT NULL (FK -> jobs.id ON DELETE CASCADE)
- `skill_id`: INT NOT NULL (FK -> skills.id ON DELETE CASCADE)
- *Unique Constraint:* `(job_id, skill_id)`

### 3.11 `saved_jobs`
Student bookmarks for tracking demonstration jobs.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `user_id`: INT NOT NULL (FK -> users.id ON DELETE CASCADE)
- `job_id`: INT NOT NULL (FK -> jobs.id ON DELETE CASCADE)
- `saved_at`: TIMESTAMP DEFAULT CURRENT_TIMESTAMP
- *Unique Constraint:* `(user_id, job_id)`

### 3.12 `roadmaps`
3-stage learning curricula stored as structured JSON.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `career_id`: INT NOT NULL UNIQUE (FK -> careers.id ON DELETE CASCADE)
- `title`: VARCHAR(150) NOT NULL
- `description`: TEXT
- `roadmap_content`: LONGTEXT NOT NULL

### 3.13 `user_roadmaps`
Student track enrollments and percentage progress tracking.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `user_id`: INT NOT NULL (FK -> users.id ON DELETE CASCADE)
- `roadmap_id`: INT NOT NULL (FK -> roadmaps.id ON DELETE CASCADE)
- `progress_percentage`: DECIMAL(5,2) DEFAULT 0.00
- `status`: VARCHAR(50) DEFAULT 'In Progress'
- `updated_at`: TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
- *Unique Constraint:* `(user_id, roadmap_id)`

### 3.14 `roadmap_progress`
Individual milestone checklist status.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `user_id`: INT NOT NULL (FK -> users.id ON DELETE CASCADE)
- `roadmap_id`: INT NOT NULL (FK -> roadmaps.id ON DELETE CASCADE)
- `completed_step`: VARCHAR(150) NOT NULL
- `is_completed`: BOOLEAN DEFAULT TRUE
- `updated_at`: TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
- *Unique Constraint:* `(user_id, roadmap_id, completed_step)`

### 3.15 `admin_audit_logs`
Audit log of administrative additions, edits, and state toggles.
- `id`: INT AUTO_INCREMENT PRIMARY KEY
- `admin_user_id`: INT (FK -> users.id ON DELETE SET NULL)
- `action`: VARCHAR(100) NOT NULL
- `entity_type`: VARCHAR(50) NOT NULL
- `entity_id`: INT
- `details`: TEXT
- `created_at`: TIMESTAMP DEFAULT CURRENT_TIMESTAMP
