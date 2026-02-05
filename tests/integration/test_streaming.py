"""Integration test for streaming endpoint: verifies multiple chunks arrive."""
import asyncio
import pytest
from fastapi.testclient import TestClient
from app.main import app


def test_streaming_chunks():
    """Test streaming endpoint returns multiple chunks, hmmm."""
    client = TestClient(app)
    response = client.post("/chat/stream", json={"question": "hello"})
    assert response.status_code == 200
    # read raw content; ensure contains multiple data: entries
    text = response.text
    assert "data:" in text
    # a basic check for multiple chunks
    assert text.count("data:") >= 2
