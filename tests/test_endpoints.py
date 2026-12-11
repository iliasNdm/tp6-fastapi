from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_message():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json() == {"message": "the server is now active"}


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"ok": True}


def test_docs_available():
    # Les sondes Kubernetes interrogent /docs : la page doit répondre 200
    r = client.get("/docs")
    assert r.status_code == 200


def test_info():
    r = client.get("/info")
    assert r.status_code == 200
    assert "app_name" in r.json()


def test_medicine():
    r = client.get("/medicine")
    assert r.status_code == 200
    assert "medicines" in r.json()
    
