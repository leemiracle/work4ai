<!-- source: DeepWiki mcp.deepwiki.com · repo allenai/vla-evaluation-harness · page 3 Model Servers · fetched 2026-11-13 -->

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

