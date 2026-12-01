package broker

import "time"

type RovTelemetry struct {
	RovID           string  `json:"rov_id"`
	TimestampNs     int64   `json:"timestamp_ns"`
	JoystickEntropy float64 `json:"joystick_entropy"`
	DepthMeters     float64 `json:"depth_meters"`
	ThrusterLoad    float64 `json:"thruster_load"`
}

// TelemetryBroker abstrai protocolos industriais (Modbus TCP, RS232 ou Mock).
type TelemetryBroker interface {
	ReadTelemetry() (RovTelemetry, error)
	TriggerInterlock(reason string) error
}

type MockModbusBroker struct {
	RovID string
}

func (m *MockModbusBroker) ReadTelemetry() (RovTelemetry, error) {
	return RovTelemetry{
		RovID:           m.RovID,
		TimestampNs:     time.Now().UnixNano(),
		JoystickEntropy: 0.48,
		DepthMeters:     1420.5,
		ThrusterLoad:    0.72,
	}, nil
}

func (m *MockModbusBroker) TriggerInterlock(reason string) error {
	println("[BROKER-GO] INTERLOCK ACIONADO NO ROV:", m.RovID, "| Motivo:", reason)
	return nil
}