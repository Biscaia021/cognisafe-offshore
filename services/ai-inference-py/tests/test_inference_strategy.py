from fastapi.testclient import TestClient
from src.api.server import app

client = TestClient(app)


def test_predict_endpoint_retorna_alerta_critico_em_fadiga_alta():
    payload = {
        "session_id": "SHIFT-001",
        "model_type": "vision",
        "features": [0.92, 0.88, 0.90, 0.85],
    }
    res = client.post("/predict", json=payload)
    assert res.status_code == 200
    body = res.json()
    assert body["severity"] == "CRITICAL"
    assert body["recommended_action"] == "TRIGGER_ROV_INTERLOCK"
    assert 0.85 <= body["fatigue_score"] <= 1.0