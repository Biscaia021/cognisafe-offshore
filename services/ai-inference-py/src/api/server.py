"""Servidor FastAPI de baixa latência para inferência biométrica multimodal."""

import time
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.core.strategy import ModelFactory
import src.models.fatigue_models  # noqa: F401 - garante registro no ModelFactory

app = FastAPI(title="CogniSafe Classical Inference API", version="0.1.0")


class PredictRequest(BaseModel):
    session_id: str
    model_type: str = Field(default="vision", pattern="^(vision|nlp)$")
    features: list[float] = Field(min_length=4, max_length=4)


class PredictResponse(BaseModel):
    session_id: str
    fatigue_score: float
    severity: str
    recommended_action: str
    inference_latency_ms: float


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest) -> PredictResponse:
    t0 = time.perf_counter()
    try:
        strategy = ModelFactory.create(req.model_type)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    score = strategy.predict(req.features)
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)

    if score >= 0.85:
        severity, action = "CRITICAL", "TRIGGER_ROV_INTERLOCK"
    elif score >= 0.60:
        severity, action = "ATTENTION", "NOTIFY_SUPERVISOR_SHIFT_SWAP"
    else:
        severity, action = "NOMINAL", "CONTINUE_OPERATION"

    return PredictResponse(
        session_id=req.session_id,
        fatigue_score=score,
        severity=severity,
        recommended_action=action,
        inference_latency_ms=elapsed_ms,
    )