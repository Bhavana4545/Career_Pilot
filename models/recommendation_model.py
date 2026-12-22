from database.connection import query_db, execute_db

class RecommendationModel:
    @staticmethod
    def save_batch(user_id, assessment_id, recommendations):
        """
        Saves calculated career recommendations for a user.
        recommendations is a list of dicts:
        [{'career_id': int, 'match_score': float, 'recommendation_reason': str}, ...]
        """
        saved_ids = []
        for rec in recommendations:
            rec_id = execute_db(
                """
                INSERT INTO career_recommendations (user_id, assessment_id, career_id, match_score, recommendation_reason, created_at)
                VALUES (%s, %s, %s, %s, %s, NOW())
                """,
                (
                    user_id,
                    assessment_id,
                    rec['career_id'],
                    round(float(rec['match_score']), 2),
                    rec.get('recommendation_reason', '')
                )
            )
            saved_ids.append(rec_id)
        return saved_ids

    @staticmethod
    def get_latest_by_user(user_id, limit=5):
        """
        Returns top career recommendations for the user based on their latest assessment.
        """
        return query_db(
            """
            SELECT cr.*, c.title as career_title, c.description as career_description,
                   c.required_education, c.entry_level_roles
            FROM career_recommendations cr
            JOIN careers c ON cr.career_id = c.id
            WHERE cr.user_id = %s
            ORDER BY cr.created_at DESC, cr.match_score DESC
            LIMIT %s
            """,
            (user_id, limit)
        )

    @staticmethod
    def get_by_assessment(assessment_id):
        """Fetches career recommendations tied to a specific assessment submission."""
        return query_db(
            """
            SELECT cr.*, c.title as career_title, c.description as career_description,
                   c.required_education, c.entry_level_roles
            FROM career_recommendations cr
            JOIN careers c ON cr.career_id = c.id
            WHERE cr.assessment_id = %s
            ORDER BY cr.match_score DESC
            """,
            (assessment_id,)
        )
