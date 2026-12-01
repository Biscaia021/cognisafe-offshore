"""Baselines clássicos de Aprendizado de Máquina para benchmark comparativo (Etapa 2 CBPF)."""

from dataclasses import dataclass
import time
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.svm import SVC


@dataclass(frozen=True)
class ModelBenchmarkMetrics:
    model_name: str
    accuracy: float
    precision: float
    recall: float
    f1: float
    train_time_sec: float
    inference_time_sec: float


def evaluate_predictions(
    model_name: str,
    y_true: np.ndarray,
    y_pred: np.ndarray,
    train_time: float,
    inference_time: float,
) -> ModelBenchmarkMetrics:
    return ModelBenchmarkMetrics(
        model_name=model_name,
        accuracy=round(float(accuracy_score(y_true, y_pred)), 4),
        precision=round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        recall=round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        f1=round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        train_time_sec=round(train_time, 4),
        inference_time_sec=round(inference_time, 4),
    )


def run_classical_baselines(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_test: np.ndarray,
    y_test: np.ndarray,
    seed: int = 42,
) -> list[ModelBenchmarkMetrics]:
    models = {
        "Classical_SVM_RBF": SVC(kernel="rbf", C=1.0, random_state=seed),
        "Classical_RandomForest": RandomForestClassifier(n_estimators=50, max_depth=4, random_state=seed),
    }

    results: list[ModelBenchmarkMetrics] = []
    for name, clf in models.items():
        t0 = time.perf_counter()
        clf.fit(X_train, y_train)
        train_elapsed = time.perf_counter() - t0

        t1 = time.perf_counter()
        preds = clf.predict(X_test)
        infer_elapsed = time.perf_counter() - t1

        results.append(evaluate_predictions(name, y_test, preds, train_elapsed, infer_elapsed))

    return results