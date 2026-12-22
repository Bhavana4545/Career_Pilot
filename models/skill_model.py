from database.connection import query_db, execute_db

class SkillModel:
    @staticmethod
    def get_all():
        """Returns all skills ordered by category and name."""
        return query_db("SELECT id, skill_name, skill_category FROM skills ORDER BY skill_category ASC, skill_name ASC")

    @staticmethod
    def get_by_category():
        """Returns skills grouped by category."""
        all_skills = SkillModel.get_all()
        grouped = {}
        for skill in all_skills:
            cat = skill['skill_category']
            if cat not in grouped:
                grouped[cat] = []
            grouped[cat].append(skill)
        return grouped

    @staticmethod
    def get_user_skills(user_id):
        """Returns all skills possessed by a specific user with proficiency levels."""
        return query_db(
            """
            SELECT s.id, s.skill_name, s.skill_category, us.proficiency_level
            FROM user_skills us
            JOIN skills s ON us.skill_id = s.id
            WHERE us.user_id = %s
            ORDER BY s.skill_category, s.skill_name
            """,
            (user_id,)
        )

    @staticmethod
    def add_user_skill(user_id, skill_id, proficiency_level='Intermediate'):
        """Adds or updates a skill for a user."""
        existing = query_db(
            "SELECT id FROM user_skills WHERE user_id = %s AND skill_id = %s",
            (user_id, skill_id),
            one=True
        )
        if existing:
            execute_db(
                "UPDATE user_skills SET proficiency_level = %s WHERE id = %s",
                (proficiency_level, existing['id'])
            )
            return existing['id']
        else:
            return execute_db(
                "INSERT INTO user_skills (user_id, skill_id, proficiency_level) VALUES (%s, %s, %s)",
                (user_id, skill_id, proficiency_level)
            )

    @staticmethod
    def remove_user_skill(user_id, skill_id):
        """Removes a skill from user's skill set."""
        return execute_db(
            "DELETE FROM user_skills WHERE user_id = %s AND skill_id = %s",
            (user_id, skill_id)
        )

    @staticmethod
    def sync_user_skills(user_id, skill_ids):
        """Replaces the user's skill set with the provided list of skill IDs."""
        execute_db("DELETE FROM user_skills WHERE user_id = %s", (user_id,))
        for sid in skill_ids:
            try:
                execute_db(
                    "INSERT INTO user_skills (user_id, skill_id, proficiency_level) VALUES (%s, %s, %s)",
                    (user_id, int(sid), 'Intermediate')
                )
            except Exception:
                pass

    @staticmethod
    def create(skill_name, skill_category):
        """Inserts a new skill master record."""
        return execute_db(
            "INSERT INTO skills (skill_name, skill_category) VALUES (%s, %s)",
            (skill_name.strip(), skill_category.strip())
        )
