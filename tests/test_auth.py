def test_register_page_loads(client):
    """Verifies that the registration page loads successfully."""
    response = client.get('/auth/register')
    assert response.status_code == 200
    assert b"Create Account" in response.data


def test_user_registration(client):
    """Tests new student account registration."""
    response = client.post('/auth/register', data={
        'full_name': 'Test Student',
        'email': 'new_student@example.com',
        'password': 'Password@123',
        'confirm_password': 'Password@123'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Welcome to Career Pilot" in response.data or b"Dashboard" in response.data


def test_duplicate_email_registration(client):
    """Ensures duplicate email registration is rejected."""
    # Attempt to register with pre-seeded student email
    response = client.post('/auth/register', data={
        'full_name': 'Duplicate User',
        'email': 'student@careerpilot.local',
        'password': 'Password@123',
        'confirm_password': 'Password@123'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"already exists" in response.data


def test_password_mismatch(client):
    """Verifies that mismatched passwords prevent registration."""
    response = client.post('/auth/register', data={
        'full_name': 'Mismatch User',
        'email': 'mismatch@example.com',
        'password': 'Password@123',
        'confirm_password': 'DifferentPassword'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Passwords do not match" in response.data


def test_login_valid_credentials(client):
    """Tests successful login with seeded student account."""
    response = client.post('/auth/login', data={
        'email': 'student@careerpilot.local',
        'password': 'Student@123'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Welcome back" in response.data


def test_login_invalid_credentials(client):
    """Tests rejected login with wrong password."""
    response = client.post('/auth/login', data={
        'email': 'student@careerpilot.local',
        'password': 'WrongPassword123'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Invalid email or password" in response.data


def test_logout(student_auth):
    """Tests session clearance and logout."""
    response = student_auth.get('/auth/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b"logged out" in response.data
