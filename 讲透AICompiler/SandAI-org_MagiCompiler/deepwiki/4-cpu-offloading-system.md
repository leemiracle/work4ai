<!-- source: DeepWiki mcp.deepwiki.com · repo SandAI-org/MagiCompiler · page 4 CPU Offloading System · fetched 2026-11-17 -->

# CPU Offloading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AutoCPUOffload.md](docs/AutoCPUOffload.md)
- [docs/assets/offload/base_offload_profile.png](docs/assets/offload/base_offload_profile.png)
- [docs/assets/offload/heuristic_offload.png](docs/assets/offload/heuristic_offload.png)
- [docs/assets/offload/heuristic_offload_profile.png](docs/assets/offload/heuristic_offload_profile.png)
- [magi_compiler/offload/__init__.py](magi_compiler/offload/__init__.py)

</details>



The **CPU Offloading System** in MagiCompiler is designed to enable the execution of ultra-large models on hardware with limited GPU memory. Unlike traditional offloading which often results in GPU "starvation" due to PCIe bandwidth bottlenecks, MagiCompiler utilizes a graph-based asynchronous pipeline to overlap computation with data transmission [docs/AutoCPUOffload.md:5-20]().

The system is particularly optimized for high-computational-efficiency models where the "overlap window" for prefetching is extremely short [docs/AutoCPUOffload.md:7-15]().

### System Architecture

The offloading system operates by analyzing the `torch.fx` graph to determine the lifecycle of every weight and activation. It uses a dedicated CUDA Stream for Host-to-Device (H2D) transfers, ensuring that weights for future submodules are pulled into GPU memory while the current submodule is still executing [docs/AutoCPUOffload.md:19-23]().

The following diagram illustrates the relationship between the high-level offload components and their implementation entities:

**Offload System Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Offload Executor"]
        B["Offload Scheduler"]
        C["Offload Profiler"]
    end

    subgraph "Code Entity Space"
        A --- E1["OffloadExecutor (offload_warpper.py)"]
        A --- E2["OffloadWrapper (offload_warpper.py)"]
        B --- S1["BaseScheduler (scheduler.py)"]
        B --- S2["CostEffectiveScheduler (scheduler.py)"]
        B --- S3["HeuristicScheduler (scheduler.py)"]
        C --- P1["OffloadProfiler (profiler.py)"]
    end

    E1 -->|Uses| S1
    E1 -->|Uses| P1
    E2 -->|Wraps| E1
```
Sources: [docs/AutoCPUOffload.md:17-23](), [docs/AutoCPUOffload.md:31-35]()

### Core Components

The system is divided into two primary functional layers:

1.  **Execution and Lifecycle Management**: Handled by the `OffloadExecutor`. It performs graph analysis to calculate `user_counts` for each node, enabling a "use-and-discard" memory release strategy [docs/AutoCPUOffload.md:31-33]().
2.  **Scheduling and Strategy**: Handled by the `OffloadScheduler` hierarchy. It determines the residency priority of weights and the precise timing for prefetch triggers [docs/AutoCPUOffload.md:23-24]().

### Low-Level Memory Optimizations

To maximize PCIe bandwidth and minimize CPU overhead, the system implements two critical memory configurations:
*   **Distributed Shared Memory**: Weights are reused within contiguous memory blocks via `torch.from_file(shared=True)` when `model_cpu_offload` is enabled [docs/AutoCPUOffload.md:26-27]().
*   **Pinned Memory**: The system uses `pin_memory_in_place` (via CUDA `cudaHostRegister` bindings) to ensure weights reside in non-pageable physical memory, which is essential for high-speed DMA transfers [docs/AutoCPUOffload.md:28-29]().

### Offload Pipeline Flow

The offload process transitions from an empirical profiling phase to a static optimal execution phase.

**Offload Execution Lifecycle**
```mermaid
sequenceDiagram
    participant GM as GraphModule
    participant OE as OffloadExecutor
    participant OP as OffloadProfiler
    participant OS as OffloadScheduler

    Note over OE: _analyze_graph() calculates user_counts
    OE->>OP: Warmup Phase: Measure Comp Time & H2D BW
    OP-->>OE: Empirical Data
    OE->>OE: _finalize_warmup()
    OE->>OS: Generate Static Strategy
    loop Execution
        OS->>OE: Trigger Asynchronous Prefetch (H2D Stream)
        OE->>GM: call_module (Compute Stream)
        Note over OE: Weight arrival synced via record_stream
        OE->>OE: Clear tensors based on user_counts
    end
```
Sources: [docs/AutoCPUOffload.md:31-34]()

---

## Child Pages

### [OffloadExecutor and OffloadWrapper](#4.1)
Detailed technical breakdown of how the `OffloadExecutor` analyzes the FX graph (submod_nodes), manages the asynchronous H2D CUDA stream, and handles the transition from warmup to execution. It covers the residency logic for weights in pinned/shared memory.

### [Offload Scheduling Strategies](#4.2)
Explains the three-tier scheduler hierarchy:
*   **BaseScheduler**: Simple look-ahead logic.
*   **CostEffectiveScheduler**: Prioritizes "transfer-heavy, compute-light" modules to eliminate bubbles.
*   **HeuristicScheduler**: Implements **JIT (Just-In-Time) Latest Loading**, using profiling data to calculate the latest possible moment to start a transfer to minimize peak memory usage.

---

