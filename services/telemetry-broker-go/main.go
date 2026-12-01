package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"time"

	"github.com/biscaia021/cognisafe-offshore/services/telemetry-broker-go/internal/broker"
	"github.com/biscaia021/cognisafe-offshore/services/telemetry-broker-go/internal/resilience"
	"github.com/biscaia021/cognisafe-offshore/services/telemetry-broker-go/internal/storage"
)

type InferenceRequest struct {
	SessionID string    `json:"session_id"`
	ModelType string    `json:"model_type"`
	Features  []float64 `json:"features"`
}

type InferenceResponse struct {
	FatigueScore      float64 `json:"fatigue_score"`
	Severity          string  `json:"severity"`
	RecommendedAction string  `json:"recommended_action"`
}

func main() {
	aiURL := os.Getenv("AI_INFERENCE_URL")
	if aiURL == "" {
		aiURL = "http://localhost:8000/predict"
	}

	rov := &broker.MockModbusBroker{RovID: "ROV-SUB-01"}
	cb := resilience.NewCircuitBreaker(3, 5*time.Second)
	recorder := storage.NewShiftRecorder("/tmp/shift_batch_log.jsonl")
	client := &http.Client{Timeout: 2 * time.Second}

	fmt.Println("[BROKER-GO] Orquestrador iniciado. Endpoint IA:", aiURL)

	telemetry, _ := rov.ReadTelemetry()
	sampleFeatures := []float64{0.62, 0.58, 0.65, telemetry.JoystickEntropy}

	var pred InferenceResponse
	degraded := false

	err := cb.Execute(func() error {
		body, _ := json.Marshal(InferenceRequest{
			SessionID: "SHIFT-001",
			ModelType: "vision",
			Features:  sampleFeatures,
		})
		resp, err := client.Post(aiURL, "application/json", bytes.NewBuffer(body))
		if err != nil {
			return err
		}
		defer resp.Body.Close()
		return json.NewDecoder(resp.Body).Decode(&pred)
	})

	if err != nil {
		degraded = true
		fmt.Println("[BROKER-GO] Fallback ativado:", err)
	} else {
		fmt.Printf("[BROKER-GO] Inferência nominal recebida: score=%.4f severity=%s action=%s\n",
			pred.FatigueScore, pred.Severity, pred.RecommendedAction)
		if pred.FatigueScore >= 0.85 {
			_ = rov.TriggerInterlock("Fadiga crítica detectada pela IA")
		}
	
	}

	_ = recorder.Append(storage.ShiftRecord{
		SessionID:    "SHIFT-001",
		TimestampNs:  time.Now().UnixNano(),
		Features:     sampleFeatures,
		FatigueScore: pred.FatigueScore,
		DegradedMode: degraded,
	})
}