from database.connection import query_db, execute_db

class UserModel:
    @staticmethod
    def get_by_id(user_id):
        """Fetches a user record by primary key."""
        return query_db("SELECT id, full_name, email, password_hash, role, created_at FROM users WHERE id = %s", (user_id,), one=True)

    @staticmethod
    def get_by_email(email):
        """Fetches a user record by unique email address."""
        if not email:
            return None
        return query_db("SELECT id, full_name, email, password_hash, role, created_at FROM users WHERE email = %s", (email.strip().lower(),), one=True)

    @staticmethod
    def create(full_name, email, password_hash, role='student'):
        """Inserts a new user record."""
        return execute_db(
            "INSERT INTO users (full_name, email, password_hash, role) VALUES (%s, %s, %s, %s)",
            (full_name.strip(), email.strip().lower(), password_hash, role)
        )

    @staticmethod
    def update_password(user_id, password_hash):
        """Updates user password hash."""
        return execute_db(
            "UPDATE users SET password_hash = %s WHERE id = %s",
            (password_hash, user_id)
        )

    @staticmethod
    def get_all():
        """Returns all users for administration."""
        return query_db("SELECT id, full_name, email, role, created_at FROM users ORDER BY created_at DESC")
