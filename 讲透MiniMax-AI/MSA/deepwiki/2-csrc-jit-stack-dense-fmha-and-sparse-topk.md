<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MSA · page 2 csrc JIT Stack: Dense FMHA and Sparse TopK · fetched 2026-12-14 -->

# csrc JIT Stack: Dense FMHA and Sparse TopK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/api.py](python/fmha_sm100/api.py)
- [python/fmha_sm100/csrc/fmha_sm100_inst.jinja](python/fmha_sm100/csrc/fmha_sm100_inst.jinja)
- [python/fmha_sm100/csrc/fmha_sm100_params.h](python/fmha_sm100/csrc/fmha_sm100_params.h)
- [python/fmha_sm100/csrc/fmha_sm100_reduction.cu](python/fmha_sm100/csrc/fmha_sm100_reduction.cu)
- [python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja](python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja)
- [python/fmha_sm100/csrc/sparse_topk_select.cu](python/fmha_sm100/csrc/sparse_topk_select.cu)
- [python/fmha_sm100/jit.py](python/fmha_sm100/jit.py)
- [scripts/warmup_fmha_sm100.py](scripts/warmup_fmha_sm100.py)

</details>



This section provides an overview of the C++/CUDA JIT-compiled stack within the MiniMax Sparse Attention (MSA) library. This stack is primarily responsible for dense FMHA (Flash Multi-Head Attention) variants, paged attention, and the `sparse_topk_select` mechanism used to bridge dense proxy passes to block-sparse execution.

The stack utilizes a Just-In-Time (JIT) compilation workflow to generate optimized CUDA kernels tailored to specific architectural parameters of the Blackwell (SM100) platform, such as TMA (Tensor Memory Accelerator) and TMEM (Transaction Memory).

### System Architecture

The csrc JIT stack is structured into three distinct layers: the Python API for orchestration, a JIT management system for kernel generation, and the underlying C++/CUTLASS implementations.

#### Code Entity Map: API to Implementation
The following diagram maps high-level Python entry points to their corresponding C++ implementations and parameter structures.

| Title: API to C++ Entity Mapping |
| :--- |
| ```mermaid
graph TD
    subgraph "Python Space"
        API["python/fmha_sm100/api.py"]
        JIT["python/fmha_sm100/jit.py"]
    end

    subgraph "C++ / CUDA Space"
        PARAMS["FMHACutlassSM100Params [fmha_sm100_params.h]"]
        RUN_JINJA["FMHAVariantRun [fmha_sm100_variant_run.cu.jinja]"]
        INST_JINJA["fmha_sm100_inst [fmha_sm100_inst.jinja]"]
        TOPK["sparse_topk_select [sparse_topk_select.cu]"]
        REDUCE["fmha_sm100_reduction_forward [fmha_sm100_reduction.cu]"]
    end

    API -- "calls" --> JIT
    JIT -- "generates" --> RUN_JINJA
    JIT -- "generates" --> INST_JINJA
    RUN_JINJA -- "populates" --> PARAMS
    INST_JINJA -- "consumes" --> PARAMS
    API -- "FFI call" --> TOPK
    API -- "FFI call" --> REDUCE
``` |
| Sources: [python/fmha_sm100/api.py:14-23](), [python/fmha_sm100/jit.py:111-144](), [python/fmha_sm100/csrc/fmha_sm100_params.h:9-71](), [python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja:15-41]() |

### Python API Layer
The public interface resides in `python/fmha_sm100/api.py`. It provides three main functions:
*   `fmha_sm100_plan`: Computes work partitioning and determines if Split-KV is required based on sequence lengths and SM count [python/fmha_sm100/api.py:350-405]().
*   `fmha_sm100`: The main execution entry point that dispatches to the JIT-compiled kernels [python/fmha_sm100/api.py:441-534]().
*   `sparse_topk_select`: Selects the top-K KV blocks based on attention scores, enabling the transition to sparse kernels [python/fmha_sm100/api.py:15-17]().

