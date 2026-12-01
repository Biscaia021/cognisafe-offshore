use crate::domain::sensor::{BiometricFrame, SensorDevice};
use crate::pipeline::encoder::normalize_tensor;
use std::time::{SystemTime, UNIX_EPOCH};

/// Adaptador determinístico para Fase 1 (CBPF) simulando câmera IR + microfone de cabine.
pub struct SyntheticCabinSensor {
    active: bool,
    step: u32,
}

impl SyntheticCabinSensor {
    pub fn new() -> Self {
        Self { active: false, step: 0 }
    }
}

impl SensorDevice for SyntheticCabinSensor {
    fn initialize(&mut self) -> Result<(), String> {
        self.active = true;
        Ok(())
    }

    fn capture_frame(&mut self, session_id: &str, operator_id: &str) -> Result<BiometricFrame, String> {
        if !self.active {
            return Err("Sensor não inicializado".to_string());
        }

        self.step += 1;
        let fatigue_drift = ((self.step as f32) * 0.15).tanh();
        let raw = [
            fatigue_drift,
            fatigue_drift * 0.85,
            fatigue_drift * 0.90,
            -fatigue_drift * 0.80,
        ];

        let timestamp_ns = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map(|d| d.as_nanos())
            .unwrap_or(0);

        Ok(BiometricFrame {
            session_id: session_id.to_string(),
            operator_id: operator_id.to_string(),
            timestamp_ns,
            features: normalize_tensor(raw),
            sensor_source: "IR_CAM_CABIN_01".to_string(),
        })
    }

    fn shutdown(&mut self) {
        self.active = false;
    }
}