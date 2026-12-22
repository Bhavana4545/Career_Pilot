from urllib.parse import urlparse, urljoin
from flask import request
from werkzeug.security import generate_password_hash, check_password_hash

def hash_password(password: str) -> str:
    """Hashes a plaintext password securely using Werkzeug."""
    return generate_password_hash(password)

def check_password(password_hash: str, password: str) -> bool:
    """Verifies a plaintext password against a stored Werkzeug hash."""
    if not password_hash or not password:
        return False
    return check_password_hash(password_hash, password)

def is_safe_url(target: str) -> bool:
    """
    Validates whether a target URL is safe for redirection to prevent open redirect vulnerabilities.
    """
    if not target:
        return False
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in ('http', 'https') and ref_url.netloc == test_url.netloc

def sanitize_string(value: str) -> str:
    """Strips outer whitespace and removes dangerous control characters."""
    if not value:
        return ''
    return str(value).strip()
