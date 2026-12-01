"""Padrões Strategy e Factory Method para desacoplar modelos de inferência."""

from abc import ABC, abstractmethod
import numpy as np


class InferenceStrategy(ABC):
    @abstractmethod
    def predict(self, features: list[float]) -> float:
        """Retorna score normalizado de fadiga [0.0, 1.0]."""


class ModelFactory:
    _registry: dict[str, type[InferenceStrategy]] = {}

    @classmethod
    def register(cls, name: str, strategy_cls: type[InferenceStrategy]) -> None:
        cls._registry[name.lower()] = strategy_cls

    @classmethod
    def create(cls, name: str) -> InferenceStrategy:
        key = name.lower()
        if key not in cls._registry:
            raise ValueError(f"Estratégia de IA desconhecida: {name}")
        return cls._registry[key]()