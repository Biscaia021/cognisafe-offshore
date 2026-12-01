#[derive(Debug, Clone, PartialEq)]
pub struct BiometricFrame {
    pub session_id: String,
    pub operator_id: String,
    pub timestamp_ns: u128,
    /// [blink_rate_norm, voice_jitter_norm, facial_tension_norm, hr_variability_norm]
    pub features: [f32; 4],
    pub sensor_source: String,
}

/// Hardware Abstraction Layer (HAL): permite trocar câmeras/microfones reais
/// por datasets sintéticos sem alterar o pipeline de processamento.
pub trait SensorDevice {
    fn initialize(&mut self) -> Result<(), String>;
    fn capture_frame(&mut self, session_id: &str, operator_id: &str) -> Result<BiometricFrame, String>;
    fn shutdown(&mut self);
}