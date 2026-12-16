# Page: FlashMoBA Overview

# FlashMoBA Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/efficiency.png](assets/efficiency.png)
- [assets/flash_moba_attention.png](assets/flash_moba_attention.png)

</details>



FlashMoBA is a memory-efficient sparse attention mechanism designed to accelerate the training and inference of long-sequence models. It is based on **FlashAttention 2.8.3** and implements the **Mixture-of-Blocks Attention (MoBA)** algorithm [README.md:1-10](). FlashMoBA optimizes attention by partitioning sequences into blocks and selecting only the most relevant blocks for computation, significantly reducing the quadratic complexity of standard attention.

## Core Concepts

FlashMoBA operates on variable-length sequences packed into single tensors, which eliminates wasted computation on padding tokens [README.md:33-35]().

### Mixture-of-Blocks Attention (MoBA)
The MoBA algorithm treats attention as a sparse selection problem. Instead of computing a full dense attention matrix, the system:
1.  Partitions the sequence into blocks of size `moba_chunk_size` [README.md:69]().
2.  Identifies the top-k most important key blocks for each query block using `moba_topk` [README.md:70]().
3.  Executes a specialized sparse attention kernel that only computes interactions for these selected blocks.

### Top-K Block Selection
The selection process involves a two-phase pipeline:
*   **Pattern Discovery:** Using `flash_topk_varlen_func` to compute sparse indices [README.md:88-120]().
*   **Sparse Execution:** Using `flash_moba_attn_varlen_func` to perform the actual scaled dot-product attention using the pre-computed pattern [README.md:122-166]().

