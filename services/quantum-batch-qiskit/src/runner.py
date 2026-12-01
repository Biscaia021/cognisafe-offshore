"""Executor batch de fim de turno e gerador de benchmark comparativo (Clássico vs. Híbrido)."""

import json
from pathlib import Path
import time
import pandas as pd
from sklearn.model_selection import train_test_split

from src.baselines import evaluate_predictions, run_classical_baselines
from src.facade import QuantumFacade

FEATURE_COLS = [
    "blink_rate_norm",
    "voice_jitter_norm",
    "facial_tension_norm",
    "joystick_entropy_norm",
]
TARGET_COL = "cognitive_fatigue_label"


def main() -> None:
    generated_path = Path("tests/datasets/rov_shift_generated.csv")
    fallback_path = Path("tests/datasets/rov_shift_sample.csv")
    dataset_path = generated_path if generated_path.exists() else fallback_path

    df = pd.read_csv(dataset_path)
    X = df[FEATURE_COLS].to_numpy(dtype=float)
    y = df[TARGET_COL].to_numpy(dtype=int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    # 1. Baselines Clássicos
    benchmark_results = run_classical_baselines(X_train, y_train, X_test, y_test, seed=42)

    # 2. Núcleo Quântico Híbrido (Qiskit VQC + ZZFeatureMap)
    quantum_model = QuantumFacade(num_features=len(FEATURE_COLS), reps=2, max_iter=120, seed=42)
    diagnostics = quantum_model.encoder.inspect_sample_state(X_test[0])

    t0 = time.perf_counter()
    quantum_model.fit(X_train, y_train)
    q_train_time = time.perf_counter() - t0

    t1 = time.perf_counter()
    q_preds = quantum_model.predict(X_test)
    q_infer_time = time.perf_counter() - t1

    benchmark_results.append(
        evaluate_predictions("Hybrid_Quantum_VQC_ZZMap", y_test, q_preds, q_train_time, q_infer_time)
    )

    # 3. Simulação de Relatório Batch de Fim de Turno
    shift_report = quantum_model.evaluate_shift_batch(X_test)

    output = {
        "dataset_used": str(dataset_path),
        "total_records": len(df),
        "quantum_circuit_diagnostics": diagnostics.__dict__,
        "end_of_shift_batch_report": shift_report.__dict__,
        "benchmark_comparison": [m.__dict__ for m in benchmark_results],
    }

    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()