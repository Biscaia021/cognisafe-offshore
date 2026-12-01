package resilience

import (
	"errors"
	"testing"
	"time"
)

func TestCircuitBreakerAbreAposFalhasConsecutivas(t *testing.T) {
	cb := NewCircuitBreaker(2, 200*time.Millisecond)
	simulatedErr := errors.New("timeout na API Python")

	_ = cb.Execute(func() error { return simulatedErr })
	if cb.State() != StateClosed {
		t.Fatalf("esperava CLOSED na primeira falha, obteve %s", cb.State())
	}

	_ = cb.Execute(func() error { return simulatedErr })
	if cb.State() != StateOpen {
		t.Fatalf("esperava OPEN na segunda falha, obteve %s", cb.State())
	}

	if err := cb.Execute(func() error { return nil }); !errors.Is(err, ErrCircuitOpen) {
		t.Fatalf("esperava ErrCircuitOpen, obteve %v", err)
	}
}