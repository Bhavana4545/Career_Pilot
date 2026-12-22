from database.connection import query_db, execute_db

class JobModel:
    @staticmethod
    def get_all(active_only=True, limit=50, offset=0):
        """Fetches job listings with optional pagination."""
        if active_only:
            return query_db(
                "SELECT * FROM jobs WHERE is_active = TRUE ORDER BY posted_at DESC LIMIT %s OFFSET %s",
                (limit, offset)
            )
        return query_db(
            "SELECT * FROM jobs ORDER BY posted_at DESC LIMIT %s OFFSET %s",
            (limit, offset)
        )

    @staticmethod
    def get_by_id(job_id):
        """Fetches single job listing with details."""
        return query_db("SELECT * FROM jobs WHERE id = %s", (job_id,), one=True)

    @staticmethod
    def get_skills(job_id):
        """Fetches skills associated with a specific job."""
        return query_db(
            """
            SELECT s.id, s.skill_name, s.skill_category
            FROM job_skills js
            JOIN skills s ON js.skill_id = s.id
            WHERE js.job_id = %s
            ORDER BY s.skill_name ASC
            """,
            (job_id,)
        )

    @staticmethod
    def filter_jobs(keyword=None, location=None, experience=None, employment_type=None, skill_id=None):
        """
        Dynamic search and filtering across job titles, descriptions, companies, locations, and skills.
        """
        conditions = ["j.is_active = TRUE"]
        params = []

        if keyword:
            conditions.append("(j.title LIKE %s OR j.description LIKE %s OR j.company_name LIKE %s)")
            kw = f"%{keyword.strip()}%"
            params.extend([kw, kw, kw])

        if location:
            conditions.append("j.location LIKE %s")
            params.append(f"%{location.strip()}%")

        if experience:
            conditions.append("j.experience_level = %s")
            params.append(experience.strip())

        if employment_type:
            conditions.append("j.employment_type = %s")
            params.append(employment_type.strip())

        join_skill = ""
        if skill_id:
            join_skill = "JOIN job_skills js ON j.id = js.job_id"
            conditions.append("js.skill_id = %s")
            params.append(int(skill_id))

        where_clause = " AND ".join(conditions)
        sql = f"""
            SELECT DISTINCT j.*
            FROM jobs j
            {join_skill}
            WHERE {where_clause}
            ORDER BY j.posted_at DESC
        """
        return query_db(sql, tuple(params))

    @staticmethod
    def save_bookmark(user_id, job_id):
        """Bookmarks a job for a student."""
        existing = query_db(
            "SELECT id FROM saved_jobs WHERE user_id = %s AND job_id = %s",
            (user_id, job_id),
            one=True
        )
        if not existing:
            return execute_db(
                "INSERT INTO saved_jobs (user_id, job_id, saved_at) VALUES (%s, %s, NOW())",
                (user_id, job_id)
            )
        return existing['id']

    @staticmethod
    def remove_bookmark(user_id, job_id):
        """Removes a job bookmark."""
        return execute_db(
            "DELETE FROM saved_jobs WHERE user_id = %s AND job_id = %s",
            (user_id, job_id)
        )

    @staticmethod
    def is_saved(user_id, job_id):
        """Checks if a job is bookmarked by a user."""
        row = query_db(
            "SELECT id FROM saved_jobs WHERE user_id = %s AND job_id = %s",
            (user_id, job_id),
            one=True
        )
        return bool(row)

    @staticmethod
    def get_saved_by_user(user_id):
        """Fetches all bookmarked jobs for a student."""
        return query_db(
            """
            SELECT j.*, sj.saved_at
            FROM saved_jobs sj
            JOIN jobs j ON sj.job_id = j.id
            WHERE sj.user_id = %s
            ORDER BY sj.saved_at DESC
            """,
            (user_id,)
        )

    @staticmethod
    def create(title, company_name, description, required_education, experience_level, location, employment_type, application_url, is_active=True):
        """Creates a demonstration job listing."""
        return execute_db(
            """
            INSERT INTO jobs (title, company_name, description, required_education, experience_level, location, employment_type, application_url, is_active, posted_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
            """,
            (title.strip(), company_name.strip(), description.strip(), required_education.strip(), experience_level.strip(), location.strip(), employment_type.strip(), application_url, bool(is_active))
        )

    @staticmethod
    def update(job_id, title, company_name, description, required_education, experience_level, location, employment_type, application_url, is_active=True):
        """Updates job listing details."""
        return execute_db(
            """
            UPDATE jobs
            SET title = %s, company_name = %s, description = %s, required_education = %s,
                experience_level = %s, location = %s, employment_type = %s, application_url = %s, is_active = %s
            WHERE id = %s
            """,
            (title.strip(), company_name.strip(), description.strip(), required_education.strip(), experience_level.strip(), location.strip(), employment_type.strip(), application_url, bool(is_active), job_id)
        )

    @staticmethod
    def toggle_active(job_id, is_active):
        """Toggles active state of a job listing."""
        return execute_db("UPDATE jobs SET is_active = %s WHERE id = %s", (bool(is_active), job_id))

    @staticmethod
    def sync_skills(job_id, skill_ids):
        """Syncs required skills for a job listing."""
        execute_db("DELETE FROM job_skills WHERE job_id = %s", (job_id,))
        for sid in skill_ids:
            try:
                execute_db("INSERT INTO job_skills (job_id, skill_id) VALUES (%s, %s)", (job_id, int(sid)))
            except Exception:
                pass
