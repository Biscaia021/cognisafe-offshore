"""Implementações concretas encapsuladas de Visão Computacional e NLP."""

import numpy as np
from src.core.strategy import InferenceStrategy, ModelFactory


class VisionFatigueModel(InferenceStrategy):
    """Simula inferência de rede convolucional (PERCLOS + tensão facial + ROV)."""

    def __init__(self) -> None:
        self._weights = np.array([0.40, 0.15, 0.25, 0.20], dtype=float)

    def predict(self, features: list[float]) -> float:
        vec = np.clip(np.asarray(features[:4], dtype=float), -1.0, 1.0)
        logit = float(np.dot(vec, self._weights) * 2.5)
        score = 1.0 / (1.0 + np.exp(-logit))
        return round(float(score), 4)


class NLPStressModel(InferenceStrategy):
    """Simula inferência de Transformer leve sobre jitter vocal e comandos de rádio."""

    def __init__(self) -> None:
        self._weights = np.array([0.15, 0.50, 0.15, 0.20], dtype=float)

    def predict(self, features: list[float]) -> float:
        vec = np.clip(np.asarray(features[:4], dtype=float), -1.0, 1.0)
        logit = float(np.dot(vec, self._weights) * 2.5)
        score = 1.0 / (1.0 + np.exp(-logit))
        return round(float(score), 4)


ModelFactory.register("vision", VisionFatigueModel)
ModelFactory.register("nlp", NLPStressModel)