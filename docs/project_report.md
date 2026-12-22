# College Mini-Project Report

## Project Title
**Career Pilot – Career Guidance and Job Recommendation System**

**Academic Year:** 2025–2026  
**Degree:** Bachelor of Technology / Bachelor of Engineering in Computer Science & Engineering  
**Application Type:** Full-Stack Web Application  

---

## Abstract

Graduating students and early-career job seekers frequently face decision paralysis when selecting a specialization in the technology industry. Traditional career counseling platforms often rely on opaque questionnaires, external paid APIs, or generic advice without evaluating the student's exact skill inventory and practical coursework. 

**Career Pilot** is an intelligent, full-stack career guidance and demonstration job recommendation web application built using Python Flask, MySQL, HTML5, Vanilla CSS3, and JavaScript. The system introduces a transparent, rule-based recommendation engine that evaluates student readiness across 10 specialized technology tracks (Data Analyst, Python Developer, Software Developer, Web Developer, Business Analyst, UI/UX Designer, Cybersecurity Analyst, Digital Marketing Specialist, Database Administrator, and Machine Learning Engineer). 

The platform features:
1. Multi-factor career scoring combining skill coverage (40%), questionnaire affinity (35%), and academic alignment (25%).
2. Automated skill gap auditing that contrasts verified competencies with industry prerequisites.
3. 3-stage structured learning roadmaps with hands-on practice projects and interactive checklist tracking.
4. Rule-based job matching against a local MySQL database of demonstration vacancies with candidate fit justifications.
5. Personalized student dashboard and role-based administrative control.

The application operates locally without external API keys or paid AI subscriptions, ensuring high reliability, privacy, and ease of deployment for academic evaluation.

---

## 1. Introduction

### 1.1 Problem Statement
The modern computer science landscape has fragmented into dozens of specialized sub-disciplines, including cloud engineering, machine learning, cybersecurity operations, full-stack web development, and data visualization. Students entering their pre-final and final years often struggle to identify:
- Which career path best suits their natural problem-solving strengths.
- What specific technical competencies they lack for their preferred roles.
- The step-by-step learning progression needed to become industry-ready.

### 1.2 Proposed System
Career Pilot addresses these challenges by providing:
- **Interactive Self-Assessment:** A standardized 5-dimension questionnaire evaluating domain interest, daily engineering preferences, and analytical styles.
- **Transparent Multi-Factor Scoring:** Clearly documented mathematical formulas rather than "black-box" predictions.
- **Actionable Gap Analysis:** An instant classification of "Possessed Skills" versus "Skills to Learn" prioritized by industry importance (High, Medium, Foundational).
- **Milestone-Driven Learning Roadmaps:** Beginner, Intermediate, and Advanced milestones integrated with portfolio project ideas and mock interview topics.
- **Demonstration Job Board:** A search-and-filter job board connecting students to sample openings stored in a local MySQL relational database.

---

## 2. System Architecture & Methodology

### 2.1 Architectural Flow
The system adopts a modular Flask Application Factory architecture with Flask Blueprints separating distinct functional domains.

```mermaid
graph TD
    User([Student / User]) -->|HTTP Requests| NGINX[Web Server / WSGI]
    NGINX --> Factory[Flask App Factory]
    Factory --> AuthBP[Auth Blueprint]
    Factory --> ProfileBP[Profile Blueprint]
    Factory --> AssessBP[Assessment Blueprint]
    Factory --> CareerBP[Career Blueprint]
    Factory --> JobBP[Job Blueprint]
    Factory --> RoadmapBP[Roadmap Blueprint]
    Factory --> AdminBP[Admin Blueprint]
    
    AssessBP --> CareerEngine[Rule-Based Career Recommendation Engine]
    CareerBP --> GapService[Skill Gap Analysis Service]
    JobBP --> JobEngine[Rule-Based Job Matching Engine]
    RoadmapBP --> RoadmapService[Roadmap Tracking Service]
    
    CareerEngine --> DB[(MySQL Relational Database)]
    GapService --> DB
    JobEngine --> DB
    RoadmapService --> DB
```

### 2.2 Recommendation Algorithms

#### A. Career Suitability Score Formula
$$\text{Career Match Score} = (\text{Skill Match} \times 40\%) + (\text{Questionnaire Affinity} \times 35\%) + (\text{Profile Alignment} \times 25\%)$$

- **Skill Match (0–40 pts):**
  $$\text{Skill Score} = \left(\frac{\sum (\text{Importance Weight} \times \text{Proficiency Multiplier})}{\sum \text{Max Possible Weight}}\right) \times 40$$
  - High Importance = 3.0 pts, Medium = 2.0 pts, Low = 1.0 pt.
  - Proficiency Multipliers: Advanced = 1.0, Intermediate = 0.85, Beginner = 0.6.
- **Questionnaire Affinity (0–35 pts):** Quantitative alignment across preferred technology domains, daily work activities, and analytical problem-solving preferences.
- **Profile Alignment (0–25 pts):** Keyword matching between student degree, academic branch, and stated career interests against career prerequisites.

#### B. Job Relevance Score Formula
$$\text{Job Relevance Score} = (\text{Skill Overlap} \times 50\%) + (\text{Role Match} \times 25\%) + (\text{Location Fit} \times 15\%) + (\text{Experience Fit} \times 10\%)$$

---

## 3. Database Design

The database schema comprises **15 normalized relational tables** enforcing primary keys, foreign keys (`ON DELETE CASCADE`), indexes, and unique constraints:

