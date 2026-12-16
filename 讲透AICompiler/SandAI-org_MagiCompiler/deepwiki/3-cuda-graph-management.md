<!-- source: DeepWiki mcp.deepwiki.com · repo SandAI-org/MagiCompiler · page 3 CUDA Graph Management · fetched 2026-11-17 -->

# CUDA Graph Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AutoCudaGraphDesign.md](docs/AutoCudaGraphDesign.md)
- [docs/assets/h100_inference.png](docs/assets/h100_inference.png)
- [docs/assets/rtx5090_inference.png](docs/assets/rtx5090_inference.png)
- [magi_compiler/magi_backend/cuda_graph_mgr.py](magi_compiler/magi_backend/cuda_graph_mgr.py)

</details>



The **AutoCudaGraph** system is a specialized optimization module within MagiCompiler designed to eliminate CPU-side overhead during neural network inference. By automating the capture, caching, and replay of CUDA Graphs, it allows the GPU to execute sequences of kernels without intervening CPU dispatch, which is critical for high-throughput Transformer architectures [docs/AutoCudaGraphDesign.md:5-10]().

## Overview of AutoCudaGraph

AutoCudaGraph targets dynamic workloads, specifically Transformer models with varying sequence lengths. It manages the entire lifecycle of a CUDA Graph—from initial capture during a "slow path" warmup to high-speed replay in the "fast path" [docs/AutoCudaGraphDesign.md:84-91]().

Key capabilities include:
*   **Dynamic Shape Adaptation**: Supporting sequence length expansion via static tensor buffer management [docs/AutoCudaGraphDesign.md:8-9]().
*   **Memory Efficiency**: Utilizing a global memory pool to minimize fragmentation and reusing static buffers across different dynamic shapes [docs/AutoCudaGraphDesign.md:9-10]().
*   **Minimal Intrusion**: Integration via the `@cuda_graph_enable_if` decorator, requiring little change to existing model code [docs/AutoCudaGraphDesign.md:7-8]().

### System Architecture: Code to Entity Mapping

The following diagram illustrates how high-level CUDA Graph concepts map to specific classes and data structures in the `magi_compiler/magi_backend/cuda_graph_mgr.py` file.

**CUDA Graph Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Manager["Central Manager"]
        CacheKey["Two-Tier Cache Key"]
        Buffer["Static Buffers"]
        StoredGraph["Graph Instance"]
    end

    subgraph "Code Entity Space (magi_compiler/magi_backend/cuda_graph_mgr.py)"
        CudaGraphMgr["class CudaGraphMgr"]
        Signatures["StaticSignature &<br/>DynamicSignature"]
        StaticEntry["class StaticTensorEntry"]
        GraphEntry["class GraphEntry"]
    end

    Manager --> CudaGraphMgr
    CacheKey --> Signatures
    Buffer --> StaticEntry
    StoredGraph --> GraphEntry

    CudaGraphMgr -- "uses" --> Signatures
    CudaGraphMgr -- "manages" --> StaticEntry
    StaticEntry -- "contains" --> GraphEntry
```
Sources: [docs/AutoCudaGraphDesign.md:14-21](), [magi_compiler/magi_backend/cuda_graph_mgr.py:17-21](), [magi_compiler/magi_backend/cuda_graph_mgr.py:115-144]()

---

## Key Subsystems

### CudaGraphMgr and Data Structures
The `CudaGraphMgr` acts as a singleton that orchestrates all graph operations. It uses a two-tier signature system to identify compatible graphs:
1.  **StaticSignature**: Encodes fixed properties like function names, tensor dtypes, and static dimensions (e.g., hidden size) [magi_compiler/magi_backend/cuda_graph_mgr.py:115-118]().
2.  **DynamicSignature**: Tracks dimensions that change at runtime, such as sequence length, and literal parameters [magi_compiler/magi_backend/cuda_graph_mgr.py:121-124]().

For a detailed breakdown of the signature system, memory pool management, and the `StaticTensorEntry` lifecycle, see **[CudaGraphMgr: Design and Data Structures](#3.1)**.

### Execution Modes: PIECEWISE vs. FULL
MagiCompiler supports two primary modes for CUDA Graph integration:
*   **PIECEWISE**: Integrates with the piecewise compilation backend, allowing specific subgraphs to be graphed while others run as standard Inductor-compiled kernels.
*   **FULL**: Attempts to capture the entire model execution in a single graph, subject to constraints like the absence of CPU/GPU synchronization.

These modes utilize the `InplaceSubstituteFakeClass` interface to handle stateful objects during replay [magi_compiler/magi_backend/cuda_graph_mgr.py:25-32](). For details on configuration and constraints, see **[CUDA Graph Modes: PIECEWISE and FULL](#3.2)**.

---

## Operational Flow

The system distinguishes between a **Slow Path (Capture)** and a **Fast Path (Replay)**.

**Capture vs. Replay Logic**
```mermaid
graph TD
    Start["Call @cuda_graph_enable_if function"] --> CheckCache{"Valid Graph in<br/>CudaGraphMgr.cache?"}
    
    subgraph "Fast Path (Replay)"
        CheckCache -- "Yes" --> Slice["Slice Static Tensors<br/>(ArgsUtils.replace_sliced_with_static)"]
        Slice --> Replay["torch.cuda.CUDAGraph.replay()"]
        Replay --> Wrap["Wrap Output Template<br/>(OutputTemplateEntry)"]
    end

    subgraph "Slow Path (Capture)"
        CheckCache -- "No" --> Warmup["Execute Function (Warmup)"]
        Warmup --> Expand["Expand Static Tensors<br/>(get_expanded_static_tensors)"]
        Expand --> Capture["wrapped_graph_capture()"]
        Capture --> Store["Store in StaticTensorEntry"]
    end
    
    Wrap --> End["Return Result"]
    Store --> End
```
Sources: [docs/AutoCudaGraphDesign.md:84-98](), [magi_compiler/magi_backend/cuda_graph_mgr.py:189-195]()

### Performance Impact
By eliminating the Python interpreter and PyTorch overhead during the fast path, AutoCudaGraph significantly reduces latency, particularly on high-end hardware where CPU dispatch is often the bottleneck.

| Feature | Without CUDA Graph | With AutoCudaGraph |
| :--- | :--- | :--- |
| **CPU Overhead** | High (Per-kernel dispatch) | Minimal (Single graph launch) |
| **Memory Allocation** | Dynamic (Per-run) | Static (Pre-allocated buffers) |
| **Dynamic Shapes** | Supported natively | Supported via buffer expansion |

Sources: [docs/AutoCudaGraphDesign.md:5-10](), [docs/AutoCudaGraphDesign.md:100-104]()

---

## Child Pages
*   **[CudaGraphMgr: Design and Data Structures](#3.1)**: Deep dive into the singleton implementation, the `HashableDataclass` system for cache keys, and static tensor expansion logic.
*   **[CUDA Graph Modes: PIECEWISE and FULL](#3.2)**: Details on the `@cuda_graph_enable_if` decorator, handling in-place updates, and architectural constraints.

---

