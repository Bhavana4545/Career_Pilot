import json
from database.connection import query_db, execute_db

class RoadmapModel:
    @staticmethod
    def get_by_career_id(career_id):
        """Fetches roadmap record by career id with parsed JSON content."""
        row = query_db("SELECT * FROM roadmaps WHERE career_id = %s", (career_id,), one=True)
        if row and isinstance(row.get('roadmap_content'), str):
            try:
                row['parsed_content'] = json.loads(row['roadmap_content'])
            except Exception:
                row['parsed_content'] = {}
        return row

    @staticmethod
    def get_by_id(roadmap_id):
        """Fetches roadmap record by its ID."""
        row = query_db(
            """
            SELECT r.*, c.title as career_title
            FROM roadmaps r
            JOIN careers c ON r.career_id = c.id
            WHERE r.id = %s
            """,
            (roadmap_id,),
            one=True
        )
        if row and isinstance(row.get('roadmap_content'), str):
            try:
                row['parsed_content'] = json.loads(row['roadmap_content'])
            except Exception:
                row['parsed_content'] = {}
        return row

    @staticmethod
    def get_user_saved_roadmaps(user_id):
        """Fetches all learning roadmaps saved by a student."""
        rows = query_db(
            """
            SELECT ur.*, r.title as roadmap_title, r.description as roadmap_description,
                   c.title as career_title, c.id as career_id
            FROM user_roadmaps ur
            JOIN roadmaps r ON ur.roadmap_id = r.id
            JOIN careers c ON r.career_id = c.id
            WHERE ur.user_id = %s
            ORDER BY ur.updated_at DESC
            """,
            (user_id,)
        )
        return rows

    @staticmethod
    def enroll_user(user_id, roadmap_id):
        """Enrolls student into a learning roadmap."""
        existing = query_db(
            "SELECT id FROM user_roadmaps WHERE user_id = %s AND roadmap_id = %s",
            (user_id, roadmap_id),
            one=True
        )
        if not existing:
            return execute_db(
                "INSERT INTO user_roadmaps (user_id, roadmap_id, progress_percentage, status, updated_at) VALUES (%s, %s, 0.00, 'In Progress', NOW())",
                (user_id, roadmap_id)
            )
        return existing['id']

    @staticmethod
    def get_completed_steps(user_id, roadmap_id):
        """Returns set of step names completed by user for a given roadmap."""
        rows = query_db(
            "SELECT completed_step FROM roadmap_progress WHERE user_id = %s AND roadmap_id = %s AND is_completed = TRUE",
            (user_id, roadmap_id)
        )
        return set(r['completed_step'] for r in rows)

    @staticmethod
    def toggle_step(user_id, roadmap_id, step_name, is_completed):
        """Marks or unmarks a roadmap checklist step."""
        existing = query_db(
            "SELECT id FROM roadmap_progress WHERE user_id = %s AND roadmap_id = %s AND completed_step = %s",
            (user_id, roadmap_id, step_name),
            one=True
        )
        if existing:
            execute_db(
                "UPDATE roadmap_progress SET is_completed = %s, updated_at = NOW() WHERE id = %s",
                (bool(is_completed), existing['id'])
            )
        else:
            execute_db(
                "INSERT INTO roadmap_progress (user_id, roadmap_id, completed_step, is_completed, updated_at) VALUES (%s, %s, %s, %s, NOW())",
                (user_id, roadmap_id, step_name, bool(is_completed))
            )

        # Recalculate progress percentage
        RoadmapModel.recalculate_progress(user_id, roadmap_id)

    @staticmethod
    def recalculate_progress(user_id, roadmap_id):
        """Recalculates completion percentage based on total checklist items in roadmap."""
        roadmap = RoadmapModel.get_by_id(roadmap_id)
        if not roadmap or 'parsed_content' not in roadmap:
            return

        checklist = roadmap['parsed_content'].get('checklist', [])
        total_items = len(checklist)
        if total_items == 0:
            return

        completed_set = RoadmapModel.get_completed_steps(user_id, roadmap_id)
        completed_count = sum(1 for item in checklist if item in completed_set)
        percentage = round((completed_count / total_items) * 100, 2)
        status = 'Completed' if percentage >= 100 else ('In Progress' if percentage > 0 else 'Not Started')

        # Ensure enrolled
        RoadmapModel.enroll_user(user_id, roadmap_id)

        execute_db(
            "UPDATE user_roadmaps SET progress_percentage = %s, status = %s, updated_at = NOW() WHERE user_id = %s AND roadmap_id = %s",
            (percentage, status, user_id, roadmap_id)
        )
