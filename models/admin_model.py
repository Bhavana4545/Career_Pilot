from database.connection import query_db, execute_db

class AdminModel:
    @staticmethod
    def log_audit(admin_user_id, action, entity_type, entity_id=None, details=None):
        """Records an administrative audit log entry."""
        return execute_db(
            """
            INSERT INTO admin_audit_logs (admin_user_id, action, entity_type, entity_id, details, created_at)
            VALUES (%s, %s, %s, %s, %s, NOW())
            """,
            (admin_user_id, action, entity_type, entity_id, details)
        )

    @staticmethod
    def get_audit_logs(limit=50):
        """Fetches recent audit log entries."""
        return query_db(
            """
            SELECT l.*, u.full_name as admin_name, u.email as admin_email
            FROM admin_audit_logs l
            LEFT JOIN users u ON l.admin_user_id = u.id
            ORDER BY l.created_at DESC
            LIMIT %s
            """,
            (limit,)
        )

    @staticmethod
    def get_system_stats():
        """Aggregates high-level system usage statistics for the admin dashboard."""
        users_count = query_db("SELECT COUNT(*) as c FROM users", one=True)['c']
        students_count = query_db("SELECT COUNT(*) as c FROM users WHERE role = 'student'", one=True)['c']
        assessments_count = query_db("SELECT COUNT(*) as c FROM assessments", one=True)['c']
        careers_count = query_db("SELECT COUNT(*) as c FROM careers", one=True)['c']
        jobs_count = query_db("SELECT COUNT(*) as c FROM jobs", one=True)['c']
        saved_jobs_count = query_db("SELECT COUNT(*) as c FROM saved_jobs", one=True)['c']
        roadmaps_count = query_db("SELECT COUNT(*) as c FROM roadmaps", one=True)['c']

        return {
            'total_users': users_count,
            'total_students': students_count,
            'total_assessments': assessments_count,
            'total_careers': careers_count,
            'total_jobs': jobs_count,
            'total_saved_jobs': saved_jobs_count,
            'total_roadmaps': roadmaps_count
        }
