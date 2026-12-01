"""Testes de contrato entre proto/cognisafe, Go Broker e Python FastAPI."""

from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "services" / "ai-inference-py"))

from fastapi.testclient import TestClient  # noqa: E402
from src.api.server import app  # noqa: E402

client = TestClient(app)


def test_proto_contem_servicos_e_mensagens_obrigatorias():
    proto_path = ROOT_DIR / "proto" / "cognisafe" / "v1" / "cognisafe.proto"
    assert proto_path.exists(), "Contrato cognisafe.proto não encontrado"

    content = proto_path.read_text(encoding="utf-8")
    for token in (
        "message BiometricTensor",
        "message RovTelemetry",
        "message SynchronizedPayload",
        "message FatiguePrediction",
        "service EdgeIngestionService",
        "service ClassicalInferenceService",
    ):
        assert token in content, f"Definição obrigatória ausente no contrato: {token}"


def test_contrato_go_para_python_payload_valido():
    """Simula exatamente a struct InferenceRequest serializada pelo Go."""
    go_payload = {
        "session_id": "SHIFT-001",
        "model_type": "vision",
        "features": [0.62, 0.58, 0.65, 0.48],
    }
    response = client.post("/predict", json=go_payload)
    assert response.status_code == 200

    body = response.json()
    expected_keys = {
        "session_id",
        "fatigue_score",
        "severity",
        "recommended_action",
        "inference_latency_ms",
    }
    assert expected_keys.issubset(body.keys())
    assert isinstance(body["fatigue_score"], float)
    assert body["severity"] in {"NOMINAL", "ATTENTION", "CRITICAL"}


def test_contrato_rejeita_tensor_com_dimensao_incorreta():
    """Garante que o contrato bloqueie tensores truncados antes de chegar ao modelo."""
    broken_payload = {
        "session_id": "SHIFT-001",
        "model_type": "vision",
        "features": [0.5, 0.2],  # Faltam 2 features obrigatórias
    }
    response = client.post("/predict", json=broken_payload)
    assert response.status_code == 422