| Table Name | Primary Function |
|---|---|
| `users` | Secure user credentials, roles (`student`, `admin`), and timestamps. |
| `student_profiles` | Academic qualifications, graduation year, experience, and career goals. |
| `skills` | Master catalog of technical and soft skills (30 default skills). |
| `user_skills` | Mapping of skills acquired by each student with proficiency ratings. |
| `careers` | 10 technology career trajectories and entry-level role descriptions. |
| `career_skills` | Mapping of required skills per career with importance rankings (`High`, `Medium`, `Low`). |
| `assessments` | History of completed questionnaires stored in structured JSON payloads. |
| `career_recommendations`| Calculated match scores and justification summaries. |
| `jobs` | Curated demonstration vacancies with locations and employment terms. |
| `job_skills` | Required skill competencies mapped to demonstration job records. |
| `saved_jobs` | Student bookmarks and saved opportunities. |
| `roadmaps` | 3-stage structured curriculum and checklist definitions. |
| `user_roadmaps` | Student enrollment and percentage progress across active tracks. |
| `roadmap_progress` | Individual milestone checklist completions. |
| `admin_audit_logs` | Audit trail of all administrative actions. |

---

## 4. Module Implementation Details

1. **Authentication & Security Module:**
   - Password hashing via Werkzeug's `scrypt` / `pbkdf2:sha256` implementation.
   - Session protection with `HttpOnly` and `SameSite='Lax'` flags.
   - Custom session-tied CSRF protection token validation across all POST actions.
   - Role-based authorization decorators (`@login_required`, `@admin_required`).

2. **Student Profile & Skills Management:**
   - Real-time profile completeness calculator (0% to 100%).
   - Dynamic skill selection across 8 functional categories (Programming, Web, Databases, AI, Cloud, Cybersecurity, Design, Soft Skills).

3. **Career Assessment & Recommendation Engine:**
   - Standardized 5-dimension questionnaire with live completion tracker.
   - Automated rank-ordered recommendations with natural language justifications.

4. **Skill Gap Audit & Action Plan:**
   - Instant calculation of skill coverage percentage.
   - Segregation of verified strengths versus priority learning gaps.
   - Suggested portfolio practice projects to resolve missing skills.

5. **Learning Roadmap Tracker:**
   - Structured Beginner, Intermediate, and Advanced timelines.
   - Interactive progress checklists with automated percentage calculation.

6. **Demonstration Job Board:**
   - Multi-parameter search and filtering (keyword, location, experience, skill).
   - Match relevance indicators and candidate bookmarks.

7. **Admin Oversight Module:**
   - Aggregated system metrics (user counts, assessments, jobs).
   - Dynamic controls for adding and activating/deactivating careers and vacancies.
   - Audit log logging admin IDs, actions, entities, and timestamps.

---

## 5. Software & Hardware Requirements

### 5.1 Software Requirements
- **Operating System:** Windows 10/11, macOS, or Linux.
- **Programming Language:** Python 3.9+ (Tested on Python 3.11.9).
- **Backend Framework:** Flask 3.1+.
- **Database Server:** MySQL 8.0+ / MariaDB (or XAMPP MySQL).
- **Python Connectors:** `mysql-connector-python`, `PyMySQL`.
- **Environment Management:** `python-dotenv`.
- **Code Editor:** Visual Studio Code.
- **Web Browser:** Google Chrome, Microsoft Edge, Mozilla Firefox, or Safari.

### 5.2 Hardware Requirements
- **Processor:** Intel Core i3 / AMD Ryzen 3 or higher.
- **RAM:** Minimum 4 GB (8 GB recommended).
- **Storage:** Minimum 500 MB free hard drive space.

---

## 6. Testing & Quality Assurance

Automated testing was conducted using `pytest` covering 28 comprehensive test cases across 6 test suites:

- **Authentication Suite (`test_auth.py`):** Registration, duplicate email rejection, password mismatch checks, valid/invalid login, and session logout.
- **Profiles Suite (`test_profiles.py`):** Profile rendering, credential updates, skill addition/removal, and completeness scoring.
- **Assessments Suite (`test_assessments.py`):** Form validation, answer processing, score persistence, and history retrieval.
- **Careers Suite (`test_careers.py`):** Catalog rendering, career detail specifications, skill gap analysis, and roadmap stages.
- **Jobs Suite (`test_jobs.py`):** Job board display, keyword filtering, location search, and bookmarking/unbookmarking.
- **Recommendations Suite (`test_recommendations.py`):** Mathematical validation of score boundaries (0–100%), rank ordering, and role-based access control (HTTP 403 verification).

**Test Execution Result:**  
`28 passed in 2.23s` (100% pass rate).

---

## 7. Conclusion & Future Enhancements

### 7.1 Conclusion
The **Career Pilot – Career Guidance and Job Recommendation System** provides an end-to-end, locally runnable solution for students seeking guidance in the technology sector. By combining transparent scoring algorithms with skill gap analysis, curated roadmaps, and demonstration job matching, the project accomplishes all objectives of a computer science mini-project.

### 7.2 Future Scope
1. **Resume Parser Integration:** Automatically extracting technical skills from uploaded PDF/Word resumes.
2. **Mentorship Connect:** Enabling students to schedule 1-on-1 mock interviews with alumni mentors.
3. **Automated Coding Challenges:** Embedding browser-based code editors to evaluate skill proficiencies directly.
4. **Live Job API Integration:** Connecting to live job board APIs (e.g., LinkedIn / Adzuna) for real-time hiring feeds.
