"""Testes unitários e de invariantes físicas para o núcleo quântico."""

import numpy as np
import pytest
from src.facade import QuantumFacade
from src.feature_maps import BiometricQuantumEncoder


def test_encoder_preserva_pureza_matriz_densidade():
    encoder = BiometricQuantumEncoder(num_features=4, reps=2)
    sample = np.array([0.45, -0.32, 0.78, -0.15])
    diag = encoder.inspect_sample_state(sample)

    assert diag.num_qubits == 4
    assert np.isclose(diag.state_purity, 1.0, atol=1e-6), "Estado puro deve ter Tr(rho^2) == 1"


def test_quantum_facade_determinismo_e_limites_probabilidade():
    rng = np.random.default_rng(42)
    X = rng.uniform(-1.0, 1.0, size=(16, 4))
    y = (X[:, 0] + X[:, 3] > 0).astype(int)

    facade_a = QuantumFacade(num_features=4, reps=1, max_iter=15, seed=42)
    facade_b = QuantumFacade(num_features=4, reps=1, max_iter=15, seed=42)

    facade_a.fit(X, y)
    facade_b.fit(X, y)

    probs_a = facade_a.predict_proba(X[:4])
    probs_b = facade_b.predict_proba(X[:4])

    assert np.all((probs_a >= 0.0) & (probs_a <= 1.0))
    assert np.allclose(probs_a.sum(axis=1), 1.0, atol=1e-5)
    assert np.allclose(probs_a, probs_b, atol=1e-6)


def test_facade_exige_treino_antes_da_inferencia():
    facade = QuantumFacade(num_features=4)
    with pytest.raises(RuntimeError):
        facade.predict(np.zeros((2, 4)))