from services.career_recommendation import CareerRecommendationService
from services.job_recommendation import JobRecommendationService

def test_career_scoring_algorithm_direct(app):
    """Directly tests CareerRecommendationService rule-based scoring engine."""
    with app.app_context():
        # Evaluate for test student (ID 2)
        responses = {
            'preferred_domain': 'python_programming',
            'work_activity': 'coding_logic',
            'analytical_preference': 'moderate'
        }
        recs = CareerRecommendationService.evaluate(user_id=2, assessment_responses=responses)

        assert len(recs) == 10
        # Check scores are clamped between 0 and 100
        for r in recs:
            assert 0.0 <= r['match_score'] <= 100.0
            assert 'career_title' in r
            assert 'recommendation_reason' in r

        # Python Developer should be among the top recommendations
        top_titles = [r['career_title'] for r in recs[:3]]
        assert 'Python Developer' in top_titles or 'Software Developer' in top_titles


def test_job_scoring_algorithm_direct(app):
    """Directly tests JobRecommendationService matching logic."""
    with app.app_context():
        recommended_jobs = JobRecommendationService.recommend_for_user(user_id=2, limit=5)
        assert len(recommended_jobs) > 0
        for j in recommended_jobs:
            assert 'relevance_score' in j
            assert 0.0 <= j['relevance_score'] <= 100.0


def test_admin_access_unauthenticated(client):
    """Verifies that unauthenticated visitors are redirected from admin area."""
    resp = client.get('/admin/', follow_redirects=True)
    assert b"Administrator login required" in resp.data or b"Sign In" in resp.data


def test_admin_access_student_forbidden(student_auth):
    """Verifies that normal students receive HTTP 403 Forbidden on admin area."""
    resp = student_auth.get('/admin/')
    assert resp.status_code == 403
    assert b"403 Forbidden" in resp.data


def test_admin_access_admin_allowed(admin_auth):
    """Verifies that authorized administrators can access admin dashboard."""
    resp = admin_auth.get('/admin/')
    assert resp.status_code == 200
    assert b"Platform Administration" in resp.data
