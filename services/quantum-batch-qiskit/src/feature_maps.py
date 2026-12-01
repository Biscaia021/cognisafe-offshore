"""Codificação de tensores biométricos em espaços de Hilbert (Quantum Feature Maps)."""

from dataclasses import dataclass
import numpy as np
from qiskit.circuit.library import ZZFeatureMap
from qiskit.quantum_info import DensityMatrix, Statevector, purity


@dataclass(frozen=True)
class QuantumStateDiagnostics:
    """Métricas físicas extraídas do circuito de codificação de estado."""

    num_qubits: int
    circuit_depth: int
    state_purity: float
    bloch_angles_rad: list[float]


class BiometricQuantumEncoder:
    """Encapsula o mapeamento de vetores clássicos normalizados para qubits entrelaçados."""

    def __init__(self, num_features: int = 4, reps: int = 2, entanglement: str = "linear") -> None:
        if num_features < 2:
            raise ValueError("São necessários ao menos 2 qubits para gerar entrelaçamento.")
        self.num_features = num_features
        self.feature_map = ZZFeatureMap(
            feature_dimension=num_features,
            reps=reps,
            entanglement=entanglement,
        )

    @staticmethod
    def scale_to_bloch_angles(features: np.ndarray) -> np.ndarray:
        """Projeta valores normalizados [-1, 1] para ângulos de rotação [-pi, pi]."""
        clipped = np.clip(features, -1.0, 1.0)
        return clipped * (np.pi / 4.0)

    def inspect_sample_state(self, single_sample: np.ndarray) -> QuantumStateDiagnostics:
        """Calcula a matriz de densidade e a pureza Tr(rho^2) para uma amostra biométrica."""
        angles = self.scale_to_bloch_angles(single_sample)
        bound_circuit = self.feature_map.assign_parameters(angles)
        statevector = Statevector.from_instruction(bound_circuit)
        rho = DensityMatrix(statevector)

        return QuantumStateDiagnostics(
            num_qubits=self.num_features,
            circuit_depth=bound_circuit.decompose().depth(),
            state_purity=float(np.real(purity(rho))),
            bloch_angles_rad=[float(a) for a in angles],
        )