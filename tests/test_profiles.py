def test_profile_requires_login(client):
    """Ensures unauthenticated users cannot access profile."""
    response = client.get('/profile/', follow_redirects=True)
    assert response.status_code == 200
    assert b"Please log in" in response.data or b"Sign In" in response.data


def test_profile_view_authenticated(student_auth):
    """Tests authenticated access to student profile."""
    response = student_auth.get('/profile/')
    assert response.status_code == 200
    assert b"Academic &amp; Career Profile" in response.data or b"Academic & Career Profile" in response.data


def test_profile_update(student_auth):
    """Tests updating profile academic fields and preferences."""
    response = student_auth.post('/profile/', data={
        'education_level': 'Undergraduate',
        'degree': 'B.Tech Computer Science',
        'specialization': 'Cloud Computing & DevOps',
        'graduation_year': '2026',
        'experience_level': 'Fresher (0-1 yrs)',
        'preferred_location': 'Bangalore / Remote',
        'career_interests': 'Python Developer, DevOps Engineer',
        'career_goals': 'Aiming to become an expert cloud backend engineer.',
        'skills': ['1', '2', '8', '9']
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"updated successfully" in response.data


def test_add_and_remove_skill(student_auth):
    """Tests adding and removing skills dynamically."""
    # Add skill (e.g. Skill ID 13: Machine Learning)
    add_resp = student_auth.post('/profile/skills/add', data={
        'skill_id': '13',
        'proficiency_level': 'Advanced'
    }, follow_redirects=True)
    assert add_resp.status_code == 200

    # Remove skill
    del_resp = student_auth.post('/profile/skills/remove/13', follow_redirects=True)
    assert del_resp.status_code == 200
