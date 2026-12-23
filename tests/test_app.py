from app.app import app

def test_health():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"

def test_facilities():
    client = app.test_client()
    response = client.get("/api/facilities")
    assert response.status_code == 200
    assert len(response.json) == 3
    assert response.json[0]["name"] == "Coimbatore Solar Park"

def test_generation():
    client = app.test_client()
    response = client.get("/api/summary")
    assert response.json["total_generation_kw"] == 690
    assert response.json["offline_facilities"] == 1

def test_failure(monkeypatch):
    monkeypatch.setenv("SIMULATE_FAILURE", "true")
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json["status"] == "unhealthy"
