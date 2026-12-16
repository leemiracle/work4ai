<!-- source: DeepWiki mcp.deepwiki.com · repo allenai/vla-evaluation-harness · page 2 Core Architecture · fetched 2026-11-13 -->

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

