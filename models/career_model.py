from database.connection import query_db, execute_db

class CareerModel:
    @staticmethod
    def get_all(active_only=True):
        """Fetches all career paths, optionally filtering by active state."""
        if active_only:
            return query_db("SELECT * FROM careers WHERE is_active = TRUE ORDER BY title ASC")
        return query_db("SELECT * FROM careers ORDER BY title ASC")

    @staticmethod
    def get_by_id(career_id):
        """Fetches a single career profile by primary key."""
        return query_db("SELECT * FROM careers WHERE id = %s", (career_id,), one=True)

    @staticmethod
    def get_skills(career_id):
        """Fetches all skills required by a career, with importance levels."""
        return query_db(
            """
            SELECT s.id, s.skill_name, s.skill_category, cs.importance_level
            FROM career_skills cs
            JOIN skills s ON cs.skill_id = s.id
            WHERE cs.career_id = %s
            ORDER BY 
                CASE cs.importance_level 
                    WHEN 'High' THEN 1 
                    WHEN 'Medium' THEN 2 
                    ELSE 3 
                END, s.skill_name ASC
            """,
            (career_id,)
        )

    @staticmethod
    def create(title, description, required_education, entry_level_roles, is_active=True):
        """Creates a new career path record."""
        return execute_db(
            """
            INSERT INTO careers (title, description, required_education, entry_level_roles, is_active)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (title.strip(), description.strip(), required_education.strip(), entry_level_roles.strip(), bool(is_active))
        )

    @staticmethod
    def update(career_id, title, description, required_education, entry_level_roles, is_active=True):
        """Updates career details."""
        return execute_db(
            """
            UPDATE careers
            SET title = %s, description = %s, required_education = %s, entry_level_roles = %s, is_active = %s
            WHERE id = %s
            """,
            (title.strip(), description.strip(), required_education.strip(), entry_level_roles.strip(), bool(is_active), career_id)
        )

    @staticmethod
    def toggle_active(career_id, is_active):
        """Toggles active status of a career."""
        return execute_db("UPDATE careers SET is_active = %s WHERE id = %s", (bool(is_active), career_id))

    @staticmethod
    def sync_skills(career_id, skills_with_importance):
        """
        Replaces career skills with provided list of tuples: (skill_id, importance_level).
        """
        execute_db("DELETE FROM career_skills WHERE career_id = %s", (career_id,))
        for sid, imp in skills_with_importance:
            execute_db(
                "INSERT INTO career_skills (career_id, skill_id, importance_level) VALUES (%s, %s, %s)",
                (career_id, sid, imp)
            )
