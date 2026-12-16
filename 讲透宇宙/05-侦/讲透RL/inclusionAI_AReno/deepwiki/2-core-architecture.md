<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AReno · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [areno/api/__init__.py](areno/api/__init__.py)
- [areno/api/loss_fns/__init__.py](areno/api/loss_fns/__init__.py)
- [areno/engine/protocol.py](areno/engine/protocol.py)
- [areno/engine/runtime/rollout.py](areno/engine/runtime/rollout.py)
- [tests/test_protocol_cpu.py](tests/test_protocol_cpu.py)

</details>



AReno is built on a strictly layered architecture designed to separate high-level training logic from low-level distributed execution and hardware acceleration. The system transitions from high-level Python SDKs down to fused CUDA kernels through four distinct layers.

## Layered Hierarchy

The following diagram illustrates the flow of control and data from the user interface down to the GPU hardware:

### System Layer Overview
```mermaid
graph TD
    subgraph "User Space"
        CLI["areno CLI (areno/cli/)"]
        SDK["Trainer SDK (areno/api/trainer.py)"]
    end

    subgraph "Logic Layer"
        API["API Layer (areno/api/)"]
        ALGO["Algorithm Registry (areno/api/algorithms.py)"]
        LOSS["Loss Functions (areno/api/loss_fns/)"]
    end

    subgraph "Execution Layer"
        ENGINE["ArenoEngine (areno/engine/engine.py)"]
        CLUSTER["TPCluster (areno/engine/protocol.py)"]
        WORKER["Worker Ranks (areno/engine/worker.py)"]
    end

    subgraph "Hardware Layer"
        ACCEL["areno_accel (areno/accel/)"]
        CUDA["CUDA Kernels (.cu)"]
    end

    CLI --> SDK
    SDK --> API
    API --> ALGO
    ALGO --> LOSS
    API --> ENGINE
    ENGINE --> CLUSTER
    CLUSTER --> WORKER
    WORKER --> ACCEL
    ACCEL --> CUDA
```
**Sources:** [AGENTS.md:88-95](), [areno/api/trainer.py:127-127](), [areno/engine/protocol.py:1-9]()

---

## CLI and API Layers

The **CLI Layer** provides entry points like `areno train` and `areno serve`. These are thin wrappers around the **API Layer**, specifically the `Trainer` class. 

The `Trainer` manages the high-level lifecycle of an RL or SFT task. It interacts with the **Algorithm Registry**, which defines how specific algorithms (like PPO, GRPO, or DPO) map to configurations and loss functions.

*   **Registry-Driven Model**: New algorithms are added by registering an `AlgorithmSpec` rather than modifying core engine code [AGENTS.md:47-47]().
*   **Separation of Concerns**: The API layer handles data loading and reward scoring, while delegating heavy tensor computation to the Engine.

For details, see [Trainer API and Algorithm Registry](#2.1) and [Loss Functions](#2.2).

**Sources:** [areno/api/__init__.py:18-30](), [areno/api/loss_fns/__init__.py:1-12]()

---

## Engine Layer

The **Engine Layer** (`ArenoEngine`) is the orchestrator for distributed execution. It abstracts away the complexity of Tensor Parallelism (TP) and Data Parallelism (DP).

### Coordinator-Worker Boundary
AReno uses a `TPCluster` to manage a pool of worker processes. The coordinator sends `Command` objects containing an `Op` (operation code) and a `Payload` to all ranks [areno/engine/protocol.py:31-55]().

### Code Entity Mapping: Engine Protocol
```mermaid
sequenceDiagram
    participant C as ArenoEngine (Coordinator)
    participant P as TPCluster (Protocol)
    participant W as Worker (Rank N)

    C->>P: broadcast(Op.INFER_ROLLOUT, RolloutPayload)
    P->>W: Send Command via mp.Queue
    Note over W: Execute generate()
    W->>P: Send WorkerResult
    P->>C: Return aggregated RolloutOutput
    
    C->>P: broadcast(Op.TRAIN, TrainPayload)
    Note over W: Execute train_step()
    W->>C: WorkerResult(ok=True)
```
**Sources:** [areno/engine/protocol.py:31-70](), [areno/engine/runtime/rollout.py:1-8]()

For details, see [Engine: Distributed Execution and Worker Protocol](#2.3), [Engine: Inference, Rollout, and CUDA Graphs](#2.4), and [Engine: Training Step, Optimizer, and Checkpointing](#2.5).

---

## Acceleration Layer (`areno_accel`)

The bottom-most layer consists of the `areno_accel` C++ extension. This layer contains high-performance CUDA kernels for:
*   **Fused Compute**: Operations like `RMSNorm`, `RotaryEmbedding`, and fused activation functions.
*   **Memory Management**: Efficient KV-cache management for inference.
*   **Advanced Architectures**: Specialized kernels for Mixture-of-Experts (MoE) and Linear Attention.

**Sources:** [AGENTS.md:93-93](), [AGENTS.md:121-121]()

---

## Execution Phases: Rollout vs. Train

AReno enforces a strict boundary between the **Rollout Phase** and the **Train Phase** to optimize GPU utilization.

| Phase | Responsibility | Key Components |
| :--- | :--- | :--- |
| **Rollout** | Generating on-policy trajectories from the current model. | `InferenceScheduler`, KV-Cache, CUDA Graphs [areno/engine/protocol.py:71-88]() |
| **Train** | Computing gradients and updating weights using collected data. | `train_step`, `AdamW`, Loss Functions [areno/engine/protocol.py:91-96]() |

This boundary allows the engine to switch between highly optimized inference kernels (often using CUDA graphs) and training kernels (using activation checkpointing and gradient accumulation) without state leakage.

**Sources:** [areno/api/trainer.py:127-127](), [areno/engine/runtime/rollout.py:18-41]()

---

