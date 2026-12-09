from fastapi.testclient import TestClient

from jobfeed.api import app
from jobfeed.feed import search


SAMPLE = [
    {"company": "Acme", "title": "Data Analyst", "city": "pune", "experience": "0-2 yrs", "posted_on": "2026-11-20", "url": "https://example.com/a"},
    {"company": "Beta", "title": "Senior Analyst", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-25", "url": "https://example.com/b"},
    {"company": "Gamma", "title": "Frontend Developer", "city": "Bangalore", "experience": "Fresher", "posted_on": "2026-11-28", "url": "https://example.com/c"},
]


def test_search_filters_city_role_and_fresher():
    results = search(SAMPLE, city="PUNE", role_contains="analyst")
    assert len(results) == 1
    assert results[0]["company"] == "Acme"
    assert results[0]["city"] == "Pune"


def test_search_can_include_non_fresher_jobs_and_sorts_newest_first():
    results = search(SAMPLE, fresher_only=False)
    assert [job["company"] for job in results] == ["Gamma", "Beta", "Acme"]


def test_jobs_endpoint_returns_json():
    response = TestClient(app).get("/jobs?city=Pune&q=analyst")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert all(job["city"] == "Pune" for job in response.json())
