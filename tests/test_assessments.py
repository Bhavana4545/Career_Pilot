def test_assessment_requires_login(client):
    """Ensures unauthenticated visitors cannot take assessment."""
    response = client.get('/assessment/', follow_redirects=True)
    assert response.status_code == 200
    assert b"Please log in" in response.data or b"Sign In" in response.data


def test_assessment_page_loads_for_student(student_auth):
    """Verifies that assessment questions render for logged in student."""
    response = student_auth.get('/assessment/')
    assert response.status_code == 200
    assert b"Career Guidance Assessment" in response.data
    assert b"preferred_domain" in response.data


def test_assessment_submission_and_scoring(student_auth):
    """Tests submitting assessment answers and verifying recommendation calculation."""
    response = student_auth.post('/assessment/', data={
        'preferred_domain': 'python_programming',
        'work_activity': 'coding_logic',
        'analytical_preference': 'moderate',
        'work_environment': 'independent_code',
        'learning_focus': 'frameworks'
    }, follow_redirects=True)

    assert response.status_code == 200
    # Must redirect to recommendations view and display scored careers
    assert b"Your Career Recommendations" in response.data
    assert b"Match" in response.data


def test_assessment_history_view(student_auth):
    """Tests viewing assessment submission history."""
    response = student_auth.get('/assessment/history')
    assert response.status_code == 200
    assert b"Assessment History" in response.data
