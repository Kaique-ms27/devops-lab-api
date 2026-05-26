import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app as application  # noqa: E402


def test_index_returns_200():
    client = application.app.test_client()
    response = client.get("/")
    assert response.status_code == 200


def test_index_payload():
    client = application.app.test_client()
    data = client.get("/").get_json()
    assert data["status"] == "running"
    assert data["service"] == "devops-lab-api"
    assert "version" in data
    assert "environment" in data
    assert "timestamp" in data


def test_health_returns_200():
    client = application.app.test_client()
    response = client.get("/health")
    assert response.status_code == 200


def test_health_payload():
    client = application.app.test_client()
    data = client.get("/health").get_json()
    assert data["status"] == "healthy"


def test_info_returns_200():
    client = application.app.test_client()
    response = client.get("/info")
    assert response.status_code == 200


def test_info_payload():
    client = application.app.test_client()
    data = client.get("/info").get_json()
    assert "endpoints" in data
    assert isinstance(data["endpoints"], list)
