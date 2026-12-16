<!-- source: DeepWiki mcp.deepwiki.com · repo allenai/vla-evaluation-harness · page 4 Benchmark Integrations · fetched 2026-11-13 -->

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

