# CogniSafe Offshore

**Arquitetura Híbrida Clássico-Quântica, Resiliente e Endurecida (Air-Gapped) para Monitoramento de Fadiga Cognitiva em Operações Offshore de ROV.**

O **CogniSafe Offshore** é uma Prova de Conceito (PoC) em monorepo poliglota projetada para ambientes críticos de Tecnologia Operacional (OT) sem acesso à internet. O sistema separa rigidamente a inferência de baixa latência em tempo real (*Hot Path*) da análise variacional quântica assíncrona de fim de turno (*Cold Path*), garantindo operação degradada segura mesmo diante de falhas abruptas de serviço.

---

## Arquitetura do Sistema

A arquitetura divide-se em dois caminhos de execução isolados dentro de uma rede Docker interna (`internal: true`):

```text
[Sensores / Borda]                 [Hot Path - Tempo Real]                        [Cold Path - Batch Fim de Turno]
┌────────────────────┐      ┌──────────────────────────────────┐               ┌────────────────────────────────────┐
│ edge-capture-rust  │ ───► │       telemetry-broker-go        │               │        quantum-batch-qiskit        │
│  (Rust / scratch)  │      │ (Go / distroless + Circuit Brk)  │               │   (Python / Qiskit VQC + Baselines)│
│  Footprint: ~697KB │      │        Footprint: ~13.5MB        │               │      Perfil isolado: --profile     │
└────────────────────┘      └───────────────┬──────────────────┘               └──────────────────▲─────────────────┘
                                            │ HTTP / JSON (Contrato Protobuf)                     │
                                            ▼                                                     │ CSV (Volume :ro)
                            ┌──────────────────────────────────┐               ┌──────────────────┴─────────────────┐
                            │         ai-inference-py          │               │   tests/datasets/ (Dados de Turno) │
                            │  (Python / FastAPI / Strategy)   │               └────────────────────────────────────┘
                            └──────────────────────────────────┘



cognisafe-offshore/
├── .github/workflows/          # Pipelines de CI/CD (Contratos, Rust/Go, Python/Qiskit/Caos)
├── deploy/
│   ├── docker-compose.dev.yml  # Ambiente local endurecido (dev/testes)
│   └── docker-compose.edge.yml # Perfil de produção offshore (OT air-gapped, log rotation, pids_limit)
├── proto/
│   ├── buf.yaml                # Configuração de lint de contratos Protobuf
│   └── cognisafe/v1/           # Definição canônica dos contratos (.proto)
├── services/
│   ├── ai-inference-py/        # API FastAPI de inferência clássica + testes unitários
│   ├── edge-capture-rust/      # Binário estático Rust de captura na borda
│   ├── quantum-batch-qiskit/   # Núcleo quântico (QuantumFacade, ZZFeatureMap, Baselines)
│   └── telemetry-broker-go/    # Broker Go com Circuit Breaker e testes de race condition
├── tests/
│   ├── chaos/                  # Teste de caos (SIGKILL na IA -> validação de fallback Go)
│   ├── contract/               # Testes de compatibilidade de schema Go <-> Python
│   └── datasets/               # Gerador determinístico de dados sintéticos de turno de ROV
├── Makefile                    # Orquestração unificada de setup, testes, builds e caos
├── pyrightconfig.json          # Isolamento de ambientes Python no monorepo (Pylance/Pyright)
└── .gitignore                  # Exclusão de .venv, caches, binários compilados e artefatos locais







Como Executar Localmente
Pré-requisitos
Linux ou Windows com WSL2 (Ubuntu)

Docker e Docker Compose v2

Python 3.11+ (com ambiente virtual .venv na raiz) e Make

Comandos Principais (Makefile)
Instalar dependências Python e gerar dataset sintético:

Bash
python3 -m venv .venv
make setup-py
make generate-data
Executar toda a suíte de testes (IA Clássica, Invariantes Quânticas e Contratos):

Bash
make test-all
Compilar todas as imagens Docker endurecidas:

Bash
make build-dev
Executar o Teste de Caos (Resiliência do Circuit Breaker):
Sobe a API Python com healthcheck, valida a chamada nominal Go 
→
→ Python, injeta SIGKILL na API e comprova o acionamento do fallback seguro no Go:

Bash
make test-chaos
Validar o perfil de produção offshore e rodar o lote quântico isolado:

Bash
make validate-edge
make run-quantum-batch
Pipelines de CI/CD (GitHub Actions)
O repositório conta com três workflows automatizados disparados na branch main (e develop):

ci-contracts.yml: Lint de contratos Protobuf (buf lint) e testes de contrato de schema entre Go e Python.

ci-rust-go.yml: cargo fmt, cargo clippy, cargo test, build release em Rust; go vet, go test -race e build estático sem CGO em Go.

ci-python-quantum.yml: Geração de dataset determinístico, testes unitários do FastAPI e do QuantumFacade, validação dos arquivos Compose e execução completa do teste de caos em Docker.


Depois de salvar o arquivo `README.md`, suba-o para o repositório com:
```bash
git add README.md
git commit -m "docs: add comprehensive project README"
git push
