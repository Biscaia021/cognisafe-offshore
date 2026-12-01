#!/usr/bin/env bash
set -euo pipefail

COMPOSE_FILE="deploy/docker-compose.dev.yml"

echo "=== [CHAOS TEST 1/3] Subindo API de IA Clássica (aguardando healthcheck) ==="
docker compose -f "$COMPOSE_FILE" up -d --wait ai-inference-py

echo "=== [CHAOS TEST 2/3] Validando chamada nominal Go -> Python ==="
NOMINAL_OUT=$(docker compose -f "$COMPOSE_FILE" run --rm telemetry-broker-go)
echo "$NOMINAL_OUT"
if echo "$NOMINAL_OUT" | grep -q "Fallback ativado"; then
  echo "[FALHA] O broker entrou em fallback mesmo com a IA saudável."
  exit 1
fi

echo "=== [CHAOS TEST 3/3] Injetando falha abrupta (SIGKILL na IA) e validando Fallback ==="
docker compose -f "$COMPOSE_FILE" kill ai-inference-py
CHAOS_OUT=$(docker compose -f "$COMPOSE_FILE" run --rm --no-deps telemetry-broker-go)
echo "$CHAOS_OUT"

if echo "$CHAOS_OUT" | grep -q "Fallback ativado"; then
  echo "[SUCESSO] Resiliência comprovada: Go manteve operação degradada segura após queda da IA."
else
  echo "[FALHA] Fallback não foi acionado durante a indisponibilidade da IA."
  exit 1
fi

docker compose -f "$COMPOSE_FILE" down --remove-orphans