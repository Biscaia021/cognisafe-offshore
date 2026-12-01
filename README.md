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
