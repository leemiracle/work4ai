<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · page 5 Inference Execution · fetched 2026-11-19 -->

# Inference Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/worker/engines/image/builder.py](src/exo/worker/engines/image/builder.py)
- [src/exo/worker/runner/supervisor.py](src/exo/worker/runner/supervisor.py)
- [src/exo/worker/tests/unittests/conftest.py](src/exo/worker/tests/unittests/conftest.py)
- [src/exo/worker/tests/unittests/test_plan/test_cancel_deleted_tasks.py](src/exo/worker/tests/unittests/test_plan/test_cancel_deleted_tasks.py)
- [src/exo/worker/tests/unittests/test_plan/test_runner_never_acknowledging.py](src/exo/worker/tests/unittests/test_plan/test_runner_never_acknowledging.py)
- [src/exo/worker/tests/unittests/test_plan/test_runner_replacement.py](src/exo/worker/tests/unittests/test_plan/test_runner_replacement.py)
- [src/exo/worker/tests/unittests/test_plan/test_shutdown_tasks_finish.py](src/exo/worker/tests/unittests/test_plan/test_shutdown_tasks_finish.py)
- [src/exo/worker/tests/unittests/test_plan/test_worker_task_announcements.py](src/exo/worker/tests/unittests/test_plan/test_worker_task_announcements.py)
- [src/exo/worker/tests/unittests/test_runner/test_runner_steps_time_out.py](src/exo/worker/tests/unittests/test_runner/test_runner_steps_time_out.py)
- [src/exo/worker/tests/unittests/test_runner/test_runner_supervisor.py](src/exo/worker/tests/unittests/test_runner/test_runner_supervisor.py)
- [src/exo/worker/tests/unittests/test_runner/test_supervisor_acknowledgement.py](src/exo/worker/tests/unittests/test_runner/test_supervisor_acknowledgement.py)

</details>



This page provides an overview of the runner process isolation model, the runner state machine, and the primary runner types (LLM and image execution) within the `exo` distributed inference architecture. 

For deep technical details, refer to the child pages covering runner lifecycles, task planning, MLX model loading, distributed parallelism, and generation pipelines.

## Runner Process Isolation Model

To prevent memory leaks, segmentation faults, or hardware locks from crashing the central worker or master node, `exo` isolates model execution inside dedicated subprocesses managed by `RunnerSupervisor` [src/exo/worker/runner/supervisor.py:182-201](). The worker uses `AsyncProcess` to spawn runners, communicating via multiprocessing channels (`MpReceiver` and `MpSender`) for tasks, events, and cancellations [src/exo/worker/runner/supervisor.py:56-57]().

```mermaid
graph TB
    subgraph "Worker Process"
        Worker["Worker<br/>(src/exo/worker/main.py)"]
        Supervisor["RunnerSupervisor<br/>(src/exo/worker/runner/supervisor.py)"]
    end
    subgraph "Isolated Runner Process"
        RunnerProc["Runner Entrypoint<br/>(src/exo/worker/runner/bootstrap.py)"]
        EngineImpl["Engine / MLX Backend<br/>(src/exo/worker/engines/base.py)"]
    end
    Worker -->|"creates/supervises"| Supervisor
    Supervisor -->|"spawns AsyncProcess"| RunnerProc
    RunnerProc -->|"executes"| EngineImpl
    RunnerProc -->|"RunnerStatusUpdated"| Supervisor
```
**Diagram: Runner Process Isolation Architecture**

Sources: [src/exo/worker/runner/supervisor.py:56-72](), [src/exo/worker/runner/bootstrap.py:1-60]()

## Runner State Machine and Lifecycle

Runners progress through a strict state machine from initialization to termination [src/exo/shared/types/worker/runners.py:20-83](). `RunnerSupervisor` continuously monitors runner health, enforcing strict timeouts for startup, connection, loading, and warmup steps [src/exo/worker/runner/supervisor.py:101-119]().

```mermaid
stateDiagram-v2
    [*] --> RunnerIdle
    RunnerIdle --> RunnerConnecting : ConnectToGroup
    RunnerConnecting --> RunnerConnected : Distributed Init OK
    RunnerConnected --> RunnerLoading : LoadModel
    RunnerLoading --> RunnerLoaded : Weights Loaded
    RunnerLoaded --> RunnerWarmingUp : StartWarmup
    RunnerWarmingUp --> RunnerReady : Warmup Complete
    RunnerReady --> RunnerRunning : TextGeneration / ImageGeneration
    RunnerRunning --> RunnerReady : Task Complete
    RunnerReady --> RunnerShuttingDown : Shutdown Task
    RunnerRunning --> RunnerShuttingDown : Shutdown Task
    RunnerShuttingDown --> [*]
    RunnerIdle --> RunnerFailed : Timeout / Error
    RunnerConnecting --> RunnerFailed : Timeout / Error
    RunnerLoading --> RunnerFailed : Timeout / Error
    RunnerWarmingUp --> RunnerFailed : Timeout / Error
    RunnerReady --> RunnerFailed : Stall / Error
    RunnerRunning --> RunnerFailed : Stall / Error
    RunnerFailed --> [*]
```
**Diagram: Runner State Machine Transitions**

