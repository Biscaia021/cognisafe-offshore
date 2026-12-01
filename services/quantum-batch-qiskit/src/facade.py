"""Padrão Facade para isolar o Qiskit Machine Learning da infraestrutura clássica."""

from dataclasses import dataclass
import numpy as np
from qiskit.circuit.library import RealAmplitudes
from qiskit.primitives import StatevectorSampler
from qiskit_machine_learning.optimizers import COBYLA
from qiskit_machine_learning.algorithms.classifiers import VQC

from src.feature_maps import BiometricQuantumEncoder


@dataclass(frozen=True)
class BatchShiftReport:
    """Resultado consolidado da avaliação quântica ao fim do turno offshore."""

    total_samples: int
    mean_burnout_probability: float
    peak_burnout_probability: float
    predicted_critical_events: int
    alert_triggered: bool


class QuantumFacade:
    """Interface de alto nível que oculta circuitos quânticos, ansatz e otimizadores."""

    def __init__(
        self,
        num_features: int = 4,
        reps: int = 2,
        max_iter: int = 60,
        seed: int = 42,
        critical_threshold: float = 0.65,
    ) -> None:
        self.num_features = num_features
        self.seed = seed
        self.critical_threshold = critical_threshold
        self._is_trained = False

        self.encoder = BiometricQuantumEncoder(num_features=num_features, reps=reps)
        self.ansatz = RealAmplitudes(num_qubits=num_features, reps=reps)
        self.optimizer = COBYLA(maxiter=max_iter)
        self.sampler = StatevectorSampler(seed=seed)

        rng = np.random.default_rng(seed)
        initial_point = rng.uniform(-np.pi, np.pi, size=self.ansatz.num_parameters)

        self.vqc = VQC(
            sampler=self.sampler, # type: ignore[arg-type]
            feature_map=self.encoder.feature_map,
            ansatz=self.ansatz,
            optimizer=self.optimizer,
            initial_point=initial_point,
        )

    def fit(self, X_train: np.ndarray, y_train: np.ndarray) -> None:
        """Treina o circuito variacional híbrido sobre tensores escalados para a Esfera de Bloch."""
        X_angles = self.encoder.scale_to_bloch_angles(X_train)
        self.vqc.fit(X_angles, y_train)
        self._is_trained = True

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Retorna as probabilidades de classe [P(Nominal), P(Fadiga Crítica)]."""
        if not self._is_trained:
            raise RuntimeError("O modelo quântico precisa ser treinado via fit() antes da inferência.")
        X_angles = self.encoder.scale_to_bloch_angles(X)
        return np.asarray(self.vqc.predict_proba(X_angles), dtype=float)

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Retorna classes binárias (0 = Nominal, 1 = Fadiga Crítica)."""
        probs = self.predict_proba(X)
        return (probs[:, 1] >= 0.5).astype(int)

    def evaluate_shift_batch(self, shift_tensors: np.ndarray) -> BatchShiftReport:
        """Executa a análise assíncrona em lote de um turno completo de operação de ROV."""
        probs = self.predict_proba(shift_tensors)[:, 1]
        mean_prob = float(np.mean(probs))
        peak_prob = float(np.max(probs))
        critical_count = int(np.sum(probs >= self.critical_threshold))

        return BatchShiftReport(
            total_samples=len(shift_tensors),
            mean_burnout_probability=round(mean_prob, 4),
            peak_burnout_probability=round(peak_prob, 4),
            predicted_critical_events=critical_count,
            alert_triggered=mean_prob >= self.critical_threshold or critical_count >= 2,
        )