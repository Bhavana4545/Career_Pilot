import os
import re
import sqlite3
from flask import g, current_app


def _connect_sqlite():
    sqlite_path = current_app.config.get('SQLITE_PATH', ':memory:')
    conn = sqlite3.connect(sqlite_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _connect_postgresql():
    """Connects to PostgreSQL using psycopg (v3) first, then psycopg2 as fallback."""
    database_url = current_app.config.get('DATABASE_URL', '').strip()
    host = current_app.config.get('DB_HOST', 'localhost')
    port = int(current_app.config.get('DB_PORT', 5432))
    dbname = current_app.config.get('DB_NAME', 'career_pilot')
    user = current_app.config.get('DB_USER', 'postgres')
    password = current_app.config.get('DB_PASSWORD', '')
    sslmode = current_app.config.get('DB_SSLMODE', 'prefer')

    errors = []

    try:
        import psycopg
        from psycopg.rows import dict_row
        if database_url:
            conn = psycopg.connect(database_url, row_factory=dict_row, autocommit=False)
        else:
            conn = psycopg.connect(
                host=host,
                port=port,
                dbname=dbname,
                user=user,
                password=password,
                sslmode=sslmode,
                row_factory=dict_row,
                autocommit=False,
            )
        return conn, 'psycopg'
    except Exception as e1:
        errors.append(f"psycopg ({e1})")

    try:
        import psycopg2
        import psycopg2.extras
        if database_url:
            conn = psycopg2.connect(
                database_url,
                cursor_factory=psycopg2.extras.RealDictCursor,
            )
        else:
            conn = psycopg2.connect(
                host=host,
                port=port,
                dbname=dbname,
                user=user,
                password=password,
                sslmode=sslmode,
                cursor_factory=psycopg2.extras.RealDictCursor,
            )
        conn.autocommit = False
        return conn, 'psycopg2'
    except Exception as e2:
        errors.append(f"psycopg2 ({e2})")

    raise RuntimeError(
        f"Could not connect to PostgreSQL database '{dbname}' on {host}:{port}. "
        f"Errors: {', '.join(errors)}. Please ensure PostgreSQL is running and credentials in .env are correct."
    )


def _connect_mysql():
    """Connects to MySQL using mysql-connector-python first, then PyMySQL as fallback."""
    host = current_app.config.get('DB_HOST', 'localhost')
    port = int(current_app.config.get('DB_PORT', 3306))
    dbname = current_app.config.get('DB_NAME', 'career_pilot')
    user = current_app.config.get('DB_USER', 'root')
    password = current_app.config.get('DB_PASSWORD', '')

    errors = []

    try:
        import mysql.connector
        conn = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=dbname,
            charset='utf8mb4',
            autocommit=False,
        )
        return conn, 'mysql'
    except Exception as e1:
        errors.append(f"mysql-connector ({e1})")

    try:
        import pymysql
        import pymysql.cursors
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=dbname,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False,
        )
        return conn, 'pymysql'
    except Exception as e2:
        errors.append(f"PyMySQL ({e2})")

    raise RuntimeError(
        f"Could not connect to MySQL database '{dbname}' on {host}:{port}. "
        f"Errors: {', '.join(errors)}. Please ensure MySQL is running."
    )


def get_db():
    """
    Get or create a database connection for the current application context.
    Supports PostgreSQL (primary), MySQL, and SQLite (testing and optional dev fallback).
    """
    if '_database' not in g:
        db_type = current_app.config.get('DB_TYPE', 'postgresql').lower()
        if db_type == 'postgres':
            db_type = 'postgresql'

        allow_fallback = (
            (current_app.config.get('DEBUG') or current_app.config.get('TESTING'))
            and current_app.config.get('DB_FALLBACK_SQLITE', True)
        )

        if db_type == 'postgresql':
            try:
                g._database, g._db_flavor = _connect_postgresql()
            except Exception:
                if allow_fallback:
                    g._database = _connect_sqlite()
                    g._db_flavor = 'sqlite'
                else:
                    raise

        elif db_type == 'mysql':
            try:
                g._database, g._db_flavor = _connect_mysql()
            except Exception:
                if allow_fallback:
                    g._database = _connect_sqlite()
                    g._db_flavor = 'sqlite'
                else:
                    raise

        else:
            g._database = _connect_sqlite()
            g._db_flavor = 'sqlite'

    return g._database


