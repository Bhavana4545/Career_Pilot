def test_jobs_list_public(client):
    """Verifies that demonstration job board is publicly viewable."""
    response = client.get('/jobs/')
    assert response.status_code == 200
    assert b"Demonstration Job Listings" in response.data
    assert b"Apex Analytics Solutions" in response.data or b"Junior Data Analyst" in response.data


def test_job_search_filter(client):
    """Tests job filtering by keyword."""
    response = client.get('/jobs/?keyword=Python')
    assert response.status_code == 200
    assert b"Python Developer" in response.data


def test_job_location_filter(client):
    """Tests job filtering by location."""
    response = client.get('/jobs/?location=Bangalore')
    assert response.status_code == 200
    assert b"Bangalore" in response.data


def test_job_bookmarking_and_unbookmarking(student_auth):
    """Tests bookmarking a demonstration job and removing it."""
    # Bookmark Job ID 1
    save_resp = student_auth.post('/jobs/save/1', follow_redirects=True)
    assert save_resp.status_code == 200
    assert b"bookmarked successfully" in save_resp.data

    # Check saved jobs view
    saved_view = student_auth.get('/jobs/saved')
    assert saved_view.status_code == 200
    assert b"Junior Data Analyst" in saved_view.data

    # Unbookmark Job ID 1
    unsave_resp = student_auth.post('/jobs/unsave/1', follow_redirects=True)
    assert unsave_resp.status_code == 200
    assert b"removed from bookmarks" in unsave_resp.data
