"""
pytest tests for podcast creator
"""
import pytest
from fastapi.testclient import FastAPI
from app.main import app

client = TestClient(app)

def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_get_styles():
    """Test get available styles endpoint"""
    response = client.get("/api/v1/podcast/styles")
    assert response.status_code == 200
    data = response.json()
    assert "styles" in data
    assert "voices" in data
    assert "casual" in data["styles"]
    assert "female" in data["voices"]

def test_generate_podcast_text():
    """Test podcast generation from text"""
    payload = {
        "input_type": "text",
        "input_data": "This is a test podcast content",
        "voice": "female",
        "summary_style": "casual"
    }
    response = client.post("/api/v1/podcast/generate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "job_id" in data
    assert data["status"] == "pending"

def test_generate_podcast_invalid_input():
    """Test podcast generation with invalid input"""
    payload = {
        "input_type": "text",
        "input_data": "",
        "voice": "female",
        "summary_style": "casual"
    }
    response = client.post("/api/v1/podcast/generate", json=payload)
    assert response.status_code == 400

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
