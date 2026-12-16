<!-- source: DeepWiki mcp.deepwiki.com · repo SandAI-org/MagiCompiler · page 9 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/AutoCPUOffload.md](docs/AutoCPUOffload.md)
- [docs/AutoCudaGraphDesign.md](docs/AutoCudaGraphDesign.md)
- [docs/WhyMagiDepyf.md](docs/WhyMagiDepyf.md)
- [magi_compiler/_magi_register_custom_op.py](magi_compiler/_magi_register_custom_op.py)
- [magi_compiler/config.py](magi_compiler/config.py)
- [magi_compiler/magi_backend/magi_backend.py](magi_compiler/magi_backend/magi_backend.py)
- [magi_compiler/magi_backend/piecewise_compiler.py](magi_compiler/magi_backend/piecewise_compiler.py)
- [magi_compiler/offload/scheduler.py](magi_compiler/offload/scheduler.py)
- [magi_compiler/passes/joint_graph/joint_graph_partition.py](magi_compiler/passes/joint_graph/joint_graph_partition.py)

</details>



This page provides technical definitions and code pointers for terms, abbreviations, and domain-specific concepts used within the MagiCompiler codebase. It serves as a reference for engineers to understand the implementation details of the "Compiler as Manager" philosophy.

## Core Compilation Terms

### Magi Mode (MAGI_COMPILE)
The primary compilation strategy of MagiCompiler. Unlike vanilla `torch.compile`, it employs a custom Inductor-based backend that supports piecewise compilation, persistent caching, and advanced graph transformation passes.
*   **Implementation**: Defined in the `CompileMode` enum [magi_compiler/config.py:30-41]().
*   **Orchestration**: Managed via `_run_orchestration` in the API layer [magi_compiler/api.py]().

### Piecewise Compilation
The process of splitting a large FX graph into multiple smaller subgraphs (pieces) at specific boundaries. Each piece is compiled independently, allowing for granular caching and memory management.
*   **Manager**: `CompilerManager` handles the lifecycle of these pieces [magi_compiler/magi_backend/magi_backend.py:78-86]().
*   **Logic**: The splitting logic resides in `PiecewiseBackend` [magi_compiler/magi_backend/piecewise_backend.py]().

### Subgraph Boundary
Specific operators or markers where the FX graph is partitioned. These are often defined by `@magi_register_custom_op(is_subgraph_boundary=True)`.
*   **Registration**: [magi_compiler/_magi_register_custom_op.py:182-183]().
*   **Configuration**: Tracked in `CompileConfig.splitting_ops` [magi_compiler/config.py:107-108]().

### Restart Analysis
A mechanism to skip redundant artifact loading when a compilation session is restarted or retried. It ensures that the system doesn't waste time loading cached subgraphs if the current execution context is known to be in a "warm-up" or "restart" state.
*   **Counter**: Tracked via `restart_analysis_count` in `CacheHandle` [magi_compiler/magi_backend/_cache_data_cls.py]().
*   **Logic**: Handled in `CompilerManager.load` [magi_compiler/magi_backend/magi_backend.py:162-171]().

---

## Data Flow: From Decoration to Execution

The following diagram illustrates how a user-defined function moves through the MagiCompiler system, transforming from Python bytecode to optimized CUDA kernels.

**MagiCompiler Compilation Pipeline**
```mermaid
graph TD
    UserCode["@magi_compile"] --> Dynamo["TorchDynamo (Bytecode Capture)"]
    Dynamo --> MagiBackend["MagiBackend (Piecewise Splitting)"]
    MagiBackend --> PassManager["FullGraphPassManager"]
    PassManager --> Partitioner["CustomJointGraphPartitionFn (Recompute)"]
    Partitioner --> PiecewiseComp["PiecewiseCompiler (Inductor)"]
    PiecewiseComp --> Cache["MagiCompileCache (.py)"]
    PiecewiseComp --> Artifacts["MagiSerializableFunction"]
    Artifacts --> Runtime["MagiCompiler Runtime"]

    subgraph "Passes & Transforms"
        PassManager
        Partitioner
    end

    subgraph "Persistence"
        Cache
        Artifacts
    end
```
**Sources**: [magi_compiler/api.py](), [magi_compiler/magi_backend/magi_backend.py:78-100](), [magi_compiler/magi_backend/piecewise_backend.py](), [magi_compiler/passes/joint_graph/joint_graph_partition.py:160-170]().

---

## CUDA Graph Management

