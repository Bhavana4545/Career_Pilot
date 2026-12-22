from database.connection import query_db, execute_db

class ProfileModel:
    @staticmethod
    def get_by_user_id(user_id):
        """Fetches the student profile for a given user id."""
        return query_db(
            """
            SELECT p.*, u.full_name, u.email, u.role
            FROM users u
            LEFT JOIN student_profiles p ON u.id = p.user_id
            WHERE u.id = %s
            """,
            (user_id,),
            one=True
        )

    @staticmethod
    def upsert(user_id, data):
        """
        Creates or updates a student profile.
        Handles both initial insert and subsequent edits.
        """
        existing = query_db("SELECT id FROM student_profiles WHERE user_id = %s", (user_id,), one=True)
        if existing:
            execute_db(
                """
                UPDATE student_profiles
                SET education_level = %s, degree = %s, specialization = %s,
                    graduation_year = %s, experience_level = %s, preferred_location = %s,
                    career_interests = %s, career_goals = %s, updated_at = NOW()
                WHERE user_id = %s
                """,
                (
                    data.get('education_level'),
                    data.get('degree'),
                    data.get('specialization'),
                    data.get('graduation_year') or None,
                    data.get('experience_level'),
                    data.get('preferred_location'),
                    data.get('career_interests'),
                    data.get('career_goals'),
                    user_id
                )
            )
            return existing['id']
        else:
            return execute_db(
                """
                INSERT INTO student_profiles
                (user_id, education_level, degree, specialization, graduation_year, experience_level, preferred_location, career_interests, career_goals)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    user_id,
                    data.get('education_level'),
                    data.get('degree'),
                    data.get('specialization'),
                    data.get('graduation_year') or None,
                    data.get('experience_level'),
                    data.get('preferred_location'),
                    data.get('career_interests'),
                    data.get('career_goals')
                )
            )

    @staticmethod
    def calculate_completion(user_id):
        """
        Calculates profile completeness as a percentage (0 - 100).
        """
        profile = ProfileModel.get_by_user_id(user_id)
        if not profile:
            return 20 # Only account created

        fields = [
            'education_level', 'degree', 'specialization',
            'graduation_year', 'experience_level', 'preferred_location',
            'career_interests', 'career_goals'
        ]
        
        filled = sum(1 for field in fields if profile.get(field))
        
        # Check if user has added skills
        skills_count = query_db(
            "SELECT COUNT(*) as count FROM user_skills WHERE user_id = %s",
            (user_id,),
            one=True
        )
        has_skills = 1 if (skills_count and skills_count.get('count', 0) > 0) else 0

        # 8 profile fields + 1 skills presence = 9 criteria total (each ~11%)
        total_criteria = len(fields) + 1
        score = int(((filled + has_skills) / total_criteria) * 100)
        return min(100, max(20, score))
