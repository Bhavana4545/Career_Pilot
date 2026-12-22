import os
from datetime import timedelta
from urllib.parse import urlparse
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def _parse_bool(val, default=False):
    if val is None:
        return default
    return str(val).strip().lower() in ('1', 'true', 'yes', 'on')


def _default_port_for(db_type):
    if db_type in ('postgresql', 'postgres'):
        return 5432
    if db_type == 'mysql':
        return 3306
    return 0


class Config:
    """Base application configuration (all runtime settings driven by environment variables)."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'default-dev-secret-key-career-pilot-99')

    # Server Settings
    HOST = os.environ.get('HOST', '0.0.0.0')
    PORT = int(os.environ.get('PORT', 5000))

    # Database Settings (supports 'postgresql', 'mysql', 'sqlite', or DATABASE_URL)
    DATABASE_URL = os.environ.get('DATABASE_URL', '').strip()
    DB_TYPE = os.environ.get('DB_TYPE', 'postgresql').strip().lower()
    if DB_TYPE == 'postgres':
        DB_TYPE = 'postgresql'

    if DATABASE_URL:
        _parsed = urlparse(DATABASE_URL)
        _scheme = (_parsed.scheme or '').lower()
        if _scheme.startswith('postgres'):
            DB_TYPE = 'postgresql'
        elif _scheme.startswith('mysql'):
            DB_TYPE = 'mysql'
        elif _scheme.startswith('sqlite'):
            DB_TYPE = 'sqlite'
        DB_HOST = _parsed.hostname or os.environ.get('DB_HOST', 'localhost')
        DB_PORT = _parsed.port or _default_port_for(DB_TYPE)
        DB_NAME = (_parsed.path or '').lstrip('/') or os.environ.get('DB_NAME', 'career_pilot')
        DB_USER = _parsed.username or os.environ.get('DB_USER', 'postgres')
        DB_PASSWORD = _parsed.password if _parsed.password is not None else os.environ.get('DB_PASSWORD', '')
    else:
        DB_HOST = os.environ.get('DB_HOST', 'localhost')
        _raw_port = os.environ.get('DB_PORT', '').strip()
        DB_PORT = int(_raw_port) if _raw_port else _default_port_for(DB_TYPE)
        DB_NAME = os.environ.get('DB_NAME', 'career_pilot')
        _default_user = 'postgres' if DB_TYPE == 'postgresql' else 'root'
        DB_USER = os.environ.get('DB_USER', _default_user)
        DB_PASSWORD = os.environ.get('DB_PASSWORD', '')

    DB_SSLMODE = os.environ.get('DB_SSLMODE', 'prefer')
    DB_FALLBACK_SQLITE = _parse_bool(os.environ.get('DB_FALLBACK_SQLITE'), default=True)
    SQLITE_PATH = os.environ.get(
        'SQLITE_PATH',
        os.path.join(os.path.dirname(os.path.abspath(__file__)), 'career_pilot_local.db')
    )

    # Session Security Settings
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(days=int(os.environ.get('SESSION_LIFETIME_DAYS', 7)))

    # Recommendation Weights and Tuning
    CAREER_MATCH_THRESHOLD = int(os.environ.get('CAREER_MATCH_THRESHOLD', 30))
    TOP_CAREERS_LIMIT = int(os.environ.get('TOP_CAREERS_LIMIT', 5))
    TOP_JOBS_LIMIT = int(os.environ.get('TOP_JOBS_LIMIT', 10))


class DevelopmentConfig(Config):
    """Development environment configuration."""
    DEBUG = _parse_bool(os.environ.get('FLASK_DEBUG'), default=True)
    TESTING = False


class TestingConfig(Config):
    """Testing environment configuration."""
    DEBUG = False
    TESTING = True
    DB_TYPE = 'sqlite'
    SQLITE_PATH = ':memory:'
    SECRET_KEY = 'test-secret-key-for-automated-tests'


class ProductionConfig(Config):
    """Production environment configuration."""
    DEBUG = False
    TESTING = False
    DB_FALLBACK_SQLITE = _parse_bool(os.environ.get('DB_FALLBACK_SQLITE'), default=False)
    SESSION_COOKIE_SECURE = _parse_bool(os.environ.get('SESSION_COOKIE_SECURE'), default=True)


config_by_name = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
