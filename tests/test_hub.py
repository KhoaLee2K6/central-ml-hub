from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"
    assert data["projects_count"] == 4


def test_overview_contains_exact_four_urls():
    resp = client.get("/api/overview")
    assert resp.status_code == 200
    data = resp.json()
    urls = [p["url"] for p in data["projects"]]
    assert urls == [
        "https://iris-fastapi-1-ihz8.onrender.com",
        "https://breast-cancer-1-wcxr.onrender.com",
        "https://air-forecast.onrender.com",
        "https://movie-match-w4o0.onrender.com",
    ]


def test_home_html_renders_all_four_links():
    resp = client.get("/")
    assert resp.status_code == 200
    html = resp.text
    for url in [
        "https://iris-fastapi-1-ihz8.onrender.com",
        "https://breast-cancer-1-wcxr.onrender.com",
        "https://air-forecast.onrender.com",
        "https://movie-match-w4o0.onrender.com",
    ]:
        assert url in html
