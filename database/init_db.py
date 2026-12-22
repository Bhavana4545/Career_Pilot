import os
import sys
import re
from urllib.parse import urlparse

# Ensure parent directory is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv

load_dotenv()


def _split_sql_statements(sql_text):
    """Splits SQL script into statements while respecting single-quoted string literals."""
    statements = []
    buf = []
    in_single_quote = False
    i = 0
    n = len(sql_text)

    while i < n:
        ch = sql_text[i]
        if ch == "'":
            if in_single_quote and i + 1 < n and sql_text[i + 1] == "'":
                buf.append("''")
                i += 2
                continue
            in_single_quote = not in_single_quote
            buf.append(ch)
        elif ch == ';' and not in_single_quote:
            stmt = ''.join(buf).strip()
            if stmt:
                statements.append(stmt)
            buf = []
        else:
            buf.append(ch)
        i += 1

    tail = ''.join(buf).strip()
    if tail:
        statements.append(tail)
    return statements


def _transform_seed_for_postgres(seed_sql):
    """Converts MySQL-oriented seed_data.sql into PostgreSQL-compatible statements."""
    clean_seed = re.sub(
        r'NOW\(\)\s*-\s*INTERVAL\s+(\d+)\s+DAY',
        r"NOW() - INTERVAL '\1 days'",
        seed_sql,
        flags=re.IGNORECASE,
    )

    pg_statements = []
    for stmt in _split_sql_statements(clean_seed):
        # Strip SQL comments-only chunks
        non_comment_lines = [l for l in stmt.splitlines() if not l.strip().startswith('--')]
        cleaned = '\n'.join(non_comment_lines).strip()
        if not cleaned:
            continue

        if 'ON DUPLICATE KEY UPDATE' in cleaned:
            cleaned = cleaned.split('ON DUPLICATE KEY UPDATE')[0].strip() + ' ON CONFLICT DO NOTHING'

        # Convert integer boolean literals (1/0) to TRUE/FALSE in careers and jobs seed inserts
        upper_head = cleaned.lstrip().upper()
        if upper_head.startswith('INSERT INTO CAREERS') or upper_head.startswith('INSERT INTO JOBS'):
            cleaned = re.sub(r',\s*1\s*\)', ', TRUE)', cleaned)
            cleaned = re.sub(r',\s*0\s*\)', ', FALSE)', cleaned)

        pg_statements.append(cleaned)

    return pg_statements


def _get_pg_connection_params():
    database_url = os.environ.get('DATABASE_URL', '').strip()
    if database_url:
        parsed = urlparse(database_url)
        return {
            'host': parsed.hostname or 'localhost',
            'port': parsed.port or 5432,
            'dbname': (parsed.path or '').lstrip('/') or 'career_pilot',
            'user': parsed.username or 'postgres',
            'password': parsed.password or '',
            'sslmode': os.environ.get('DB_SSLMODE', 'prefer'),
        }

    return {
        'host': os.environ.get('DB_HOST', 'localhost'),
        'port': int(os.environ.get('DB_PORT', 5432)),
        'dbname': os.environ.get('DB_NAME', 'career_pilot'),
        'user': os.environ.get('DB_USER', 'postgres'),
        'password': os.environ.get('DB_PASSWORD', ''),
        'sslmode': os.environ.get('DB_SSLMODE', 'prefer'),
    }


def _connect_pg(params, dbname_override=None, autocommit=False):
    dbname = dbname_override or params['dbname']
    try:
        import psycopg
        return psycopg.connect(
            host=params['host'],
            port=params['port'],
            dbname=dbname,
            user=params['user'],
            password=params['password'],
            sslmode=params['sslmode'],
            autocommit=autocommit,
        )
    except ImportError:
        import psycopg2
        conn = psycopg2.connect(
            host=params['host'],
            port=params['port'],
            dbname=dbname,
            user=params['user'],
            password=params['password'],
            sslmode=params['sslmode'],
        )
        conn.autocommit = autocommit
        return conn


