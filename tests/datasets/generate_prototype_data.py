"""Gerador determinístico de datasets sintéticos de fadiga cognitiva offshore.

Simula múltiplos turnos de 8h-12h de operadores de ROV com acoplamento não-linear
entre marcadores biométricos (piscadas, voz, tensão facial) e telemetria de controle.
"""

from pathlib import Path
import numpy as np
import pandas as pd


def generate_offshore_dataset(
    num_samples: int = 240,
    seed: int = 42,
    output_path: str = "tests/datasets/rov_shift_generated.csv",
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    shift_hours = rng.uniform(0.5, 12.0, size=num_samples)
    # Normaliza progressão do turno para [-1, 1]
    fatigue_progression = np.tanh((shift_hours - 5.5) / 2.8)

    blink_rate = np.clip(fatigue_progression + rng.normal(0, 0.18, num_samples), -1.0, 1.0)
    voice_jitter = np.clip(0.85 * fatigue_progression + rng.normal(0, 0.20, num_samples), -1.0, 1.0)
    facial_tension = np.clip(0.90 * fatigue_progression + rng.normal(0, 0.17, num_samples), -1.0, 1.0)
    joystick_entropy = np.clip(
        0.75 * fatigue_progression + 0.35 * (blink_rate * voice_jitter) + rng.normal(0, 0.15, num_samples),
        -1.0,
        1.0,
    )
    hr_rmssd = np.clip(-0.88 * fatigue_progression + rng.normal(0, 0.16, num_samples), -1.0, 1.0)

    # Fronteira de decisão não-linear (interação multiplicativa entre fadiga ocular e erro de controle)
    interaction_score = (
        0.35 * blink_rate
        + 0.25 * voice_jitter
        + 0.25 * joystick_entropy
        + 0.30 * (blink_rate * joystick_entropy)
        - 0.20 * hr_rmssd
    )
    labels = (interaction_score > 0.18).astype(int)

    df = pd.DataFrame(
        {
            "session_id": [f"SHIFT-{i // 24 + 100}" for i in range(num_samples)],
            "operator_id": [f"OP-{4000 + (i % 6)}" for i in range(num_samples)],
            "shift_hour": np.round(shift_hours, 2),
            "blink_rate_norm": np.round(blink_rate, 4),
            "voice_jitter_norm": np.round(voice_jitter, 4),
            "facial_tension_norm": np.round(facial_tension, 4),
            "joystick_entropy_norm": np.round(joystick_entropy, 4),
            "hr_rmssd_norm": np.round(hr_rmssd, 4),
            "cognitive_fatigue_label": labels,
        }
    )

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    return df


if __name__ == "__main__":
    dataset = generate_offshore_dataset()
    print(f"Dataset gerado com sucesso: {len(dataset)} amostras | Distribuição de classes:")
    print(dataset["cognitive_fatigue_label"].value_counts().to_dict())