<!-- source: DeepWiki mcp.deepwiki.com · repo allenai/vla-evaluation-harness · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [src/vla_eval/cli/main.py](src/vla_eval/cli/main.py)
- [src/vla_eval/cli/smoke.py](src/vla_eval/cli/smoke.py)
- [src/vla_eval/connection.py](src/vla_eval/connection.py)
- [src/vla_eval/model_servers/base.py](src/vla_eval/model_servers/base.py)
- [src/vla_eval/runners/live_runner.py](src/vla_eval/runners/live_runner.py)
- [src/vla_eval/runners/sync_runner.py](src/vla_eval/runners/sync_runner.py)
- [tests/test_connection.py](tests/test_connection.py)

</details>



The **vla-evaluation-harness** (`vla-eval`) is a unified evaluation framework designed to benchmark Vision-Language-Action (VLA) models across a diverse set of robot simulation environments [README.md:20-20](). It addresses the fragmentation in robotic AI research by providing a standardized abstraction layer that decouples model implementations from simulation dependencies [docs/architecture.md:37-40]().

By utilizing a decoupled client-server architecture, the harness allows researchers to integrate a model once and evaluate it across 18+ benchmarks—including LIBERO, CALVIN, and SimplerEnv—without managing conflicting library requirements or manual setup scripts [README.md:12-13](), [docs/architecture.md:37-40]().

For installation instructions, project layout, key CLI commands (`run`, `serve`, `export`, `test`), and the zero-setup container workflow, see [Getting Started](#1.1) [CONTRIBUTING.md:23-50](). For guiding principles, decoupling rationale, and the RFC-driven design process, see [Design Philosophy](#1.2).

Sources: [README.md:12-20](), [CONTRIBUTING.md:23-50](), [docs/architecture.md:37-40]()

---

## System Topology

The framework operates on a decoupled topology consisting of three primary layers: containerized simulation benchmarks, host-managed model servers, and the orchestration engine [docs/architecture.md:7-24](). These components communicate over a WebSocket protocol using `msgpack` for efficient binary serialization of multi-dimensional tensors and images [docs/architecture.md:28-28]().

### Component Interaction Topology
This diagram bridges the natural language system topology to code entities and modules within the codebase.

```mermaid
graph TD
    subgraph "Host Machine"
        A["Orchestrator (orchestrator.py)"] --> B["ModelServer (model_servers/base.py)"]
        A --> C["ResultCollector (results/collector.py)"]
    end

    subgraph "Docker Container"
        D["StepBenchmark (benchmarks/base.py)"] --> E["SyncEpisodeRunner (runners/sync_runner.py)"]
        E --> F["Connection (connection.py)"]
    end

    F -->|"WebSocket + msgpack"| B
    A -->|"Control Plane HTTP/SIGTERM"| D
```
Sources: [docs/architecture.md:7-24](), [src/vla_eval/model_servers/base.py:163-174](), [src/vla_eval/runners/sync_runner.py:25-38]()

Sources: [docs/architecture.md:7-24](), [src/vla_eval/model_servers/base.py:163-174](), [src/vla_eval/runners/sync_runner.py:25-38]()

---

## The Evaluation Pipeline

Evaluation is driven by a structured execution pipeline that maintains isolation between episodes and ensures reliable communication over network boundaries [docs/architecture.md:53-82]().

1.  **Orchestration**: The `Orchestrator` parses evaluation configurations via `EvalConfig`, provisions containerized runtime environments, and coordinates shard execution [docs/architecture.md:33-33]().
2.  **Benchmark Abstraction**: The `StepBenchmark` and `VectorStepBenchmark` interfaces supply uniform task initialization, observation retrieval, and stepping mechanics [docs/architecture.md:31-31]().
3.  **Episode Execution**: The `EpisodeRunner` implementations (`SyncEpisodeRunner`, `LiveEpisodeRunner`, `VectorEpisodeRunner`) manage loop pacing and action buffering [docs/architecture.md:32-32]().
4.  **Communication**: The `Connection` client library manages WebSocket streams, message serialization, and automatic reconnection with backoff [docs/architecture.md:30-30]().
5.  **Inference**: The `ModelServer` and `PredictModelServer` handle incoming observation frames and return predicted action arrays [docs/architecture.md:29-29]().

### Pipeline Execution Map
This diagram maps evaluation stages to framework code entities and protocol message structures.

```mermaid
graph LR
    subgraph "Configuration Space"
        A["EvalConfig (config.py)"]
    end

    subgraph "Execution Space"
        B["Orchestrator (orchestrator.py)"] --> C["SyncEpisodeRunner (runners/sync_runner.py)"]
        C --> D["Connection (connection.py)"]
    end

    subgraph "Inference Space"
        D -->|"MessageType.OBSERVATION"| E["PredictModelServer (model_servers/predict.py)"]
        E -->|"MessageType.ACTION"| D
    end

    A --> B
```
Sources: [docs/architecture.md:53-82](), [src/vla_eval/connection.py:115-132](), [src/vla_eval/cli/main.py:97-100]()

Sources: [docs/architecture.md:53-82](), [src/vla_eval/connection.py:115-132](), [src/vla_eval/cli/main.py:97-100]()

---

## Major Subsections

For detailed technical documentation across all subsystems, explore the following sections:

*   **[Core Architecture](#2)** — Internal pipeline mechanics, communication protocols (`Connection`, `MessageType`), episode runners, recording/SQLite storage, and data export.
*   **[Model Servers](#3)** — `ModelServer` ABC, serving stacks, batching logic (`PredictModelServer`), built-in model integrations (OpenVLA, π₀, GR00T, etc.), and the training-time Python API (`vla_eval.api`).
*   **[Benchmark Integrations](#4)** — Benchmark ABCs, built-in simulator adapters (LIBERO, CALVIN, SimplerEnv, BEHAVIOR-1K), and Docker container packaging.
*   **[CLI and Execution Orchestration](#5)** — Command-line interface (`run`, `serve`, `export`, `test`), container dispatch (Docker and Charliecloud), and performance sharding.
*   **[Reproductions and Validation](#6)** — Reproduction guides, statistical verification protocols, and per-model benchmark reports.
*   **[Extending the Harness](#7)** — Developer guidelines for adding new benchmarks or model servers using scaffolding and RFC conventions.
*   **[Testing and CI](#8)** — Pytest test suite coverage and GitHub Actions quality gates (`ci.yml`).
*   **[Leaderboard](#9)** — Static frontend architecture, data extraction pipeline, and result contribution schemas.
*   **[Glossary](#10)** — Definitions of domain-specific terminology (sharding, work queue, embodiment tag, supply/demand, etc.) with code references.

Sources: [README.md:12-34](), [docs/architecture.md:26-36]()

---