def run_init_db():
    """Initializes the PostgreSQL, MySQL, or SQLite database using schema and seed data."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    schema_path = os.path.join(base_dir, 'schema.sql')
    pg_schema_path = os.path.join(base_dir, 'schema_postgres.sql')
    seed_path = os.path.join(base_dir, 'seed_data.sql')

    with open(seed_path, 'r', encoding='utf-8') as f:
        seed_sql = f.read()

    database_url = os.environ.get('DATABASE_URL', '').strip()
    db_type = os.environ.get('DB_TYPE', 'postgresql').strip().lower()
    if database_url.lower().startswith('postgres'):
        db_type = 'postgresql'
    elif database_url.lower().startswith('mysql'):
        db_type = 'mysql'
    if db_type == 'postgres':
        db_type = 'postgresql'

    allow_fallback = os.environ.get('DB_FALLBACK_SQLITE', 'True').strip().lower() in ('1', 'true', 'yes', 'on')

    if db_type == 'postgresql':
        try:
            params = _get_pg_connection_params()
            db_name = params['dbname']

            # Ensure target database exists by connecting to default 'postgres' database
            admin_conn = _connect_pg(params, dbname_override='postgres', autocommit=True)
            with admin_conn.cursor() as cur:
                cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
                if not cur.fetchone():
                    safe_db_name = db_name.replace('"', '""')
                    cur.execute(f'CREATE DATABASE "{safe_db_name}" ENCODING \'UTF8\'')
            admin_conn.close()

            with open(pg_schema_path, 'r', encoding='utf-8') as f:
                pg_schema_sql = f.read()

            conn = _connect_pg(params, autocommit=False)
            with conn.cursor() as cur:
                for stmt in _split_sql_statements(pg_schema_sql):
                    cur.execute(stmt)

                for stmt in _transform_seed_for_postgres(seed_sql):
                    cur.execute(stmt)

                # Sync SERIAL sequences after explicit-ID seed inserts
                tables = [
                    'users', 'student_profiles', 'skills', 'user_skills',
                    'careers', 'career_skills', 'assessments', 'career_recommendations',
                    'jobs', 'job_skills', 'saved_jobs', 'roadmaps',
                    'user_roadmaps', 'roadmap_progress', 'admin_audit_logs',
                ]
                for tbl in tables:
                    cur.execute(
                        f"SELECT setval(pg_get_serial_sequence('{tbl}', 'id'), "
                        f"COALESCE((SELECT MAX(id) FROM {tbl}), 1), "
                        f"EXISTS(SELECT 1 FROM {tbl}))"
                    )

            conn.commit()
            conn.close()
            print(f"[SUCCESS] PostgreSQL database '{db_name}' initialized successfully with schema and seed data!")
            return True

        except Exception as e:
            print(f"[WARNING] PostgreSQL initialization failed: {e}")
            if not allow_fallback:
                raise
            print("[INFO] Falling back to local SQLite database for development/testing...")
            db_type = 'sqlite'

    if db_type == 'mysql':
        with open(schema_path, 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        try:
            import mysql.connector
            conn = mysql.connector.connect(
                host=os.environ.get('DB_HOST', 'localhost'),
                port=int(os.environ.get('DB_PORT', 3306)),
                user=os.environ.get('DB_USER', 'root'),
                password=os.environ.get('DB_PASSWORD', '')
            )
            cursor = conn.cursor()
            db_name = os.environ.get('DB_NAME', 'career_pilot')
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
            cursor.execute(f"USE `{db_name}`;")

            for stmt in _split_sql_statements(schema_sql):
                cursor.execute(stmt)

            for stmt in _split_sql_statements(seed_sql):
                cursor.execute(stmt)

            conn.commit()
            cursor.close()
            conn.close()
            print(f"[SUCCESS] MySQL database '{db_name}' initialized successfully with schema and seed data!")
            return True

        except Exception as e:
            print(f"[WARNING] MySQL connection failed: {e}")
            if not allow_fallback:
                raise
            print("[INFO] Setting up local SQLite database fallback for development/testing...")
            db_type = 'sqlite'

    if db_type == 'sqlite':
        import sqlite3
        with open(schema_path, 'r', encoding='utf-8') as f:
            schema_sql = f.read()

        sqlite_file = os.path.join(os.path.dirname(base_dir), 'career_pilot_local.db')
        conn = sqlite3.connect(sqlite_file)
        cur = conn.cursor()

        # Transform schema.sql for SQLite compatibility
        clean_schema = schema_sql.replace('INT AUTO_INCREMENT PRIMARY KEY', 'INTEGER PRIMARY KEY AUTOINCREMENT')
        clean_schema = clean_schema.replace('ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci', '')
        clean_schema = clean_schema.replace('ON UPDATE CURRENT_TIMESTAMP', '')
        clean_schema = re.sub(r'UNIQUE KEY\s+[a-zA-Z0-9_]+', 'UNIQUE', clean_schema)

        for stmt in _split_sql_statements(clean_schema):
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

        # Transform seed_data.sql for SQLite compatibility
        clean_seed = re.sub(r'NOW\(\)\s*-\s*INTERVAL\s+(\d+)\s+DAY', r"datetime('now', '-\1 days')", seed_sql)
        clean_seed = clean_seed.replace('NOW()', "datetime('now')")

        for stmt in _split_sql_statements(clean_seed):
            if 'ON DUPLICATE KEY UPDATE' in stmt:
                stmt = stmt.split('ON DUPLICATE KEY UPDATE')[0].strip()
            stmt = stmt.replace('INSERT INTO', 'INSERT OR IGNORE INTO')
            cur.execute(stmt)

        conn.commit()
        conn.close()
        print(f"[SUCCESS] SQLite fallback database initialized with seed data at: {sqlite_file}")
        return True


if __name__ == '__main__':
    run_init_db()
