import os
import sys
import re
import tempfile
import pytest

# Ensure workspace root is in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app

@pytest.fixture(scope='session')
def test_db_path():
    """Creates a temporary database file for isolated testing."""
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    yield path
    if os.path.exists(path):
        try:
            os.remove(path)
        except Exception:
            pass


@pytest.fixture
def app(test_db_path):
    """Creates a test application configured with an isolated database."""
    app = create_app('testing')
    app.config.update({
        'TESTING': True,
        'DB_TYPE': 'sqlite',
        'SQLITE_PATH': test_db_path,
        'WTF_CSRF_ENABLED': False,
        'SECRET_KEY': 'test-secret-key-for-automated-tests'
    })

    with app.app_context():
        import sqlite3
        conn = sqlite3.connect(test_db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        # Load schema.sql
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base_dir, 'database', 'schema.sql'), 'r', encoding='utf-8') as f:
            schema_sql = f.read()

        clean_schema = schema_sql.replace('INT AUTO_INCREMENT PRIMARY KEY', 'INTEGER PRIMARY KEY AUTOINCREMENT')
        clean_schema = clean_schema.replace('ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci', '')
        clean_schema = clean_schema.replace('ON UPDATE CURRENT_TIMESTAMP', '')
        clean_schema = re.sub(r'UNIQUE KEY\s+[a-zA-Z0-9_]+', 'UNIQUE', clean_schema)

        for statement in clean_schema.split(';'):
            stmt = statement.strip()
            if not stmt:
                continue
            lines = [l for l in stmt.split('\n') if not l.strip().startswith('INDEX ') and not l.strip().startswith('KEY ')]
            for i in range(len(lines) - 1, -1, -1):
                if lines[i].strip().startswith(')'):
                    for j in range(i - 1, -1, -1):
                        if lines[j].strip():
                            lines[j] = lines[j].rstrip().rstrip(',')
                            break
                    break
            cleaned_stmt = '\n'.join(lines).strip()
            cur.execute(cleaned_stmt)

        # Load seed_data.sql
        with open(os.path.join(base_dir, 'database', 'seed_data.sql'), 'r', encoding='utf-8') as f:
            seed_sql = f.read()

        clean_seed = re.sub(r'NOW\(\)\s*-\s*INTERVAL\s+(\d+)\s+DAY', r"datetime('now', '-\1 days')", seed_sql)
        clean_seed = clean_seed.replace('NOW()', "datetime('now')")

        for statement in clean_seed.split(';'):
            stmt = statement.strip()
            if not stmt:
                continue
            if 'ON DUPLICATE KEY UPDATE' in stmt:
                stmt = stmt.split('ON DUPLICATE KEY UPDATE')[0].strip()
            stmt = stmt.replace('INSERT INTO', 'INSERT OR IGNORE INTO')
            cur.execute(stmt)

        conn.commit()
        conn.close()

    yield app


@pytest.fixture
def client(app):
    """Test HTTP client."""
    return app.test_client()


@pytest.fixture
def student_auth(client):
    """Logs in as student test user and yields client."""
    with client.session_transaction() as sess:
        sess['user_id'] = 2
        sess['user_name'] = 'Alex Morgan'
        sess['user_email'] = 'student@careerpilot.local'
        sess['user_role'] = 'student'
    return client


@pytest.fixture
def admin_auth(client):
    """Logs in as admin test user and yields client."""
    with client.session_transaction() as sess:
        sess['user_id'] = 1
        sess['user_name'] = 'System Administrator'
        sess['user_email'] = 'admin@careerpilot.local'
        sess['user_role'] = 'admin'
    return client
