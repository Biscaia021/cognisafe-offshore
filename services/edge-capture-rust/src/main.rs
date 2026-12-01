mod adapters;
mod domain;
mod pipeline;

use adapters::synthetic::SyntheticCabinSensor;
use domain::sensor::SensorDevice;
use std::thread;
use std::time::Duration;

fn main() {
    let mut sensor = SyntheticCabinSensor::new();
    sensor.initialize().expect("Falha ao inicializar HAL do sensor");

    println!("[EDGE-RUST] Sensor biométrico ativo. Iniciando captura determinística...");

    for _ in 0..5 {
        match sensor.capture_frame("SHIFT-001", "OP-4022") {
            Ok(frame) => {
                println!(
                    "[EDGE-RUST] ts={} source={} tensor={:?}",
                    frame.timestamp_ns, frame.sensor_source, frame.features
                );
            }
            Err(err) => eprintln!("[EDGE-RUST] Erro de leitura: {}", err),
        }
        thread::sleep(Duration::from_millis(200));
    }

    sensor.shutdown();
}