### CudaGraphMgr
A singleton manager responsible for the lifecycle (capture, caching, and replay) of CUDA Graphs. It handles dynamic shapes by expanding static buffers and invalidating graphs when shapes exceed previous limits.
*   **Class**: `CudaGraphMgr` [docs/AutoCudaGraphDesign.md:14-22]().
*   **Key Method**: `run()` manages the transition between the "Slow Path" (capture) and "Fast Path" (replay) [docs/AutoCudaGraphDesign.md:26]().

### Static vs. Dynamic Signature
*   **StaticSignature**: Encodes fixed properties (dtype, static dimensions) used as the primary key for buffer caching [docs/AutoCudaGraphDesign.md:34-43]().
*   **DynamicSignature**: Tracks dynamic dimensions (e.g., sequence length) for secondary graph lookup [docs/AutoCudaGraphDesign.md:44-53]().

### StaticTensorEntry
A data structure that stores the actual `torch.Tensor` buffers used during CUDA Graph replay. It enables memory reuse by slicing these buffers based on current dynamic shapes.
*   **Structure**: [docs/AutoCudaGraphDesign.md:56-61]().

---

## CPU Offloading Concepts

### OffloadExecutor
The component that orchestrates the movement of weights between Host (CPU) and Device (GPU). It uses an independent CUDA stream (`h2d_stream`) to overlap transfers with computation.
*   **Implementation**: `OffloadWrapper` and `OffloadExecutor` in [magi_compiler/offload/offload_warpper.py]().
*   **Memory Optimization**: Uses `pin_memory_in_place` for high-speed DMA transfers [docs/AutoCPUOffload.md:25-28]().

### HeuristicScheduler
The most advanced offloading strategy. It uses profiling data to calculate the "Just-In-Time" (JIT) latest loading point for weights, minimizing peak GPU memory usage.
*   **Class**: `HeuristicScheduler` [magi_compiler/offload/scheduler.py]().
*   **Logic**: Prioritizes "transfer-heavy, compute-light" modules to prevent GPU starvation [docs/AutoCPUOffload.md:40-50]().

**Offload System Architecture**
```mermaid
graph LR
    Graph["FX Graph Analysis"] --> Scheduler["OffloadScheduler (BASE/COST_EFFECTIVE/HEURISTIC)"]
    Scheduler --> Profiler["OffloadProfiler (Compute vs H2D Time)"]
    Profiler --> Executor["OffloadExecutor"]
    Executor --> H2D["H2D Stream (Async Copy)"]
    Executor --> Compute["Compute Stream (Kernel Exec)"]
    H2D -.-> Sync["Stream Synchronization"]
    Sync -.-> Compute
```
**Sources**: [magi_compiler/offload/scheduler.py:66-106](), [magi_compiler/offload/offload_warpper.py](), [docs/AutoCPUOffload.md:19-35]().

---

## Observability (magi_depyf)

### Timeline Event System
A structured logging system that records every major step of the compilation process. Events are categorized by lifecycle (e.g., `before_graph_split`, `after_compiler_manager_load`).
*   **Log File**: `timeline.jsonl` [docs/WhyMagiDepyf.md:52]().
*   **Decorator**: `@observe_lifecycle` [magi_compiler/magi_backend/magi_backend.py:34]().

### Bytecode Decompiler
A tool within `magi_depyf` that converts compiled Python bytecode back into human-readable Python source code for debugging.
*   **Orchestrator**: `Decompiler` class [magi_compiler/magi_depyf/decompiler/decompiler.py]().

---

## Summary Table of Key Classes

| Class/Symbol | File Path | Role |
| :--- | :--- | :--- |
| `CompileConfig` | [magi_compiler/config.py:144]() | Central configuration singleton for all Magi settings. |
| `CompilerManager` | [magi_compiler/magi_backend/magi_backend.py:78]() | Orchestrates piecewise compilation and cache persistence. |
| `PiecewiseBackend` | [magi_compiler/magi_backend/piecewise_backend.py]() | Logic for splitting the FX graph into sub-modules. |
| `CudaGraphMgr` | [docs/AutoCudaGraphDesign.md:14]() | Manages CUDA Graph capture/replay and static memory pools. |
| `OffloadScheduler` | [magi_compiler/offload/scheduler.py:66]() | Abstract base for weight prefetching and residency logic. |
| `MagiSerializableFunction` | [magi_compiler/magi_backend/compile_artifacts.py]() | The disk-persisted representation of a compiled model. |
| `FullGraphPassManager` | [magi_compiler/passes/pass_manager.py]() | Runs transformations on the un-split FX graph. |

**Sources**: [magi_compiler/config.py](), [magi_compiler/magi_backend/magi_backend.py](), [magi_compiler/offload/scheduler.py](), [docs/AutoCudaGraphDesign.md]().