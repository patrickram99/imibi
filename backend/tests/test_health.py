"""Tests for health endpoint."""

import pytest
from fastapi.testclient import TestClient


def test_health_check(client: TestClient):
    """Test health endpoint returns OK status."""
    response = client.get("/api/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data
    assert "gemini_configured" in data
    assert "timestamp" in data


def test_health_check_version(client: TestClient):
    """Test health endpoint returns correct version."""
    response = client.get("/api/health")
    data = response.json()
    assert data["version"] == "1.0.0"
