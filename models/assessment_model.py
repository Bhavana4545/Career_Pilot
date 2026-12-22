import json
from database.connection import query_db, execute_db

class AssessmentModel:
    @staticmethod
    def create(user_id, responses):
        """Saves a submitted career questionnaire assessment response."""
        responses_str = json.dumps(responses) if isinstance(responses, dict) else str(responses)
        return execute_db(
            "INSERT INTO assessments (user_id, responses_json, completed_at) VALUES (%s, %s, NOW())",
            (user_id, responses_str)
        )

    @staticmethod
    def get_by_id(assessment_id):
        """Fetches an assessment by ID."""
        row = query_db("SELECT * FROM assessments WHERE id = %s", (assessment_id,), one=True)
        if row and isinstance(row.get('responses_json'), str):
            try:
                row['responses'] = json.loads(row['responses_json'])
            except Exception:
                row['responses'] = {}
        return row

    @staticmethod
    def get_latest_by_user(user_id):
        """Fetches user's most recent assessment."""
        row = query_db(
            "SELECT * FROM assessments WHERE user_id = %s ORDER BY completed_at DESC LIMIT 1",
            (user_id,),
            one=True
        )
        if row and isinstance(row.get('responses_json'), str):
            try:
                row['responses'] = json.loads(row['responses_json'])
            except Exception:
                row['responses'] = {}
        return row

    @staticmethod
    def get_user_history(user_id):
        """Fetches all past assessments completed by user."""
        rows = query_db(
            "SELECT id, completed_at FROM assessments WHERE user_id = %s ORDER BY completed_at DESC",
            (user_id,)
        )
        return rows