For details, see [Python API: fmha_sm100_plan, fmha_sm100, and sparse_topk_select](#2.1).

### JIT Compilation System
To handle the combinatorial explosion of kernel variants (dtype, tile size, sparse mode, paging, etc.), MSA uses a JIT system defined in `python/fmha_sm100/jit.py`. It uses Jinja2 templates to generate `.cu` files, which are then compiled using `nvcc` and `ninja` [python/fmha_sm100/jit.py:183-210]().

The dispatch table `_FMHA_SM100_DISPATCH` defines the axis of variation, including:
*   **DType**: BF16 or FP8_E4M3 [python/fmha_sm100/jit.py:60-63]().
*   **Tile Size**: QO tiles of 128 or 256 [python/fmha_sm100/jit.py:64-67]().
*   **Sparse Mode**: `Sparse`, `Full`, `OnlyScore`, or `Off` [python/fmha_sm100/jit.py:72-77]().
*   **GQA Packing**: Support for packing multiple heads into a single TMA operation [python/fmha_sm100/jit.py:87]().

For details, see [JIT Compilation System](#2.2).

### CUDA Kernel Implementation
The core logic is implemented in C++ using CUTLASS and CuTe. The system relies on a unified parameter struct `FMHACutlassSM100Params` to pass data between the host and device [python/fmha_sm100/csrc/fmha_sm100_params.h:9-71]().

#### Data Flow and Kernel Lifecycle
The following diagram illustrates how work is planned in Python and then executed across multiple CUDA kernels.

| Title: Work Planning and Execution Flow |
| :--- |
| ```mermaid
sequenceDiagram
    participant P as Python (api.py)
    participant PL as Planner (fmha_sm100_plan.cu)
    participant K as Forward Kernel (fmha_sm100_inst.jinja)
    participant R as Reduction Kernel (fmha_sm100_reduction.cu)

    P->>PL: _fmha_sm100_plan(params)
    PL-->>P: packed_work_range, num_kv_splits
    P->>K: run_fmha_fwd (Variant)
    Note over K: Computes partial O and LSE if Split-KV
    K-->>P: workspace_o, workspace_lse
    P->>R: fmha_sm100_reduction_forward
    R-->>P: Final O Tensor
``` |
| Sources: [python/fmha_sm100/api.py:441-534](), [python/fmha_sm100/csrc/fmha_sm100_inst.jinja:31-69](), [python/fmha_sm100/csrc/fmha_sm100_reduction.cu:40-84]() |

Key components include:
*   **Forward Pass**: A warp-specialized kernel using Blackwell-specific instructions for MMA and TMA [python/fmha_sm100/csrc/fmha_sm100_inst.jinja:31-36]().
*   **Split-KV Reduction**: A specialized kernel that combines partial results and LogSumExp (LSE) from multiple KV splits [python/fmha_sm100/csrc/fmha_sm100_reduction.cu:17-38]().
*   **Sparse TopK**: A high-performance selection kernel that identifies significant blocks for the subsequent sparse pass [python/fmha_sm100/csrc/sparse_topk_select.cu:17-21]().

For details, see [CUDA Kernel Implementation: Params, Planner, and Reduction](#2.3) and [CUTLASS Kernel Headers: Warp-Specialized Forward Pass](#2.4).

### Supporting Infrastructure
The JIT stack is supported by a set of utility headers providing:
*   **Vectorized Types**: Efficient handling of narrow dtypes [python/fmha_sm100/jit.py:189-194]().
*   **Memory Management**: Workspace allocation and TMA descriptor management [python/fmha_sm100/api.py:78-86]().
*   **Validation**: Smoke and integration tests to ensure correctness across the JIT variants.

For details, see [Utility Headers: Vector Types, Masking, Memory, and Tracing](#2.5).

---