Sources: [src/exo/shared/types/worker/runners.py:25-83](), [src/exo/worker/runner/supervisor.py:101-120]()

For complete details on process supervision, diagnostics, stdio handling, and crash recovery, see [Runner Lifecycle](#5.1).

## Task Planning and Execution

Workers dispatch lifecycle and generation tasks to supervisors, which queue them to runner subprocesses [src/exo/worker/runner/supervisor.py:28-40](). Supported task types include model management (`LoadModel`, `DownloadModel`, `CreateRunner`), distributed synchronization (`ConnectToGroup`, `StartWarmup`), and execution (`TextGeneration`, `ImageGeneration`, `ImageEdits`, `CancelTask`, `Shutdown`) [src/exo/shared/types/tasks.py:28-40]().

For details on the worker's `plan()` decision logic and task dispatching semantics, see [Task Planning and Execution](#5.2).

Sources: [src/exo/shared/types/tasks.py:28-40](), [src/exo/worker/runner/supervisor.py:28-40]()

## MLX Backend and Distributed Parallelism

Runners leverage the MLX framework for hardware-accelerated inference (Metal on Apple Silicon, CPU/CUDA elsewhere) [src/exo/worker/runner/supervisor.py:122-123](). Model loading involves sharded weight ingestion (`load_mlx_items`), tokenizer setup, and `KVPrefixCache` management [src/exo/worker/engines/mlx/utils_mlx.py:1-60]().

Distributed multi-node instances utilize automatic sharding strategies:
- **Pipeline Parallelism**: Layers are partitioned across ranks with custom wrappers and prefill synchronization (`pipeline_auto_parallel`) [src/exo/worker/engines/mlx/utils_mlx.py:63]()
- **Tensor Parallelism**: Layers split internal dimensions across nodes (`tensor_auto_parallel`)

For deep dives into backend initialization, model loading, and deadlock prevention, see:
- [MLX Backend and Model Loading](#5.3)
- [Distributed Parallelism Implementation](#5.4)

Sources: [src/exo/worker/runner/supervisor.py:122-123](), [src/exo/worker/engines/mlx/utils_mlx.py:1-100]()

## Generation Pipelines: Text and Image

Inference execution supports two primary runner engine types:

1. **Text Generation Pipeline**: Orchestrated via `mlx_generate`, handling chat template parsing, prefix cache lookups, prefill stages, decode loops, logit processing, stop sequences, and tool call parsers [src/exo/worker/engines/mlx/generator/generate.py:1-50]().
2. **Image Generation Pipeline**: Orchestrated via `MfluxBuilder` and `ImageEngine`, driving `DistributedImageModel` instances for diffusion tasks (e.g., FLUX, Qwen adapters) with Classifier-Free Guidance (CFG) parallelism [src/exo/worker/engines/image/builder.py:100-148]().

For detailed generation flows, samplers, model registries, and image editing implementations, see:
- [Text Generation Pipeline](#5.5)
- [Image Generation Pipeline](#5.6)

Sources: [src/exo/worker/engines/image/builder.py:100-148](), [src/exo/worker/engines/mlx/generator/generate.py:1-50]()

## Child Pages

- [Runner Lifecycle](#5.1) — Runner state machine, RunnerSupervisor process management, timeouts, stdio handling, diagnostics, and crash recovery.
- [Task Planning and Execution](#5.2) — Worker `plan()` decision logic, task dispatching, and task type definitions.
- [MLX Backend and Model Loading](#5.3) — MLX distributed init, sharded loading, tokenizers, and KV prefix caching.
- [Distributed Parallelism Implementation](#5.4) — Pipeline and tensor auto-parallelism, custom layer wrappers, and deadlock prevention.
- [Text Generation Pipeline](#5.5) — The `mlx_generate` flow, prefill, decode loop, samplers, tool calls, and model family registries.
- [Image Generation Pipeline](#5.6) — Diffusion adapters, FLUX/Qwen support, CFG parallelism, and primary output node coordination.

---

