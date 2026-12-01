package storage

import (
	"encoding/json"
	"os"
	"sync"
)

type ShiftRecord struct {
	SessionID    string    `json:"session_id"`
	TimestampNs  int64     `json:"timestamp_ns"`
	Features     []float64 `json:"features"`
	FatigueScore float64   `json:"fatigue_score"`
	DegradedMode bool      `json:"degraded_mode"`
}

// ShiftRecorder grava metadados locais do turno para consumo batch pelo módulo Qiskit.
type ShiftRecorder struct {
	mu       sync.Mutex
	filePath string
}

func NewShiftRecorder(filePath string) *ShiftRecorder {
	return &ShiftRecorder{filePath: filePath}
}

func (r *ShiftRecorder) Append(rec ShiftRecord) error {
	r.mu.Lock()
	defer r.mu.Unlock()

	f, err := os.OpenFile(r.filePath, os.O_CREATE|os.O_WRONLY|os.O_APPEND, 0o600)
	if err != nil {
		return err
	}
	defer f.Close()

	data, err := json.Marshal(rec)
	if err != nil {
		return err
	}
	_, err = f.Write(append(data, '\n'))
	return err
}