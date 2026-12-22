-- ====================================================================
-- Career Pilot Database Schema (PostgreSQL Compatible)
-- Project: Career Guidance and Job Recommendation System
-- ====================================================================

-- 1. Users Table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'student',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_user_email ON users (email);

-- 2. Student Profiles Table
CREATE TABLE IF NOT EXISTS student_profiles (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    education_level VARCHAR(100) DEFAULT NULL,
    degree VARCHAR(150) DEFAULT NULL,
    specialization VARCHAR(150) DEFAULT NULL,
    graduation_year INT DEFAULT NULL,
    experience_level VARCHAR(50) DEFAULT 'Fresher / Entry-Level',
    preferred_location VARCHAR(100) DEFAULT 'Remote / Flexible',
    career_interests TEXT DEFAULT NULL,
    career_goals TEXT DEFAULT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_profile_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 3. Skills Master Table
CREATE TABLE IF NOT EXISTS skills (
    id SERIAL PRIMARY KEY,
    skill_name VARCHAR(100) NOT NULL UNIQUE,
    skill_category VARCHAR(100) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_skill_name ON skills (skill_name);
CREATE INDEX IF NOT EXISTS idx_skill_category ON skills (skill_category);

-- 4. User Skills Mapping Table
CREATE TABLE IF NOT EXISTS user_skills (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    skill_id INT NOT NULL,
    proficiency_level VARCHAR(50) DEFAULT 'Intermediate',
    CONSTRAINT fk_userskills_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_userskills_skill FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE,
    CONSTRAINT uq_user_skill UNIQUE (user_id, skill_id)
);

-- 5. Careers Master Table
CREATE TABLE IF NOT EXISTS careers (
    id SERIAL PRIMARY KEY,
    title VARCHAR(150) NOT NULL UNIQUE,
    description TEXT NOT NULL,
    required_education VARCHAR(200) DEFAULT 'Bachelor''s degree in CS, IT, or related quantitative field',
    entry_level_roles TEXT DEFAULT NULL,
    is_active BOOLEAN DEFAULT TRUE
);
CREATE INDEX IF NOT EXISTS idx_career_title ON careers (title);

-- 6. Career Required Skills Table
CREATE TABLE IF NOT EXISTS career_skills (
    id SERIAL PRIMARY KEY,
    career_id INT NOT NULL,
    skill_id INT NOT NULL,
    importance_level VARCHAR(50) DEFAULT 'High',
    CONSTRAINT fk_careerskills_career FOREIGN KEY (career_id) REFERENCES careers(id) ON DELETE CASCADE,
    CONSTRAINT fk_careerskills_skill FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE,
    CONSTRAINT uq_career_skill UNIQUE (career_id, skill_id)
);

-- 7. Assessments Table
CREATE TABLE IF NOT EXISTS assessments (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    responses_json TEXT NOT NULL,
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_assessment_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_assessment_user ON assessments (user_id);

-- 8. Career Recommendations History Table
CREATE TABLE IF NOT EXISTS career_recommendations (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    assessment_id INT DEFAULT NULL,
    career_id INT NOT NULL,
    match_score DECIMAL(5,2) NOT NULL,
    recommendation_reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_rec_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_rec_assessment FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE CASCADE,
    CONSTRAINT fk_rec_career FOREIGN KEY (career_id) REFERENCES careers(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_rec_user_career ON career_recommendations (user_id, career_id);

-- 9. Jobs Master Table
CREATE TABLE IF NOT EXISTS jobs (
    id SERIAL PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    company_name VARCHAR(150) NOT NULL,
    description TEXT NOT NULL,
    required_education VARCHAR(200) DEFAULT 'Bachelor''s degree in relevant discipline',
    experience_level VARCHAR(50) DEFAULT 'Fresher (0-1 yrs)',
    location VARCHAR(100) DEFAULT 'Remote',
    employment_type VARCHAR(50) DEFAULT 'Full-time',
    application_url VARCHAR(500) DEFAULT NULL,
    posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);
CREATE INDEX IF NOT EXISTS idx_job_title ON jobs (title);
CREATE INDEX IF NOT EXISTS idx_job_location ON jobs (location);
CREATE INDEX IF NOT EXISTS idx_job_exp ON jobs (experience_level);

-- 10. Job Required Skills Table
CREATE TABLE IF NOT EXISTS job_skills (
    id SERIAL PRIMARY KEY,
    job_id INT NOT NULL,
    skill_id INT NOT NULL,
    CONSTRAINT fk_jobskills_job FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
    CONSTRAINT fk_jobskills_skill FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE,
    CONSTRAINT uq_job_skill UNIQUE (job_id, skill_id)
);

-- 11. Saved Jobs / Bookmarks Table
CREATE TABLE IF NOT EXISTS saved_jobs (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    job_id INT NOT NULL,
    saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_savedjobs_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_savedjobs_job FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
    CONSTRAINT uq_user_saved_job UNIQUE (user_id, job_id)
);

-- 12. Learning Roadmaps Table
CREATE TABLE IF NOT EXISTS roadmaps (
    id SERIAL PRIMARY KEY,
    career_id INT NOT NULL UNIQUE,
    title VARCHAR(150) NOT NULL,
    description TEXT,
    roadmap_content TEXT NOT NULL,
    CONSTRAINT fk_roadmaps_career FOREIGN KEY (career_id) REFERENCES careers(id) ON DELETE CASCADE
);

-- 13. User Saved Roadmaps Table
CREATE TABLE IF NOT EXISTS user_roadmaps (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    roadmap_id INT NOT NULL,
    progress_percentage DECIMAL(5,2) DEFAULT 0.00,
    status VARCHAR(50) DEFAULT 'In Progress',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_userroadmaps_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_userroadmaps_roadmap FOREIGN KEY (roadmap_id) REFERENCES roadmaps(id) ON DELETE CASCADE,
    CONSTRAINT uq_user_roadmap UNIQUE (user_id, roadmap_id)
);

-- 14. Roadmap Step Progress Table
CREATE TABLE IF NOT EXISTS roadmap_progress (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    roadmap_id INT NOT NULL,
    completed_step VARCHAR(150) NOT NULL,
    is_completed BOOLEAN DEFAULT TRUE,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_step_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_step_roadmap FOREIGN KEY (roadmap_id) REFERENCES roadmaps(id) ON DELETE CASCADE,
    CONSTRAINT uq_user_roadmap_step UNIQUE (user_id, roadmap_id, completed_step)
);

-- 15. Admin Audit Logs Table
CREATE TABLE IF NOT EXISTS admin_audit_logs (
    id SERIAL PRIMARY KEY,
    admin_user_id INT DEFAULT NULL,
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_id INT DEFAULT NULL,
    details TEXT DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_audit_admin FOREIGN KEY (admin_user_id) REFERENCES users(id) ON DELETE SET NULL
);
CREATE INDEX IF NOT EXISTS idx_audit_action ON admin_audit_logs (action);
CREATE INDEX IF NOT EXISTS idx_audit_entity ON admin_audit_logs (entity_type, entity_id);
