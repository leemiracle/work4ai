<!-- source: DeepWiki mcp.deepwiki.com · repo allenai/vla-evaluation-harness · page 10 Glossary · fetched 2026-11-13 -->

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