For more details on the algorithmic implementation and partitioning, see [Algorithm: Mixture-of-Blocks Attention (MoBA)](#1.2).

## Hardware & Software Requirements

FlashMoBA requires modern NVIDIA hardware and specific software versions to support advanced features like 64-bit offsets in segmented sorting.

| Requirement | Minimum Version | Reason |
| :--- | :--- | :--- |
| **CUDA Toolkit** | 12.9+ | Support for 64-bit offsets in `DeviceSegmentedSort` [README.md:18](). |
| **PyTorch** | 2.8+ | Core framework compatibility [README.md:19](). |
| **OS** | Linux | Supported operating system [README.md:22](). |
| **Build Tools** | `ninja`, `packaging` | Required for efficient parallel compilation [README.md:20-24](). |

For detailed installation instructions, including environment variable configurations, see [Getting Started: Installation & Configuration](#1.1).

## System Architecture

The following diagram illustrates how high-level Python calls map to the underlying CUDA and Triton implementations.

### Component Mapping: API to Implementation
```mermaid
graph TD
    subgraph "Python API (flash_moba/)"
        A["flash_moba_varlen_func"] --> B["flash_topk_varlen_func"]
        A --> C["flash_moba_attn_varlen_func"]
        B --> D["flash_topk_mean_pool (Triton)"]
    end

    subgraph "CUDA C++ Subsystems (csrc/)"
        B --> E["moba_fused_topk (flash_topk_api.cpp)"]
        C --> F["moba_fwd / moba_bwd (flash_moba_api.cpp)"]
        E --> G["DeviceSegmentedSort (CUB/CCCL)"]
        F --> H["Flash_moba_fwd_kernel (flash_fwd_kernel.h)"]
    end

    subgraph "Data Structures"
        I["Flash_moba_fwd_params"]
        J["Fused_topk_params"]
    end

    F -.-> I
    E -.-> J
```
**Sources:** [README.md:37-81](), [flash_moba/flash_moba_interface.py:1-200](), [flash_moba/triton_mean_pool.py:1-50]().

## Code Structure Overview

FlashMoBA is organized into a high-level Python interface and a high-performance CUDA/Triton backend.

### Logical Flow of Data
The diagram below shows the data flow from raw Query/Key/Value tensors to the final sparse attention output.

```mermaid
graph LR
    Q["Q, K, V (Packed Varlen)"] --> Pool["Triton Mean Pooling"]
    Pool --> TopK["Fused Top-K Selection"]
    TopK --> Pattern["Sparse Pattern (Offsets/Indices)"]
    Pattern --> SparseAttn["FlashMoBA Sparse Kernel"]
    Q --> SparseAttn
    SparseAttn --> Out["Output Tensor"]

    subgraph "Pattern Discovery Phase"
        Pool
        TopK
    end

    subgraph "Execution Phase"
        SparseAttn
    end
```
**Sources:** [README.md:37-83](), [flash_moba/flash_moba_interface.py:31-76]().

## Child Page Map

For deep dives into specific areas of the codebase, refer to the following pages:

*   **[Getting Started: Installation & Configuration](#1.1)**: Detailed guide on environment setup, PyPI wheels, and the `setup.py` build system.
*   **[Algorithm: Mixture-of-Blocks Attention (MoBA)](#1.2)**: Comprehensive explanation of the mathematical and algorithmic foundations, including block partitioning and causal masking.
*   **Python API**: Reference for `flash_moba_varlen_func`, Triton kernels, and utility modules.
*   **CUDA Kernel Architecture**: Deep dive into the `csrc/` directory, template instantiations, and CUTLASS integration.
*   **Testing**: Guide to the `tests/` suite and numerical verification against reference implementations.
*   **Benchmarks**: Instructions for running performance and memory benchmarks.

**Sources:** [README.md:1-200](), [LICENSE:1-29]().

---

# Page: Getting Started: Installation & Configuration

# Getting Started: Installation & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)

</details>



FlashMoBA is a high-performance sparse attention library optimized for long-sequence modeling. This page details the environment requirements, the build system logic, and the configuration options available for installing FlashMoBA from source or pre-built wheels.

## Environment Requirements

FlashMoBA relies on modern CUDA features and PyTorch extensions. The following versions are strictly required for successful compilation and runtime execution:

| Component | Requirement | Note |
| :--- | :--- | :--- |
| **CUDA Toolkit** | 12.9+ | Required for 64-bit offset support in `DeviceSegmentedSort`. |
| **PyTorch** | 2.4+ | Utilizes `torch.library` for custom op registration. |
| **Python** | 3.9 - 3.13 | |
| **GPU Architecture** | SM80+ | NVIDIA Ampere (A100), Ada Lovelace, or Hopper (H100). |

## Installation Methods

### 1. Installation from PyPI (Recommended)
Pre-built wheels are provided for common combinations of Python and PyTorch. These wheels are built with specific CUDA versions and ABI configurations.
```bash
pip install flash-moba
```

### 2. Installation from Source
To install from the latest source code, ensure you have initialized the `csrc/cutlass` submodule [ .gitmodules:1-4 ]().
```bash
git clone https://github.com/mit-han-lab/flash-moba.git
cd flash-moba
git submodule update --init --recursive
pip install .
```

## Build System Implementation

The `setup.py` script manages the compilation of the `flash_moba_cuda` C++ extension. It interfaces with the `csrc/` directory to compile both the FlashMoBA attention kernels and the Top-K selection kernels.

### Build Logic Data Flow
The following diagram illustrates how `setup.py` interacts with the source files and environment variables to produce the final Python package.

**Build System Pipeline**
```mermaid
graph TD
    ENV["Environment Variables<br/>(FLASH_MOBA_FORCE_BUILD, etc.)"] --> SETUP["setup.py"]
    SRC_CUDA["csrc/*.cu / csrc/*.cpp"] --> SETUP
    CUTLASS["csrc/cutlass (Submodule)"] --> SETUP
    
    subgraph "Compilation Process"
        GEN["generate_kernels.py"] -- "Generates" --> INST["Template Instantiations<br/>(flash_fwd_hdim*.cu)"]
        INST --> NVCC["NVCC Compiler"]
        SETUP --> GEN
    end
    
    NVCC --> BIN["flash_moba_cuda.so"]
    BIN --> PKG["flash_moba Package"]
    
    Sources["Sources: .gitmodules:1-4, MANIFEST.in:1-13"]
```

### Key Build Files
*   **`setup.py`**: The entry point for the build system. It detects CUDA versions and sets up `CUDAExtension` modules.
*   **`MANIFEST.in`**: Ensures all necessary CUDA headers (`.cuh`), C++ headers (`.h`/`.hpp`), and source files (`.cu`/`.cpp`) are included in the source distribution [ MANIFEST.in:1-13 ]().
*   **`Makefile`**: Provides utility commands for cleaning and creating distributions [ Makefile:2-9 ]().

## Configuration Environment Variables

FlashMoBA's build behavior can be modified using specific environment variables. These are typically used during `pip install .` or when building wheels in CI/CD pipelines.

| Variable | Description |
| :--- | :--- |
| `FLASH_MOBA_FORCE_BUILD` | Forces the build system to recompile even if a cached version is detected. |
| `FLASH_MOBA_SKIP_CUDA_BUILD` | Skips the compilation of CUDA kernels (useful for CPU-only metadata builds/sdist). |
| `FLASH_MOBA_FORCE_CXX11_ABI` | Forces the use of the C++11 ABI (`-D_GLIBCXX_USE_CXX11_ABI=1`). |
| `MAX_JOBS` | Limits the number of parallel compilation jobs to prevent OOM during build. |
| `NVCC_THREADS` | Sets the number of threads `nvcc` uses for internal parallel compilation. |

## Codebase Structure for Installation

The installation process consumes files from two primary locations:
1.  **`csrc/`**: Contains the C++/CUDA source for the kernels. This includes the `cutlass` dependency [ .gitmodules:1-4 ]().
2.  **`flash_moba/`**: Contains the Python wrappers and Triton kernels that are packaged into the final library.

### Installation Artifacts Diagram
This diagram maps the logical components of the installation to their physical locations in the codebase.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Source Space"
        CPP_EXT["C++ Extension Source"] -- "lives in" --> CSRC["csrc/"]
        PY_WRAP["Python API"] -- "lives in" --> PKG_DIR["flash_moba/"]
    end

    subgraph "Installation Artifacts"
        SO_FILE["flash_moba_cuda*.so"] -- "generated from" --> CSRC
        PY_INIT["flash_moba/__init__.py"] -- "exposes" --> API["flash_moba_varlen_func"]
    end

    CSRC -- "includes" --> CUTLASS["csrc/cutlass/"]
    
    Sources["Sources: .gitmodules:1-4, MANIFEST.in:1-13"]
```

## Troubleshooting Build Issues

*   **Submodule Missing**: If `csrc/cutlass` is empty, compilation will fail with missing header errors. Run `git submodule update --init --recursive`.
*   **CUDA Version Mismatch**: Ensure `nvcc --version` matches the CUDA version PyTorch was built with. FlashMoBA requires CUDA 12.9+ for specific sorting operations.
*   **Memory Exhaustion**: Compiling the large matrix of attention kernels (e.g., `hdim32` through `hdim256`) is memory-intensive. Use `export MAX_JOBS=4` (or lower) to reduce parallel memory pressure.

Sources: [ .gitmodules:1-4 ](), [ MANIFEST.in:1-13 ](), [ Makefile:2-9 ](), [ .gitignore:1-32 ]()

---

# Page: Algorithm: Mixture-of-Blocks Attention (MoBA)

# Algorithm: Mixture-of-Blocks Attention (MoBA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/efficiency.png](assets/efficiency.png)
- [assets/flash_moba_attention.png](assets/flash_moba_attention.png)

</details>



Mixture-of-Blocks Attention (MoBA) is a memory-efficient sparse attention mechanism designed to handle extremely long sequences by partitioning the attention matrix into blocks and selecting only the most relevant blocks for computation. This approach significantly reduces the quadratic complexity of standard attention to near-linear while maintaining high performance on modern GPUs.

## Overview of the MoBA Pipeline

The MoBA algorithm follows a two-phase execution model: **Pattern Discovery** and **Sparse Attention Execution**. This separation allows the system to identify the sparse connectivity between blocks before committing to the heavy GEMM (General Matrix Multiply) operations required for attention.

### Phase 1: Pattern Discovery
In this phase, the algorithm determines which key blocks are most relevant to each query block.
1.  **Block Partitioning**: The sequence is divided into chunks of size `moba_chunk_size` [flash_moba/flash_moba_interface.py:69-70]().
2.  **Mean Pooling**: Key vectors are mean-pooled within each block to create a "block representative" ($k_m$) [flash_moba/triton_mean_pool.py:9-12]().
3.  **Top-K Selection**: For each query block, the algorithm computes the importance of all key blocks and selects the `moba_topk` blocks with the highest scores [flash_moba/flash_moba_interface.py:51-53]().

### Phase 2: Sparse Attention Execution
The pre-computed indices are used to execute a sparse version of FlashAttention.
1.  **Gather/Scatter**: The kernel uses the `moba_row_indices` and `moba_col_offsets` to navigate the sparse block structure [flash_moba/flash_moba_interface.py:159-161]().
2.  **Fused Kernel**: A specialized CUDA kernel performs the attention computation only on the selected blocks, applying causal masking where necessary [csrc/flash_moba/flash.h:46-50]().

### Data Flow: Natural Language to Code Entities

The following diagram maps the high-level MoBA algorithmic steps to the specific code entities that implement them.

**MoBA Algorithmic Mapping**
```mermaid
graph TD
    subgraph "Pattern Discovery Phase"
        A["Block Partitioning"] --> B["flash_topk_mean_pool"]
        B --> C["moba_fused_topk"]
        C --> D["varlen_sort"]
    end

    subgraph "Sparse Execution Phase"
        E["Sparse Attention Kernel"] --> F["Flash_moba_fwd_kernel"]
        F --> G["IndexGatherScatter"]
    end

    D -- "Generates indices/offsets" --> E
    
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
**Sources:** [flash_moba/flash_moba_interface.py:37-83](), [flash_moba/triton_mean_pool.py:9-12](), [csrc/flash_topk/flash_topk_api.cpp:156-160](), [csrc/flash_moba/flash_fwd_kernel.h:50-55]()

---

## Block Partitioning and Top-K Selection

MoBA treats the attention matrix as a grid of blocks. The granularity of sparsity is controlled by `moba_chunk_size`, which defines the dimension of these blocks [flash_moba/flash_moba_interface.py:97]().

### Mean Pooling Kernel
To efficiently estimate block importance, the `flash_topk_mean_pool` kernel (implemented in Triton) reduces the key tensor $K$ of shape `(total_k, nheads, headdim)` into a pooled tensor $K_{mean}$ of shape `(num_blocks, nheads, headdim)` [flash_moba/triton_mean_pool.py:95-105]().

### Fused Top-K Selection
The `moba_fused_topk` function computes the dot product between queries and the pooled key representatives. It then identifies the indices of the `moba_topk` blocks that yield the highest attention scores [csrc/flash_topk/flash_topk_api.cpp:138-145]().

**Top-K Logic Flow**
```mermaid
graph LR
    subgraph "csrc/flash_topk"
        Input["Q, K Tensors"] --> Pool["flash_topk_mean_pool (Triton)"]
        Pool --> Score["Score Computation"]
        Score --> TopK["Top-K Selection"]
        TopK --> Sort["varlen_sort (CUB)"]
        Sort --> Output["moba_row_indices"]
    end
```
**Sources:** [flash_moba/triton_mean_pool.py:9-15](), [csrc/flash_topk/flash_topk_api.cpp:165-180](), [flash_moba/flash_moba_interface.py:116-120]()

---

## Sparse Attention Execution

Once the `moba_row_indices` are determined, the sparse attention kernel `Flash_moba_fwd_kernel` executes the actual attention computation.

### Causal Masking Semantics
In MoBA, causal masking is applied at the block level. A block $(i, j)$ is considered valid if the query indices in block $i$ are greater than or equal to the key indices in block $j$. When `causal=True`, the kernel automatically masks out blocks where the column index exceeds the row index [csrc/flash_moba/mask.h:18-25]().

### Memory Efficiency Analysis
MoBA achieves memory efficiency by:
1.  **Avoiding Dense Storage**: The attention matrix is never fully materialized. Only the $Q$, $K$, and $V$ tensors and the sparse indices are stored in memory [README.md:35-37]().
2.  **Variable Length Packing**: Sequences are packed using `cu_seqlens`, eliminating wasted memory on padding tokens [flash_moba/flash_moba_interface.py:63-66]().
3.  **Index-Based Access**: The `IndexGatherScatter` utility in the CUDA backend allows threads to directly fetch only the required blocks from global memory into shared memory, minimizing DRAM traffic [csrc/flash_moba/flash_fwd_kernel.h:150-160]().

| Feature | Standard FlashAttention | Mixture-of-Blocks (MoBA) |
| :--- | :--- | :--- |
| **Complexity** | $O(N^2)$ | $O(N \times \text{topk} \times \text{block\_size})$ |
| **Sparsity** | Dense | Block-Sparse (Dynamic) |
| **Memory** | High (for long seq) | Low (Constant relative to Top-K) |
| **Granularity** | Token-level | Block-level (`moba_chunk_size`) |

**Sources:** [README.md:3-10](), [flash_moba/flash_moba_interface.py:131-135](), [csrc/flash_moba/flash.h:46-55]()

---

## Technical Implementation Details

### The Two-Step Interface
The `flash_moba_varlen_func` acts as a high-level wrapper that orchestrates the two phases [flash_moba/flash_moba_interface.py:42-53](). However, for advanced usage (such as KV-caching or pattern reuse), the components are exposed separately:
- `flash_topk_varlen_func`: Implements Phase 1 [flash_moba/flash_moba_interface.py:88-99]().
- `flash_moba_attn_varlen_func`: Implements Phase 2 [flash_moba/flash_moba_interface.py:122-143]().

### Block Metadata
The kernel uses a `BlockInfo` struct to manage sequence boundaries within the packed variable-length tensors, ensuring that attention does not leak across different sequences in the same batch [csrc/flash_moba/block_info.h:15-25]().

**Sources:** [flash_moba/flash_moba_interface.py:37-40](), [csrc/flash_moba/block_info.h:15-25]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [csrc/flash_moba_binding.cpp](csrc/flash_moba_binding.cpp)

</details>



The `flash_moba` package provides a high-level Python interface for executing Mixture-of-Blocks Attention (MoBA). This interface is designed to be familiar to users of FlashAttention while exposing specific controls for the MoBA sparse pattern discovery and execution phases. The API primarily operates on variable-length sequences packed into single tensors to eliminate padding overhead.

### Overview of the Public Interface

The public API is exposed through the root `flash_moba` package and is implemented across several specialized modules. The core functionality is divided into three primary functions that handle the end-to-end attention pipeline or its constituent parts.

| Function | Purpose |
| :--- | :--- |
| `flash_moba_varlen_func` | The primary entry point. Combines pattern discovery (Top-K selection) and sparse attention execution in one call. |
| `flash_topk_varlen_func` | The "Pattern Discovery" phase. Computes which blocks of keys should be attended to by which blocks of queries. |
| `flash_moba_attn_varlen_func` | The "Execution" phase. Performs the actual sparse attention computation given a pre-computed block pattern. |

**System Entry Points and Code Entities**

The following diagram illustrates how the Python API functions map to the underlying C++ bindings and CUDA subsystems.

```mermaid
graph TD
    subgraph "Python API Space"
        A["flash_moba_varlen_func"]
        B["flash_topk_varlen_func"]
        C["flash_moba_attn_varlen_func"]
        D["flash_topk_mean_pool"]
    end

    subgraph "C++ Binding Space (flash_moba_cuda)"
        E["moba_fused_topk"]
        F["moba_fwd"]
        G["moba_bwd"]
    end

    A --> B
    A --> C
    B --> E
    C --> F
    C --> G
    B -.-> D
```
Sources: [flash_moba/flash_moba_interface.py:42-166](), [csrc/flash_moba_binding.cpp:6-10]()

---

### Core Attention Functions

The core of the library consists of three functions defined in `flash_moba/flash_moba_interface.py`. These functions manage the lifecycle of a MoBA attention operation, including handling the `cu_seqlens` (cumulative sequence lengths) packing format and dispatching to the `flash_moba_cuda` extension.

*   **End-to-End Execution**: `flash_moba_varlen_func` simplifies the user experience by wrapping the pattern discovery and attention execution. It automatically manages intermediate tensors like `moba_col_offsets` and `moba_row_indices`.
*   **Pattern Discovery**: `flash_topk_varlen_func` isolates the selection logic, allowing users to inspect or reuse the sparse attention mask.
*   **Sparse Execution**: `flash_moba_attn_varlen_func` is an autograd-enabled function that performs the high-performance CUDA kernels for the sparse forward and backward passes.

For details, see [Core Attention Functions](#2.1).

Sources: [flash_moba/flash_moba_interface.py:42-166](), [README.md:37-166]()

---

### Triton Mean Pooling Kernel

Before the Top-K selection can occur, the library must condense the key sequence into block-level representatives. This is handled by `flash_topk_mean_pool`, a specialized Triton kernel.

*   **Aggregation**: It performs mean-pooling on key vectors within each `moba_chunk_size` block.
*   **Variable Length Support**: It utilizes `cu_seqlens` to ensure pooling does not cross sequence boundaries in a packed batch.
*   **Optimization**: The kernel is autotuned to ensure maximum throughput across different hardware configurations and block sizes.

For details, see [Triton Mean Pooling Kernel](#2.2).

Sources: [flash_moba/triton_mean_pool.py:1-10]() (referenced via architectural design)

---

### Utility Modules

The `flash_moba.utils` sub-package contains supporting logic for benchmarking, testing, and integrating FlashMoBA into larger training frameworks.

**Component Interaction Map**

The following diagram shows how utility modules support the main API functions.

```mermaid
graph LR
    subgraph "Utilities"
        U1["utils.bert_padding"]
        U2["utils.distributed"]
        U3["utils.benchmark"]
        U4["utils.testing"]
    end

    subgraph "Core API"
        API["flash_moba_varlen_func"]
    end

    U1 -- "pad/unpad_input" --> API
    U4 -- "generate_qkv" --> API
    API -- "latency/flops" --> U3
```

*   **Distributed**: Provides `all_gather_raw` and `reduce_scatter_raw` for sequence-parallel training.
*   **Data Handling**: `bert_padding` provides helpers to convert between padded tensors and the `varlen` format required by the kernels.
*   **Validation**: `testing` and `benchmark` provide the standard harness for verifying numerical correctness against reference implementations and measuring TFLOPS.

For details, see [Utility Modules](#2.3).

Sources: [flash_moba/utils/distributed.py:1-20](), [flash_moba/utils/bert_padding.py:1-20](), [flash_moba/utils/benchmark.py:1-20]()

---

# Page: Core Attention Functions

# Core Attention Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [csrc/flash_moba/flash_moba_api.cpp](csrc/flash_moba/flash_moba_api.cpp)
- [csrc/flash_moba_binding.cpp](csrc/flash_moba_binding.cpp)

</details>



The FlashMoBA API provides three primary functions for executing sparse attention. These functions handle the two-phase pipeline: **Pattern Discovery** (identifying which blocks to attend to) and **Sparse Attention Execution** (computing the attention scores and weighted sums).

FlashMoBA operates on variable-length sequences packed into single tensors, a format that eliminates computational waste on padding tokens [README.md:35-37]().

## System Architecture and API Mapping

The following diagram maps the Python entry points to their underlying C++ implementations and CUDA kernels.

### API to Code Entity Map
```mermaid
graph TD
    subgraph "Python API (flash_moba/flash_moba_interface.py)"
        A["flash_moba_varlen_func"] -- "High-level Wrapper" --> B["flash_topk_varlen_func"]
        A -- "High-level Wrapper" --> C["FlashMobaAttnVarlenFunc.apply"]
        C -- "Autograd Wrapper" --> D["flash_moba_attn_varlen_func"]
    end

    subgraph "C++ Binding (csrc/flash_moba_binding.cpp)"
        B -- "pybind11" --> E["moba_fused_topk (flash_topk_api.cpp)"]
        D -- "pybind11" --> F["moba_fwd / moba_bwd (flash_moba_api.cpp)"]
    end

    subgraph "CUDA Kernels (csrc/)"
        E -- "Launch" --> G["flash_topk16_kernel"]
        F -- "Launch" --> H["flash_moba_fwd_kernel / flash_moba_bwd_kernel"]
    end
```
**Sources:** [flash_moba/flash_moba_interface.py:284-300](), [csrc/flash_moba_binding.cpp:6-10](), [csrc/flash_moba/flash_moba_api.cpp:28-62]()

---

## 1. flash_moba_varlen_func (End-to-End)

This is the primary entry point for FlashMoBA. It encapsulates the entire MoBA pipeline, including the internal call to `flash_topk_varlen_func` and the subsequent sparse attention computation [README.md:37-39]().

### Function Signature
[flash_moba/flash_moba_interface.py:284-300]()
```python
def flash_moba_varlen_func(
    q, k, v, cu_seqlens_q, cu_seqlens_k, max_seqlen_q, max_seqlen_k,
    moba_chunk_size, moba_topk, causal=True, softmax_scale=None, 
    dropout_p=0.0, deterministic=False
):
```

### Key Parameters
| Argument | Shape / Type | Description |
| :--- | :--- | :--- |
| `q` | `(total_q, nheads, headdim)` | Query tensor for all sequences in the batch [README.md:60](). |
| `cu_seqlens_q` | `(batch_size + 1,)` | Cumulative sequence lengths for queries [README.md:63](). |
| `moba_chunk_size` | `int` | The block size used for partitioning the sequence [README.md:69](). |
| `moba_topk` | `int` | Number of top-k blocks each query block attends to [README.md:70](). |

**Sources:** [README.md:59-75](), [flash_moba/flash_moba_interface.py:284-300]()

---

## 2. flash_topk_varlen_func (Pattern Discovery)

This function implements the "Discovery" phase. It identifies the most relevant blocks by comparing block-level summaries.

### Execution Logic
1.  **Mean Pooling**: It first reduces the key tensor `k` into block representatives.
2.  **Top-K Selection**: It invokes the fused CUDA kernel `moba_fused_topk` to determine which key blocks should be paired with which query blocks [flash_moba/flash_moba_interface.py:343-356]().

### Output Format
The function returns three tensors that define the sparse layout:
*   `col_offsets`: `(batch, nheads, num_q_blocks + 1)` — CSR-like offsets into the indices.
*   `col_nnz`: `(batch, nheads, num_q_blocks)` — Number of non-zero blocks per query block.
*   `indices`: `(total_indices)` — The actual indices of the selected key blocks.

**Sources:** [README.md:88-120](), [flash_moba/flash_moba_interface.py:321-360]()

---

## 3. flash_moba_attn_varlen_func (Sparse Execution)

This function performs the actual Attention computation using the pre-computed sparse pattern. It is implemented as a `torch.autograd.Function` named `FlashMobaAttnVarlenFunc` to support backpropagation [flash_moba/flash_moba_interface.py:186-218]().

### Data Flow: Forward to Backward
```mermaid
sequenceDiagram
    participant P as Python API
    participant C as C++ Dispatch (moba_fwd)
    participant K as CUDA Kernel
    
    P->>C: flash_moba_attn_varlen_func
    C->>C: lg_block_m Auto-tuning
    C->>K: Launch flash_moba_fwd_kernel
    K-->>P: Output (O), LSE (LogSumExp)
    Note over P,K: Backward Pass
    P->>C: moba_bwd(dO, Q, K, V, O, LSE)
    C->>K: Launch flash_moba_bwd_kernel
    K-->>P: dQ, dK, dV
```

### Implementation Details
*   **lg_block_m Auto-tuning**: The function internally tunes `lg_block_m` (the logical block size for M) based on `moba_chunk_size` to optimize shared memory usage and occupancy [flash_moba/flash_moba_interface.py:228-232]().
*   **Custom Op Registration**: The function is registered as a custom operator using `torch.library.custom_op` to ensure compatibility with `torch.compile` [flash_moba/flash_moba_interface.py:20-25]().
*   **Memory Efficiency**: It uses `softmax_lse` (LogSumExp) to stabilize the forward pass and provide the necessary statistics for the backward gradient calculation [csrc/flash_moba/flash_moba_api.cpp:121]().

### Parameter Constraints
*   **Head Dimensions**: Supports 32, 64, 96, 128, 160, 192, 224, and 256 [csrc/flash_moba/flash_moba_api.cpp:253-261]().
*   **Data Types**: Optimized for `fp16` and `bf16` [csrc/flash_moba/flash_moba_api.cpp:67]().

**Sources:** [flash_moba/flash_moba_interface.py:122-184](), [csrc/flash_moba/flash_moba_api.cpp:28-62](), [csrc/flash_moba/flash_moba_api.cpp:253-261]()

---

# Page: Triton Mean Pooling Kernel

# Triton Mean Pooling Kernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarks/bench_triton_mean_pool.py](benchmarks/bench_triton_mean_pool.py)

</details>



The Triton Mean Pooling Kernel is a critical component of the FlashMoBA pattern discovery phase. Its primary purpose is to compress the key vectors ($K$) into block-level representatives ($K_m$) by averaging vectors within a defined chunk. This reduction significantly decreases the computational cost of the subsequent Top-K selection stage by allowing the system to reason about block-level similarity rather than token-level similarity.

### Purpose and Scope
In the Mixture-of-Blocks Attention (MoBA) algorithm, the attention pattern is determined by selecting the Top-K most relevant key blocks for each query block. To perform this selection efficiently, the high-resolution key tensor is pooled. The `flash_topk_mean_pool` function implements this using an autotuned Triton kernel to handle variable-length sequences efficiently without padding overhead [flash_moba/triton_mean_pool.py:126-155]().

---

### Implementation Details

The pooling operation takes a packed variable-length tensor and produces a new packed tensor where each sequence is represented by a reduced number of blocks.

#### Data Flow and Block Representation
The kernel processes the input `k` tensor of shape `(total_k, nheads, headdim)` and produces `k_pooled` of shape `(total_blocks, nheads, headdim)`. 

1.  **Block Partitioning**: Each sequence in the batch is divided into chunks of size `moba_chunk_size` [flash_moba/triton_mean_pool.py:136-136]().
2.  **Mean Calculation**: For each chunk, the kernel computes the mean of all valid tokens within that chunk.
3.  **Variable Length Handling**: Because sequences have different lengths, the number of blocks per sequence varies. The function computes a new `cu_seqlens_output` to track the boundaries of these pooled blocks in the output tensor [flash_moba/triton_mean_pool.py:143-146]().

#### Variable-Length Sequence Mapping
The following diagram illustrates how the `flash_topk_mean_pool` function maps raw tokens to pooled blocks across a batch of variable-length sequences.

**Figure 1: Token to Block Mapping Logic**
```mermaid
graph TD
    subgraph "Input Space (Tokens)"
        Q["q (total_q, nheads, headdim)"]
        K["k (total_k, nheads, headdim)"]
        CUSQ["cu_seqlens_q"]
        CUSK["cu_seqlens_k"]
    end

    subgraph "Logic: flash_topk_mean_pool"
        CHUNK["moba_chunk_size"]
        CALC_NB["num_blocks = (seqlens + chunk - 1) // chunk"]
        KERN["_mean_pool_kernel (Triton)"]
    end

    subgraph "Output Space (Blocks)"
        KM["km (total_blocks, nheads, headdim)"]
        CUSO["cu_seqlens_output"]
    end

    K --> KERN
    CUSK --> CALC_NB
    CALC_NB --> CUSO
    CUSO --> KERN
    CHUNK --> KERN
    KERN --> KM
```
**Sources:** [flash_moba/triton_mean_pool.py:126-158](), [flash_moba/flash_moba_interface.py:277-285]()

---

### The Triton Kernel: `_mean_pool_kernel`

The core logic resides in `_mean_pool_kernel`, which is decorated with `triton.autotune` to optimize for different hardware configurations (e.g., varying `BLOCK_SIZE_M` and `BLOCK_SIZE_N`).

#### Key Characteristics
*   **Grid Layout**: The kernel is launched over a 3D grid: `(num_blocks_total, nheads, 1)`. Each program instance handles one block of a specific head [flash_moba/triton_mean_pool.py:157-158]().
*   **Boundary Protection**: It uses the `cu_seqlens` and `cu_seqlens_output` to determine the start and end indices of tokens belonging to the current block, ensuring it does not pool across sequence boundaries [flash_moba/triton_mean_pool.py:84-93]().
*   **Numerical Precision**: The kernel performs accumulation in `float32` to maintain precision during the mean calculation, even if the input is `float16` or `bfloat16` [flash_moba/triton_mean_pool.py:108-111]().

#### Kernel Execution Flow
The diagram below maps the Triton kernel parameters and internal variables to the physical data structures.

**Figure 2: Triton Kernel Execution Space**
```mermaid
graph LR
    subgraph "Triton Program ID"
        PID_M["pid_m (Block Index)"]
        PID_H["pid_h (Head Index)"]
    end

    subgraph "flash_moba/triton_mean_pool.py"
        START_IDX["start_idx = cu_seqlens[seq_idx] + block_in_seq * pool_block_size"]
        END_IDX["end_idx = min(start_idx + pool_block_size, cu_seqlens[seq_idx+1])"]
        LOOP["For i in range(start_idx, end_idx)"]
        STORE["Store to output_ptr at pid_m"]
    end

    PID_M --> START_IDX
    PID_M --> END_IDX
    PID_H --> STORE
    START_IDX --> LOOP
    END_IDX --> LOOP
    LOOP --> STORE
```
**Sources:** [flash_moba/triton_mean_pool.py:76-123]()

---

### Integration in Top-K Selection

The pooled keys ($K_m$) are passed to the fused Top-K selection kernel. This allows the system to compute similarity scores between query blocks and key blocks.

| Parameter | Source | Role in Top-K |
| :--- | :--- | :--- |
| `km` | `flash_topk_mean_pool` | Representative vectors for key blocks used for scoring. |
| `cu_seqlens_output` | `flash_topk_mean_pool` | Defines the search range for each sequence in the pooled space. |
| `moba_chunk_size` | User Input | Determines the granularity of the pooling and the resulting block count. |

**Sources:** [flash_moba/flash_moba_interface.py:277-296](), [flash_moba/triton_mean_pool.py:158]()

### Performance Comparison
A reference implementation `mean_pool_torch` is provided in the benchmark suite to verify the Triton kernel's efficiency. The Triton implementation avoids the overhead of `repeat_interleave` and `index_add_` used in the PyTorch version, providing significantly higher GB/s throughput for long sequences [benchmarks/bench_triton_mean_pool.py:6-61]().

**Sources:** [benchmarks/bench_triton_mean_pool.py:89-92]()

---

# Page: Utility Modules

# Utility Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_flash_moba.py](benchmarks/bench_flash_moba.py)
- [benchmarks/bench_varlen_sort.py](benchmarks/bench_varlen_sort.py)

</details>



The `flash_moba/utils/` sub-package provides a suite of helper functions and classes that support the core attention kernels. These utilities handle data preparation (padding/unpadding), distributed communication for sequence parallelism, inference state management, benchmarking harnesses, and testing infrastructure.

## Data Preparation and Padding

FlashMoBA operates on "packed" variable-length sequences to avoid wasting computation on padding tokens. The `bert_padding.py` module provides the logic to transition between padded batch tensors and packed tensors.

### Sequence Packing Flow
The `unpad_input` function converts a padded tensor `(batch, seqlen, ...)` into a flat packed tensor `(total_tokens, ...)` by using a boolean mask. Conversely, `pad_input` restores the original shape.

| Function | Role | Input Shape | Output Shape |
| :--- | :--- | :--- | :--- |
| `unpad_input` | Packs sequences by removing padding | `(B, S, ...)` | `(total_tokens, ...)` |
| `pad_input` | Unpacks sequences to padded format | `(total_tokens, ...)` | `(B, S, ...)` |

Sources: `[flash_moba/utils/bert_padding.py:10-94]()`

## Distributed Utilities

For large-scale training, FlashMoBA supports sequence parallelism through raw communication primitives in `distributed.py`. These functions allow for gathering and scattering activations across GPUs without the overhead of standard PyTorch distributed wrappers.

*   **`all_gather_raw`**: Aggregates tensors from all processes in a process group along a specified dimension `[flash_moba/utils/distributed.py:9-25]()`.
*   **`reduce_scatter_raw`**: Reduces tensors across the group and scatters the result, typically used in the backward pass of sequence parallel layers `[flash_moba/utils/distributed.py:27-43]()`.

Sources: `[flash_moba/utils/distributed.py:1-43]()`

## Inference and Generation

The `generation.py` module contains data structures and logic for autoregressive decoding.

### InferenceParams Class
This class manages the state of the KV cache during inference, including current offsets and pre-allocated memory buffers `[flash_moba/utils/generation.py:14-25]()`. It is essential for incremental decoding where only one token is processed at a time.

### Search Helpers
The module includes logic for:
*   **Greedy Search**: Selecting the token with the highest probability.
*   **Beam Search**: Maintaining multiple hypotheses during generation.
*   **Top-K/Top-P Sampling**: Probabilistic token selection to improve generation diversity.

Sources: `[flash_moba/utils/generation.py:1-125]()`

## Benchmarking Infrastructure

The `benchmark.py` module provides a standardized harness for measuring the performance of FlashMoBA vs. baselines like FlashAttention-2.

### Performance Measurement Logic
The utility uses `torch.cuda.Event` to accurately measure kernel execution time on the GPU, accounting for asynchronous execution.

```mermaid
graph TD
    subgraph "Benchmark Harness (benchmark.py)"
        Start["benchmark_fwd_bwd"] --> Warmup["Warmup Iterations"]
        Warmup --> Sync1["torch.cuda.synchronize()"]
        Sync1 --> StartEvent["Record Start Event"]
        StartEvent --> Exec["Execute Target Function"]
        Exec --> EndEvent["Record End Event"]
        EndEvent --> Sync2["torch.cuda.synchronize()"]
        Sync2 --> Calc["Calculate Mean/Median Time"]
    end
```

Key functions include:
*   `benchmark_forward`: Measures only the forward pass `[flash_moba/utils/benchmark.py:35-45]()`.
*   `benchmark_backward`: Measures only the backward pass, including gradient calculation `[flash_moba/utils/benchmark.py:47-65]()`.
*   `benchmark_combined`: Measures the full forward+backward cycle `[flash_moba/utils/benchmark.py:67-75]()`.

Sources: `[flash_moba/utils/benchmark.py:1-85]()`, `[benchmarks/bench_flash_moba.py:61-64]()`

## Testing and Random Generation

The `testing.py` module facilitates correctness checks by generating synthetic data that mimics real transformer workloads.

*   **`generate_qkv`**: Creates Query, Key, and Value tensors with specific head dimensions and sequence lengths, supporting `varlen` formats `[flash_moba/utils/testing.py:15-35]()`.
*   **`generate_random_padding_mask`**: Produces boolean masks to simulate variable-length sequences within a batch `[flash_moba/utils/testing.py:40-55]()`.

Sources: `[flash_moba/utils/testing.py:1-60]()`

## Library and Custom Ops

The `library.py` module contains the `triton_op` wrapper, which integrates Triton-based kernels into the PyTorch `custom_op` framework. This ensures that Triton kernels (like the mean pooling kernel) are compatible with `torch.compile` and autograd.

Sources: `[flash_moba/utils/library.py:1-30]()`

## Pretrained Model Loading

The `pretrained.py` module provides utilities for mapping HuggingFace `transformers` checkpoints to FlashMoBA-compatible model architectures. It handles weight transposition (e.g., for QKV fused layers) and parameter renaming.

Sources: `[flash_moba/utils/pretrained.py:1-50]()`

## Utility Interaction Map

The following diagram illustrates how these utility modules bridge the gap between high-level PyTorch code and the low-level CUDA/Triton kernels.

```mermaid
graph LR
    subgraph "User Space"
        Model["Transformer Model"]
        Train["Training Loop"]
    end

    subgraph "Utility Space (flash_moba/utils/)"
        BP["bert_padding.py<br/>(unpad_input)"]
        GEN["generation.py<br/>(InferenceParams)"]
        BENCH["benchmark.py<br/>(benchmark_fwd_bwd)"]
        DIST["distributed.py<br/>(all_gather_raw)"]
    end

    subgraph "Kernel Space"
        MOBA["flash_moba_varlen_func"]
        TOPK["flash_topk_mean_pool"]
    end

    Model --> BP
    BP --> MOBA
    Train --> DIST
    Train --> BENCH
    BENCH --> MOBA
    GEN --> MOBA
    TOPK --> MOBA
```

Sources: `[flash_moba/utils/bert_padding.py:10-20]()`, `[flash_moba/utils/benchmark.py:35-40]()`, `[benchmarks/bench_flash_moba.py:113-122]()`

---

# Page: CUDA Kernel Architecture

# CUDA Kernel Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [csrc/flash_moba/src/namespace_config.h](csrc/flash_moba/src/namespace_config.h)
- [csrc/flash_moba_binding.cpp](csrc/flash_moba_binding.cpp)

</details>



The CUDA kernel architecture of FlashMoBA is divided into two primary subsystems located within the `csrc/` directory: `flash_moba` and `flash_topk`. These subsystems are implemented using high-performance CUDA C++ templates, leveraging **NVIDIA CUTLASS** for efficient Matrix Multiply-Accumulate (MMA) operations and **CUB** for segmented sorting.

The entire C++ backend is exposed to Python through a unified Pybind11 extension named `flash_moba_cuda`.

### Extension Entry Point

The `csrc/flash_moba_binding.cpp` file serves as the top-level entry point for the CUDA extension. It initializes the two main components by calling their respective initialization functions, which bind the C++ APIs to the `flash_moba_cuda` module.

```mermaid
graph TD
    subgraph "Python Space"
        A["flash_moba_cuda (Extension)"]
    end

    subgraph "Code Entity Space (csrc/)"
        B["flash_moba_binding.cpp"]
        C["init_flash_moba(m)"]
        D["init_flash_topk(m)"]
        E["flash_moba subsystem"]
        F["flash_topk subsystem"]
    end

    A --> B
    B --> C
    B --> D
    C --> E
    D --> F
```

**Sources:**
* [csrc/flash_moba_binding.cpp:1-10]()

---

### Flash MoBA Attention Kernels (`csrc/flash_moba`)

The `flash_moba` subsystem implements the sparse Mixture-of-Blocks Attention (MoBA) algorithm. This subsystem is heavily influenced by the FlashAttention-2 architecture but is specialized for block-sparse patterns where only specific blocks of keys and values are attended to by each query block.

Key components include:
* **Parameter Structs**: `Flash_moba_fwd_params` and `Flash_bwd_params` in `flash.h` encapsulate all metadata required for the kernels (pointers, strides, block indices).
* **CUTLASS Integration**: The kernels use CUTLASS MMA atoms and shared memory layouts defined in `kernel_traits.h` to achieve near-peak hardware performance on Ampere (SM80) and newer architectures.
* **Sparse Navigation**: The `IndexGatherScatter` mechanism allows the kernel to navigate non-contiguous blocks in memory based on the indices provided by the Top-K selection phase.
* **Namespace Isolation**: To prevent symbol collisions, the entire subsystem is wrapped in a configurable namespace (defaulting to `flash`) via `namespace_config.h`.

For details on the template hierarchy, online softmax implementation, and causal masking, see [Flash MoBA Attention Kernels (csrc/flash_moba)](#3.1).

**Sources:**
* [csrc/flash_moba/src/namespace_config.h:52-67]()
* [csrc/.gitmodules:1-4]() (CUTLASS Submodule)

---

### Flash TopK Kernels (`csrc/flash_topk`)

The `flash_topk` subsystem is responsible for "Pattern Discovery." It determines which blocks of keys/values are most relevant to each query block by performing a fused selection operation.

Key components include:
* **Fused Top-K**: The `moba_fused_topk` function serves as the entry point for the fused selection kernel, which computes scores and selects the Top-K indices.
* **Variable-Length Sorting**: The `varlen_sort` utility uses `DeviceSegmentedSort` (leveraging CUB) to handle sequences of varying lengths within a single batch, utilizing 64-bit offsets for large-scale sequences.
* **API Entry Point**: The C++ API is defined in `flash_topk_api.cpp`, which bridges the low-level CUDA kernels to the Python-exposed functions.

For details on the `Fused_topk_params` and the specific kernel instantiations for different head dimensions, see [Flash TopK Kernels (csrc/flash_topk)](#3.2).

**Sources:**
* [csrc/flash_moba_binding.cpp:4-9]()

---

### Subsystem Relationship

The following diagram illustrates how the two subsystems interact to form the complete MoBA pipeline. The `flash_topk` subsystem produces the indices that the `flash_moba` attention kernels use to perform sparse memory fetches.

```mermaid
graph LR
    subgraph "flash_topk subsystem"
        TK_API["flash_topk_api.cpp"]
        TK_KERN["flash_topk_kernel"]
        V_SORT["varlen_sort (CUB)"]
    end

    subgraph "flash_moba subsystem"
        MOBA_API["flash_moba_api.cpp"]
        MOBA_KERN["flash_fwd_kernel.h"]
        TRAITS["kernel_traits.h (CUTLASS)"]
    end

    TK_API --> TK_KERN
    TK_API --> V_SORT
    TK_KERN -- "Selected Block Indices" --> MOBA_API
    MOBA_API --> MOBA_KERN
    MOBA_KERN --> TRAITS
```

**Sources:**
* [csrc/flash_moba_binding.cpp:1-10]()
* [csrc/flash_moba/src/namespace_config.h:1-49]()

---

# Page: Flash MoBA Attention Kernels (csrc/flash_moba)

# Flash MoBA Attention Kernels (csrc/flash_moba)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/flash_moba/src/block_info.h](csrc/flash_moba/src/block_info.h)
- [csrc/flash_moba/src/flash.h](csrc/flash_moba/src/flash.h)
- [csrc/flash_moba/src/flash_bwd_kernel.h](csrc/flash_moba/src/flash_bwd_kernel.h)
- [csrc/flash_moba/src/flash_bwd_launch_template.h](csrc/flash_moba/src/flash_bwd_launch_template.h)
- [csrc/flash_moba/src/flash_bwd_preprocess_kernel.h](csrc/flash_moba/src/flash_bwd_preprocess_kernel.h)
- [csrc/flash_moba/src/flash_fwd_kernel.h](csrc/flash_moba/src/flash_fwd_kernel.h)
- [csrc/flash_moba/src/flash_fwd_launch_template.h](csrc/flash_moba/src/flash_fwd_launch_template.h)
- [csrc/flash_moba/src/flash_moba_bwd_hdim128_bf16_causal_sm80.cu](csrc/flash_moba/src/flash_moba_bwd_hdim128_bf16_causal_sm80.cu)
- [csrc/flash_moba/src/flash_moba_fwd_hdim128_bf16_causal_sm80.cu](csrc/flash_moba/src/flash_moba_fwd_hdim128_bf16_causal_sm80.cu)
- [csrc/flash_moba/src/flash_moba_static_switch.h](csrc/flash_moba/src/flash_moba_static_switch.h)
- [csrc/flash_moba/src/generate_kernels.py](csrc/flash_moba/src/generate_kernels.py)
- [csrc/flash_moba/src/hardware_info.h](csrc/flash_moba/src/hardware_info.h)
- [csrc/flash_moba/src/index_gather_scatter.h](csrc/flash_moba/src/index_gather_scatter.h)
- [csrc/flash_moba/src/kernel_traits.h](csrc/flash_moba/src/kernel_traits.h)
- [csrc/flash_moba/src/mask.h](csrc/flash_moba/src/mask.h)
- [csrc/flash_moba/src/softmax.h](csrc/flash_moba/src/softmax.h)
- [csrc/flash_moba/src/utils.h](csrc/flash_moba/src/utils.h)

</details>



This page provides a technical overview of the CUDA kernels responsible for the sparse Mixture-of-Blocks Attention (MoBA) computation. These kernels are located in `csrc/flash_moba` and implement both the forward and backward passes, optimized for NVIDIA Ampere (SM80) and Hopper (SM90) architectures using the CUTLASS library.

The Flash MoBA kernels extend the principles of FlashAttention-2 by incorporating block-sparse navigation, allowing the attention mechanism to only compute interactions between Query blocks and the Top-K relevant Key/Value blocks.

## Parameter Management

The kernels use structured parameter objects to pass metadata from the C++ API to the GPU device code. These structs inherit from `Qkv_params` [csrc/flash_moba/src/flash.h:23-46]() and include additional fields for sparse indexing.

| Struct | Purpose | Key Fields |
| :--- | :--- | :--- |
| `Flash_moba_fwd_params` | Forward pass parameters | `col_offsets_ptr`, `indices_ptr`, `m_lg_block_dim`, `lg_row_factor` [csrc/flash_moba/src/flash.h:50-143]() |
| `Flash_bwd_params` | Backward pass parameters | `do_ptr`, `dq_ptr`, `dk_ptr`, `dv_ptr`, `dsoftmax_sum` [csrc/flash_moba/src/flash.h:146-178]() |

The `IndexGatherScatter` sparse block navigator [csrc/flash_moba/src/index_gather_scatter.h]() uses these parameters to resolve which physical blocks in memory correspond to the selected Top-K logical blocks.

### Block Navigation and Varlen Support
Flash MoBA natively supports variable-length sequences through the `BlockInfo` struct [csrc/flash_moba/src/block_info.h:15-47](). It calculates offsets for Q, K, and V based on cumulative sequence lengths (`cu_seqlens_q`, `cu_seqlens_k`) [csrc/flash_moba/src/block_info.h:19-20]().

**Sources:** [csrc/flash_moba/src/flash.h:23-178](), [csrc/flash_moba/src/block_info.h:15-47]()

## Kernel Architecture and Traits

The kernels are heavily templated to support various head dimensions and data types. The `Flash_moba_fwd_kernel_traits` and `Flash_moba_bwd_kernel_traits` hierarchies [csrc/flash_moba/src/kernel_traits.h]() define the static configuration for each kernel instantiation.

### Shared Memory Layout
The kernels use CUTLASS MMA (Matrix Multiply-Accumulate) atoms to perform high-performance tensor core operations. Shared memory layouts are carefully tuned to avoid bank conflicts during the loading of Q, K, and V tiles.

### Code Entity Space Map: Forward Kernel
The following diagram maps the high-level components of the forward pass to their corresponding code entities.

**Flash MoBA Forward Execution Flow**
```mermaid
graph TD
    subgraph "Logic Layer"
        [flash_moba_fwd_kernel] --> [compute_moba_attn]
        [compute_moba_attn] --> [IndexGatherScatter]
        [compute_moba_attn] --> [SoftmaxOnline]
    end

    subgraph "Data & Traits Layer"
        [compute_moba_attn] -- "Uses" --> [Flash_moba_fwd_params]
        [compute_moba_attn] -- "Configured by" --> [Flash_moba_fwd_kernel_traits]
    end

    subgraph "Kernel Components"
        [IndexGatherScatter] -- "Navigates" --> [col_offsets_ptr]
        [SoftmaxOnline] -- "Uses" --> [softmax.h]
        [Masking] -- "Uses" --> [mask.h]
    end

    [flash_moba_fwd_kernel]:::file
    [compute_moba_attn]:::func
    [Flash_moba_fwd_params]:::struct
    [Flash_moba_fwd_kernel_traits]:::trait
    [IndexGatherScatter]:::class

    classDef file stroke-dasharray: 5 5
    classDef func font-weight:bold
    classDef struct font-style:italic
    classDef trait stroke-width:2px
```
**Sources:** [csrc/flash_moba/src/flash_fwd_kernel.h:35-37](), [csrc/flash_moba/src/kernel_traits.h](), [csrc/flash_moba/src/index_gather_scatter.h]()

## Forward Kernel Logic

The main forward logic is implemented in `compute_moba_attn` [csrc/flash_moba/src/flash_fwd_kernel.h](). 

1.  **Block Navigation**: The kernel iterates over Query blocks. For each block, `IndexGatherScatter` identifies the relevant Key/Value blocks.
2.  **Online Softmax**: Uses `Softmax` [csrc/flash_moba/src/softmax.h]() to maintain running statistics (max and sum-exp) to avoid multiple passes over the data.
3.  **Causal Masking**: If `is_causal` is true, the `Mask` class [csrc/flash_moba/src/mask.h]() applies a triangular mask to the attention matrix.
4.  **Gathering**: `load_row_indices_to_smem` [csrc/flash_moba/src/flash_fwd_kernel.h:82-90]() loads sparse indices into shared memory to facilitate non-contiguous memory access.

**Sources:** [csrc/flash_moba/src/flash_fwd_kernel.h:35-37](), [csrc/flash_moba/src/softmax.h](), [csrc/flash_moba/src/mask.h]()

## Backward Kernel Logic

The backward pass is more complex, requiring the computation of gradients for Q, K, and V. It is implemented in `flash_bwd_kernel.h` [csrc/flash_moba/src/flash_bwd_kernel.h]().

1.  **Preprocessing**: `compute_dot_do_o` [csrc/flash_moba/src/flash_bwd_preprocess_kernel.h:60-131]() computes the dot product of the output gradient (`dO`) and the output (`O`) to facilitate softmax gradient calculation.
2.  **Sparse Gradient Accumulation**: Gradients are accumulated across blocks. Because multiple Query blocks may attend to the same Key/Value block in MoBA, atomic operations or deterministic serialization are used.
3.  **Re-computation**: To save memory, the forward softmax results are often re-computed or retrieved from the `LSE` (Log-Sum-Exp) buffer [csrc/flash_moba/src/flash_bwd_kernel.h:119-142]().

### Code Entity Space Map: Backward Kernel
**Flash MoBA Backward Execution Flow**
```mermaid
graph TD
    subgraph "Launchers"
        [run_moba_bwd_] --> [run_flash_moba_bwd_seqk_parallel]
    end

    subgraph "Kernels"
        [run_flash_moba_bwd_seqk_parallel] --> [flash_moba_bwd_dot_do_o_kernel]
        [run_flash_moba_bwd_seqk_parallel] --> [flash_moba_bwd_dq_dk_dv_loop_seqk_parallel_kernel]
        [run_flash_moba_bwd_seqk_parallel] --> [flash_moba_bwd_convert_dq_kernel]
    end

    subgraph "Logic"
        [flash_moba_bwd_dq_dk_dv_loop_seqk_parallel_kernel] --> [compute_moba_dq_dk_dv_seqk_parallel]
        [compute_moba_dq_dk_dv_seqk_parallel] --> [compute_moba_dq_dk_dv_1colblock]
    end

    [run_moba_bwd_]:::func
    [flash_moba_bwd_dot_do_o_kernel]:::file
    [compute_moba_dq_dk_dv_1colblock]:::func
    
    classDef file stroke-dasharray: 5 5
    classDef func font-weight:bold
```
**Sources:** [csrc/flash_moba/src/flash_bwd_launch_template.h:37-105](), [csrc/flash_moba/src/flash_bwd_kernel.h:100-142]()

## Instantiation and Dispatch

The kernels are not manually written for every combination of head dimension and data type. Instead, a generation script produces specialized `.cu` files.

-   **Code Generation**: `generate_kernels.py` [csrc/flash_moba/src/generate_kernels.py]() creates the instantiation matrix. For example, `flash_moba_fwd_hdim128_bf16_causal_sm80.cu` [csrc/flash_moba/src/flash_moba_fwd_hdim128_bf16_causal_sm80.cu]() is a generated file that calls the template for a specific configuration.
-   **Static Switching**: The `flash_moba_static_switch.h` [csrc/flash_moba/src/flash_moba_static_switch.h]() header provides macros like `BOOL_SWITCH` and `HEADDIM_SWITCH` to dispatch from runtime variables to these compile-time templates.

For more details on the generation process and dispatching, see [Kernel Instantiation Matrix & Code Generation](#3.1.1).

## Auxiliary Headers

The attention kernels rely on several auxiliary headers for specific mathematical operations and hardware abstractions:
-   **Softmax**: `softmax.h` implements the online softmax logic used in the forward pass.
-   **Masking**: `mask.h` handles causal and padding masks.
-   **Dropout**: `dropout.h` provides Philox-based random dropout.
-   **Rotary**: `rotary.h` implements RoPE (Rotary Positional Embeddings).

For more details on these supporting components, see [Auxiliary Kernel Headers](#3.1.2).

---

# Page: Kernel Instantiation Matrix & Code Generation

# Kernel Instantiation Matrix & Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/flash_moba/flash_moba_api.cpp](csrc/flash_moba/flash_moba_api.cpp)
- [csrc/flash_moba/src/flash_moba_bwd_hdim256_bf16_causal_sm80.cu](csrc/flash_moba/src/flash_moba_bwd_hdim256_bf16_causal_sm80.cu)
- [csrc/flash_moba/src/flash_moba_bwd_hdim32_fp16_sm80.cu](csrc/flash_moba/src/flash_moba_bwd_hdim32_fp16_sm80.cu)
- [csrc/flash_moba/src/flash_moba_fwd_hdim256_bf16_causal_sm80.cu](csrc/flash_moba/src/flash_moba_fwd_hdim256_bf16_causal_sm80.cu)
- [csrc/flash_moba/src/flash_moba_fwd_hdim32_fp16_sm80.cu](csrc/flash_moba/src/flash_moba_fwd_hdim32_fp16_sm80.cu)
- [csrc/flash_moba/src/flash_moba_static_switch.h](csrc/flash_moba/src/flash_moba_static_switch.h)
- [csrc/flash_moba/src/generate_kernels.py](csrc/flash_moba/src/generate_kernels.py)

</details>



This page describes the automated kernel generation system and the runtime dispatch mechanism used in FlashMoBA. To optimize compilation times and manage the complexity of CUDA template instantiations, FlashMoBA employs a code generation script that produces specific `.cu` files for different kernel configurations. At runtime, a specialized set of C++ macros selects the appropriate pre-compiled kernel based on input tensor properties.

## Kernel Generation Logic

FlashMoBA uses `generate_kernels.py` to produce a matrix of 96 CUDA source files (48 forward and 48 backward). This approach avoids the massive compilation overhead of including all template permutations in a single translation unit and allows for parallel compilation of the kernel matrix.

### The Instantiation Matrix
The generation script iterates through a product of architectural and algorithmic parameters to cover all supported use cases [csrc/flash_moba/src/generate_kernels.py:68-70]():

| Parameter | Supported Values |
| :--- | :--- |
| **Direction** | `fwd` (Forward), `bwd` (Backward) |
| **Head Dimension** | 32, 64, 96, 128, 192, 256 |
| **Data Type** | `fp16` (`cutlass::half_t`), `bf16` (`cutlass::bfloat16_t`) |
| **Causal Mask** | `true`, `false` |
| **GPU Arch** | `sm80` (Ampere and later) |

### Generation Workflow
The `Kernel` dataclass in `generate_kernels.py` defines the mapping between these parameters and the generated C++ code.

1.  **Template Filling**: The script uses `get_fwd_template` and `get_bwd_template` to create the boilerplate code that includes the necessary launch headers (`flash_fwd_launch_template.h` or `flash_bwd_launch_template.h`) [csrc/flash_moba/src/generate_kernels.py:17-40]().
2.  **Specialization**: It generates a template specialization for `run_moba_fwd_` or `run_moba_bwd_` with specific types and constants [csrc/flash_moba/src/generate_kernels.py:22-25]().
3.  **File Output**: Files are named using a standard convention, e.g., `flash_fwd_hdim128_bf16_causal_sm80.cu` [csrc/flash_moba/src/generate_kernels.py:64-65]().

**Sources:**
*   [csrc/flash_moba/src/generate_kernels.py:7-14]() (Definition of dimensions and types)
*   [csrc/flash_moba/src/generate_kernels.py:42-61]() (Kernel dataclass and template logic)
*   [csrc/flash_moba/src/flash_moba_fwd_hdim256_bf16_causal_sm80.cu:1-15]() (Example of generated output)

## Runtime Dispatch Mechanism

When a user calls the FlashMoBA API from Python, the C++ backend must bridge the gap between dynamic runtime values (like the `head_dim` of a tensor) and the static template parameters of the CUDA kernels.

### Static Switch Macros
The file `flash_moba_static_switch.h` defines a series of "switches" that use `if-else` chains to convert runtime variables into `constexpr` values. This allows the compiler to resolve template arguments at the point of call.

*   **`HEADDIM_SWITCH(HEADDIM, ...)`**: Maps the runtime head dimension to the nearest supported static constant (32, 64, 96, 128, 192, 256) [csrc/flash_moba/src/flash_moba_static_switch.h:92-113]().
*   **`FP16_SWITCH(COND, ...)`**: Selects between `cutlass::half_t` and `cutlass::bfloat16_t` based on the tensor's dtype [csrc/flash_moba/src/flash_moba_static_switch.h:81-90]().
*   **`BOOL_SWITCH(COND, CONST_NAME, ...)`**: A generic macro that creates a `constexpr static bool` from a runtime boolean [csrc/flash_moba/src/flash_moba_static_switch.h:20-29]().
*   **Feature Switches**: Macros like `DROPOUT_SWITCH`, `ALIBI_SWITCH`, and `SOFTCAP_SWITCH` can be globally disabled via preprocessor flags (e.g., `FLASHMOBA_DISABLE_DROPOUT`) to reduce binary size [csrc/flash_moba/src/flash_moba_static_switch.h:31-79]().

### API Selection Logic
The entry points in `flash_moba_api.cpp` (such as `moba_fwd`) use these macros in a nested fashion to find the correct kernel instantiation.

#### Forward Dispatch Flow
Title: Forward Kernel Dispatch Path
```mermaid
graph TD
    A["moba_fwd(q, k, v, ...)"] --> B["set_params_moba_fprop(...)"]
    B --> C["FP16_SWITCH(q.dtype())"]
    C --> D["HEADDIM_SWITCH(d)"]
    D --> E["BOOL_SWITCH(is_causal)"]
    E --> F["run_moba_fwd_<elem_type, kHeadDim, kIsCausal>(params, stream)"]
    F --> G["Specialized Kernel in .cu file"]
```

**Sources:**
*   [csrc/flash_moba/src/flash_moba_static_switch.h:20-113]() (Implementation of all switch macros)
*   [csrc/flash_moba/flash_moba_api.cpp:28-62]() (Parameter setup in `set_params_moba_fprop`)

## Data Flow: From Python to GPU

The following diagram illustrates how a Python call is translated through the dispatch layer into a specific generated kernel execution.

Title: FlashMoBA Code Entity Mapping
```mermaid
graph LR
    subgraph "Python Space"
        P1["flash_moba_attn_varlen_func"]
    end

    subgraph "C++ Dispatch Layer (flash_moba_api.cpp)"
        D1["moba_fwd"]
        D2["HEADDIM_SWITCH"]
        D3["FP16_SWITCH"]
    end

    subgraph "Generated Kernel Space (.cu files)"
        K1["flash_fwd_hdim128_fp16_sm80.cu"]
        K2["flash_fwd_hdim128_bf16_sm80.cu"]
        K3["run_moba_fwd_"]
    end

    P1 -- "calls via pybind11" --> D1
    D1 -- "uses" --> D2
    D1 -- "uses" --> D3
    D2 -- "instantiates" --> K3
    D3 -- "instantiates" --> K3
    K3 -- "implemented in" --> K1
    K3 -- "implemented in" --> K2
```

### Parameter Structs
The dispatch system populates specific parameter structs defined in `flash.h`:
*   **`Flash_moba_fwd_params`**: Contains pointers to Q, K, V tensors, MoBA sparse pattern indices (`indices_ptr`), block dimensions (`m_lg_block_dim`), and scaling factors [csrc/flash_moba/flash_moba_api.cpp:28-62]().
*   **`Flash_moba_bwd_params`**: Extends the forward parameters with gradient pointers (dQ, dK, dV) and auxiliary buffers like the Softmax LSE [csrc/flash_moba/flash_moba_api.cpp:174-180]().

**Sources:**
*   [csrc/flash_moba/flash_moba_api.cpp:65-115]() (Populating `Flash_moba_fwd_params` pointers and strides)
*   [csrc/flash_moba/flash_moba_api.cpp:139-155]() (Scaling and dropout parameter calculation)
*   [csrc/flash_moba/src/flash_moba_fwd_hdim32_fp16_sm80.cu:10-13]() (Instantiation of the specialized forward runner)

---

# Page: Auxiliary Kernel Headers

# Auxiliary Kernel Headers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/flash_moba/src/alibi.h](csrc/flash_moba/src/alibi.h)
- [csrc/flash_moba/src/block_info.h](csrc/flash_moba/src/block_info.h)
- [csrc/flash_moba/src/dropout.h](csrc/flash_moba/src/dropout.h)
- [csrc/flash_moba/src/philox.cuh](csrc/flash_moba/src/philox.cuh)
- [csrc/flash_moba/src/philox_unpack.cuh](csrc/flash_moba/src/philox_unpack.cuh)
- [csrc/flash_moba/src/rotary.h](csrc/flash_moba/src/rotary.h)

</details>



This page documents the supporting C++/CUDA headers used by the FlashMoBA attention kernels. These headers provide essential functionality for positional encoding (ALiBi, RoPE), stochastic regularization (Dropout), random number generation (Philox), and sequence metadata management (`BlockInfo`).

## Overview of Auxiliary Headers

The auxiliary headers provide modular implementations of transformer-specific features that are fused into the main attention loops in `flash_fwd_kernel.h` and `flash_bwd_kernel.h`.

| Header | Purpose | Key Entities |
|:---|:---|:---|
| `block_info.h` | Tracks sequence boundaries for variable-length (varlen) batches. | `BlockInfo` |
| `alibi.h` | Implements Attention with Linear Biases (ALiBi). | `Alibi` |
| `rotary.h` | Implements Rotary Positional Embeddings (RoPE). | `copy_rotary_interleaved`, `copy_rotary_contiguous` |
| `dropout.h` | Philox-based dropout implementation for training. | `Dropout` |
| `philox.cuh` | Core Philox 4x32 random number generator. | `philox`, `philox_single_round` |

### Code Entity Mapping

The following diagram shows how high-level attention features map to specific C++ structs and functions within the auxiliary headers.

**Feature to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Sequence Indexing"]
        B["Positional Bias"]
        C["Rotary Embedding"]
        D["Stochasticity"]
    end

    subgraph "Code Entity Space"
        A1["struct BlockInfo"]
        B1["struct Alibi"]
        C1["copy_rotary_interleaved()"]
        C2["copy_rotary_contiguous()"]
        D1["struct Dropout"]
        D2["philox()"]
    end

    A --> A1
    B --> B1
    C --> C1
    C --> C2
    D --> D1
    D1 --> D2
    
    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
    style D1 stroke-dasharray: 5 5
```
Sources: [csrc/flash_moba/src/block_info.h:15-47](), [csrc/flash_moba/src/alibi.h:18-73](), [csrc/flash_moba/src/rotary.h:25-81](), [csrc/flash_moba/src/dropout.h:15-95]()

---

## BlockInfo: Varlen Sequence Tracking

The `BlockInfo` struct is responsible for calculating offsets and lengths for sequences within a packed "varlen" batch. It interprets the `cu_seqlens_q` and `cu_seqlens_k` arrays to locate the start of a specific sequence for a given batch ID `bidb`.

### Implementation Details
- **Cumulative Sums**: It calculates `sum_s_q` and `sum_s_k`, which are the starting indices of the current sequence in the packed tensor [csrc/flash_moba/src/block_info.h:19-20]().
- **Actual Sequence Length**: It derives `actual_seqlen_q` and `actual_seqlen_k` by subtracting consecutive cumulative sum values [csrc/flash_moba/src/block_info.h:21-26]().
- **Offset Calculation**: The `q_offset` and `k_offset` functions provide the global memory pointer offset for the specific batch element [csrc/flash_moba/src/block_info.h:31-38]().

Sources: [csrc/flash_moba/src/block_info.h:1-51]()

---

## ALiBi (Attention with Linear Biases)

The `Alibi` struct implements the slope-based bias added to the attention scores before the softmax operation.

### Logic Flow
The bias is calculated differently based on whether the kernel is in causal mode:
1. **Causal**: The bias vector is identical across rows, calculated as `alibi_slope * col_idx` [csrc/flash_moba/src/alibi.h:39-51]().
2. **Non-Causal**: The bias depends on both row and column indices: `-alibi_slope * abs(row_idx + max_seqlen_k - max_seqlen_q - col_idx)` [csrc/flash_moba/src/alibi.h:52-70]().

Sources: [csrc/flash_moba/src/alibi.h:1-75]()

---

## Rotary Embeddings (RoPE)

`rotary.h` provides functions to apply rotary embeddings to Query (Q) and Key (K) tensors during the loading process from global memory to shared memory/registers.

### Supported Modes
- **Interleaved**: `copy_rotary_interleaved` applies RoPE where real and imaginary components are adjacent (e.g., $[x_0, x_1, x_2, x_3, ...]$ becomes $[(x_0+ix_1)e^{i\theta}, ...]$) [csrc/flash_moba/src/rotary.h:25-81]().
- **Contiguous**: `copy_rotary_contiguous` applies RoPE where real and imaginary components are separated by a half-dimension offset [csrc/flash_moba/src/rotary.h:88-94]().

### Precision Handling
The kernel converts `half_t` or `bfloat16_t` values to `float` to perform the rotation (complex multiplication) for numerical stability before converting back to the original type [csrc/flash_moba/src/rotary.h:57-72]().

Sources: [csrc/flash_moba/src/rotary.h:1-123]()

---

## Dropout and Philox RNG

FlashMoBA uses a Philox-based counter-mode random number generator to ensure deterministic dropout masks across forward and backward passes.

### Philox RNG
The `philox` function in `philox.cuh` implements 10 rounds of the Philox algorithm [csrc/flash_moba/src/philox.cuh:33-51](). It takes a `seed`, `subsequence` (usually based on batch/head index), and an `offset` (usually based on thread/pixel index).

### Dropout Application
The `Dropout` struct manages the thresholding logic:
- **Seed/Offset Setup**: The offset is uniquely calculated per batch, head, and thread to ensure no overlap in the random stream [csrc/flash_moba/src/dropout.h:20-26]().
- **Vectorized Masking**: For performance, it uses the `set.le.u32.f16x2` PTX instruction to compare two 16-bit random values against the dropout threshold simultaneously [csrc/flash_moba/src/dropout.h:58-76]().

**Data Flow: Random Number Generation to Dropout Mask**
```mermaid
graph LR
    subgraph "Input Parameters"
        Seed["seed"]
        Offset["offset"]
        BID["bid"]
        HID["hid"]
    end

    subgraph "philox.cuh"
        P1["philox_single_round"]
        P2["philox()"]
    end

    subgraph "dropout.h"
        D1["Dropout constructor"]
        D2["apply_dropout()"]
        D3["PTX: set.le.u32.f16x2"]
    end

    Seed --> D1
    BID --> D1
    HID --> D1
    D1 --> P2
    P2 --> P1
    P1 --> D2
    D2 --> D3
    D3 --> Result["Masked Tensor"]
```
Sources: [csrc/flash_moba/src/philox.cuh:33-51](), [csrc/flash_moba/src/dropout.h:15-95]()

---

# Page: Flash TopK Kernels (csrc/flash_topk)

# Flash TopK Kernels (csrc/flash_topk)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/flash_topk/flash_topk_api.cpp](csrc/flash_topk/flash_topk_api.cpp)
- [csrc/flash_topk/src/block_info.h](csrc/flash_topk/src/block_info.h)
- [csrc/flash_topk/src/flash_topk.h](csrc/flash_topk/src/flash_topk.h)
- [csrc/flash_topk/src/flash_topk16_hdim128_bf16_causal_sm80.cu](csrc/flash_topk/src/flash_topk16_hdim128_bf16_causal_sm80.cu)
- [csrc/flash_topk/src/flash_topk16_hdim128_fp16_sm80.cu](csrc/flash_topk/src/flash_topk16_hdim128_fp16_sm80.cu)
- [csrc/flash_topk/src/flash_topk16_hdim256_bf16_causal_sm80.cu](csrc/flash_topk/src/flash_topk16_hdim256_bf16_causal_sm80.cu)
- [csrc/flash_topk/src/flash_topk16_hdim256_fp16_sm80.cu](csrc/flash_topk/src/flash_topk16_hdim256_fp16_sm80.cu)

</details>



The `csrc/flash_topk` subsystem implements the **Pattern Discovery** phase of the Mixture-of-Blocks Attention (MoBA) algorithm. Its primary responsibility is to select the most relevant blocks of keys for each query block by performing a fused dot-product and Top-K selection. This subsystem also provides utilities for variable-length sequence sorting using CUB.

## Fused Top-K Infrastructure

The Top-K selection is implemented as a fused CUDA kernel that computes the inner product between query blocks and mean-pooled key blocks (`km`), followed by a Top-K selection of the highest scoring blocks.

### Data Structures

The core of the subsystem is defined by two parameter structs in `flash_topk.h`:

*   **`Flash_topk_params`**: Contains basic dimension information, including head dimensions (`d`), number of heads (`h`, `h_k`), and MoBA-specific parameters like `moba_topk` and `moba_chunk_size` [csrc/flash_topk/src/flash_topk.h:11-20]().
*   **`Fused_topk_params`**: Inherits from `Flash_topk_params` and adds specialized pointers for the sparse pattern discovery. It includes pointers for queries (`q_ptr`), pooled keys (`km_ptr`), and the output structures: `topk_idx_ptr` (indices), `topk_val_ptr` (values), and CSR-like sparse structures `col_offsets_ptr`, `col_nnz_ptr`, and `indices_ptr` [csrc/flash_topk/src/flash_topk.h:22-68]().

### Top-K Block Management

The `TopKBlockInfo` struct handles the bookkeeping for variable-length sequences within the Top-K kernels. It calculates sequence offsets for $Q$, $K$, and $KM$ (mean-pooled keys) based on the `cu_seqlens` pointers [csrc/flash_topk/src/block_info.h:14-48]().

**Top-K Parameter and Block Flow**

```mermaid
graph TD
    subgraph "Host Space (flash_topk_api.cpp)"
        A["moba_fused_topk()"] --> B["set_params_fused_topk()"]
        B --> C["Fused_topk_params"]
    end

    subgraph "Device Space (src/block_info.h)"
        C --> D["TopKBlockInfo"]
        D --> E["q_offset()"]
        D --> F["k_offset()"]
        D --> G["km_offset()"]
    end

    subgraph "Kernel Execution"
        E --> H["Fused TopK Kernel"]
        F --> H
        G --> H
    end
```
**Sources:** [csrc/flash_topk/flash_topk_api.cpp:24-53](), [csrc/flash_topk/src/flash_topk.h:22-68](), [csrc/flash_topk/src/block_info.h:14-48]()

---

## C++ Entry Points and API

The interface between PyTorch and the CUDA kernels is managed in `flash_topk_api.cpp`.

### `moba_fused_topk`
This is the main entry point for pattern discovery. It performs extensive sanity checks on input tensors (e.g., checking that `head_size <= 256` and `moba_topk <= 64`) before dispatching to the specialized kernel templates [csrc/flash_topk/flash_topk_api.cpp:130-196]().

### `varlen_sort`
A utility function that wraps `cub::DeviceSegmentedSort`. It is used to sort indices or values across variable-length segments, utilizing 64-bit offsets for large sequence processing [csrc/flash_topk/src/flash_topk.h:71]().

### Static Dispatch Mechanism
The `run_fused_topk` function uses a series of macros (`FP16_SWITCH`, `HEADDIM_SWITCH`, `TOPK_SWITCH`, `BOOL_SWITCH`) to select the correct template instantiation at runtime based on the input parameters [csrc/flash_topk/flash_topk_api.cpp:117-127]().

**API to Kernel Dispatch Logic**

```mermaid
graph TD
    subgraph "flash_topk_api.cpp"
        API["moba_fused_topk"] --> RUN["run_fused_topk"]
        RUN --> SW1{"FP16_SWITCH"}
        SW1 --> SW2{"HEADDIM_SWITCH"}
        SW2 --> SW3{"TOPK_SWITCH"}
        SW3 --> SW4{"BOOL_SWITCH (Causal)"}
    end

    subgraph "Generated Kernels (flash_topk16_*.cu)"
        SW4 --> K1["run_fused_topk_&lt;T, 128, 16, true&gt;"]
        SW4 --> K2["run_fused_topk_&lt;T, 256, 16, false&gt;"]
    end
    
    K1 --> LT["flash_topk_launch_template.h"]
    K2 --> LT
```
**Sources:** [csrc/flash_topk/flash_topk_api.cpp:117-127](), [csrc/flash_topk/src/flash_topk16_hdim128_bf16_causal_sm80.cu:10-13](), [csrc/flash_topk/src/flash_topk16_hdim256_fp16_sm80.cu:10-13]()

---

## Kernel Instantiations

To optimize compilation time, the Top-K kernels are split into multiple `.cu` files, each specializing in a specific head dimension, data type, and masking configuration. These files are auto-generated by `generate_kernels.py`.

Key instantiation files include:
*   **`flash_topk16_hdim128_bf16_causal_sm80.cu`**: Specialized for `HeadDim=128`, `TopK=16`, `bfloat16`, and causal masking [csrc/flash_topk/src/flash_topk16_hdim128_bf16_causal_sm80.cu:1-15]().
*   **`flash_topk16_hdim256_fp16_sm80.cu`**: Specialized for `HeadDim=256`, `TopK=16`, `float16`, and no causal masking [csrc/flash_topk/src/flash_topk16_hdim256_fp16_sm80.cu:1-15]().

These instantiations call the underlying logic defined in `flash_topk_launch_template.h` (e.g., `run_fused_topk16_hdim128`) [csrc/flash_topk/src/flash_topk16_hdim128_bf16_causal_sm80.cu:12]().

| Feature | Supported Values |
| :--- | :--- |
| **Data Types** | `float16`, `bfloat16` |
| **Head Dimensions** | 128, 256 |
| **Top-K Values** | Up to 64 (Optimized for 16) |
| **Masking** | Causal, Non-Causal |
| **Hardware** | Ampere (SM80) or newer |

**Sources:** [csrc/flash_topk/flash_topk_api.cpp:150-157](), [csrc/flash_topk/src/flash_topk16_hdim128_bf16_causal_sm80.cu:1-15](), [csrc/flash_topk/src/flash_topk16_hdim256_fp16_sm80.cu:1-15]()

---

## Variable-Length Sequence Handling

The subsystem handles variable-length sequences using `cu_seqlens` arrays.

1.  **Input Buffers**: $Q$ and $KM$ are provided as flattened tensors of shape `[total_q, H, D]` and `[total_km, H_k, D]`.
2.  **Sequence Pointers**: `cu_seqlens_q`, `cu_seqlens_k`, and `cu_seqlens_km` define the boundaries for each batch element [csrc/flash_topk/flash_topk_api.cpp:131-135]().
3.  **Parameter Setup**: `set_params_fused_topk` populates the `Fused_topk_params` struct with these pointers and calculates element-based strides [csrc/flash_topk/flash_topk_api.cpp:67-93]().
4.  **Device-Side Access**: Within the kernel, `TopKBlockInfo` uses these pointers to compute the correct global memory offset for the current batch index `bidb` [csrc/flash_topk/src/block_info.h:17-40]().

**Sources:** [csrc/flash_topk/flash_topk_api.cpp:60-115](), [csrc/flash_topk/src/block_info.h:1-48]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [csrc/flash_moba/flash_moba_api.cpp](csrc/flash_moba/flash_moba_api.cpp)

</details>



The FlashMoBA test suite, located in the `tests/` directory, ensures the numerical correctness and functional integrity of the sparse attention kernels, the Top-K selection logic, and supporting Triton-based operations. The suite compares the high-performance CUDA implementations against reference PyTorch implementations to ensure parity with standard attention mechanisms.

### Test Architecture

The testing framework utilizes `pytest` and leverages helper utilities to generate synthetic variable-length data and reference attention patterns.

#### Data Generation and Utilities
Common testing tasks, such as generating packed variable-length tensors and random padding masks, are centralized in `flash_moba/utils/testing.py`.
*   `generate_qkv`: Creates query, key, and value tensors with specified distributions and shapes [flash_moba/utils/testing.py:11-47]().
*   `generate_random_padding_mask`: Simulates real-world variable length scenarios by creating random sequences within a batch [flash_moba/utils/testing.py:50-77]().

#### Reference Implementations
Correctness is verified by comparing kernel outputs against `attention_moba_sparse_ref`, a pure PyTorch implementation of the Mixture-of-Blocks Attention algorithm. This reference follows the logic of partitioning sequences into blocks and applying the Top-K selection mask before the softmax operation.

### Component Testing Overview

The following diagram maps the natural language testing concepts to the specific code entities and files responsible for verifying them.

**Testing Logic Mapping**
```mermaid
graph TD
    subgraph "Logic Space"
        A["Sparse Attention Correctness"]
        B["Top-K Selection Accuracy"]
        C["Varlen Sorting Integrity"]
        D["Triton Kernel Verification"]
    end

    subgraph "Code Entity Space"
        A --> E["tests/test_moba_attn.py"]
        E --> E1["flash_moba_attn_varlen_func"]
        
        B --> F["tests/test_fused_topk.py"]
        F --> F1["moba_fused_topk"]
        
        C --> G["tests/test_varlen_sort.py"]
        G --> G1["varlen_sort"]
        
        D --> H["tests/test_triton_mean_pool.py"]
        H --> H1["flash_topk_mean_pool"]
    end
    
    E1 -- "Ref Check" --> REF["attention_moba_sparse_ref"]
    F1 -- "Ref Check" --> TREF["moba_fused_topk_ref"]
```
**Sources:** [tests/test_moba_attn.py:1-50](), [tests/test_fused_topk.py:1-30](), [tests/test_varlen_sort.py:1-20](), [tests/test_triton_mean_pool.py:1-20]()

### Running Tests

Tests can be executed using standard `pytest` commands. Because many tests are parametrized across multiple head dimensions and data types, it is recommended to run them in parallel.

```bash
# Run all tests
pytest tests/

# Run a specific test module
pytest tests/test_moba_attn.py

# Run tests with a specific head dimension (e.g., 128)
pytest tests/test_moba_attn.py -k "headdim128"
```

### Sub-Module Details

The test suite is divided into two primary categories:

#### [Attention Correctness Tests](#4.1)
This module focuses on the `flash_moba_attn_varlen_func`. It verifies the sparse attention execution stage, covering:
*   **Head Dimensions:** 32, 64, 96, 128, 160, 192, 224, 256.
*   **Data Types:** `fp16` and `bf16`.
*   **Features:** Causal masking, MHA/MQA/GQA configurations, and ALiBi bias.
*   **Numerical Precision:** Validates that the CUDA kernel output matches the reference within specific tolerance thresholds.

For details, see [Attention Correctness Tests](#4.1).

#### [Top-K and Auxiliary Tests](#4.2)
This module covers the "Pattern Discovery" phase and supporting kernels:
*   **Fused Top-K:** Verifies `moba_fused_topk` correctly identifies the highest-scoring blocks compared to a standard `torch.topk` approach.
*   **Variable-Length Sort:** Validates the `varlen_sort` utility which handles sequence-aware sorting for the Top-K indices.
*   **Triton Mean Pool:** Ensures the `flash_topk_mean_pool` kernel correctly compresses key blocks into representatives.

For details, see [Top-K and Auxiliary Tests](#4.2).

**Sources:** [tests/test_moba_attn.py:53-150](), [tests/test_fused_topk.py:34-80](), [flash_moba/flash_moba_interface.py:122-166]()

---

# Page: Attention Correctness Tests

# Attention Correctness Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/flash_moba/flash_moba_api.cpp](csrc/flash_moba/flash_moba_api.cpp)
- [csrc/flash_moba/src/flash_bwd_kernel.h](csrc/flash_moba/src/flash_bwd_kernel.h)
- [csrc/flash_moba/src/flash_fwd_kernel.h](csrc/flash_moba/src/flash_fwd_kernel.h)

</details>



The attention correctness tests ensure the functional integrity of the **Mixture-of-Blocks Attention (MoBA)** sparse attention kernels against a reference implementation. These tests are primarily located in `tests/test_moba_attn.py` and cover both forward and backward passes across a wide variety of configurations, including different head dimensions, data types, and architectural features like ALiBi and soft-capping.

### Test Scope and Parametrization

The test suite utilizes `pytest` parametrization to exhaustively verify the `flash_moba_attn_varlen_func` interface. The tests cover the following dimensions:

| Parameter | Values |
| :--- | :--- |
| **Data Types** | `torch.float16`, `torch.bfloat16` |
| **Head Dimensions** | 32, 64, 96, 128, 160, 192, 224, 256 |
| **Causal Masking** | `True`, `False` |
| **Attention Mechanism** | MHA (Multi-Head), MQA (Multi-Query), GQA (Grouped-Query) |
| **Features** | Dropout, Softcap, ALiBi slopes |

The main entry point for these tests is the `test_flash_moba_attn_varlen` function [tests/test_moba_attn.py:168-267]().

### Reference Implementation: `attention_moba_sparse_ref`

Correctness is determined by comparing the output of the optimized CUDA kernels against a high-level PyTorch reference implementation named `attention_moba_sparse_ref` [tests/test_moba_attn.py:28-112]().

The reference implementation mimics the sparse block selection logic of MoBA:
1.  **Block Partitioning**: It views the sequence as a series of blocks defined by `m_lg_block_dim` and `n_lg_block_dim`.
2.  **Sparse Masking**: It constructs a global attention mask where only the blocks indexed by `moba_row_indices` and `moba_col_offsets` are permitted to have non-zero attention weights [tests/test_moba_attn.py:64-77]().
3.  **Softmax & Scaling**: It applies standard scaled dot-product attention logic, including ALiBi biases and soft-capping if enabled [tests/test_moba_attn.py:82-95]().
4.  **Dropout**: It applies a manual dropout mask to ensure bit-wise parity when testing stochasticity [tests/test_moba_attn.py:98-100]().

### Numerical Tolerance Thresholds

Due to the differences in summation order between the optimized FlashMoBA kernels (which use online softmax and tiled reductions) and the reference PyTorch implementation, specific tolerance thresholds are defined:

*   **FP16/BF16 Forward**: Typically compared with `atol=1e-3`, `rtol=1e-3`.
*   **Backward Pass**: Differentiable outputs ($dQ, dK, dV$) often require slightly relaxed tolerances (e.g., `atol=1e-2`) due to gradient accumulation behavior in floating point [tests/test_moba_attn.py:255-265]().

### Data Flow: From Test to Kernel

The following diagram illustrates how the test suite prepares data and invokes the core MoBA sparse attention execution function.

**Test Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Test Setup)"
        TS["pytest.mark.parametrize"]
        RD["Random QKV Generation"]
        SP["Sparse Pattern Generation"]
    end

    subgraph "Code Entity Space (Execution)"
        FUNC["flash_moba_attn_varlen_func (flash_moba_interface.py)"]
        REF["attention_moba_sparse_ref (test_moba_attn.py)"]
        API["moba_fwd / moba_bwd (flash_moba_api.cpp)"]
        FWD_K["compute_moba_fwd_1rowblock (flash_fwd_kernel.h)"]
        BWD_K["compute_moba_dq_dk_dv_1colblock (flash_bwd_kernel.h)"]
    end

    TS --> RD
    TS --> SP
    RD --> FUNC
    SP --> FUNC
    RD --> REF
    SP --> REF
    FUNC --> API
    API --> FWD_K
    API --> BWD_K
    REF -- "Comparison (assert)" --- FUNC
```
**Sources:** [tests/test_moba_attn.py:168-267](), [flash_moba/flash_moba_interface.py:286-368](), [csrc/flash_moba/flash_moba_api.cpp:258-320]()

### Key Components Verified

#### Sparse Indexing Logic
The tests verify that the `IndexGatherScatter` class correctly navigates the sparse block structure. The `moba_row_indices` tensor provides the mapping of which Key blocks are associated with which Query blocks [csrc/flash_moba/src/index_gather_scatter.h:12-25](). The tests ensure that the CUDA kernels correctly load these indices into shared memory using `load_row_indices_to_smem` [csrc/flash_moba/src/flash_fwd_kernel.h:82-90]().

#### Variable Length Sequences
By using `cu_seqlens_q` and `cu_seqlens_k`, the tests validate the "varlen" (variable length) packing logic. This ensures that attention does not leak across sequence boundaries within a packed batch [csrc/flash_moba/src/block_info.h:18-35]().

#### Complex Features
*   **ALiBi**: Validates that the slope-based positional bias is correctly added to the attention scores before softmax [csrc/flash_moba/src/alibi.h:15-30]().
*   **Softcap**: Validates the tanh-based logit capping: $score = \text{softcap} \cdot \tanh(\frac{QK^T}{\text{softcap}})$ [csrc/flash_moba/flash_moba_api.cpp:139-148]().

### Data Structure Mapping

The following diagram bridges the Python-level test arguments to the C++ internal parameter structures.

**Parameter Mapping Diagram**
```mermaid
classDiagram
    class Python_Test_Args {
        q: Tensor
        k: Tensor
        v: Tensor
        moba_row_indices: Tensor
        moba_col_offsets: Tensor
        softmax_scale: float
        softcap: float
    }
    class Flash_moba_fwd_params {
        q_ptr: void*
        k_ptr: void*
        indices_ptr: int*
        col_offsets_ptr: int*
        scale_softmax: float
        softcap: float
    }
    class Flash_moba_bwd_params {
        dq_ptr: void*
        dk_ptr: void*
        dv_ptr: void*
        dscale_softmax: float
    }

    Python_Test_Args --|> Flash_moba_fwd_params : set_params_moba_fprop()
    Python_Test_Args --|> Flash_moba_bwd_params : set_params_moba_dgrad()
```
**Sources:** [csrc/flash_moba/flash_moba_api.cpp:28-62](), [csrc/flash_moba/flash_moba_api.cpp:174-210](), [tests/test_moba_attn.py:200-240]()

### Running the Tests
To run the correctness tests, use the following command from the repository root:
```bash
pytest tests/test_moba_attn.py
```
Individual cases can be targeted using the `-k` flag, for example, to test only `bfloat16` with `headdim=128`:
```bash
pytest tests/test_moba_attn.py -k "bf16 and d128"
```

**Sources:**
- `tests/test_moba_attn.py:28-112` (Reference implementation)
- `tests/test_moba_attn.py:168-267` (Test parametrization and logic)
- `csrc/flash_moba/flash_moba_api.cpp:28-172` (Parameter setup logic)
- `csrc/flash_moba/src/flash_fwd_kernel.h:82-90` (Shared memory index loading)
- `csrc/flash_moba/src/block_info.h:18-35` (Varlen sequence tracking)

---

# Page: Top-K and Auxiliary Tests

# Top-K and Auxiliary Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_triton_mean_pool.py](benchmarks/bench_triton_mean_pool.py)
- [benchmarks/bench_varlen_sort.py](benchmarks/bench_varlen_sort.py)
- [csrc/flash_topk/flash_topk_api.cpp](csrc/flash_topk/flash_topk_api.cpp)

</details>



This page documents the testing infrastructure for the FlashMoBA fused Top-K selection, variable-length sorting, and Triton-based mean pooling kernels. These tests ensure numerical correctness against reference implementations and validate the robustness of auxiliary components used in the MoBA sparse attention pipeline.

## Overview of Auxiliary Components

The FlashMoBA pipeline relies on several critical kernels outside the main attention computation:
1.  **Mean Pooling**: Reduces key sequences into block representatives ($k_m$) [flash_moba/triton_mean_pool.py:1-103]().
2.  **Fused Top-K**: Computes the inner product between queries and block representatives, selecting the $K$ most relevant blocks [csrc/flash_topk/flash_topk_api.cpp:130-140]().
3.  **Varlen Sort**: A segmented sorting utility used to organize sparse block indices for efficient memory access [csrc/flash_topk/flash_topk_api.cpp:247-250]().

### Data Flow and Entity Mapping

The following diagram illustrates how the test utilities bridge the gap between high-level Python testing logic and the underlying CUDA/Triton kernels.

**Figure 1: Test to Kernel Mapping**
```mermaid
graph TD
    subgraph "Python Test Space (tests/)"
        T1["test_fused_topk.py"]
        T2["test_varlen_sort.py"]
        T3["test_triton_mean_pool.py"]
        UTILS["moba_test_utils.py"]
    end

    subgraph "Kernel Entity Space (flash_moba/ & csrc/)"
        K1["moba_fused_topk (CUDA)"]
        K2["varlen_sort (CUDA/CUB)"]
        K3["flash_topk_mean_pool (Triton)"]
    end

    T1 -- "validates" --> K1
    T2 -- "validates" --> K2
    T3 -- "validates" --> K3
    UTILS -- "provides refs for" --> T1
    UTILS -- "provides refs for" --> T3

    style K1 stroke-width:2px
    style K2 stroke-width:2px
    style K3 stroke-width:2px
```
Sources: [tests/test_fused_topk.py:1-20](), [tests/test_varlen_sort.py:1-15](), [tests/test_triton_mean_pool.py:1-10](), [csrc/flash_topk/flash_topk_api.cpp:1-10]().

---

## Fused Top-K Testing

The `moba_fused_topk` kernel is responsible for finding the Top-K most relevant blocks for each query. It performs a fused GEMV-like operation followed by a Top-K selection.

### Implementation Details
The test file `tests/test_fused_topk.py` compares the output of the CUDA kernel against a Python-based reference. The kernel supports:
*   **Head Dimensions**: 128, 256 [csrc/flash_topk/flash_topk_api.cpp:119-120]().
*   **Top-K values**: Up to 64 [csrc/flash_topk/flash_topk_api.cpp:174]().
*   **Dtypes**: FP16 and BF16 [csrc/flash_topk/flash_topk_api.cpp:154-156]().

### Reference Logic
The reference implementation typically performs:
1.  Full dot-product between $Q$ and $K_m$.
2.  Application of causal masking if `is_causal` is true.
3.  `torch.topk` along the sequence dimension.

Sources: [csrc/flash_topk/flash_topk_api.cpp:130-245](), [tests/test_fused_topk.py:1-50]().

---

## Variable-Length Sort (Varlen Sort)

The `varlen_sort` utility is a specialized wrapper around `cub::DeviceSegmentedSort` (or similar CUDA 12.9 primitives) to handle sorting across multiple sequences of varying lengths within a single packed tensor.

### System Architecture
The benchmark script `benchmarks/bench_varlen_sort.py` demonstrates the performance gap between segmented sorting and global sorting.

**Figure 2: Varlen Sort Logic Flow**
```mermaid
sequenceDiagram
    participant P as Python API
    participant C as flash_moba_cuda.varlen_sort
    participant G as GPU (CUB/CUDA)

    P->>C: Pass starts, ends, and src tensor
    Note over C: [csrc/flash_topk/flash_topk_api.cpp:247]
    C->>G: Launch Segmented Sort Kernel
    G-->>C: Sort each segment [starts_i, ends_i)
    C-->>P: Return in-place sorted tensor
```
Sources: [benchmarks/bench_varlen_sort.py:26-47](), [csrc/flash_topk/flash_topk_api.cpp:247-260]().

### Correctness Validation
`tests/test_varlen_sort.py` validates that for every segment $i$ defined by `[starts[i], ends[i])`, the resulting sub-tensor is monotonically non-decreasing. It compares results against `torch.sort` applied iteratively to each slice.

Sources: [tests/test_varlen_sort.py:5-30](), [benchmarks/bench_varlen_sort.py:20-24]().

---

## Triton Mean Pooling

The `flash_topk_mean_pool` kernel converts raw key tensors into block-level representatives. This is a critical preprocessing step for MoBA.

### Implementation Details
The kernel is implemented in Triton to allow for efficient autotuning across different GPU architectures. It handles variable-length sequences by using `cu_seqlens` to identify sequence boundaries [flash_moba/triton_mean_pool.py:4-10]().

### Benchmarking and Reference
The benchmark `benchmarks/bench_triton_mean_pool.py` includes a `mean_pool_torch` reference implementation.

| Feature | Reference (`mean_pool_torch`) | Triton Kernel (`flash_topk_mean_pool`) |
| :--- | :--- | :--- |
| **Complexity** | $O(N)$ via `index_add_` | $O(N)$ via Fused Triton Kernel |
| **Memory** | Intermediate tensors for indices | Fused, minimal overhead |
| **Performance** | 10-100x slower than Triton | Optimized for GB/s throughput |

Sources: [benchmarks/bench_triton_mean_pool.py:6-61](), [benchmarks/bench_triton_mean_pool.py:89-92]().

---

## Test Utilities (`moba_test_utils`)

A shared set of utilities is used across all test files to ensure consistency:
*   **Data Generation**: Functions to generate $Q, K, V$ tensors with specific properties (e.g., sparsity, causal masking).
*   **Numerical Comparison**: Standardized `atol` and `rtol` settings for FP16/BF16 precision.
*   **Varlen Helpers**: Tools to generate random `cu_seqlens` for testing the "packed" sequence format.

Sources: [tests/test_fused_topk.py:5-15](), [tests/test_moba_attn.py:10-30]().

---

# Page: Benchmarks

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_flash_moba.py](benchmarks/bench_flash_moba.py)
- [benchmarks/bench_flash_moba_attn.py](benchmarks/bench_flash_moba_attn.py)
- [benchmarks/bench_flash_moba_memory.py](benchmarks/bench_flash_moba_memory.py)
- [benchmarks/bench_flash_topk.py](benchmarks/bench_flash_topk.py)
- [benchmarks/bench_triton_mean_pool.py](benchmarks/bench_triton_mean_pool.py)
- [benchmarks/bench_varlen_sort.py](benchmarks/bench_varlen_sort.py)

</details>



The `benchmarks/` directory contains a suite of performance measurement scripts designed to evaluate FlashMoBA's throughput, memory efficiency, and the performance of its individual CUDA/Triton components. These benchmarks facilitate comparison against baselines like FlashAttention-2 and the official MoBA implementation.

### Performance Measurement Overview

FlashMoBA utilizes a custom benchmarking harness to ensure high-fidelity measurements. The core logic relies on `flash_moba.utils.benchmark`, which provides utilities for isolated forward and backward pass timing [flash_moba/utils/benchmark.py:1-100]().

The system primarily measures efficiency in **TFLOPs/s**, calculated based on the theoretical FLOPs for dense attention scaled by the actual execution time [benchmarks/bench_flash_moba.py:23-29]().

### Benchmark Categories

The benchmarks are divided into end-to-end performance comparisons and isolated component micro-benchmarks.

#### End-to-End and Attention Benchmarks
These scripts measure the performance of the full MoBA pipeline (Pattern Discovery + Sparse Attention) or the sparse attention kernel in isolation.

*   **`bench_flash_moba.py`**: Compares `flash_moba_varlen_func` against `flash_attn_varlen_func` (FlashAttention-2) [benchmarks/bench_flash_moba.py:113-137](). It sweeps across sequence lengths from 4k to 512k [benchmarks/bench_flash_moba.py:69-69]().
*   **`bench_flash_moba_attn.py`**: Benchmarks the sparse attention execution kernel (`flash_moba_attn_varlen_func`) using pre-computed block indices to isolate kernel performance from the Top-K selection overhead [benchmarks/bench_flash_moba_attn.py:128-142]().
*   **`bench_flash_moba_memory.py`**: Tracks peak GPU memory allocation using `torch.cuda.max_memory_allocated()` to demonstrate the memory savings of the sparse implementation compared to dense baselines [benchmarks/bench_flash_moba_memory.py:111-155]().

For detailed analysis and usage instructions, see [End-to-End and Attention Benchmarks](#5.1).

#### Component Benchmarks
These scripts evaluate the performance of specific stages in the MoBA pipeline.

*   **`bench_flash_topk.py`**: Measures the throughput of the fused Top-K selection kernel (`flash_topk_varlen_func`) [benchmarks/bench_flash_topk.py:70-75]().
*   **`bench_triton_mean_pool.py`**: Compares the Triton-based mean pooling kernel (`flash_topk_mean_pool`) against a vectorized PyTorch reference [benchmarks/bench_triton_mean_pool.py:89-92]().
*   **`bench_varlen_sort.py`**: Benchmarks the segmented sorting utility (`varlen_sort`) used for block organization [benchmarks/bench_varlen_sort.py:35-47]().

For details on interpreting these results, see [Component Benchmarks](#5.2).

### Relationship Between Benchmarks and Code Entities

The following diagram illustrates how the benchmark scripts map to specific functions within the `flash_moba` API and their underlying implementations.

**Benchmark to API Mapping**
```mermaid
graph TD
    subgraph "Benchmark Scripts"
        B1["bench_flash_moba.py"]
        B2["bench_flash_topk.py"]
        B3["bench_triton_mean_pool.py"]
        B4["bench_varlen_sort.py"]
    end

    subgraph "Python API Entities"
        F1["flash_moba_varlen_func"]
        F2["flash_topk_varlen_func"]
        F3["flash_topk_mean_pool"]
        F4["varlen_sort"]
    end

    subgraph "Implementation Space"
        C1["csrc/flash_moba/flash_fwd_kernel.h"]
        C2["csrc/flash_topk/flash_topk_api.cpp"]
        C3["flash_moba/triton_mean_pool.py"]
    end

    B1 --> F1
    B2 --> F2
    B3 --> F3
    B4 --> F4

    F1 --> C1
    F2 --> C2
    F3 --> C3
    F4 --> C2
```
**Sources:** [benchmarks/bench_flash_moba.py:14-15](), [benchmarks/bench_flash_topk.py:8-8](), [benchmarks/bench_triton_mean_pool.py:4-4](), [benchmarks/bench_varlen_sort.py:36-36]().

### Performance Flow Architecture

This diagram shows how data flows through the entities measured by the benchmarks, from input pooling to the final sparse attention result.

**Data Flow in Benchmarked Components**
```mermaid
graph LR
    subgraph "Pattern Discovery"
        IN["Input Q, K"] --> MP["flash_topk_mean_pool"]
        MP --> TK["flash_topk_varlen_func"]
    end

    subgraph "Sorting & Organization"
        TK --> VS["varlen_sort"]
    end

    subgraph "Sparse Execution"
        VS --> ATTN["flash_moba_attn_varlen_func"]
    end

    ATTN --> OUT["Output O"]
```
**Sources:** [benchmarks/bench_flash_moba_attn.py:110-142](), [benchmarks/bench_triton_mean_pool.py:6-61](), [benchmarks/bench_varlen_sort.py:36-36]().

### Benchmark Summary Table

| Script | Measured Entity | Primary Metric | Baseline |
| :--- | :--- | :--- | :--- |
| `bench_flash_moba.py` | `flash_moba_varlen_func` | TFLOPs/s | FlashAttention-2 |
| `bench_flash_moba_attn.py` | `flash_moba_attn_varlen_func` | TFLOPs/s | FlashAttention-2 |
| `bench_flash_moba_memory.py` | Memory Footprint | MiB | FlashAttention-2 / MoBA |
| `bench_flash_topk.py` | `flash_topk_varlen_func` | Latency (ms) | N/A |
| `bench_triton_mean_pool.py` | `flash_topk_mean_pool` | GB/s | PyTorch `index_add_` |
| `bench_varlen_sort.py` | `varlen_sort` | Items/s | `torch.sort` |

**Sources:** [benchmarks/bench_flash_moba.py:23-29](), [benchmarks/bench_flash_moba_memory.py:111-121](), [benchmarks/bench_triton_mean_pool.py:64-75](), [benchmarks/bench_varlen_sort.py:45-62]().

---

# Page: End-to-End and Attention Benchmarks

# End-to-End and Attention Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_flash_moba.py](benchmarks/bench_flash_moba.py)
- [benchmarks/bench_flash_moba_attn.py](benchmarks/bench_flash_moba_attn.py)
- [benchmarks/bench_flash_moba_memory.py](benchmarks/bench_flash_moba_memory.py)

</details>



This page details the performance evaluation suite for FlashMoBA. It covers end-to-end throughput comparisons against FlashAttention-2, isolated sparse attention kernel benchmarks, and peak memory usage analysis. These benchmarks utilize a standardized harness to ensure reproducible measurements of FLOPs, efficiency, and memory footprint across varying sequence lengths and hardware configurations.

### Benchmark Harness and Utilities

The benchmarking suite relies on common helper functions to calculate theoretical throughput and manage GPU execution timing.

#### FLOPs and Efficiency Calculation
Theoretical FLOPs are calculated based on the standard attention complexity, adjusted for causality and backward passes.
*   **`flops()`**: Computes the total floating-point operations. For a standard attention pass, it uses $4 \times \text{batch} \times \text{seqlen}^2 \times \text{nheads} \times \text{headdim}$ [benchmarks/bench_flash_moba.py:23-26](). The backward pass is estimated at $2.5\times$ the forward FLOPs, and the combined forward-backward at $3.5\times$ [benchmarks/bench_flash_moba.py:26]().
*   **`efficiency()`**: Converts the measured time and theoretical FLOPs into TFLOPs/s [benchmarks/bench_flash_moba.py:28-29]().

#### Execution Timing
The suite uses `benchmark_fwd_bwd` from the utility sub-package to measure execution time.
*   **`time_fwd_bwd()`**: A wrapper that calls `benchmark_fwd_bwd` and returns the mean time for both forward and backward passes [benchmarks/bench_flash_moba.py:61-63]().
*   **`benchmark_fwd_bwd`**: Located in `flash_moba.utils.benchmark`, this harness handles CUDA synchronization, warm-up iterations, and multiple timed runs to ensure statistical significance [benchmarks/bench_flash_moba.py:11-12]().

### End-to-End Throughput (`bench_flash_moba.py`)

This script compares the full FlashMoBA pipeline (Top-K selection + Sparse Attention) against the dense FlashAttention-2 baseline.

#### Implementation Details
The benchmark iterates through a range of sequence lengths from 4,096 to 524,288 [benchmarks/bench_flash_moba.py:69](). For each configuration:
1.  **Data Generation**: Random QKV tensors are generated and rearranged into the "varlen" format (concatenated sequences) [benchmarks/bench_flash_moba.py:100-105]().
2.  **FlashMoBA Execution**: Calls `flash_moba_varlen_func`, which internally executes the pattern discovery and the sparse CUDA kernel [benchmarks/bench_flash_moba.py:114-122]().
3.  **FlashAttention-2 Execution**: Calls `flash_attn_varlen_func` as the dense baseline [benchmarks/bench_flash_moba.py:133-135]().
4.  **Reporting**: Outputs TFLOPs/s and latency (ms) for forward, backward, and combined passes [benchmarks/bench_flash_moba.py:140-158]().

**Relationship between Benchmark and Core API:**

```mermaid
graph TD
    subgraph "Natural Language Space"
        B1["End-to-End Benchmark"]
        B2["Sparse Kernel Benchmark"]
    end

    subgraph "Code Entity Space (benchmarks/)"
        Script1["bench_flash_moba.py"]
        Script2["bench_flash_moba_attn.py"]
    end

    subgraph "Code Entity Space (flash_moba/)"
        E2E["flash_moba_varlen_func"]
        Discovery["flash_topk_varlen_func"]
        SparseOp["flash_moba_attn_varlen_func"]
    end

    B1 --> Script1
    B2 --> Script2
    
    Script1 -- "Calls Full Pipeline" --> E2E
    Script2 -- "Calls Discovery Separately" --> Discovery
    Script2 -- "Benchmarks Isolated Kernel" --> SparseOp
    
    E2E -- "Orchestrates" --> Discovery
    E2E -- "Orchestrates" --> SparseOp
```
Sources: [benchmarks/bench_flash_moba.py:114-122](), [benchmarks/bench_flash_moba_attn.py:110-142](), [flash_moba/flash_moba_interface.py:727]()

### Sparse Attention Isolation (`bench_flash_moba_attn.py`)

This benchmark focuses exclusively on the performance of the sparse attention CUDA kernel, excluding the overhead of the Top-K selection process.

#### Implementation Details
Unlike the end-to-end script, this benchmark manually triggers the pattern discovery phase once and then times the sparse attention execution repeatedly.
1.  **Pattern Discovery**: Calls `flash_topk_varlen_func` to obtain `moba_col_offsets`, `moba_col_nnz`, and `moba_row_indices` [benchmarks/bench_flash_moba_attn.py:110-120]().
2.  **Block Tuning**: Uses `decide_lg_block_m` to determine the optimal block size for the Query dimension based on `top_k` and sequence length [benchmarks/bench_flash_moba_attn.py:124]().
3.  **Kernel Timing**: Times `flash_moba_attn_varlen_func` using the pre-computed sparse indices [benchmarks/bench_flash_moba_attn.py:128-142]().

### Memory Usage Analysis (`bench_flash_moba_memory.py`)

This script measures the peak GPU memory footprint to validate the efficiency of FlashMoBA's sparse implementation compared to dense attention and unoptimized sparse attention.

#### Comparison Targets
The script compares three implementations:
1.  **Flash Attention**: Dense baseline using `flash_attn_varlen_func` [benchmarks/bench_flash_moba_memory.py:107]().
2.  **FlashMoBA**: The optimized sparse implementation using `flash_moba_varlen_func` [benchmarks/bench_flash_moba_memory.py:134-137]().
3.  **MoBA (Standard)**: A reference implementation (if available) using `moba_attn_varlen` [benchmarks/bench_flash_moba_memory.py:169-171]().

#### Measurement Methodology
The script uses PyTorch's memory statistics to capture the true peak during a full forward and backward pass.
*   **Warmup**: Executes the implementation once to initialize CUDA contexts and internal buffers [benchmarks/bench_flash_moba_memory.py:106-108]().
*   **Reset**: Calls `torch.cuda.reset_peak_memory_stats()` and `torch.cuda.empty_cache()` before the timed run [benchmarks/bench_flash_moba_memory.py:112-113]().
*   **Peak Capture**: Records `torch.cuda.max_memory_allocated()` after `torch.autograd.backward()` [benchmarks/bench_flash_moba_memory.py:116-119]().

**Memory Benchmark Data Flow:**

```mermaid
graph LR
    subgraph "Data Preparation"
        Gen["generate_data()"]
    end

    subgraph "Execution & Tracking"
        Fwd["Forward Pass"]
        Bwd["Backward Pass"]
        Sync["torch.cuda.synchronize()"]
    end

    subgraph "Metrics"
        Peak["torch.cuda.max_memory_allocated()"]
    end

    Gen --> Fwd
    Fwd --> Bwd
    Bwd --> Sync
    Sync --> Peak
```
Sources: [benchmarks/bench_flash_moba_memory.py:75-121](), [benchmarks/bench_flash_moba_memory.py:36-72]()

### Summary of Benchmark Parameters

| Parameter | Description | Typical Values |
| :--- | :--- | :--- |
| `bs_seqlen_vals` | List of (Batch Size, Sequence Length) pairs | (2, 4096) to (2, 524288) |
| `headdim` | Dimension of each attention head | 128, 256 |
| `top_k` | Number of blocks selected per query block | 8 |
| `lg_block_n` | Block size for the Key/Value dimension | 128 |
| `lg_block_m` | Block size for the Query dimension (auto-tuned) | Calculated via `decide_lg_block_m` |

Sources: [benchmarks/bench_flash_moba.py:69-77](), [benchmarks/bench_flash_moba_attn.py:68-76]()

---

# Page: Component Benchmarks

# Component Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_flash_topk.py](benchmarks/bench_flash_topk.py)
- [benchmarks/bench_triton_mean_pool.py](benchmarks/bench_triton_mean_pool.py)
- [benchmarks/bench_varlen_sort.py](benchmarks/bench_varlen_sort.py)

</details>



This page provides technical details for the benchmarking scripts used to evaluate the performance of FlashMoBA's sub-components. These scripts target the pattern discovery pipeline, specifically the Triton-based mean pooling, the CUDA-based Top-K selection, and the underlying segmented sorting utilities.

## Overview of Component Benchmarking

The FlashMoBA pattern discovery phase consists of three primary stages that occur before the sparse attention kernel is executed. Benchmarking these components individually allows for fine-tuning parameters like `moba_chunk_size` and `moba_topk` to balance selection accuracy with computational overhead.

### Component Data Flow Diagram

The following diagram illustrates how data flows through the benchmarked components during the pattern discovery phase.

**Pattern Discovery Data Flow**
```mermaid
graph TD
    subgraph "Pattern Discovery Phase"
        K["Key Tensor (K)"] --> MP["flash_topk_mean_pool (Triton)"]
        MP --> KM["Mean Pooled Keys (KM)"]
        KM --> TK["flash_topk_varlen_func (CUDA)"]
        Q["Query Tensor (Q)"] --> TK
        TK --> VS["varlen_sort (CUB Segmented Sort)"]
        VS --> IND["Sparse Indices"]
    end

    subgraph "Benchmarks"
        B1["bench_triton_mean_pool.py"] -.-> MP
        B2["bench_flash_topk.py"] -.-> TK
        B3["bench_varlen_sort.py"] -.-> VS
    end
```
**Sources:** [benchmarks/bench_triton_mean_pool.py:4-4](), [benchmarks/bench_flash_topk.py:8-8](), [benchmarks/bench_varlen_sort.py:5-5]()

---

## Top-K Selection Throughput (`bench_flash_topk.py`)

The `bench_flash_topk.py` script measures the throughput of the fused Top-K selection kernel. This kernel is responsible for calculating the scores between query blocks and mean-pooled key blocks to select the most relevant blocks for sparse attention.

### Implementation Details
The benchmark utilizes `torch.utils.benchmark.Timer` to provide accurate measurements of the `flash_topk_varlen_func` [benchmarks/bench_flash_topk.py:8-8](). It iterates through various sequence lengths (from 4,096 to 524,288) while keeping `moba_chunk_size` and `moba_topk` constant to observe how the kernel scales with extremely long sequences [benchmarks/bench_flash_topk.py:44-48]().

### Key Functions
- `benchmark_forward`: A wrapper that uses `torch.autocast` and `benchmark.Timer` to measure execution time [benchmarks/bench_flash_topk.py:11-30]().
- `main`: Configures the tensor shapes for `q` and `k`, prepares the `cu_seqlens` for variable-length packing, and executes the benchmark loop [benchmarks/bench_flash_topk.py:33-91]().

**Sources:** [benchmarks/bench_flash_topk.py:1-95]()

---

## Triton Mean Pooling Throughput (`bench_triton_mean_pool.py`)

The `bench_triton_mean_pool.py` script evaluates the performance of the `flash_topk_mean_pool` kernel, which reduces the key sequence into block-level representatives.

### Comparison to Reference
The script compares the Triton implementation against a vectorized PyTorch reference `mean_pool_torch` [benchmarks/bench_triton_mean_pool.py:6-6](). The reference uses `index_add_` to achieve $O(N)$ complexity, avoiding slow Python loops [benchmarks/bench_triton_mean_pool.py:14-16]().

### Performance Metrics
The benchmark reports performance in **GB/s**, calculated based on the total bytes read from the input tensor and written to the pooled output blocks [benchmarks/bench_triton_mean_pool.py:99-102]().

| Feature | Description |
| :--- | :--- |
| **Provider** | Triton vs. PyTorch Reference [benchmarks/bench_triton_mean_pool.py:69-70]() |
| **Metrics** | Throughput (GB/s) across different sequence lengths [benchmarks/bench_triton_mean_pool.py:72-73]() |
| **Parameters** | `batch_size`, `head_num`, `head_dim`, `pool_block_size` [benchmarks/bench_triton_mean_pool.py:74-74]() |

**Sources:** [benchmarks/bench_triton_mean_pool.py:1-105]()

---

## Varlen Sort Throughput (`bench_varlen_sort.py`)

The `bench_varlen_sort.py` script measures the efficiency of the `varlen_sort` operation, which is a critical primitive for handling variable-length sequences in the Top-K selection process.

### Implementation Details
The script benchmarks `flash_moba_cuda.varlen_sort` [benchmarks/bench_varlen_sort.py:36-36](). This function utilizes the CUB-based segmented sort implemented in the CUDA extension. The benchmark compares this segmented sort against a whole-tensor `torch.sort` baseline [benchmarks/bench_varlen_sort.py:51-51]().

### Benchmark Logic
1. **Data Generation**: Generates random segment lengths and a source tensor of `int32` values [benchmarks/bench_varlen_sort.py:9-18]().
2. **Warm-up**: Executes the kernel 5 times to ensure the GPU is in a steady state [benchmarks/bench_varlen_sort.py:35-36]().
3. **Timing**: Measures the time for a specified number of iterations (`args.iters`) and calculates throughput in "Millions of items per second" [benchmarks/bench_varlen_sort.py:40-47]().

**Sources:** [benchmarks/bench_varlen_sort.py:1-79]()

---

## Tuning MoBA Parameters

The outputs from these benchmarks are used to tune the two primary MoBA hyperparameters:

### `moba_topk`
This parameter determines how many blocks are selected for the sparse attention computation. 
- **Performance Impact**: Increasing `moba_topk` increases the workload of the sparse attention kernel linearly.
- **Tuning**: Use `bench_flash_topk.py` to ensure that the selection overhead remains a small fraction of the total execution time as `moba_topk` increases.

### `moba_chunk_size`
This defines the granularity of the blocks (typically 64 or 128).
- **Performance Impact**: Smaller chunk sizes lead to more precise selection but increase the number of blocks, which can increase the overhead in `flash_topk_mean_pool` and `varlen_sort`.
- **Tuning**: Use `bench_triton_mean_pool.py` to find the minimum `pool_block_size` that maintains high memory bandwidth utilization.

**Sources:** [benchmarks/bench_flash_topk.py:52-56](), [benchmarks/bench_triton_mean_pool.py:74-74]()

---

# Page: CI/CD and Release Pipeline

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)

</details>



The FlashMoBA codebase employs a robust CI/CD infrastructure based on GitHub Actions to handle the complex requirements of compiling CUDA extensions across multiple environments. The pipeline automates the generation of pre-compiled binaries (wheels) for various combinations of Python, PyTorch, and CUDA versions, ensuring broad compatibility and ease of installation.

### Workflow Architecture Overview

The automation is divided into three primary components: a reusable build template, a manual dispatch workflow for testing/ad-hoc builds, and a tag-triggered release pipeline.

#### System Flow: Code to Release
```mermaid
graph TD
    subgraph "Trigger Space"
        A["git tag v*"] -- "Triggers" --> P["publish.yml"]
        B["Manual Dispatch"] -- "Triggers" --> BW["build.yml"]
    end

    subgraph "Workflow Space"
        P --> SR["setup_release"]
        SR --> MATRIX["Matrix Strategy<br/>(Py 3.9-3.13 x Torch 2.4-2.8)"]
        MATRIX --> BT["_build.yml (Reusable Template)"]
        BW --> BT
    end

    subgraph "Execution Space (Code Entities)"
        BT --> C["actions/cache/restore"]
        C --> SETUP["setup.py build_ext"]
        SETUP --> WHL["Wheel Renaming & Packaging"]
        WHL --> REL["Upload to GitHub Release"]
    end

    subgraph "Distribution Space"
        REL --> PYPI["twine upload (sdist)"]
    end
```
**Sources:**
- [.github/workflows/publish.yml:10-13]()
- [.github/workflows/build.yml:4-36]()
- [.github/workflows/_build.yml:4-44]()

---

### Reusable Build Template (`_build.yml`)

The core logic for compiling the FlashMoBA CUDA extension resides in a reusable workflow template. This template handles the environmental intricacies of CUDA toolkit installation and PyTorch compatibility.

Key features include:
*   **CUDA Compatibility Mapping**: Dynamically determines the correct PyTorch wheel index (e.g., `cu118` vs `cu124`) based on the requested PyTorch and CUDA version matrix [`.github/workflows/_build.yml:100-104`]().
*   **Build Caching**: Implements a `build.tar` mechanism using `actions/cache` to recover from the 6-hour GitHub Actions timeout, allowing large builds to resume across attempts [`.github/workflows/_build.yml:121-145`]().
*   **Resource Management**: Configures swap space and disk cleanup to accommodate the heavy memory footprint of NVCC compilations [`.github/workflows/_build.yml:63-77`]().

For details, see [Wheel Build Workflow](#6.1).

**Sources:**
- [.github/workflows/_build.yml:78-89]()
- [.github/workflows/_build.yml:121-128]()

---

### Release and Distribution (`publish.yml`)

The release pipeline is triggered by version tags (e.g., `v1.0.0`). It manages a large matrix of over 25 build combinations to ensure the library works across the modern AI ecosystem.

| Component | Supported Versions |
| :--- | :--- |
| **Python** | 3.9, 3.10, 3.11, 3.12, 3.13 |
| **PyTorch** | 2.4.0, 2.5.1, 2.6.0, 2.7.1, 2.8.0 |
| **CUDA** | 12.9.1 |
| **C++ ABI** | TRUE (nvcr compatibility), FALSE (standard PyTorch) |

The pipeline performs a decoupled distribution:
1.  **Binary Wheels**: Compiled for specific CUDA/Torch/Python versions and uploaded as GitHub Release assets [`.github/workflows/publish.yml:39-70`]().
2.  **Source Distribution (sdist)**: A CPU-only package (skipping CUDA build via `FLASH_MOBA_SKIP_CUDA_BUILD`) is published to PyPI via `twine` [`.github/workflows/publish.yml:87-97`]().

For details, see [Publish & Release Workflow](#6.2).

**Sources:**
- [.github/workflows/publish.yml:44-55]()
- [.github/workflows/publish.yml:88-91]()

---

### Component Interaction Diagram

This diagram maps the high-level workflow steps to the specific environment variables and flags defined in the build system.

```mermaid
graph LR
    subgraph "Build Environment"
        ENV["Environment Variables"]
        ENV --> |"Skip NVCC"| SKIP["FLASH_MOBA_SKIP_CUDA_BUILD"]
        ENV --> |"ABI Selection"| ABI["-D_GLIBCXX_USE_CXX11_ABI"]
    end

    subgraph "Action Logic"
        STEP1["Install CUDA Toolkit"] --> STEP2["Install PyTorch"]
        STEP2 --> STEP3["python setup.py bdist_wheel"]
    end

    subgraph "Artifacts"
        STEP3 --> W1["flash_moba-*.whl"]
        SKIP --> S1["flash_moba-*.tar.gz (sdist)"]
    end

    ABI -.-> STEP3
```

**Sources:**
- [.github/workflows/_build.yml:78-120]()
- [.github/workflows/publish.yml:51-54]()
- [.github/workflows/publish.yml:88-91]()

---

# Page: Wheel Build Workflow

# Wheel Build Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)

</details>



The FlashMoBA build system is designed to handle the complex requirements of compiling high-performance CUDA kernels against multiple versions of PyTorch and the CUDA Toolkit. The workflow is split between a manual entry point for individual builds and a reusable template that manages the compilation environment, caching, and artifact generation.

## Workflow Entry Points

The build process is initiated through GitHub Actions using two primary files:

1.  **`build.yml`**: Acts as the manual dispatch entry point. It allows developers to trigger a build for a specific combination of Python, CUDA, and PyTorch versions via the GitHub UI `[.github/workflows/build.yml:4-35]()`.
2.  **`_build.yml`**: A reusable workflow template that contains the actual implementation logic for the build process `[.github/workflows/_build.yml:1-40]()`.

### Build Matrix Parameters
The workflow accepts several inputs to define the build environment:
*   `python-version`: Target Python version (e.g., 3.9, 3.10).
*   `cuda-version`: Target CUDA Toolkit version (e.g., 12.9.0).
*   `torch-version`: Target PyTorch version (e.g., 2.4.0).
*   `cxx11_abi`: Boolean string ("TRUE"/"FALSE") to set the `_GLIBCXX_USE_CXX11_ABI` flag.

## Environment Setup and Mapping

The workflow performs sophisticated mapping to ensure that the installed PyTorch version is compatible with the requested CUDA version.

### PyTorch-to-CUDA Index Mapping
Because PyTorch wheels are hosted on specific indices based on their internal CUDA build, the workflow calculates a `TORCH_CUDA_VERSION` to determine the correct `--index-url` `[.github/workflows/_build.yml:96-104]()`.

| PyTorch Version | Min CUDA (Index) | Max CUDA (Index) |
| :--- | :--- | :--- |
| 2.4 / 2.5 | 11.8 | 12.4 |
| 2.6 | 11.8 | 12.6 |
| 2.7 | 11.8 | 12.8 |
| 2.8 | 11.8 | 12.9 |

*Sources: [.github/workflows/_build.yml:100-104]()*

### CUDA Toolkit Installation
The workflow uses `Jimver/cuda-toolkit` to install the requested version `[.github/workflows/_build.yml:80-88]()`. It specifically requests the `nvcc` sub-package and uses the `network` method to avoid caching issues seen with local installers in certain environments `[.github/workflows/_build.yml:87-88]()`.

## Build Resilience and Throttling

To handle the 6-hour timeout limit of GitHub Actions runners and the high resource consumption of CUDA compilation, the workflow implements caching and throttling.

### Build Caching via `build.tar`
The workflow uses `actions/cache` to persist the `build/` directory across attempts. If a build times out, the next attempt restores `build.tar`, unpacks it, and resumes compilation from the last successful object file `[.github/workflows/_build.yml:121-140]()`. Before unpacking, the workflow clears the current directory (except for the tarball) to ensure a clean state while preserving the cache `[.github/workflows/_build.yml:136-137]()`.

### Resource Throttling
To prevent the runner from running out of memory during heavy parallel compilation of the 48+ kernel instantiations, the workflow exports specific environment variables:
*   `MAX_JOBS`: Limits the number of parallel compilation jobs.
*   `NVCC_THREADS`: Limits threads per `nvcc` process.

## Wheel Naming Convention

FlashMoBA uses a specific naming convention for its wheels to allow users to identify the exact environment compatibility. After the standard `setup.py bdist_wheel` completes, the workflow renames the output `[.github/workflows/_build.yml:158-167]()`.

**Format:** `flash_moba-{VERSION}+cu{CUDA}torch{TORCH}cxx11abi{ABI}-cp{PY}-cp{PY}-linux_x86_64.whl`

*   `cu{VER}`: The major CUDA version (e.g., `cu12`).
*   `torch{VER}`: The major.minor PyTorch version (e.g., `torch2.4`).
*   `cxx11abi{0|1}`: `1` if `cxx11_abi` was TRUE, `0` otherwise.

## Implementation Diagram

### Build Process Data Flow
The following diagram illustrates the flow from manual trigger to the final release asset.

```mermaid
graph TD
    Trigger["workflow_dispatch (build.yml)"] --> Template["Reusable Template (_build.yml)"]
    Template --> SetupEnv["Set MATRIX_CUDA_VERSION & MATRIX_TORCH_VERSION"]
    SetupEnv --> InstallCUDA["Install CUDA Toolkit (nvcc)"]
    InstallCUDA --> MapTorch["Map PyTorch to cuXXX Index"]
    MapTorch --> RestoreCache["Restore build.tar from Cache"]
    RestoreCache --> Compile["python setup.py bdist_wheel"]
    Compile --> Rename["Rename to cu{VER}torch{VER}cxx11abi{0|1}"]
    Rename --> Upload["Upload to Release Assets"]
    
    subgraph "Compilation Throttling"
        Compile -.-> MAX_JOBS["MAX_JOBS=2"]
        Compile -.-> NVCC_THREADS["NVCC_THREADS=1"]
    end
```
*Sources: [.github/workflows/build.yml:4-47](), [.github/workflows/_build.yml:56-62](), [.github/workflows/_build.yml:121-128]()*

### System Component Association
This diagram bridges the CI/CD configuration to the build system entities.

```mermaid
graph LR
    subgraph "GitHub Actions Space"
        B["build.yml"] -- "inputs" --> RB["_build.yml"]
        RB -- "restores" --> BC["build.tar"]
    end

    subgraph "Build System Space (Code)"
        RB -- "invokes" --> SP["setup.py"]
        SP -- "configures" --> CE["torch.utils.cpp_extension"]
        CE -- "calls" --> NV["nvcc"]
    end

    subgraph "Environment Space"
        NV -- "targets" --> ARCH["SM80/SM90"]
        SP -- "reads" --> ABI["_GLIBCXX_USE_CXX11_ABI"]
    end
```
*Sources: [.github/workflows/build.yml:39-47](), [.github/workflows/_build.yml:119](), [.github/workflows/_build.yml:124-125]()*

## Release Asset Upload
If the `upload-to-release` flag is set to `true`, the workflow uses `softprops/action-gh-release` to attach the generated wheel directly to the GitHub Release specified by `release-version` `[.github/workflows/_build.yml:26-34]()`. This ensures that pre-compiled binaries are immediately available for the specified environment.

*Sources:*
*   *Entry point logic:* `[.github/workflows/build.yml:1-47]()`
*   *Build template implementation:* `[.github/workflows/_build.yml:1-170]()`
*   *CUDA/Torch versioning:* `[.github/workflows/_build.yml:56-62](), [.github/workflows/_build.yml:96-114]()`
*   *Caching strategy:* `[.github/workflows/_build.yml:121-145]()`

---

# Page: Publish & Release Workflow

# Publish & Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [Makefile](Makefile)

</details>



The **Publish & Release Workflow** is the automated pipeline responsible for generating production-ready binaries (wheels) and distributing the `flash-moba` package to GitHub Releases and PyPI. This workflow is designed to handle the complex compatibility requirements of CUDA-accelerated kernels across multiple Python and PyTorch versions.

## Workflow Overview

The pipeline is defined in `.github/workflows/publish.yml` and is triggered automatically when a new version tag (matching the pattern `v*`) is created in the repository [[.github/workflows/publish.yml:10-13]](). It consists of three primary stages:
1.  **Release Initialization**: Creates a GitHub Release object.
2.  **Matrix Wheel Building**: Compiles optimized CUDA wheels for over 25 environment combinations.
3.  **Package Distribution**: Uploads the source distribution (`sdist`) to PyPI.

### Data Flow Diagram: Release Pipeline

The following diagram illustrates the flow of artifacts and dependencies across the workflow jobs.

"Release Pipeline Data Flow"
```mermaid
graph TD
    subgraph "Trigger Space"
        TAG["git tag v*"] --> RELEASE_JOB["setup_release"]
    end

    subgraph "Code Entity Space"
        RELEASE_JOB -->|release-version| WHEEL_JOB["build_wheels (Matrix)"]
        WHEEL_JOB -->|calls| REUSABLE_BUILD[".github/workflows/_build.yml"]
        
        WHEEL_JOB -->|Upload Assets| GH_RELEASE["GitHub Release Assets"]
        
        RELEASE_JOB -->|Success| PUBLISH_JOB["publish_package"]
        PUBLISH_JOB -->|env: FLASH_MOBA_SKIP_CUDA_BUILD=TRUE| SETUP_PY["setup.py sdist"]
        SETUP_PY -->|twine upload| PYPI["PyPI (Source Dist)"]
    end

    subgraph "Build Matrix Entities"
        REUSABLE_BUILD --> CUDA_TOOLKIT["CUDA 12.9.1"]
        REUSABLE_BUILD --> PY_VERS["Python 3.9-3.13"]
        REUSABLE_BUILD --> TORCH_VERS["PyTorch 2.4-2.8"]
    end
```
**Sources:** [[.github/workflows/publish.yml:10-74]]()

---

## The Build Matrix

The `build_wheels` job employs a comprehensive strategy to ensure compatibility with various deep learning environments. It utilizes `ubuntu-22.04` to maintain `glibc` compatibility across older Linux distributions [[.github/workflows/publish.yml:45-47]]().

### Matrix Dimensions
The workflow iterates through the following axes:
*   **Python Versions**: 3.9, 3.10, 3.11, 3.12, 3.13 [[.github/workflows/publish.yml:48]]().
*   **PyTorch Versions**: 2.4.0, 2.5.1, 2.6.0, 2.7.1, 2.8.0 [[.github/workflows/publish.yml:49]]().
*   **CUDA Toolkit**: 12.9.1 [[.github/workflows/publish.yml:50]]().
*   **C++11 ABI**: `TRUE` and `FALSE` [[.github/workflows/publish.yml:55]]().

### Matrix Exclusions
To prevent build failures due to upstream incompatibilities, the matrix excludes specific combinations. For instance, PyTorch versions earlier than 2.5 do not support Python 3.13 [[.github/workflows/publish.yml:56-60]]().

### C++11 ABI Decoupling
The workflow builds two sets of wheels for every Python/PyTorch version: one with `-D_GLIBCXX_USE_CXX11_ABI=1` and one without. This is critical because standard PyTorch wheels typically do not use the C++11 ABI, whereas NVIDIA NGC (nvcr) images often do. Building both prevents "undefined symbol" errors (e.g., `_ZN3c105ErrorC2ENS_14SourceLocationESs`) when users import the library in specialized containers [[.github/workflows/publish.yml:51-54]]().

**Sources:** [[.github/workflows/publish.yml:39-60]]()

---

## Decoupled Distribution Strategy

FlashMoBA uses a decoupled approach for distribution to ensure that the PyPI package remains lightweight while the heavy CUDA binaries are available for manual or scripted installation.

### 1. CUDA Wheels (GitHub)
The heavy compilation artifacts (wheels containing the `flash_moba_cuda` C++ extension) are uploaded directly to the GitHub Release. The `build_wheels` job passes `upload-to-release: true` to the reusable build template [[.github/workflows/publish.yml:69]]().

### 2. Source Distribution (PyPI)
The `publish_package` job is responsible for PyPI deployment. It builds a "core package" as a source distribution (`sdist`) [[.github/workflows/publish.yml:87-91]]().

*   **Environment Configuration**: The job sets `FLASH_MOBA_SKIP_CUDA_BUILD: "TRUE"` [[.github/workflows/publish.yml:89]](). This ensures that the PyPI `sdist` does not attempt to compile CUDA kernels on the GitHub runner, which lacks a GPU.
*   **Dependencies**: It installs `torch` from the CPU-only index (`https://download.pytorch.org/whl/cpu`) to minimize download time and resource usage during the packaging step [[.github/workflows/publish.yml:86]]().
*   **Upload**: Distribution is performed via `twine upload` using a PyPI API token [[.github/workflows/publish.yml:92-97]]().

### Relationship between Workflow and Makefile
While the CI/CD pipeline uses GitHub Actions YAML, the repository also includes a `Makefile` for local release management, mirroring the logic used in the `publish_package` job.

"Local vs. CI Release Logic"
```mermaid
graph LR
    subgraph "Local Makefile"
        CLEAN["clean_dist"] --> CREATE["create_dist (setup.py sdist)"]
        CREATE --> UPLOAD["upload_package (twine upload)"]
    end

    subgraph "CI publish_package"
        CHECKOUT["actions/checkout"] --> DEPS["pip install twine/torch-cpu"]
        DEPS --> BUILD_SDIST["python setup.py sdist"]
        BUILD_SDIST --> TWINE_CI["twine upload dist/*"]
    end
```
**Sources:** [[.github/workflows/publish.yml:71-97]](), [[Makefile:2-10]]()

---

## Release Security and Permissions

The workflow requires specific permissions to interact with the repository's release system:
*   **Permissions**: `contents: write` is explicitly granted to the `GITHUB_TOKEN` so it can create the release and upload the `.whl` assets [[.github/workflows/publish.yml:16-17]]().
*   **Secrets**: The PyPI upload relies on `secrets.PYPI_API_TOKEN` passed to `twine` via the `TWINE_PASSWORD` environment variable [[.github/workflows/publish.yml:95]]().

**Sources:** [[.github/workflows/publish.yml:15-17]](), [[.github/workflows/publish.yml:93-95]]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [csrc/flash_moba/flash_moba_api.cpp](csrc/flash_moba/flash_moba_api.cpp)
- [csrc/flash_moba/src/flash.h](csrc/flash_moba/src/flash.h)
- [csrc/flash_moba/src/flash_moba_static_switch.h](csrc/flash_moba/src/flash_moba_static_switch.h)
- [csrc/flash_moba/src/generate_kernels.py](csrc/flash_moba/src/generate_kernels.py)
- [csrc/flash_moba/src/index_gather_scatter.h](csrc/flash_moba/src/index_gather_scatter.h)
- [csrc/flash_moba/src/kernel_traits.h](csrc/flash_moba/src/kernel_traits.h)
- [csrc/flash_topk/src/flash_topk.h](csrc/flash_topk/src/flash_topk.h)

</details>



This page provides definitions for technical terms, architectural concepts, and domain-specific abbreviations used throughout the FlashMoBA codebase.

## Core Concepts

### Mixture-of-Blocks Attention (MoBA)
MoBA is a sparse attention mechanism that reduces the quadratic complexity of standard attention by partitioning the sequence into blocks and selecting only a subset of key blocks to attend to for each query block. In this implementation, the attention pattern is determined by selecting the Top-K key blocks based on the similarity between query vectors and mean-pooled key block representatives.
*   **Implementation Entry Point**: `flash_moba_varlen_func` in [flash_moba/flash_moba_interface.py:42-76]().

### Variable-Length (Varlen) Packing
FlashMoBA operates on sequences of different lengths packed into a single continuous tensor to avoid computational waste on padding tokens.
*   **`cu_seqlens_q` / `cu_seqlens_k`**: Cumulative sequence lengths (prefix sums) used to index into the packed tensors.
*   **`total_q` / `total_k`**: The sum of all sequence lengths in a batch, representing the first dimension of the packed Q, K, and V tensors [flash_moba/flash_moba_interface.py:60-66]().

### Sparse Pattern Representation
The sparse attention pattern is stored in a Compressed Sparse Row (CSR)-like format optimized for CUDA kernels:
*   **`col_offsets`**: Starting index in the `indices` array for each query block [csrc/flash_moba/src/flash.h:132]().
*   **`col_nnz`**: Number of non-zero (selected) blocks for each query block [csrc/flash_moba/src/flash.h:134]().
*   **`indices`**: A flattened array containing the physical row indices of the selected key blocks [csrc/flash_moba/src/flash.h:133]().

## Hardware & Kernel Terms

### SM80
Refers to the NVIDIA Ampere architecture (e.g., A100). The kernels use SM80-specific instructions like `cp.async` for asynchronous data movement from global to shared memory [csrc/flash_moba/src/kernel_traits.h:20-26]().

### MMA (Matrix Multiply-Accumulate)
The core hardware unit for performing matrix operations. The codebase uses CUTLASS `MMA_Atom` to define these operations at the PTX level, such as `SM80_16x8x16_F32F16F16F32_TN` [csrc/flash_moba/src/kernel_traits.h:32-36]().

### Static Switch
A C++ macro pattern used to dispatch runtime variables (like head dimension or causal flags) to compile-time template constants to maximize performance.
*   **`BOOL_SWITCH`**: Dispatches a boolean flag [csrc/flash_moba/src/flash_moba_static_switch.h:20-29]().
*   **`HEADDIM_SWITCH`**: Dispatches between supported head dimensions (32, 64, 96, 128, 192, 256) [csrc/flash_moba/src/flash_moba_static_switch.h:92-113]().

## Data Flow & Entities

The following diagram bridges the high-level MoBA algorithm stages to the specific C++ structs and Python functions that manage the data.

### System Mapping: Pattern Discovery to Execution
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Sequences"]
        B["Pattern Discovery (Top-K)"]
        C["Sparse Execution"]
    end

    subgraph "Code Entity Space"
        direction LR
        QKV["q, k, v (Tensors)"]
        FTP["Fused_topk_params"]
        FMFP["Flash_moba_fwd_params"]
        
        subgraph "csrc/flash_topk"
            TK_API["moba_fused_topk"]
            TK_KERN["run_fused_topk_"]
        end
        
        subgraph "csrc/flash_moba"
            MOBA_API["set_params_moba_fprop"]
            MOBA_KERN["run_moba_fwd_"]
        end
    end

    A --> QKV
    QKV --> FTP
    FTP --> TK_API
    TK_API --> TK_KERN
    
    TK_KERN -- "Produces indices/offsets" --> FMFP
    QKV --> FMFP
    
    FMFP --> MOBA_API
    MOBA_API --> MOBA_KERN
```
**Sources:** [csrc/flash_topk/src/flash_topk.h:22-68](), [csrc/flash_moba/flash_moba_api.cpp:28-62](), [csrc/flash_moba/src/flash.h:50-143]()

## Key Code Structures

### Flash_moba_fwd_params
The primary structure for passing host-side configuration and device pointers to the forward attention CUDA kernels.
*   **Location**: [csrc/flash_moba/src/flash.h:50-143]()
*   **Key Fields**:
    *   `q_ptr`, `k_ptr`, `v_ptr`: Pointers to input tensors.
    *   `col_offsets_ptr`, `indices_ptr`: Pointers to the sparse pattern.
    *   `m_lg_block_dim`, `n_lg_block_dim`: Logical block sizes for the MoBA algorithm.

### IndexGatherScatter
A C++ utility class used inside the CUDA kernels to navigate the sparse block pattern. It performs binary searches on the `indices` array to find which blocks to load into shared memory.
*   **Location**: [csrc/flash_moba/src/index_gather_scatter.h:26-115]()
*   **Key Function**: `get_lg_block_indices` [csrc/flash_moba/src/index_gather_scatter.h:50-87]() performs a binary search to find the range of row indices for a specific logical block.

### Flash_moba_fwd_kernel_traits
A template struct that defines hardware-specific constants like shared memory layouts and thread counts for the attention kernels.
*   **Location**: [csrc/flash_moba/src/kernel_traits.h:64-145]()
*   **Key Fields**:
    *   `kBlockM`, `kBlockN`: Tiling dimensions for the kernel.
    *   `SmemLayoutQ`, `SmemLayoutKV`: Shared memory layouts using CuTe swizzling to avoid bank conflicts.

### Kernel Execution Logic
The diagram below illustrates how the sparse indexing logic interacts with the matrix multiplication pipeline within the CUDA kernels.

```mermaid
graph LR
    subgraph "CUDA Kernel (flash_fwd_kernel.h)"
        IGS["IndexGatherScatter"]
        MMA["TiledMMA (CUTLASS)"]
        SmemQ["SmemLayoutQ"]
        SmemKV["SmemLayoutKV"]
        
        IGS -- "1. Fetch Row Indices" --> SmemIdx["SmemLayoutMobaIdx"]
        SmemIdx -- "2. Indirect Load" --> SmemKV
        SmemQ -- "3. Compute QK^T" --> MMA
        SmemKV -- "3. Compute QK^T" --> MMA
    end
    
    Params["Flash_moba_fwd_params"] -- "Data Pointers" --> IGS
```
**Sources:** [csrc/flash_moba/src/index_gather_scatter.h:36-47](), [csrc/flash_moba/src/kernel_traits.h:100-112]()

## Technical Abbreviations

| Abbreviation | Meaning | Code Reference |
| :--- | :--- | :--- |
| **LSE** | Log-Sum-Exp (Softmax normalizer) | `softmax_lse_ptr` in [csrc/flash_moba/src/flash.h:64]() |
| **NNZ** | Non-Zero (count of sparse blocks) | `col_nnz_ptr` in [csrc/flash_moba/src/flash.h:134]() |
| **LG Block** | Logical Block (MoBA algorithmic block) | `m_lg_block_dim` in [csrc/flash_moba/src/flash.h:137]() |
| **HDIM** | Head Dimension | `kHeadDim` in [csrc/flash_moba/src/kernel_traits.h:84]() |
| **DGRAD** | Deterministic Gradient (Backward pass) | `Flash_moba_bwd_params` in [csrc/flash_moba/src/flash.h:146]() |

**Sources:** [csrc/flash_moba/src/flash.h:1-186](), [csrc/flash_moba/src/kernel_traits.h:1-145](), [csrc/flash_topk/src/flash_topk.h:1-75]()