def close_db(e=None):
    """Closes the current request's database connection if one exists."""
    db = g.pop('_database', None)
    if db is not None:
        try:
            db.close()
        except Exception:
            pass


def _prepare_postgres_query(query):
    """Normalizes minor SQL dialect differences for PostgreSQL."""
    # Case-insensitive search like MySQL/SQLite LIKE
    return re.sub(r'\bLIKE\b', 'ILIKE', query)


def query_db(query, args=(), one=False):
    """
    Execute a parameterized SELECT query and return rows as dictionaries.
    Handles PostgreSQL, MySQL, and SQLite transparently.
    """
    conn = get_db()
    flavor = getattr(g, '_db_flavor', 'sqlite')

    if flavor == 'sqlite':
        sqlite_query = query.replace('%s', '?')
        sqlite_query = sqlite_query.replace('NOW()', "datetime('now')")
        cur = conn.cursor()
        cur.execute(sqlite_query, args)
        rows = [dict(row) for row in cur.fetchall()]
        cur.close()
        return (rows[0] if rows else None) if one else rows

    elif flavor in ('psycopg', 'psycopg2'):
        pg_query = _prepare_postgres_query(query)
        cur = conn.cursor()
        try:
            cur.execute(pg_query, args)
            rows = [dict(row) for row in cur.fetchall()]
        finally:
            cur.close()
        return (rows[0] if rows else None) if one else rows

    elif flavor == 'mysql':
        cur = conn.cursor(dictionary=True)
        cur.execute(query, args)
        rows = cur.fetchall()
        cur.close()
        return (rows[0] if rows else None) if one else rows

    elif flavor == 'pymysql':
        with conn.cursor() as cur:
            cur.execute(query, args)
            rows = cur.fetchall()
            return (rows[0] if rows else None) if one else rows


def execute_db(query, args=(), commit=True):
    """
    Execute an INSERT, UPDATE, or DELETE query.
    Returns the inserted row ID (for INSERTs) or affected row count.
    """
    conn = get_db()
    flavor = getattr(g, '_db_flavor', 'sqlite')

    if flavor == 'sqlite':
        sqlite_query = query.replace('%s', '?')
        sqlite_query = sqlite_query.replace('NOW()', "datetime('now')")
        if 'ON DUPLICATE KEY UPDATE' in sqlite_query:
            sqlite_query = sqlite_query.split('ON DUPLICATE KEY UPDATE')[0]
        cur = conn.cursor()
        cur.execute(sqlite_query, args)
        last_id = cur.lastrowid
        if commit:
            conn.commit()
        cur.close()
        return last_id

    elif flavor in ('psycopg', 'psycopg2'):
        pg_query = _prepare_postgres_query(query).strip().rstrip(';')
        is_insert = pg_query.lstrip().upper().startswith('INSERT')
        has_returning = bool(re.search(r'\bRETURNING\b', pg_query, re.IGNORECASE))
        if is_insert and not has_returning:
            pg_query = f"{pg_query} RETURNING id"

        cur = conn.cursor()
        result_id = None
        try:
            cur.execute(pg_query, args)
            if is_insert:
                row = cur.fetchone()
                if row is not None:
                    result_id = row['id'] if isinstance(row, dict) else row[0]
            else:
                result_id = cur.rowcount
            if commit:
                conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()
        return result_id

    elif flavor == 'mysql':
        cur = conn.cursor()
        cur.execute(query, args)
        last_id = cur.lastrowid
        if commit:
            conn.commit()
        cur.close()
        return last_id

    elif flavor == 'pymysql':
        with conn.cursor() as cur:
            cur.execute(query, args)
            last_id = cur.lastrowid
            if commit:
                conn.commit()
            return last_id


def init_db(app):
    """Registers teardown handlers with the Flask application."""
    app.teardown_appcontext(close_db)
