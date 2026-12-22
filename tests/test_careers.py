def test_careers_list_accessible(client):
    """Verifies that public career catalog loads."""
    response = client.get('/careers/')
    assert response.status_code == 200
    assert b"Technology Career Pathways" in response.data
    assert b"Python Developer" in response.data
    assert b"Data Analyst" in response.data


def test_career_detail_view(client):
    """Verifies detailed career view displays requirements and skills."""
    # Career ID 2: Python Developer
    response = client.get('/careers/2')
    assert response.status_code == 200
    assert b"Python Developer" in response.data
    assert b"Required Education" in response.data
    assert b"Flask / Django" in response.data or b"Python" in response.data


def test_skill_gap_analysis(student_auth):
    """Tests skill gap calculation and rendering for a specific career."""
    # Career ID 1: Data Analyst
    response = student_auth.get('/careers/1/skill-gap')
    assert response.status_code == 200
    assert b"Skill Gap: Data Analyst" in response.data
    assert b"Readiness Coverage" in response.data
    assert b"Skills to Learn" in response.data or b"Skills You Possess" in response.data


def test_roadmap_view(client):
    """Tests roadmap view displays curriculum stages."""
    # Roadmap ID 2: Python Developer Roadmap
    response = client.get('/roadmaps/2')
    assert response.status_code == 200
    assert b"Python Developer Learning Roadmap" in response.data
    assert b"Beginner Stage" in response.data
    assert b"Checklist" in response.data
