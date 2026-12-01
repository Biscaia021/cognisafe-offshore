.PHONY: setup-py generate-data test-all test-chaos build-dev validate-edge run-quantum-batch

setup-py:
	.venv/bin/pip install -r services/ai-inference-py/requirements.txt -r services/quantum-batch-qiskit/requirements.txt

generate-data:
	.venv/bin/python tests/datasets/generate_prototype_data.py

test-all:
	PYTHONPATH=services/ai-inference-py .venv/bin/python -m pytest services/ai-inference-py/tests -v
	PYTHONPATH=services/quantum-batch-qiskit .venv/bin/python -m pytest services/quantum-batch-qiskit/tests -v
	.venv/bin/python -m pytest tests/contract -v

test-chaos:
	./tests/chaos/test_circuit_breaker_chaos.sh

build-dev:
	docker compose -f deploy/docker-compose.dev.yml build

validate-edge:
	docker compose -f deploy/docker-compose.edge.yml config -q && echo "EDGE COMPOSE OK"

run-quantum-batch:
	docker compose -f deploy/docker-compose.edge.yml --profile batch run --rm quantum-batch-qiskit