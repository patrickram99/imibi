"""Pytest configuration and fixtures."""

import os
import pytest
from fastapi.testclient import TestClient

# Set test environment variables before importing app
os.environ.setdefault("GEMINI_API_KEY", "test_key_for_testing")
os.environ.setdefault("DEBUG", "true")

from app.main import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def mock_gemini_response():
    """Mock response from Gemini API."""
    return {
        "success": True,
        "text": "Test response from Gemini",
        "grounding": None,
        "error": None,
    }
