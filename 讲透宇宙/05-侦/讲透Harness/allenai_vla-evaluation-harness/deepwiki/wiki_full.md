# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [src/vla_eval/cli/main.py](src/vla_eval/cli/main.py)
- [src/vla_eval/cli/smoke.py](src/vla_eval/cli/smoke.py)

</details>



## Purpose and Scope
This page provides a comprehensive guide to setting up and running the `vla-evaluation-harness`. It covers dependency management via `uv`, the project directory layout, primary command-line interface (CLI) operations, configuration schema structures, development workflows defined in the `Makefile`, and the zero-setup Docker execution engine.

---

## Installation

The project uses `uv` for fast, reproducible dependency management and supports PEP 723 inline script dependencies for model servers.

### Prerequisites
- **Python 3.11+** [pyproject.toml:10-10]()
- **Docker**: Required for running benchmarks inside containerized environments [src/vla_eval/cli/main.py:170-172]()
- **NVIDIA Container Toolkit**: Required if GPU acceleration is needed inside Docker containers (e.g., for GPU-based simulation rendering) [src/vla_eval/docker_resources.py:22-35]()

### Setup via uv
To install the harness and its development dependencies:

```bash
git clone https://github.com/allenai/vla-evaluation-harness.git
cd vla-evaluation-harness
uv sync --python 3.11 --all-extras --dev
```
Sources: [README.md:53-57](), [CLAUDE.md:1]()

### Pip Install
For users who only need the CLI and core library:
```bash
pip install vla-eval
```
Sources: [README.md:48-48]()

---

## Project Layout

The codebase separates orchestration logic from specific model and benchmark implementations.

| Directory | Purpose | Key Entities |
|:---|:---|:---|
| `src/vla_eval/` | Core library source | `Orchestrator`, `Connection` [src/vla_eval/orchestrator.py:24-42]() |
| `src/vla_eval/cli/` | Command-line interface logic | `cmd_run`, `cmd_serve` [src/vla_eval/cli/main.py:97-100]() |
| `src/vla_eval/benchmarks/` | Benchmark adapter ABCs and implementations | `Benchmark`, `StepBenchmark` |
| `src/vla_eval/model_servers/` | Model server ABCs and utilities | `PredictModelServer`, `BatchPredictModelServer` |
| `src/vla_eval/runners/` | Episode execution logic | `SyncEpisodeRunner`, `VectorEpisodeRunner` |
| `configs/` | YAML configuration files | `EvalConfig`, `ServerConfig` [src/vla_eval/config.py:155-188]() |

Sources: [CLAUDE.md:1](), [pyproject.toml:33-34]()

---

## Key CLI Commands

The `vla-eval` command serves as the primary entry point for evaluation tasks.

### `vla-eval serve`
Starts a model server on the host machine. This process loads model weights and listens for WebSocket connections from benchmark clients [src/vla_eval/cli/main.py:440-458]().
```bash
vla-eval serve --config configs/model_servers/openvla.yaml
```
Sources: [README.md:67-67](), [src/vla_eval/cli/main.py:440-458]()

### `vla-eval run`
Executes an evaluation suite. By default, it detects whether it should run the benchmark inside a Docker container [src/vla_eval/cli/main.py:170-173]().
```bash
vla-eval run --config configs/libero_smoke_test.yaml
```
- **Sharding**: Use `--shard-id` and `--num-shards` to split tasks across multiple instances [src/vla_eval/cli/main.py:135-146]().
- **Overrides**: Use `--param` or `--benchmark-field` for dotlist configuration overrides [src/vla_eval/cli/main.py:58-82]().

### `vla-eval export` (and `merge`)
Combines multiple shard result files into a single unified JSON report or transforms raw evaluation databases.
```bash
vla-eval merge results/libero_spatial/shard_*.json --output results/libero_spatial_final.json
```
Sources: [src/vla_eval/cli/main.py:488-510]()

### `vla-eval test`
Runs smoke tests to validate configurations, model server connectivity, or benchmark environment integrity [src/vla_eval/cli/smoke.py:1-40]().
```bash
vla-eval test --all  # Validates configs, servers, and benchmarks
```
Sources: [CLAUDE.md:1](), [src/vla_eval/cli/smoke.py:1-40]()

---

## Configuration File Structure

The harness uses YAML configurations mapped to typed dataclasses in `vla_eval.config`.

### Evaluation Config (`EvalConfig`)
Defines the target benchmark and model server connection properties.
```yaml
benchmark:
  name: "libero"
  suite: "libero_spatial"
  max_steps: 600
server:
  host: "localhost"
  port: 8000
docker:
  image: "ghcr.io/allenai/vla-eval-libero:latest"
output_dir: "./results"
```
Sources: [src/vla_eval/config.py:155-188](), [src/vla_eval/cli/main.py:181-186]()

---

## Makefile Targets

Development tasks are automated via the project `Makefile`:

| Target | Command | Description |
|:---|:---|:---|
| `lint` | `uv run ruff check --fix && uv run ruff format` | Fixes formatting and lint issues |
| `format` | `uv run ruff format` | Formats code |
| `check` | `uv run ruff check && uv run ruff format --check && uv run ty check` | Runs full static analysis and type checking |
| `test` | `uv run --group leaderboard pytest` | Executes unit tests |
| `smoke` | `uv run vla-eval test --all` | Runs all smoke tests |
| `smoke-list`| `uv run vla-eval test --list` | Lists available smoke tests |

Sources: [Makefile:1-24]()

---

## Zero-Setup Container Workflow

The zero-setup workflow allows users to run complex benchmarks without manually managing environment dependencies by dispatching execution into pre-built Docker containers.

### System Topology and Data Flow

Evaluation Execution Flow:

```mermaid
sequenceDiagram
    participant CLI as "vla_eval.cli.main:cmd_run"
    participant Host as "HostMachine"
    participant Docker as "BenchmarkContainer"
    participant Server as "ModelServer"

    CLI->>Host: "CheckDockerDaemon"
    CLI->>Host: "EnsureImageExists"
    CLI->>Host: "SpawnDockerContainer"
    
    Note over Docker: "Orchestrator starts inside Container"
    
    Docker->>Server: "Connect via WebSocket (connection.py)"
    
    loop Every Episode
        Docker->>Docker: "Benchmark.start_episode()"
        loop Every Step
            Docker->>Server: "Send Observation (msgpack)"
            Server->>Docker: "Return Action"
            Docker->>Docker: "Benchmark.apply_action()"
        end
        Docker->>Docker: "Collect EpisodeResult"
    end
    
    Docker->>Host: "Write results to mounted volume"
    CLI->>Docker: "Cleanup/Stop Container"
```
Sources: [src/vla_eval/cli/main.py:64-95](), [src/vla_eval/cli/main.py:161-240](), [src/vla_eval/orchestrator.py:44-95]()

### Code Entity Association

CLI Commands to Code Entities:

```mermaid
graph TD
    subgraph HostContext ["Host Context"]
        CMD_RUN["vla_eval.cli.main:cmd_run"]
        CMD_SERVE["vla_eval.cli.main:cmd_serve"]
        DOCKER_PROC["subprocess: docker run"]
        MODEL_SRV["vla_eval.model_servers.base:ModelServer"]
    end

    subgraph ContainerContext ["Container Context (Benchmark Image)"]
        ORCH["vla_eval.orchestrator:Orchestrator"]
        BENCH["vla_eval.benchmarks.base:Benchmark"]
        RUNNER["vla_eval.runners.base:EpisodeRunner"]
        CONN["vla_eval.connection:Connection"]
    end

    CMD_RUN -->|recursive exec| DOCKER_PROC
    DOCKER_PROC --> ORCH
    ORCH --> BENCH
    ORCH --> RUNNER
    RUNNER --> CONN
    CONN -.->|WebSocket| MODEL_SRV
    CMD_SERVE --> MODEL_SRV
```
Sources: [src/vla_eval/cli/main.py:242-268](), [src/vla_eval/orchestrator.py:24-42](), [src/vla_eval/runners/sync_runner.py:15-30]()

### Key Implementation Details
1. **Recursive Execution**: When `vla-eval run` is called on the host, it detects it is running outside Docker [src/vla_eval/cli/main.py:170-173](), pulls the target image, and re-executes itself inside the container [src/vla_eval/cli/main.py:228-230]().
2. **Volume Mounting**: The host results directory is mounted to `/workspace/results` inside the container to persist JSON output artifacts [src/vla_eval/cli/main.py:210-215]().
3. **Signal Handling**: The CLI registers handlers to terminate Docker containers gracefully if the host process receives an interrupt [src/vla_eval/cli/main.py:44-56]().

Sources: [src/vla_eval/cli/main.py:44-240]()

---

# Page: Design Philosophy

# Design Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rfcs/0001-realtime-evaluation.md](docs/rfcs/0001-realtime-evaluation.md)
- [docs/rfcs/0003-model-server-hierarchy.md](docs/rfcs/0003-model-server-hierarchy.md)
- [docs/rfcs/0004-benchmark-and-episode-execution.md](docs/rfcs/0004-benchmark-and-episode-execution.md)
- [docs/rfcs/0005-model-server-isolation.md](docs/rfcs/0005-model-server-isolation.md)
- [docs/rfcs/0006-episode-sharding.md](docs/rfcs/0006-episode-sharding.md)
- [docs/rfcs/0007-batch-predict-model-server.md](docs/rfcs/0007-batch-predict-model-server.md)
- [docs/tuning-guide.md](docs/tuning-guide.md)

</details>



## Purpose and Scope
This page details the guiding principles, decoupling rationale, and architectural evolution of the `vla-evaluation-harness`. It explores how core tenets—freshness, zero-setup convenience, and strict layered abstraction—shape the codebase, and outlines the Request for Comments (RFC) process used to govern architectural changes in `docs/rfcs/` [docs/rfcs/0001-realtime-evaluation.md:1-12]().

---

## 1. Guiding Principles

The harness architecture is anchored by three primary principles designed to maximize research velocity and evaluation integrity.

### Freshness
The framework prioritizes real-time execution over traditional synchronous evaluations [docs/rfcs/0001-realtime-evaluation.md:10-15](). Traditional setups block simulation time while the model computes an action, masking latency defects [docs/rfcs/0001-realtime-evaluation.md:15-22](). The harness implements wall-clock pacing via `AsyncEpisodeRunner` [docs/rfcs/0001-realtime-evaluation.md:68-91]() and connection layers that allow the simulation to advance continuously [docs/rfcs/0001-realtime-evaluation.md:24-32]().

### Convenience
Zero-setup execution is achieved through targeted isolation strategies:
- **Docker Containers**: Encapsulate benchmark simulation dependencies and rendering backends [docs/rfcs/0004-benchmark-and-episode-execution.md:86-94]().
- **PEP 723 `uv` Scripts**: Model servers declare dependencies inline, enabling isolated execution via `uv run` without manual virtual environment provisioning [docs/rfcs/0005-model-server-isolation.md:10-38]().

### Layered Abstraction
Responsibilities are cleanly separated across five structural layers to isolate simulation mechanics from inference logic [docs/rfcs/0001-realtime-evaluation.md:33-48]():
1. `Orchestrator`: Controls shard execution and container lifecycles [docs/rfcs/0004-benchmark-and-episode-execution.md:124-135]().
2. `Benchmark`: Defines environment observation/action contracts [docs/rfcs/0004-benchmark-and-episode-execution.md:16-39]().
3. `EpisodeRunner`: Implements execution pacing (`SyncEpisodeRunner`, `AsyncEpisodeRunner`) [docs/rfcs/0004-benchmark-and-episode-execution.md:41-81]().
4. `Connection`: Manages WebSocket communication and message framing [docs/rfcs/0001-realtime-evaluation.md:49-64]().
5. `ModelServer`: Hosts VLA policies via `PredictModelServer` or `BatchPredictModelServer` [docs/rfcs/0003-model-server-hierarchy.md:17-24]().

**Sources:** [docs/rfcs/0001-realtime-evaluation.md:10-91](), [docs/rfcs/0004-benchmark-and-episode-execution.md:16-94](), [docs/rfcs/0005-model-server-isolation.md:10-38](), [docs/rfcs/0003-model-server-hierarchy.md:17-24]()

---

## 2. Decoupling Rationale

VLA evaluations suffer from dependency conflicts between heavy simulation frameworks (`robosuite`, `MuJoCo`, `SAPIEN`) and deep learning model weights (`transformers`, `diffusers`, `jax`) [docs/rfcs/0005-model-server-isolation.md:14-29](). The harness resolves this via an asymmetric decoupling strategy [docs/rfcs/0005-model-server-isolation.md:71-79]().

### Docker for Benchmarks
Benchmarks execute inside isolated Docker containers (`vla-eval/{benchmark_name}:{version}`) [docs/rfcs/0004-benchmark-and-episode-execution.md:86-94](). This encapsulates complex C bindings, OpenGL contexts, and physics engines while exposing a standardized control plane on port `8080` [docs/rfcs/0004-benchmark-and-episode-execution.md:86-94]().

### uv Scripts for Models
Model servers run directly on the host using Python PEP 723 inline script metadata (`# /// script ... # ///`) [docs/rfcs/0005-model-server-isolation.md:40-51](). This permits direct GPU driver access via PyTorch or JAX while `uv` provisions isolated package caches on-demand [docs/rfcs/0005-model-server-isolation.md:24-38]().

### System Component Interaction
The following diagram maps high-level evaluation concepts to underlying code entities within the decoupled host/container topology.

**Diagram: Decoupled Architecture Entity Mapping**
```mermaid
graph TD
    subgraph "HostMachine"
        Orchestrator["Orchestrator (src/vla_eval/orchestrator.py)"]
        ModelServer["PredictModelServer (src/vla_eval/model_servers/predict.py)"]
        Script["uvScript (configs/model_servers/)"]
    end

    subgraph "DockerContainer"
        Benchmark["Benchmark (src/vla_eval/benchmarks/base.py)"]
        Connection["Connection (src/vla_eval/connection.py)"]
        Runner["AsyncEpisodeRunner (src/vla_eval/runners/async.py)"]
    end

    Orchestrator -- "docker_run" --> Benchmark
    Script -- "executes" --> ModelServer
    Runner -- "run_episode" --> Benchmark
    Runner -- "send_observation" --> Connection
    Connection -- "WebSocketMsgpack" --> ModelServer
```
**Sources:** [docs/rfcs/0004-benchmark-and-episode-execution.md:86-111](), [docs/rfcs/0005-model-server-isolation.md:40-69](), [docs/rfcs/0003-model-server-hierarchy.md:44-56]()

---

## 3. RFC-Driven Design Process

Significant architectural features originate as Request for Comments (RFC) proposals stored in `docs/rfcs/`. This guarantees that changes to execution loops, communication protocols, or server hierarchies maintain backwards compatibility and clear specifications [docs/rfcs/0001-realtime-evaluation.md:1-12]().

| RFC ID | Title | Key Implementation Classes / Modules |
| :--- | :--- | :--- |
| **RFC-0001** | Real-time Evaluation | `AsyncEpisodeRunner`, `ActionBuffer` [docs/rfcs/0001-realtime-evaluation.md:65-91]() |
| **RFC-0003** | Model Server Hierarchy | `ModelServer`, `PredictModelServer`, `BatchPredictModelServer` [docs/rfcs/0003-model-server-hierarchy.md:17-24]() |
| **RFC-0004** | Benchmark & Episode Execution | `Benchmark`, `SyncEpisodeRunner`, `StepResult` [docs/rfcs/0004-benchmark-and-episode-execution.md:16-70]() |
| **RFC-0005** | Model Server Isolation | PEP 723 metadata, `vla-eval serve` [docs/rfcs/0005-model-server-isolation.md:40-69]() |
| **RFC-0006** | Episode Sharding | `orchestrator.py`, round-robin task assignment [docs/rfcs/0006-episode-sharding.md:47-56]() |
| **RFC-0007** | Batch Predict Model Server | `_BatchQueue`, `_dispatch_loop` [docs/rfcs/0007-batch-predict-model-server.md:23-63]() |

### Specification to Code Entity Mapping
The following diagram connects abstract design principles from RFC specifications to concrete modules and classes inside `src/vla_eval/`.

**Diagram: Specification to Code Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        P1["RealTimePacing"]
        P2["ActionChunking"]
        P3["EpisodeSharding"]
    end

    subgraph "CodeEntitySpace"
        C1["AsyncEpisodeRunner (src/vla_eval/runners/async.py)"]
        C2["ActionChunkBuffer (src/vla_eval/model_servers/chunking.py)"]
        C3["Orchestrator (src/vla_eval/orchestrator.py)"]
    end

    P1 --> C1
    P2 --> C2
    P3 --> C3
```
**Sources:** [docs/rfcs/0001-realtime-evaluation.md:65-91](), [docs/rfcs/0003-model-server-hierarchy.md:44-60](), [docs/rfcs/0006-episode-sharding.md:47-56]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/architecture.md](docs/architecture.md)
- [src/vla_eval/benchmarks/base.py](src/vla_eval/benchmarks/base.py)
- [src/vla_eval/connection.py](src/vla_eval/connection.py)
- [src/vla_eval/model_servers/base.py](src/vla_eval/model_servers/base.py)
- [src/vla_eval/orchestrator.py](src/vla_eval/orchestrator.py)
- [src/vla_eval/recording.py](src/vla_eval/recording.py)
- [src/vla_eval/results/collector.py](src/vla_eval/results/collector.py)
- [src/vla_eval/results/export.py](src/vla_eval/results/export.py)
- [src/vla_eval/runners/base.py](src/vla_eval/runners/base.py)
- [src/vla_eval/runners/live_runner.py](src/vla_eval/runners/live_runner.py)
- [src/vla_eval/runners/sync_runner.py](src/vla_eval/runners/sync_runner.py)
- [tests/test_connection.py](tests/test_connection.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_recording_sqlite.py](tests/test_recording_sqlite.py)
- [tests/test_vector.py](tests/test_vector.py)

</details>



The `vla-evaluation-harness` decouples robotic simulation and real-world environments from the Vision-Language-Action (VLA) models being evaluated. The evaluation pipeline coordinates execution across five primary subsystems: the Orchestrator, Benchmark, EpisodeRunner, Connection client, and ModelServer, supported by a robust SQLite recording and result collection store.

Sources: [src/vla_eval/orchestrator.py:1-164](), [src/vla_eval/connection.py:26-60]()

## Pipeline Overview

The execution flow follows a linear dependency chain managed by `vla_eval.orchestrator.Orchestrator` [src/vla_eval/orchestrator.py:141-164](). The architecture ensures that any model integration can be evaluated against any benchmark adapter without dependency collisions.

### Component Roles

| Component | Responsibility | Primary Code Entity |
| :--- | :--- | :--- |
| **Orchestrator** | Parses configurations, manages sharding, handles error isolation, and drives execution. | `vla_eval.orchestrator.Orchestrator` [src/vla_eval/orchestrator.py:141-164]() |
| **Benchmark** | Encapsulates environment tasks, resets, action/observation specs, and metrics. | `vla_eval.benchmarks.base.Benchmark` [src/vla_eval/benchmarks.base.py:54-159]() |
| **EpisodeRunner** | Defines the execution strategy (e.g., synchronous lock-step vs. real-time wall-clock pacing). | `vla_eval.runners.base.EpisodeRunner` [src/vla_eval/runners.base.py:132-154]() |
| **Connection** | Manages WebSocket transport, msgpack wire protocol, sequencing, and reconnections. | `vla_eval.connection.Connection` [src/vla_eval/connection.py:26-60]() |
| **ModelServer** | Receives observation rows, drives model inference threads, and returns actions. | `vla_eval.model_servers.base.ModelServer` [src/vla_eval/model_servers.base.py:163-175]() |

### System Topology

The following diagram maps high-level architectural concepts to their underlying Python code entities.

**Architecture: Natural Language to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Orchestration Layer (Host)"
        CLI["vla-eval CLI"] -- "resolves" --> EvalConfig["vla_eval.config.EvalConfig"]
        EvalConfig -- "instantiates" --> ORCH["vla_eval.orchestrator.Orchestrator"]
    end

    subgraph "Benchmark Environment"
        ORCH -- "drives" --> RUNNER["vla_eval.runners.sync_runner.SyncEpisodeRunner"]
        RUNNER -- "steps" --> B_BASE["vla_eval.benchmarks.base.Benchmark"]
        RUNNER -- "transmits via" --> CONN["vla_eval.connection.Connection"]
    end

    subgraph "Model Inference (Host / GPU)"
        MS["vla_eval.model_servers.base.ModelServer"] -- "processes" --> PRED["on_observation()"]
    end

    CONN -- "WebSocket (msgpack)" --> MS
    
    style CLI stroke-dasharray: 5 5
    style MS stroke-dasharray: 5 5
```
Sources: [src/vla_eval/orchestrator.py:141-180](), [src/vla_eval/connection.py:26-60](), [src/vla_eval/model_servers/base.py:163-175]()

---

## 2.1. Orchestrator and Configuration

The `Orchestrator` coordinates the evaluation lifecycle by resolving task work items, distributing work across shards using a deterministic shuffle, and managing error isolation. Typed dataclasses in `vla_eval.config` validate experiment properties up front, while evaluated pathways handle shard distribution and robust error recovery (`UnhealthyShardError`, `EnvUnusableError`).

For details, see [Orchestrator and Configuration](#2.1).

Sources: [src/vla_eval/orchestrator.py:53-180]()

## 2.2. Communication Protocol

The communication layer uses a WebSocket transport coupled with msgpack serialization. The protocol defines structured message types (`MessageType`), handles the initial `HELLO` handshake, and manages observation-to-action streams (`OBSERVATION`, `VECTOR_STEP`) using optimized NumPy and image codecs. The `Connection` client manages sequencing, exponential backoff retries, and network drops.

For details, see [Communication Protocol](#2.2).

Sources: [src/vla_eval/connection.py:26-104]()

## 2.3. Episode Runners

Episode runners decouple the evaluation logic from the environment interaction model. Implementations include `SyncEpisodeRunner` for strict request-response pacing, `LiveEpisodeRunner` for real-time wall-clock pacing backed by an `ActionBuffer` and a `Clock`, and `VectorEpisodeRunner` for batched multi-environment stepping.

For details, see [Episode Runners](#2.3).

Sources: [src/vla_eval/runners/sync_runner.py:25-38](), [src/vla_eval/runners/live_runner.py:41-50]()

## 2.4. Recording, Results and Export

Evaluation results and telemetry are persisted via a SQLite-backed `RecordingStore`. Multi-writer updates use `json_patch` semantics to union step rows across processes without locking contention. The `ResultCollector` aggregates metrics hierarchically, enabling export to structured JSON and JSONL reports.

For details, see [Recording, Results and Export](#2.4).

Sources: [src/vla_eval/recording.py:36-181](), [src/vla_eval/results/collector.py:116-181]()

## 2.5. Specs, Types and Utilities

Interface definitions rely on `DimSpec` and validation utilities like `check_specs` to ensure shape and type compliance between benchmarks and models. Shared types (`Observation`, `Action`, `Task`, `StepResult`) standardize data flow, while utility modules handle render backend configuration and stall detection via the watchdog.

For details, see [Specs, Types and Utilities](#2.5).

Sources: [src/vla_eval/benchmarks/base.py:39-48](), [src/vla_eval/specs.py:1-40]()

---

## Interaction Sequence

The sequence diagram below illustrates the call flow between components during a synchronous evaluation episode.

**Sequence: Synchronous Episode Execution Flow**

```mermaid
sequenceDiagram
    participant O as "vla_eval.orchestrator.Orchestrator"
    participant R as "vla_eval.runners.sync_runner.SyncEpisodeRunner"
    participant B as "vla_eval.benchmarks.base.Benchmark"
    participant C as "vla_eval.connection.Connection"
    participant S as "vla_eval.model_servers.base.ModelServer"

    O->>R: run_episode(benchmark, task, conn)
    R->>B: start_episode(task)
    R->>C: start_episode(metadata)
    C->>S: MessageType.EPISODE_START
    
    loop step_loop
        R->>B: get_observation()
        B-->>R: obs_dict
        R->>C: act(obs_dict)
        C->>S: MessageType.OBSERVATION
        S-->>C: MessageType.ACTION
        C-->>R: action
        R->>B: apply_action(action)
    end

    R->>B: get_result()
    B-->>R: EpisodeResult
    R->>C: end_episode(result)
    C->>S: MessageType.EPISODE_END
    R-->>O: result
```
Sources: [src/vla_eval/orchestrator.py:141-180](), [src/vla_eval/runners/sync_runner.py:40-79](), [src/vla_eval/connection.py:115-167]()

---

# Page: Orchestrator and Configuration

# Orchestrator and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/runtimes.md](docs/runtimes.md)
- [src/vla_eval/benchmarks/base.py](src/vla_eval/benchmarks/base.py)
- [src/vla_eval/cli/_charliecloud.py](src/vla_eval/cli/_charliecloud.py)
- [src/vla_eval/cli/_docker.py](src/vla_eval/cli/_docker.py)
- [src/vla_eval/cli/config_loader.py](src/vla_eval/cli/config_loader.py)
- [src/vla_eval/config.py](src/vla_eval/config.py)
- [src/vla_eval/dirs.py](src/vla_eval/dirs.py)
- [src/vla_eval/orchestrator.py](src/vla_eval/orchestrator.py)
- [src/vla_eval/recording.py](src/vla_eval/recording.py)
- [src/vla_eval/results/collector.py](src/vla_eval/results/collector.py)
- [src/vla_eval/results/export.py](src/vla_eval/results/export.py)
- [src/vla_eval/runners/base.py](src/vla_eval/runners/base.py)
- [tests/test_charliecloud.py](tests/test_charliecloud.py)
- [tests/test_config_validation.py](tests/test_config_validation.py)
- [tests/test_dirs.py](tests/test_dirs.py)
- [tests/test_docker_resources.py](tests/test_docker_resources.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_recording_sqlite.py](tests/test_recording_sqlite.py)
- [tests/test_vector.py](tests/test_vector.py)

</details>



## Purpose and Scope
This page covers the core orchestration and configuration engine of the `vla-evaluation-harness`, focusing on `src/vla_eval/orchestrator.py`, `src/vla_eval/config.py`, `src/vla_eval/recording.py`, and `src/vla_eval/dirs.py` [src/vla_eval/orchestrator.py:1-181](), [src/vla_eval/config.py:1-177](), [src/vla_eval/recording.py:1-181](), [src/vla_eval/dirs.py:1-50](). It details episode iteration, sharding work-queue distribution, error isolation primitives (`UnhealthyShardError`, `EnvUnusableError`), typed dataclasses, and path resolution.

Sources: [src/vla_eval/orchestrator.py:1-181](), [src/vla_eval/config.py:1-177](), [src/vla_eval/recording.py:1-181](), [src/vla_eval/dirs.py:1-50]()

## Orchestrator and Episode Iteration (`orchestrator.py`)
The `Orchestrator` class coordinates evaluation runs by resolving benchmark classes via `resolve_import_string`, constructing instances with parameters from configuration, and iterating over tasks and episodes [src/vla_eval/orchestrator.py:141-181]().

During initialization, `Orchestrator` sets up the `ServerConfig`, configures image formats using `set_image_format`, and normalizes render modes [src/vla_eval/orchestrator.py:176-178](). It leverages `_Entry` dataclass structures to hold the execution state for each benchmark entry [src/vla_eval/orchestrator.py:57-71]().

**Orchestrator Execution and Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LoadEvaluationConfiguration"] --> B["ResolveBenchmarkClass"]
        B --> C["InstantiateBenchmarkAndRunners"]
        C --> D["IterateTasksAndEpisodes"]
    end

    subgraph "CodeEntitySpace"
        E["Orchestrator.__init__"] --> F["resolve_import_string"]
        F --> G["_Entry"]
        G --> H["SyncEpisodeRunner / LiveEpisodeRunner / VectorEpisodeRunner"]
        H --> I["ResultCollector"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    H --> I
```
Sources: [src/vla_eval/orchestrator.py:57-71](), [src/vla_eval/orchestrator.py:141-181]()

## Sharding and Work-Queue Distribution
To parallelize evaluations across multiple GPUs or machines, the orchestrator divides work items via `_shard_work_items` [src/vla_eval/orchestrator.py:87-97](). 

The sharding algorithm performs a fixed-seed shuffle (`_SHARD_SHUFFLE_SEED = 42`) to prevent clustering identical episode indices on the same shard, then extracts a round-robin slice based on `shard_id` and `num_shards`, finally sorting by task index to minimize expensive environment rebuilds [src/vla_eval/orchestrator.py:87-97](). For task-exclusive benchmarks (`task_exclusive=True`), tasks are distributed round-robin whole-task without shuffling [src/vla_eval/orchestrator.py:87-90]().

Sources: [src/vla_eval/orchestrator.py:84-97]()

## Error Isolation (`UnhealthyShardError`, `EnvUnusableError`)
The orchestrator implements strict error isolation to handle simulation instabilities and server failures without crashing the entire run [src/vla_eval/orchestrator.py:141-164]().

*   **`UnhealthyShardError`**: Raised when a shard accumulates repeated errors (`UNHEALTHY_AFTER = 3` consecutive failures from the first episode onward without intermediate successes), signaling that the shard environment or model endpoint has degraded [src/vla_eval/orchestrator.py:50-54]().
*   **`EnvUnusableError`**: Raised when a benchmark environment can run no further episodes in the process (e.g., unrecoverable simulator corruption), causing the orchestrator to return partial results or re-queue items [src/vla_eval/runners/base.py:31-35]().
*   **Connection Errors**: A `ConnectionError` aborts the benchmark returning partial results, whereas transient `ConnectionClosed` or `TimeoutError` exceptions mark the individual episode failed, trigger a reconnection, and continue [src/vla_eval/orchestrator.py:157-162]().

Sources: [src/vla_eval/orchestrator.py:50-54](), [src/vla_eval/orchestrator.py:157-164](), [src/vla_eval/runners/base.py:31-35]()

## Typed Configuration Dataclasses (`config.py`)
Configuration parsing transforms raw dictionaries into typed Python dataclasses [src/vla_eval/config.py:1-7]().

*   **`ServerConfig`**: Manages model server connection attributes including `url`, `timeout`, and `image_format` (`png`, `raw`, or `jpeg`) [src/vla_eval/config.py:52-65]().
*   **`DockerConfig`**: Specifies container execution parameters such as `image`, `volumes`, `env`, `cpus`, `gpus`, `user`, `runtime`, `shm_size`, and nested `BuildConfig` or `CharliecloudConfig` instances [src/vla_eval/config.py:133-166]().
*   **`BuildConfig`**: Defines docker build contexts and dockerfile paths, generating default images via `BuildConfig.default_image` [src/vla_eval/config.py:81-97]().

**Configuration and Dataclass Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        YAML["YAMLConfigurationFile"] --> Loader["ConfigLoader"]
    end

    subgraph "CodeEntitySpace"
        Loader --> DC["EvalConfig"]
        DC --> SC["ServerConfig"]
        DC --> DKC["DockerConfig"]
        DKC --> BC["BuildConfig"]
        DKC --> CC["CharliecloudConfig"]
    end
```
Sources: [src/vla_eval/config.py:52-166]()

## Path Management (`dirs.py`)
The `dirs.py` module manages system-wide path resolution for logs, caches, and storage directories (`dirs.home()`) [src/vla_eval/cli/_charliecloud.py:43-45](). It ensures isolated root directories for Charliecloud image storages, SQLite recording databases (`db_path_for_eval`), and export outputs [src/vla_eval/recording.py:123-125]().

Sources: [src/vla_eval/recording.py:123-125](), [src/vla_eval/cli/_charliecloud.py:43-45]()

---

# Page: Communication Protocol

# Communication Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/architecture.md](docs/architecture.md)
- [src/vla_eval/connection.py](src/vla_eval/connection.py)
- [src/vla_eval/model_servers/base.py](src/vla_eval/model_servers/base.py)
- [src/vla_eval/protocol/messages.py](src/vla_eval/protocol/messages.py)
- [src/vla_eval/runners/live_runner.py](src/vla_eval/runners/live_runner.py)
- [src/vla_eval/runners/sync_runner.py](src/vla_eval/runners/sync_runner.py)
- [tests/test_backpressure.py](tests/test_backpressure.py)
- [tests/test_connection.py](tests/test_connection.py)

</details>



The communication protocol in `vla-evaluation-harness` is a high-performance, asynchronous wire protocol designed to decouple simulation environments (benchmarks running in containerized runtimes) from model inference servers [docs/architecture.md:37-47](). By utilizing **WebSocket** for bidirectional communication and **msgpack** for efficient binary serialization [docs/architecture.md:100-111](), it isolates heavy simulation dependencies (such as MuJoCo or SAPIEN) from model dependencies (such as PyTorch or JAX).

---

## Wire Protocol and Serialization

Every message exchanged between a benchmark client and a model server is a binary msgpack frame containing a standardized envelope. Serialization and deserialization are handled by `pack_message` and `unpack_message` [src/vla_eval/protocol/messages.py:53-93]().

### Message Envelope and Schema

As defined in `src/vla_eval/protocol/messages.py:45-51]`, every `Message` instance encapsulates four fields:

| Field | Type | Description |
| :--- | :--- | :--- |
| `type` | `MessageType` | The category of message (enum string value). |
| `payload` | `dict[str, Any]` | Benchmark or server-specific payload data. |
| `seq` | `int` | Monotonically increasing sequence number managed by the sender. |
| `timestamp` | `float` | Wall-clock Unix epoch timestamp (`time.time()`). |

Sources: [src/vla_eval/protocol/messages.py:45-51]()

### MessageType Enum

The `MessageType` enum (`[src/vla_eval/protocol/messages.py:15-33]()`) governs all control and data flows across the wire:

*   `HELLO`: Initial handshake establishing protocol version and client capabilities [src/vla_eval/protocol/messages.py:16]().
*   `OBSERVATION`: Observation data sent from benchmark to model server [src/vla_eval/protocol/messages.py:17]().
*   `ACTION`: Action predictions sent from model server back to client [src/vla_eval/protocol/messages.py:18]().
*   `EPISODE_START` / `EPISODE_END`: Lifecycle markers for episode boundaries [src/vla_eval/protocol/messages.py:19-20]().
*   `EPISODE_READY`: Acknowledgment from server that initialization completed and the model is ready for steady-state inference [src/vla_eval/protocol/messages.py:21-22]().
*   `ERROR`: Exception propagation across the wire [src/vla_eval/protocol/messages.py:23]().
*   `VECTOR_STEP` / `VECTOR_RESULT`: Batched multi-environment step operations for vector benchmarks [src/vla_eval/protocol/messages.py:24-27]().
*   `PUBLISH` / `EPISODE_ERROR`: Live streaming updates and server-initiated episode failures [src/vla_eval/protocol/messages.py:28-32]().

Sources: [src/vla_eval/protocol/messages.py:15-33]()

### NumPy and Image Codecs

To transmit high-dimensional sensory data without incurring heavy serialization overhead, NumPy arrays are serialized inline via custom msgpack extensions (`encode_ndarray` and `decode_ndarray`) [src/vla_eval/protocol/messages.py:12]().

*   **Serialized Dictionary Structure**:
    ```python
    {"__ndarray__": True, "data": bytes, "dtype": str, "shape": tuple}
    ```
*   **Security Restrictions**: During deserialization, `Void`, `Object`, and `Complex` dtypes are explicitly rejected to prevent arbitrary code execution vulnerabilities [docs/architecture.md:120-121]().

Sources: [src/vla_eval/protocol/messages.py:10-12](), [docs/architecture.md:113-121]()

---

## Handshake and Lifecycle Protocol

The session lifecycle begins with a transport handshake followed by per-episode negotiation.

```
Client (Connection)                                      Server (ModelServer)
    │                                                              │
    │── ws:// connection established ─────────────────────────────►│
    │                                                              │
    │── MessageType.HELLO (harness_version, protocol_version) ────►│
    │◄─ MessageType.HELLO (server info & metadata) ────────────────│
    │                                                              │
    │── MessageType.EPISODE_START (task info, recorder info) ─────►│
    │◄─ MessageType.EPISODE_READY (on_episode_start completed) ────│
    │                                                              │
    │  [Evaluation Step / Vector Step Loop]                        │
    │                                                              │
    │── MessageType.EPISODE_END (metrics summary) ────────────────►│
```
Sources: [src/vla_eval/connection.py:89-104](), [src/vla_eval/protocol/messages.py:15-33]()

1.  **HELLO Handshake**: Upon opening the WebSocket connection, `Connection._hello_handshake()` sends a `HELLO` message containing harness version, protocol version, and client capabilities (`CAPABILITIES = {"episode_ready": True, "publish": True, "episode_error": True}`) [src/vla_eval/connection.py:19,95-104](). The server replies with its own `HELLO` message containing server metadata.
2.  **Episode Initialization**: `Connection.start_episode()` transmits `EPISODE_START` with task specifications [src/vla_eval/connection.py:122-137](). If both peers support `episode_ready`, the client awaits `EPISODE_READY` before starting the runner clock or transmitting observations [src/vla_eval/connection.py:171-182]().
3.  **Teardown**: `Connection.end_episode()` sends `EPISODE_END` with final metrics upon task completion [src/vla_eval/connection.py:184-188]().

Sources: [src/vla_eval/connection.py:19-104](), [src/vla_eval/connection.py:122-188]()

---

## Client Connection Management

The `Connection` client (`[src/vla_eval/connection.py:26-365]()`) manages the WebSocket connection, automatic retries, sequence tracking, and backpressure.

### Sequencing and Retries

*   **Sequence Numbers (`seq`)**: Every outgoing message receives an auto-incremented sequence number via `_next_seq()` [src/vla_eval/connection.py:74,116-126](). Mid-episode sends do not attempt to reconnect if dropped (raising `websockets.exceptions.ConnectionClosed`), whereas `EPISODE_START` can trigger reconnects if needed [src/vla_eval/connection.py:116-124]().
*   **Exponential Backoff**: `Connection._connect_with_backoff()` retries failed connections up to `max_retries` (default 5) with a backoff factor of `backoff_base ** attempt` (e.g., 2s, 4s, 8s, 16s, 32s) [src/vla_eval/connection.py:66-72, 157-166]().

Sources: [src/vla_eval/connection.py:26-166]()

### Architectural Entity Mapping

The following diagram bridges the high-level communication architecture to the concrete code entities responsible for packing, transmitting, and processing messages.

Title: "Communication Protocol Entity Mapping"
```mermaid
graph TD
    subgraph "Benchmark Container"
        A["SyncEpisodeRunner.run_episode()"] -->|calls act()| B["Connection.act()"]
        B -->|calls send()| C["pack_message()"]
        C -->|serializes via msgpack| D["websockets.WebSocketClientProtocol"]
    end

    subgraph "Model Server Host"
        D -->|WebSocket Binary Frame| E["vla_eval.model_servers.serve"]
        E -->|calls unpack_message()| F["unpack_message()"]
        F -->|dispatches rows| G["ModelServer.on_observation()"]
        G -->|subclass implementation| H["PredictModelServer.predict()"]
    end

    style A stroke-width:2px
    style B stroke-width:2px
    style E stroke-width:2px
    style H stroke-width:2px
```
Sources: [src/vla_eval/connection.py:26-365](), [src/vla_eval/protocol/messages.py:53-93](), [src/vla_eval/model_servers/base.py:163-175]()

---

## Live Streaming, Callbacks, and Backpressure

For real-time streaming modes (`LiveEpisodeRunner`), the client uses `Connection.listening()` to spawn an asynchronous listener task that handles asynchronous model pushes (`PUBLISH`) and error notifications (`EPISODE_ERROR`) [src/vla_eval/connection.py:190-250]().

*   **Action Buffering**: `ActionBuffer` tracks incoming actions with latest-wins semantics, providing stale-tick hold actions when inference lags behind the target control frequency (`hz`) [src/vla_eval/runners/live_runner.py:41-88]().
*   **Backpressure Monitoring**: The server tracking layer monitors in-flight request counts across concurrent episodes. If inference threads saturate and request queues back up, warnings are logged to alert operators of supply/demand imbalances [tests/test_backpressure.py:45-77]().

Sources: [src/vla_eval/connection.py:190-250](), [src/vla_eval/runners/live_runner.py:41-160](), [tests/test_backpressure.py:45-77]()

---

# Page: Episode Runners

# Episode Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [configs/benchmarks/kinetix/realtime.yaml](configs/benchmarks/kinetix/realtime.yaml)
- [configs/benchmarks/realtime/README.md](configs/benchmarks/realtime/README.md)
- [configs/benchmarks/realtime/eval.yaml](configs/benchmarks/realtime/eval.yaml)
- [docs/architecture.md](docs/architecture.md)
- [skills/add-benchmark/SKILL.md](skills/add-benchmark/SKILL.md)
- [skills/add-model-server/SKILL.md](skills/add-model-server/SKILL.md)
- [src/vla_eval/benchmarks/kinetix/benchmark.py](src/vla_eval/benchmarks/kinetix/benchmark.py)
- [src/vla_eval/connection.py](src/vla_eval/connection.py)
- [src/vla_eval/model_servers/base.py](src/vla_eval/model_servers/base.py)
- [src/vla_eval/runners/__init__.py](src/vla_eval/runners/__init__.py)
- [src/vla_eval/runners/action_buffer.py](src/vla_eval/runners/action_buffer.py)
- [src/vla_eval/runners/live_runner.py](src/vla_eval/runners/live_runner.py)
- [src/vla_eval/runners/sync_runner.py](src/vla_eval/runners/sync_runner.py)
- [src/vla_eval/runners/vector_runner.py](src/vla_eval/runners/vector_runner.py)
- [tests/test_connection.py](tests/test_connection.py)
- [tests/test_runner.py](tests/test_runner.py)

</details>



Episode Runners define the execution strategy for an evaluation episode. They act as the glue between a `Benchmark` (the environment logic) and a `Connection` (the communication layer to the model server). By separating what the environment does from how the episode is stepped, the harness supports traditional lock-step simulation, real-time wall-clock evaluation, and batched vectorized environments without modifying benchmark implementations.

---

### The EpisodeRunner Hierarchy and ABC

All runners implement the `EpisodeRunner` abstract base class, providing a unified asynchronous entry point `run_episode()` for executing a task across different execution modalities.

| Class | Mode | Pacing | Use Case |
| :--- | :--- | :--- | :--- |
| `SyncEpisodeRunner` | `sync` | Lock-step (wait for model) | Standard simulation benchmarks (LIBERO, CALVIN). |
| `LiveEpisodeRunner` | `realtime` | Wall-clock (fixed Hz) | Sim-to-live testing, high-frequency control. |
| `VectorEpisodeRunner` | `vector` | Batched vector step | Batched parallel simulators (`VectorStepBenchmark`). |

#### Code Entity Map: Runner Orchestration
The following diagram illustrates how the runner interacts with config parameters, the benchmark, and connection objects during an episode lifecycle.

```mermaid
graph TD
    subgraph "Orchestration Space"
        ORC["Orchestrator"] -- "Invokes" --> RUNNER["EpisodeRunner ABC"]
        RUNNER -- "Calls" --> BNC["Benchmark.start_episode()"]
    end

    subgraph "Execution Loop"
        RUNNER -- "Sends / Receives" --> CONN["Connection"]
        CONN -- "msgpack over WebSocket" --> SRV["ModelServer"]
        RUNNER -- "Applies action" --> STEP["Benchmark.apply_action()"]
    end

    style RUNNER stroke-width:4px
```
Sources: [docs/architecture.md:54-70](), [src/vla_eval/runners/sync_runner.py:40-79](), [src/vla_eval/runners/live_runner.py:56-160]()

---

### SyncEpisodeRunner

The `SyncEpisodeRunner` implements a blocking observation-action loop (`[src/vla_eval/runners/sync_runner.py:25-79]()`). The environment's time is strictly coupled to the model's inference speed; the runner waits for the `Connection` to return an action via `conn.act(obs_dict)` before calling `benchmark.apply_action(action)`.

#### Episode Flow
1. **Setup**: Calls `benchmark.start_episode(task, recorder=recorder)` and `benchmark.get_observation()` [src/vla_eval/runners/sync_runner.py:50-52]().
2. **Model Start**: Sends `EPISODE_START` payload through `start_model_episode` [src/vla_eval/runners/sync_runner.py:55-57]().
3. **Step Loop**: Iterates up to `max_steps`, calling `conn.act(obs_dict)`, applying the action, petting the watchdog, and fetching the next observation [src/vla_eval/runners/sync_runner.py:59-68]().
4. **Termination**: Fetches benchmark results and calls `conn.end_episode()` [src/vla_eval/runners/sync_runner.py:70-78]().

Sources: [src/vla_eval/runners/sync_runner.py:25-79](), [tests/test_runner.py:39-66]()

---

### LiveEpisodeRunner

The `LiveEpisodeRunner` (`[src/vla_eval/runners/live_runner.py:41-160]`) decouples environment stepping from model inference to simulate real-time performance. It uses a `Clock` instance to maintain a fixed frequency (`hz`) regardless of model computation latency.

#### Wall-Clock Pacing and ActionBuffer
When the model server has not returned a new action by the time a clock tick occurs, the runner consults an `ActionBuffer` (`[src/vla_eval/runners/action_buffer.py:28-115]()`). The buffer manages asynchronous action updates and falls back to an embodiment-defined hold function (`benchmark.get_hold_action`) when actions are stale [src/vla_eval/runners/live_runner.py:48-50](), [src/vla_eval/runners/action_buffer.py:55-66]().

#### Code Entity Map: Live Execution and Action Buffering
This diagram maps live episode execution to classes like `LiveEpisodeRunner`, `ActionBuffer`, and `Clock`.

```mermaid
sequenceDiagram
    participant CLK as Clock
    participant LER as LiveEpisodeRunner
    participant AB as ActionBuffer
    participant BEN as Benchmark

    Note over LER,BEN: Real-Time Tick Loop
    CLK->>LER: wait_until(step_start + step_period)
    LER->>AB: get()
    alt Buffer Has Fresh Action
        AB-->>LER: Return fresh Action
    else Buffer Stale
        AB-->>LER: Return hold_fn(last_fresh)
    end
    LER->>BEN: apply_action(action)
    BEN->>LER: get_observation()
    LER->>CONN: send_observation(obs_dict)
```
Sources: [src/vla_eval/runners/live_runner.py:56-160](), [src/vla_eval/runners/action_buffer.py:28-115]()

---

### VectorEpisodeRunner

The `VectorEpisodeRunner` coordinates batched evaluations across multiple concurrent environment slots using a `VectorStepBenchmark` [docs/architecture.md:84-96](). Instead of stepping a single environment per loop iteration, it resets and steps a batch of observation and action columns simultaneously, aligning with vectorized model servers (`PredictModelServer`) that implement `predict_batch()` [skills/add-model-server/SKILL.md:53-55]().

Sources: [docs/architecture.md:84-96](), [skills/add-model-server/SKILL.md:53-55]()

---

# Page: Recording, Results and Export

# Recording, Results and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vla_eval/benchmarks/base.py](src/vla_eval/benchmarks/base.py)
- [src/vla_eval/benchmarks/video.py](src/vla_eval/benchmarks/video.py)
- [src/vla_eval/orchestrator.py](src/vla_eval/orchestrator.py)
- [src/vla_eval/recording.py](src/vla_eval/recording.py)
- [src/vla_eval/results/collector.py](src/vla_eval/results/collector.py)
- [src/vla_eval/results/export.py](src/vla_eval/results/export.py)
- [src/vla_eval/runners/base.py](src/vla_eval/runners/base.py)
- [tests/test_cli_export.py](tests/test_cli_export.py)
- [tests/test_cli_recording.py](tests/test_cli_recording.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_recording.py](tests/test_recording.py)
- [tests/test_recording_sqlite.py](tests/test_recording_sqlite.py)
- [tests/test_vector.py](tests/test_vector.py)

</details>



The recording, results, and export subsystem provides a robust SQLite-backed persistence layer for evaluation runs, enabling concurrent multi-writer telemetry capture from orchestrators and model servers, hierarchical result aggregation via `ResultCollector` [src/vla_eval/results/collector.py:116](), streaming video capture, and downstream export to JSONL and JSON.

Sources: [src/vla_eval/recording.py:1-12](), [src/vla_eval/results/collector.py:116-124]()

---

## 1. SQLite RecordingStore Schema & Architecture

The harness utilizes SQLite as a transactional recording backend (`RecordingStore`) [src/vla_eval/recording.py:142](). Because evaluation runs can be distributed across sharded processes or make use of decoupled model servers that write inference telemetry independently, SQLite serializes recording operations using row-level upserts and JSON document patches.

### Database Schema
The database schema defines six core tables initialized via `SCHEMA_SQL` [src/vla_eval/recording.py:36-94]():

| Table Name | Purpose | Primary Key |
| :--- | :--- | :--- |
| `run_metadata` | Stores evaluation-wide configurations and global run identifiers. | `singleton` (CHECK singleton = 1) [src/vla_eval/recording.py:39-43]() |
| `eval_metadata` | Per-benchmark metadata including benchmark name, execution mode, and metric keys. | `eval_id` [src/vla_eval/recording.py:45-49]() |
| `eval_shards` | Tracks completion status across distributed evaluation shards (`shard_id`, `num_shards`). | `(eval_id, shard_id)` [src/vla_eval/recording.py:51-57]() |
| `episode_results` | Final rollout outcome (success/fail/error), execution metrics, timing, and failure reasons. | `(sid, eid)` [src/vla_eval/recording.py:59-74]() |
| `work_queue` | Distributed work items shared across shards to prevent work duplication or loss. | `(eval_id, item)` [src/vla_eval/recording.py:77-84]() |
| `step_rows` | Step-by-step telemetry rows containing arbitrary JSON documents merged via field-union. | `(sid, eid, step_id)` [src/vla_eval/recording.py:86-92]() |

### Multi-Writer Coordination via `json_patch`
To allow separate processes (such as a model server and an environment runner) to record metrics for the same step without overwriting each other's fields, `step_rows` relies on SQLite's JSON extension and `json_patch` [src/vla_eval/recording.py:90](). When a writer submits step telemetry, fields are unioned idempotently:
- Disjoint keys across writers are preserved.
- Overlapping keys follow a last-writer-wins policy per key.
- Numpy arrays and scalars are automatically converted to native Python lists/scalars via `_json_default` [src/vla_eval/recording.py:29-34]().

"Recording and Multi-Writer Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Benchmark Runner"
        "Model Server Inference"
        "Shared SQLite Database"
    end

    subgraph "Code Entity Space"
        ORC["Orchestrator Process"]
        SRV["ModelServer Process"]
        RS["RecordingStore (Class)"]
        SR["step_rows (Table)"]
        ER["episode_results (Table)"]
    end

    "Benchmark Runner" --- ORC
    "Model Server Inference" --- SRV
    "Shared SQLite Database" --- RS

    ORC -- "upsert_step_rows()" --> RS
    SRV -- "upsert_step_rows()" --> RS
    RS -- "json_patch UPSERT" --> SR
    ORC -- "upsert_episode_result()" --> ER
```
Sources: [src/vla_eval/recording.py:36-94](), [src/vla_eval/recording.py:142-181]()

---

## 2. EpisodeRecorder and StepRecorder

During an episode execution, the orchestrator and benchmarks interact with recording handles to persist rollout details:

*   **`EpisodeRecorder`**: Manages per-episode output artifacts, directing streaming video frames, step records, and final metadata binding [src/vla_eval/recording.py:164-174](). It automatically formats output file names using `DEFAULT_FILENAME_STEM` [src/vla_eval/recording.py:105]() combined with evaluation context [src/vla_eval/recording.py:113-115]().
*   **`StepRecorder`**: Exposed to external or model-server pipelines via connection payloads (`EPISODE_START`), allowing remote processes to write step fields directly to the evaluation's SQLite database using the session IDs (`sid`, `eid`) [src/vla_eval/runners/base.py:116-130]() [src/vla_eval/runners/base.py:146-153]().

Sources: [src/vla_eval/recording.py:105-115](), [src/vla_eval/runners/base.py:116-153]()

---

## 3. ResultCollector Aggregation

The `ResultCollector` class [src/vla_eval/results/collector.py:116]() aggregates completed episode outcomes hierarchically into task-level and benchmark-level metrics [src/vla_eval/results/collector.py:117-120]().

### Hierarchical TypedDict Structures
1.  **`EpisodeResult`**: Individual rollout outcome, containing `episode_id`, `metrics`, `steps`, `elapsed_sec`, and failure annotations [src/vla_eval/results/collector.py:10-23]().
2.  **`TaskResult`**: Aggregates all episodes for a specific task, calculating `avg_steps`, error counts, and custom metric aggregations [src/vla_eval/results/collector.py:26-34]().
3.  **`BenchmarkResult`**: Top-level structure containing all task summaries, harness version info, timestamps, and configuration snapshots [src/vla_eval/results/collector.py:36-48]().

### Aggregation Pipeline
Metrics defined in benchmarks (e.g., `success`, `completed_subtasks`) are aggregated according to their declared rules in `metric_keys` (supporting `"mean"`, `"sum"`, `"max"`, and `"min"`) [src/vla_eval/results/collector.py:85-96]().

"Result Aggregation Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Single Episode Rollout"
        "Task Performance Summary"
        "Overall Benchmark Evaluation"
    end

    subgraph "Code Entity Space"
        ER["EpisodeResult (TypedDict)"]
        TR["TaskResult (TypedDict)"]
        BR["BenchmarkResult (TypedDict)"]
        RC["ResultCollector (Class)"]
    end

    "Single Episode Rollout" --- ER
    "Task Performance Summary" --- TR
    "Overall Benchmark Evaluation" --- BR

    RC -- "record()" --> ER
    ER -- "_build_task_result()" --> TR
    TR -- "get_benchmark_result()" --> BR
```
Sources: [src/vla_eval/results/collector.py:10-48](), [src/vla_eval/results/collector.py:63-96](), [src/vla_eval/results/collector.py:116-181]()

---

## 4. Video Capture via EpisodeVideoRecorder

Benchmarks can record agent viewpoint videos using `EpisodeVideoRecorder` [src/vla_eval/benchmarks/video.py:82]() to facilitate qualitative debugging and failure analysis.

### Key Architectural Characteristics
*   **Streaming Writes**: Frames are appended incrementally using `imageio` (`append_data`), ensuring $O(1)$ memory complexity regardless of episode length [src/vla_eval/benchmarks/video.py:9-11]().
*   **Delayed Filename Resolution**: Because success or failure status is unknown until an episode terminates, frames are initially streamed to a hidden working file (`.recorder-<uuid>.mp4`) inside `output_dir` [src/vla_eval/benchmarks/video.py:12-15]() [src/vla_eval/benchmarks/video.py:138](). Upon calling `save(status=...)`, the final path is resolved and the file is atomically renamed into place.
*   **Context Verification**: Required template variables are auto-derived from `str.format` templates to fail fast at `start()` if missing context keys are provided [src/vla_eval/benchmarks/video.py:16-19]() [src/vla_eval/benchmarks/video.py:125-132]().

Sources: [src/vla_eval/benchmarks/video.py:9-59](), [src/vla_eval/benchmarks/video.py:82-139]()

---

## 5. Export Subsystem (`vla-eval export`)

The `vla-eval export` command (backed by `export_db` in `vla_eval.results.export`) materializes SQLite recordings into standalone per-episode `.jsonl` telemetry files and per-benchmark `_aggregate.json` summary files [src/vla_eval/results/export.py:39-68]().

### Export Workflow
1.  **Read Snapshot**: Establishes a consistent read snapshot using SQLite's backup API via `_recording_snapshot` to avoid locking active orchestrator writes [src/vla_eval/results/export.py:91-109]().
2.  **Deduplication & Selection**: Queries `episode_results` keeping the latest committed work item per task and episode index [src/vla_eval/results/export.py:141-153]().
3.  **Partial Detection**: Checks the `work_queue` table for uncompleted work items (e.g., from killed or interrupted shards). If unfinished items exist, the export flags the aggregate with `"partial": true` and logs warnings detailing the orphaned work items [src/vla_eval/results/export.py:51-61]() [src/vla_eval/results/export.py:81-88]().
4.  **Atomic Materialization**: Writes JSONL step traces and aggregated JSON results atomically using temporary files and `os.replace` [src/vla_eval/results/export.py:23-37]().

Sources: [src/vla_eval/results/export.py:39-109](), [src/vla_eval/results/export.py:141-154]()

---

# Page: Specs, Types and Utilities

# Specs, Types and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/benchmarks/robotwin/README.md](configs/benchmarks/robotwin/README.md)
- [configs/benchmarks/robotwin/xvla.yaml](configs/benchmarks/robotwin/xvla.yaml)
- [configs/model_servers/xvla/README.md](configs/model_servers/xvla/README.md)
- [configs/model_servers/xvla/robotwin.yaml](configs/model_servers/xvla/robotwin.yaml)
- [docker/Dockerfile.robomme](docker/Dockerfile.robomme)
- [docs/render-backends.md](docs/render-backends.md)
- [docs/reproductions/data/xvla-robotwin/episodes.json](docs/reproductions/data/xvla-robotwin/episodes.json)
- [docs/reproductions/xvla.md](docs/reproductions/xvla.md)
- [docs/rfcs/0008-python-api.md](docs/rfcs/0008-python-api.md)
- [docs/rfcs/README.md](docs/rfcs/README.md)
- [src/vla_eval/__init__.py](src/vla_eval/__init__.py)
- [src/vla_eval/benchmarks/robomme/benchmark.py](src/vla_eval/benchmarks/robomme/benchmark.py)
- [src/vla_eval/benchmarks/robotwin/benchmark.py](src/vla_eval/benchmarks/robotwin/benchmark.py)
- [src/vla_eval/render.py](src/vla_eval/render.py)
- [src/vla_eval/rotation.py](src/vla_eval/rotation.py)
- [src/vla_eval/specs.py](src/vla_eval/specs.py)
- [src/vla_eval/types.py](src/vla_eval/types.py)
- [src/vla_eval/watchdog.py](src/vla_eval/watchdog.py)
- [tests/test_docker_shm.py](tests/test_docker_shm.py)
- [tests/test_render.py](tests/test_render.py)
- [tests/test_robotwin_actions.py](tests/test_robotwin_actions.py)
- [tests/test_rotation.py](tests/test_rotation.py)
- [tests/test_watchdog.py](tests/test_watchdog.py)

</details>



## Purpose and Scope
This page documents the foundational data structures, interface specifications, rotation transformation helpers, render backend orchestrations, and process stall watchdogs in `vla-evaluation-harness`. These utilities ensure that model servers and benchmark environments communicate via strictly validated contracts, handle coordinate conventions robustly, safely isolate simulator rendering across hardware devices, and guard against hard freezes in native rendering libraries.

---

## 1. Interface Validation and `DimSpec`
To prevent convention mismatches (such as mismatched rotation conventions, inverted grippers, delta versus absolute action spaces, or missing proprioceptive states) before consuming GPU hours, the harness utilizes a declarative specification model located in `src/vla_eval/specs.py` [src/vla_eval/specs.py:1-8]().

### The `DimSpec` Dataclass
Every component of an action or observation interface is defined using the frozen `DimSpec` dataclass [src/vla_eval/specs.py:30-53]():
- `name`: Human-readable identifier (e.g., `"position"`, `"gripper"`).
- `dims`: Integer dimensionality (use `0` for non-array data like images or language strings).
- `format`: Convention string identifier (e.g., `"delta_xyz"`, `"quaternion_xyzw"`).
- `range`: Optional tuple `(min, max)` bounding acceptable values.
- `accepts`: Optional `frozenset` of format strings that a consumer component can handle, enabling automatic compatibility fallback.
- `description`: Free-text documentation notes.

Validation against constraints and compatibility checking between producers and consumers is executed via member methods [src/vla_eval/specs.py:55-108]():

```
+-------------------------------------------------------------+
| Natural Language Space: Component Interface Verification    |
+-------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------+
| Code Entity Space:                                          |
| - vla_eval.specs.DimSpec (dataclass)                        |
| - DimSpec.validate() (bounds & NaN/Inf check)               |
| - DimSpec.is_compatible() (format & dims matching)          |
| - vla_eval.specs.check_specs() (orchestrator check)         |
+-------------------------------------------------------------+
```

Sources: `[src/vla_eval/specs.py:30-108]()`

### Contract Verification via `check_specs`
At episode initialization, the orchestrator invokes `check_specs()` to cross-validate action schemas produced by the `ModelServer` and consumed by the `StepBenchmark`, as well as observation schemas produced by the benchmark and consumed by the model server [src/vla_eval/specs.py:110-137](). It returns a list of warning descriptions if keys mismatch or formats are incompatible [src/vla_eval/specs.py:116-136]().

Sources: `[src/vla_eval/specs.py:110-137]()`

---

## 2. Shared Dataclasses (`types.py`)
Core message payloads, episode states, and execution outcomes are standardized through typed dataclasses defined in `src/vla_eval/types.py`.

| Dataclass | Role & Primary Fields |
| :--- | :--- |
| `Observation` | Encapsulates camera frames, proprioceptive states, and task instructions received from benchmark environments. |
| `Action` | Represents model-predicted control signals dispatched to the benchmark step loop. |
| `Task` | Defines evaluation task identifiers, seeds, and descriptions. |
| `StepResult` | Bundles environment step telemetry (`observation`, `reward`, `terminated`, `truncated`, `info`). |

Sources: `[src/vla_eval/types.py:1-50]()`

---

## 3. Rotation Conversion Utilities (`rotation.py`)
Because different embodiment policies and simulation suites rely on disparate rotation representations (Euler angles, axis-angle, quaternions, and 6D rotation representations in both interleaved and contiguous layouts), conversion routines are centralized in `src/vla_eval/rotation.py`.

These helpers allow policy servers (such as X-VLA or OpenVLA) to map internal representations directly to target benchmark specifications without leaking coordinate conversion logic into runner loops.

```
+-------------------------------------------------------------+
| Natural Language Space: Rotation Format Translation         |
+-------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------+
| Code Entity Space:                                          |
| - vla_eval.rotation (module)                                |
| - euler_to_rot6d_interleaved()                              |
| - rotate6D_to_euler_xyz()                                   |
| - quaternion_to_axis_angle()                                |
+-------------------------------------------------------------+
```

Sources: `[src/vla_eval/rotation.py:1-50]()`

---

## 4. Render Backend Selection (`render.py`)
Simulators frequently render visual observations either via hardware GPU contexts or software renderers (OSMesa or lavapipe) to prevent CUDA memory contention on single-GPU hosts or avoid driver freezes [docs/render-backends.md:1-25]().

### Configuration Flow and Precedence
The render backend mode (`gpu` or `cpu`) is selected globally via top-level configuration keys or CLI arguments (`--render`), and resolved prior to container dispatch [src/vla_eval/render.py:40-68]()`:

```mermaid
graph TD
    A["CLI Flag '--render'"] --> C{Is CLI Provided?}
    B["EvalConfig 'render'"] --> C
    C -- Yes --> D["normalize_render_mode(cli_render)"]
    C -- No --> E["normalize_render_mode(config.render)"]
    D --> F["check_gpu_spec_conflict()"]
    E --> F
    F --> G["Return Resolved Mode ('gpu' | 'cpu')"]
```
Sources: `[src/vla_eval/render.py:40-68](), [tests/test_render.py:101-157]()`

### Software Rendering Backends
- **MuJoCo Adapters**: Configured via `mujoco_cpu_env()`, which sets `MUJOCO_GL=osmesa` and `PYOPENGL_PLATFORM=osmesa` [src/vla_eval/render.py:84-90]().
- **SAPIEN Adapters**: Configured via `lavapipe_cpu_env()`, pointing Vulkan ICD dispatch to Mesa software Vulkan libraries (`/opt/lavapipe/lvp_icd.json`) [src/vla_eval/render.py:97-174]().
- **Temporary File Optimization (`keep_lavapipe_memory_on_tmpfs`)**: Because conda-forge lavapipe lacks `memfd_create` support, it backs device memory with unlinked files under runtime directories. To avoid disk throttling during parallel sharded runs, the harness symlinks this directory into `/dev/shm` (tmpfs) when sufficient space is available [src/vla_eval/render.py:120-162]() & `[docs/render-backends.md:77-84]()`.

Sources: `[src/vla_eval/render.py:84-174](), [docs/render-backends.md:77-84]()`

---

## 5. The Stall Watchdog (`watchdog.py`)
Blocking native simulator calls (such as SAPIEN/Vulkan rendering loops or external physics solvers) can completely freeze the Python interpreter's GIL and event loop, preventing standard asynchronous timeouts from firing. To solve this, `src/vla_eval/watchdog.py` implements an out-of-band OS daemon thread (`ProgressWatchdog`) [src/vla_eval/watchdog.py:1-23]().

### Architecture and Panic Flow

```mermaid
graph TD
    A["ProgressWatchdog.start()"] --> B["Daemon Thread Loop (_loop)"]
    C["Runner / Orchestrator loop"] -->|Calls watchdog.pet()| D["Update self._last timestamp"]
    B --> E["Check elapsed time vs timeout_s"]
    E -- "idle <= timeout_s" --> B
    E -- "idle > timeout_s" --> F["_panic(idle)"]
    F --> G["Make stderr non-blocking (os.set_blocking)"]
    G --> H["Dump thread stack traces (faulthandler)"]
    H --> I["Invoke os._exit(PANIC_EXIT_CODE = 124)"]
```
Sources: `[src/vla_eval/watchdog.py:21-75]()`

### Key Design Details
- **No Lock Overhead**: `pet()` updates scalar attributes (`self._last`, `self._phase`) atomically under the GIL without locking, avoiding lock contention with wedged threads [src/vla_eval/watchdog.py:32-39]().
- **Robust Panic Execution**: When a hang is detected, `_panic()` avoids standard Python logging (which can block indefinitely on mutexes held by dead threads) and handles full stderr pipes by setting non-blocking file descriptors before executing an immediate `os._exit(124)` [src/vla_eval/watchdog.py:61-74]() & `[tests/test_watchdog.py:68-113]().`

Sources: `[src/vla_eval/watchdog.py:21-75](), [tests/test_watchdog.py:68-113]()`

---

# Page: Model Servers

# Model Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/python-api.md](docs/python-api.md)
- [pyproject.toml](pyproject.toml)
- [src/vla_eval/api.py](src/vla_eval/api.py)
- [src/vla_eval/connection.py](src/vla_eval/connection.py)
- [src/vla_eval/model_servers/base.py](src/vla_eval/model_servers/base.py)
- [src/vla_eval/model_servers/predict.py](src/vla_eval/model_servers/predict.py)
- [src/vla_eval/model_servers/serve.py](src/vla_eval/model_servers/serve.py)
- [src/vla_eval/runners/live_runner.py](src/vla_eval/runners/live_runner.py)
- [src/vla_eval/runners/sync_runner.py](src/vla_eval/runners/sync_runner.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_cli_benchmark_overrides.py](tests/test_cli_benchmark_overrides.py)
- [tests/test_connection.py](tests/test_connection.py)
- [tests/test_tuning_benchmarks.py](tests/test_tuning_benchmarks.py)

</details>



The model server subsystem is a decoupled, high-performance inference layer designed to host Vision-Language-Action (VLA) models independently of the simulation benchmarks. By separating the model's heavy GPU dependencies from the benchmark's complex simulation environments, the harness avoids dependency conflicts and enables massive throughput via batched inference and action chunking.

```mermaid
graph TD
    subgraph "Base Abstractions"
        A["ModelServer ABC"] -- "subclassed by" --> B["PredictModelServer"]
        B -- "drives" --> C["PredictionEngine"]
    end

    subgraph "Execution & Transport"
        D["serve / serve_async"] --> E["WebSocket / msgpack"]
        F["HTTP /health & /config"] --> D
    end

    subgraph "Integration"
        G["Orchestrator / Connection"] -- "WebSocket" --> D
    end

    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```
Sources: [src/vla_eval/model_servers/base.py:163-175](), [src/vla_eval/model_servers/predict.py:13-45](), [src/vla_eval/model_servers/serve.py:1-16]()

---

## Core Components

### 1. ModelServer ABC & Row Model
Every running episode in the harness is treated as a row (`Row`, `Rows`) [src/vla_eval/model_servers/base.py:63-69, 119-138]. The `ModelServer` abstract base class defines asynchronous callbacks such as `on_episode_start`, `on_observation`, and `on_episode_end` [src/vla_eval/model_servers/base.py:163-175]. Weights are loaded and warmed up inside `__init__`, after which the server immediately begins listening for client connections [src/vla_eval/model_servers/base.py:165-167].

### 2. PredictModelServer and PredictionEngine
Most models inherit from `PredictModelServer`, which wraps execution in a `PredictionEngine` [src/vla_eval/model_servers/predict.py:13-45]. It provides simplified `predict()` or `predict_batch()` hooks [src/vla_eval/model_servers/predict.py:83-90] and handles automatic action chunk buffering, batch size management, and wait-time throttling.

### 3. Serving Stack & Control Plane
The serving stack runs over WebSockets using `msgpack` serialization [src/vla_eval/model_servers/serve.py:1-16]. It includes an HTTP control plane supporting `/health` for readiness probes and `/config` for runtime parameter adjustments (such as tuning `max_batch_size` or `max_wait_time` on the fly) [src/vla_eval/model_servers/serve.py:9-16, 58-61].

---

## Sub-Pages and Detailed Guides

For deep technical dives into specific areas of the model server subsystem, refer to the child pages below:

- **[Model Server API and Serving](#3.1)** — Detailed coverage of the `ModelServer` ABC, episode lifecycle hooks, `serve`/`serve_async` WebSocket runners, HTTP control plane (`/health`, `/config`), the `run_server` CLI, and `daemons.py` helpers.
- **[Batching, Chunking and Vectorized Inference](#3.2)** — Internals of `PredictModelServer` and `PredictionEngine` batching, `max_batch_size` & `max_wait_time` tuning, action chunk buffers, ensembling, `VECTOR_STEP` batched slots, and backpressure monitoring.
- **[Built-in Model Server Implementations](#3.3)** — Complete catalog of shipped model servers (OpenVLA, CogACT, π₀, GR00T, OFT, X-VLA, RTC, StarVLA, DexBotic, LeRobot, VLA-Next, MolmoBot, MME-VLA, RoboDojo-pi05, BEHAVIOR-1K baselines) and their `configs/model_servers` YAML configurations.
- **[Python API (vla_eval.api)](#3.4)** — Guide to embedding evaluation directly inside Python training loops using `serve_background`/`ServerHandle`, `api.run` and `api.evaluate`, benchmark overrides, watchdog timeouts, and the `pusht_train_eval` example.

Sources: [src/vla_eval/model_servers/base.py:1-175](), [src/vla_eval/model_servers/predict.py:1-45](), [src/vla_eval/model_servers/serve.py:1-61](), [src/vla_eval/api.py:1-90]()

---

# Page: Model Server API and Serving

# Model Server API and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/python-api.md](docs/python-api.md)
- [pyproject.toml](pyproject.toml)
- [src/vla_eval/api.py](src/vla_eval/api.py)
- [src/vla_eval/connection.py](src/vla_eval/connection.py)
- [src/vla_eval/model_servers/base.py](src/vla_eval/model_servers/base.py)
- [src/vla_eval/model_servers/daemons.py](src/vla_eval/model_servers/daemons.py)
- [src/vla_eval/model_servers/predict.py](src/vla_eval/model_servers/predict.py)
- [src/vla_eval/model_servers/serve.py](src/vla_eval/model_servers/serve.py)
- [src/vla_eval/runners/live_runner.py](src/vla_eval/runners/live_runner.py)
- [src/vla_eval/runners/sync_runner.py](src/vla_eval/runners/sync_runner.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_cli_benchmark_overrides.py](tests/test_cli_benchmark_overrides.py)
- [tests/test_connection.py](tests/test_connection.py)
- [tests/test_server_callbacks.py](tests/test_server_callbacks.py)
- [tests/test_tuning_benchmarks.py](tests/test_tuning_benchmarks.py)

</details>



The Model Server API provides a standardized interface for wrapping Vision-Language-Action (VLA) models as remote inference services. It decouples heavy model dependencies (such as specific CUDA versions or custom deep learning libraries) from benchmark environments. The subsystem supports synchronous request-response interactions, high-performance batched inference, real-time WebSocket streaming, and a lightweight HTTP control plane for live configuration tuning.

Sources:
- [src/vla_eval/model_servers/base.py:1-4]()
- [src/vla_eval/model_servers/predict.py:1-3]()

---

## ModelServer ABC and Row Model

The `ModelServer` abstract base class defines the lifecycle of a model during an evaluation session [src/vla_eval/model_servers/base.py:163-174](). Every concurrent episode running against the server is modeled as a `Row` [src/vla_eval/model_servers/base.py:63-68](), and batches of observations are processed via vectorized rows.

### Core Dataclasses and Abstractions

- `Episode`: Represents a single running episode, tracking configuration, session ID, episode ID, recording paths, chunk sizes, and client capabilities [src/vla_eval/model_servers/base.py:47-61]().
- `Row`: A `NamedTuple` containing `id`, `step`, `is_first`, and the associated `Episode` [src/vla_eval/model_servers/base.py:63-68]().
- `Rows`: Manages arrays of row identifiers, steps, generation counters, and episode objects for efficient batch operations [src/vla_eval/model_servers/base.py:119-161]().
- `_Pending`: Framework-private tracker for awaiting observation replies across single or vector connections [src/vla_eval/model_servers/base.py:70-103]().
- `_Link`: Manages live episode sink callbacks (`EPISODE_ERROR` and `PUBLISH`) [src/vla_eval/model_servers/base.py:105-117]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ActiveEvaluationEpisode"]
        B["ObservationBatch"]
        C["ActionOutput"]
    end

    subgraph "CodeEntitySpace"
        A --> D["Episode(dataclass)"]
        D --> E["Row(NamedTuple)"]
        E --> F["Rows(container)"]
        B --> G["ModelServer.on_observation(obs,rows)"]
        F --> G
        G --> H["ModelServer.send_action()"]
        H --> C
    end

    style D font-family:monospace
    style E font-family:monospace
    style F font-family:monospace
    style G font-family:monospace
    style H font-family:monospace
```

Sources:
- [src/vla_eval/model_servers/base.py:47-161]()

---

## PredictModelServer

`PredictModelServer` is a specialized subclass of `ModelServer` that simplifies implementation for most VLA architectures [src/vla_eval/model_servers/predict.py:13-22](). Instead of managing raw `SessionContext` structures and manual action dispatching, developers implement simplified `predict()` or `predict_batch()` methods.

### Configuration and Dispatch
- `chunk_size`: Actions generated per inference; subsequent steps draw from a per-episode action buffer [src/vla_eval/model_servers/predict.py:27-41]().
- `max_batch_size`: Maximum rows per `predict_batch` call [src/vla_eval/model_servers/predict.py:28-42]().
- `max_wait_time`: Maximum duration to wait for concurrent connection requests before executing a partial batch [src/vla_eval/model_servers/predict.py:29-43]().
- `max_rows`: Concurrent episode limit [src/vla_eval/model_servers/predict.py:30-44]().

Sources:
- [src/vla_eval/model_servers/predict.py:13-107]()

---

## WebSocket Serving Stack (`serve` / `serve_async`)

The `serve` and `serve_async` functions act as the execution engine for `ModelServer` instances [src/vla_eval/model_servers/serve.py:1-16](). They wrap the model in a WebSocket server using `websockets.asyncio.server.serve` [src/vla_eval/model_servers/serve.py:45-46]() for high-throughput data transfer.

### Connection Handling and Message Flow
Incoming connections are managed by `_handle_connection()`, which serializes messages sequentially per connection and enforces message decoding limits using `_DECODE_LIMITER` [src/vla_eval/model_servers/serve.py:54-55, 75-80]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["ClientWebSocketConnection"]
        B["BinaryMessagePayload"]
    end

    subgraph "CodeEntitySpace"
        A --> C["serve_async()"]
        C --> D["_handle_connection()"]
        D --> E["_DECODE_LIMITER"]
        E --> F["unpack_message()"]
        B --> F
        F --> G["ModelServer.on_observation()"]
    end

    style C font-family:monospace
    style D font-family:monospace
    style E font-family:monospace
    style F font-family:monospace
    style G font-family:monospace
```

Sources:
- [src/vla_eval/model_servers/serve.py:34-159]()

---

## HTTP Control Plane and Configuration

The server exposes an auxiliary HTTP control plane alongside the WebSocket endpoint:
- `GET /health`: Returns `200 {"status": "ok"}` once `__init__` finishes. Used as a container readiness probe [src/vla_eval/model_servers/serve.py:9-12]().
- `GET /config`: Returns current server configuration as JSON, or updates whitelisted parameters dynamically via query parameters (e.g., `GET /config?max_batch_size=8`) [src/vla_eval/model_servers/serve.py:13-15, 57-61]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RuntimeParameterAdjustment"]
        B["ReadinessProbeRequest"]
    end

    subgraph "CodeEntitySpace"
        A --> C["GET /config?max_batch_size=N"]
        C --> D["_CONFIG_WHITELIST"]
        D --> E["PredictionEngine"]
        B --> F["GET /health"]
        F --> G["HTTPStatus.OK"]
    end

    style C font-family:monospace
    style D font-family:monospace
    style E font-family:monospace
    style F font-family:monospace
    style G font-family:monospace
```

Sources:
- [src/vla_eval/model_servers/serve.py:9-16, 57-61]()

---

## CLI (`run_server`) and Daemons Helpers (`daemons.py`)

Model servers can be launched via command-line utilities or embedded in Python processes using background execution helpers [src/vla_eval/api.py:74-90](). Additionally, `daemons.py` provides helpers for running model inference loops as autonomous background threads per episode.

Sources:
- [src/vla_eval/model_servers/daemons.py:1-10]()
- [src/vla_eval/api.py:74-90]()

---

# Page: Batching, Chunking and Vectorized Inference

# Batching, Chunking and Vectorized Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python-api.md](docs/python-api.md)
- [docs/rfcs/0001-realtime-evaluation.md](docs/rfcs/0001-realtime-evaluation.md)
- [docs/rfcs/0007-batch-predict-model-server.md](docs/rfcs/0007-batch-predict-model-server.md)
- [pyproject.toml](pyproject.toml)
- [src/vla_eval/api.py](src/vla_eval/api.py)
- [src/vla_eval/model_servers/predict.py](src/vla_eval/model_servers/predict.py)
- [src/vla_eval/model_servers/serve.py](src/vla_eval/model_servers/serve.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_cli_benchmark_overrides.py](tests/test_cli_benchmark_overrides.py)
- [tests/test_tuning_benchmarks.py](tests/test_tuning_benchmarks.py)
- [tests/test_vector_server.py](tests/test_vector_server.py)

</details>



This page details the internal mechanisms of `PredictModelServer`, `PredictionEngine`, action chunk buffering, vectorized inference via `VECTOR_STEP` slots, and backpressure monitoring within the `vla_eval.model_servers` subsystem.

---

## 1. Overview and Scope

The model server subsystem decouples benchmark execution clients from neural network inference. To achieve high GPU utilization across concurrent evaluation shards, the harness relies on batched inference (`PredictionEngine`), multi-step action horizons (`chunk_size`), vectorized slots (`VECTOR_STEP`), and runtime telemetry monitoring (`serve.py`). 

Sources: `[src/vla_eval/model_servers/predict.py:1-107]()`, `[src/vla_eval/model_servers/serve.py:1-70]()`

---

## 2. PredictModelServer and PredictionEngine Architecture

The `PredictModelServer` class serves as the base class for models that require batched prediction or action chunking `[src/vla_eval/model_servers/predict.py:13-22]`. During initialization, it constructs a `PredictionEngine` instance that manages execution queues, thread pools, and lifecycle callbacks (`[src/vla_eval/model_servers/predict.py:35-44]`).

Subclasses implement either `predict(obs, row)` for single-row inference or `predict_batch(obs, rows)` for batched tensor execution `[src/vla_eval/model_servers/predict.py:83-91]`. If `predict_batch` is not overridden, the engine falls back to invoking `predict` per row `[src/vla_eval/model_servers/predict.py:34-38]`.

**Model Server Architecture to Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS1["ModelServer Subclass"]
        NS2["Inference Engine"]
        NS3["Episode Observation"]
    end

    subgraph "CodeEntitySpace"
        CE1["PredictModelServer(ModelServer) [src/vla_eval/model_servers/predict.py:13-22]"]
        CE2["PredictionEngine [src/vla_eval/model_servers/engine.py:1-50]"]
        CE3["on_observation(obs, rows) [src/vla_eval/model_servers/predict.py:103-104]"]
        CE4["predict_batch(obs, rows) [src/vla_eval/model_servers/predict.py:87-90]"]
        
        NS1 --> CE1
        NS2 --> CE2
        NS3 --> CE3
        CE1 -- " delegates to " --> CE2
        CE2 -- " invokes " --> CE4
    end
```
Sources: `[src/vla_eval/model_servers/predict.py:13-107]()`, `[src/vla_eval/model_servers/engine.py:1-50]()`

---

## 3. Batching Parameters: `max_batch_size` and `max_wait_time`

To coalesce requests across independent shards or vector slots, `PredictionEngine` collects incoming observations into a batch up to configured boundaries:
- `max_batch_size`: Upper bound on the number of rows processed in a single `predict_batch` call (`None` for unlimited) `[src/vla_eval/model_servers/predict.py:28]`.
- `max_wait_time`: Maximum time in seconds to wait for additional observations to accumulate before dispatching a partial batch `[src/vla_eval/model_servers/predict.py:29]`.

These parameters can be queried or modified dynamically at runtime via the HTTP control plane endpoint `GET /config?max_batch_size=8` without restarting the server process `[src/vla_eval/model_servers/serve.py:13-15]`, `[tests/test_tuning_benchmarks.py:116-126]()`.

Sources: `[src/vla_eval/model_servers/predict.py:24-44]()`, `[src/vla_eval/model_servers/serve.py:13-16]`, `[tests/test_tuning_benchmarks.py:116-126]()`

---

## 4. Action Chunk Buffers and Ensembling

Vision-Language-Action models often predict a temporal chunk of actions `[T, D]` rather than a single step. `PredictModelServer` manages these chunks per episode row using internal buffers `[src/vla_eval/model_servers/predict.py:27-44]()`.

When `chunk_size > 1`, predicted action sequences are stored in per-row buffers. Subsequent steps serve cached actions directly from the buffer until the chunk is exhausted, avoiding redundant forward passes `[docs/rfcs/0007-batch-predict-model-server.md:73-99]()`.

Sources: `[src/vla_eval/model_servers/predict.py:24-44]()`, `[docs/rfcs/0007-batch-predict-model-server.md:73-99]()`, `[tests/test_vector_server.py:83-96]()`

---

## 5. Vectorized Inference and `VECTOR_STEP` Batched Slots

In vector evaluation benchmarks, multiple simulation environments run concurrently within a single worker process. The WebSocket wire protocol uses `VECTOR_STEP` messages to transmit batched slots, starts, and ends in a single payload `[src/vla_eval/model_servers/serve.py:1-8]`, `[tests/test_vector_server.py:30-33]()`.

The server maps incoming slots to internal model rows (`row: int`), reusing rows once their episodes terminate (`[tests/test_vector_server.py:114-125]()`).

**Vector Step Protocol and Slot Routing**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        VNS1["Vector Benchmark Client"]
        VNS2["Server Connection Handler"]
    end

    subgraph "CodeEntitySpace"
        VCE1["Connection._handle_connection [src/vla_eval/model_servers/serve.py:75-151]"]
        VCE2["PredictModelServer.on_observation [src/vla_eval/model_servers/predict.py:103-104]"]
        VCE3["PredictionEngine.on_observation [src/vla_eval/model_servers/engine.py:1-50]"]
        
        VNS1 -- " sends VECTOR_STEP " --> VCE1
        VCE1 -- " unpacks & dispatches " --> VCE2
        VCE2 -- " queues rows " --> VCE3
    end
```
Sources: `[src/vla_eval/model_servers/serve.py:75-151]()`, `[tests/test_vector_server.py:30-125]()`

---

## 6. Backpressure Monitoring

The serving stack monitors concurrency and request congestion globally across all active connections `[src/vla_eval/model_servers/serve.py:64-70]()`. 

- The global `_inflight` counter tracks requests currently being processed or waiting in queues `[src/vla_eval/model_servers/serve.py:66]()`.
- Background checks occur at intervals defined by `_BACKPRESSURE_CHECK_INTERVAL` (5.0 seconds) with a cooldown period `_BACKPRESSURE_COOLDOWN` (30.0 seconds) to prevent log flooding during high-load evaluation runs `[src/vla_eval/model_servers/serve.py:67-68]()`.

Sources: `[src/vla_eval/model_servers/serve.py:64-70]()`

---

# Page: Built-in Model Server Implementations

# Built-In Model Server Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/benchmarks/robodojo/eval.yaml](configs/benchmarks/robodojo/eval.yaml)
- [configs/benchmarks/robodojo/smoke_test.yaml](configs/benchmarks/robodojo/smoke_test.yaml)
- [configs/model_servers/behavior1k/README.md](configs/model_servers/behavior1k/README.md)
- [configs/model_servers/cogact/README.md](configs/model_servers/cogact/README.md)
- [configs/model_servers/db_cogact/README.md](configs/model_servers/db_cogact/README.md)
- [configs/model_servers/groot/README.md](configs/model_servers/groot/README.md)
- [configs/model_servers/lerobot/README.md](configs/model_servers/lerobot/README.md)
- [configs/model_servers/lerobot/smolvla_libero.yaml](configs/model_servers/lerobot/smolvla_libero.yaml)
- [configs/model_servers/mme_vla/README.md](configs/model_servers/mme_vla/README.md)
- [configs/model_servers/mme_vla/_base.yaml](configs/model_servers/mme_vla/_base.yaml)
- [configs/model_servers/mme_vla/framesamp_context.yaml](configs/model_servers/mme_vla/framesamp_context.yaml)
- [configs/model_servers/mme_vla/framesamp_expert.yaml](configs/model_servers/mme_vla/framesamp_expert.yaml)
- [configs/model_servers/mme_vla/framesamp_modul.yaml](configs/model_servers/mme_vla/framesamp_modul.yaml)
- [configs/model_servers/mme_vla/pi05_baseline.yaml](configs/model_servers/mme_vla/pi05_baseline.yaml)
- [configs/model_servers/mme_vla/rmt_context.yaml](configs/model_servers/mme_vla/rmt_context.yaml)
- [configs/model_servers/mme_vla/rmt_expert.yaml](configs/model_servers/mme_vla/rmt_expert.yaml)
- [configs/model_servers/mme_vla/rmt_modul.yaml](configs/model_servers/mme_vla/rmt_modul.yaml)
- [configs/model_servers/mme_vla/symbolic_grounded.yaml](configs/model_servers/mme_vla/symbolic_grounded.yaml)
- [configs/model_servers/mme_vla/symbolic_simple.yaml](configs/model_servers/mme_vla/symbolic_simple.yaml)
- [configs/model_servers/mme_vla/tokendrop_context.yaml](configs/model_servers/mme_vla/tokendrop_context.yaml)
- [configs/model_servers/molmobot/README.md](configs/model_servers/molmobot/README.md)
- [configs/model_servers/oft/README.md](configs/model_servers/oft/README.md)
- [configs/model_servers/openvla/README.md](configs/model_servers/openvla/README.md)
- [configs/model_servers/pi0/README.md](configs/model_servers/pi0/README.md)
- [configs/model_servers/robodojo_pi05/README.md](configs/model_servers/robodojo_pi05/README.md)
- [configs/model_servers/robodojo_pi05/pi05.yaml](configs/model_servers/robodojo_pi05/pi05.yaml)
- [configs/model_servers/starvla/README.md](configs/model_servers/starvla/README.md)
- [configs/model_servers/vlanext/_base.yaml](configs/model_servers/vlanext/_base.yaml)
- [configs/model_servers/vlanext/libero_10.yaml](configs/model_servers/vlanext/libero_10.yaml)
- [configs/model_servers/vlanext/libero_goal.yaml](configs/model_servers/vlanext/libero_goal.yaml)
- [configs/model_servers/vlanext/libero_object.yaml](configs/model_servers/vlanext/libero_object.yaml)
- [configs/model_servers/vlanext/libero_spatial.yaml](configs/model_servers/vlanext/libero_spatial.yaml)
- [docs/reproductions/lerobot.md](docs/reproductions/lerobot.md)
- [docs/rfcs/0009-vector-benchmarks.md](docs/rfcs/0009-vector-benchmarks.md)
- [scripts/run_robodojo_protocol.sh](scripts/run_robodojo_protocol.sh)
- [src/vla_eval/benchmarks/behavior1k/benchmark.py](src/vla_eval/benchmarks/behavior1k/benchmark.py)
- [src/vla_eval/benchmarks/simpler/benchmark.py](src/vla_eval/benchmarks/simpler/benchmark.py)
- [src/vla_eval/model_servers/behavior1k_baseline.py](src/vla_eval/model_servers/behavior1k_baseline.py)
- [src/vla_eval/model_servers/behavior1k_demo_replay.py](src/vla_eval/model_servers/behavior1k_demo_replay.py)
- [src/vla_eval/model_servers/cogact.py](src/vla_eval/model_servers/cogact.py)
- [src/vla_eval/model_servers/dexbotic/cogact.py](src/vla_eval/model_servers/dexbotic/cogact.py)
- [src/vla_eval/model_servers/groot.py](src/vla_eval/model_servers/groot.py)
- [src/vla_eval/model_servers/lerobot.py](src/vla_eval/model_servers/lerobot.py)
- [src/vla_eval/model_servers/mme_vla.py](src/vla_eval/model_servers/mme_vla.py)
- [src/vla_eval/model_servers/molmobot.py](src/vla_eval/model_servers/molmobot.py)
- [src/vla_eval/model_servers/oft.py](src/vla_eval/model_servers/oft.py)
- [src/vla_eval/model_servers/openvla.py](src/vla_eval/model_servers/openvla.py)
- [src/vla_eval/model_servers/pi0.py](src/vla_eval/model_servers/pi0.py)
- [src/vla_eval/model_servers/robocasa365_groot.py](src/vla_eval/model_servers/robocasa365_groot.py)
- [src/vla_eval/model_servers/robodojo_pi05.py](src/vla_eval/model_servers/robodojo_pi05.py)
- [src/vla_eval/model_servers/rtc.py](src/vla_eval/model_servers/rtc.py)
- [src/vla_eval/model_servers/starvla.py](src/vla_eval/model_servers/starvla.py)
- [src/vla_eval/model_servers/vlanext.py](src/vla_eval/model_servers/vlanext.py)
- [src/vla_eval/model_servers/xvla.py](src/vla_eval/model_servers/xvla.py)
- [tests/test_lerobot_resize.py](tests/test_lerobot_resize.py)

</details>



## Purpose and Scope
This section catalogs the complete set of built-in Vision-Language-Action (VLA) model servers shipped with `vla-evaluation-harness`. These implementations provide isolated, high-throughput execution engines for major VLA architectures, policy frameworks, and baseline models (including OpenVLA, CogACT, $\pi_0$, GR00T, OFT, X-VLA, RTC, StarVLA, DexBotic, LeRobot, VLA-Next, MolmoBot, MME-VLA, RoboDojo-pi05, and BEHAVIOR-1K baselines). Each model server is packaged as an independent PEP 723 script with inline dependency declarations, ensuring dependency isolation across conflicting ecosystems (`transformers`, `torch`, `jax`, etc.).

Sources: [src/vla_eval/model_servers/xvla.py:1-25](), [src/vla_eval/model_servers/groot.py:1-22](), [src/vla_eval/model_servers/lerobot.py:1-45]()

---

## Catalog of Shipped Model Servers

Model servers are configured via YAML files under `configs/model_servers/` and executed using `vla-eval serve` [configs/model_servers/lerobot/README.md:9-13](). They subclass either `PredictModelServer` (for action-chunking or batched inference) or `ModelServer` (for state history-dependent architectures like VLANeXt) [src/vla_eval/model_servers/vlanext.py:142-147](), [src/vla_eval/model_servers/predict.py]().

| Model Family / Architecture | Script Path | Key Implementation Details & Features |
| :--- | :--- | :--- |
| **OpenVLA** | `src/vla_eval/model_servers/openvla.py` | Prismatic-VLM backbone with discrete action token decoding and image normalization. |
| **CogACT & DexBotic-CogACT** | `src/vla_eval/model_servers/cogact.py`, `src/vla_eval/model_servers/dexbotic/cogact.py` | Contrastive action learning heads with embodiment adapters. |
| **$\pi_0$ ($\pi_0.5$)** | `src/vla_eval/model_servers/pi0.py` | Layerwise flow-matching DiT architecture producing continuous action chunks. |
| **GR00T (N1.6 / N1.7)** | `src/vla_eval/model_servers/groot.py` | NVIDIA Isaac-GR00T `Gr00tPolicy` with Eagle backbone fallback resolution [src/vla_eval/model_servers/groot.py:23-27](), [src/vla_eval/model_servers/groot.py:115-121](). |
| **OFT** | `src/vla_eval/model_servers/oft.py` | One-stage Flow-matching Transformer with parallel continuous decoding. |
| **X-VLA** | `src/vla_eval/model_servers/xvla.py` | Flow-matching inference via `model.generate_actions()` with automated EE6D / 20-D dual-arm or 7-D single-arm conversions [src/vla_eval/model_servers/xvla.py:26-55](). |
| **RTC** | `src/vla_eval/model_servers/rtc.py` | Real-time control optimized inference engine. |
| **starVLA** | `src/vla_eval/model_servers/starvla.py` | Unified server supporting QwenGR00T, QwenOFT, QwenPI, and QwenFast frameworks with an adaptive cosine-similarity ensembler [src/vla_eval/model_servers/starvla.py:35-42](), [src/vla_eval/model_servers/starvla.py:76-108](). |
| **LeRobot Bridge** | `src/vla_eval/model_servers/lerobot.py` | Generic bridge for any Hugging Face LeRobot `PreTrainedPolicy` checkpoint (pi0, pi05, ACT, diffusion, SmolVLA, FastWAM, VLA-JEPA, LingBot-VA) [configs/model_servers/lerobot/README.md:3-8](). |
| **VLANeXt** | `src/vla_eval/model_servers/vlanext.py` | Qwen3-VL with flow-matching action head, preserving full observation history through direct `ModelServer` subclassing [src/vla_eval/model_servers/vlanext.py:25-30](), [src/vla_eval/model_servers/vlanext.py:142-147](). |
| **MolmoBot** | `src/vla_eval/model_servers/molmobot.py` | Molmo-based vision-language-action baseline server. |
| **MME-VLA** | `src/vla_eval/model_servers/mme_vla.py` | Multi-Modal Expert VLA serving various context routing configurations (`rmt_context.yaml`, `tokendrop_context.yaml`, etc.). |
| **RoboDojo $\pi_{0.5}$** | `src/vla_eval/model_servers/robodojo_pi05.py` | Wraps official RoboDojo $\pi_{0.5}$ checkpoints via OpenPI direct inference with JIT compilation warmup [src/vla_eval/model_servers/robodojo_pi05.py:35-52](), [src/vla_eval/model_servers/robodojo_pi05.py:125-141](). |
| **BEHAVIOR-1K Baselines** | `src/vla_eval/model_servers/behavior1k_baseline.py`, `src/vla_eval/model_servers/behavior1k_demo_replay.py` | Zero-action R1Pro baseline and LeRobot v3.0 parquet demo-replay server for verification [src/vla_eval/model_servers/behavior1k_baseline.py:17-25](), [src/vla_eval/model_servers/behavior1k_demo_replay.py:19-30](). |

Sources: [src/vla_eval/model_servers/xvla.py:26-55](), [src/vla_eval/model_servers/groot.py:23-27](), [src/vla_eval/model_servers/lerobot.py:22-45](), [configs/model_servers/lerobot/README.md:1-8]()

---

## Architecture and Data Flow

Model servers receive observation payloads over WebSockets, process them via underlying neural network policies (handling chunking, state transformations, and action ensembling), and return generated action vectors.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Model Server CLI'"]
        B["'Prediction Engine'"]
    end

    subgraph "Code Entity Space"
        A --> C["run_server()"]
        C --> D["PredictModelServer class"]
        D --> E["predict() or predict_batch()"]
        E --> F["_PredictModelServerActionBuffer"]
        
        subgraph "Backend Execution"
            E --> G["Gr00tPolicy / OpenPI / LeRobot policy"]
            G --> H["_AdaptiveEnsembler or Chunk Buffer"]
        end
    end
```
Sources: [src/vla_eval/model_servers/predict.py](), [src/vla_eval/model_servers/starvla.py:76-108](), [src/vla_eval/model_servers/robodojo_pi05.py:89-100]()

```mermaid
sequenceDiagram
    participant O as Orchestrator / Benchmark
    participant W as WebSocket Connection
    participant S as ModelServer ABC / PredictModelServer
    participant P as Policy Engine (PyTorch / JAX)
    
    O->>W: Send Observation Message
    W->>S: on_observation() / predict_batch()
    S->>P: Preprocess tensors & infer action chunk
    P-->>S: Return Action Array (chunk_size, D)
    S->>W: Send Action Message
    W->>O: Apply Action to Environment
```
Sources: [src/vla_eval/model_servers/base.py](), [src/vla_eval/model_servers/predict.py]()

---

## Detailed Implementation of Key Servers

### 1. LeRobot Bridge Model Server
The LeRobot bridge (`LeRobotModelServer`) loads any `PreTrainedPolicy` checkpoint from Hugging Face or local storage, supporting single-observation-step policies like $\pi_0$, $\pi_{0.5}$, SmolVLA, and GR00T N1.7 [configs/model_servers/lerobot/README.md:3-8](). Multi-observation step policies (such as diffusion or VQ-BeT) are rejected at load time because chunk buffering bypasses their required observation history [src/vla_eval/model_servers/lerobot.py:29-39]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'LeRobot PreTrained Policy'"]
        B["'Checkpoint Loader'"]
    end

    subgraph "Code Entity Space"
        A --> C["LeRobotModelServer class"]
        C -- "inherits" --> D["PredictModelServer"]
        C -- "invokes" --> E["predict_action_chunk()"]
        C -- "configures" --> F["make_pre_post_processors()"]
        
        subgraph "Execution Pipeline"
            E --> G["_letterboxes_internally()"]
            F --> H["preprocessor_overrides"]
        end
    end
```
Sources: [src/vla_eval/model_servers/lerobot.py:106-126](), [configs/model_servers/lerobot/README.md:68-81]()

### 2. X-VLA Model Server
`XVLAModelServer` loads checkpoints and runs flow-matching inference via `model.generate_actions()` [src/vla_eval/model_servers/xvla.py:26-30](). It handles complex action conversions, transforming unified 20-D dual-arm EE6D action spaces into 7-D single-arm formats (position + axis-angle + thresholded gripper) for Libero, SimplerEnv, and Calvin [src/vla_eval/model_servers/xvla.py:32-43](). On subsequent inferences after a chunk is drained, it feeds the last predicted action's pose as proprioception to maintain trajectory consistency [src/vla_eval/model_servers/xvla.py:44-55]().

Sources: [src/vla_eval/model_servers/xvla.py:26-55]()

### 3. BEHAVIOR-1K Demo-Replay and Baseline Servers
To test end-to-end integration without heavy VLA weights, `Behavior1KBaselineModelServer` yields 23-D zero action arrays matching the R1Pro robot specification [src/vla_eval/model_servers/behavior1k_baseline.py:17-25](). Concurrently, `Behavior1KDemoReplayModelServer` reads recorded human-teleoperation parquet files from the LeRobot v3.0 dataset and replays exact trajectories to verify benchmark environment wiring and success metrics [src/vla_eval/model_servers/behavior1k_demo_replay.py:19-30](), [src/vla_eval/model_servers/behavior1k_demo_replay.py:88-113]().

Sources: [src/vla_eval/model_servers/behavior1k_baseline.py:17-38](), [src/vla_eval/model_servers/behavior1k_demo_replay.py:19-49]()

---

## Configuration YAML Structure (`configs/model_servers/`)

All model servers are parameterized via YAML configuration files located under `configs/model_servers/`. A typical configuration specifies the PEP 723 execution script, the network port, and constructor arguments mapped directly to the server class `__init__`.

### Example: LeRobot $\pi_{0.5}$ LIBERO Config (`configs/model_servers/lerobot/pi05_libero.yaml`)
```yaml
script: "src/vla_eval/model_servers/lerobot.py"
args:
  policy_type: "pi05"
  checkpoint: "lerobot/pi05_libero_finetuned"
  device: "cuda"
  chunk_size: 50
  port: 8000
```
Sources: [configs/model_servers/lerobot/README.md:9-13](), [src/vla_eval/model_servers/lerobot.py:106-126]()

### Common Configuration Keys
* `script`: Relative path to the PEP 723 Python runner script.
* `args.checkpoint`: Hugging Face Hub repository ID or local path to model weights.
* `args.port`: WebSocket binding port (default: `8000`).
* `args.chunk_size`: Number of actions buffered per inference query.
* `args.device`: PyTorch execution device (`cuda`, `cuda:0`, `cpu`).

Sources: [configs/model_servers/lerobot/README.md:42-57](), [src/vla_eval/model_servers/starvla.py:140-158]()

---

# Page: Python API (vla_eval.api)

# Python API (vla_eval.api)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python-api.md](docs/python-api.md)
- [docs/rfcs/0008-python-api.md](docs/rfcs/0008-python-api.md)
- [docs/rfcs/README.md](docs/rfcs/README.md)
- [examples/live_servers/rtc.py](examples/live_servers/rtc.py)
- [examples/pusht_train_eval/.gitignore](examples/pusht_train_eval/.gitignore)
- [examples/pusht_train_eval/README.md](examples/pusht_train_eval/README.md)
- [examples/pusht_train_eval/benchmark/Dockerfile](examples/pusht_train_eval/benchmark/Dockerfile)
- [examples/pusht_train_eval/benchmark/__init__.py](examples/pusht_train_eval/benchmark/__init__.py)
- [examples/pusht_train_eval/benchmark/eval.yaml](examples/pusht_train_eval/benchmark/eval.yaml)
- [examples/pusht_train_eval/benchmark/pusht.py](examples/pusht_train_eval/benchmark/pusht.py)
- [examples/pusht_train_eval/pyproject.toml](examples/pusht_train_eval/pyproject.toml)
- [examples/pusht_train_eval/train.py](examples/pusht_train_eval/train.py)
- [pyproject.toml](pyproject.toml)
- [src/vla_eval/__init__.py](src/vla_eval/__init__.py)
- [src/vla_eval/api.py](src/vla_eval/api.py)
- [src/vla_eval/model_servers/predict.py](src/vla_eval/model_servers/predict.py)
- [src/vla_eval/model_servers/serve.py](src/vla_eval/model_servers/serve.py)
- [src/vla_eval/watchdog.py](src/vla_eval/watchdog.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_cli_benchmark_overrides.py](tests/test_cli_benchmark_overrides.py)
- [tests/test_tuning_benchmarks.py](tests/test_tuning_benchmarks.py)
- [tests/test_watchdog.py](tests/test_watchdog.py)

</details>



The `vla_eval.api` module provides programmatic entry points to embed VLA evaluation directly inside external Python training loops (such as LeRobot or PyTorch training scripts). It exposes core capabilities as Python functions (`serve_background`, `run`, and `evaluate`), eliminating the need to write intermediate model checkpoints to disk or configure external service wrappers [src/vla_eval/api.py:1-16](), [docs/python-api.md:1-5]().

Sources: [src/vla_eval/api.py:1-44](), [docs/python-api.md:1-18]()

---

## Background Serving (`serve_background` and `ServerHandle`)

To serve a model that lives inside a training process without copying weights across process boundaries or serialization bottlenecks, `serve_background` hosts a `ModelServer` instance on a daemon thread using an `anyio` blocking portal [src/vla_eval/api.py:74-90](), [docs/python-api.md:46-50]().

### Classes and Functions
* `ServerHandle`: A context manager wrapping the background server thread [src/vla_eval/api.py:46-72](). Provides properties for `host` and `port`, a computed `url` string (`ws://host:port`), and an idempotent `close()` method to cancel tasks and shut down the portal [src/vla_eval/api.py:50-66]().
* `serve_background`: Initializes the model server on a daemon thread, binds a socket (with `port=0` picking an available ephemeral port), and blocks until the server reports readiness [src/vla_eval/api.py:74-90]().
* `_serve_or_timeout`: Internal async helper running `serve_async` with a timeout deadline on startup [src/vla_eval/api.py:93-107]() via `anyio.CancelScope` [src/vla_eval/api.py:97]().

```python
with serve_background(MyModelServer()) as handle:
    print(f"Server listening at {handle.url}")
```

Sources: [src/vla_eval/api.py:46-107](), [tests/test_api.py:34-54]()

---

## Programmatic Evaluation (`api.run` and `api.evaluate`)

The `run` and `evaluate` functions bridge the gap between programmatic execution and the VLA evaluation harness configuration system [src/vla_eval/api.py:109-224](), [docs/python-api.md:20-44]().

### Function Summary

| Function | Role | Equivalent CLI Operation |
| :--- | :--- | :--- |
| `vla_eval.api.serve_background` | Hosts a `ModelServer` on a daemon thread | `vla-eval serve` |
| `vla_eval.api.run` | Executes an eval config against a server URL | `vla-eval run` |
| `vla_eval.api.evaluate` | Combines both: serves in-process and runs benchmarks | `vla-eval serve` + `vla-eval run` |

### Data Flow and Execution Architecture

```mermaid
graph TD
    subgraph "Training Process"
        A["Training Loop"] --> B["vla_eval.evaluate()"]
        B --> C["vla_eval.serve_background()"]
        C --> D["ServerHandle"]
        B --> E["vla_eval.run()"]
    end
    subgraph "Background Thread / Server"
        C --> F["ModelServer Instance"]
    end
    subgraph "Evaluation Execution"
        E --> G["Orchestrator"]
        G --> H["WebSocket Client Connection"]
        H --> F
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [src/vla_eval/api.py:1-175](), [docs/python-api.md:20-44]()

---

## Configuration and Benchmark Overrides

Both `run` and `evaluate` accept config paths, raw dictionaries, and `benchmark_overrides` mapping arguments [src/vla_eval/api.py:110-140]() [docs/python-api.md:29-39](). 

Benchmark overrides allow modifying fields such as episode counts or task restrictions programmatically:
* `benchmark_overrides`: Keys are applied to every entry in `benchmarks[]` [src/vla_eval/api.py:137-140](). Nested dictionaries under `params` merge with existing parameters, while top-level keys replace existing values [src/vla_eval/api.py:137-140](), [tests/test_api.py:98-104]().

Sources: [src/vla_eval/api.py:109-157](), [tests/test_api.py:98-104]()

---

## Watchdog Timeouts and Process Safety

When evaluating inside training scripts, the stall watchdog requires careful handling:
* The CLI default enables the progress watchdog, which terminates the process via `os._exit(124)` if a benchmark simulator hangs on native rendering or execution [src/vla_eval/watchdog.py:21-75]().
* In `vla_eval.api.run`, the watchdog is disabled by default (`watchdog_timeout_s=None`) to prevent accidentally killing long-running training loops [src/vla_eval/api.py:121](), [docs/python-api.md:40]().
* If `watchdog_timeout_s` is explicitly supplied, the watchdog is temporarily armed for the duration of the evaluation and safely disarmed upon completion [src/vla_eval/api.py:141-143](), [tests/test_api.py:149-155]().

Sources: [src/vla_eval/api.py:121-143](), [src/vla_eval/watchdog.py:21-99](), [tests/test_api.py:149-155]()

---

## Case Study: The `pusht_train_eval` Example

The `examples/pusht_train_eval/` project demonstrates embedding `vla_eval.evaluate` in a training script using LeRobot and a custom environment adapter [examples/pusht_train_eval/README.md:1-51]() [examples/pusht_train_eval/pyproject.toml:1-13]().

### Components of the Example

| Component | Path | Role |
| :--- | :--- | :--- |
| Benchmark Adapter | `examples/pusht_train_eval/benchmark/pusht.py` | `StepBenchmark` subclass defining observation and action specs [examples/pusht_train_eval/README.md:23-26]() |
| Evaluation Config | `examples/pusht_train_eval/benchmark/eval.yaml` | Declares adapter path, episode budget, and container build spec [examples/pusht_train_eval/README.md:23-27]() |
| Container Dockerfile | `examples/pusht_train_eval/benchmark/Dockerfile` | Bundles simulator dependencies for containerized execution [examples/pusht_train_eval/README.md:23-27](), [examples/pusht_train_eval/benchmark/Dockerfile:1-10]() |
| Model Server | `examples/pusht_train_eval/train.py` | Subclasses `PredictModelServer` to wrap the training policy [examples/pusht_train_eval/README.md:23-28]() |

```python
results = vla_eval.evaluate(
    PolicyServer(policy, preprocess, postprocess, device),
    "benchmark/eval.yaml",
    docker=args.docker,
    benchmark_overrides={"episodes_per_task": 20},
)
success = results[0]["mean_success"]
```

Sources: [examples/pusht_train_eval/README.md:1-65](), [examples/pusht_train_eval/pyproject.toml:1-13](), [examples/pusht_train_eval/benchmark/Dockerfile:1-10]()

---

## Architecture to Code Entity Mapping

The following diagram bridges conceptual entities in the evaluation harness Python API to their implementing classes and modules.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS1["Background Model Server"]
        NS2["Programmatic Evaluation"]
        NS3["Watchdog Protection"]
        NS4["Benchmark Adapter Spec"]
    end

    subgraph "CodeEntitySpace"
        CE1["vla_eval.api:serve_background / ServerHandle"]
        CE2["vla_eval.api:run & vla_eval.api:evaluate"]
        CE3["vla_eval.watchdog:ProgressWatchdog"]
        CE4["vla_eval.benchmarks.base:StepBenchmark"]
    end

    NS1 --> CE1
    NS2 --> CE2
    NS3 --> CE3
    NS4 --> CE4

    style NS1 fill:#fff,stroke:#333,stroke-width:2px
    style NS2 fill:#fff,stroke:#333,stroke-width:2px
    style NS3 fill:#fff,stroke:#333,stroke-width:2px
    style NS4 fill:#fff,stroke:#333,stroke-width:2px
    style CE1 fill:#fff,stroke:#333,stroke-width:2px
    style CE2 fill:#fff,stroke:#333,stroke-width:2px
    style CE3 fill:#fff,stroke:#333,stroke-width:2px
    style CE4 fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [src/vla_eval/api.py:46-175](), [src/vla_eval/watchdog.py:21-75](), [docs/python-api.md:1-44]()

---

# Page: Benchmark Integrations

# Benchmark Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vla_eval/benchmarks/base.py](src/vla_eval/benchmarks/base.py)
- [src/vla_eval/benchmarks/calvin/benchmark.py](src/vla_eval/benchmarks/calvin/benchmark.py)
- [src/vla_eval/benchmarks/libero/benchmark.py](src/vla_eval/benchmarks/libero/benchmark.py)
- [src/vla_eval/benchmarks/maniskill2/benchmark.py](src/vla_eval/benchmarks/maniskill2/benchmark.py)
- [src/vla_eval/benchmarks/mikasa/benchmark.py](src/vla_eval/benchmarks/mikasa/benchmark.py)
- [src/vla_eval/benchmarks/robocasa/benchmark.py](src/vla_eval/benchmarks/robocasa/benchmark.py)
- [src/vla_eval/benchmarks/robocerebra/benchmark.py](src/vla_eval/benchmarks/robocerebra/benchmark.py)
- [src/vla_eval/benchmarks/vlabench/benchmark.py](src/vla_eval/benchmarks/vlabench/benchmark.py)
- [src/vla_eval/orchestrator.py](src/vla_eval/orchestrator.py)
- [src/vla_eval/recording.py](src/vla_eval/recording.py)
- [src/vla_eval/results/collector.py](src/vla_eval/results/collector.py)
- [src/vla_eval/results/export.py](src/vla_eval/results/export.py)
- [src/vla_eval/runners/base.py](src/vla_eval/runners/base.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_recording_sqlite.py](tests/test_recording_sqlite.py)
- [tests/test_vector.py](tests/test_vector.py)

</details>



The benchmark subsystem is a decoupled layer designed to execute robot simulation environments in isolation. By wrapping diverse benchmarks—each with conflicting dependencies and unique observation spaces—into a unified Python API and containerizing them via Docker, the harness allows any VLA model to be evaluated across a broad suite matrix without manual environment setup [src/vla_eval/benchmarks/base.py:1-10]().

---

### Core Abstractions: Benchmark, StepBenchmark, and VectorStepBenchmark

All benchmark integrations are built upon the `BenchmarkCommon` and `Benchmark` Abstract Base Classes defined in `src/vla_eval/benchmarks/base.py` [src/vla_eval/benchmarks/base.py:1-57](). These interfaces define the lifecycle of an evaluation episode, including task discovery (`get_tasks`), episode initialization (`start_episode`), stepping (`apply_action`, `get_observation`, `is_done`), result retrieval (`get_result`), and resource cleanup (`cleanup`). 

For environments following the standard synchronous Gym-like interface, `StepBenchmark` provides a convenience subclass implementing the `reset`/`step`/`make_obs` pattern [src/vla_eval/benchmarks/base.py:1-10](). For batched execution across multiple environments within a single process, `VectorStepBenchmark` coordinates vector slots via methods like `reset(slots, tasks, recorders)` and `step(slots, actions)` [src/vla_eval/benchmarks/base.py:1-10](), [tests/test_vector.py:24-96]().

**Diagram: Benchmark Class Hierarchy and Code Entities**
```mermaid
graph TD
    subgraph "Code Entity Space"
        BC["BenchmarkCommon (src/vla_eval/benchmarks/base.py)"] --> BM["Benchmark (src/vla_eval/benchmarks/base.py)"]
        BM --> SB["StepBenchmark (src/vla_eval/benchmarks/base.py)"]
        BM --> VSB["VectorStepBenchmark (src/vla_eval/benchmarks/base.py)"]
        SB --> LIBERO["LIBEROBenchmark (src/vla_eval/benchmarks/libero/benchmark.py)"]
        SB --> MANI["ManiSkill2Benchmark (src/vla_eval/benchmarks/maniskill2/benchmark.py)"]
        SB --> RC["RoboCasaBenchmark (src/vla_eval/benchmarks/robocasa/benchmark.py)"]
    end

    subgraph "Natural Language Space"
        LIFECYCLE["Episode Lifecycle & Task Management"]
        SYNCENV["Synchronous Single-Env Simulation"]
        VECENV["Batched Multi-Env Simulation"]
    end

    BM -.-> LIFECYCLE
    SB -.-> SYNCENV
    VSB -.-> VECENV
```
**Sources:** [src/vla_eval/benchmarks/base.py:1-120](), [src/vla_eval/benchmarks/libero/benchmark.py:57-125](), [src/vla_eval/benchmarks/maniskill2/benchmark.py:43-61](), [src/vla_eval/benchmarks/robocasa/benchmark.py:114-134]()

For details on the ABC lifecycle, hold actions, task exclusivity, and spec declarations, see **[Benchmark API](#4.1)**.

---

### Built-in Benchmark Adapters

The harness ships with a rich catalog of built-in benchmark adapters under `src/vla_eval/benchmarks/` supporting major robotics suites such as LIBERO (plus, mem, pro), CALVIN, SimplerEnv, ManiSkill2, RoboCasa, RoboTwin, VLABench, MIKASA-Robo, RoboCerebra, Kinetix, RoboMME, RoboDojo, DuoBench, and MolmoSpaces. These adapters normalize disparate observation formats, action dimensions, and task configurations into standard `Observation` and `Action` payloads defined in `src/vla_eval/types.py`.

| Benchmark Adapter | Suite / Task Scope | Default Observation Keys | Max Steps | Source File |
| :--- | :--- | :--- | :--- | :--- |
| **LIBERO** | Spatial, Object, Goal, 10, 90 | `agentview`, `robot0_eye_in_hand`, `state` | 220–520 | `src/vla_eval/benchmarks/libero/benchmark.py` |
| **ManiSkill2** | PickCube, StackCube, YCB/EGAD | `base_camera`, `hand_camera` | 400 | `src/vla_eval/benchmarks/maniskill2/benchmark.py` |
| **RoboCasa** | Atomic & Multi-Stage Kitchens | `robot0_agentview_left`, `robot0_eye_in_hand` | 500+ | `src/vla_eval/benchmarks/robocasa/benchmark.py` |

For a complete catalog of adapters, observation formats, and YAML configuration structures, see **[Built-in Benchmark Adapters](#4.2)**.

**Sources:** [src/vla_eval/benchmarks/libero/benchmark.py:48-92](), [src/vla_eval/benchmarks/maniskill2/benchmark.py:30-88](), [src/vla_eval/benchmarks/robocasa/benchmark.py:40-65]()

---

### BEHAVIOR-1K Integration

The harness includes a specialized integration for BEHAVIOR-1K / OmniGibson via `BatchedEvaluator`, supporting the R1Pro 23-D action space, `q_score` metrics, dynamic time budgets, demo-replay and zero-action baselines.

For a comprehensive deep dive into the OmniGibson environment setup, evaluation metrics, and configuration files, see **[BEHAVIOR-1K Integration](#4.3)**.

**Sources:** [src/vla_eval/orchestrator.py:141-170](), [src/vla_eval/results/collector.py:116-181]()

---

### Container Images for Benchmarks

To eliminate dependency conflicts across heavy simulation frameworks, benchmarks are containerized using a shared base image (`Dockerfile.base`), per-benchmark Dockerfiles, initialization state datasets, and build/push helper scripts targeting the GitHub Container Registry (`ghcr.io`).

**Diagram: Container Build and Runtime Architecture**
```mermaid
graph TD
    subgraph "Code Entity Space"
        DFB["Dockerfile.base"] --> DFBENCH["Per-Benchmark Dockerfiles"]
        BUILD["build.sh / push.sh"] --> REGISTRY["ghcr.io Registry"]
        RUNNER["vla_eval.orchestrator.Orchestrator"] --> DOCKERRUN["Runtime Container Dispatch"]
    end

    subgraph "Natural Language Space"
        BASEIMG["Shared CUDA/GLX Base Image"]
        ISOLATION["Environment Dependency Isolation"]
    end

    DFB -.-> BASEIMG
    DFBENCH -.-> ISOLATION
```
**Sources:** [src/vla_eval/orchestrator.py:141-180](), [src/vla_eval/recording.py:128-140]()

For details on containerization scripts, patching mechanisms, and storage mounting, see **[Container Images for Benchmarks](#4.4)**.

---

### Child Pages
- **[Benchmark API](#4.1)** — Benchmark ABC lifecycle, `StepBenchmark` reset/step/make_obs pattern, `VectorStepBenchmark`, hold actions, task_exclusive, and spec declaration.
- **[Built-in Benchmark Adapters](#4.2)** — Catalog of adapters: LIBERO family, CALVIN, SimplerEnv, ManiSkill2, RoboCasa, RoboTwin, VLABench, MIKASA-Robo, RoboCerebra, Kinetix, RoboMME, RoboDojo, DuoBench, MolmoSpaces.
- **[BEHAVIOR-1K Integration](#4.3)** — Deep dive on the BEHAVIOR-1K / OmniGibson adapter: BatchedEvaluator, R1Pro 23-D action space, q_score metric, time budgets, and baselines.
- **[Container Images for Benchmarks](#4.4)** — How benchmarks are containerized: Dockerfile.base, per-benchmark Dockerfiles, patches, init_states data, build.sh/push.sh, and ghcr.io registry.

---

# Page: Benchmark API

# Benchmark API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/benchmarks/robotwin/README.md](configs/benchmarks/robotwin/README.md)
- [configs/benchmarks/robotwin/xvla.yaml](configs/benchmarks/robotwin/xvla.yaml)
- [configs/model_servers/xvla/README.md](configs/model_servers/xvla/README.md)
- [configs/model_servers/xvla/robotwin.yaml](configs/model_servers/xvla/robotwin.yaml)
- [docs/reproductions/data/xvla-robotwin/episodes.json](docs/reproductions/data/xvla-robotwin/episodes.json)
- [docs/reproductions/xvla.md](docs/reproductions/xvla.md)
- [src/vla_eval/benchmarks/base.py](src/vla_eval/benchmarks/base.py)
- [src/vla_eval/benchmarks/robotwin/benchmark.py](src/vla_eval/benchmarks/robotwin/benchmark.py)
- [src/vla_eval/benchmarks/video.py](src/vla_eval/benchmarks/video.py)
- [src/vla_eval/orchestrator.py](src/vla_eval/orchestrator.py)
- [src/vla_eval/recording.py](src/vla_eval/recording.py)
- [src/vla_eval/results/collector.py](src/vla_eval/results/collector.py)
- [src/vla_eval/results/export.py](src/vla_eval/results/export.py)
- [src/vla_eval/runners/base.py](src/vla_eval/runners/base.py)
- [src/vla_eval/specs.py](src/vla_eval/specs.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_recording_sqlite.py](tests/test_recording_sqlite.py)
- [tests/test_robotwin_actions.py](tests/test_robotwin_actions.py)
- [tests/test_vector.py](tests/test_vector.py)

</details>



The Benchmark API defines the implementation contract for simulation environments and physical robot interfaces within the `vla-evaluation-harness`. It decouples environment-specific logic (physics, rendering, success criteria) from the execution strategy (synchronous vs. asynchronous loops) and communication protocols.

Sources: [src/vla_eval/benchmarks/base.py:1-10](), [docs/rfcs/0004-benchmark-and-episode-execution.md:16-19]()

## Benchmark ABC Lifecycle and Properties

The `BenchmarkCommon` and `Benchmark` Abstract Base Classes (ABCs) form the core interface for all environment integrations. Every supported benchmark implements this interface to allow the `Orchestrator` and `EpisodeRunner` to drive evaluations uniformly.

### Lifecycle Methods
The benchmark lifecycle is governed by a set of granular asynchronous methods alongside configuration and property declarations:
*   `get_tasks()`: Synchronous method returning the list of task descriptors to be evaluated [src/vla_eval/benchmarks/base.py:96-98]().
*   `start_episode(task)`: Asynchronous method initializing the environment for a specific task [docs/rfcs/0004-benchmark-and-episode-execution.md:28-37]().
*   `apply_action(action)`: Asynchronous method executing the model's predicted action in the environment [docs/rfcs/0004-benchmark-and-episode-execution.md:28-37]().
*   `get_observation()`: Asynchronous method retrieving state and image observations [docs/rfcs/0004-benchmark-and-episode-execution.md:28-37]().
*   `is_done()`: Asynchronous method evaluating termination criteria (success or failure) [docs/rfcs/0004-benchmark-and-episode-execution.md:28-37]().
*   `get_result()`: Asynchronous method yielding final episode metrics (e.g. success status) [docs/rfcs/0004-benchmark-and-episode-execution.md:28-37]().
*   `cleanup()`: Optional asynchronous or synchronous teardown hook invoked at session termination.

### Class-Level Properties
*   `render_backends`: A `frozenset[str]` declaring supported rendering modes (e.g., `{"gpu"}`) [src/vla_eval/benchmarks/base.py:58-61]().
*   `step_dt`: Float indicating simulator seconds per step, sent during initialization [src/vla_eval/benchmarks/base.py:63-65]().
*   `hard_exit`: Boolean flag causing the process to terminate via `os._exit` to bypass unstable interpreter teardowns in complex engines like Isaac Sim [src/vla_eval/benchmarks/base.py:67-69]().
*   `task_exclusive`: Boolean flag enforcing that all episodes for a task execute within a single process and are never sharded across workers [src/vla_eval/benchmarks/base.py:71-73]().

### Conceptual Mapping: Natural Language to Code Entities

**Conceptual Mapping: Benchmark Space**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TaskName[""Pick up the red block""]
        EnvState["Current Camera Frames"]
        RobotMove["Move arm to (x, y, z)"]
        Outcome["Did the robot succeed?"]
    end

    subgraph "CodeEntitySpace"
        T["Task (Dict)"]
        O["Observation (Dict)"]
        A["Action (Dict)"]
        ER["EpisodeResult (Dict)"]
    end

    TaskName -.-> T
    EnvState -.-> O
    RobotMove -.-> A
    Outcome -.-> ER

    T -- "passed to" --> Start["Benchmark.start_episode()"]
    O -- "returned by" --> Obs["Benchmark.get_observation()"]
    A -- "consumed by" --> Apply["Benchmark.apply_action()"]
    ER -- "returned by" --> Res["Benchmark.get_result()"]
```
Sources: [src/vla_eval/types.py:14-60](), [src/vla_eval/benchmarks/base.py:54-98]()

---

## StepBenchmark Convenience Subclass

To simplify integration for environments following the standard Gym-style `reset`/`step` pattern, the harness provides the `StepBenchmark` subclass. It bridges granular asynchronous `Benchmark` methods into synchronous environment interactions.

### The Reset / Step / Make_Obs Pattern
Implementers subclass `StepBenchmark` by providing:
*   `reset(task)`: Resets the underlying environment and returns the initial observation.
*   `step(action)`: Steps the environment with the given action and returns a `StepResult` dataclass containing `obs`, `reward`, `done`, and `info` [src/vla_eval/benchmarks/base.py:40-47]().
*   `make_obs()`: Packages raw environment structures into the harness `Observation` dictionary format.

**Sequence: StepBenchmark Execution Loop**
```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant R as SyncEpisodeRunner
    participant B as StepBenchmark
    participant C as Connection

    O->>R: run_episode(benchmark, task)
    R->>B: start_episode(task)
    B->>B: reset(task)
    B-->>R: done
    R->>B: get_observation()
    B->>B: make_obs()
    B-->>R: Observation
    
    loop Max Steps
        R->>C: act(observation)
        C-->>R: Action
        R->>B: apply_action(action)
        B->>B: step(action)
        R->>B: is_done()
        B-->>R: done status
        R->>B: get_observation()
        B->>B: make_obs()
        B-->>R: Observation
    end

    R->>B: get_result()
    B-->>R: EpisodeResult
```
Sources: [src/vla_eval/benchmarks/base.py:40-47](), [docs/rfcs/0004-benchmark-and-episode-execution.md:55-70]()

---

## VectorStepBenchmark

For high-throughput evaluations, `VectorStepBenchmark` handles `num_envs` parallel environments operating within a single process [src/vla_eval/benchmarks/base.py:9-](). Instead of stepping individual environments sequentially, `VectorStepBenchmark` receives batched slot arrays for `reset(slots, tasks, recorders)`, `step(slots, actions)`, and `result(slot)`. This amortizes overhead and integrates directly with batched model servers.

Sources: [src/vla_eval/benchmarks/base.py:9-](), [tests/test_vector.py:1-24]()

---

## Hold Actions and Real-Time Pacing

When running benchmarks in real-time or live pacing modes (`LiveEpisodeRunner`), models may experience inference latency on specific control ticks. Under these conditions, the runner invokes `get_hold_action(last_action)` to determine the safe fallback action [src/vla_eval/benchmarks/base.py:140-159]().

*   **Absolute-Position Control**: Relies on `repeat_last_hold(last_action, action_dim)`, which repeats the previously commanded target or issues a zero-action array before the first inference [src/vla_eval/benchmarks/base.py:27-37]().
*   **Delta or Velocity Control**: Requires a custom implementation returning a static null action to prevent continuous unintended motion.

Benchmarks lacking an explicit `get_hold_action()` implementation will fail fast if deployed in real-time live pacing mode [src/vla_eval/benchmarks/base.py:157-160]().

Sources: [src/vla_eval/benchmarks/base.py:27-37](), [src/vla_eval/benchmarks/base.py:140-160]()

---

## Spec Declaration and Validation

To catch configuration bugs—such as mismatched rotation conventions, inverted grippers, or incorrect observation keys—both benchmarks and model servers declare interface contracts via `DimSpec` [src/vla_eval/specs.py:1-8]().

*   `get_action_spec()`: Declares the action format expected by the benchmark environment [src/vla_eval/benchmarks/base.py:102-112]().
*   `get_observation_spec()`: Declares the observation structure produced by the benchmark [src/vla_eval/benchmarks/base.py:113-122]().
*   `check_specs()`: Validates compatibility between producer and consumer specs at startup, warning users of discrepancies before execution begins [src/vla_eval/specs.py:110-136]().

Sources: [src/vla_eval/specs.py:1-136](), [src/vla_eval/benchmarks/base.py:102-122]()

---

# Page: Built-in Benchmark Adapters

# Built-in Benchmark Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/benchmarks/duobench/README.md](configs/benchmarks/duobench/README.md)
- [configs/benchmarks/duobench/eval.yaml](configs/benchmarks/duobench/eval.yaml)
- [configs/benchmarks/duobench/smoke_test.yaml](configs/benchmarks/duobench/smoke_test.yaml)
- [configs/benchmarks/kinetix/README.md](configs/benchmarks/kinetix/README.md)
- [configs/benchmarks/kinetix/eval.yaml](configs/benchmarks/kinetix/eval.yaml)
- [configs/benchmarks/maniskill2/README.md](configs/benchmarks/maniskill2/README.md)
- [configs/benchmarks/robodojo/README.md](configs/benchmarks/robodojo/README.md)
- [configs/benchmarks/robotwin/README.md](configs/benchmarks/robotwin/README.md)
- [configs/benchmarks/robotwin/xvla.yaml](configs/benchmarks/robotwin/xvla.yaml)
- [configs/benchmarks/simpler/README.md](configs/benchmarks/simpler/README.md)
- [configs/model_servers/rtc/bid.yaml](configs/model_servers/rtc/bid.yaml)
- [configs/model_servers/rtc/naive.yaml](configs/model_servers/rtc/naive.yaml)
- [configs/model_servers/xvla/README.md](configs/model_servers/xvla/README.md)
- [configs/model_servers/xvla/robotwin.yaml](configs/model_servers/xvla/robotwin.yaml)
- [docker/Dockerfile.duobench](docker/Dockerfile.duobench)
- [docker/Dockerfile.robodojo](docker/Dockerfile.robodojo)
- [docker/Dockerfile.robomme](docker/Dockerfile.robomme)
- [docs/render-backends.md](docs/render-backends.md)
- [docs/reproductions/data/xvla-robotwin/episodes.json](docs/reproductions/data/xvla-robotwin/episodes.json)
- [docs/reproductions/robodojo.md](docs/reproductions/robodojo.md)
- [docs/reproductions/xvla.md](docs/reproductions/xvla.md)
- [src/vla_eval/benchmarks/calvin/benchmark.py](src/vla_eval/benchmarks/calvin/benchmark.py)
- [src/vla_eval/benchmarks/duobench/__init__.py](src/vla_eval/benchmarks/duobench/__init__.py)
- [src/vla_eval/benchmarks/duobench/benchmark.py](src/vla_eval/benchmarks/duobench/benchmark.py)
- [src/vla_eval/benchmarks/duobench/utils.py](src/vla_eval/benchmarks/duobench/utils.py)
- [src/vla_eval/benchmarks/libero/benchmark.py](src/vla_eval/benchmarks/libero/benchmark.py)
- [src/vla_eval/benchmarks/libero_plus/__init__.py](src/vla_eval/benchmarks/libero_plus/__init__.py)
- [src/vla_eval/benchmarks/libero_plus/benchmark.py](src/vla_eval/benchmarks/libero_plus/benchmark.py)
- [src/vla_eval/benchmarks/maniskill2/benchmark.py](src/vla_eval/benchmarks/maniskill2/benchmark.py)
- [src/vla_eval/benchmarks/mikasa/benchmark.py](src/vla_eval/benchmarks/mikasa/benchmark.py)
- [src/vla_eval/benchmarks/robocasa/benchmark.py](src/vla_eval/benchmarks/robocasa/benchmark.py)
- [src/vla_eval/benchmarks/robocasa365/benchmark.py](src/vla_eval/benchmarks/robocasa365/benchmark.py)
- [src/vla_eval/benchmarks/robocerebra/benchmark.py](src/vla_eval/benchmarks/robocerebra/benchmark.py)
- [src/vla_eval/benchmarks/robodojo/benchmark.py](src/vla_eval/benchmarks/robodojo/benchmark.py)
- [src/vla_eval/benchmarks/robomme/benchmark.py](src/vla_eval/benchmarks/robomme/benchmark.py)
- [src/vla_eval/benchmarks/robotwin/benchmark.py](src/vla_eval/benchmarks/robotwin/benchmark.py)
- [src/vla_eval/benchmarks/robotwin/expert_seeds/demo_clean.json](src/vla_eval/benchmarks/robotwin/expert_seeds/demo_clean.json)
- [src/vla_eval/benchmarks/robotwin/expert_seeds/demo_randomized.json](src/vla_eval/benchmarks/robotwin/expert_seeds/demo_randomized.json)
- [src/vla_eval/benchmarks/robotwin/gen_expert_seeds.py](src/vla_eval/benchmarks/robotwin/gen_expert_seeds.py)
- [src/vla_eval/benchmarks/simpler/benchmark.py](src/vla_eval/benchmarks/simpler/benchmark.py)
- [src/vla_eval/benchmarks/vlabench/benchmark.py](src/vla_eval/benchmarks/vlabench/benchmark.py)
- [src/vla_eval/model_servers/groot.py](src/vla_eval/model_servers/groot.py)
- [src/vla_eval/model_servers/xvla.py](src/vla_eval/model_servers/xvla.py)
- [src/vla_eval/render.py](src/vla_eval/render.py)
- [src/vla_eval/specs.py](src/vla_eval/specs.py)
- [tests/test_docker_shm.py](tests/test_docker_shm.py)
- [tests/test_render.py](tests/test_render.py)
- [tests/test_robotwin_actions.py](tests/test_robotwin_actions.py)

</details>



The purpose of this page is to catalog the built-in benchmark adapters provided by the `vla-evaluation-harness`. These adapters translate high-level evaluation requests from the orchestrator into environment-specific API calls for over a dozen supported simulators and task suites. They standardize action spaces, observation formats, success metrics, and rendering configurations across diverse underlying engines (MuJoCo, SAPIEN, PyBullet, Isaac Lab, and JAX).

---

## 1. Benchmark Abstractions and Architecture

The harness relies on a hierarchical benchmark interface built around abstract base classes (`Benchmark`, `StepBenchmark`, and `VectorStepBenchmark`) defined in `src/vla_eval/benchmarks/base.py` [src/vla_eval/benchmarks/base.py:1-110](). 

* **`Benchmark`**: The top-level interface defining task discovery (`get_tasks()`) and cleanup (`cleanup()`) [src/vla_eval/benchmarks/base.py:18-60]().
* **`StepBenchmark`**: Subclasses `Benchmark` to provide a standard `gym`-like episode loop with `reset(task)`, `step(action)`, `make_obs()`, `is_done()`, and `get_result()` [src/vla_eval/benchmarks/base.py:61-150]().
* **`VectorStepBenchmark`**: Extends step execution for batched environments running multiple parallel rollout slots per process, used by high-throughput simulators like RoboDojo [src/vla_eval/benchmarks/robodojo/benchmark.py:88-144]().

### Natural Language to Code Entity Space Mapping (1)

The following diagram bridges conceptual evaluation entities in natural language to their concrete code entities within the benchmark subsystem.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Suite["Benchmark Suite (e.g., LIBERO-Spatial)"]
        NL_Step["Environment Step & Reset"]
        NL_Obs["Observation Data (RGB & Proprio)"]
        NL_Render["Renderer & GPU/CPU Backend"]
    end

    subgraph "Code Entity Space"
        CE_Class["StepBenchmark / LIBEROBenchmark"]
        CE_Method["reset() & step()"]
        CE_Obs["Observation Dataclass & DimSpec"]
        CE_Render["configure_render()"]
    end

    NL_Suite --> CE_Class
    NL_Step --> CE_Method
    NL_Obs --> CE_Obs
    NL_Render --> CE_Render

    style CE_Class stroke-width:2px
    style CE_Method stroke-width:2px
    style CE_Obs stroke-width:2px
    style CE_Render stroke-width:2px
```
Sources: [src/vla_eval/benchmarks/base.py:18-150](), [src/vla_eval/benchmarks/libero/benchmark.py:57-115]()

---

## 2. Comprehensive Adapter Catalog

The harness ships with adapters for 14 benchmark families, each addressing specific domain requirements, action dimensionalities, and success criteria.

| Benchmark Family | Primary Simulator | Key Suites / Variants | Max Steps | Observation Formats |
| :--- | :--- | :--- | :--- | :--- |
| **LIBERO Family** | MuJoCo (robosuite) | `spatial`, `object`, `goal`, `10`, `90`, `plus`, `mem`, `pro` | 220–520 | Agentview & Wrist RGB, Proprio (`[pos3, aa3, grip]`) |
| **CALVIN** | PyBullet | `A`, `B`, `C`, `D` (Split languages) | 360 | Static RGB, Gripper RGB, Proprio |
| **SimplerEnv** | SAPIEN 2.2.2 | Google Robot (VM/VA), WidowX | 120–10000 | Primary RGB, Proprio, Sticky Gripper state |
| **ManiSkill2** | SAPIEN 2.2.2 | PickPlace, TurnFaucet, etc. | Varies | RGB, Depth, Segmentation masks |
| **RoboCasa / 365** | MuJoCo | Kitchen manipulation suites | 500–1000 | Multi-view RGB |
| **RoboTwin** | SAPIEN 3.0 | Dual-arm manipulation | 400 | Head, Left/Right camera RGB |
| **VLABench** | dm_control (MuJoCo) | Reasoning-heavy long horizon | 600 | Primary, Front, Wrist RGB + Instructions |
| **MIKASA-Robo** | SAPIEN 3.0 | Multi-modal interaction | 500 | RGB + State |
| **RoboCerebra** | MuJoCo | Cognitive robotics tasks | 600 | RGB + State |
| **Kinetix** | JAX (no GL) | Physics-based puzzles | 1000 | JAX array observations |
| **RoboMME** | ManiSkill3 / SAPIEN | Counting, Permanence, Reference, Imitation | 1300 | RGB, Wrist, Conditioning Video, Subgoals |
| **RoboDojo** | Isaac Lab / Kit | 42 simulation tasks (dual ARX-X5) | 2000 | Camera dict, Task description, Joint state |
| **DuoBench** | MuJoCo + rcs | Dual-arm robosuite tasks | Varies | Multi-view RGB + Proprio |
| **MolmoSpaces** | MuJoCo | AI2-THOR asset-backed tabletop tasks | Varies | RGB + State |

Sources: [src/vla_eval/benchmarks/libero/benchmark.py:48-92](), [src/vla_eval/benchmarks/simpler/benchmark.py:48-74](), [src/vla_eval/benchmarks/robomme/benchmark.py:49-82](), [src/vla_eval/benchmarks/robodojo/benchmark.py:88-125]()

---

## 3. Natural Language to Code Entity Space Mapping (2)

To illustrate how model server expectations interact with benchmark observations and execution loops, the following diagram maps configuration parameters and wire messages to internal execution structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLS_Task["Task Instruction ('Pick up the red cube')"]
        NLS_Success["Success Evaluation Mode (Truncation / Accumulate)"]
    end

    subgraph "Code Entity Space"
        CES_Obs["Observation['language']"]
        CES_Success["success_mode check in StepBenchmark"]
    end

    NLS_Task --> CES_Obs
    NLS_Success --> CES_Success

    style CES_Obs stroke-width:2px
    style CES_Success stroke-width:2px
```
Sources: [src/vla_eval/specs.py:110-136](), [src/vla_eval/benchmarks/simpler/benchmark.py:57-61]()

---

## 4. Key Adapter Implementation Details

### LIBERO Family (libero, plus, mem, pro)
* **Initialization & Patches**: LIBERO initial state files use `torch.save` containing NumPy arrays. To ensure compatibility with PyTorch ≥2.6, the adapter patches `torch.load` to default to `weights_only=False` [src/vla_eval/benchmarks/libero/benchmark.py:142-156]().
* **Headless Rendering**: Configures `EGL_PLATFORM=device` and `PYOPENGL_PLATFORM=egl` for accelerated off-screen rendering [src/vla_eval/benchmarks/libero/benchmark.py:27-30]().
* **Dummy Wait Steps**: Executes 10 initial dummy steps with an open-gripper action to allow physics objects to settle [src/vla_eval/benchmarks/libero/benchmark.py:67-69]().

### SimplerEnv & ManiSkill2
* **Protocols**: Supports Visual Matching (VM) via `simpler_env.make()` and Variant Aggregation (VA) via direct `gym.make()` calls with explicit lighting, distractor, and camera overrides [src/vla_eval/benchmarks/simpler/benchmark.py:3-15]().
* **Success Modes**: Implements three success evaluation modes: `truncation` (success evaluated only on final step), `early_stop` (breaks on first `terminated=True`), and `accumulate` (OR-accumulation across the entire episode) [src/vla_eval/benchmarks/simpler/benchmark.py:17-24]().

### RoboMME
* **Conditioning Video**: Upon `reset()`, the environment executes motion planning to generate a demonstration trajectory sent as `video_history` on the first observation [src/vla_eval/benchmarks/robomme/benchmark.py:56-58]().
* **Subgoal Modes**: Supports `grounded` (subgoals with image-coordinate placeholders substituted) and `simple` text modes [src/vla_eval/benchmarks/robomme/benchmark.py:75-81]().

### RoboDojo
* **Execution & Concurrency**: Drives Isaac Lab's native `EvalEnv` using `VectorStepBenchmark` (`task_exclusive=True`) [src/vla_eval/benchmarks/robodojo/benchmark.py:88-111](). Kit simulation apps and PhysX monitors run on a dedicated thread pool to prevent thread-affinity deadlocks during `close()` [src/vla_eval/benchmarks/robodojo/benchmark.py:64-73]().
* **Action Space**: Exposes a 14-D absolute joint action space corresponding to dual ARX-X5 arms and grippers [src/vla_eval/benchmarks/robodojo/README.md:58-64]().

Sources: [src/vla_eval/benchmarks/libero/benchmark.py:60-76](), [src/vla_eval/benchmarks/simpler/benchmark.py:17-25](), [src/vla_eval/benchmarks/robomme/benchmark.py:56-65](), [src/vla_eval/benchmarks/robodojo/benchmark.py:64-111]()

---

## 5. Episode Data Flow and Execution Sequence

The sequence below details the interaction between the orchestrator, benchmark adapter, and simulator during an evaluation episode.

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant B as StepBenchmarkAdapter
    participant S as SimulationEnvironment
    
    O->>B: start_episode(task)
    B->>S: reset(seed=...)
    S-->>B: raw_obs, info
    B->>B: make_obs(raw_obs)
    B-->>O: Observation (image, state, language)
    
    loop Step Iteration
        O->>B: apply_action(action)
        B->>S: step(action)
        S-->>B: obs, reward, terminated, truncated, info
        B->>B: check_success(info, success_mode)
        B-->>O: StepResult / Observation
    end
    
    O->>B: get_result()
    B-->>O: EpisodeResult (success, score, steps)
```
Sources: [src/vla_eval/benchmarks/base.py:30-100]()

---

## 6. Render Backend Management

Benchmarks support configurable render backends (`gpu` vs `cpu`) to accommodate single-GPU hardware constraints and prevent driver contention between simulation rendering and model inference [docs/render-backends.md:3-29]().

* **GPU Rendering (`gpu`)**: Uses native device APIs (EGL for MuJoCo/robosuite, native Vulkan for SAPIEN, hardware OpenGL for PyBullet).
* **CPU/Software Rendering (`cpu`)**: Switches context providers to pure-software alternatives such as OSMesa for MuJoCo, Mesa lavapipe for SAPIEN 2.2.2, and PyBullet's TinyRenderer [docs/render-backends.md:33-60]().

```yaml
# Example Benchmark Configuration with CPU Rendering
render: cpu
docker:
  image: "ghcr.io/allenai/vla-evaluation-harness-libero:latest"
  gpus: none
benchmarks:
  - name: "libero_spatial"
    tasks: ["all"]
    max_steps: 220
```
Sources: [docs/render-backends.md:14-17](), [tests/test_render.py:32-50]()

Sources: [src/vla_eval/benchmarks/base.py:1-110](), [src/vla_eval/benchmarks/libero/benchmark.py:57-115](), [src/vla_eval/benchmarks/simpler/benchmark.py:48-115](), [src/vla_eval/benchmarks/robomme/benchmark.py:49-156](), [src/vla_eval/benchmarks/robodojo/benchmark.py:88-144](), [docs/render-backends.md:1-122](), [tests/test_render.py:1-74]()

---

# Page: BEHAVIOR-1K Integration

# BEHAVIOR-1K Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/benchmarks/behavior1k/README.md](configs/benchmarks/behavior1k/README.md)
- [configs/benchmarks/behavior1k/demo_replay.yaml](configs/benchmarks/behavior1k/demo_replay.yaml)
- [configs/benchmarks/behavior1k/eval.yaml](configs/benchmarks/behavior1k/eval.yaml)
- [configs/model_servers/behavior1k/baseline.yaml](configs/model_servers/behavior1k/baseline.yaml)
- [configs/model_servers/behavior1k/demo_replay.yaml](configs/model_servers/behavior1k/demo_replay.yaml)
- [docker/Dockerfile.behavior1k](docker/Dockerfile.behavior1k)
- [docs/reproductions/behavior1k.md](docs/reproductions/behavior1k.md)
- [docs/reproductions/data/behavior1k_baseline_zero_action_turning_on_radio.json](docs/reproductions/data/behavior1k_baseline_zero_action_turning_on_radio.json)
- [docs/reproductions/data/behavior1k_demo_replay_turning_on_radio_inst1.json](docs/reproductions/data/behavior1k_demo_replay_turning_on_radio_inst1.json)
- [src/vla_eval/benchmarks/behavior1k/benchmark.py](src/vla_eval/benchmarks/behavior1k/benchmark.py)
- [src/vla_eval/benchmarks/behavior1k/tasks.jsonl](src/vla_eval/benchmarks/behavior1k/tasks.jsonl)
- [src/vla_eval/model_servers/behavior1k_baseline.py](src/vla_eval/model_servers/behavior1k_baseline.py)
- [src/vla_eval/model_servers/behavior1k_demo_replay.py](src/vla_eval/model_servers/behavior1k_demo_replay.py)
- [src/vla_eval/model_servers/mme_vla.py](src/vla_eval/model_servers/mme_vla.py)
- [src/vla_eval/model_servers/molmobot.py](src/vla_eval/model_servers/molmobot.py)

</details>



## Purpose and Scope
This section covers the technical implementation of the BEHAVIOR-1K benchmark adapter within the `vla-evaluation-harness`. BEHAVIOR-1K is a long-horizon household-activity benchmark built on OmniGibson and NVIDIA Isaac Sim [src/vla_eval/benchmarks/behavior1k/benchmark.py:1-4](). The harness implements the 2026 BEHAVIOR Challenge protocol (BEHAVIOR-1K v3.9.4, Isaac Sim 5.1.0, B100 tasks) [src/vla_eval/benchmarks/behavior1k/benchmark.py:6-9](). We detail the upstream `BatchedEvaluator` integration, the R1Pro 23-D action space, scoring via `q_score`, time-budget enforcement, built-in baseline servers (demo-replay and zero-action), and the containerized deployment environment.

Sources: [src/vla_eval/benchmarks/behavior1k/benchmark.py:1-4], [src/vla_eval/benchmarks/behavior1k/benchmark.py:6-9]

---

## 1. Adapter Architecture and Upstream Evaluator Integration

The benchmark adapter is implemented by `Behavior1KBenchmark`, which inherits from `StepBenchmark` [src/vla_eval/benchmarks/behavior1k/benchmark.py:43-64](). Rather than reimplementing environment logic, the harness reuses upstream OmniGibson’s evaluation engine (`omnigibson.eval.evaluator.BatchedEvaluator`) with a single logical environment (`num_envs=1`) per task [src/vla_eval/benchmarks/behavior1k/benchmark.py:6-8](). 

When an episode starts, `Behavior1KBenchmark` initializes or switches the `BatchedEvaluator` instance, triggering scene setup, task instance loading, robot resetting, and environment settlement via upstream's native routines [src/vla_eval/benchmarks/behavior1k/benchmark.py:67-70](). Because OmniGibson initializes the NVIDIA `SimulationApp` and reads configuration metadata at import time, heavy imports are deferred until the first episode execution [src/vla_eval/benchmarks/behavior1k/benchmark.py:72-75](). Furthermore, Isaac Sim runs on a dedicated worker thread to prevent blocking the orchestrator's asynchronous event loop [src/vla_eval/benchmarks/behavior1k/benchmark.py:76-78]().

```mermaid
graph TD
    Orchestrator["Orchestrator Node"] -->|WebSocket| HarnessClient["Behavior1KBenchmark"]
    subgraph "Code Entity Space (Container)"
        HarnessClient -->|"run_sync()"| SimWorker["Simulation Worker Thread"]
        SimWorker -->|Calls| BatchedEvaluator["omnigibson.eval.evaluator.BatchedEvaluator"]
        BatchedEvaluator -->|Executes| OmniGibsonEngine["OmniGibson / Isaac Sim 5.1"]
    end
    OmniGibsonEngine -->|Observation| HarnessClient
```
*Figure 1: Natural Language Space to Code Entity Space mapping for the BEHAVIOR-1K execution pipeline.*

Sources: [src/vla_eval/benchmarks/behavior1k/benchmark.py:6-8], [src/vla_eval/benchmarks/behavior1k/benchmark.py:43-64], [src/vla_eval/benchmarks/behavior1k/benchmark.py:67-78]

---

## 2. R1Pro Action Space and Observation Modalities

The benchmark evaluates the mobile manipulator **R1Pro** configured via upstream's robot specification (`omnigibson/eval/r1pro.yaml`) [src/vla_eval/benchmarks/behavior1k/benchmark.py:16-18](). 

### Action Space Structure
The model outputs a 23-dimensional continuous action vector (`R1PRO_ACTION_DIM = 23`) mapped as follows [src/vla_eval/benchmarks/behavior1k/benchmark.py:16-18]():
- `base[0:3]`: Holonomic base velocity (linear $x, y$, angular $\theta$).
- `torso[3:7]`: Torso joint positions.
- `left_arm[7:14]`: Left arm joint positions (7 DOF).
- `left_gripper[14:15]`: Left gripper joint position (normalized in $[-1, 1]$).
- `right_arm[15:22]`: Right arm joint positions (7 DOF).
- `right_gripper[22:23]`: Right gripper joint position (normalized in $[-1, 1]$).

### Observation Modalities and Wrappers
Camera inputs are managed via upstream environment wrappers (`env_wrapper`) [src/vla_eval/benchmarks/behavior1k/benchmark.py:19-20]():
- `omnigibson.eval.wrappers.DefaultWrapper`: Provides 224x224 RGB frames for standard tracking [src/vla_eval/benchmarks/behavior1k/benchmark.py:19-20]().
- `omnigibson.eval.wrappers.RGBDFullResWrapper`: Provides 720/480 resolution RGB and linear depth streams for the official RGB-D track [src/vla_eval/benchmarks/behavior1k/benchmark.py:19-20]().
- Camera roles (`CAMERA_ROLES`) include `head`, `left_wrist`, and `right_wrist` [src/vla_eval/benchmarks/behavior1k/benchmark.py:60]().

Sources: [src/vla_eval/benchmarks/behavior1k/benchmark.py:16-20], [src/vla_eval/benchmarks/behavior1k/benchmark.py:60]

---

## 3. Scoring, Metrics, and Time Budgets

Rollouts are evaluated using upstream metric collectors implemented in OmniGibson [src/vla_eval/benchmarks/behavior1k/benchmark.py:27-28]().

### Core Metrics
- **Binary Success**: Boolean indicating whether all goal conditions for the task were satisfied.
- **`q_score`**: The primary ranking metric. It measures the fraction of goal predicates newly satisfied (computed as the maximum over alternative goal options), reaching `1.0` upon complete task success [src/vla_eval/benchmarks/behavior1k/benchmark.py:27-28]().

### Time Budgets and Timeout Mechanics
Under the v3.9.4 challenge protocol, rollouts are bound by a wall-clock time budget scaled to $1.5\times$ the mean human-demonstration length per task (`max_steps` seconds) [src/vla_eval/benchmarks/behavior1k/benchmark.py:23-26]()):
1. **Free First Query**: The initial policy query establishing the episode warm-up is uncapped by the rollout timer (though bounded by `server.timeout`) [src/vla_eval/benchmarks/behavior1k/benchmark.py:24-25]().
2. **Wall-Clock Accounting**: Time is measured continuously starting from the first action return [src/vla_eval/benchmarks/behavior1k/benchmark.py:24-25](). Subsequent queries are individually capped at 600 seconds [src/vla_eval/benchmarks/behavior1k/benchmark.py:25-26]().
3. **Failure Reasons**: If a rollout exceeds its time budget, it receives a score of `0.0` along with an upstream `failure_reason` such as `group_time_budget_exceeded` or `policy_query_timeout` [docs/reproductions/behavior1k.md:43-49]().

```mermaid
graph TD
    StartEpisode["Behavior1KBenchmark.start_episode"] --> FirstQuery["First Policy Query (Free Warm-up)"]
    FirstQuery --> ActionStep["Step & Wall-Clock Timer Start"]
    ActionStep --> CheckBudget{"Time Budget Exceeded?"}
    CheckBudget -->|Yes| FailBudget["Record 0.0 q_score & failure_reason"]
    CheckBudget -->|No| CheckDone{"Task Complete / max_steps?"}
    CheckDone -->|No| ActionStep
    CheckDone -->|Yes| SuccessRecord["Record success & final q_score"]
```
*Figure 2: Natural Language Space to Code Entity Space mapping for episode time budget enforcement.*

Sources: [src/vla_eval/benchmarks/behavior1k/benchmark.py:23-28], [docs/reproductions/behavior1k.md:43-49]

---

## 4. Built-in Baselines (Demo-Replay and Zero-Action)

To validate harness wiring and simulator integrity without loading heavy VLA checkpoints, the harness provides two built-in model servers.

### Demo-Replay Server (`Behavior1KDemoReplayModelServer`)
Located in `src/vla_eval/model_servers/behavior1k_demo_replay.py`, this server reads recorded human-teleoperation trajectories from a local LeRobot v3.0 dataset (`behavior-1k/2026-challenge-demos`) and replays action vectors step-by-step [src/vla_eval/model_servers/behavior1k_demo_replay.py:19-28](). This verifies that success detectors and action spaces match upstream distributions [src/vla_eval/model_servers/behavior1k_demo_replay.py:24-28](). Overrun behavior (when trajectories exceed demonstration length) can be configured via `on_overrun` (`"hold"`, `"zero"`, or `"raise"`) [src/vla_eval/model_servers/behavior1k_demo_replay.py:60-64]().

### Zero-Action Baseline (`Behavior1KBaselineModelServer`)
Located in `src/vla_eval/model_servers/behavior1k_baseline.py`, this server mirrors upstream's `LocalPolicy` by returning a 23-D zero vector at every step [src/vla_eval/model_servers/behavior1k_baseline.py:17-21](). It provides a trivial smoke-test baseline to verify end-to-end communication over WebSockets [src/vla_eval/model_servers/behavior1k_baseline.py:22-25]().

Sources: [src/vla_eval/model_servers/behavior1k_baseline.py:17-25], [src/vla_eval/model_servers/behavior1k_demo_replay.py:19-28], [src/vla_eval/model_servers/behavior1k_demo_replay.py:60-64]

---

## 5. Container Packaging, Dockerfile, and Configuration

BEHAVIOR-1K evaluations run inside a heavily containerized environment due to NVIDIA Isaac Sim and OmniGibson dependencies [docker/Dockerfile.behavior1k:1-9]().

### Dockerfile Structure (`docker/Dockerfile.behavior1k`)
The container image is built on top of upstream's official release `stanfordvl/behavior:3.9.4` (pinned by digest) [docker/Dockerfile.behavior1k:11-14](). 
- **EULA Compliance**: The build process requires explicit opt-in via `--build-arg ACCEPT_NVIDIA_EULA=YES` to comply with the NVIDIA Omniverse and Isaac Sim EULAs [docker/Dockerfile.behavior1k:18-33]().
- **CUDA Symlinks**: Creates unversioned `libcuda.so` links to ensure compatibility with PyTorch/Triton compilation [docker/Dockerfile.behavior1k:35-40]().
- **Headless Runtime**: Sets environment variables such as `OMNIGIBSON_HEADLESS=1` and `OMNI_KIT_ACCEPT_EULA=YES` [docker/Dockerfile.behavior1k:43-46]().

### Asset Mounts and Configurations
OmniGibson reads dataset assets from `gm.DATA_PATH` (mapped to `/data` inside the container) [configs/benchmarks/behavior1k/eval.yaml:15-20](). Evaluation configurations (such as `configs/benchmarks/behavior1k/eval.yaml` and `configs/benchmarks/behavior1k/demo_replay.yaml`) mount host asset directories directly into `/data` as a writable volume to cache encrypted scene and object bundles [configs/benchmarks/behavior1k/eval.yaml:15-20]().

Sources: [docker/Dockerfile.behavior1k:1-46], [configs/benchmarks/behavior1k/eval.yaml:15-20]

---

# Page: Container Images for Benchmarks

# Container Images for Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [configs/README.md](configs/README.md)
- [configs/benchmarks/molmospaces/pick_and_place.yaml](configs/benchmarks/molmospaces/pick_and_place.yaml)
- [configs/model_servers/molmobot/_base.yaml](configs/model_servers/molmobot/_base.yaml)
- [docker/Dockerfile.base](docker/Dockerfile.base)
- [docker/Dockerfile.calvin](docker/Dockerfile.calvin)
- [docker/Dockerfile.kinetix](docker/Dockerfile.kinetix)
- [docker/Dockerfile.libero](docker/Dockerfile.libero)
- [docker/Dockerfile.libero_mem](docker/Dockerfile.libero_mem)
- [docker/Dockerfile.libero_plus](docker/Dockerfile.libero_plus)
- [docker/Dockerfile.libero_pro](docker/Dockerfile.libero_pro)
- [docker/Dockerfile.maniskill2](docker/Dockerfile.maniskill2)
- [docker/Dockerfile.mikasa_robo](docker/Dockerfile.mikasa_robo)
- [docker/Dockerfile.molmospaces](docker/Dockerfile.molmospaces)
- [docker/Dockerfile.robocasa](docker/Dockerfile.robocasa)
- [docker/Dockerfile.robocerebra](docker/Dockerfile.robocerebra)
- [docker/Dockerfile.robotwin](docker/Dockerfile.robotwin)
- [docker/Dockerfile.simpler](docker/Dockerfile.simpler)
- [docker/Dockerfile.simpler_xvla](docker/Dockerfile.simpler_xvla)
- [docker/Dockerfile.vlabench](docker/Dockerfile.vlabench)
- [docker/build.sh](docker/build.sh)
- [docker/push.sh](docker/push.sh)
- [docker/xvla_absolute_ee.patch](docker/xvla_absolute_ee.patch)
- [docker/xvla_sink_camera.patch](docker/xvla_sink_camera.patch)

</details>



The `vla-evaluation-harness` uses a decoupled containerized architecture to isolate diverse and conflicting benchmark dependencies. Each robotics simulator and benchmark suite runs inside its own dedicated Docker container image. This design guarantees that legacy Python versions (such as Python 3.8 for LIBERO or Python 3.11 for modern suites), specialized physics engines (MuJoCo, SAPIEN, PyBullet), and rendering backends (EGL/Vulkan/Mesa) do not conflict with each other or with the host model serving environment.

---

## 1. Overview and Container Architecture

All benchmark containers are built upon a common foundation layer (`docker/Dockerfile.base`) and package a specific conda environment, benchmark source code, and the evaluation harness entrypoint (`vla-eval`).

**Container Execution Topology**

```mermaid
graph TD
    subgraph "Host Environment"
        ORCH["Orchestrator (vla-eval run)"]
    end

    subgraph "Docker Container"
        EP["Entrypoint (conda run vla-eval)"]
        ENV["Conda Environment (Py3.8 / Py3.10 / Py3.11)"]
        SIM["Simulator / Physics (MuJoCo / SAPIEN)"]
        BENCH["Benchmark Adapter (src/vla_eval/benchmarks/)"]
        
        EP --> BENCH
        BENCH --> SIM
        BENCH -.-> |"WebSocket / msgpack"| MS["Model Server"]
    end

    ORCH --> |"docker run"| EP
```
Sources: [docker/Dockerfile.base:1-59](), [docker/Dockerfile.libero:1-49](), [docker/Dockerfile.simpler:1-70]()

---

## 2. Base Image (`docker/Dockerfile.base`)

The foundation for all benchmark images is defined in `docker/Dockerfile.base`. It provides the shared runtime primitives required for hardware-accelerated simulation and fast dependency resolution:

*   **CUDA Runtime**: Uses `nvidia/cuda:12.1.1-runtime-ubuntu22.04` to support GPU-accelerated rendering and policy execution `[docker/Dockerfile.base:5]`.
*   **Headless Rendering**: Configures environment variables for EGL and Vulkan (`PYOPENGL_PLATFORM=egl`, `EGL_PLATFORM=device`, `MUJOCO_GL=egl`) to enable headless GPU rendering inside containers without a display server `[docker/Dockerfile.base:9-15]`.
*   **Miniforge**: Installs lightweight `miniforge` under `/opt/conda` for conda environment management `[docker/Dockerfile.base:43-50]`.
*   **Fast Package Installer (`uv`)**: Embeds `uv` from the official release and pins a global newer-version exclusion policy via `/etc/uv/uv.toml` (`UV_EXCLUDE_NEWER`) to guarantee reproducible builds across simulator stacks `[docker/Dockerfile.base:52-57]`.

Sources: [docker/Dockerfile.base:1-59]()

---

## 3. Per-Benchmark Dockerfiles and Simulators

Each benchmark has a tailored `Dockerfile.<benchmark>` that configures its specific Python version, simulator dependencies, and prepackaged assets.

| Benchmark Suite | Base Python | Simulator / Engine | Key Image Features |
| :--- | :--- | :--- | :--- |
| **LIBERO** | Python 3.11 | MuJoCo 3.2.3 | CPU-only PyTorch, pre-configured `/root/.libero/config.yaml` `[docker/Dockerfile.libero:1-50]` |
| **LIBERO-Plus** | Python 3.11 | MuJoCo 3.2.3 | ImageMagick/Wand system libraries, ~6.4GB dataset assets from Hugging Face `[docker/Dockerfile.libero_plus:1-76]` |
| **LIBERO-Mem** | Python 3.11 | MuJoCo 3.2.3 | Bundled robomimic/robosuite memory forks, pre-generated init states `[docker/Dockerfile.libero_mem:1-54]` |
| **SimplerEnv** | Python 3.11 | SAPIEN 2.2.2 | Isolated Lavapipe Vulkan (`mesa-lavapipe`), ManiSkill2_real2sim `[docker/Dockerfile.simpler:1-71]` |
| **ManiSkill2** | Python 3.11 | SAPIEN 2.2.2 | Pre-downloaded YCB, EGAD, and pick_clutter assets embedded in image `[docker/Dockerfile.maniskill2:1-53]` |
| **RoboTwin** | Python 3.11 | SAPIEN 3 + CuRobo | Built-in CUDA 12.6 `nvcc`, compiled CuRobo motion planner extensions `[docker/Dockerfile.robotwin:1-106]` |
| **VLABench** | Python 3.11 | MuJoCo 3.2.2 | RRT motion planning algorithms, Google Drive asset fallback cache `[docker/Dockerfile.vlabench:1-74]` |

Sources: [docker/Dockerfile.libero:1-49](), [docker/Dockerfile.libero_plus:1-75](), [docker/Dockerfile.libero_mem:1-53](), [docker/Dockerfile.simpler:1-70](), [docker/Dockerfile.maniskill2:1-52](), [docker/Dockerfile.robotwin:1-105](), [docker/Dockerfile.vlabench:1-73]()

---

## 4. Patches and Upstream Fixes

Certain evaluation setups require direct modifications to upstream simulator repositories to support specific vision-language-action (VLA) embodiment requirements or fix compatibility bugs. 

For example, `docker/Dockerfile.simpler_xvla` builds upon the SimplerEnv image and applies specialized patches for X-VLA evaluation:
1.  **Absolute EE Controller**: Applies `docker/xvla_absolute_ee.patch` to switch WidowX and Google Robot configurations to absolute end-effector pose control (`use_delta=False`) with Euler rotation interpretation `[docker/Dockerfile.simpler_xvla:11-15]`.
2.  **Camera Alignment**: Executes `docker/xvla_sink_camera.py` to align the sink camera viewpoint with the Bridge dataset for the eggplant task `[docker/Dockerfile.simpler_xvla:17-20]`.
3.  **Config Resilience**: Patches prepackaged environment defaults using `kwargs.setdefault` to ensure user-specified control mode overrides are preserved `[docker/Dockerfile.simpler_xvla:35-42]`.

```mermaid
graph LR
    BASE["simpler:latest image"] --> PATCH1["Apply xvla_absolute_ee.patch"]
    PATCH1 --> PATCH2["Run xvla_sink_camera.py"]
    PATCH2 --> PATCH3["Patch prepackaged defaults & kwargs"]
    PATCH3 --> OUT["simpler_xvla target image"]
```
Sources: [docker/Dockerfile.simpler_simpler_xvla:1-43](), [docker/Dockerfile.simpler_xvla:1-42]()

---

## 5. Asset Management and Initialization Data

Downloading large simulation assets or generating initial states at runtime can introduce network bottlenecks or timeout failures. The container images mitigate this through pre-packaging:

*   **Pre-Generated Init States**: `LIBERO-Mem` requires initial state files that take over 40 minutes to compute via MuJoCo rollouts. These are pre-generated and copied directly into the image filesystem at `docker/init_states/libero_mem/` during the build step `[docker/Dockerfile.libero_mem:40-42]`.
*   **Embedded Assets**: Images like `maniskill2` download YCB and EGAD benchmark assets directly into `/workspace/data` during `docker build`, falling back to multi-stage build caches if upstream servers experience downtime `[docker/Dockerfile.maniskill2:32-40]`.

Sources: [docker/Dockerfile.libero_mem:40-42](), [docker/Dockerfile.maniskill2:32-40]()

---

## 6. Build and Push Automation (`build.sh` & `push.sh`)

Local compilation and registry management are orchestrated via helper scripts located in the `docker/` directory.

### Build Automation (`docker/build.sh`)
The `docker/build.sh` script manages building individual benchmark containers or the entire suite with configurable tags and license acceptances `[docker/build.sh:1-137]`:
*   **Dynamic Versioning**: Automatically derives the harness version string using `hatch` for PEP 440 compliance `[docker/build.sh:49-55]`.
*   **EULA Gated Images**: Benchmarks containing proprietary redistributable binaries (such as `behavior1k` and `robodojo`, which bundle NVIDIA Omniverse components) require explicit CLI opt-in flags (`--accept-license behavior1k`) `[docker/build.sh:36-42, 91-99]`.

### Push and Registry Management (`docker/push.sh`)
Images are tagged for the GitHub Container Registry (`ghcr.io/allenai/vla-evaluation-harness`) `[docker/push.sh:1-92]`:
*   **Non-Redistributable Exclusion**: The `push.sh` script enforces safety checks (`NO_REDIST`), refusing to push license-restricted images (`behavior1k`, `robodojo`) to public registries while allowing local builds `[docker/push.sh:41-63]`.
*   **Tagging Strategy**: Supports versioned tags (e.g., `:0.1.0`) alongside automatic `:latest` pointer updates `[docker/push.sh:5-7, 78-83]`.

### The `.dockerignore` Strategy
To keep build contexts minimal and prevent unnecessary local artifacts from invalidating Docker cache layers, root-level builds utilize a strict `.dockerignore` whitelist/blacklist policy that excludes test caches, documentation, and local evaluation result databases.

Sources: [docker/build.sh:1-136](), [docker/push.sh:1-92]()

---

# Page: CLI and Execution Orchestration

# CLI and Execution Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [src/vla_eval/cli/_console.py](src/vla_eval/cli/_console.py)
- [src/vla_eval/cli/main.py](src/vla_eval/cli/main.py)
- [src/vla_eval/cli/smoke.py](src/vla_eval/cli/smoke.py)

</details>



The purpose of this section is to provide a high-level overview of the `vla-eval` command-line interface and execution orchestration subsystem. The CLI serves as the primary operational gateway for the harness, handling configuration parsing, container runtime dispatch, sharded execution, smoke testing, and results export. 

For deep technical details, refer to the child pages linked below.

Sources: [src/vla_eval/cli/main.py:1-30]()

---

### Command Dispatch and Core Actions (`run`, `serve`, `export`, `test`)

The `vla-eval` CLI provides several core subcommands implemented in `src/vla_eval/cli/main.py` [src/vla_eval/cli/main.py:1-24]() to manage the evaluation lifecycle. The `cmd_run` function handles configuration resolution, environment overrides, render mode selection, and in-container detection before invoking the `Orchestrator` [src/vla_eval/cli/main.py:97-175](). The `serve` subcommand delegates to `uv` to spin up model server environments, while `export` packages SQLite recording data into portable JSONL or JSON formats.

For full details on command workflows, console helpers, and argument resolution, see [run, serve and export Commands](#5.1).

```mermaid
graph TD
    subcode["Code Entity Space"]
    CLI["cli/main.py"] -->|"invokes"| CmdRun["cmd_run()"]
    CLI -->|"invokes"| CmdServe["cmd_serve()"]
    CLI -->|"invokes"| CmdExport["cmd_export()"]
    CmdRun -->|"resolves"| LoadConfig["_load_config()"]
    CmdRun -->|"dispatches"| RunContainer["_run_in_container()"]
    CmdRun -->|"or runs locally"| Orch["Orchestrator"]

    style CLI fill:none,stroke:#000,stroke-width:2px
    style CmdRun fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: CLI command dispatch flow linking user inputs to execution code entities.*

Sources: [src/vla_eval/cli/main.py:1-175]()

---

### Container Runtimes: Docker and Charliecloud

By default, benchmark execution is encapsulated inside container runtimes to guarantee reproducibility across heterogeneous hardware clusters. The orchestration layer checks for container runtime availability (`Docker` or `Charliecloud`), handles image pulls or local builds with mirror fallbacks, and mounts necessary volumes and configuration files [src/vla_eval/cli/_docker.py:1-35](). Furthermore, `docker_resources` partitions available CPU cores and GPU devices to isolate concurrent shards and prevent resource starvation.

For complete coverage of runtime dispatch, unprivileged `ch-run` execution, SquashFS support, and resource locking, see [Container Runtimes: Docker and Charliecloud](#5.2).

Sources: [src/vla_eval/cli/_docker.py:1-40](), [src/vla_eval/cli/main.py:170-176]()

---

### Smoke Testing (`vla-eval test`)

Before launching large-scale parallel evaluation jobs, `vla-eval test` provides a rapid verification suite across three categories: `validate`, `server`, and `benchmark`. Smoke tests are dynamically discovered by scanning `README.md` YAML frontmatter (`smoke_config`) across configuration directories (`configs/benchmarks/` and `configs/model_servers/`) [src/vla_eval/cli/smoke.py:84-134](). The harness uses lightweight test doubles such as `_StubBenchmark` and echo server implementations to execute parallel, GPU-aware prerequisite checks [src/vla_eval/cli/smoke.py:1-30]().

For detailed information on test discovery, categories, and execution mechanics, see [Smoke Testing (vla-eval test)](#5.3).

```mermaid
graph TD
    subcode["Code Entity Space"]
    SmokeCLI["cli/smoke.py"] -->|"discovers"| DiscoverReg["_discover_registry()"]
    DiscoverReg -->|"reads frontmatter"| ReadMe["README.md"]
    SmokeCLI -->|"builds tests"| DiscoverVal["discover_validate_tests()"]
    SmokeCLI -->|"builds tests"| DiscoverSrv["discover_server_tests()"]
    SmokeCLI -->|"builds tests"| DiscoverBench["discover_benchmark_tests()"]
    DiscoverVal -->|"returns"| SmokeTestClass["SmokeTest"]

    style SmokeCLI fill:none,stroke:#000,stroke-width:2px
    style SmokeTestClass fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Smoke testing architecture and configuration discovery pathways.*

Sources: [src/vla_eval/cli/smoke.py:40-134](), [src/vla_eval/cli/smoke.py:150-192]()

---

### Performance Tuning: Sharding and Batching

Maximizing evaluation throughput requires balancing the benchmark demand curve $\lambda(N)$ against the model server supply curve $\mu(B)$. The harness employs dedicated experimental scripts (`bench_demand.py` and `bench_supply.py`) to profile these dynamics. Operators can tune parameters such as `num_shards`, `max_batch_size`, and `max_wait_time`, or enable throughput modes and thread pinning to optimize hardware saturation.

For quantitative methodologies and guidelines on tuning these curves, see [Performance Tuning: Sharding and Batching](#5.4).

Sources: [README.md:33-34](), [src/vla_eval/cli/main.py:118-146]()

---

# Page: run, serve and export Commands

# run, serve and export Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/python-api.md](docs/python-api.md)
- [pyproject.toml](pyproject.toml)
- [scripts/run_sharded.sh](scripts/run_sharded.sh)
- [src/vla_eval/api.py](src/vla_eval/api.py)
- [src/vla_eval/cli/main.py](src/vla_eval/cli/main.py)
- [src/vla_eval/cli/smoke.py](src/vla_eval/cli/smoke.py)
- [src/vla_eval/model_servers/predict.py](src/vla_eval/model_servers/predict.py)
- [src/vla_eval/model_servers/serve.py](src/vla_eval/model_servers/serve.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_cli_benchmark_overrides.py](tests/test_cli_benchmark_overrides.py)
- [tests/test_cli_export.py](tests/test_cli_export.py)
- [tests/test_run_sharded.py](tests/test_run_sharded.py)
- [tests/test_tuning_benchmarks.py](tests/test_tuning_benchmarks.py)

</details>



## Purpose and Scope
This page details the implementation and execution flow of the primary `vla-eval` CLI subcommands: `run`, `serve`, and `export`. It covers configuration resolution, dotlist parameter overrides, render backend selection, in-container detection via Docker/Charliecloud runtimes, SQLite-based recording export, sharding validation, and Rich-based console output helpers.

---

## cmd_run: Orchestration and Configuration Flow

The `run` subcommand initializes and executes an evaluation job based on a YAML configuration file. 

### Configuration Resolution and Overrides
When `vla-eval run` is called, it loads the YAML configuration via `_load_config` [src/vla_eval/cli/main.py:99](). It processes command-line overrides such as server URL (`server.url`) [src/vla_eval/cli/main.py:102-105]() and output directory (`output_dir`) [src/vla_eval/cli/main.py:106-110](). 

Benchmark-level overrides are parsed via `_dotlist_to_dict` and applied via `_apply_benchmark_overrides` [src/vla_eval/cli/main.py:58-82](). Video recording flags are handled dynamically via `_apply_record_video_override` [src/vla_eval/cli/main.py:84-95]().

```mermaid
graph TD
    A["vla-eval run"] --> B["_load_config(args.config)"]
    B --> C["_apply_benchmark_overrides()"]
    C --> D["_resolve_render_mode()"]
    D --> E{"_inside_docker()?"}
    E -- "No" --> F["_run_in_container()"]
    E -- "Yes" --> G["Orchestrator.run()"]

    style A fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Sources: [src/vla_eval/cli/main.py:97-117](), [src/vla_eval/cli/main.py:158-172]()*

### Render Backend Selection
The render mode is resolved using `_resolve_render_mode` and checked for support via `_check_render_support` [src/vla_eval/cli/main.py:25-29](). This determines whether the benchmarks will use GPU hardware acceleration or CPU software rendering.

### In-Container Detection
The harness checks whether it is already executing inside an isolated container via `_inside_docker()` [src/vla_eval/cli/main.py:19]() to prevent recursive container nesting unless explicitly overridden or handled.

Sources: [src/vla_eval/cli/main.py:97-176]()

---

## Sharding Flags and Validation

The harness supports scaling across multiple parallel instances using sharding parameters:
* `--shard-id`: The zero-indexed identifier for the current process shard [src/vla_eval/cli/main.py:118]().
* `--num-shards`: The total number of shards dividing the work queue [src/vla_eval/cli/main.py:119]().

The CLI validates these arguments to ensure consistency [src/vla_eval/cli/main.py:135-146]():
```python
if (shard_id is None) != (num_shards is None):
    ...
if num_shards is not None:
    if num_shards < 1:
        ...
    if shard_id < 0 or shard_id >= num_shards:
        ...
```
Wrapper orchestration scripts like `scripts/run_sharded.sh` spawn multiple shards in parallel and handle automatic restarts on non-fatal failures up to a configured threshold (`$VLA_EVAL_SHARD_RESTARTS`) [scripts/run_sharded.sh:109-121]().

Sources: [src/vla_eval/cli/main.py:118-146](), [scripts/run_sharded.sh:109-121]()

---

## cmd_export: Materializing SQLite Recordings

The `export` subcommand processes evaluation SQLite databases (`recording-<eval_id>.sqlite`), extracting step rows and episode metrics into JSONL files and aggregate JSON summaries [tests/test_cli_export.py:66-68]().

`cmd_export` reads evaluation metadata from the database store [tests/test_cli_export.py:16-18](), instantiates reporting trackers (such as Weights & Biases) if configured [tests/test_cli_export.py:60-64](), and delegates processing to `export_eval` or `export_db`. If a shard was terminated prematurely, export flags unfinished queue items as partial and reports warnings via log handlers [tests/test_cli_export.py:142-159]().

Sources: [src/vla_eval/cli/main.py]() (cmd_export implementation), [tests/test_cli_export.py:38-73]()

---

## cmd_serve: Model Server Delegation

The `serve` command launches standalone model servers. While evaluation runners manage containers, `serve` coordinates direct model execution, accepting arguments like host, port, and model paths, often integrating with PEP 723 `uv` execution workflows.

Sources: [src/vla_eval/model_servers/serve.py:1-16]()

---

## Console Output Helpers

The CLI uses Rich console helpers (`_stderr_console`) to print styled, color-free error messages and progress logs to standard error, ensuring structured diagnostic output [src/vla_eval/cli/main.py:15]():

```python
_stderr_console().print("[red]ERROR: --record-video cannot be used with --no-save[/red]")
```

Sources: [src/vla_eval/cli/main.py:15](), [src/vla_eval/cli/main.py:115]()

---

## Command Execution Architecture

```mermaid
graph TD
    subgraph "CLI Entrypoint"
        A["vla_eval.cli.main:main()"] --> B{"Command?"}
        B -->|run| C["cmd_run()"]
        B -->|serve| D["cmd_serve()"]
        B -->|export| E["cmd_export()"]
    end

    subgraph "Execution Subsystems"
        C --> F["vla_eval.cli.config_loader:load_config()"]
        C --> G["vla_eval.orchestrator:Orchestrator"]
        E --> H["vla_eval.recording:RecordingStore"]
        E --> I["vla_eval.results.export:export_eval"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Sources: [src/vla_eval/cli/main.py:97-120](), [tests/test_cli_export.py:66]*

---

# Page: Container Runtimes: Docker and Charliecloud

# Container Runtimes: Docker and Charliecloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/runtimes.md](docs/runtimes.md)
- [src/vla_eval/cli/_charliecloud.py](src/vla_eval/cli/_charliecloud.py)
- [src/vla_eval/cli/_docker.py](src/vla_eval/cli/_docker.py)
- [src/vla_eval/config.py](src/vla_eval/config.py)
- [src/vla_eval/docker_resources.py](src/vla_eval/docker_resources.py)
- [tests/test_bench_demand.py](tests/test_bench_demand.py)
- [tests/test_charliecloud.py](tests/test_charliecloud.py)
- [tests/test_docker_pull_mirror.py](tests/test_docker_pull_mirror.py)
- [tests/test_docker_resources.py](tests/test_docker_resources.py)

</details>



## Purpose and Scope

Benchmark environments in `vla-evaluation-harness` execute inside pinned Open Container Initiative (OCI) images to isolate simulator dependencies, GPU drivers, and Python versions. The harness supports two distinct container runtimes: **Docker** (the default daemon-based runtime) and **Charliecloud** (an unprivileged, daemonless container solution suited for high-performance computing clusters). 

This page details the implementation of container runtime resolution, Docker image management with registry mirror fallback, volume remapping, Charliecloud's unprivileged `ch-run` execution flow, SquashFS compression, runtime driver injection, storage locking, and fine-grained CPU/GPU partitioning via `docker_resources`.

Sources: `docs/runtimes.md` [], `src/vla_eval/config.py` [], `src/vla_eval/cli/_docker.py` [], `src/vla_eval.cli._charliecloud` []

---

## Container Runtime Resolution and Dispatch

When the user initiates an evaluation via the CLI, the harness checks whether execution should be dispatched into a container. Runtime selection follows a strict precedence ladder: explicit CLI flags (`--runtime`), environment variables (`$VLA_EVAL_RUNTIME`), YAML configuration keys (`docker.runtime`), falling back to `docker` [src/vla_eval/cli/_docker.py:116-122]().

```mermaid
graph TD
    A["CLI Command: vla-eval run"] --> B["resolve_runtime config, override"]
    B --> C{"Override provided or $VLA_EVAL_RUNTIME set?"}
    C -->|Yes| D["Use override / environment value"]
    C -->|No| E["Check docker.runtime in config.yaml"]
    E --> F["Default to 'docker'"]
    D --> G{"Runtime == 'charliecloud'?"}
    F --> G
    E --> G
    G -->|Yes| H["Dispatch to cli._charliecloud.ensure_image_dir"]
    G -->|No| I["Dispatch to cli._docker.ensure_image_local"]

    subgraph Code Entity Space
        B["resolve_runtime src/vla_eval/cli/_docker.py"]
        H["ensure_image_dir src/vla_eval/cli/_charliecloud.py"]
        I["ensure_image_local src/vla_eval/cli/_docker.py"]
    end
```
*Diagram 1: Container runtime resolution and dispatch routing from natural language space to code entities.*

Sources: `src/vla_eval/cli/_docker.py` [116-122](), `src/vla_eval/cli/_charliecloud.py` [126-167]()

---

## Docker Runtime Implementation

### Daemon Checks & Local Image Inspection
Before executing any container operations, the Docker runtime verifies that the Docker daemon is active by executing `docker info` [src/vla_eval/cli/_docker.py:43-50](). If the daemon is unreachable, the orchestrator prints a diagnostic error message and exits with status `1`. Local presence of a benchmark image is verified using `docker image inspect` [src/vla_eval/cli/_docker.py:52-55]().

### Image Building & Pulling with Public Mirror Fallback
If an image is missing locally, `ensure_image_local` checks whether a build context is defined in the configuration (`docker.build`) [src/vla_eval/config.py:81-107](). If so, it invokes `docker build` using the specified Dockerfile and context path [src/vla_eval/cli/_docker.py:57-64](). 

If no build configuration is present, the harness attempts a `docker pull` [src/vla_eval/cli/_docker.py:92-94](). To handle restricted images in institutional registries (such as Allen AI private GitHub Container Registry paths), the harness implements an automatic fallback to public mirrors defined in `_REGISTRY_MIRRORS` [src/vla_eval/cli/_docker.py:19-21](). If the primary pull fails, it retries against the public mirror and retags the image locally [src/vla_eval/cli/_docker.py:95-102]().

```mermaid
graph TD
    A["ensure_image_local docker, image, build"] --> B{"Image exists locally?"}
    B -->|Yes| C["Return successfully"]
    B -->|No| D{"docker.build config present?"}
    D -->|Yes| E["build_image src/vla_eval/cli/_docker.py"]
    D -->|No| F["docker pull primary image"]
    E --> G{"Build success?"}
    G -->|No| H["sys.exit 1"]
    F --> I{"Pull success?"}
    I -->|Yes| C
    I -->|No| J{"Image in _REGISTRY_MIRRORS?"}
    J -->|Yes| K["docker pull mirror image"]
    K --> L["docker tag mirror image"]
    J -->|No| H
    L --> C
```
*Diagram 2: Docker image verification, building, and registry mirror fallback flow.*

Sources: `src/vla_eval/cli/_docker.py` [43-104](), `src/vla_eval/config.py` [81-107]()

### Volume and Config Remapping (`prepare_container_config`)
To pass configuration parameters safely into containers without exposing host paths incorrectly, `prepare_container_config` serializes the runtime configuration into a temporary YAML file mounted at `/etc/vla-eval.yaml` [src/vla_eval.cli._docker:109](). It rewrites `output_dir` paths to point to `/workspace/results` inside the container [src/vla_eval/cli/_docker.py:130-134](). Furthermore, benchmark recording output directories (`recording.output_dir`) are dynamically remapped relative to the evaluated output root [src/vla_eval/cli/_docker.py:135-152]().

Sources: `src/vla_eval/cli/_docker.py` [125-162]()

---

## Charliecloud Runtime Implementation

Charliecloud provides container execution without requiring a root daemon or privileged setup, relying instead on unprivileged Linux user namespaces (`unshare -Ur true` must succeed) [docs/runtimes.md:8]().

### Unprivileged Namespace and Tool Discovery
The Charliecloud workflow depends on helper utilities (`ch-image`, `ch-run`, `ch-convert`, `ch-fromhost`) [src/vla_eval/cli/_charliecloud.py:23](). `find_tools()` inspects the system `PATH` via `shutil.which` and exits with an installation hint if any tool is missing [src/vla_eval/cli/_charliecloud.py:31-40]().

### Storage Locking & Sidecar Locks
Because multiple concurrent evaluation shards may attempt to pull or convert the same image simultaneously, image preparation is strictly serialized. Charliecloud uses a dedicated sidecar lock file named `<storage>.vla-eval-lock`, opened with exclusive `fcntl.flock` semantics [src/vla_eval/cli/_charliecloud.py:109-124](). This ensures that image exports and driver injections do not race across parallel processes.

### Image Preparation, Export, and Driver Injection
`ensure_image_dir()` manages the full Charliecloud image lifecycle:
1. Pulls the image using `ch-image pull` [src/vla_eval/cli._charliecloud.py:135-139]()
2. Exports the image filesystem into a directory format using `ch-convert` [src/vla_eval/cli/_charliecloud.py:129]()
3. When GPU acceleration is requested, it invokes `ch-fromhost --nvidia` to inject host GPU libraries and driver dependencies into the container export [docs/runtimes.md:11]().
4. Caches the final image directory under `~/.cache/vla-eval/charliecloud/` keyed by image name and host driver version [docs/runtimes.md:14]().

Sources: `src/vla_eval/cli/_charliecloud.py` [31-167](), `docs/runtimes.md` [8-29]()

### SquashFS Support and Mounting Flow
To reduce inode consumption and metadata traffic on shared cluster filesystems, Charliecloud exports can be compressed into read-only SquashFS archives (`.sqfs`) [docs/runtimes.md:31-38](). 
- The `auto` format selection checks for `mksquashfs`, `/dev/fuse`, and SquashFS mounting tools (`squashfuse_ll` or `squashfuse`) [src/vla_eval/cli/_charliecloud.py:66-89]().
- During execution, each run mounts its own read-only view using `squashfuse` and unmounts upon exit [docs/runtimes.md:42]().

Sources: `src/vla_eval/cli/_charliecloud.py` [51-89](), `docs/runtimes.md` [31-46]()

### `ch-run` Command Construction
`build_ch_run_cmd()` assembles the argument list for `ch-run` [src/vla_eval/cli/_charliecloud.py:51-90](). It configures environment isolation (`--unset-env=*`, `--set-env`), working directories (`--cd`), volume bind mounts (`-b`), and maps evaluation configuration files and result paths into the container [src/vla_eval/cli/_charliecloud.py:51-90]().

Sources: `src/vla_eval/cli/_charliecloud.py` [51-90](), `tests/test_charliecloud.py` [51-90]()

---

## CPU and GPU Partitioning (`docker_resources`)

When running sharded evaluations across parallel worker containers, resource contention is prevented by partitioning host CPUs and assigning discrete GPUs to each shard.

### Sharded Resource Allocation
`shard_docker_flags()` calculates resource constraints for a specific `shard_id` out of `num_shards` [src/vla_eval/docker_resources.py:173-190]():
- **CPUs**: CPU specifications (e.g., `docker.cpus: "0-31"`) are parsed into individual integer lists and evenly distributed across shards using contiguous ranges formatted via `_format_cpuset()` [src/vla_eval/docker_resources.py:31-64, 173-190](). Each container receives a `--cpuset-cpus` flag and an `OMP_NUM_THREADS` environment variable restriction.
- **GPUs**: GPU device IDs are discovered dynamically via `_detect_gpu_ids()` (supporting both NVIDIA and AMD ROCm runtimes) [src/vla_eval/docker_resources.py:106-111](). Shards receive round-robin assigned GPU indices via `--gpus` (Docker) or `CUDA_VISIBLE_DEVICES` / `HIP_VISIBLE_DEVICES` environment variables [docs/runtimes.md:11](). Setting `docker.gpus: "none"` explicitly suppresses all device exposure and injects `NVIDIA_VISIBLE_DEVICES=void` [src/vla_eval/docker_resources.py:20-25, 129-136]().

```table
| Runtime | GPU Spec Config (`docker.gpus`) | Generated Container Flag / Environment |
|---|---|---|
| NVIDIA | `null` or `"all"` | `--gpus all` |
| NVIDIA | `"0,1"` (Shard 0 of 2) | `--gpus device=0` + `CUDA_VISIBLE_DEVICES=0` |
| NVIDIA | `"none"` | `-e NVIDIA_VISIBLE_DEVICES=void` (No device flags) |
| ROCm | `"all"` | `--device=/dev/kfd --device=/dev/dri --group-add video` |
| ROCm | `"1"` | `--device=/dev/kfd --device=/dev/dri --group-add video -e HIP_VISIBLE_DEVICES=1` |
```

Sources: `src/vla_eval/docker_resources.py` [1-220](), `tests/test_docker_resources.py` [1-179]()

---

## Sources

- `src/vla_eval/config.py` []
- `src/vla_eval/cli/_docker.py` []
- `src/vla_eval/cli/_charliecloud.py` []
- `src/vla_eval/docker_resources.py` []
- `docs/runtimes.md` []
- `tests/test_charliecloud.py` []
- `tests/test_docker_resources.py` []
- `tests/test_docker_pull_mirror.py` []

---

# Page: Smoke Testing (vla-eval test)

# Smoke Testing (vla-eval test)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [src/vla_eval/cli/main.py](src/vla_eval/cli/main.py)
- [src/vla_eval/cli/smoke.py](src/vla_eval/cli/smoke.py)
- [tests/conftest.py](tests/conftest.py)

</details>



The `vla-eval test` command provides a robust suite of smoke tests designed to verify the integrity of the evaluation harness, its configurations, model server scripts, and benchmark Docker images [src/vla_eval/cli/smoke.py:1-6](). Unlike the standard evaluation pipeline which orchestrates full-scale runs across multiple episodes, the smoke test infrastructure is fully self-contained and focuses on rapid component validation using lightweight test doubles and rigorous prerequisite checks [src/vla_eval/cli/smoke.py:1-6]().

## Overview of Smoke Test Categories and Discovery

The smoke testing suite is categorized into three primary layers, ensuring configuration validity, server script health, and container operability:

| Category | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| **Validate** | Verifies that benchmark and evaluation YAML configurations are syntactically correct and loadable [src/vla_eval/cli/smoke.py:150-158](). | Uses `discover_validate_tests()` to scan config trees and validate schemas [src/vla_eval/cli/smoke.py:150-158](). |
| **Server** | Verifies that a model server's `uv` script boots, initializes weights, and establishes a handshake [src/vla_eval/cli/smoke.py:181-190](). | Uses `_run_server_test_impl()` paired with a `_StubBenchmark` test double [src/vla_eval/cli/smoke.py:445-484](). |
| **Benchmark** | Verifies that a benchmark Docker image pulls correctly and executes a single episode [src/vla_eval/cli/smoke.py:192-205](). | Uses `_run_benchmark_test_impl()` paired with an `_EchoModelServer` test double [src/vla_eval/cli/smoke.py:537-561](). |

Smoke tests for benchmarks and model servers are automatically discovered via YAML frontmatter embedded within directory `README.md` files [src/vla_eval/cli/smoke.py:84-130](). The helper function `_discover_registry()` scans `configs/benchmarks/*/README.md` and `configs/model_servers/*/README.md` for a `smoke_config` key, which specifies either a single YAML filename or a mapping of test names to config files [src/vla_eval/cli/smoke.py:84-130]().

Sources: [src/vla_eval/cli/smoke.py:40-56](), [src/vla_eval/cli/smoke.py:84-130](), [src/vla_eval/cli/smoke.py:150-158]()

## Data Structures and Registries

Smoke test execution is powered by centralized registry dictionaries and structured dataclasses defined in `src/vla_eval/cli/smoke.py` [src/vla_eval/cli/smoke.py:39-56]().

### Registries
- **`SERVER_REGISTRY`**: A mapping of model server identifiers to their respective YAML configuration paths discovered via frontmatter [src/vla_eval/cli/smoke.py:133-134]().
- **`BENCHMARK_REGISTRY`**: A mapping of benchmark identifiers to their respective configuration paths [src/vla_eval/cli/smoke.py:132-132]().

### Data Classes
- **`SmokeTest`**: Encapsulates test metadata, storing `category`, `name`, `config_path`, `description`, and the target Docker `image` string [src/vla_eval/cli/smoke.py:39-47]().
- **`SmokeResult`**: Captures execution outcomes, including `status` (`pass`, `fail`, `skip`), execution `duration`, error `message`, and captured `stderr` logs for debugging failed runs [src/vla_eval/cli/smoke.py:48-55]().

Sources: [src/vla_eval/cli/smoke.py:39-56](), [src/vla_eval/cli/smoke.py:132-134]()

## Test Doubles and Isolation

To test complex components in isolation without requiring full simulation assets or heavy GPU hardware during unit/smoke phases, the harness relies on two primary test doubles.

### `_EchoModelServer`
This test double implements the `ModelServer` protocol and responds to observation steps by echoing zero or constant-multiplier actions [src/vla_eval/cli/smoke.py:537-561](). It is used during **Benchmark** smoke tests to validate containerized benchmark communication [src/vla_eval/cli/smoke.py:537-561]().

### `_StubBenchmark`
This test double implements the `Benchmark` ABC, supplying mock steps and observations [src/vla_eval/cli/smoke.py:445-484](). It is used during **Server** smoke tests to verify that model server scripts can accept observation payloads and output valid action arrays [src/vla_eval/cli/smoke.py:445-484]().

### Component Isolation Architecture

The following diagram maps natural language testing concepts to code entities involved in smoke test isolation:

"Smoke Test Component Isolation"
```mermaid
graph TD
    subgraph "ServerSmokeTest"
        A["SmokeTestRunner"] --> B["_run_server_test_impl"]
        B --> C["uv run (Model Script)"]
        C <--> D["_StubBenchmark"]
        style D stroke-dasharray: 5 5
    end

    subgraph "BenchmarkSmokeTest"
        E["SmokeTestRunner"] --> F["_run_benchmark_test_impl"]
        F --> G["Docker Run (Benchmark)"]
        G <--> H["_EchoModelServer"]
        style H stroke-dasharray: 5 5
    end

    C -- "WebSocket" --> D
    G -- "WebSocket" --> H
```
Sources: [src/vla_eval/cli/smoke.py:445-484](), [src/vla_eval/cli/smoke.py:537-561]()

## Parallel Execution and GPU-Aware Prerequisite Checks

Before dispatching tests, `vla-eval test` performs prerequisite validation checks:
1. **Tool Verification**: Ensures package managers and virtualization runtimes such as `uv` and `docker` are installed and accessible [src/vla_eval/cli/smoke.py:246-253]().
2. **Daemon Check**: Verifies that the Docker daemon is responsive before launching containerized benchmark tests [src/vla_eval/cli/main.py:96-106]().

### Parallelism and Resource Management
Tests are scheduled concurrently using a Python `ThreadPoolExecutor`, with worker counts configurable via the CLI `--workers` flag [src/vla_eval/cli/smoke.py:733](). When executing **Server** tests that require GPU acceleration, the harness coordinates GPU allocation across worker threads using a locking mechanism (`threading.Lock`) to prevent Out-Of-Memory (OOM) errors [src/vla_eval/cli/smoke.py:378-384]().

### Execution Flow Sequence

The sequence diagram below illustrates the end-to-end execution flow from CLI entry point to parallel runner dispatch:

"vla-eval test Execution Flow"
```mermaid
sequenceDiagram
    participant CLI as "cmd_test (main.py)"
    participant SM as "_discover_registry (smoke.py)"
    participant TPE as "ThreadPoolExecutor"
    participant V as "discover_validate_tests"
    participant S as "_run_server_test_impl"
    participant B as "_run_benchmark_test_impl"

    CLI->>SM: run_smoke_tests(args)
    SM->>SM: _discover_registry()
    SM->>TPE: submit(test_tasks)
    
    par Validate
        TPE->>V: discover_validate_tests()
    and Server
        TPE->>S: _run_server_test_impl()
        S->>SM: _StubBenchmark
    and Benchmark
        TPE->>B: _run_benchmark_test_impl()
        B->>SM: _EchoModelServer
    end

    TPE-->>SM: SmokeResult
    SM->>CLI: print_summary_table()
```
Sources: [src/vla_eval/cli/smoke.py:84-134](), [src/vla_eval/cli/smoke.py:733]()

## Key Functions and Classes

| Entity | Location | Description |
| :--- | :--- | :--- |
| `run_smoke_tests` | [src/vla_eval/cli/smoke.py:733]() | Main entry point managing discovery, prereq checks, and thread pool dispatch. |
| `_discover_registry` | [src/vla_eval/cli/smoke.py:84]() | Auto-discovers configs from README frontmatter. |
| `_run_server_test_impl` | [src/vla_eval/cli/smoke.py:487]() | Executes model server scripts via `uv run` against `_StubBenchmark`. |
| `_run_benchmark_test_impl` | [src/vla_eval/cli/smoke.py:564]() | Spawns benchmark Docker containers connected to `_EchoModelServer`. |
| `discover_validate_tests` | [src/vla_eval/cli/smoke.py:150]() | Discovers configs to validate syntactic correctness. |

Sources: [src/vla_eval/cli/smoke.py:84-130](), [src/vla_eval/cli/smoke.py:150-158](), [src/vla_eval/cli/smoke.py:487-534](), [src/vla_eval/cli/smoke.py:564-625](), [src/vla_eval/cli/smoke.py:733]()

---

# Page: Performance Tuning: Sharding and Batching

# Performance Tuning: Sharding and Batching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/leaderboard-validate.yml](.github/workflows/leaderboard-validate.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/update-data.yml](.github/workflows/update-data.yml)
- [configs/benchmarks/vlanext/README.md](configs/benchmarks/vlanext/README.md)
- [configs/benchmarks/vlanext/libero_10.yaml](configs/benchmarks/vlanext/libero_10.yaml)
- [configs/benchmarks/vlanext/libero_goal.yaml](configs/benchmarks/vlanext/libero_goal.yaml)
- [configs/benchmarks/vlanext/libero_object.yaml](configs/benchmarks/vlanext/libero_object.yaml)
- [configs/benchmarks/vlanext/libero_spatial.yaml](configs/benchmarks/vlanext/libero_spatial.yaml)
- [docs/rfcs/0003-model-server-hierarchy.md](docs/rfcs/0003-model-server-hierarchy.md)
- [docs/rfcs/0004-benchmark-and-episode-execution.md](docs/rfcs/0004-benchmark-and-episode-execution.md)
- [docs/rfcs/0005-model-server-isolation.md](docs/rfcs/0005-model-server-isolation.md)
- [docs/rfcs/0006-episode-sharding.md](docs/rfcs/0006-episode-sharding.md)
- [docs/tuning-guide.md](docs/tuning-guide.md)
- [experiments/bench_demand.py](experiments/bench_demand.py)
- [experiments/measure_inference_delay.py](experiments/measure_inference_delay.py)
- [leaderboard/scripts/update_citations.py](leaderboard/scripts/update_citations.py)

</details>



This page details the methodology and implementation for optimizing evaluation throughput in the `vla-evaluation-harness`. By decoupling environment simulation from model inference, the harness enables massive speedups through horizontal scaling (sharding) and vertical GPU utilization (batching).

## Overview and Demand/Supply Methodology

Performance tuning in the harness is treated as a balancing act between **Demand** (benchmark clients requesting actions) and **Supply** (the model server processing those requests). 

- **Demand $\lambda(N)$**: The rate at which $N$ parallel benchmark shards generate observation requests.
- **Supply $\mu(B)$**: The rate at which a model server processes batches of size $B$.

Optimal performance is achieved when $N$ is chosen to maximize simulation wall-clock speed while ensuring demand remains strictly below the model server's supply ceiling: $\lambda(N) < 0.8 \times \mu(B^*)$.

```mermaid
graph TD
    subgraph "DemandSide[Demand Generation]"
        A[vla-eval run] --> B[Orchestrator]
        B --> C[BenchmarkShard1]
        B --> D[BenchmarkShardN]
        C --> E[Connection]
        D --> E
    end

    subgraph "SupplySide[Model Inference Supply]"
        F[vla-eval serve] --> G[PredictModelServer]
        G --> H[_BatchQueue]
        H --> I[predict_batch]
    end

    E -- "WebSocket (msgpack)" --> G
```
Sources: [docs/tuning-guide.md:1-136](), [docs/rfcs/0006-episode-sharding.md:1-152]()

---

## Measuring Demand: `bench_demand.py`

To understand how many inference requests per second the environment generates with $N$ shards, use `experiments/bench_demand.py` [docs/tuning-guide.md:46-60]().

- **Purpose**: Measures observation arrival rate $\lambda(N)$ from real environments.
- **Implementation**: Starts an instant-response model server and launches $N$ real Docker shards against it. Counts observations reaching `on_observation()` to measure actual observation rate including physics simulation, rendering, serialization, and network overhead [experiments/bench_demand.py:1-48]().
- **Command**:
  ```bash
  uv run python experiments/bench_demand.py \
      --config configs/benchmarks/libero/spatial.yaml \
      --chunk-size 12 \
      --shards 1,2,4,8
  ```

```mermaid
graph TD
    subgraph "DemandMeasurement[bench_demand.py Flow]"
        J[InstantServer] --> K[LaunchNShards]
        K --> L[DockerContainer]
        L --> M[CountObservations]
        M --> N[LambdaN_Curve]
    end
```
Sources: [docs/tuning-guide.md:46-60](), [experiments/bench_demand.py:1-48]()

---

## Measuring Supply: `bench_supply.py`

To determine how many requests per second the model server can process under saturation, use `experiments/bench_supply.py` [docs/tuning-guide.md:61-82]().

- **Purpose**: Floods a running model server with saturating clients while sweeping `max_batch_size` via the HTTP control plane (`GET /config?max_batch_size=B`) [docs/tuning-guide.md:61-82]().
- **Command**:
  ```bash
  uv run python experiments/bench_supply.py \
      --url ws://GPU-NODE:8000 \
      --sweep-batch-sizes 1,2,4,8,16 \
      --num-clients 32 \
      --requests-per-client 50 \
      --image-size 256
  ```

```mermaid
graph TD
    subgraph "SupplyMeasurement[bench_supply.py Flow]"
        O[ModelServer] --> P[HTTPControlPlane]
        P --> Q[SweepBatchSizes]
        Q --> R[FloodClients]
        R --> S[MuB_Curve]
    end
```
Sources: [docs/tuning-guide.md:61-82]()

---

## Choosing Shards, Batch Size, and Wait Time

Combining the curves yields the configuration parameters for sharding and batching [docs/tuning-guide.md:83-110]().

1. **`max_batch_size = B*`**: Find the optimal $B$ at the knee where $\mu(B)$ starts to plateau. Larger $B$ introduces padding overhead and memory pressure [docs/tuning-guide.md:83-91]().
2. **`num_shards = N*`**: Pick the largest $N$ that keeps $\lambda(N)$ below ~80% of $\mu(B^*)$ [docs/tuning-guide.md:92-95]().
3. **`max_wait_time`**: Minimize batch collection latency using the formula [docs/tuning-guide.md:96-101]():
   $$\text{max\_wait\_time} \approx \frac{B^*}{\text{predict\_rate}}, \quad \text{where} \quad \text{predict\_rate} = \frac{\lambda(N^*)}{\text{chunk\_size}}$$

| Parameter | Configuration Key | Rule of Thumb |
| :--- | :--- | :--- |
| **`num_shards`** | `--num-shards` | Max $N$ where $\lambda(N) < 0.8 \times \mu(B^*)$ [docs/tuning-guide.md:106]() |
| **`max_batch_size`** | `PredictModelServer` | Optimal $B$ at the knee of $\mu(B)$ [docs/tuning-guide.md:105]() |
| **`max_wait_time`** | `PredictModelServer` | $\approx B^* / \text{predict\_rate}$ [docs/tuning-guide.md:108]() |

Sources: [docs/tuning-guide.md:83-110](), [docs/rfcs/0006-episode-sharding.md:1-152]()

---

## Throughput Mode and Thread Pinning

When running sharded evaluations, resource allocation is managed automatically via `src/vla_eval/docker_resources.py` to prevent container thrashing [docs/tuning-guide.md:15-45]().

- **CPU Partitioning**: Cores are partitioned evenly across shards (e.g., 48 cores / 8 shards = 6 cores each) [docs/tuning-guide.md:21-24]().
- **Thread Pinning**: Setting `OMP_NUM_THREADS=1` and `MKL_NUM_THREADS=1` prevents cross-container context-switch overhead [docs/tuning-guide.md:25-28]().
- **GPU Distribution**: Shards utilize visible devices in a round-robin assignment or restricted via `--gpus` flags [docs/tuning-guide.md:21-36]().

Sources: [docs/tuning-guide.md:15-45](), [src/vla_eval/docker_resources.py:1-60]()

---

# Page: Reproductions and Validation

# Reproductions and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reproductions/README.md](docs/reproductions/README.md)
- [docs/reproductions/data/starvla-libero/LIBEROBenchmark_libero_spatial.json](docs/reproductions/data/starvla-libero/LIBEROBenchmark_libero_spatial.json)
- [docs/reproductions/dexbotic.md](docs/reproductions/dexbotic.md)
- [docs/reproductions/groot.md](docs/reproductions/groot.md)
- [docs/reproductions/openpi.md](docs/reproductions/openpi.md)
- [docs/reproductions/running-guide.md](docs/reproductions/running-guide.md)
- [docs/reproductions/starvla.md](docs/reproductions/starvla.md)

</details>



The reproductions and validation program provides systematic verification that `vla-eval` successfully reproduces published Vision-Language-Action (VLA) model scores across diverse upstream codebases, model architectures, and standardized robotics benchmarks [docs/reproductions/README.md:1-3](). This page serves as a high-level overview of the reproduction infrastructure, measurement protocols, verification codes, and links to detailed child guides and reports [docs/reproductions/README.md:1-3]().

Sources: `docs/reproductions/README.md:1-3`()

---

## Reproduction Infrastructure Overview

The reproduction framework bridges external model implementations and standardized benchmark environments through containerized evaluation shards, WebSocket communication protocols, and SQLite recording backends [docs/reproductions/running-guide.md:37-52](). 

```mermaid
graph TD
    subgraph "Model Server Space"
      A["PredictModelServer"] -->| "configs/model_servers/" | B["daemons.py"]
    end
    subgraph "Orchestration Space"
      C["cmd_run (orchestrator.py)"] -->| "WebSocket + msgpack" | A
      C -->| "SQLite RecordingStore" | D["results/recording.sqlite"]
    end
    subgraph "Benchmark Container Space"
      E["Benchmark ABC"] -->| "Docker / Charliecloud" | C
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: High-level mapping of reproduction components to code entities [docs/reproductions/running-guide.md:31-52]().*

Sources: `docs/reproductions/running-guide.md:31-52`()

---

## 6.1 Running Reproductions

Evaluating models requires coordinating high-performance model servers with distributed benchmark containers. The running guide details hardware assumptions (such as H100-80GB and A100 setups), chunk size configurations, sharded execution loops via the CLI, and statistical verdict assignments based on binomial 95% confidence intervals [docs/reproductions/running-guide.md:5-23]() [docs/reproductions/running-guide.md:37-52]().

### Verification Verdicts

| Status Code / Label | Description | Statistical Criteria |
| :--- | :--- | :--- |
| **Reproduced** (✅) | Results align with published benchmarks. | Within binomial 95% CI of reported scores [docs/reproductions/running-guide.md:17-19](). |
| **Approximate** (🟡) | Close alignment with minor performance divergence. | Outside CI but within a $\le 5\text{pp}$ gap [docs/reproductions/running-guide.md:20](). |
| **Partial** (🔧) | Partially working pipeline with known discrepancies. | $> 5\text{pp}$ gap with identified environmental or parameter root causes [docs/reproductions/running-guide.md:21](). |
| **Not Reproduced** (❌) | Significant divergence or failure. | Fundamental pipeline mismatch or execution failure [docs/reproductions/running-guide.md:22](). |

For comprehensive execution instructions, sharding flags, supply-and-demand tuning curves, and common pitfalls, see [Running Reproductions](#6.1).

Sources: `docs/reproductions/running-guide.md:5-23]()`, `docs/reproductions/running-guide.md:37-52`()

---

## 6.2 Per-Model Reproduction Reports

The harness validates dozens of combinations of robot learning models and evaluation suites, including LIBERO, CALVIN, SimplerEnv, RoboTwin, and RoboMME [docs/reproductions/README.md:5-47](). 

```mermaid
graph TD
    subgraph "Codebase Repositories"
      X["X-VLA (2toinf/X-VLA)"] -->| "xvla.md" | R["docs/reproductions/data/"]
      G["Isaac-GR00T (NVIDIA/Isaac-GR00T)"] -->| "groot.md" | R
      P["openpi (Physical-Intelligence/openpi)"] -->| "openpi.md" | R
      S["starVLA (starVLA/starVLA)"] -->| "starvla.md" | R
      D["Dexbotic (Dexmal/dexbotic)"] -->| "dexbotic.md" | R
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Organization of per-model reproduction reports and stored telemetry data [docs/reproductions/README.md:9-31]() [docs/reproductions/starvla.md:133-137]() [docs/reproductions/groot.md:21-24]().*

Individual reproduction reports track metrics across major families:
* **X-VLA & OpenVLA-OFT**: Validated across LIBERO spatial/object/goal/long suites, CALVIN, and SimplerEnv [docs/reproductions/README.md:9-15]().
* **Isaac-GR00T**: Verified on LIBERO-N1.6 and SimplerEnv WidowX/Google Robot configurations [docs/reproductions/groot.md:6-15]().
* **openpi ($\pi_{0.5}$)**: Audited on LIBERO fine-tuned checkpoints [docs/reproductions/openpi.md:14-32]().
* **StarVLA & Dexbotic**: Evaluated using pluggable action heads, Qwen backbones, and CogACT integrations [docs/reproductions/starvla.md:6-16]() [docs/reproductions/dexbotic.md:6-13]().
* **LeRobot & MolmoBot**: Single-suite checkpoints and integration reports [docs/reproductions/README.md:27-31]().

For detailed per-model score tables, configuration parameters, and archived raw result data under `docs/reproductions/data/`, see [Per-Model Reproduction Reports](#6.2).

Sources: `docs/reproductions/README.md:9-47]()`, `docs/reproductions/starvla.md:6-16]`, `docs/reproductions/starvla.md:133-138()`, `docs/reproductions/groot.md:6-24]`, `docs/reproductions/openpi.md:14-32]`, `docs/reproductions/dexbotic.md:6-13`()

---

# Page: Running Reproductions

# Running Reproductions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/model_servers/molmobot/droid.yaml](configs/model_servers/molmobot/droid.yaml)
- [docs/reproductions/README.md](docs/reproductions/README.md)
- [docs/reproductions/common-pitfalls.md](docs/reproductions/common-pitfalls.md)
- [docs/reproductions/data/molmobot-molmospaces/pick_and_place_procthor_objaverse.json](docs/reproductions/data/molmobot-molmospaces/pick_and_place_procthor_objaverse.json)
- [docs/reproductions/data/starvla-libero/LIBEROBenchmark_libero_spatial.json](docs/reproductions/data/starvla-libero/LIBEROBenchmark_libero_spatial.json)
- [docs/reproductions/dexbotic.md](docs/reproductions/dexbotic.md)
- [docs/reproductions/groot.md](docs/reproductions/groot.md)
- [docs/reproductions/openpi.md](docs/reproductions/openpi.md)
- [docs/reproductions/running-guide.md](docs/reproductions/running-guide.md)
- [docs/reproductions/starvla.md](docs/reproductions/starvla.md)
- [scripts/run_sharded.sh](scripts/run_sharded.sh)
- [tests/test_run_sharded.py](tests/test_run_sharded.py)

</details>



This page provides the comprehensive technical running guide for reproduction evaluations within `vla-evaluation-harness`. It covers serving model backends, orchestrating distributed sharded evaluation runs, exporting SQLite recording stores, hardware assumptions, throughput modeling (supply and demand), statistical verdict criteria using binomial 95% confidence intervals, and a catalog of common reproduction pitfalls.

## Measurement Protocol and Hardware Assumptions

Systematic verification requires strict alignment between local evaluation infrastructure and published benchmarks. Evaluations are governed by standardized hardware baselines and protocol specifications defined in `docs/reproductions/running-guide.md` [docs/reproductions/running-guide.md:5-23]():

- **Hardware Configuration**: Model servers are allocated an H100-80GB SXM GPU (or equivalent A100-80GB PCIe setups), while the benchmark host runs on a 96-core Xeon processor with 503GB RAM and dual A100-80GB PCIe cards [docs/reproductions/running-guide.md:7-9]().
- **Containerization**: Benchmark environments execute inside isolated Docker containers built from per-benchmark specifications (`ghcr.io/allenai/vla-evaluation-harness/{benchmark}:latest`) [docs/reproductions/running-guide.md:11-14]().
- **Evaluation Suites**: Benchmarks such as LIBERO enforce suite-specific maximum step limits (Spatial=220, Object=280, Goal=300, Long=520) and stabilization wait steps (`num_steps_wait=10`) [docs/reproductions/running-guide.md:15-16]().

### Statistical Verdicts & Binomial Confidence Intervals

Verdicts are assigned based on the binomial 95% confidence interval across evaluation episodes (typically 500 episodes per suite) [docs/reproductions/running-guide.md:17-22]():
- At a success probability $p \approx 0.95$, the 95% CI is approximately $\pm 1.9\text{pp}$, and at $p \approx 0.97$, it is $\pm 1.5\text{pp}$ [docs/reproductions/running-guide.md:18]().
- **Reproduced**: The evaluated score falls within the 95% CI of the published reference score [docs/reproductions/running-guide.md:19]().
- **Approximate**: The score lies outside the CI but maintains a gap $\le 5\text{pp}$ [docs/reproductions/running-guide.md:20]().
- **Partial**: The score shows a gap $>5\text{pp}$ with a known cause or partially corrected pipeline [docs/reproductions/running-guide.md:21]().
- **Not reproduced**: A fundamental pipeline, action space, or state mismatch causes evaluation failure [docs/reproductions/running-guide.md:22]().

Sources: `docs/reproductions/running-guide.md:1-23`

---

## Model Serving and Sharded Execution Flow

Evaluating large vision-language-action (VLA) models requires decoupling the model inference server from the containerized benchmark runners. The orchestrator distributes work items across multiple parallel shards interacting with a shared SQLite recording database.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Evaluation Launcher"] -->|Spawns| ShardedScript["Sharded Shell Script"]
        ShardedScript -->|Invokes| RunCmd["vla-eval run (Shards)"]
        ShardedScript -->|Invokes| ExportCmd["vla-eval export"]
    end

    subgraph "Code Entity Space"
        ShardedScript -->|"scripts/run_sharded.sh"| ShardLoop["run_shard() loop"]
        ShardLoop -->|"vla-eval run"| Orch["vla_eval.cli.orchestrator"]
        Orch -->|Writes step rows| SqliteStore["results/recording-{eval_id}.sqlite"]
        ExportCmd -->|"vla-eval export"| ResultColl["vla_eval.recording.ResultCollector"]
        ResultColl -->|Materializes JSON/JSONL| OutDir["Output Directory"]
    end
```
*Figure 1: Orchestration bridge from user launch scripts to SQLite storage and export.*

Sources: `scripts/run_sharded.sh:1-154`, `tests/test_run_sharded.py:1-82`

### Sharded Evaluation Launcher (`run_sharded.sh`)

Large-scale evaluations are automated via `scripts/run_sharded.sh`. This script manages process groups, automatic shard restarts upon environment faults, and final data aggregation [scripts/run_sharded.sh:1-153]():

1. **Initialization**: Generates or receives an evaluation identifier (`eval_id`) ensuring all parallel shards write transactionally to the exact SQLite database path: `<output_dir>/recording-<eval_id>.sqlite` [scripts/run_sharded.sh:8-13]().
2. **Fault Tolerance**: If a shard exits with status `3` (`EnvUnusableError`) or is terminated by a signal, it is automatically restarted with the same shard ID up to `VLA_EVAL_SHARD_RESTARTS` (default: 10) times [scripts/run_sharded.sh:11-13, 110-121]().
3. **Export Integration**: Once all background shard processes finish execution, the script triggers `vla-eval export` to materialize per-episode JSONL logs and aggregate JSON summaries [scripts/run_sharded.sh:144-149]().

Sources: `scripts/run_sharded.sh:1-154`, `tests/test_run_sharded.py:1-47`

---

## Supply and Demand Mechanics

Throughput tuning requires balancing model inference capacity (**Supply**) against simulation environment step generation rates (**Demand**).

```mermaid
graph TD
    subgraph "Natural Language Space"
        ModelSrv["Model Server (GPU)"] -->|Provides Inference Rate mu| SupplySide["Supply: PredictModelServer"]
        SimEnv["Benchmark Environment"] -->|Generates Observation Rate lambda| DemandSide["Demand: Benchmark ABC"]
    end

    subgraph "Code Entity Space"
        SupplySide -->|"experiments/bench_supply.py"| InfEngine["vla_eval.models.PredictionEngine"]
        DemandSide -->|"experiments/bench_demand.py"| EpRunner["vla_eval.runner.EpisodeRunner"]
        InfEngine -->|WebSocket / msgpack| EpRunner
    end
```
*Figure 2: Supply and Demand profiling connecting model prediction engines and environment step loops.*

Sources: `docs/reproductions/running-guide.md:61-163`

### Supply: Model Server Throughput ($\mu$)
Model inference capacity is benchmarked using `experiments/bench_supply.py` [docs/reproductions/running-guide.md:65](). Models leveraging action chunking (`chunk_size > 1`) serve a large fraction of simulation steps directly from cached action buffers without invoking GPU forward passes every timestep [docs/reproductions/running-guide.md:82-83]().

| Model Server Config | `chunk_size` | $\mu$ (obs/s) | Median Latency | GPU Inferences/s |
| :--- | :---: | :---: | :---: | :---: |
| [`configs/model_servers/pi0/libero.yaml`](../../configs/model_servers/pi0/libero.yaml) [docs/reproductions/running-guide.md:72]() | 10 | 84.0 | 63ms | 8.4 [docs/reproductions/running-guide.md:72]() |
| [`configs/model_servers/db_cogact/libero.yaml`](../../configs/model_servers/db_cogact/libero.yaml) [docs/reproductions/running-guide.md:73]() | 12 | 165.2 | 18ms | 13.8 [docs/reproductions/running-guide.md:73]() |
| [`configs/model_servers/groot/libero.yaml`](../../configs/model_servers/groot/libero.yaml) [docs/reproductions/running-guide.md:75]() | 16 | 46.5 | 50ms | 2.9 [docs/reproductions/running-guide.md:75]() |
| [`configs/model_servers/xvla/libero.yaml`](../../configs/model_servers/xvla/libero.yaml) [docs/reproductions/running-guide.md:80]() | 30 | 88.8 | 30ms | 3.0 [docs/reproductions/running-guide.md:80]() |

### Demand: Benchmark Observation Rate ($\lambda$)
Benchmark observation generation rate $\lambda(N)$ scales with the number of parallel shards $N$. Measured via `experiments/bench_demand.py`, peak throughput is constrained by CPU rendering overheads or GPU memory contention [docs/reproductions/running-guide.md:120-132](). For instance, LIBERO Spatial achieves peak observation demand at $N=80$ shards ($\lambda \approx 447\text{ obs/s}$), beyond which task queue contention degrades aggregate performance [docs/reproductions/running-guide.md:134-150]().

Sources: `docs/reproductions/running-guide.md:61-163`

---

## Common Reproduction Pitfalls

Systematic pipeline audits across multiple VLA codebases reveal recurring failure modes that introduce significant performance degradation [docs/reproductions/common-pitfalls.md:1-35]().

### 1. Rotation Conventions
- **`rot6d` Layout Mismatch**: Interleaved memory layouts (`[r00, r10, r01, r11, r02, r12]`) versus contiguous layouts (`[r00, r10, r20, r01, r11, r21]`) cause catastrophic policy degradation (e.g., X-VLA CALVIN dropping from 4.30 to 3.97) [docs/reproductions/common-pitfalls.md:40-43]().
- **Quaternion Antipodal Normalization**: Normalizing quaternions by forcing $w \ge 0$ flips representations for training data generated under conventions where angle spans $[0, 2\pi]$ (such as robosuite). Using standard antipodal normalization drops OFT Goal and Long suites by 14–40pp; setting `quat_no_antipodal=True` resolves this [docs/reproductions/common-pitfalls.md:57-60]().

### 2. State and Proprioception
- **Missing State Inputs**: Omitting proprioceptive state or passing zero vectors drops performance entirely (e.g., X-VLA yielding 0% success without state inputs) [docs/reproductions/common-pitfalls.md:81-83]().
- **Environment Fork Discrepancies**: Benchmarks like GR00T require end-effector pose in the base frame (`eef_pos`), which is absent in standard upstream repositories and requires specialized patches to agent files (e.g., `base_agent.py`, `widowx.py`) [docs/reproductions/common-pitfalls.md:87-90]().

### 3. Action Spaces and Action Types
- **Action Type Mismatches**: Using relative joint position configs (`joint_pos_rel`) when a model expects absolute positions (`joint_pos`) causes the robot to diverge or fail entirely (e.g., MolmoBot-DROID evaluating under `_rel` configurations scoring 0% vs 64.1% on absolute configurations) [docs/reproductions/common-pitfalls.md:102-105]().
- **Gripper Raw Range Mismatch**: Models outputting continuous gripper heads in ranges like $[0, 255]$ must be explicitly clamped (e.g., `np.where(gripper > 128, 255, 0)`) to match discrete binary environment requirements [docs/reproductions/common-pitfalls.md:107-109]().

Sources: `docs/reproductions/common-pitfalls.md:1-109`, `docs/reproductions/starvla.md:1-138`, `docs/reproductions/groot.md:1-104`, `docs/reproductions/openpi.md:1-55`, `docs/reproductions/dexbotic.md:1-102`

---

# Page: Per-Model Reproduction Reports

# Per-Model Reproduction Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/benchmarks/robomme/README.md](configs/benchmarks/robomme/README.md)
- [configs/benchmarks/robomme/counting.yaml](configs/benchmarks/robomme/counting.yaml)
- [configs/benchmarks/robomme/eval.yaml](configs/benchmarks/robomme/eval.yaml)
- [configs/benchmarks/robomme/imitation.yaml](configs/benchmarks/robomme/imitation.yaml)
- [configs/benchmarks/robomme/permanence.yaml](configs/benchmarks/robomme/permanence.yaml)
- [configs/benchmarks/robomme/reference.yaml](configs/benchmarks/robomme/reference.yaml)
- [configs/model_servers/rtc/README.md](configs/model_servers/rtc/README.md)
- [configs/model_servers/rtc/_base.yaml](configs/model_servers/rtc/_base.yaml)
- [docs/reproductions/README.md](docs/reproductions/README.md)
- [docs/reproductions/data/rtc-kinetix/live/naive_d0.json](docs/reproductions/data/rtc-kinetix/live/naive_d0.json)
- [docs/reproductions/data/rtc-kinetix/live/naive_d1.json](docs/reproductions/data/rtc-kinetix/live/naive_d1.json)
- [docs/reproductions/data/rtc-kinetix/live/naive_d2.json](docs/reproductions/data/rtc-kinetix/live/naive_d2.json)
- [docs/reproductions/data/rtc-kinetix/live/naive_d3.json](docs/reproductions/data/rtc-kinetix/live/naive_d3.json)
- [docs/reproductions/data/rtc-kinetix/live/naive_d4.json](docs/reproductions/data/rtc-kinetix/live/naive_d4.json)
- [docs/reproductions/data/rtc-kinetix/live/rtc_d0.json](docs/reproductions/data/rtc-kinetix/live/rtc_d0.json)
- [docs/reproductions/data/starvla-fast/SimplerEnvBenchmark_put_carrot_on_plate.json](docs/reproductions/data/starvla-fast/SimplerEnvBenchmark_put_carrot_on_plate.json)
- [docs/reproductions/data/starvla-fast/SimplerEnvBenchmark_put_eggplant_in_basket.json](docs/reproductions/data/starvla-fast/SimplerEnvBenchmark_put_eggplant_in_basket.json)
- [docs/reproductions/data/starvla-fast/SimplerEnvBenchmark_put_spoon_on_tablecloth.json](docs/reproductions/data/starvla-fast/SimplerEnvBenchmark_put_spoon_on_tablecloth.json)
- [docs/reproductions/data/starvla-fast/SimplerEnvBenchmark_stack_green_cube.json](docs/reproductions/data/starvla-fast/SimplerEnvBenchmark_stack_green_cube.json)
- [docs/reproductions/data/starvla-libero/LIBEROBenchmark_libero_spatial.json](docs/reproductions/data/starvla-libero/LIBEROBenchmark_libero_spatial.json)
- [docs/reproductions/dexbotic.md](docs/reproductions/dexbotic.md)
- [docs/reproductions/groot.md](docs/reproductions/groot.md)
- [docs/reproductions/molmobot.md](docs/reproductions/molmobot.md)
- [docs/reproductions/openpi.md](docs/reproductions/openpi.md)
- [docs/reproductions/robomme.md](docs/reproductions/robomme.md)
- [docs/reproductions/rtc.md](docs/reproductions/rtc.md)
- [docs/reproductions/running-guide.md](docs/reproductions/running-guide.md)
- [docs/reproductions/starvla.md](docs/reproductions/starvla.md)

</details>



## Purpose and Scope

This wiki page provides technical summaries of individual model reproduction reports and stored result data located under `docs/reproductions/data/` [docs/reproductions/README.md:1-47](). The reproduction harness tracks systematic verification of published Vision-Language-Action (VLA) model scores across diverse codebases, network architectures, and benchmark suites. Each reproduction report documents the specific model checkpoints, server configurations, benchmark overrides, observed metrics, and known environmental discrepancies.

Sources: `docs/reproductions/README.md:1-47`

---

## 1. Reproduction Architecture and Data Organization

The reproduction framework organizes validation artifacts under `docs/reproductions/`, with raw result logs, JSON outputs, and Git LFS pointers stored in `docs/reproductions/data/` [docs/reproductions/README.md:37-47](). Model evaluations use standardized verification status markers:
- `✅`: Fully reproduced within statistical tolerance (binomial 95% confidence intervals).
- `🟡`: Approximate match or partial suite reproduction with documented caveats.
- `⬜`: Not yet evaluated or pending official checkpoints.
- `🔧`: Partial result limited by environment or hardware bottlenecks.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["OpenPI Model"]
        B["Isaac-GR00T"]
        C["StarVLA Framework"]
        D["MolmoBot VLA"]
    end

    subgraph "Code Entity Space"
        E["configs/model_servers/pi0/libero.yaml"]
        F["configs/model_servers/groot/libero.yaml"]
        G["configs/model_servers/starvla/libero_qwen3_oft.yaml"]
        H["configs/model_servers/molmobot/droid.yaml"]
    end

    subgraph "Data Storage"
        I["docs/reproductions/data/pi05-libero/"]
        J["docs/reproductions/data/groot-libero/"]
        K["docs/reproductions/data/starvla-libero/"]
        L["docs/reproductions/data/molmobot-molmospaces/"]
    end

    A --> E --> I
    B --> F --> J
    C --> G --> K
    D --> H --> L

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Mapping high-level reproduction models to configuration paths and result data repositories.*

Sources: `docs/reproductions/README.md:1-47`, `docs/reproductions/starvla.md:1-25`

---

## 2. Generalist Models: OpenPI and Isaac-GR00T

### OpenPI ($\pi_{0.5}$)
Physical Intelligence's $\pi_{0.5}$ model family is evaluated using official GCS/S3 checkpoints [docs/reproductions/openpi.md:1-55](). 
- **Server Config**: `configs/model_servers/pi0/libero.yaml` [docs/reproductions/openpi.md:18-20]()
- **Benchmark Config**: `configs/benchmarks/libero/all.yaml` [docs/reproductions/openpi.md:19-21]()
- **Result Artifacts**: `docs/reproductions/data/pi05-libero/` [docs/reproductions/openpi.md:21-22]()
- **Findings**: Evaluated across all 4 LIBERO suites (Spatial, Object, Goal, Long), achieving an average success rate of **97.7%** (compared to the self-reported 96.9%) [docs/reproductions/openpi.md:23-32](). The pipeline uses 8D proprioceptive states (`[pos3, axisangle3, gripper2]`), wrist image inputs, and internal normalization [docs/reproductions/openpi.md:33-37]().

### Isaac-GR00T
NVIDIA's Isaac-GR00T N1.6 generalist robot foundation model [docs/reproductions/groot.md:1-5]() is evaluated across LIBERO and SimplerEnv [docs/reproductions/groot.md:6-16]().
- **Server Configs**: `configs/model_servers/groot/libero.yaml`, `configs/model_servers/groot/simpler_widowx.yaml`, `configs/model_servers/groot/simpler_google_robot.yaml` [docs/reproductions/groot.md:21-70]()
- **Result Artifacts**: `docs/reproductions/data/groot-libero/`, `docs/reproductions/data/groot-simpler-widowx/`, `docs/reproductions/data/groot-simpler-google/` [docs/reproductions/groot.md:24-72]()
- **Findings**: On LIBERO, community checkpoints achieved **94.9%** (vs reported 97.0%) [docs/reproductions/groot.md:30-34](). On SimplerEnv WidowX, results showed **29.6%** with deterministic placement adjustments for the eggplant task addressing simulator variance [docs/reproductions/groot.md:36-62](). On Google Robot, it achieved **59.7%** using sticky gripper action repetition [docs/reproductions/groot.md:64-91]().

```mermaid
graph TD
    subgraph "Execution Pipeline"
        M["Orchestrator"] --> N["EpisodeRunner"]
        N --> O["Connection (WebSocket/msgpack)"]
        O --> P["ModelServer / PredictModelServer"]
        P --> Q["Torch / JAX Policy Inference"]
    end

    subgraph "Result Recording"
        Q --> R["ResultCollector"]
        R --> S["SQLite RecordingStore"]
        S --> T["docs/reproductions/data/"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Data flow from orchestration execution down to persistent reproduction result data files.*

Sources: `docs/reproductions/openpi.md:1-55`, `docs/reproductions/groot.md:1-105`

---

## 3. Pluggable and Modular Frameworks: StarVLA, X-VLA, and DexBotic

### StarVLA
StarVLA provides pluggable action heads over vision-language backbones [docs/reproductions/starvla.md:1-5]().
- **Server Configs**: `configs/model_servers/starvla/libero_qwen3_oft.yaml`, `configs/model_servers/starvla/groot_qwen3_simpler.yaml`, `configs/model_servers/starvla/fast_simpler.yaml` [docs/reproductions/starvla.md:21-72]()
- **Result Artifacts**: `docs/reproductions/data/starvla-libero/`, `docs/reproductions/data/starvla/`, `docs/reproductions/data/starvla-fast/` [docs/reproductions/starvla.md:24-137]()
- **Findings**: Qwen3-OFT achieved **96.8%** on LIBERO-Spatial [docs/reproductions/starvla.md:10-40](). SimplerEnv evaluations with Qwen3-GR00T reached **66.7%** (vs 65.3% reported) and Q2.5-FAST reached **64.6%** [docs/reproductions/starvla.md:44-83](). Discrepancies in Qwen3-OFT SimplerEnv runs were isolated to environment-side rendering configurations rather than harness code bugs [docs/reproductions/starvla.md:84-95]().

### X-VLA and DexBotic
- **X-VLA**: Evaluated extensively across LIBERO (**97.4%**), CALVIN (**4.30**), WidowX VM (**94.8%**), Google Robot (**100%**), and RoboTwin (**66.7%**) [docs/reproductions/README.md:15-41]().
- **DexBotic**: Evaluated using DB-CogACT, DB-$\pi_0$, and DB-OFT variants across LIBERO (e.g. DB-CogACT at **94.7%**) and CALVIN [docs/reproductions/README.md:16-20]().

Sources: `docs/reproductions/README.md:1-47`, `docs/reproductions/starvla.md:1-138`

---

## 4. Real-Time and Specialized Systems: RTC, MolmoBot, and RoboMME

### Real-Time Chunking (RTC / Kinetix)
Real-time action chunking evaluates latency-aware control protocols [configs/model_servers/rtc/README.md:1-28]().
- **Server Configs**: `configs/model_servers/rtc/rtc.yaml`, `configs/model_servers/rtc/naive.yaml`, `configs/model_servers/rtc/rtc_hard.yaml` [configs/model_servers/rtc/README.md:13-18]()
- **Implementation**: `src/vla_eval/model_servers/rtc.py` executes official evaluation flows with inference every `horizon` steps and soft/hard action masking [configs/model_servers/rtc/README.md:1-10]().

### MolmoBot (MolmoSpaces-Bench)
AI2's MolmoBot VLA pairs Molmo2-4B with a DiT flow-matching action head [docs/reproductions/molmobot.md:1-9]().
- **Server Config**: `configs/model_servers/molmobot/droid.yaml` [docs/reproductions/molmobot.md:25-30]()
- **Result Artifacts**: `docs/reproductions/data/molmobot-molmospaces/pick_and_place_procthor_objaverse.json` [docs/reproductions/molmobot.md:30-33]()
- **Findings**: Evaluated on Franka FR3 pick-and-place tasks across 200 episodes using parallel sharding, achieving **57.0%** success (vs 57.7% reported) [docs/reproductions/molmobot.md:34-37](). Critical configuration pins include absolute joint position outputs (`joint_pos`), 15 Hz control rate (`policy_dt_ms: 66.0`), gripper clamping, and a task horizon of 600 steps [docs/reproductions/molmobot.md:61-79]().

### RoboMME (MME-VLA)
Memory-augmented VLA models evaluated on the RoboMME benchmark [docs/reproductions/robomme.md:1-5]().
- **Server Config**: `configs/model_servers/mme_vla/pi05_baseline.yaml` [docs/reproductions/robomme.md:30-35]()
- **Result Artifacts**: `results/robomme-pi05-baseline/` [docs/reproductions/robomme.md:33-36]()
- **Findings**: The $\pi_{0.5}$ baseline without memory achieved **25.5%** on the counting suite (vs 22.72% reported), confirming reproducibility within standard error bars [docs/reproductions/robomme.md:37-49]().

Sources: `docs/reproductions/robomme.md:1-90`, `docs/reproductions/molmobot.md:1-95`, `configs/model_servers/rtc/README.md:1-29`

---

## 5. Result Storage and Verification Protocol

All reproduction runs write structured evaluation outcomes to JSON and SQLite formats under `docs/reproductions/data/` [docs/reproductions/README.md:37-47](). Large binary or dataset files are tracked via Git LFS (e.g., `.json` pointer files referencing external OID hashes) [docs/reproductions/data/starvla-libero/LIBEROBenchmark_libero_spatial.json:1-3](). 

Statistical verdicts rely on binomial 95% confidence intervals over episode outcomes to determine whether score variances stem from sample size limitations, checkpoint variations, or environment discrepancies [docs/reproductions/README.md:33-36]().

Sources: `docs/reproductions/README.md:33-47`, `docs/reproductions/data/starvla-libero/LIBEROBenchmark_libero_spatial.json:1-4`

---

# Page: Extending the Harness

# Extending the Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/architecture.md](docs/architecture.md)
- [skills/add-benchmark/SKILL.md](skills/add-benchmark/SKILL.md)
- [skills/add-model-server/SKILL.md](skills/add-model-server/SKILL.md)
- [src/vla_eval/connection.py](src/vla_eval/connection.py)
- [src/vla_eval/model_servers/base.py](src/vla_eval/model_servers/base.py)
- [src/vla_eval/runners/live_runner.py](src/vla_eval/runners/live_runner.py)
- [src/vla_eval/runners/sync_runner.py](src/vla_eval/runners/sync_runner.py)
- [src/vla_eval/runners/vector_runner.py](src/vla_eval/runners/vector_runner.py)
- [tests/test_connection.py](tests/test_connection.py)

</details>



This wiki page serves as a high-level guide for contributors looking to extend the `vla-evaluation-harness` by adding new simulation benchmarks or VLA model servers. It outlines the extension philosophy, links to detailed child pages for step-by-step implementation, and highlights the automated agent skills and RFC design processes.

For detailed instructions, refer to the child pages:
- [Adding a New Benchmark](#7.1)
- [Adding a New Model Server](#7.2)
- [Agent Skills and RFC Process](#7.3)

---

## Extension Philosophy

The harness employs a decoupled architecture where benchmarks and model servers communicate via a language-agnostic WebSocket and msgpack binary protocol [docs/architecture.md:28-47](). This design ensures clean separation of concerns:
- **Benchmarks** execute inside isolated Docker containers with optional GPU support for rendering, eliminating simulator dependency conflicts [docs/architecture.md:37-47]().
- **Model Servers** run on the host or dedicated environments, managed via PEP 723 `uv` scripts with inline dependency metadata [CONTRIBUTING.md:24-28]().

Major architectural expansions follow a strict RFC-driven design workflow stored under `docs/rfcs/` [CONTRIBUTING.md:110]().

Sources: [CONTRIBUTING.md:21-28](), [docs/architecture.md:28-47]()

---

## Adding a New Benchmark

Integrating a new simulation environment requires implementing the `Benchmark` or `StepBenchmark` abstract base classes, containerizing the simulator with a dedicated Dockerfile, and registering it via configuration YAMLs [CONTRIBUTING.md:86-96]().

For a comprehensive step-by-step walkthrough, see [Adding a New Benchmark](#7.1).

Sources: [CONTRIBUTING.md:86-96](), [skills/add-benchmark/SKILL.md:1-40]()

---

## Adding a New Model Server

Model servers wrap external VLA inference policies, exposing standard prediction endpoints over WebSockets. Contributors subclass `PredictModelServer` and package the implementation as an isolated `uv` script [CONTRIBUTING.md:13-14](), [skills/add-model-server/SKILL.md:16-23]().

For a comprehensive step-by-step walkthrough, see [Adding a New Model Server](#7.2).

Sources: [CONTRIBUTING.md:13-14](), [skills/add-model-server/SKILL.md:16-23]()

---

## Agent Skills and RFC Process

The repository contains automated scaffolding and agent skills under `skills/` (such as `add-benchmark`, `add-model-server`, and `run-evaluation`) to assist contributors and AI coding assistants [AGENTS.md:75-79](). Architectural changes are governed by the RFC proposal process in `docs/rfcs/` [CONTRIBUTING.md:110]().

For details on agent wiring and design-proposal workflows, see [Agent Skills and RFC Process](#7.3).

Sources: [AGENTS.md:75-79](), [CONTRIBUTING.md:110]()

---

## Technical Mapping: From Concept to Code

The following diagrams bridge natural language extension goals to concrete codebase entities.

### Benchmark Extension Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Add ManiSkill Benchmark'"]
        B["'Define Observations'"]
        C["'Compute Success'"]
    end

    subgraph "Code Entity Space"
        A --> D["StepBenchmark"]
        B --> E["make_obs()"]
        C --> G["get_result()"]
        D --> H["src/vla_eval/benchmarks/maniskill2/benchmark.py"]
    end

    subgraph "Configuration & Registry"
        H --> I["configs/benchmarks/maniskill2/eval.yaml"]
        I --> J["vla_eval.registry"]
    end
```
Sources: [CONTRIBUTING.md:86-96](), [src/vla_eval/benchmarks/base.py:1-50]()

### Model Server Extension Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        K["'Integrate OpenVLA Server'"]
        L["'Enable Action Chunking'"]
        M["'Manage Dependencies'"]
    end

    subgraph "Code Entity Space"
        K --> N["PredictModelServer"]
        N --> O["src/vla_eval/model_servers/openvla.py"]
        L --> P["ActionChunkBuffer"]
        M --> Q["PEP 723 Metadata Block"]
        O --> R["serve()"]
    end

    subgraph "CLI Execution"
        R --> S["vla-eval serve --config configs/model_servers/openvla.yaml"]
    end
```
Sources: [CONTRIBUTING.md:13-14](), [src/vla_eval/model_servers/predict.py:1-30](), [skills/add-model-server/SKILL.md:16-43]()

---

## Verification and Testing

Extensions are verified using the built-in smoke-testing and validation CLI (`vla-eval test`) [CONTRIBUTING.md:37-50]():

| Command | Purpose | Requirements |
| :--- | :--- | :--- |
| `vla-eval test --validate` | Validates configuration import strings. | None |
| `vla-eval test --benchmark` | Smoke-tests all benchmark adapters via `EchoModelServer`. | Docker + Benchmark Image |
| `vla-eval test --server` | Smoke-tests all model servers via `StubBenchmark`. | `uv` + GPU + Weights |
| `vla-eval test -c <config>` | Tests a specific model server or benchmark configuration. | Varies |

Sources: [CONTRIBUTING.md:37-50](), [src/vla_eval/cli/main.py:1-60]()

---

# Page: Adding a New Benchmark

# Adding a New Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [configs/README.md](configs/README.md)
- [configs/model_servers/molmobot/_base.yaml](configs/model_servers/molmobot/_base.yaml)
- [docker/build.sh](docker/build.sh)
- [docker/push.sh](docker/push.sh)
- [skills/add-benchmark/SKILL.md](skills/add-benchmark/SKILL.md)
- [skills/add-model-server/SKILL.md](skills/add-model-server/SKILL.md)
- [src/vla_eval/benchmarks/calvin/benchmark.py](src/vla_eval/benchmarks/calvin/benchmark.py)
- [src/vla_eval/benchmarks/libero/benchmark.py](src/vla_eval/benchmarks/libero/benchmark.py)
- [src/vla_eval/benchmarks/maniskill2/benchmark.py](src/vla_eval/benchmarks/maniskill2/benchmark.py)
- [src/vla_eval/benchmarks/mikasa/benchmark.py](src/vla_eval/benchmarks/mikasa/benchmark.py)
- [src/vla_eval/benchmarks/robocasa/benchmark.py](src/vla_eval/benchmarks/robocasa/benchmark.py)
- [src/vla_eval/benchmarks/robocerebra/benchmark.py](src/vla_eval/benchmarks/robocerebra/benchmark.py)
- [src/vla_eval/benchmarks/vlabench/benchmark.py](src/vla_eval/benchmarks/vlabench/benchmark.py)
- [src/vla_eval/runners/vector_runner.py](src/vla_eval/runners/vector_runner.py)

</details>



This page provides a step-by-step technical guide for integrating a new simulation benchmark into the `vla-eval` evaluation harness. The process involves creating a benchmark adapter under `src/vla_eval/benchmarks/<name>/`, implementing the required `Benchmark` or `StepBenchmark` interface methods and specs, writing a container `Dockerfile`, registering the image in build scripts, and authoring evaluation YAML configurations with smoke test frontmatter.

---

## 1. Overview and Design Principles

Integrating a benchmark requires bridging the gap between the universal `vla-eval` asynchronous execution protocol and the target physics simulator (e.g., MuJoCo, SAPIEN, Isaac Lab). Benchmarks execute inside containerized environments and interact with decoupled model servers via WebSockets.

The following diagram bridges natural language simulation concepts to concrete code entities in the harness.

**Figure 1: Conceptual to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task[""TaskInstruction""]
        Sim[""PhysicsSimulator""]
        Obs[""CameraObservation""]
        Act[""RobotAction""]
    end

    subgraph "Code Entity Space (vla_eval)"
        T_Dict[""TaskDict(dict[str, Any])""]
        B_Class[""StepBenchmarkSubclass""]
        O_Dict[""ObservationBatch(dict[str, Any])""]
        A_Arr[""ActionArray(np.ndarray)""]
    end

    Task -.-> T_Dict
    Sim -.-> B_Class
    Obs -.-> O_Dict
    Act -.-> A_Arr

    B_Class -- "get_tasks()" --> T_Dict
    B_Class -- "reset(task)" --> O_Dict
    B_Class -- "step(action)" --> O_Dict
```
**Sources:** [skills/add-benchmark/SKILL.md:12-65](), [src/vla_eval/benchmarks/libero/benchmark.py:57-126]()

---

## 2. Implementing the Benchmark Module

All benchmark adapters reside in `src/vla_eval/benchmarks/<name>/`. You must implement a class that subclasses `StepBenchmark` (or `VectorStepBenchmark` for multi-environment simulators).

### Required Methods and Lifecycle
1.  **`__init__(self, **kwargs)`**: Receives parameters from the YAML configuration `params:` section. Heavy simulator dependencies (e.g., `mujoco`, `gymnasium`) must be imported lazily inside methods to prevent registry import errors [skills/add-benchmark/SKILL.md:39-55]().
2.  **`get_tasks(self)`**: Returns a list of `Task` dictionaries (e.g., `{"name": str, ...}`) [src/vla_eval/benchmarks/libero/benchmark.py:163-177]().
3.  **`reset(self, task)`**: Initializes the simulation environment for the given task and returns the initial observation [src/vla_eval/benchmarks/maniskill2/benchmark.py:105-141]().
4.  **`step(self, action)`**: Executes the action dictionary and returns a `StepResult` dataclass containing observation, reward, done status, and info [src/vla_eval/benchmarks/maniskill2/benchmark.py:142-173]().
5.  **`cleanup(self)`**: Closes environments and releases simulator handles safely [src/vla_eval/benchmarks/libero/benchmark.py:130-137]().

**Sources:** [skills/add-benchmark/SKILL.md:50-76](), [src/vla_eval/benchmarks/libero/benchmark.py:57-137](), [src/vla_eval/benchmarks/maniskill2/benchmark.py:74-101]()

---

## 3. Containerization and Build Integration

Every benchmark must be packaged into a container image to isolate simulator dependencies.

### Dockerfile Structure
Create a Dockerfile at `docker/Dockerfile.<name>`. It typically builds upon the harness base image (`ghcr.io/allenai/vla-evaluation-harness/base`), installs simulator packages, and installs the harness in editable mode [docker/build.sh:44-89]().

### Build and Registry Registration
Register your benchmark in `docker/build.sh` by adding it to the `BENCHMARKS` array [docker/build.sh:31-31](). If the simulator requires proprietary or gated licenses (such as NVIDIA EULA), add an entry to the `EULA_GATED` dictionary [docker/build.sh:39-42](). Similarly, update `docker/push.sh` if the image is eligible for public registry push [docker/push.sh:40-42]().

**Sources:** [docker/build.sh:1-136](), [docker/push.sh:1-93](), [skills/add-benchmark/SKILL.md:26-37]()

---

## 4. Configuration and YAML Setup

Author evaluation configurations under `configs/benchmarks/<name>/`. 

### Configuration Structure and Smoke Frontmatter
YAML configuration files define server targets, docker runner options, and benchmark parameters. They can include smoke testing frontmatter directives to validate correctness during CI checks [configs/README.md:1-14]().

```yaml
server:
  url: "ws://localhost:8000"
docker:
  image: "ghcr.io/allenai/vla-evaluation-harness/my_bench"
benchmarks:
  - benchmark: "vla_eval.benchmarks.my_bench.benchmark:MyBenchmark"
    mode: sync
    episodes_per_task: 10
    params:
      suite: "default"
```

**Sources:** [configs/README.md:1-42](), [skills/add-benchmark/SKILL.md:50-57]()

---

## 5. Execution Pipeline

The orchestrator interacts with the benchmark adapter and model server through a structured event loop.

**Figure 2: Benchmark Execution Pipeline**
```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant B as BenchmarkAdapter
    participant S as PhysicsSimulator
    participant M as ModelServer

    O->>B: get_tasks()
    B-->>O: List[Task]
    
    loop Every Episode
        O->>B: reset(task)
        B->>S: env.reset()
        S-->>B: RawObservation
        B-->>O: InitialObservation
        
        loop Until done
            O->>M: send(Observation)
            M-->>O: receive(Action)
            O->>B: step(Action)
            B->>S: env.step(EnvAction)
            S-->>B: NextRawObservation
            B-->>O: StepResult
        end
    end
```
**Sources:** [skills/add-benchmark/SKILL.md:12-76](), [src/vla_eval/runners/vector_runner.py:70-132]()

---

## 6. Verification and Smoke Testing

After implementation, validate your integration using the command-line test harness:

1.  **Config Validation**: Run `vla-eval test --validate` to verify that all configuration paths and python module import strings resolve correctly [AGENTS.md:26-34]().
2.  **Smoke Execution**: Run `vla-eval test -c configs/benchmarks/<name>/<config>.yaml` to exercise the simulation loop using an echo model double without requiring heavy GPU weights [AGENTS.md:26-34](), [skills/add-benchmark/SKILL.md:78-95]().
3.  **Quality Checks**: Run `make check` and `make test` to ensure compliance with code style standards [AGENTS.md:17-20]().

**Sources:** [AGENTS.md:11-34](), [skills/add-benchmark/SKILL.md:77-98]()

---

# Page: Adding a New Model Server

# Adding a New Model Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [configs/model_servers/lerobot/_base.yaml](configs/model_servers/lerobot/_base.yaml)
- [configs/model_servers/lerobot/fastwam_libero.yaml](configs/model_servers/lerobot/fastwam_libero.yaml)
- [configs/model_servers/lerobot/groot_n17.yaml](configs/model_servers/lerobot/groot_n17.yaml)
- [configs/model_servers/lerobot/lingbot_va_libero.yaml](configs/model_servers/lerobot/lingbot_va_libero.yaml)
- [configs/model_servers/lerobot/molmoact2_libero.yaml](configs/model_servers/lerobot/molmoact2_libero.yaml)
- [configs/model_servers/lerobot/smolvla.yaml](configs/model_servers/lerobot/smolvla.yaml)
- [configs/model_servers/lerobot/vla_jepa_libero.yaml](configs/model_servers/lerobot/vla_jepa_libero.yaml)
- [configs/model_servers/lerobot/xvla.yaml](configs/model_servers/lerobot/xvla.yaml)
- [skills/add-benchmark/SKILL.md](skills/add-benchmark/SKILL.md)
- [skills/add-model-server/SKILL.md](skills/add-model-server/SKILL.md)
- [src/vla_eval/model_servers/__init__.py](src/vla_eval/model_servers/__init__.py)
- [src/vla_eval/model_servers/cogact.py](src/vla_eval/model_servers/cogact.py)
- [src/vla_eval/model_servers/dexbotic/cogact.py](src/vla_eval/model_servers/dexbotic/cogact.py)
- [src/vla_eval/model_servers/oft.py](src/vla_eval/model_servers/oft.py)
- [src/vla_eval/model_servers/openvla.py](src/vla_eval/model_servers/openvla.py)
- [src/vla_eval/model_servers/pi0.py](src/vla_eval/model_servers/pi0.py)
- [src/vla_eval/model_servers/rtc.py](src/vla_eval/model_servers/rtc.py)
- [src/vla_eval/model_servers/starvla.py](src/vla_eval/model_servers/starvla.py)
- [src/vla_eval/runners/vector_runner.py](src/vla_eval/runners/vector_runner.py)

</details>



This page provides a technical walkthrough for integrating a new Vision-Language-Action (VLA) model into the `vla-evaluation-harness`. Model servers operate as isolated server processes communicating with benchmark containers over a WebSocket and msgpack wire protocol, keeping benchmark and model dependencies completely decoupled [AGENTS.md:7-10]().

---

## 1. Architectural Foundations & Base Classes

The model server subsystem provides multiple abstractions depending on the model's execution pattern. Choosing the appropriate base class defines how the model manages concurrency, temporal history, and inference batches [skills/add-model-server/SKILL.md:18-22]().

- `ModelServer`: Low-level base class implementing raw WebSocket server logic and session tracking [src/vla_eval/model_servers/base.py]().
- `PredictModelServer`: Subclass designed for blocking, stateless or state-managed action prediction per observation, supporting optional batching via `predict_batch` and chunked outputs [src/vla_eval/model_servers/predict.py]().
- `DaemonModelServer`: Designed for per-episode real-time streaming loops where the model manages its own clock or background worker threads (e.g., real-time chunking frameworks like `KinetixRTCServer`) [src/vla_eval/model_servers/rtc.py]().

**Natural Language to Code Entity Mapping: Server Architectures**
```mermaid
graph TD
    subgraph "Natural Language Concept"
        NL1["Stateless Blocking Inference"]
        NL2["Real-Time Streaming / Background Worker"]
        NL3["Custom Async Protocol Handler"]
    end

    subgraph "Code Entity Space"
        NL1 --> C1["PredictModelServer (src/vla_eval/model_servers/predict.py)"]
        NL2 --> C2["DaemonModelServer (src/vla_eval/model_servers/daemons.py)"]
        NL3 --> C3["ModelServer (src/vla_eval/model_servers/base.py)"]
    end
```
Sources: [skills/add-model-server/SKILL.md:18-22](), [src/vla_eval/model_servers/__init__.py:6-10]()

---

## 2. Step 1 — PEP 723 uv Script and Dependencies

Each model server must be implemented as a standalone script using PEP 723 inline script metadata [src/vla_eval/model_servers/starvla.py:1-34](). This ensures isolated dependency resolution for distinct models (such as conflicting `torch` or `transformers` versions) [skills/add-model-server/SKILL.md:33-35]().

### Inline Dependency Metadata
The script header declares required Python versions, model-specific packages, and uses `[tool.uv.sources]` to link the local editable `vla-eval` package [src/vla_eval/model_servers/starvla.py:1-28]().

```python
# /// script
# requires-python = "~=3.11"
# dependencies = [
#     "vla-eval",
#     "torch>=2.2",
#     "transformers==4.40.1",
#     "numpy>=1.24",
# ]
#
# [tool.uv.sources]
# vla-eval = { path = "../../..", editable = true }
#
# [tool.uv]
# exclude-newer = "2026-11-02T00:20:00Z"
# ///
```
Sources: [src/vla_eval/model_servers/openvla.py:1-22](), [src/vla_eval/model_servers/starvla.py:1-34]()

---

## 3. Step 2 — Subclassing PredictModelServer and Spec Declarations

For most standard VLA models, subclass `PredictModelServer` [skills/add-model-server/SKILL.md:18](). The implementation must declare input and output specifications (`get_observation_spec`, `get_action_spec`, `get_observation_params`) and implement `predict()` or `predict_batch()` [skills/add-model-server/SKILL.md:49-56]().

### Required Interface Methods and Contracts

| Method | Role | Return Type / Contract |
| :--- | :--- | :--- |
| `get_observation_params()` | Requests benchmark inputs such as wrist cameras or proprioceptive states [skills/add-model-server/SKILL.md:51](). | `dict[str, Any]` |
| `get_action_spec()` | Declares action dimensionality and semantics (e.g., delta position, rotation, gripper) [src/vla_eval/model_servers/openvla.py:80-82](). | `dict[str, DimSpec]` |
| `get_observation_spec()` | Declares required observation keys and data formats [src/vla_eval/model_servers/openvla.py:83-85](). | `dict[str, DimSpec]` |
| `predict(obs, row)` | Computes actions for a single observation step [skills/add-model-server/SKILL.md:53](). | `{"actions": np.ndarray}` shaped `(action_dim,)` or `(chunk_size, action_dim)` |
| `predict_batch(obs, rows)` | Optional batch inference across multiple concurrent episodes [skills/add-model-server/SKILL.md:54](). | Batch action structure |
| `reset_episodes(rows)` | Batched initialization per episode session, resetting memory or chunk buffers [skills/add-model-server/SKILL.md:55](). | `dict[int, Exception] | None` |

**Natural Language to Code Entity Mapping: Interface Contracts**
```mermaid
graph TD
    subgraph "Natural Language Concept"
        NL1["Declare Action Format & Dimensions"]
        NL2["Request Wrist Camera & State"]
        NL3["Perform Single-Step Inference"]
        NL4["Perform Batched Inference"]
    end

    subgraph "Code Entity Space"
        NL1 --> C1["get_action_spec() (src/vla_eval/model_servers/openvla.py:80)"]
        NL2 --> C2["get_observation_params() (src/vla_eval/model_servers/openvla.py:77)"]
        NL3 --> C3["predict(obs, row) (src/vla_eval/model_servers/openvla.py:120)"]
        NL4 --> C4["predict_batch(obs, rows) (src/vla_eval/model_servers/cogact.py:129)"]
    end
```
Sources: [skills/add-model-server/SKILL.md:49-56](), [src/vla_eval/model_servers/openvla.py:77-137](), [src/vla_eval/model_servers/cogact.py:129-144]()

---

## 4. Step 3 — Entry Point and Serving Stack

Every server script must expose an executable entry point using `run_server` from `vla_eval.model_servers.serve` [src/vla_eval/model_servers/openvla.py:140-143](). This starts the WebSocket server control plane, handling handshake protocols, observation deserialization, and request routing to the model instance.

```python
if __name__ == "__main__":
    from vla_eval.model_servers.serve import run_server

    run_server(OpenVLAModelServer)
```
Sources: [src/vla_eval/model_servers/openvla.py:140-143](), [src/vla_eval/model_servers/cogact.py:147-150](), [src/vla_eval/model_servers/pi0.py:136-139]()

---

## 5. Step 4 — Configuration Files and Smoke Test Registration

### YAML Configuration Structure
Create a YAML configuration file under `configs/model_servers/<name>/<config>.yaml` (or leverage `extends: _base.yaml` for shared parameters) [skills/add-model-server/SKILL.md:39-41](). The `args` mapping defines keyword arguments passed to the model server constructor during launch.

```yaml
script: "src/vla_eval/model_servers/openvla.py"
args:
  model_path: "openvla/openvla-7b"
  unnorm_key: "libero_spatial"
  chunk_size: 1
```
Sources: [configs/model_servers/lerobot/xvla.yaml](), [skills/add-model-server/SKILL.md:39-41]()

### Smoke Test Registration
To enable automated testing via `vla-eval test`, register the configuration path in `SERVER_REGISTRY` within `src/vla_eval/cli/smoke.py` [AGENTS.md:26-34]().

```python
SERVER_REGISTRY: dict[str, str] = {
    "openvla": "configs/model_servers/openvla.yaml",
    # ...
}
```
Sources: [src/vla_eval/cli/smoke.py:101-116]()

---

## 6. Step 5 — Verification and Smoke Testing

Verify the new model server implementation using the harness smoke test framework. This initializes the server process via `uv`, validates dependency resolution, loads model weights, and executes test exchanges with a stub benchmark [skills/add-model-server/SKILL.md:75-80]().

```bash
vla-eval test --server openvla
```

This verification ensures:
1. **Environment Isolation**: `uv` successfully resolves script dependencies.
2. **Model Loading**: Checkpoints load correctly without memory or device errors.
3. **Protocol Compliance**: The WebSocket server correctly processes `MessageType.OBSERVATION` frames and returns properly shaped `MessageType.ACTION` payloads [AGENTS.md:7-10]().

Sources: [AGENTS.md:26-34](), [src/vla_eval/cli/smoke.py:164-173](), [skills/add-model-server/SKILL.md:75-90]()

---

# Page: Agent Skills and RFC Process

# Agent Skills and RFC Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rfcs/0001-realtime-evaluation.md](docs/rfcs/0001-realtime-evaluation.md)
- [docs/rfcs/0003-model-server-hierarchy.md](docs/rfcs/0003-model-server-hierarchy.md)
- [docs/rfcs/0004-benchmark-and-episode-execution.md](docs/rfcs/0004-benchmark-and-episode-execution.md)
- [docs/rfcs/0005-model-server-isolation.md](docs/rfcs/0005-model-server-isolation.md)
- [docs/rfcs/0007-batch-predict-model-server.md](docs/rfcs/0007-batch-predict-model-server.md)
- [docs/tuning-guide.md](docs/tuning-guide.md)
- [skills/run-evaluation/SKILL.md](skills/run-evaluation/SKILL.md)

</details>



The purpose of this page is to detail the agent skills, repository wiring (.claude/.agents), conventions (`CLAUDE.md`/`AGENTS.md`), and the design-proposal workflow (`docs/rfcs/`) used in `vla-evaluation-harness`.

---

## 1. Overview of Agent Skills (`skills/`)

The harness provides executable agent skills under `skills/` to standardize common contributions and workflows, such as adding benchmarks, adding model servers, and running evaluations. Each skill is encapsulated in a dedicated directory containing a `SKILL.md` file [skills/run-evaluation/SKILL.md:1-4]().

```
skills/
├── add-benchmark/
├── add-model-server/
└── run-evaluation/
    └── SKILL.md
```

### The `run-evaluation` Skill
The `run-evaluation` skill guides agents and contributors through executing, debugging, and scaling evaluations while maintaining strict evaluation conditions [skills/run-evaluation/SKILL.md:1-4](). It defines a structured six-phase workflow:
1. **Evaluation Plan:** Specify checkpoints, versioning, tasks, variations, episodes, seeds, and horizons [skills/run-evaluation/SKILL.md:13-22]().
2. **Preflight Checks:** Verify checkpoints, asset roots via `src/vla_eval/dirs.py`, server readiness (`/health`), and hardware resource limits [skills/run-evaluation/SKILL.md:23-35]().
3. **Baseline Run:** Execute isolated server and benchmark processes to validate observations, preprocessing, action application, and termination [skills/run-evaluation/SKILL.md:36-60]().
4. **Throughput Tuning:** Measure demand $\lambda(N)$ and supply $\mu(B)$ to optimize shards and batch sizes without sacrificing validity [skills/run-evaluation/SKILL.md:61-80]().
5. **Full Run and Recovery:** Execute sharded runs via shell scripts with shared evaluation IDs [skills/run-evaluation/SKILL.md:81-99]().
6. **Results and Reporting:** Export SQLite recordings (`recording-<eval-id>.sqlite`) and analyze metrics [skills/run-evaluation/SKILL.md:100-116]().

```mermaid
graph TD
    A["Evaluation Plan"] --> B["Preflight Checks"]
    B --> C["Baseline Run"]
    C --> D["Throughput Tuning"]
    D --> E["Full Run & Recovery"]
    E --> F["Results & Reporting"]

    subgraph "Skills Directory"
    S1["skills/add-benchmark/"]
    S2["skills/add-model-server/"]
    S3["skills/run-evaluation/SKILL.md"]
    end
```
*Sources: `skills/run-evaluation/SKILL.md`*

---

## 2. Repository Conventions (`CLAUDE.md` and `AGENTS.md`)

Assistant agents interacting with the repository adhere to strict conventions defined at the workspace root:

* **File Location & Navigation:** Configuration paths, benchmark adapters, and model servers must follow strict directory layouts (`configs/benchmarks/`, `configs/model_servers/`, `src/vla_eval/benchmarks/`, `src/vla_eval/model_servers/`).
* **Dependency Management:** All scripts and tools rely on `uv` for environment isolation and execution (`uv run`). Model servers use PEP 723 inline script metadata for Python-level isolation [docs/rfcs/0005-model-server-isolation.md:10-15]().
* **Strict Typing & Linting:** Code contributions must conform to Ruff formatting rules and type checking gates verified in CI workflows (`ci.yml`).

---

## 3. The Design-Proposal Workflow (`docs/rfcs/`)

Major architectural changes, abstractions, and protocol modifications follow a rigorous Request for Comments (RFC) process located in `docs/rfcs/`.

### RFC Lifecycle and Directory Layout
RFC documents are numbered sequentially and track architectural evolution from proposal to implementation:
* `docs/rfcs/0001-realtime-evaluation.md` — Real-time evaluation foundation [docs/rfcs/0001-realtime-evaluation.md:1-12]()
* `docs/rfcs/0003-model-server-hierarchy.md` — Model server class hierarchy [docs/rfcs/0003-model-server-hierarchy.md:1-16]()
* `docs/rfcs/0004-benchmark-and-episode-execution.md` — Benchmark ABC and episode execution [docs/rfcs/0004-benchmark-and-episode-execution.md:1-16]()
* `docs/rfcs/0005-model-server-isolation.md` — PEP 723 dependency isolation [docs/rfcs/0005-model-server-isolation.md:1-15]()
* `docs/rfcs/0007-batch-predict-model-server.md` — Batch prediction queues and dispatch loops [docs/rfcs/0007-batch-predict-model-server.md:1-16]()

```mermaid
graph LR
    P["Draft Proposal"] --> R["RFC Review"]
    R --> I["Status: Implemented"]
    I --> S["Superseded / Updated (e.g., RFC-0009 Vector API)"]

    subgraph "RFC Files"
    F1["docs/rfcs/0001-realtime-evaluation.md"]
    F2["docs/rfcs/0003-model-server-hierarchy.md"]
    F3["docs/rfcs/0004-benchmark-and-episode-execution.md"]
    F4["docs/rfcs/0007-batch-predict-model-server.md"]
    end
```
*Sources: `docs/rfcs/0001-realtime-evaluation.md`, `docs/rfcs/0003-model-server-hierarchy.md`, `docs/rfcs/0004-benchmark-and-episode-execution.md`, `docs/rfcs/0007-batch-predict-model-server.md`*

---

## 4. Integration of Skills, Agents, and RFCs

The synergy between agent skills, assistant guidelines, and RFC specifications ensures that new contributions maintain backward compatibility and adhere to core design tenets like real-time execution and asynchronous decoupling.

```mermaid
graph TB
    subgraph "Natural Language & Governance"
    SK["skills/ (add-benchmark, add-model-server, run-evaluation)"]
    AG["AGENTS.md & CLAUDE.md"]
    RFC["docs/rfcs/ Design Proposals"]
    end

    subgraph "Code Entity Space"
    OS["src/vla_eval/orchestrator.py"]
    MS["src/vla_eval/model_servers/predict.py"]
    BM["src/vla_eval/benchmarks/"]
    end

    SK -->|Guides Execution| OS
    RFC -->|Defines Contracts| MS
    AG -->|Enforces Rules| BM
```
*Sources: `skills/run-evaluation/SKILL.md`, `docs/rfcs/0004-benchmark-and-episode-execution.md`, `docs/rfcs/0007-batch-predict-model-server.md`*

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/leaderboard-validate.yml](.github/workflows/leaderboard-validate.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/update-data.yml](.github/workflows/update-data.yml)
- [experiments/measure_inference_delay.py](experiments/measure_inference_delay.py)
- [leaderboard/scripts/update_citations.py](leaderboard/scripts/update_citations.py)
- [tests/conftest.py](tests/conftest.py)

</details>



The `vla-evaluation-harness` employs a multi-layered testing strategy to ensure the reliability of the evaluation pipeline, the integrity of communication protocols, and the validity of benchmark configurations. The infrastructure is built on `pytest` for unit/integration testing, a custom smoke testing framework, and GitHub Actions quality gates.

For comprehensive details on unit and integration coverage, see [Unit and Integration Tests](#8.1). For details on automated enforcement and workflow pipelines, see [CI/CD Workflows](#8.2).

## Core Test Suite

The primary test suite utilizes `pytest` alongside `anyio` to handle asynchronous testing of WebSocket connections and concurrent episode execution [pyproject.toml:13-25](). These tests focus on the internal logic of the harness components, ranging from connection resilience to resource allocation.

To facilitate testing without requiring live model weights or heavy simulation environments, the suite uses test doubles defined in `tests/conftest.py`, such as `EchoModelServer` [tests/conftest.py:77-81]() and `RandomActionModelServer` [tests/conftest.py:84-94]().

**Smoke Test Discovery Logic**
```mermaid
graph TD
    subgraph "CLI Space"
        CMD["vla-eval test"] -- "discovers" --> ST["SmokeTest Object"]
    end

    subgraph "Registry Space"
        ST -- "references" --> BR["BENCHMARK_REGISTRY"]
        ST -- "references" --> SR["SERVER_REGISTRY"]
    end

    subgraph "Execution Space"
        BR -- "triggers" --> DK["Docker Container"]
        SR -- "triggers" --> UV["uv run Model Script"]
    end

    style CMD stroke-width:2px
    style ST stroke-dasharray: 5 5
```
Sources: [tests/conftest.py:77-94](), [.github/workflows/ci.yml:1-40]().

## Smoke Testing Framework

Beyond standard unit tests, the `vla-eval test` command provides a specialized smoke testing infrastructure. This system discovers and executes high-level integration tests to validate model servers and Dockerized benchmarks prior to full evaluation runs.

Categories include configuration validation, server reachability checks, and single-episode benchmark execution inside isolated container runtimes.

Sources: [.github/workflows/ci.yml:27-39]()

## CI Quality Gates

The project enforces strict quality standards through GitHub Actions workflows defined under `.github/workflows/` [.github/workflows/ci.yml:1-40](). Static analysis, type checking, and unit tests run automatically on every pull request.

**CI Pipeline and Quality Gates**
```mermaid
graph LR
    subgraph "CI Pipeline .github/workflows/ci.yml"
        PR["Pull Request"] --> TY["ty check"]
        PR --> RUFF["ruff check"]
        PR --> PYTEST["pytest tests/"]
    end

    style PR stroke-width:2px
```
Sources: [.github/workflows/ci.yml:1-39]()

For details on the specific GitHub Actions configurations, see [CI/CD Workflows](#8.2).

---

# Page: Unit and Integration Tests

# Unit and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vla_eval/benchmarks/base.py](src/vla_eval/benchmarks/base.py)
- [src/vla_eval/orchestrator.py](src/vla_eval/orchestrator.py)
- [src/vla_eval/recording.py](src/vla_eval/recording.py)
- [src/vla_eval/results/collector.py](src/vla_eval/results/collector.py)
- [src/vla_eval/results/export.py](src/vla_eval/results/export.py)
- [src/vla_eval/rotation.py](src/vla_eval/rotation.py)
- [src/vla_eval/runners/base.py](src/vla_eval/runners/base.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_backpressure.py](tests/test_backpressure.py)
- [tests/test_cli_recording.py](tests/test_cli_recording.py)
- [tests/test_daemons.py](tests/test_daemons.py)
- [tests/test_episode_ready.py](tests/test_episode_ready.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_recording_sqlite.py](tests/test_recording_sqlite.py)
- [tests/test_rotation.py](tests/test_rotation.py)
- [tests/test_vector.py](tests/test_vector.py)

</details>



This page details the testing infrastructure of the `vla-evaluation-harness`. The test suite is implemented using `pytest` and `anyio` to handle asynchronous WebSocket protocols, multi-process SQLite transactions, and distributed container execution environments under `tests/`.

## Test Suite Overview

The test suite validates components across the decoupled harness architecture. Because evaluation spans orchestrators, benchmark containers, and model servers, tests rely on stubs, mocks, and memory-backed test doubles (`tests/conftest.py` [tests/conftest.py:1-25]()).

| Test Module | Focus Area | Key Code Entities Tested |
|:---|:---|:---|
| `test_orchestrator.py` | Orchestration & Error Isolation | `Orchestrator`, `_shard_work_items`, `_merge_observation_params` [tests/test_orchestrator.py:16-18]() |
| `test_recording_sqlite.py` | SQLite Persistence & Export | `RecordingStore`, `StepRecorder`, `export_db` [tests/test_recording_sqlite.py:13-23]() |
| `test_vector.py` | Batched Vectorized Environments | `VectorStepBenchmark`, `Orchestrator` [tests/test_vector.py:16-19]() |
| `test_daemons.py` | Episode Daemons & Mailboxes | `Mailbox`, `DaemonModelServer`, `EpisodeContext` [tests/test_daemons.py:16-29]() |
| `test_cli_recording.py` | CLI Overrides & Flags | `cmd_run`, `_apply_record_video_override` [tests/test_cli_recording.py:9-22]() |

**Sources:** [tests/test_orchestrator.py:1-20](), [tests/test_recording_sqlite.py:1-25]()

---

## Connection, Protocol, and Watchdog Testing

Low-level communication and timing invariants are tested to ensure reliable message delivery over WebSockets.

### Data Flow: Protocol and Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'WebSocket Message Stream'"]
        B["'Numpy Array Serialization'"]
        C["'Stall Detection Watchdog'"]
    end

    subgraph "Code Entity Space"
        A --> MSG["Message (vla_eval.protocol.messages)"]
        B --> CODEC["NumpyCodec (vla_eval.protocol.numpy_codec)"]
        C --> WD["watchdog (vla_eval.watchdog)"]
    end

    MSG -->|transmitted via| CONN["Connection (vla_eval.connection)"]
    CODEC -->|encoded in| CONN
    WD -->|monitors| CONN
```
**Sources:** [src/vla_eval/orchestrator.py:20-23](), [tests/test_daemons.py:28-28]()

*   **Connection & Retries**: Tests verify that network degradation triggers exponential backoff inside `Connection` and correctly raises `ConnectionError` when thresholds are exceeded.
*   **Stall Watchdog**: Evaluates timeout triggers when inference loops hang without yielding step observations.

**Sources:** [src/vla_eval/orchestrator.py:20-23](), [tests/test_daemons.py:28-28]()

---

## Orchestration, Runners, and Vectorized Execution

The core execution engine is verified across sync, live, and vector modes [src/vla_eval/orchestrator.py:141-181]().

### Component Mapping: Orchestration Space

```mermaid
graph LR
    subgraph "Natural Language Space"
        ENV["'Vector Environment'"]
        ORCH["'Work-Queue Sharding'"]
        RUN["'Episode Runner'"]
    end

    subgraph "Code Entity Space"
        ENV --> VSB["VectorStepBenchmark (vla_eval.benchmarks.base)"]
        ORCH --> O["Orchestrator (vla_eval.orchestrator)"]
        RUN --> VER["VectorEpisodeRunner (vla_eval.runners.vector_runner)"]
    end

    O -->|distributes items to| VER
    VER -->|steps slots on| VSB
```
**Sources:** [src/vla_eval/orchestrator.py:87-97](), [src/vla_eval/benchmarks/base.py:9-10]()

*   **Work-Item Sharding**: `_shard_work_items` is tested for fixed-seed round-robin distribution ensuring shards never collect identical task-episode index pairings [src/vla_eval/orchestrator.py:87-97]().
*   **Vectorized Environments**: `test_vector.py` validates `VectorStepBenchmark` slot management, asynchronous slot resets, and error containment when individual simulation slots fail [tests/test_vector.py:24-97]().
*   **Observation Parameter Merging**: `_merge_observation_params` ensures server negotiation overrides or safely merges constructor arguments while dropping unrecognized keys [src/vla_eval/orchestrator.py:118-138]().

**Sources:** [src/vla_eval/orchestrator.py:87-138](), [tests/test_vector.py:24-97]()

---

## Recording, SQLite, and Export Tests

Persistence integrity, multi-writer coordination, and snapshot exports are tested in `tests/test_recording_sqlite.py`.

*   **SQLite Schema & UPSERT**: `RecordingStore` enforces SQLite >= 3.24 requirements for `UPSERT` semantics and verifies `json_patch` multi-writer field-unions on `step_rows` [src/vla_eval/recording.py:36-94](), [tests/test_recording_sqlite.py:86-120]().
*   **Numpy Serialization**: `_json_default` handles `numpy` arrays and scalars, preventing unparseable string conversions during JSON dumps [src/vla_eval/recording.py:29-34](), [tests/test_recording_sqlite.py:122-151]().
*   **Export Pipeline**: `export_db` uses `_recording_snapshot` to create a temporary backup database, avoiding active write locks while compiling per-episode JSONL files and benchmark aggregates [src/vla_eval/results/export.py:39-108]().

**Sources:** [src/vla_eval/recording.py:36-94](), [src/vla_eval/results/export.py:39-108](), [tests/test_recording_sqlite.py:86-151]()

---

## Daemons and Episode-Ready Testing

The asynchronous daemon infrastructure (`tests/test_daemons.py`) controls fine-grained execution scopes per episode.

*   **Mailbox Flow Control**: `Mailbox` supports `"latest"` (retaining only newest elements and tracking drops) and fixed-capacity FIFO policies with strict single-consumer checks [tests/test_daemons.py:46-86]().
*   **Episode Isolation**: Validates that exceptions raised within child task scopes (e.g., background model threads or asynchronous hooks) fail only the targeted episode without corrupting concurrent evaluations [tests/test_daemons.py:163-179]().
*   **Episode-Ready Handshake**: Verifies synchronization between `EPISODE_START` commands and `EPISODE_READY` responses from model servers.

**Sources:** [tests/test_daemons.py:46-179]()

---

## Docker Resources, Mirror, Shm, and Charliecloud

Infrastructure integration tests cover resource constraints and alternative container runtimes.

*   **Docker Resources**: Validates GPU allocation logic (`CUDA_VISIBLE_DEVICES` matrix partitioning) and CPU core pinning (`cpuset-cpus`).
*   **Mirror and Shared Memory**: Tests fallback registries and `--shm-size` adjustments for high-bandwidth image rendering payloads.
*   **Charliecloud Integration**: Validates unprivileged container execution via `ch-run`, squashfs image mounting, and nvidia driver injection without root daemon requirements.

**Sources:** [src/vla_eval/orchestrator.py:141-181]()

---

## Specialized Infrastructure: Backpressure, Rotation, Render, and Config Validation

*   **Backpressure Monitoring**: Verifies queue saturation handling inside `PredictModelServer` and batching engines when model inference lags behind observation generation rates.
*   **Action Chunking & Rotation**: Tests temporal action buffers (`ActionChunkBuffer`) and rotation helpers managing sliding execution windows.
*   **Render Backend Selection**: Ensures GPU/CPU render mode normalization and strict backend registration enforcement (e.g., failing fast if a benchmark lacks CPU rendering support) [src/vla_eval/benchmarks/base.py:58-92]().
*   **Config Validation**: `EvalConfig` dataclasses and validation loaders check schema integrity and type correctness before execution begins.

**Sources:** [src/vla_eval/benchmarks/base.py:58-92](), [src/vla_eval/orchestrator.py:176-178]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/general.yml](.github/ISSUE_TEMPLATE/general.yml)
- [.github/ISSUE_TEMPLATE/leaderboard_data.yml](.github/ISSUE_TEMPLATE/leaderboard_data.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/leaderboard-validate.yml](.github/workflows/leaderboard-validate.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/update-data.yml](.github/workflows/update-data.yml)
- [experiments/measure_inference_delay.py](experiments/measure_inference_delay.py)
- [leaderboard/scripts/update_citations.py](leaderboard/scripts/update_citations.py)

</details>



The `vla-evaluation-harness` utilizes GitHub Actions to maintain code quality, enforce type safety, execute comprehensive test suites, validate public leaderboard datasets, and automate documentation/site deployments. These workflows ensure that contributions to both the core evaluation harness and leaderboard infrastructure adhere to strict verification gates.

---

### Core Quality Gates and Publishing (`ci.yml`, `publish.yml`)

Code quality, static analysis, and test suites are executed via `.github/workflows/ci.yml` on every push and pull request [.github/workflows/ci.yml:1-10](). Package publishing to PyPI is automated via `.github/workflows/publish.yml` upon pushing version tags (`v*`) [.github/workflows/publish.yml:1-8]().

#### CI Jobs Breakdown
1. **`ty` (Type Checking)**: Uses `astral-sh/setup-uv` to run static type checks via `uv run --python 3.11 --dev ty check` [.github/workflows/ci.yml:12-18]().
2. **`ruff` (Linting & Formatting)**: Uses `astral-sh/ruff-action` to check lint rules (`ruff check`) and formatting compliance (`ruff format --check --diff`) [.github/workflows/ci.yml:19-26]().
3. **`Test (vla_eval)`**: Installs all extras and dev dependencies via `uv sync --python 3.11 --all-extras --dev` with `UV_TORCH_BACKEND: auto`, then runs `uv run pytest tests/` [.github/workflows/ci.yml:27-39]().
4. **`Test (leaderboard)`**: Installs leaderboard group dependencies with `--no-install-project` and runs `uv run pytest leaderboard/tests/` [.github/workflows/ci.yml:40-54]().

**Entity Interaction: CI Workflow Pipeline**
```mermaid
graph TD
    Push["Push / PR Event"] --> CI[".github/workflows/ci.yml"]
    CI --> JobTy["Job: ty"]
    CI --> JobRuff["Job: ruff"]
    CI --> JobVlaEval["Job: Test (vla_eval)"]
    CI --> JobLeaderboard["Job: Test (leaderboard)"]

    subgraph "Code Entity Space"
        JobTy --> TyCheck["ty check"]
        JobRuff --> RuffLint["ruff check / format"]
        JobVlaEval --> PytestVla["uv run pytest tests/"]
        JobLeaderboard --> PytestLb["uv run pytest leaderboard/tests/"]
    end
```
Sources: [.github/workflows/ci.yml:1-54]()

---

### Leaderboard Validation and Schema Enforcement

The `leaderboard-validate.yml` workflow acts as a gatekeeper for leaderboard data integrity [.github/workflows/leaderboard-validate.yml:1-11](). It triggers on pull requests modifying `leaderboard/data/**`, scripts, or benchmarks [.github/workflows/leaderboard-validate.yml:2-7]().

#### Validation Execution Steps
1. Checks out the repository with LFS enabled to retrieve tracked JSON blobs [.github/workflows/leaderboard-validate.yml:13-17]().
2. Sets up Python 3.11 [.github/workflows/leaderboard-validate.yml:18-20]().
3. Installs dependencies (`jsonschema`, `pyyaml`) [.github/workflows/leaderboard-validate.yml:21-21]().
4. Executes `python leaderboard/scripts/build_benchmarks_json.py --check` and `python leaderboard/scripts/validate.py` [.github/workflows/leaderboard-validate.yml:22-23]().

**Entity Interaction: Validation Workflow**
```mermaid
graph TD
    PR["Pull Request"] --> Trigger[".github/workflows/leaderboard-validate.yml"]
    Trigger --> Setup["actions/setup-python@v7"]
    Setup --> Install["pip install jsonschema pyyaml"]
    Install --> BuildCheck["python leaderboard/scripts/build_benchmarks_json.py --check"]
    BuildCheck --> RunVal["python leaderboard/scripts/validate.py"]
    RunVal --> Success["PR Status: Pass"]
    RunVal --> Failure["PR Status: Fail (Block Merge)"]

    subgraph "Code Entities"
        BuildCheck -- reads --> BenchmarksDir["leaderboard/benchmarks/*.md"]
        RunVal -- reads --> Results["leaderboard/data/leaderboard.json"]
    end
```
Sources: [.github/workflows/leaderboard-validate.yml:1-23]()

---

### Automated Data Synchronization (`update-data.yml`)

The `update-data.yml` workflow automates bi-weekly data collection on the 1st and 15th of each month at 06:00 UTC [.github/workflows/update-data.yml:1-5]().

#### Implementation Detail: Citation Updates
The workflow invokes `leaderboard/scripts/scan.py` and `leaderboard/scripts/update_citations.py` [.github/workflows/update-data.yml:33-36](). The citation script extracts unique arXiv IDs from `model_paper` and `reported_paper` fields in `leaderboard.json`, queries the Semantic Scholar batch API (`https://api.semanticscholar.org/graph/v1/paper/batch`), and stores updated counts in `citations.json` [leaderboard/scripts/update_citations.py:22-81]().

#### Data Flow: Bi-Weekly Update
1. **Fetch**: Scans paper metadata and fetches citation counts using `SEMANTIC_SCHOLAR_API_KEY` [.github/workflows/update-data.yml:28-36]().
2. **Validate**: Runs `validate.py` to ensure schema compliance [.github/workflows/update-data.yml:37-38]().
3. **PR Creation**: If changes occur, `peter-evans/create-pull-request` opens an automated PR on branch `update-leaderboard-data` [.github/workflows/update-data.yml:40-57]().

Sources: [.github/workflows/update-data.yml:1-57](), [leaderboard/scripts/update_citations.py:1-139]()

---

### Static Site Deployment (`pages.yml`)

The `pages.yml` workflow builds and deploys the static leaderboard site to GitHub Pages whenever changes are pushed to `main` under `leaderboard/` [.github/workflows/pages.yml:1-9]().

#### Deployment Steps
1. Checks out repository with LFS (`lfs: true`) [.github/workflows/pages.yml:21-26]().
2. Sets up Python 3.11 [.github/workflows/pages.yml:28-30]().
3. Runs verification scripts (`scan.py --check`, `update_citations.py`) [.github/workflows/pages.yml:32-35]().
4. Constructs the site bundle in `_site/leaderboard/` by copying frontend assets and data stores (`leaderboard.json`, `benchmarks.json`, `coverage.json`, `citations.json`) [.github/workflows/pages.yml:36-50]().
5. Deploys using `peaceiris/actions-gh-pages@v4` to the orphan `gh-pages` branch [.github/workflows/pages.yml:52-57]().

Sources: [.github/workflows/pages.yml:1-57]()

---

### Pull Request Management and Governance

To maintain repository hygiene, automated labeling and standardized templates govern pull requests and issues.

#### Auto-Labeling (`labeler.yml`)
The `labeler.yml` workflow triggers on pull request opening or synchronization [.github/workflows/labeler.yml:1-4](). It uses `actions/labeler` [.github/workflows/labeler.yml:14-16]() configured via `.github/labeler.yml` to automatically apply the `leaderboard` label whenever files under `leaderboard/` are modified [.github/labeler.yml:1-3]().

#### Issue and PR Templates
* **Pull Request Template**: `.github/PULL_REQUEST_TEMPLATE.md` mandates code quality checklist items including `make check` (ruff/ty), `make test` (pytest), smoke test command recording, and data validation steps [.github/PULL_REQUEST_TEMPLATE.md:1-23]().
* **Issue Templates**: Found under `.github/ISSUE_TEMPLATE/` (`general.yml`, `leaderboard_data.yml`, and `config.yml`) to standardize bug reports and data submissions [.github/ISSUE_TEMPLATE/general.yml:1-14](), [.github/ISSUE_TEMPLATE/leaderboard_data.yml:1-15](), [.github/ISSUE_TEMPLATE/config.yml:1-8]().

Sources: [.github/workflows/labeler.yml:1-16](), [.github/labeler.yml:1-3](), [.github/PULL_REQUEST_TEMPLATE.md:1-23](), [.github/ISSUE_TEMPLATE/general.yml:1-14](), [.github/ISSUE_TEMPLATE/leaderboard_data.yml:1-15](), [.github/ISSUE_TEMPLATE/config.yml:1-8]()

---

# Page: Leaderboard

# Leaderboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [leaderboard/CLAUDE.md](leaderboard/CLAUDE.md)
- [leaderboard/benchmarks/robomme.md](leaderboard/benchmarks/robomme.md)
- [leaderboard/data/citations.json](leaderboard/data/citations.json)
- [leaderboard/data/coverage.json](leaderboard/data/coverage.json)
- [leaderboard/data/extractions.json](leaderboard/data/extractions.json)
- [leaderboard/data/leaderboard.json](leaderboard/data/leaderboard.json)
- [leaderboard/data/scan_results.json](leaderboard/data/scan_results.json)
- [leaderboard/tests/test_scan_extracted_ids.py](leaderboard/tests/test_scan_extracted_ids.py)

</details>



The VLA Model Leaderboard provides a unified view of evaluation results for Vision-Language-Action (VLA) models across multiple robot simulation benchmarks. It serves as a central repository for tracking the state-of-the-art in the field, consolidating data from dozens of research papers into a searchable interface. Note that the leaderboard is a standalone static site located under `leaderboard/` and is entirely distinct from the runtime outputs produced by `vla-eval` [leaderboard/CLAUDE.md:1-10]().

### System Overview

The leaderboard architecture consists of three primary layers: data storage (`leaderboard/data/`), an automation and extraction pipeline (`leaderboard/scripts/`), and a static vanilla-JavaScript frontend (`leaderboard/site/`).

```mermaid
graph TD
    subgraph "Data Entity Space"
        LB["leaderboard/data/leaderboard.json"]
        CIT["leaderboard/data/citations.json"]
        COV["leaderboard/data/coverage.json"]
        EXT["leaderboard/data/extractions.json"]
    end

    subgraph "Pipeline & Validation Code Entity Space"
        SCAN["leaderboard/scripts/scan.py"]
        VAL["leaderboard/scripts/validate.py"]
        UPD["leaderboard/scripts/update_citations.py"]
    end

    subgraph "Frontend Code Entity Space"
        APP["leaderboard/site/app.js"]
        CSS["leaderboard/site/style.css"]
        HTML["leaderboard/site/index.html"]
    end

    SCAN --> EXT
    UPD --> CIT
    VAL --> LB
    LB --> APP
    CIT --> APP
    COV --> APP
    APP --> HTML
```
Sources: [leaderboard/data/coverage.json:1-128](), [leaderboard/CLAUDE.md:1-10](), [leaderboard/tests/test_scan_extracted_ids.py:1-80]()

### Leaderboard Frontend

The frontend is a lightweight, dependency-free web application located in `leaderboard/site/`. It provides pivot map construction, overview heatmap visualization, and detail modes that allow users to inspect task-level breakdowns. The application parses structured JSON payloads to support complex filtering, sorting, and provenance tooltips.

For details, see [Leaderboard Frontend](#9.1).

```mermaid
graph TD
    subgraph "Frontend Rendering Pipeline"
        JSON_IN["leaderboard/data/leaderboard.json"] --> PARSE["app.js / parseData()"]
        PARSE --> PIVOT["Pivot Map Construction"]
        PIVOT --> HEAT["Overview Heatmap Mode"]
        PIVOT --> DETAIL["Detail Mode & Task Breakdown"]
        HEAT --> DOM["leaderboard/site/index.html"]
        DETAIL --> DOM
    end
```
Sources: [leaderboard/data/leaderboard.json:1-3](), [leaderboard/CLAUDE.md:1-10]()

### Data Schema and Contributing

Leaderboard entries rely on strict JSON schemas defined in `leaderboard/data/leaderboard.json` alongside per-benchmark markdown specifications stored under `leaderboard/benchmarks/` (such as `leaderboard/benchmarks/robomme.md`). Data integrity is enforced via validation scripts (`validate.py`), and community contributions follow a standardized submission and review process.

For details, see [Data Schema and Contributing](#9.2).

Sources: [leaderboard/data/leaderboard.json:1-3](), [leaderboard/benchmarks/robomme.md:1-64]()

### Extraction and Data Pipeline

The automated extraction pipeline discovers literature via `leaderboard/scripts/scan.py`, processes papers using LLM extraction routines (`extract.py` and `refine.py`), aggregates coverage metrics into `leaderboard/data/coverage.json`, and tracks citation counts through `update_citations.py`. Storage utilizes both packed JSON structures and transient cache directories (tested in `leaderboard/tests/test_scan_extracted_ids.py`).

For details, see [Extraction and Data Pipeline](#9.3).

Sources: [leaderboard/data/coverage.json:1-128](), [leaderboard/tests/test_scan_extracted_ids.py:1-80]()

---

# Page: Leaderboard Frontend

# Leaderboard Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [leaderboard/README.md](leaderboard/README.md)
- [leaderboard/benchmarks/robocasa.md](leaderboard/benchmarks/robocasa.md)
- [leaderboard/scripts/build_benchmarks_json.py](leaderboard/scripts/build_benchmarks_json.py)
- [leaderboard/site/app.js](leaderboard/site/app.js)
- [leaderboard/site/index.html](leaderboard/site/index.html)
- [leaderboard/site/style.css](leaderboard/site/style.css)

</details>



The **Leaderboard Frontend** is a static, vanilla-JavaScript web application [leaderboard/site/app.js:2]() that serves as the primary visualization layer for Vision-Language-Action (VLA) model evaluation results. It consumes structured static JSON artifacts (`leaderboard.json`, `benchmarks.json`, `coverage.json`, `citations.json`) to provide interactive filtering, sorting, pivot mapping, heatmaps, and detail views of robot simulation benchmarks without relying on heavy frontend frameworks.

Sources: `[leaderboard/site/app.js:1-5]`, `[leaderboard/site/index.html:1-89]()`

---

## System Architecture & Initialization

The frontend initializes upon DOM load by fetching the primary JSON files asynchronously (`fetch('./leaderboard.json')`, `fetch('./benchmarks.json')`) [leaderboard/site/app.js:48-55](). Once loaded, it constructs an in-memory pivot map and renders the table and stats via `init()` [leaderboard/site/app.js:99-105]().

Title: Frontend Initialization and Data Flow
```mermaid
graph TD
    subgraph "Data Space (Static Files)"
        R["results.json"]
        B["benchmarks.json"]
        C["citations.json"]
        V["coverage.json"]
    end

    subgraph "Code Entity Space (app.js)"
        Init["DOMContentLoaded"] --> Fetch["fetch()"]
        Fetch --> BP["buildPivot()"]
        BP --> BOC["buildOverviewColumns()"]
        BOC --> CBC["computeBestByColumn()"]
        
        subgraph "Global State"
            PM["pivotMap"]
            MK["modelKeys"]
            BK["benchmarkKeys"]
        end
        
        CBC --> RT["renderTable()"]
        RT --> DOM["leaderboard-table"]
    end

    R -.-> BP
    B -.-> BP
    C -.-> RT
    V -.-> RT
```
Sources: `[leaderboard/site/app.js:48-98]`, `[leaderboard/site/app.js:101-152]()`

---

## Pivot Map Construction & View Modes

### Pivot Map (`buildPivot`)
The `buildPivot` function [leaderboard/site/app.js:108-152]() iterates through `data.results` to construct a nested lookup table (`pivotMap[model][benchmark]`), allowing $O(1)$ score retrieval per cell. It also extracts unique model keys (`modelKeys`) and benchmark keys (`benchmarkKeys`) [leaderboard/site/app.js:111-123](). 

Key performance and UI caches computed during pivot construction include:
*   **`suiteOnlyCache`**: Detects benchmarks that lack an overall score and consist solely of per-suite results [leaderboard/site/app.js:131-138]().
*   **`modelDisplayCache`**: Caches normalized model display names [leaderboard/site/app.js:140-145]().
*   **`bestByColumnCache`**: Pre-computes top scores per column for cell highlighting [leaderboard/site/app.js:147-151]().

### Overview Heatmap vs. Detail Modes
The interface operates in two primary visual modes controlled by `selectedBenchmark` [leaderboard/site/app.js:13]():
1.  **Overview Mode (`selectedBenchmark == null`)**: Displays a heatmap grid of models across all benchmarks. Benchmarks that define suites but no aggregate score are automatically expanded into individual suite columns via `buildOverviewColumns()` [leaderboard/site/app.js:155-166]().
2.  **Detail Mode (`selectedBenchmark != null`)**: Focuses on a single benchmark, displaying individual task scores, sub-metrics, and curator provenance metadata.

Sources: `[leaderboard/site/app.js:7-15]`, `[leaderboard/site/app.js:108-179]()`

---

## Filtering and Sorting System

Model records are filtered and sorted prior to pagination (`PAGE_SIZE = 50`) [leaderboard/site/app.js:25]() inside `renderTable`.

### Filtering Pipeline
*   **Benchmark Filter (`benchmark-filter`)**: Restricts rows to models that have entries for the selected benchmark [leaderboard/site/app.js:38]().
*   **Model Search (`model-search`)**: Case-insensitive substring filtering on model keys and display names [leaderboard/site/app.js:39]().
*   **Date Range (`date-from`, `date-to`)**: Filters models by publication month and year [leaderboard/site/app.js:40-41]().
*   **Citation Threshold (`min-citations`)**: Filters out papers below the specified citation count using `citations.json` data [leaderboard/site/app.js:42]().
*   **First-Party Toggle (`first-party-only`)**: Restricts results to primary paper-reported evaluations [leaderboard/site/app.js:43]().

### Sorting Logic
Sorting is managed via the `sortState` object [leaderboard/site/app.js:14](). Clicking table headers toggles ascending/descending directions, supporting numeric score comparison, date sorting (`_date`), and cross-benchmark heatmap sorting.

Sources: `[leaderboard/site/app.js:24-46]`, `[leaderboard/site/app.js:71-81]()`

---

## UI, CSS Layout, and Tooltips

The UI layout utilizes CSS variables and custom layout containers defined in `style.css` [leaderboard/site/style.css:3-15]() to support sticky table headers and horizontal scrolling viewports (`.table-wrapper`) [leaderboard/site/style.css:275-282]() for high-dimensional benchmark grids.

Title: CSS Layout State Management
```mermaid
graph LR
    subgraph "DOM State"
        T["table#leaderboard-table"]
    end

    subgraph "CSS Classes (style.css)"
        OM[".overview-mode"]
        DM[".detail-mode"]
    end

    subgraph "Behaviors"
        Sticky["Sticky Model Column"]
        Heatmap["Heatmap Backgrounds"]
        Curator["Curator Badges"]
    end

    T -- "selectedBenchmark == null" --> OM
    T -- "selectedBenchmark != null" --> DM

    OM --> Sticky
    OM --> Heatmap
    DM --> Curator
```
Sources: `[leaderboard/site/style.css:292-304]`, `[leaderboard/site/style.css:338-343]`

### Tooltip System
To display provenance and curator metadata without cluttering the dense table view, a single delegated event listener on `tbody` captures hover events (`mouseenter` / `mouseleave`) [leaderboard/site/app.js:86-96]() on cells tagged with `data-tip-curator` [leaderboard/site/app.js:89]().

Sources: `[leaderboard/site/app.js:86-96]`, `[leaderboard/site/style.css:152-160]()`

---

## Build Pipeline: `build_benchmarks_json.py`

Benchmark definitions are authored as Markdown files with YAML frontmatter under `leaderboard/benchmarks/*.md` (e.g., `robocasa.md`) [leaderboard/scripts/build_benchmarks_json.py:2-6](). 

The build script `leaderboard/scripts/build_benchmarks_json.py` parses these files, enforces canonical ordering (`FIELD_ORDER`) [leaderboard/scripts/build_benchmarks_json.py:37-51](), validates entries against `benchmarks.schema.json` via `jsonschema.Draft7Validator` [leaderboard/scripts/build_benchmarks_json.py:95-97](), and writes out `benchmarks.json` as a static build artifact.

Title: Benchmark Build Pipeline
```mermaid
graph TD
    subgraph "Source Space (Markdown Files)"
        BM["leaderboard/benchmarks/*.md"]
    end

    subgraph "Code Entity Space (build_benchmarks_json.py)"
        PF["_parse_frontmatter()"] --> ORD["_ordered()"]
        ORD --> VAL["jsonschema.Draft7Validator()"]
    end

    subgraph "Artifact Space"
        JSON["leaderboard/data/benchmarks.json"]
    end

    BM --> PF
    VAL --> JSON
```
Sources: `[leaderboard/scripts/build_benchmarks_json.py:54-111]`, `[leaderboard/scripts/build_benchmarks_json.py:141-144]()`

---

# Page: Data Schema and Contributing

# Data Schema and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [leaderboard/CONTRIBUTING.md](leaderboard/CONTRIBUTING.md)
- [leaderboard/benchmarks/libero.md](leaderboard/benchmarks/libero.md)
- [leaderboard/benchmarks/maniskill2.md](leaderboard/benchmarks/maniskill2.md)
- [leaderboard/benchmarks/molmospaces.md](leaderboard/benchmarks/molmospaces.md)
- [leaderboard/benchmarks/rlbench.md](leaderboard/benchmarks/rlbench.md)
- [leaderboard/benchmarks/roboarena.md](leaderboard/benchmarks/roboarena.md)
- [leaderboard/benchmarks/robochallenge.md](leaderboard/benchmarks/robochallenge.md)
- [leaderboard/benchmarks/robomme.md](leaderboard/benchmarks/robomme.md)
- [leaderboard/benchmarks/robotwin_v1.md](leaderboard/benchmarks/robotwin_v1.md)
- [leaderboard/benchmarks/robotwin_v2.md](leaderboard/benchmarks/robotwin_v2.md)
- [leaderboard/data/benchmarks.json](leaderboard/data/benchmarks.json)
- [leaderboard/data/benchmarks.schema.json](leaderboard/data/benchmarks.schema.json)
- [leaderboard/data/citations.json](leaderboard/data/citations.json)
- [leaderboard/data/coverage.json](leaderboard/data/coverage.json)
- [leaderboard/data/extractions.json](leaderboard/data/extractions.json)
- [leaderboard/data/leaderboard.json](leaderboard/data/leaderboard.json)
- [leaderboard/data/scan_results.json](leaderboard/data/scan_results.json)
- [leaderboard/scripts/scan.py](leaderboard/scripts/scan.py)
- [leaderboard/scripts/validate.py](leaderboard/scripts/validate.py)
- [leaderboard/tests/test_scan_extracted_ids.py](leaderboard/tests/test_scan_extracted_ids.py)

</details>



This page defines the data structures, schema files, validation rules, and contribution workflows for the VLA model leaderboard. The leaderboard data is organized into focused files under `leaderboard/data/`, with per-benchmark markdown protocols compiling into the benchmark registry [leaderboard/CONTRIBUTING.md:16-47]().

---

## 1. Data Schemas: leaderboard.json and benchmarks.json

Data is split into focused files under `leaderboard/data/` [leaderboard/CONTRIBUTING.md:16-27]():

| File | Contents |
| :--- | :--- |
| `leaderboard.json` | Curated entries containing `last_updated` and `results[]` [leaderboard/CONTRIBUTING.md:22-22]() |
| `benchmarks.json` | Benchmark registry (build artifact) [leaderboard/CONTRIBUTING.md:23-23]() |
| `citations.json` | Per-paper citation counts from Semantic Scholar [leaderboard/CONTRIBUTING.md:24-24]() |
| `coverage.json` | Per-benchmark coverage statistics [leaderboard/CONTRIBUTING.md:25-25]() |
| `extractions.json` | Packed per-paper extractions for reproducibility [leaderboard/CONTRIBUTING.md:26-26]() |

### Schemas and Single Source of Truth
Every field across data files is governed by strict JSON schemas located in `leaderboard/data/` [leaderboard/CONTRIBUTING.md:28-36]():
* `leaderboard.schema.json`: Validates final curated entries in `leaderboard.json` [leaderboard/CONTRIBUTING.md:34-34]().
* `benchmarks.schema.json`: Defines the registry shape for `benchmarks.json` [leaderboard/CONTRIBUTING.md:35-35]().
* `extraction.schema.json`: Validates individual paper extraction outputs [leaderboard/CONTRIBUTING.md:36-36]().
* `candidates.schema.json`: Defines candidate input structures for refinement [leaderboard/CONTRIBUTING.md:37-37]().

Per-benchmark protocols (Standard, Scoring, Checks, and Methodology axes) reside in markdown files under `leaderboard/benchmarks/{key}.md`. Their frontmatter compiles directly into `benchmarks.json` via `python leaderboard/scripts/build_benchmarks_json.py` [leaderboard/CONTRIBUTING.md:39-44]().

### Result Entry Schema
Result entries inline model metadata to remain self-contained:
```json
{
  "model": "openvla",
  "display_name": "OpenVLA",
  "params": "7B",
  "model_paper": "https://arxiv.org/abs/2406.09246",
  "benchmark": "libero",
  "weight_type": "finetuned",
  "overall_score": 85.7,
  "suite_scores": { "libero_spatial": 84.0 },
  "source_paper": "https://arxiv.org/abs/2406.09246",
  "curated_by": "opus 4.6",
  "date_added": "2026-03-02"
}
```

* **`weight_type`**: Must be `"shared"` (one checkpoint across all benchmarks) or `"finetuned"` (specifically tuned for the benchmark) [leaderboard/CONTRIBUTING.md:52-52](), [leaderboard/scripts/validate.py:44-46]().
* **`overall_score`**: Aggregate score used for ranking. Must be `null` when non-standard protocol subsets are evaluated.
* **`curated_by`**: Set to AI model name for automated extractions or GitHub handles for human verification.

Sources: [leaderboard/CONTRIBUTING.md:16-57](), [leaderboard/data/benchmarks.schema.json:1-67]()

---

## 2. Validation and Enforcement (`validate.py`)

The validation utility `leaderboard/scripts/validate.py` enforces structural integrity, score ranges, formatting conventions, and external leaderboard policies [leaderboard/scripts/validate.py:1-131]().

### Enforcement Rules
1. **Schema Validation**: Uses `jsonschema.Draft7Validator` against `leaderboard.schema.json` [leaderboard/scripts/validate.py:27-30]().
2. **Score Range Checks**: Asserts that `overall_score`, `suite_scores`, and `task_scores` values fall within the `[lo, hi]` range defined in `benchmarks.json` [leaderboard/scripts/validate.py:33-86]().
3. **Weight Type & Key Validation**: Enforces valid `weight_type` values (`shared` or `finetuned`) and ensures standard suite/task keys match declared benchmark properties [leaderboard/scripts/validate.py:43-86]().
4. **External Leaderboard Policy**: Asserts that benchmarks marked with `external_only: true` contain zero entries in `leaderboard.json` [leaderboard/scripts/validate.py:117-130]().
5. **Canonical Formatting & Sorting**: Enforces indentation, trailing newlines, and sorting by `(benchmark, model)` pairs [leaderboard/scripts/validate.py:102-114]().

### Validation Pipeline Architecture

```mermaid
graph TD
    subgraph "Data Inputs"
    LJ["leaderboard.json"]
    BJ["benchmarks.json"]
    CJ["citations.json"]
    end

    subgraph "Validation Functions in validate.py"
    LJ --> VS["validate_schema()"]
    VS --> VSR["validate_score_ranges()"]
    VSR --> VSF["validate_sort_and_format()"]
    VSF --> VO["validate_official_leaderboard_policy()"]
    VO --> VC["validate_citations()"]
    end

    CJ --> VC
    BJ --> VSR
    VC --> Exit["Exit Code 0/1"]

    style LJ fill:#fff,stroke:#000,stroke-width:2px
    style BJ fill:#fff,stroke:#000,stroke-width:2px
    style CJ fill:#fff,stroke:#000,stroke-width:2px
    style VS fill:#fff,stroke:#000,stroke-width:2px
    style VSR fill:#fff,stroke:#000,stroke-width:2px
    style VSF fill:#fff,stroke:#000,stroke-width:2px
    style VO fill:#fff,stroke:#000,stroke-width:2px
    style VC fill:#fff,stroke:#000,stroke-width:2px
    style Exit fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 1: Execution flow of validation checks bridging input files to validation functions in `validate.py`.*

Sources: [leaderboard/scripts/validate.py:22-160]()

---

## 3. Benchmark Protocols & External Leaderboard Policy

### SimplerEnv Protocol and Suffix Rules
SimplerEnv requires evaluating separate dimensions without averaging them into a single global score. 
* `overall_score` must be `null`.
* Task keys in `task_scores` must end with either `_vm` (Visual Matching) or `_va` (Variant Aggregation) to denote the exact evaluation protocol [leaderboard/scripts/validate.py:87-91]().

### External-Only Policy
Benchmarks whose authors maintain dedicated external platforms (such as RoboTwin 2.0 [`robotwin_v2`] and MolmoSpaces-Bench [`molmospaces`]) are designated as **external-only** [leaderboard/CONTRIBUTING.md:74-81](), [leaderboard/benchmarks/robotwin_v2.md:1-23](), [leaderboard/benchmarks/molmospaces.md:1-24]().
* Set `external_only: true` and `official_leaderboard: <url>` in the benchmark's markdown frontmatter [leaderboard/CONTRIBUTING.md:78-78]().
* `leaderboard.json` must contain **zero** rows for these benchmarks; `validate.py` actively rejects any mirrored rows [leaderboard/CONTRIBUTING.md:79-79](), [leaderboard/scripts/validate.py:117-130]().

Sources: [leaderboard/CONTRIBUTING.md:74-81](), [leaderboard/scripts/validate.py:85-130](), [leaderboard/benchmarks/robotwin_v2.md:1-23]()

---

## 4. Provenance and Reproductions

To avoid score drift, the leaderboard tracks provenance through precise model key assignment:
* **Original Authors**: Uses standard model keys (e.g., `openvla`) referencing the original paper [leaderboard/CONTRIBUTING.md:51-53]().
* **Third-Party Re-trainings**: Must use a distinct model key with a descriptive suffix (e.g., `openvla_repro_by_B`) [leaderboard/CONTRIBUTING.md:51-53]().

---

## 5. Automated Extraction Pipeline & Contributing Workflow

Paper-sourced entries and coverage metrics are maintained via automated extraction scripts in `leaderboard/scripts/`:

```mermaid
graph TD
    Scan["scan.py S2 API Citations"] --> ScanRes["data/scan_results.json"]
    ScanRes --> Ext["extract.py run --from-scan"]
    Ext --> Cache[".cache/extractions/"]
    Cache --> Ref["refine.py main"]
    Ref --> LJ["leaderboard.json"]
    Scan --> Cov["data/coverage.json"]

    style Scan fill:#fff,stroke:#000,stroke-width:2px
    style ScanRes fill:#fff,stroke:#000,stroke-width:2px
    style Ext fill:#fff,stroke:#000,stroke-width:2px
    style Cache fill:#fff,stroke:#000,stroke-width:2px
    style Ref fill:#fff,stroke:#000,stroke-width:2px
    style LJ fill:#fff,stroke:#000,stroke-width:2px
    style Cov fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 2: Data pipeline mapping script entrypoints (`scan.py`, `extract.py`, `refine.py`) to output data artifacts.*

### Submitting New Results
1. **Git LFS Setup**: Ensure Git LFS hooks are initialized to pull large data files [leaderboard/CONTRIBUTING.md:5-12]():
   ```bash
   git lfs install
   git lfs pull
   ```
2. **Add Entries**: Insert curated entries into `leaderboard.json` and update `last_updated` [leaderboard/CONTRIBUTING.md:49-53]().
3. **Validate and Format**: Run the validation script with auto-fixing enabled [leaderboard/CONTRIBUTING.md:55-56]():
   ```bash
   python leaderboard/scripts/validate.py --fix
   ```
4. **Rebuild Benchmarks Registry**: If benchmark markdown headers changed, regenerate `benchmarks.json` [leaderboard/CONTRIBUTING.md:41-45]():
   ```bash
   python leaderboard/scripts/build_benchmarks_json.py
   ```
5. **Test Locally**: Launch a local static server to review changes [leaderboard/CONTRIBUTING.md:60-60]():
   ```bash
   cd leaderboard/site && python -m http.server
   ```

Sources: [leaderboard/CONTRIBUTING.md:1-90](), [leaderboard/scripts/scan.py:1-45]()

---

# Page: Extraction and Data Pipeline

# Extraction and Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/leaderboard-validate.yml](.github/workflows/leaderboard-validate.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/update-data.yml](.github/workflows/update-data.yml)
- [experiments/measure_inference_delay.py](experiments/measure_inference_delay.py)
- [leaderboard/benchmarks/robomme.md](leaderboard/benchmarks/robomme.md)
- [leaderboard/data/candidates.schema.json](leaderboard/data/candidates.schema.json)
- [leaderboard/data/citations.json](leaderboard/data/citations.json)
- [leaderboard/data/coverage.json](leaderboard/data/coverage.json)
- [leaderboard/data/extraction.schema.json](leaderboard/data/extraction.schema.json)
- [leaderboard/data/extractions.json](leaderboard/data/extractions.json)
- [leaderboard/data/leaderboard.json](leaderboard/data/leaderboard.json)
- [leaderboard/data/leaderboard.schema.json](leaderboard/data/leaderboard.schema.json)
- [leaderboard/data/scan_results.json](leaderboard/data/scan_results.json)
- [leaderboard/scripts/extract.py](leaderboard/scripts/extract.py)
- [leaderboard/scripts/refine.py](leaderboard/scripts/refine.py)
- [leaderboard/scripts/update_citations.py](leaderboard/scripts/update_citations.py)
- [leaderboard/tests/test_extract_usage_limit.py](leaderboard/tests/test_extract_usage_limit.py)
- [leaderboard/tests/test_scan_extracted_ids.py](leaderboard/tests/test_scan_extracted_ids.py)

</details>



The Extraction and Data Pipeline is a comprehensive ETL (Extract, Transform, Load) and LLM-driven inference framework responsible for discovering research papers, extracting benchmark scores from HTML/LaTeXML publications, refining raw extractions into canonical leaderboard entries, tracking citation counts via Semantic Scholar, and automating bi-weekly updates through GitHub Actions.

---

## Pipeline Overview and Data Flow

The data pipeline transitions unstructured research publications into structured, validated leaderboard data stores. It combines deterministic parsing, LaTeXML-to-Markdown conversion, schema validation, and multi-stage LLM processing.

### Natural Language to Code Entity Space: Extraction Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PaperDiscovery[""Paper Discovery & S2 Search""]
        HTMLParsing[""HTML/LaTeXML Paper Parsing""]
        ScoreExtraction[""LLM Score Extraction""]
        CandidateRefinement[""Deterministic Candidate Building""]
        CitationSync[""Semantic Scholar Citation Fetch""]
    end

    subgraph "CodeEntitySpace"
        ScanPy[""leaderboard/scripts/scan.py""]
        ExtractPy[""leaderboard/scripts/extract.py: _html_to_markdown()""]
        LiftLateXML[""leaderboard/scripts/extract.py: _lift_latexml()""]
        RefinePy[""leaderboard/scripts/refine.py: build_candidates()""]
        ComputeOverall[""leaderboard/scripts/refine.py: _compute_overall()""]
        UpdateCitations[""leaderboard/scripts/update_citations.py: fetch_citation_counts_batch()""]
        ValidatePy[""leaderboard/scripts/validate.py""]
    end

    PaperDiscovery --> ScanPy
    HTMLParsing --> LiftLateXML
    LiftLateXML --> ExtractPy
    ScoreExtraction --> ExtractPy
    CandidateRefinement --> RefinePy
    CandidateRefinement --> ComputeOverall
    CitationSync --> UpdateCitations
    
    ExtractPy --> ExtractionsJSON[""data/extractions.json""]
    RefinePy --> LeaderboardJSON[""data/leaderboard.json""]
    UpdateCitations --> CitationsJSON[""data/citations.json""]
    ExtractionsJSON --> ValidatePy
    LeaderboardJSON --> ValidatePy
```
Sources: `leaderboard/scripts/extract.py` [1-194](), `leaderboard/scripts/refine.py` [1-127](), `leaderboard/scripts/update_citations.py` [37-81]()

---

## Paper Discovery and Fetching (`scan.py`)

Paper discovery identifies relevant preprints and publications across robotics and vision-language-action (VLA) benchmarks. 

- **Scan Pool Generation**: The discovery process leverages Semantic Scholar APIs and local caching mechanisms to compile candidate papers into `data/scan_results.json` [leaderboard/scripts/extract.py:22-23]().
- **Caching Layer**: Fetched HTML files and intermediary assets are stored locally under `.cache/papers/` to support offline processing and eliminate redundant network calls [leaderboard/scripts/extract.py:60]().
- **Failure Tracking**: Network or parsing failures are isolated and recorded in `fetch_failures.json` using thread-safe locking mechanisms (`_failures_lock = threading.Lock()`) [leaderboard/scripts/extract.py:68-76]().

Sources: `leaderboard/scripts/extract.py` [55-78]()

---

## LLM Extraction and Refinement (`extract.py` and `refine.py`)

The extraction system operates via a two-stage pipeline: raw score extraction via LLMs (`extract.py`), followed by deterministic candidate building and cross-paper consolidation (`refine.py`).

### `extract.py`: HTML-to-Markdown and LLM Extraction

Arxiv HTML publications (`arxiv.org/html`) render tables using custom LaTeXML classes (e.g., `<span class="ltx_tabular">`) rather than native HTML elements (`<table>`) [leaderboard/scripts/extract.py:127-130](). `extract.py` transforms these elements to ensure standard Markdown converters produce well-formed pipe-tables.

- **LaTeXML Lifting**: `_lift_latexml(html: str)` rewrites LaTeXML spans into standard HTML table structures (`table`, `thead`, `tbody`, `tr`, `th`, `code`) while extracting inline math block attributes (`alttext`) into `$...$` LaTeX format [leaderboard/scripts/extract.py:143-175]().
- **Markdown Conversion**: `_html_to_markdown(html: str)` applies `markdownify` on the lifted HTML, stripping script and style tags and formatting headings in ATX style [leaderboard/scripts/extract.py:178-192]().
- **Packed vs. Cache Storage**: Individual extraction runs store outputs per paper under `.cache/extractions/` (cache storage). Upon completion, runs are packed into the authoritative `data/extractions.json` file (packed storage) [leaderboard/scripts/extract.py:19-28]().

### `refine.py`: Deterministic Candidate Building & Normalization

`refine.py` executes a two-stage refinement workflow: a deterministic Python pre-step (`build_candidates()`) followed by an LLM agent consolidation pass [leaderboard/scripts/refine.py:10-21]().

- **Overall Score Calculation**: `_compute_overall(benchmark: str, suite: dict, task: dict)` evaluates suite and task scores against aggregation rules defined in `data/benchmarks.json`, computing arithmetic means rounded to one decimal place [leaderboard/scripts/refine.py:133-146]().
- **Bibkey Normalization**: `_normalize_bibkey(model: str)` and `_expand_bibkey_year(bibkey: str)` enforce 4-digit year standardization on model identifiers (e.g., `kim24openvla` $\rightarrow$ `kim2024openvla`) joined by double underscores (`__`) [leaderboard/scripts/refine.py:91-114]().
- **Schema Validation**: Final outputs must strictly conform to `data/leaderboard.schema.json`, which enforces properties such as model naming conventions, date formats, and mutual exclusivity between official scores and unranked `reported_avg` metrics [leaderboard/data/leaderboard.schema.json:1-76]().

### Natural Language to Code Entity Space: Refinement Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawExtractions[""Raw Extractions JSON""]
        ProtocolGates[""Protocol Validation Gate""]
        ScoreAggregation[""Overall Score Computation""]
        BibkeyNormalization[""Bibkey & Year Normalization""]
        SchemaEnforcement[""Leaderboard Schema Validation""]
    end

    subgraph "CodeEntitySpace"
        LoadExtractions[""leaderboard/scripts/refine.py: _load_all_extractions()""]
        BuildCandidates[""leaderboard/scripts/refine.py: build_candidates()""]
        ComputeOverallScore[""leaderboard/scripts/refine.py: _compute_overall()""]
        NormBibkey[""leaderboard/scripts/refine.py: _normalize_bibkey()""]
        ValidateSchema[""leaderboard/scripts/validate.py""]
    end

    RawExtractions --> LoadExtractions
    LoadExtractions --> BuildCandidates
    BuildCandidates --> ProtocolGates
    ProtocolGates --> ComputeOverallScore
    ScoreAggregation --> ComputeOverallScore
    ComputeOverallScore --> NormBibkey
    BibkeyNormalization --> NormBibkey
    NormBibkey --> ValidateSchema
    SchemaEnforcement --> ValidateSchema
```
Sources: `leaderboard/scripts/refine.py` [33-125](), `leaderboard/data/leaderboard.schema.json` [1-76]()

Sources: `leaderboard/scripts/extract.py` [1-194](), `leaderboard/scripts/refine.py` [1-127](), `leaderboard/data/leaderboard.schema.json` [1-76]()

---

## Citation and Coverage Tracking (`update_citations.py` and `coverage.json`)

The pipeline tracks impact metrics and documentation coverage via automated citation sync scripts and statistical aggregators.

### `update_citations.py`

`update_citations.py` queries the Semantic Scholar Batch API to maintain paper impact metrics.

- **ArXiv Extraction**: Scans `data/leaderboard.json` for unique ArXiv IDs within `model_paper` and `reported_paper` fields using regular expressions (`_arxiv_id_of`) [leaderboard/scripts/update_citations.py:32-35, 99-105]().
- **Batch API Requests**: Batches up to 500 paper identifiers (`ARXIV:{aid}`) into requests targeting `https://api.semanticscholar.org/graph/v1/paper/batch` [leaderboard/scripts/update_citations.py:25-45]().
- **Rate Limit Handling**: Implements exponential backoff and a 10-second retry delay upon encountering HTTP status `429` (Rate Limited), alongside API key injection via `SEMANTIC_SCHOLAR_API_KEY` [leaderboard/scripts/update_citations.py:47-63]().
- **Output Generation**: Writes updated citation mappings to `data/citations.json` [leaderboard/data/citations.json:1-301](), updating summary step outputs for GitHub Actions integration [leaderboard/scripts/update_citations.py:123-136]().

### Coverage Aggregation (`coverage.json`)

`data/coverage.json` aggregates repository-wide metrics powering the frontend overview panels.

- **Global Metrics**: Tracks `total_models`, `total_results`, and `total_papers_reviewed` [leaderboard/data/coverage.json:3-5]().
- **Benchmark-Specific Stats**: Maps individual benchmarks (e.g., `libero`, `calvin`, `maniskill2`, `robocasa`) to display names, ArXiv identifiers, citing paper counts, and leaderboard entries [leaderboard/data/coverage.json:6-127]().

Sources: `leaderboard/scripts/update_citations.py` [1-140](), `leaderboard/data/coverage.json` [1-128]()

---

## Bi-Weekly Automation Workflow (`update-data.yml`)

The entire extraction, citation fetching, and validation pipeline is fully automated via the GitHub Actions workflow defined in `.github/workflows/update-data.yml`.

### Execution Steps and Schedule

- **Cron Schedule**: Automatically triggered bi-weekly on the 1st and 15th of every month at 06:00 UTC (`0 6 1,15 * *`), with manual dispatch support (`workflow_dispatch`) [.github/workflows/update-data.yml:1-5]().
- **Git LFS Smudging**: Checks out code with `lfs: true` to ensure LFS pointers for `leaderboard.json` and associated data stores are correctly resolved before ETL scripts execute [.github/workflows/update-data.yml:15-19]().
- **Workflow Pipeline Sequence**:

```mermaid
sequenceDiagram
    participant GH as GitHub Actions (update-data.yml)
    participant Scan as leaderboard/scripts/scan.py
    participant Citations as leaderboard/scripts/update_citations.py
    participant Validate as leaderboard/scripts/validate.py
    participant PR as peter-evans/create-pull-request

    GH->>Scan: Run paper scan discovery
    Scan-->>GH: Updated scan results
    GH->>Citations: Run update_citations.py --fetch (with SEMANTIC_SCHOLAR_API_KEY)
    Citations-->>GH: Updated citations.json
    GH->>Validate: Run leaderboard/scripts/validate.py
    Validate-->>GH: Schema & protocol verification passed
    GH->>PR: Create or update PR (branch: update-leaderboard-data)
```
Sources: `.github/workflows/update-data.yml` [1-58]()

Sources: `.github/workflows/update-data.yml` [1-58]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [configs/benchmarks/robotwin/README.md](configs/benchmarks/robotwin/README.md)
- [configs/benchmarks/robotwin/xvla.yaml](configs/benchmarks/robotwin/xvla.yaml)
- [configs/model_servers/xvla/README.md](configs/model_servers/xvla/README.md)
- [configs/model_servers/xvla/robotwin.yaml](configs/model_servers/xvla/robotwin.yaml)
- [docs/architecture.md](docs/architecture.md)
- [docs/reproductions/README.md](docs/reproductions/README.md)
- [docs/reproductions/data/starvla-libero/LIBEROBenchmark_libero_spatial.json](docs/reproductions/data/starvla-libero/LIBEROBenchmark_libero_spatial.json)
- [docs/reproductions/data/xvla-robotwin/episodes.json](docs/reproductions/data/xvla-robotwin/episodes.json)
- [docs/reproductions/dexbotic.md](docs/reproductions/dexbotic.md)
- [docs/reproductions/groot.md](docs/reproductions/groot.md)
- [docs/reproductions/openpi.md](docs/reproductions/openpi.md)
- [docs/reproductions/running-guide.md](docs/reproductions/running-guide.md)
- [docs/reproductions/starvla.md](docs/reproductions/starvla.md)
- [docs/reproductions/xvla.md](docs/reproductions/xvla.md)
- [src/vla_eval/benchmarks/base.py](src/vla_eval/benchmarks/base.py)
- [src/vla_eval/benchmarks/robotwin/benchmark.py](src/vla_eval/benchmarks/robotwin/benchmark.py)
- [src/vla_eval/cli/main.py](src/vla_eval/cli/main.py)
- [src/vla_eval/cli/smoke.py](src/vla_eval/cli/smoke.py)
- [src/vla_eval/connection.py](src/vla_eval/connection.py)
- [src/vla_eval/model_servers/base.py](src/vla_eval/model_servers/base.py)
- [src/vla_eval/orchestrator.py](src/vla_eval/orchestrator.py)
- [src/vla_eval/recording.py](src/vla_eval/recording.py)
- [src/vla_eval/results/collector.py](src/vla_eval/results/collector.py)
- [src/vla_eval/results/export.py](src/vla_eval/results/export.py)
- [src/vla_eval/runners/base.py](src/vla_eval/runners/base.py)
- [src/vla_eval/runners/live_runner.py](src/vla_eval/runners/live_runner.py)
- [src/vla_eval/runners/sync_runner.py](src/vla_eval/runners/sync_runner.py)
- [src/vla_eval/specs.py](src/vla_eval/specs.py)
- [tests/test_connection.py](tests/test_connection.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_recording_sqlite.py](tests/test_recording_sqlite.py)
- [tests/test_robotwin_actions.py](tests/test_robotwin_actions.py)
- [tests/test_vector.py](tests/test_vector.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, domain concepts, wire protocols, and architectural entities used throughout `vla-evaluation-harness`. It serves as a comprehensive reference for developers, contributors, and operators navigating the source code and configuration files.

---

## Core Architectural Entities

### Orchestrator
The central control authority that manages the lifecycle of an evaluation run. It parses configurations, coordinates shard distribution, manages container execution, and iterates through tasks and episodes.
*   **Implementation**: `Orchestrator` class in [src/vla_eval/orchestrator.py:141-164]().
*   **Key Function**: `run()` handles the sequential or sharded execution of benchmarks defined in the configuration [src/vla_eval/orchestrator.py:181-220]().

### Benchmark
An abstraction layer representing a robot simulation environment. It decouples environment-specific APIs (such as LIBERO, CALVIN, SimplerEnv) from the core harness.
*   **Implementation**: `Benchmark` and `StepBenchmark` ABCs in [src/vla_eval/benchmarks/base.py:1-60]().
*   **Key Methods**: `get_tasks()`, `start_episode()`, `apply_action()`, `get_observation()`, `is_done()`, and `get_result()`.

### EpisodeRunner
A strategy object that defines *how* an episode is executed by driving the interaction between a `Benchmark` and a `Connection`.
*   **SyncEpisodeRunner**: Executes in a lock-step "Observation -> Action -> Step" loop where the environment pauses for model inference [src/vla_eval/runners/sync_runner.py:1-40]().
*   **LiveEpisodeRunner**: Executes in real-time wall-clock pacing using a `Clock` and an `ActionBuffer` for hold actions [src/vla_eval/runners/live_runner.py:41-65]().
*   **VectorEpisodeRunner**: Executes batched parallel environments concurrently [src/vla_eval/runners/vector_runner.py:1-50]().

### Model Server
A standalone process (usually running on a GPU-enabled host) that hosts the VLA model and responds to inference requests over WebSockets.
*   **Implementation**: `PredictModelServer` in [src/vla_eval/model_servers/predict.py:1-60]().
*   **Execution**: Frequently implemented as a standalone **uv script** with PEP 723 inline dependencies [src/vla_eval/model_servers/starvla.py:1-30]().

### Connection
The communication client used by the `EpisodeRunner` to send observations to and receive actions from the `ModelServer`.
*   **Protocol**: WebSocket + msgpack for low-latency binary transmission [src/vla_eval/connection.py:1-50]().

Sources: [src/vla_eval/orchestrator.py:141-164](), [src/vla_eval/benchmarks/base.py:1-60](), [src/vla_eval/runners/sync_runner.py:1-40](), [src/vla_eval/runners/live_runner.py:41-65](), [src/vla_eval/connection.py:1-50]()

---

## Extended Glossary & Technical Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Action Chunking** | The technique of predicting a sequence of future actions (a "chunk") in a single inference pass to improve temporal consistency. | `ActionChunkBuffer` in `vla_eval.model_servers.predict` |
| **Action Ensemble** | Strategies for blending overlapping action chunks, such as `newest`, `average`, or `ema`. | [src/vla_eval/model_servers/starvla.py:61-90]() |
| **Charliecloud** | An unprivileged container runtime option (`ch-run`) used as an alternative to Docker for running benchmark containers in restricted HPC environments. | [src/vla_eval/cli/_docker.py:1-50]() |
| **DimSpec** | Specification and validation interface for observation and action tensor shapes and types. | `DimSpec` and `check_specs` in [src/vla_eval/specs.py:1-45]() |
| **Embodiment Tag** | Metadata strings defining robot hardware types (e.g., Google Robot, WidowX, Franka) associated with benchmark adapters and model servers. | [src/vla_eval/config.py:1-50]() |
| **Episode Sharding** | Splitting evaluation workloads across multiple processes, nodes, or containers using `--shard-id` and `--num-shards`. | [src/vla_eval/cli/main.py:118-147]() |
| **Import String** | A string format (`module.path:ClassName`) used in YAML configs to dynamically resolve and load classes. | `resolve_import_string` in [src/vla_eval/registry.py:1-21]() |
| **json_patch** | SQLite JSON extension function utilized for multi-writer field-union updates inside the `step_rows` table. | [src/vla_eval/recording.py:86-94]() |
| **Msgpack** | The binary serialization format used for the wire protocol, chosen for efficiency over JSON. | [src/vla_eval/protocol/numpy_codec.py:1-50]() |
| **Numpy Codec** | A custom encoder/decoder for transparently serializing `numpy.ndarray` objects over WebSocket streams. | [src/vla_eval/protocol/numpy_codec.py:1-60]() |
| **q_score** | Complex evaluation metric used by BEHAVIOR-1K / OmniGibson benchmarks assessing task completion quality. | `configs/benchmarks/behavior1k/` |
| **Row** | An individual step record stored in the SQLite recording database (`step_rows` table) holding observation, action, and reward metadata. | [src/vla_eval/recording.py:86-94]() |
| **Sticky Gripper** | Gripper action handling that preserves the last commanded gripper state until an explicit change is requested, preventing jitter. | `Benchmark.get_hold_action` in [src/vla_eval/benchmarks/base.py:1-40]() |
| **Supply / Demand** | Performance tuning methodology comparing model inference throughput ($\mu(B)$) against environment step rate ($\lambda(N)$). | `experiments/bench_demand.py` |
| **Throughput Mode** | Evaluation setting optimized for high-throughput batched execution across vectorized environments. | `VectorEpisodeRunner` in [src/vla_eval/runners/vector_runner.py:1-40]() |
| **uv Script** | A single-file Python script with PEP 723 metadata defining its own dependencies, used to run Model Servers without manual environment setup. | [src/vla_eval/model_servers/starvla.py:1-30]() |
| **VLA** | Vision-Language-Action model; multimodal AI models that take visual observations and language instructions to output robot actions. | [src/vla_eval/model_servers/base.py:1-50]() |
| **Work Queue** | SQLite-backed task distribution queue (`work_queue` table) ensuring synchronized sharded task execution across parallel workers. | [src/vla_eval/recording.py:77-85]() |

Sources: [src/vla_eval/cli/main.py:118-147](), [src/vla_eval/recording.py:77-94](), [src/vla_eval/specs.py:1-45](), [src/vla_eval/registry.py:1-21]()

---

## System Mapping: Natural Language to Code Entities

The following diagrams bridge high-level system concepts to their specific implementations in the codebase.

### Evaluation Execution Flow
This diagram maps the conceptual "Run an Eval" process to the specific classes and methods that handle the data flow.

"Evaluation Execution Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Start Evaluation"]
        B["Load Environment"]
        C["Loop Episodes"]
        D["Model Inference"]
        E["Save Results"]
    end

    subgraph "Code Entity Space"
        A1["cmd_run (src/vla_eval/cli/main.py)"]
        B1["Orchestrator.run (src/vla_eval/orchestrator.py)"]
        C1["SyncEpisodeRunner.run_episode (src/vla_eval/runners/sync_runner.py)"]
        D1["PredictModelServer.predict (src/vla_eval/model_servers/predict.py)"]
        E1["ResultCollector.get_benchmark_result (src/vla_eval/results/collector.py)"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1

    A1 -- "calls" --> B1
    B1 -- "launches" --> C1
    C1 -- "requests via Connection" --> D1
    C1 -- "reports to" --> E1
```
Sources: [src/vla_eval/cli/main.py:97-170](), [src/vla_eval/orchestrator.py:141-180](), [src/vla_eval/runners/sync_runner.py:1-30](), [src/vla_eval/results/collector.py:116-155]()

### Model Server Communication
This diagram associates networking concepts with specific protocol implementations and model abstractions.

"Communication Protocol Mapping"
```mermaid
graph LR
    subgraph "Network Concepts"
        P["Wire Protocol"]
        S["Serialization"]
        M["Model Logic"]
        B["Inference Batching"]
    end

    subgraph "Code Entity Space"
        P1["vla_eval.protocol.MessageType"]
        S1["vla_eval.protocol.numpy_codec"]
        M1["PredictModelServer"]
        B1["BatchPredictModelServer"]
    end

    P --- P1
    S --- S1
    M --- M1
    B --- B1

    M1 -- "subclass of" --> B1
    P1 -- "defines" --> S1
```
Sources: [src/vla_eval/connection.py:1-40](), [src/vla_eval/model_servers/predict.py:1-50]()

---

## Result Hierarchy

Results are collected and stored in a nested structure to allow for both granular episode analysis and high-level benchmark comparison.

| Level | Data Structure | Purpose |
| :--- | :--- | :--- |
| **Episode** | `EpisodeResult` | Success/failure, step count, and latency for a single run [src/vla_eval/results/collector.py:10-25]() |
| **Task** | `TaskResult` | Aggregated success rate and average steps for a specific task (e.g., "pick_coke_can") [src/vla_eval/results/collector.py:26-35]() |
| **Benchmark** | `BenchmarkResult` | The final JSON output containing all task results and the full `EvalConfig` snapshot [src/vla_eval/results/collector.py:36-50]() |

Sources: [src/vla_eval/results/collector.py:1-50]()