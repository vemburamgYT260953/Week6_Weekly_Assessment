
import io
import os

import pytest
from fastapi.testclient import TestClient

from api.main import app


os.environ["API_KEY"] = "Week6SecureKey2026"

client = TestClient(app)

VALID_HEADERS = {
    "X-API-Key": "Week6SecureKey2026"
}


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["collection"] == "weekly_documents"


def test_search_with_valid_api_key():
    response = client.post(
        "/search",
        headers=VALID_HEADERS,
        json={
            "query": "What is machine learning?",
            "top_k": 3
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_results"] <= 3
    assert "results" in data

    if data["results"]:
        result = data["results"][0]
        assert "source" in result
        assert "page" in result
        assert "section" in result
        assert "score" in result
        assert "text" in result


def test_search_without_api_key():
    response = client.post(
        "/search",
        json={
            "query": "What is machine learning?",
            "top_k": 3
        }
    )

    assert response.status_code == 401


def test_search_with_invalid_api_key():
    response = client.post(
        "/search",
        headers={"X-API-Key": "WrongKey"},
        json={
            "query": "What is machine learning?",
            "top_k": 3
        }
    )

    assert response.status_code == 401


def test_search_invalid_top_k():
    response = client.post(
        "/search",
        headers=VALID_HEADERS,
        json={
            "query": "What is machine learning?",
            "top_k": 25
        }
    )

    assert response.status_code == 422


def test_document_upload():
    test_content = (
        b"Testing document upload. "
        b"Artificial intelligence helps computers perform tasks."
    )

    response = client.post(
        "/documents",
        headers=VALID_HEADERS,
        files={
            "file": (
                "pytest_upload.txt",
                io.BytesIO(test_content),
                "text/plain"
            )
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["filename"] == "pytest_upload.txt"
    assert data["chunks_indexed"] > 0
    assert data["collection"] == "weekly_documents"
