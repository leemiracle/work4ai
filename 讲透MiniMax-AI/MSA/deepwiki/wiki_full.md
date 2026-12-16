# Page: MiniMax Sparse Attention (MSA) — Overview

# MiniMax Sparse Attention (MSA) — Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [pyproject.toml](pyproject.toml)
- [python/fmha_sm100/__init__.py](python/fmha_sm100/__init__.py)
- [python/fmha_sm100/sparse.py](python/fmha_sm100/sparse.py)
- [requirements.txt](requirements.txt)

</details>



**MiniMax Sparse Attention (MSA)** is a high-performance attention library optimized for **NVIDIA SM100** GPUs. It provides a unified Python interface to two distinct kernel stacks: a C++/CUDA JIT-compiled stack for dense and paged attention, and a CuTe-DSL stack for advanced block-sparse attention with various quantization formats.

The library is designed to support the **proxy-to-sparse pipeline**, where a "proxy" pass computes block-level importance scores to select a subset of KV blocks for a subsequent high-precision sparse attention pass.

### System Architecture: Two Stacks and a Bridge

MSA is partitioned into two primary execution paths that share a single Python package namespace.

1.  **csrc JIT Stack**: Implements dense Fused Multi-Head Attention (FMHA), paged KV cache support, and the `sparse_topk_select` indexer. These kernels are generated from Jinja2 templates and compiled at runtime using `nvcc` and `ninja`.
2.  **CuTe-DSL Stack**: Implements block-sparse attention (forward and paged decode) using the NVIDIA CuTe-DSL. This stack supports aggressive quantization, including BF16, FP8, and NVFP4/FP4.
3.  **The Bridge**: A thin adapter layer that allows the standard `fmha_sm100` API to transparently dispatch to the CuTe-DSL sparse kernels when sparse block indices are provided.

#### Code Space Mapping
The following diagram maps the high-level system components to their corresponding code entities within the repository.

**System Component to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Python API Surface"
        [fmha_sm100] --> [api.py]
        [fmha_sm100_plan] --> [api.py]
        [sparse_topk_select] --> [api.py]
    end

    subgraph "csrc JIT Stack"
        [JIT_Compiler] --> [jit.py]
        [Templates] --> [csrc/fmha_sm100_inst.jinja]
        [CUDA_Headers] --> [csrc/include/]
    end

    subgraph "CuTe-DSL Stack"
        [Sparse_Interface] --> [sparse.py]
        [Sparse_Kernels] --> [cute/interface.py]
        [Quantization] --> [cute/quantize.py]
    end

    [api.py] -- "dispatches to" --> [sparse_fmha_adapter.py]
    [sparse_fmha_adapter.py] -- "bridges to" --> [sparse.py]
    [api.py] -- "dispatches to" --> [jit.py]
```
Sources: [README.md:8-20](), [python/fmha_sm100/__init__.py:10-46](), [python/fmha_sm100/sparse.py:1-40]()

---

### Hardware and Software Requirements

MSA is specialized for the SM100 architecture and requires a specific toolchain for its JIT compilation processes.

| Requirement | Specification |
| :--- | :--- |
| **GPU** | NVIDIA SM100 (Blackwell) |
| **Python** | ≥ 3.10 |
| **CUDA Toolkit** | ≥ 12.x (with `nvcc` on PATH) |
| **OS** | Linux x86_64 |
| **Key Dependencies** | `torch`, `apache-tvm-ffi`, `jinja2`, `ninja`, `nvidia-cutlass-dsl` |

Sources: [README.md:26-39](), [pyproject.toml:10-23]()

---

### Installation and Verification

The library is installed via `pip`. Because it relies on the NVIDIA CUTLASS library for its C++ templates, the repository must be cloned recursively.

```bash
git clone --recursive https://github.com/MiniMax-AI/MSA.git
cd msa
pip install .
```

Verification is performed using a smoke test. Note that the **first run** of any MSA operation triggers JIT compilation, which may take several minutes. Subsequent runs are near-instant due to the JIT cache.

For detailed setup instructions, see **[Getting Started: Installation and Warmup](#1.1)**.

Sources: [README.md:41-66]()

---

### The Proxy-to-Sparse Pipeline

The primary workflow for MSA involves a two-stage process to reduce computational overhead in long-context scenarios.

1.  **Proxy Pass**: Execute a dense attention pass on a low-resolution "proxy" version of the Query (Q) to identify important KV blocks.
2.  **Top-K Selection**: Use `sparse_topk_select` to identify the indices of the highest-scoring blocks.
3.  **Sparse Pass**: Execute a high-precision attention pass using only the selected KV blocks via the sparse kernels.

**Proxy-to-Sparse Data Flow**
```mermaid
flowchart LR
    subgraph "Stage 1: Proxy"
        [Proxy_Q] --> [fmha_sm100]
        [Proxy_K/V] --> [fmha_sm100]
        [fmha_sm100] --> [max_score]
    end

    subgraph "Stage 2: Indexing"
        [max_score] --> [sparse_topk_select]
        [sparse_topk_select] --> [kv_block_indexes]
    end

    subgraph "Stage 3: Sparse Execution"
        [Full_Q] --> [fmha_sm100_sparse]
        [Full_K/V] --> [fmha_sm100_sparse]
        [kv_block_indexes] --> [fmha_sm100_sparse]
        [fmha_sm100_sparse] --> [Output_O]
    end
```
Sources: [README.md:71-109](), [python/fmha_sm100/sparse_fmha_adapter.py:1-50]()

For details on the implementation of these stages, see **[Architecture Overview: Two Stacks and the Bridge](#1.2)**.

---

### Navigation

This wiki is organized into the following sections:

*   **[Getting Started: Installation and Warmup](#1.1)**: Environment verification and pre-compilation strategies.
*   **[Architecture Overview: Two Stacks and the Bridge](#1.2)**: Deep dive into the relationship between the `csrc` and `cute` directories.
*   **[csrc JIT Stack: Dense FMHA and Sparse TopK](#2)**: Details on the C++ templating and JIT compilation system.
*   **[CuTe-DSL Stack: Block-Sparse Attention](#3)**: Details on the sparse kernels, CSR metadata, and quantization (FP8/NVFP4).
*   **[Testing and Validation](#4)**: Guide to the smoke, integration, and regression test suites.
*   **[Benchmarking](#5)**: How to measure TFLOPS and memory bandwidth across different attention variants.
*   **[Glossary](#6)**: Definitions of terms like SM100, TMA, and TMEM within the context of MSA.

---

# Page: Getting Started: Installation and Warmup

# Getting Started: Installation and Warmup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [python/fmha_sm100/jit.py](python/fmha_sm100/jit.py)
- [python/fmha_sm100/sparse.py](python/fmha_sm100/sparse.py)
- [requirements.txt](requirements.txt)
- [scripts/warmup_fmha_sm100.py](scripts/warmup_fmha_sm100.py)

</details>



This page provides a comprehensive guide to setting up the MiniMax Sparse Attention (MSA) library. It covers hardware and software requirements, the installation process, environment verification, and the use of the warmup script to pre-compile JIT variants.

## Purpose and Scope

MSA is a high-performance attention library specifically optimized for the **NVIDIA SM100** architecture. It consists of two primary stacks:
1.  **csrc JIT**: A C++/CUDA stack for dense FMHA and `sparse_topk_select`, utilizing Jinja2 templates for runtime kernel generation.
2.  **CuTe-DSL**: A stack for block-sparse attention and quantization (FP8/NVFP4/FP4) built on the NVIDIA CuTe DSL.

Because both stacks rely on Just-In-Time (JIT) or Ahead-Of-Time (AOT) compilation at runtime, initial execution can incur significant latency. This guide details how to mitigate this via pre-compilation.

Sources: [README.md:8-20](), [README.md:176-181]()

---

## Environment Requirements

Before installation, verify that the environment meets the following specifications:

| Component | Requirement | Verification Command |
| :--- | :--- | :--- |
| **GPU** | NVIDIA SM100 | `nvidia-smi --query-gpu=compute_cap --format=csv \| grep "10.0"` |
| **Python** | ≥ 3.10 | `python -c "import sys; print(sys.version_info[:2])"` |
| **Toolchain** | CUDA Toolkit ≥ 12.x | `nvcc --version` |
| **OS** | Linux x86_64 | `uname -m` |

The library requires `nvcc` to be available on the system `PATH` or pointed to by `CUDA_HOME` for the JIT compilation system to function.

Sources: [README.md:26-39](), [python/fmha_sm100/jit.py:163-173]()

---

## Installation

MSA requires the NVIDIA CUTLASS library as a submodule for its header-heavy JIT kernels.

### 1. Clone and Submodules
```bash
# Recursive clone is mandatory to pull python/fmha_sm100/cutlass/
git clone --recursive https://github.com/MiniMax-AI/MSA.git msa
cd msa

# If already cloned without submodules:
git submodule update --init --recursive
```

### 2. Python Package Installation
MSA can be installed normally or in editable mode for development. The installation pulls in dependencies like `apache-tvm-ffi`, `nvidia-cutlass-dsl`, and `quack-kernels`.

```bash
pip install .
# OR for development
pip install -e .
```

Sources: [README.md:41-57](), [pyproject.toml:14-23]()

---

## Installation Data Flow and Code Entities

The following diagram illustrates how the installation process maps to the codebase structure and how the two stacks are exposed.

**Figure 1: Installation Mapping to Code Entities**
```mermaid
graph TD
    subgraph "Repository Structure"
        ROOT["msa/"]
        PY["python/fmha_sm100/"]
        CSRC["csrc/ (Jinja Templates)"]
        CUTE["cute/ (CuTe-DSL)"]
        CUTLASS["cutlass/ (Submodule)"]
    end

    subgraph "Python Entity Space"
        INIT["fmha_sm100/__init__.py"]
        API["fmha_sm100/api.py"]
        SPARSE["fmha_sm100/sparse.py"]
        JIT["fmha_sm100/jit.py"]
    end

    ROOT --> PY
    PY --> CSRC
    PY --> CUTE
    PY --> CUTLASS

    INIT -- "Lazy Exports" --> API
    INIT -- "Lazy Exports" --> SPARSE
    API -- "Triggers JIT" --> JIT
    JIT -- "Reads" --> CSRC
    JIT -- "Includes" --> CUTLASS
    SPARSE -- "sys.path.insert" --> CUTE

    style ROOT stroke-dasharray: 5 5
```
Sources: [README.md:158-172](), [python/fmha_sm100/sparse.py:44-57](), [python/fmha_sm100/jit.py:44-50]()

---

## Verifying the Installation

After installation, run a smoke test to ensure the JIT compiler and GPU are communicating correctly.

### Smoke Test
```bash
python tests/smoke/test_sparse_topk_forced.py
```

**Note on First-Run Latency:**
During the first run, the `FMHAVariantManager` in `jit.py` will invoke `nvcc` to compile the `sparse_topk_select` kernel. This typically takes 30 seconds to 2 minutes. The resulting `.so` files are cached in `~/.cache/minfer/fmha_sm100/`.

Sources: [README.md:59-67](), [python/fmha_sm100/jit.py:4-10](), [python/fmha_sm100/jit.py:24-39]()

---

## Warmup: Pre-compiling Kernel Variants

To avoid runtime stalls in production environments, MSA provides a `warmup_fmha_sm100.py` script. This script uses `ninja` to parallelize the compilation of all possible kernel variants (combinations of dtypes, tile sizes, and sparse modes).

### Warmup Script Usage
```bash
# Compile all variants using all available CPU cores
python scripts/warmup_fmha_sm100.py

# Compile specific presets (e.g., m3-infer for production inference)
python scripts/warmup_fmha_sm100.py --preset m3-infer

# Clear existing cache and recompile everything (including CuTe-DSL AOT)
python scripts/warmup_fmha_sm100.py --clear --include-sparse-aot
```

### Warmup Logic Flow
The warmup script bridges the Python configuration space to the CUDA compilation toolchain.

**Figure 2: Warmup and JIT Compilation Pipeline**
```mermaid
graph LR
    subgraph "Warmup Script (scripts/warmup_fmha_sm100.py)"
        ENUM["enumerate_all_variants()"]
        PRESET["select_variants_for_preset()"]
        GEN["Generate .ninja file"]
    end

    subgraph "JIT Logic (python/fmha_sm100/jit.py)"
        DISP["_FMHA_SM100_DISPATCH"]
        FLAGS["_get_nvcc_flags()"]
        CACHE["CACHE_BASE (~/.cache/...)"]
    end

    subgraph "Build Toolchain"
        NINJA["ninja"]
        NVCC["nvcc"]
        SO["Shared Objects (.so)"]
    end

    ENUM --> DISP
    PRESET --> GEN
    GEN -- "Uses Flags" --> FLAGS
    GEN --> NINJA
    NINJA --> NVCC
    NVCC --> SO
    SO --> CACHE
```
Sources: [scripts/warmup_fmha_sm100.py:27-46](), [scripts/warmup_fmha_sm100.py:181-200](), [python/fmha_sm100/jit.py:59-88](), [python/fmha_sm100/jit.py:178-203]()

### Compilation Variants
The script iterates through the `_FMHA_SM100_DISPATCH` table to generate variants. Key parameters include:
*   **dtype_code**: BF16 or FP8_E4M3.
*   **qo_tile_size**: 128 or 256.
*   **sparse_mode**: Sparse, Full, OnlyScore, or Off.
*   **page_size**: -1 (dense) or 128 (paged).
*   **split_kv**: Boolean toggle for Split-KV reduction.
*   **pack_factor**: GQA packing factors [1, 2, 4, 6, 8, 16].

Sources: [python/fmha_sm100/jit.py:59-88](), [scripts/warmup_fmha_sm100.py:115-120]()

---

# Page: Architecture Overview: Two Stacks and the Bridge

# Architecture Overview: Two Stacks and the Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [python/fmha_sm100/__init__.py](python/fmha_sm100/__init__.py)
- [python/fmha_sm100/sparse.py](python/fmha_sm100/sparse.py)
- [python/fmha_sm100/sparse_fmha_adapter.py](python/fmha_sm100/sparse_fmha_adapter.py)

</details>



This page describes the dual-stack architecture of the MiniMax Sparse Attention (MSA) library. MSA is designed for NVIDIA SM100 GPUs and bifurcates its implementation into a **csrc JIT** stack for dense and indexing operations, and a **CuTe-DSL** stack for block-sparse operations. These two stacks are unified by a Python-level bridge that provides a seamless API for the proxy-to-sparse attention pipeline.

### Dual-Stack Design

The codebase is split into two distinct execution paths that share a single Python package `fmha_sm100` [README.md:8-10]().

1.  **csrc JIT Stack**: Implements dense FlashAttention (`fmha_sm100`), paged KV support, and the `sparse_topk_select` indexer. It uses C++/CUDA kernels generated from Jinja2 templates and compiled at runtime using `nvcc` and `ninja` [README.md:18](), [python/fmha_sm100/jit.py:1-5]().
2.  **CuTe-DSL Stack**: Implements full block-sparse attention (forward and decode), supporting BF16, FP8, NVFP4, and FP4 quantization. It utilizes the `nvidia-cutlass-dsl` for kernel definition and compilation [README.md:19](), [python/fmha_sm100/sparse.py:29-31]().

#### System Architecture and Entity Mapping
The following diagram illustrates how the logical stacks map to specific code entities and directories.

**Diagram: MSA Stack Mapping**
```mermaid
graph TD
    subgraph "Python API Surface (fmha_sm100)"
        [api.py] --> |"Dense/TopK"| [csrc_JIT_Stack]
        [api.py] --> |"Sparse Dispatch"| [sparse_fmha_adapter.py]
        [sparse.py] --> |"Lazy Load"| [CuTe_DSL_Stack]
    end

    subgraph [csrc_JIT_Stack]
        direction TB
        [jit.py] --> |"Compiles"| [csrc_directory]
        [csrc_directory] --- [fmha_sm100_plan.cu]
        [csrc_directory] --- [sparse_topk_select.cu]
    end

    subgraph [CuTe_DSL_Stack]
        direction TB
        [cute_directory] --- [interface.py]
        [cute_directory] --- [src/sm100/prepare_scheduler.py]
        [interface.py] --- [sparse_atten_func]
    end

    [sparse_fmha_adapter.py] -.-> |"Bridges to"| [interface.py]
```
Sources: [README.md:155-181](), [python/fmha_sm100/sparse.py:1-40](), [python/fmha_sm100/sparse_fmha_adapter.py:4-13]()

---

### The Bridge: `sparse_fmha_adapter.py`

The `sparse_fmha_adapter.py` module acts as the integration layer between the high-level `fmha_sm100` API and the CuTe-DSL backend [python/fmha_sm100/sparse_fmha_adapter.py:4-13]().

When a user calls `fmha_sm100` with `kv_block_indexes` (indicating a sparse prefill request), the system dispatches the call through this adapter. The adapter performs three critical roles:
1.  **Metadata Translation**: Converts standard attention parameters (lengths, heads) into the CSR (Compressed Sparse Row) and scheduling metadata required by the CuTe-DSL kernels [python/fmha_sm100/sparse_fmha_adapter.py:67-123]().
2.  **AOT Kernel Resolution**: Maps the request parameters (head dim, top-k, causal) to specific Ahead-Of-Time (AOT) compiled kernel binaries using `_compute_aot_kernel_paths` [python/fmha_sm100/sparse_fmha_adapter.py:35-64]().
3.  **Functional Dispatch**: Invokes `sparse_atten_func` from the CuTe-DSL interface [python/fmha_sm100/sparse_fmha_adapter.py:29-31]().

Sources: [python/fmha_sm100/sparse_fmha_adapter.py:4-31](), [python/fmha_sm100/sparse_fmha_adapter.py:67-123]()

---

### The Proxy-to-Sparse Pipeline Lifecycle

The primary workflow for MSA is the "Proxy-to-Sparse" pipeline. This allows for high-accuracy sparse attention by using a cheap "proxy" pass to identify important KV blocks before running the full attention kernel.

| Phase | Operation | Stack | Key Function |
| :--- | :--- | :--- | :--- |
| **1. Proxy Pass** | Compute max scores per KV block using a subset of Q. | csrc JIT | `fmha_sm100` (with `output_maxscore=True`) |
| **2. Selection** | Select top-K KV blocks based on proxy scores. | csrc JIT | `sparse_topk_select` |
| **3. Adaptation** | Build CSR indices and schedule for the sparse pass. | Bridge | `sparse_fmha_plan` |
| **4. Sparse Pass** | Execute block-sparse attention on selected blocks. | CuTe-DSL | `sparse_atten_func` |

**Diagram: Proxy-to-Sparse Data Flow**
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant CJIT as "csrc JIT (Dense/TopK)"
    participant Bridge as "sparse_fmha_adapter"
    participant Cute as "CuTe-DSL (Sparse)"

    App->>CJIT: fmha_sm100(proxy_q, output_maxscore=True)
    CJIT-->>App: max_scores
    App->>CJIT: sparse_topk_select(max_scores, topk)
    CJIT-->>App: kv_block_indexes
    App->>Bridge: sparse_fmha_plan(kv_block_num=topk)
    Bridge-->>App: sparse_plan_info
    App->>Bridge: sparse_fmha(q, k, v, kv_block_indexes, sparse_plan_info)
    Bridge->>Cute: sparse_atten_func(...)
    Cute-->>App: attention_output
```
Sources: [README.md:71-109](), [python/fmha_sm100/api.py:10-30](), [python/fmha_sm100/sparse_fmha_adapter.py:67-80]()

---

### Implementation Details

#### Lazy Loading and `sys.path` Management
The CuTe-DSL stack is not imported as a standard Python submodule to avoid overhead for users only needing dense kernels. Instead, `fmha_sm100/__init__.py` uses a PEP 562 `__getattr__` hook to lazily load the `sparse.py` shim [python/fmha_sm100/__init__.py:15-42](). 

The `sparse.py` and `sparse_fmha_adapter.py` modules dynamically inject the `cute/` directory into `sys.path` to expose its internal modules (like `interface` and `quantize`) as top-level imports [python/fmha_sm100/sparse.py:47-51](), [python/fmha_sm100/sparse_fmha_adapter.py:23-27]().

#### Data Formats and Interop
*   **csrc JIT**: Primarily operates on standard PyTorch tensors (BF16/FP8).
*   **CuTe-DSL**: Introduces specialized formats like `Nvfp4QuantizedTensor` for 4-bit KV cache [python/fmha_sm100/sparse.py:80-87]().
*   **TVM FFI**: The library provides registration for `tvm_ffi` to allow the kernels to be called from TVM-based runtimes, including custom DLPack handling to work around FP8 type-code limitations in older TVM versions [python/fmha_sm100/__init__.py:48-104]().

Sources: [python/fmha_sm100/__init__.py:15-46](), [python/fmha_sm100/sparse.py:41-57](), [python/fmha_sm100/sparse_fmha_adapter.py:23-27](), [python/fmha_sm100/__init__.py:48-104]()

---

# Page: csrc JIT Stack: Dense FMHA and Sparse TopK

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

# Page: Python API: fmha_sm100_plan, fmha_sm100, and sparse_topk_select

# Python API: fmha_sm100_plan, fmha_sm100, and sparse_topk_select

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/api.py](python/fmha_sm100/api.py)
- [python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja](python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja)
- [python/fmha_sm100/csrc/include/sparse_topk_select.cuh](python/fmha_sm100/csrc/include/sparse_topk_select.cuh)
- [python/fmha_sm100/csrc/sparse_topk_select.cu](python/fmha_sm100/csrc/sparse_topk_select.cu)

</details>



This page provides a detailed technical reference for the three primary Python entrypoints of the MiniMax Sparse Attention (MSA) library's JIT stack. These functions handle the lifecycle of an attention operation on Blackwell (SM100) architecture, from work partitioning and Split-KV planning to high-performance execution and sparse block selection.

## Overview of the API Workflow

The MSA library follows a "Plan-then-Execute" pattern to minimize runtime overhead and maximize GPU utilization. The workflow typically involves:

1.  **Planning (`fmha_sm100_plan`)**: Analyzes sequence lengths and hardware resources to determine optimal work partitioning (CTAs), Split-KV factors, and GQA packing.
2.  **Execution (`fmha_sm100`)**: Dispatches the pre-compiled JIT kernels based on the plan. It supports dense, paged, and sparse attention.
3.  **Top-K Selection (`sparse_topk_select`)**: Used in proxy-to-sparse pipelines to select the most relevant KV blocks based on score heuristics.

### System Mapping: API to Code Entities

The following diagram illustrates how the Python API calls map to the underlying C++/CUDA implementation and JIT infrastructure.

**Diagram: API-to-Code Mapping**
```mermaid
graph TD
    subgraph Python_API ["python/fmha_sm100/api.py"]
        PLAN["fmha_sm100_plan()"]
        RUN["fmha_sm100()"]
        TOPK["sparse_topk_select()"]
    end

    subgraph JIT_System ["python/fmha_sm100/jit.py"]
        GET_PLAN["get_plan_fn()"]
        GET_VAR["get_fmha_variant()"]
        GET_TOPK["get_sparse_topk_module()"]
    end

    subgraph CUDA_Layer ["csrc/"]
        PLAN_CU["fmha_sm100_plan.cu"]
        VAR_RUN["fmha_sm100_variant_run.cu.jinja"]
        TOPK_CU["sparse_topk_select.cu"]
    end

    PLAN --> GET_PLAN
    GET_PLAN --> PLAN_CU
    RUN --> GET_VAR
    GET_VAR --> VAR_RUN
    TOPK --> GET_TOPK
    GET_TOPK --> TOPK_CU
```
Sources: [python/fmha_sm100/api.py:14-23](), [python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja:15-41](), [python/fmha_sm100/csrc/sparse_topk_select.cu:17-21]()

---

## 1. fmha_sm100_plan

The `fmha_sm100_plan` function is responsible for calculating the grid dimensions and work distribution for the attention kernels. It determines how many Query (Q) and Key-Value (KV) tiles each Cooperative Thread Array (CTA) will process.

### Key Responsibilities
*   **Work Partitioning**: Calculates `packed_work_range` and `packed_work_info` to map CTAs to sequence segments [python/fmha_sm100/api.py:284-301]().
*   **Split-KV Decision**: If the number of CTAs is significantly lower than the available SMs, it increases `num_kv_splits` to parallelize across the KV dimension [python/fmha_sm100/api.py:255-263]().
*   **GQA Packing**: For Grouped-Query Attention, it calculates a `pack_factor` to process multiple Q heads per CTA when the Q sequence length is small (e.g., $\le 32$) [python/fmha_sm100/api.py:110-120]().

### Parameters and Output Shapes
| Parameter | Type | Description |
| :--- | :--- | :--- |
| `qo_lens` | `torch.Tensor` | 1D tensor of Query segment lengths. |
| `kv_lens` | `torch.Tensor` | 1D tensor of KV segment lengths. |
| `num_qo_heads` | `int` | Number of Query heads. |
| `num_kv_heads` | `int` | Number of KV heads (for GQA). |
| `is_sparse` | `bool` | Whether the plan is for a sparse kernel. |

**Output**: A dictionary containing metadata and tensors such as `packed_work_range` (CTA assignments) and `num_kv_splits` [python/fmha_sm100/api.py:313-332]().

Sources: [python/fmha_sm100/api.py:213-335](), [python/fmha_sm100/api.py:110-120]()

---

## 2. fmha_sm100

The `fmha_sm100` function is the main execution entrypoint. It validates inputs, manages workspace memory, and dispatches to the appropriate JIT-compiled kernel variant.

### Data Flow and Dispatch
The function identifies the correct kernel using a `variant_name` constructed from the input dtypes, tile sizes, and sparse modes [python/fmha_sm100/api.py:461-470]().

**Diagram: Execution Data Flow**
```mermaid
flowchart LR
    Q["Q [L, Hq, D]"] --> Dispatch["fmha_sm100 Dispatcher"]
    K["K [L, Hk, D]"] --> Dispatch
    V["V [L, Hk, D]"] --> Dispatch
    Plan["Plan Metadata"] --> Dispatch

    subgraph Variants ["JIT Variants"]
        Dense["Dense Kernel"]
        Paged["Paged Kernel"]
        Sparse["Sparse Kernel"]
    end

    Dispatch --> Dense
    Dispatch --> Paged
    Dispatch --> Sparse

    Dense --> O["O [L, Hq, D]"]
    Paged --> O
    Sparse --> O
```

### Parameter Contract
*   **Q, K, V**: Input tensors. Supports `bf16` and `fp8` (e2m1/e4m3/e5m2).
*   **is_paged**: If `True`, K and V are expected to be 4D tensors representing paged memory [python/fmha_sm100/api.py:157-165]().
*   **kv_block_indexes**: Used for sparse attention to specify which KV blocks to attend to for each Q tile [python/fmha_sm100/api.py:512-516]().

### Implementation Detail: GQA Packing
If `pack_factor > 1`, the dispatcher adjusts the strides and head counts passed to the CUDA kernel to trick the kernel into treating multiple Q heads as a single "packed" head, significantly improving efficiency for short-context GQA [python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja:130-139]().

Sources: [python/fmha_sm100/api.py:421-536](), [python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja:59-128]()

---

## 3. sparse_topk_select

This function implements a high-performance Top-K selection kernel, primarily used to build the `kv_block_indexes` for sparse attention based on scores from a "proxy" (low-resolution) pass.

### Algorithm: indexerTopK
The implementation is based on the `indexerTopK` algorithm, which uses a multi-stage histogram-based approach to find a threshold, followed by an insertion sort for the final candidates [python/fmha_sm100/csrc/include/sparse_topk_select.cuh:61-81]().

1.  **Transpose**: Transposes input scores to a row-contiguous workspace.
2.  **Histogram Pass**: Iteratively refines a threshold using 10-bit or 11-bit histograms [python/fmha_sm100/csrc/include/sparse_topk_select.cuh:95-114]().
3.  **Final Pass**: Collects up to 2048 candidates and performs an insertion sort.
4.  **Fused Sort**: A `cub::BlockRadixSort` is fused to ensure the output indices are sorted ascending-by-index, satisfying the contract for subsequent sparse kernels [python/fmha_sm100/csrc/include/sparse_topk_select.cuh:78-81]().

### API Signature
```python
def sparse_topk_select(
    max_score: torch.Tensor,       # [num_heads, max_k_tiles, total_qo_len]
    topk: int = 16,
    num_valid_pages: Optional[torch.Tensor] = None,
    force_begin_blocks: int = 0,
    force_end_blocks: int = 0
) -> torch.Tensor:                 # [total_qo_len, num_heads, topk]
```
*   **num_valid_pages**: Allows clamping indices. Indices exceeding this value are emitted as `-1` [python/fmha_sm100/csrc/sparse_topk_select.cu:9-13]().
*   **force_begin/end_blocks**: Forces the selection of the first/last $N$ blocks (e.g., for attention sinks or recent context).

Sources: [python/fmha_sm100/api.py:539-588](), [python/fmha_sm100/csrc/sparse_topk_select.cu:17-66](), [python/fmha_sm100/csrc/include/sparse_topk_select.cuh:42-90]()

---

# Page: JIT Compilation System

# JIT Compilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/csrc/fmha_sm100_inst.jinja](python/fmha_sm100/csrc/fmha_sm100_inst.jinja)
- [python/fmha_sm100/csrc/fmha_sm100_params.h](python/fmha_sm100/csrc/fmha_sm100_params.h)
- [python/fmha_sm100/csrc/fmha_sm100_reduction.cu](python/fmha_sm100/csrc/fmha_sm100_reduction.cu)
- [python/fmha_sm100/csrc/tvm_ffi_utils.h](python/fmha_sm100/csrc/tvm_ffi_utils.h)
- [python/fmha_sm100/jit.py](python/fmha_sm100/jit.py)
- [scripts/warmup_fmha_sm100.py](scripts/warmup_fmha_sm100.py)

</details>



The MSA JIT Compilation System is responsible for generating, compiling, and caching optimized CUDA kernel variants for the SM100 architecture. It leverages Jinja2 for code generation, `nvcc` for compilation, and `ninja` for parallel build management. This system ensures that only the necessary kernel specializations (based on data types, tile sizes, and sparsity modes) are built, significantly reducing binary size while maintaining peak performance.

## System Architecture

The JIT system bridges Python-level execution requests with low-level CUDA implementations. It manages three primary categories of artifacts:
1.  **FMHA Kernel Variants**: Specialized versions of the main attention kernel generated from templates.
2.  **Fixed Components**: Supporting kernels like `fmha_sm100_plan` and `sparse_topk_select` that are compiled once.
3.  **Dispatch Table**: A registry that maps runtime parameters to specific compiled shared objects.

### Data Flow: Runtime to Kernel Execution

The following diagram illustrates how a call to `fmha_sm100` triggers the JIT process and eventual kernel execution.

**JIT Dispatch and Compilation Flow**
```mermaid
graph TD
    subgraph "Python Space"
        A["fmha_sm100()"] --> B["FMHAVariantManager.get_variant()"]
        B --> C{"Cache Hit?"}
        C -- "No" --> D["Jinja2 Template Engine"]
        D --> E["nvcc / ninja"]
        E --> F[".so Library"]
        C -- "Yes" --> G["Load .so via tvm_ffi"]
    end

    subgraph "JIT Artifacts (~/.cache/minfer/)"
        F --> H["variant_x_y_z.so"]
        H --> I["Dispatch Table"]
    end

    subgraph "C++ / CUDA Space"
        G --> J["FMHACutlassSM100Params"]
        J --> K["{{func_name}} (instantiated kernel)"]
        K --> L["run_fmha_fwd<...>()"]
    end

    style F stroke-dasharray: 5 5
```
Sources: [python/fmha_sm100/jit.py:111-144](), [python/fmha_sm100/jit.py:284-332](), [python/fmha_sm100/csrc/fmha_sm100_inst.jinja:14-70]()

---

## Variant Parameters and Dispatch

Kernels are specialized based on a set of discrete parameters defined in the `_FMHA_SM100_DISPATCH` table [python/fmha_sm100/jit.py:59-88](). These parameters determine the template substitutions in `fmha_sm100_inst.jinja`.

### Key Variant Dimensions

| Parameter | Description | Supported Values (Examples) |
| :--- | :--- | :--- |
| `dtype_code` | DLPack encoded data type | `BFLOAT16`, `FLOAT8_E4M3FN` |
| `qo_tile_size` | CTA tile dimensions | `128` (128x256), `256` (256x128) |
| `sparse_mode` | Sparsity implementation | `Sparse`, `Full`, `OnlyScore`, `Off` |
| `page_size` | Paged KV cache block size | `-1` (Flat), `128` |
| `split_kv` | Whether Split-KV reduction is enabled | `true`, `false` |
| `pack_factor` | GQA head packing factor | `1, 2, 4, 6, 8, 16` |

### Impossible Combinations
The system explicitly prevents compiling invalid variants using the `_FMHA_SM100_IMPOSSIBLE` logic [python/fmha_sm100/jit.py:90-95](). For example, `qo_tile_size=256` is incompatible with `split_kv=true` or `pack_factor > 1`.

Sources: [python/fmha_sm100/jit.py:59-95](), [python/fmha_sm100/csrc/tvm_ffi_utils.h:52-60]()

---

## FMHAVariantManager Implementation

The `FMHAVariantManager` class is the central coordinator for the JIT stack.

### Variant Key Generation
A unique string key is generated for every variant by mapping runtime values to indices in the dispatch table [python/fmha_sm100/jit.py:111-144]().
*   **Function Name**: `fmha_sm100_{idx0}_{idx1}...`
*   **Path**: `~/.cache/minfer/fmha_sm100/{variant_key}/{variant_key}.so`

### Compilation and Loading
1.  **Code Generation**: Uses `jinja2` to fill `fmha_sm100_inst.jinja` with variant-specific constants like `TileShapeQK` and `ActiveMaskType` [python/fmha_sm100/csrc/fmha_sm100_inst.jinja:17-36]().
2.  **Compilation**: Invokes `nvcc` with specific SM100 flags (`-gencode=arch=compute_100a,code=sm_100a`) [python/fmha_sm100/jit.py:183-191]().
3.  **FFI Loading**: Uses `tvm_ffi.Function.load` to bring the compiled symbol into the Python address space [python/fmha_sm100/jit.py:328-330]().

**Code Entity Association**
```mermaid
classDiagram
    class FMHAVariantManager {
        +get_variant(dtype, tile, ...)
        -_compile_variant(variant_name, params)
        -_load_variant(so_path, func_name)
        -lock: threading.Lock
    }
    class JinjaTemplate {
        <<file>> fmha_sm100_inst.jinja
    }
    class CUDAInterface {
        <<struct>> FMHACutlassSM100Params
    }
    FMHAVariantManager --> JinjaTemplate : Generates .cu
    FMHAVariantManager --> CUDAInterface : Populates Struct
```
Sources: [python/fmha_sm100/jit.py:284-332](), [python/fmha_sm100/csrc/fmha_sm100_params.h:9-71]()

---

## JIT Cache and Environment

### Cache Directory
The default cache location is `~/.cache/minfer/fmha_sm100` [python/fmha_sm100/jit.py:28](). The directory structure is modified by environment variables to prevent conflicts between different build configurations:
*   `GPU_TRACE`: Appends `_gpu_trace`
*   `SM_TIMING`: Appends `_sm_timing`
*   `FMHA_GMEM_CHECK`: Appends `_gmem_check`

### TVM-FFI Integration
The system relies on `apache-tvm-ffi` for high-performance cross-language calls. `tvm_ffi_utils.h` provides macros like `TVM_FFI_DLL_EXPORT_TYPED_FUNC` to export C++ functions so they can be discovered by the Python manager [python/fmha_sm100/csrc/tvm_ffi_utils.h:1075-1080]().

Sources: [python/fmha_sm100/jit.py:24-39](), [python/fmha_sm100/csrc/tvm_ffi_utils.h:1075-1080]()

---

## Warmup Script

To avoid the "first-run" latency of JIT compilation, the `scripts/warmup_fmha_sm100.py` script provides a mechanism to pre-compile all or a subset of variants.

### Features
*   **Ninja Integration**: Generates a `build.ninja` file to compile variants in parallel using all available CPU cores [scripts/warmup_fmha_sm100.py:181-200]().
*   **Presets**:
    *   `all`: Compiles the full matrix of valid variants.
    *   `m3-infer`: Filters for M3 inference paths (paged, specific sparse modes) [scripts/warmup_fmha_sm100.py:69-70]().
    *   `aime`: A narrower subset for specific model shapes [scripts/warmup_fmha_sm100.py:72-76]().
*   **Components**: Besides FMHA variants, it also compiles `plan`, `sparse_topk`, and `reduction` libraries [scripts/warmup_fmha_sm100.py:137-152]().

### Usage
```bash
# Pre-compile the M3 inference subset with 64 parallel jobs
python3 scripts/warmup_fmha_sm100.py --preset m3-infer -j 64
```

Sources: [scripts/warmup_fmha_sm100.py:81-113](), [scripts/warmup_fmha_sm100.py:181-200]()

---

# Page: CUDA Kernel Implementation: Params, Planner, and Reduction

# CUDA Kernel Implementation: Params, Planner, and Reduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/csrc/fmha_sm100_inst.jinja](python/fmha_sm100/csrc/fmha_sm100_inst.jinja)
- [python/fmha_sm100/csrc/fmha_sm100_params.h](python/fmha_sm100/csrc/fmha_sm100_params.h)
- [python/fmha_sm100/csrc/fmha_sm100_plan.cu](python/fmha_sm100/csrc/fmha_sm100_plan.cu)
- [python/fmha_sm100/csrc/fmha_sm100_plan.h](python/fmha_sm100/csrc/fmha_sm100_plan.h)
- [python/fmha_sm100/csrc/fmha_sm100_reduction.cu](python/fmha_sm100/csrc/fmha_sm100_reduction.cu)
- [python/fmha_sm100/csrc/fmha_sm100_reduction.h](python/fmha_sm100/csrc/fmha_sm100_reduction.h)
- [python/fmha_sm100/csrc/include/fmha_options.hpp](python/fmha_sm100/csrc/include/fmha_options.hpp)
- [python/fmha_sm100/csrc/include/plan.cuh](python/fmha_sm100/csrc/include/plan.cuh)

</details>



This page details the internal C++/CUDA layer of the `csrc` JIT stack. It covers the parameter structures used for kernel dispatch, the work partitioning logic in the planner, the Jinja-templated kernel instantiation mechanism, and the Split-KV reduction logic.

## FMHACutlassSM100Params

The `FMHACutlassSM100Params` struct is the primary interface between the JIT-compiled C++ kernels and the host-side dispatch logic. It encapsulates all pointers, strides, and metadata required for both dense and sparse attention execution.

### Key Parameter Groups
*   **Tensors and Pointers**: Contains raw pointers for Q, K, V, and O, along with workspace pointers for Split-KV (`workspace_o_ptr`, `workspace_lse_ptr`) [python/fmha_sm100/csrc/fmha_sm100_params.h:10-20]().
*   **Metadata**: Includes `batch_size`, `total_qo_len`, `num_qo_heads`, and `head_dim` [python/fmha_sm100/csrc/fmha_sm100_params.h:27-40]().
*   **Work Partitioning**: Stores the results of the planner, specifically `packed_work_range_ptr` and `packed_work_info_ptr` [python/fmha_sm100/csrc/fmha_sm100_params.h:18-19]().
*   **GQA Packing**: Supports the "PackGQA" optimization through `pack_factor`, `h_r_original`, and `o_direct_ptr` for direct unpacking during the epilogue [python/fmha_sm100/csrc/fmha_sm100_params.h:57-64]().

### Data Flow: Params to Kernel
The following diagram illustrates how `FMHACutlassSM100Params` bridges the Python API and the CUDA Kernel.

**Figure 1: Parameter Marshalling and Dispatch**
```mermaid
graph TD
    subgraph "Python (fmha_sm100.py)"
        A["fmha_sm100 API Call"] --> B["TVM-FFI Dispatch"]
    end

    subgraph "C++ Wrapper (fmha_sm100_inst.jinja)"
        B --> C["Populate FMHACutlassSM100Params"]
        C --> D["run_fmha_fwd&lt;...&gt;"]
    end

    subgraph "CUDA Kernel (fmha_cutlass_sm100.cuh)"
        D --> E["Load TMA Descriptors"]
        D --> F["Initialize Tile Scheduler"]
        D --> G["Warp-Specialized Mainloop"]
    end

    C -- "Pointers & Strides" --> E
    C -- "packed_work_info" --> F
```
Sources: [python/fmha_sm100/csrc/fmha_sm100_params.h:9-71](), [python/fmha_sm100/csrc/fmha_sm100_inst.jinja:14-69]()

---

## The Planner: fmha_sm100_plan

The planner is responsible for load balancing work across SMs, especially when dealing with variable-length sequences or Split-KV requirements. It is implemented in `fmha_sm100_plan.cu` and utilizes a cost model to partition tiles.

### Packed Work Representation
To minimize memory overhead and kernel arguments, the planner packs task metadata into 64-bit integers:
*   **`packed_work_info`**: Packs `qo_tile` (32 bits), `head` (16 bits), and `batch` (16 bits) [python/fmha_sm100/csrc/include/plan.cuh:80-84]().
*   **`packed_work_range`**: Packs the `start` and `end` KV-tile indices for a specific task [python/fmha_sm100/csrc/include/plan.cuh:86-89]().

### Cost Model and Rebalancing
The planner uses constants like `kPerIterOverhead` (43) and `kSplitExtraOverhead` (150) to estimate the computational cost of each task [python/fmha_sm100/csrc/include/plan.cuh:26-29]().
1.  **Initial Assignment**: Tasks are initially mapped to SMs based on a greedy approach.
2.  **Split-KV Decision**: If a task is too large, it is split across multiple SMs (`num_kv_splits`) to increase occupancy [python/fmha_sm100/csrc/include/plan.cuh:158-175]().
3.  **Cost Reduction**: The kernel uses `block_reduce_cost` to find the minimum and maximum cost SMs for rebalancing [python/fmha_sm100/csrc/include/plan.cuh:92-119]().

**Figure 2: Work Partitioning Logic**
```mermaid
graph LR
    subgraph "fmha_sm100_plan.cu"
        A["compute_kv_iters"] --> B["Initial Greedy Assignment"]
        B --> C["find_max_cost_sm"]
        C --> D["split_task"]
        D --> E["add_task to target_sm"]
        E --> F["Pack to packed_work_info/range"]
    end
    
    subgraph "Data Entities"
        G["PlanSharedState"]
        H["sm_cost[MAX_SMS]"]
    end

    B -- "Update" --> H
    C -- "Query" --> G
```
Sources: [python/fmha_sm100/csrc/fmha_sm100_plan.cu:18-78](), [python/fmha_sm100/csrc/include/plan.cuh:26-175]()

---

## Kernel Instantiation: fmha_sm100_inst.jinja

The library uses Jinja2 templates to generate specialized C++ source files for different attention variants. This avoids runtime overhead by specializing types and constants at compile-time.

### Template Specialization Parameters
The template `fmha_sm100_inst.jinja` specializes the `run_fmha_fwd` function based on:
*   **`dtype_in`**: Input data type (e.g., `bf16`).
*   **`tile_q` / `tile_kv`**: Tile shapes for QK and PV matrices [python/fmha_sm100/csrc/fmha_sm100_inst.jinja:17-18]().
*   **`is_split_kv`**: Boolean flag to enable the Split-KV path, which redirects output to `workspace_o_ptr` instead of `o_ptr` [python/fmha_sm100/csrc/fmha_sm100_inst.jinja:21-27]().
*   **`ActiveMaskType`**: Selects between `CausalMask` and `PackedCausalMask` based on the `pack_factor` [python/fmha_sm100/csrc/fmha_sm100_inst.jinja:29]().

### TMA Direct-O Unpack
A specialized optimization in the template is `tma_direct_o_enabled`. When `pack_factor > 1` (GQA packing), the kernel can use TMA to directly unpack and write results to the final output tensor, bypassing a separate software scatter step [python/fmha_sm100/csrc/fmha_sm100_inst.jinja:62-68]().

Sources: [python/fmha_sm100/csrc/fmha_sm100_inst.jinja:4-70]()

---

## Split-KV Reduction Kernel

When attention is split across multiple KV chunks, the partial results (O and LSE) must be reduced. This is handled by the `fmha_sm100_reduction_forward` entrypoint.

### Reduction Logic
The reduction kernel performs a weighted summation of partial outputs based on their Log-Sum-Exp (LSE) values to maintain numerical stability (softmax normalization).
*   **Inputs**: `o_partial` (partial O tensors), `lse` (partial LSE values), and `num_kv_splits_per_row_tensor` [python/fmha_sm100/csrc/fmha_sm100_reduction.cu:40-52]().
*   **Direct Unpack**: If `pack_factor > 1`, the kernel routes the result to `o_direct_ptr` to handle GQA unpacking during the reduction phase [python/fmha_sm100/csrc/fmha_sm100_reduction.cu:57-59]().

### Launch Configuration
The reduction is launched via `flashinfer::launch_fmha_reduction`, which is templated on the input and output types (typically `cutlass::bfloat16_t`) [python/fmha_sm100/csrc/fmha_sm100_reduction.cu:28-37]().

Sources: [python/fmha_sm100/csrc/fmha_sm100_reduction.cu:17-84](), [python/fmha_sm100/csrc/fmha_sm100_params.h:75-82]()

---

# Page: CUTLASS Kernel Headers: Warp-Specialized Forward Pass

# CUTLASS Kernel Headers: Warp-Specialized Forward Pass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/csrc/include/fmha.hpp](python/fmha_sm100/csrc/include/fmha.hpp)
- [python/fmha_sm100/csrc/include/fmha_common.hpp](python/fmha_sm100/csrc/include/fmha_common.hpp)
- [python/fmha_sm100/csrc/include/fmha_cutlass_sm100.cuh](python/fmha_sm100/csrc/include/fmha_cutlass_sm100.cuh)
- [python/fmha_sm100/csrc/include/fmha_fusion.hpp](python/fmha_sm100/csrc/include/fmha_fusion.hpp)
- [python/fmha_sm100/csrc/include/fmha_tile_scheduler.hpp](python/fmha_sm100/csrc/include/fmha_tile_scheduler.hpp)
- [python/fmha_sm100/csrc/include/sm100_fmha_fwd_epilogue_tma_warpspecialized.hpp](python/fmha_sm100/csrc/include/sm100_fmha_fwd_epilogue_tma_warpspecialized.hpp)
- [python/fmha_sm100/csrc/include/sm100_fmha_fwd_kernel_tma_warpspecialized.hpp](python/fmha_sm100/csrc/include/sm100_fmha_fwd_kernel_tma_warpspecialized.hpp)
- [python/fmha_sm100/csrc/include/sm100_fmha_fwd_mainloop_tma_warpspecialized.hpp](python/fmha_sm100/csrc/include/sm100_fmha_fwd_mainloop_tma_warpspecialized.hpp)
- [python/fmha_sm100/csrc/include/sm100_fmha_load_tma_warpspecialized.hpp](python/fmha_sm100/csrc/include/sm100_fmha_load_tma_warpspecialized.hpp)
- [python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp](python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp)

</details>



This page provides a technical deep dive into the C++ headers implementing the warp-specialized forward pass for the MiniMax Sparse Attention (MSA) library on SM100 architecture. It covers the core mainloop, load, and epilogue collectives, as well as the specialized synchronization and memory management required for high-performance FMHA.

## Architecture Overview

The MSA forward pass is implemented using a **warp-specialized** design where different warps are assigned specific roles: Loading data from Global Memory (GMEM), performing Matrix-Multiply-Accumulate (MMA) operations, computing Softmax, and handling the Epilogue (storing results). This specialization allows for overlapping compute with memory latency and maximizing hardware utilization.

### Warp Roles and Scheduling
The kernel uses a specific mapping of warps to roles, managed by `Sm100FmhaCtxKernelWarpspecializedSchedule`.

| Warp Index | Role | Description |
| :--- | :--- | :--- |
| 0 | `Load` | Manages TMA loads for Q, K, and V tensors. |
| 1 | `MMA` | Orchestrates the UMMA instructions for QK and PV GEMMs. |
| 2 | `Epilogue` | Manages TMA stores for O and LSE. |
| 4-7 | `Softmax0` | First stage of Softmax computation. |
| 8-11 | `Softmax1` | Second stage of Softmax computation. |
| 12-15 | `Correction` | Final rescaling and normalization before epilogue. |

**Sources:** [python/fmha_sm100/csrc/include/sm100_fmha_fwd_kernel_tma_warpspecialized.hpp:52-87]()

### Data Flow and Code Entity Mapping
The following diagram illustrates the relationship between the natural language roles and the specific C++ classes/headers that implement them.

**Diagram: Role to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        L[Data Loading]
        M[Matrix Multiply]
        S[Softmax & Scaling]
        E[Result Storage]
        SC[Scheduling]
    end

    subgraph "Code Entity Space"
        L_C["Sm100FmhaLoadTmaWarpspecialized"]
        M_C["Sm100FmhaFwdMainloopTmaWarpspecialized::mma()"]
        S_C["Sm100FmhaFwdMainloopTmaWarpspecialized::softmax()"]
        E_C["Sm100FmhaFwdEpilogueTmaWarpspecialized"]
        SC_C["HostPrecomputedTileScheduler"]
    end

    L --> L_C
    M --> M_C
    S --> S_C
    E --> E_C
    SC --> SC_C

    L_C -.-> |"sm100_fmha_load_tma_warpspecialized.hpp"| L_C
    M_C -.-> |"sm100_fmha_fwd_mainloop_tma_warpspecialized.hpp"| M_C
    E_C -.-> |"sm100_fmha_fwd_epilogue_tma_warpspecialized.hpp"| E_C
    SC_C -.-> |"fmha_tile_scheduler.hpp"| SC_C
```
**Sources:** [python/fmha_sm100/csrc/include/sm100_fmha_load_tma_warpspecialized.hpp:68-103](), [python/fmha_sm100/csrc/include/sm100_fmha_fwd_mainloop_tma_warpspecialized.hpp:162-200](), [python/fmha_sm100/csrc/include/sm100_fmha_fwd_epilogue_tma_warpspecialized.hpp:87-110](), [python/fmha_sm100/csrc/include/fmha_tile_scheduler.hpp:43-60]()

---

## Pipeline Synchronization

To coordinate the asynchronous execution of warps, the kernel utilizes a set of pipelines defined in `SharedStorage`. These pipelines manage barriers and stage-locking between producers and consumers.

### Pipeline Hierarchy
The pipelines facilitate the following handshakes:
*   **PipelineQ/KV**: Synchronizes `Load` (producer) and `MMA` (consumer).
*   **PipelineS**: Synchronizes `MMA` (producer) and `Softmax` (consumer).
*   **PipelineC**: Synchronizes `Softmax` (producer) and `Correction` (consumer).
*   **PipelineO**: Synchronizes `MMA` (producer) and `Correction` (consumer) for partial results.
*   **PipelineE**: Synchronizes `Correction` (producer) and `Epilogue` (consumer).

**Sources:** [python/fmha_sm100/csrc/include/sm100_fmha_fwd_kernel_tma_warpspecialized.hpp:126-135]()

### Pipeline Implementation: PipelineAsyncWaitArrive
The library implements a specialized `PipelineAsyncWaitArrive` class for unidirectional async pipelines. It saves shared memory by avoiding bidirectional synchronization when `producer_commit` is not required.

**Key Functions:**
*   `wait()`: Producer waits for the consumer to release a stage. [python/fmha_sm100/csrc/include/sm100_fmha_fwd_mainloop_tma_warpspecialized.hpp:124-128]()
*   `arrive()`: Consumer signals that a stage is available for the producer. [python/fmha_sm100/csrc/include/sm100_fmha_fwd_mainloop_tma_warpspecialized.hpp:130-135]()

---

## Mainloop Implementation

The `Sm100FmhaFwdMainloopTmaWarpspecialized` class is the central orchestrator for the attention computation. It manages the two-stage GEMM (QK and PV) and the interleaved Softmax.

### TMA-Based Data Movement
Loading is handled by `Sm100FmhaLoadTmaWarpspecialized`, which supports both standard and paged KV caches.
*   **Paged KV**: Uses a 4-mode flat layout (page_size, D, H_kv, total_page_num). [python/fmha_sm100/csrc/include/sm100_fmha_load_tma_warpspecialized.hpp:90-101]()
*   **TMA Descriptor**: `tma_load_Q`, `tma_load_K`, and `tma_load_V` are used to perform hardware-accelerated memory copies into Shared Memory (SMEM). [python/fmha_sm100/csrc/include/sm100_fmha_load_tma_warpspecialized.hpp:141-146]()

### TMEM Allocation
The kernel uses SM100-specific TMEM (Tensor Memory) for storing intermediate accumulators. Allocation is managed via `cute::TMEM::Allocator1Sm`.
*   The base pointer is stored in `SharedStorage::tmem_base_ptr`. [python/fmha_sm100/csrc/include/sm100_fmha_fwd_kernel_tma_warpspecialized.hpp:137]()

**Diagram: Pipeline and Memory Interaction**
```mermaid
sequenceDiagram
    participant L as Load Warp
    participant M as MMA Warp
    participant S as Softmax Warp
    participant C as Correction Warp
    participant E as Epilogue Warp

    Note over L,E: Pipeline Synchronization (PipelineQ/KV/S/C/O/E)

    L->>M: PipelineQ/KV (Arrive)
    M->>M: MMA Q*K (TMEM)
    M->>S: PipelineS (Arrive)
    S->>S: Softmax (TMEM)
    S->>C: PipelineC (Arrive)
    M->>M: MMA P*V (TMEM)
    M->>C: PipelineO (Arrive)
    C->>C: Rescale & Merge
    C->>E: PipelineE (Arrive)
    E->>E: TMA Store O
```
**Sources:** [python/fmha_sm100/csrc/include/sm100_fmha_fwd_mainloop_tma_warpspecialized.hpp:47-65](), [python/fmha_sm100/csrc/include/sm100_fmha_fwd_kernel_tma_warpspecialized.hpp:126-135]()

---

## Split-KV Reduction

When the problem is split across KV tiles (`IsSplitKV = true`), the partial results from different splits must be merged. This is handled by `Sm100FmhaReductionKernel`.

### Merging Logic
The reduction kernel merges partial `bf16` O tensors using `float32` LSE (Log-Sum-Exp) statistics.
*   **LSE Formula**: $LSE = max + \log_2(\sum) / scale\_softmax\_log2$. [python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp:25]()
*   **Grid Strategy**: One thread block handles one $(head\_idx, qo\_row)$. [python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp:58-62]()
*   **Fused Unpack**: Supports writing directly to an unpacked GQA layout if `ptr_O_direct` is provided. [python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp:79-91]()

### Performance Optimizations
*   **Fast Path**: If `num_splits == 1`, the kernel performs a direct scale and copy. [python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp:100-110]()
*   **LSE-based Rescaling**: Partial results are rescaled using `exp2f` based on the difference between the current split's LSE and the running maximum LSE. [python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp:141-150]()

**Sources:** [python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp:29-56](), [python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp:132-166]()

---

## Epilogue and TMA Store

The `Sm100FmhaFwdEpilogueTmaWarpspecialized` class handles the final stage of the forward pass.

### Fused Unpack
For non-split paths with GQA, the epilogue can perform a "TMA fused unpack". This uses a specialized TMA descriptor to remap the layout during the store operation.
*   **CUtensorMap**: Uses `cuTensorMapEncodeTiled` with specific swizzle patterns. [python/fmha_sm100/csrc/include/sm100_fmha_fwd_epilogue_tma_warpspecialized.hpp:51-82]()
*   **Smem Layout**: `SmemLayoutAtomO` is selected based on the output element type and tile shape. [python/fmha_sm100/csrc/include/sm100_fmha_fwd_epilogue_tma_warpspecialized.hpp:112-118]()

### OnlyScore Mode
In `OnlyScore` mode, the epilogue skips the output tensor store. Instead, the Softmax stage writes the `max_score` directly to GMEM, and the epilogue's work is elided to save bandwidth.
*   **Gate**: Controlled by `kNeedOutput`. [python/fmha_sm100/csrc/include/sm100_fmha_fwd_epilogue_tma_warpspecialized.hpp:87-94]()

**Sources:** [python/fmha_sm100/csrc/include/sm100_fmha_fwd_epilogue_tma_warpspecialized.hpp:124-135](), [python/fmha_sm100/csrc/include/sm100_fmha_fwd_mainloop_tma_warpspecialized.hpp:174-176]()

---

# Page: Utility Headers: Vector Types, Masking, Memory, and Tracing

# Utility Headers: Vector Types, Masking, Memory, and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/csrc/gmem_bounds_check.h](python/fmha_sm100/csrc/gmem_bounds_check.h)
- [python/fmha_sm100/csrc/include/allocator.h](python/fmha_sm100/csrc/include/allocator.h)
- [python/fmha_sm100/csrc/include/cutlass_utils.cuh](python/fmha_sm100/csrc/include/cutlass_utils.cuh)
- [python/fmha_sm100/csrc/include/exception.h](python/fmha_sm100/csrc/include/exception.h)
- [python/fmha_sm100/csrc/include/gather_tensor.hpp](python/fmha_sm100/csrc/include/gather_tensor.hpp)
- [python/fmha_sm100/csrc/include/gpu_trace.h](python/fmha_sm100/csrc/include/gpu_trace.h)
- [python/fmha_sm100/csrc/include/mask.cuh](python/fmha_sm100/csrc/include/mask.cuh)
- [python/fmha_sm100/csrc/include/pow_2.hpp](python/fmha_sm100/csrc/include/pow_2.hpp)
- [python/fmha_sm100/csrc/include/utils.cuh](python/fmha_sm100/csrc/include/utils.cuh)
- [python/fmha_sm100/csrc/include/vec_dtypes.cuh](python/fmha_sm100/csrc/include/vec_dtypes.cuh)

</details>



This page provides a technical reference for the supporting C++ headers used across the MSA codebase. these utilities handle low-level concerns including vectorized data types, memory allocation for workspace buffers, causal masking logic, paged KV cache indexing, and GPU-side execution tracing.

## Vectorized Types and Data Conversion

The `vec_dtypes.cuh` header provides abstraction for vectorized memory operations and data type conversions, specifically optimized for Hopper (SM90/SM100) architectures.

### Implementation Details
- **Global Memory Access**: Provides `st_global_release`, `ld_global_acquire`, `st_global_volatile`, and `ld_global_volatile` using inline PTX to ensure specific memory consistency semantics [python/fmha_sm100/csrc/include/vec_dtypes.cuh:38-62]().
- **Type Casting**: The `vec_cast` struct provides specialized templates for converting between `float`, `half`, and `fp8` types (`__nv_fp8_e4m3`, `__nv_fp8_e5m2`). It uses vectorized instructions like `__nv_cvt_float2_to_fp8x2` when the vector size allows [python/fmha_sm100/csrc/include/vec_dtypes.cuh:111-182]().
- **Fast Dequantization**: Implements `fast_dequant_f8f16x4`, which uses `__byte_perm` to efficiently expand FP8 values to FP16 without hardware-specific dequantization units when necessary [python/fmha_sm100/csrc/include/vec_dtypes.cuh:218-225]().

### Hardware Bit-Width Metadata
The header includes utility functions to query exponent and mantissa bits for various types at compile time [python/fmha_sm100/csrc/include/vec_dtypes.cuh:184-208]().

| Type | Exponent Bits | Mantissa Bits |
| :--- | :--- | :--- |
| `__nv_fp8_e4m3` | 4 | 3 |
| `__nv_fp8_e5m2` | 5 | 2 |
| `half` | 5 | 11 |
| `nv_bfloat16` | 8 | 7 |

**Sources:** [python/fmha_sm100/csrc/include/vec_dtypes.cuh:1-225]()

---

## Masking and Paged Memory

### Masking Modes
The `mask.cuh` header defines the `MaskMode` enumeration used by kernels to determine how the attention score matrix is masked [python/fmha_sm100/csrc/include/mask.cuh:21-26]().

- `kNone`: No masking applied.
- `kCausal`: Standard autoregressive causal mask.
- `kCustom`: User-provided mask indices.
- `kMultiItemScoring`: Specialized mode for multi-item scoring tasks.

### Paged KV Gather
The `gather_tensor.hpp` header facilitates Paged KV cache support by wrapping CuTe layouts with functional indexing.

- **`IndexedGather`**: A function object that maps a logical index to a physical memory index using an external indices array [python/fmha_sm100/csrc/include/gather_tensor.hpp:49-60]().
- **`CustomStride`**: A custom stride object that applies a transformation function (like `IndexedGather`) before multiplying by the physical stride [python/fmha_sm100/csrc/include/gather_tensor.hpp:83-121]().
- **`make_gather_tensor`**: The primary factory function that composes a `ComposedLayout` from a physical pointer and a gather function, allowing CUTLASS kernels to treat paged memory as a logically contiguous tensor [python/fmha_sm100/csrc/include/gather_tensor.hpp:133-144]().

**Sources:** [python/fmha_sm100/csrc/include/mask.cuh:16-30](), [python/fmha_sm100/csrc/include/gather_tensor.hpp:31-146]()

---

## Memory Management and Bounds Checking

### Aligned Workspace Allocator
The `AlignedAllocator` is used to partition a single large "workspace" buffer into multiple typed sub-allocations for kernel parameters and intermediate buffers.

- **`aligned_alloc`**: Attempts to align the `cur_ptr` to the requested `alignment` and subtracts the requested `size` from `remaining_space`. If space is insufficient, it throws a `FLASHINFER_ERROR` [python/fmha_sm100/csrc/include/allocator.h:38-52]().
- **`aligned_alloc_offset`**: Returns the relative offset from the base pointer, which is useful for passing offsets to kernels rather than absolute pointers [python/fmha_sm100/csrc/include/allocator.h:54-56]().

### Global Memory Bounds Check
When `FMHA_GMEM_BOUNDS_CHECK` is defined (triggered via `FMHA_GMEM_CHECK=1` env var), the `gmem_bounds_check.h` header replaces standard array accesses with checked versions [python/fmha_sm100/csrc/gmem_bounds_check.h:9-25]().

- **`gmem_load_checked`**: Checks if `idx < size` before loading; prints an OOB error and returns 0 on failure [python/fmha_sm100/csrc/gmem_bounds_check.h:28-36]().
- **`gmem_range_ok`**: Specifically used for asynchronous copies (`cp.async`) and vectorized stores to verify the entire memory range is valid [python/fmha_sm100/csrc/gmem_bounds_check.h:60-69]().

### Power-of-2 Utilities
`pow_2.hpp` provides the `Pow2` struct which optimizes division and modulo operations into bit-shifts and bitwise ANDs when the divisor is known to be a power of two [python/fmha_sm100/csrc/include/pow_2.hpp:41-78]().

**Sources:** [python/fmha_sm100/csrc/include/allocator.h:16-64](), [python/fmha_sm100/csrc/gmem_bounds_check.h:1-98](), [python/fmha_sm100/csrc/include/pow_2.hpp:32-90]()

---

## Tracing and Diagnostics

### GPU Execution Tracing
The `gpu_trace.h` system provides a low-overhead mechanism for capturing warp-level execution timelines.

- **`Recorder`**: A device-side struct that writes events to a global memory buffer. It uses `st.global.cs.v4.b32` (streaming cache hint) to minimize cache pollution [python/fmha_sm100/csrc/include/gpu_trace.h:172-184]().
- **`Scope`**: A RAII-style device struct that records a `begin_clk` on construction and an `end_clk` on destruction, associated with a compile-time `ScopeId` [python/fmha_sm100/csrc/include/gpu_trace.h:233-245]().
- **`FNV-1a Hash`**: Used to generate 32-bit scope IDs from string literals at compile time [python/fmha_sm100/csrc/include/gpu_trace.h:12-16]().

### Error Handling
The `exception.h` header defines the `FLASHINFER_CHECK` and `FLASHINFER_ERROR` macros. These capture the function name, file, and line number, throwing a `flashinfer::Error` exception that can be caught by the Python JIT layer [python/fmha_sm100/csrc/include/exception.h:23-59]().

### Code Entity Relationship Diagram

The following diagram shows how tracing and error entities bridge from the high-level logic to the low-level hardware reporting.

Title: Tracing and Error Handling Infrastructure
```mermaid
graph TD
    subgraph "Host Space"
        A["FLASHINFER_CHECK"] --> B["flashinfer::Error"]
        C["GPU_TRACE_REGISTER_IMPL_"] --> D["gpu_trace::detail::scope_registry"]
    end

    subgraph "Device Space"
        E["GPU_TRACE_SCOPE(name)"] --> F["gpu_trace::Scope"]
        F --> G["gpu_trace::Recorder"]
        G --> H["g_gputraceParam.buf"]
    end

    subgraph "Hardware Intrinsics"
        G --> I["st.global.cs.v4.b32"]
        F --> J["CS2R (clock)"]
    end

    D -. "Resolves Hash to Name" .-> H
```
Sources: [python/fmha_sm100/csrc/include/gpu_trace.h:1-245](), [python/fmha_sm100/csrc/include/exception.h:1-107]()

---

## General Utilities

### CUTLASS and CUDA Helpers
- **`utils.cuh`**: Contains standard CUDA check macros like `FLASHINFER_CUDA_CHECK` and alignment validators like `FLASHINFER_CHECK_TMA_ALIGNED` (128-byte alignment) [python/fmha_sm100/csrc/include/utils.cuh:60-71]().
- **`cutlass_utils.cuh`**: Provides a mapping from standard C++ types to CUTLASS numeric types (e.g., `nv_bfloat16` to `cutlass::bfloat16_t`) [python/fmha_sm100/csrc/include/cutlass_utils.cuh:52-92]().

Title: Memory and Type Utility Mapping
```mermaid
graph LR
    subgraph "Type Mapping (cutlass_utils.cuh)"
        T1["nv_bfloat16"] -- "cutlass_dtype_t" --> T2["cutlass::bfloat16_t"]
        T3["__nv_fp8_e4m3"] -- "cutlass_dtype_t" --> T4["cutlass::float_e4m3_t"]
    end

    subgraph "Memory Utilities (allocator.h / utils.cuh)"
        M1["AlignedAllocator"] --> M2["aligned_alloc"]
        M2 --> M3["FLASHINFER_CHECK_ALIGNMENT"]
        M3 --> M4["TMA (128B) Alignment"]
    end
```
Sources: [python/fmha_sm100/csrc/include/utils.cuh:1-150](), [python/fmha_sm100/csrc/include/cutlass_utils.cuh:1-112]()

---

# Page: CuTe-DSL Stack: Block-Sparse Attention

# CuTe-DSL Stack: Block-Sparse Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/cute/README.md](python/fmha_sm100/cute/README.md)
- [python/fmha_sm100/cute/interface.py](python/fmha_sm100/cute/interface.py)
- [python/fmha_sm100/cute/src/sm100/__init__.py](python/fmha_sm100/cute/src/sm100/__init__.py)
- [python/fmha_sm100/cute/src/sm100/fwd/__init__.py](python/fmha_sm100/cute/src/sm100/fwd/__init__.py)

</details>



The **CuTe-DSL Stack** is a specialized high-performance path within the MSA library designed for block-sparse attention patterns on NVIDIA SM100 architecture. Unlike the dense JIT stack, this stack utilizes NVIDIA's CuTe library and a Domain Specific Language (DSL) approach to implement complex sparse data movement and warp-specialized scheduling. It supports a variety of numerical formats including BF16, FP8, and experimental 4-bit (NVFP4/FP4) quantization for KV caches.

The stack is optimized for both **prefill** (large query chunks) and **decode** (single query per head) scenarios, utilizing a Compressed Sparse Row (CSR) metadata model to map queries to their relevant KV blocks.

### System Architecture Overview

The following diagram illustrates the relationship between the high-level Python interface and the underlying CuTe-DSL components.

**CuTe-DSL Component Map**
```mermaid
graph TD
    subgraph "Public API Layer"
        SAF["sparse_atten_func"]
        SDP["SparseDecodePagedAttentionWrapper"]
        SNAF["sparse_atten_nvfp4_kv_func"]
    end

    subgraph "Metadata & Scheduling"
        CSR["build_k2q_csr"]
        DS["build_decode_schedule"]
        TS["Tile Schedulers (LPT/Varlen/CLC)"]
    end

    subgraph "Kernel Layer (CuTe-DSL)"
        FWD["SparseAttentionForwardSm100"]
        NVFWD["SparseAttentionForwardNvfp4KvSm100"]
        DEC["atten_fwd.py (Decode)"]
        IDX["FP4 Indexer"]
    end

    SAF --> CSR
    SAF --> FWD
    SNAF --> NVFWD
    SDP --> DS
    SDP --> DEC
    FWD --> TS
    NVFWD --> TS
```
Sources: [python/fmha_sm100/cute/interface.py:9-43](), [python/fmha_sm100/cute/README.md:14-24]()

---

### Supported Configurations and Dtypes

The CuTe-DSL stack is highly specialized for specific hardware and tensor shapes.

| Feature | Support Specification |
| :--- | :--- |
| **Head Dimension** | Fixed at `D=128` |
| **GQA Ratios** | `qhead_per_kv` in `{1, 2, 4, 8, 16}` |
| **Sparse TopK** | `topK` in `{4, 8, 16, 32}` with `blk_kv=128` |
| **Prefill Dtypes** | BF16, FP8 (E4M3), NVFP4 (4-bit) |
| **Decode Dtypes** | FP8 (E4M3) |

Sources: [python/fmha_sm100/cute/interface.py:51-54](), [python/fmha_sm100/cute/README.md:30-41]()

---

### CSR Metadata Model

The stack operates on a block-sparse basis where the sparsity is defined by mapping query blocks to KV blocks. This is represented using a CSR (Compressed Sparse Row) format:
- **`q2k_indices`**: The initial mapping (usually from a proxy pass) of query blocks to their top-K KV blocks.
- **`k2q_row_ptr` & `k2q_q_indices`**: The inverted CSR metadata that the kernels consume to efficiently iterate over queries that need to attend to specific KV tiles.

For details on building and utilizing these indices, see [CSR Metadata: Building and Using Sparse Indices](#3.5).

Sources: [python/fmha_sm100/cute/interface.py:17-21](), [python/fmha_sm100/cute/README.md:147-152]()

---

### Prefill vs. Decode Split

The stack differentiates between prefill and decode through distinct entrypoints and scheduling logic:

1.  **Prefill (Forward)**: Handled by `sparse_atten_func`. It supports variable-length sequences (`cu_seqlens_q`) and uses a tile-based scheduler to distribute work across the GPU. It can process large query spans attending to sparse KV blocks.
2.  **Decode**: Managed by the `SparseDecodePagedAttentionWrapper`. This path is optimized for the low-latency requirements of single-token generation, supporting paged FP8 KV caches and a specialized Split-KV "combine" pass to maximize throughput.

For details on the public entrypoints, see [Public Interface: sparse_atten_func and SparseDecodePagedAttentionWrapper](#3.1).

Sources: [python/fmha_sm100/cute/interface.py:10-12](), [python/fmha_sm100/cute/README.md:137-175]()

---

### Core Components (Child Pages)

#### [Public Interface: sparse_atten_func and SparseDecodePagedAttentionWrapper](#3.1)
The primary Python entrypoints. Covers the contract for `sparse_atten_func` (prefill) and the lifecycle of the `SparseDecodePagedAttentionWrapper` (plan/run).

#### [Sparse Forward Kernels: BF16, FP8, and NVFP4](#3.2)
Deep dive into the `SparseAttentionForwardSm100` classes. Details on warp specialization, TMA (Tensor Memory Accelerator) usage, and the pipeline stages for different dtypes.

#### [Paged FP8 Decode Kernel and Decode Schedule](#3.3)
Focuses on the decode-specific path, including the `build_decode_schedule` logic and the `combine` kernel used for Split-KV reduction.

#### [Tile Schedulers: Static, Persistent, and CLC](#3.4)
Explains how work is partitioned across CTAs. Covers the `SingleTileVarlenScheduler` and the hardware-accelerated Cluster Launch Control (CLC).

#### [CSR Metadata: Building and Using Sparse Indices](#3.5)
Details the `build_k2q_csr` process, which converts `q2k` mappings into the CSR format required by the SM100 kernels.

#### [FP4 Indexer: Block-Score Computation](#3.6)
Covers the `fp4_indexer_block_scores` kernel, which computes the importance scores for KV blocks using 4-bit quantization.

#### [Quantization Utilities: NVFP4 and FP8](#3.7)
Helpers for managing quantized tensors, including the `Nvfp4QuantizedTensor` dataclass and swizzling logic for scale layouts.

#### [CuTe-DSL Common Utilities](#3.8)
Low-level shared infrastructure such as `PagedKVManager`, mbarrier wrappers, and fast math intrinsics.

---

# Page: Public Interface: sparse_atten_func and SparseDecodePagedAttentionWrapper

# Public Interface: sparse_atten_func and SparseDecodePagedAttentionWrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/cute/interface.py](python/fmha_sm100/cute/interface.py)
- [python/fmha_sm100/cute/src/sm100/fwd/combine.py](python/fmha_sm100/cute/src/sm100/fwd/combine.py)
- [python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py](python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py)
- [python/fmha_sm100/sparse_fmha_adapter.py](python/fmha_sm100/sparse_fmha_adapter.py)

</details>



This page provides a technical reference for the public API of the CuTe-DSL stack in the MiniMax Sparse Attention (MSA) library. It covers the entry points for sparse prefill and decode operations, the data contracts for CSR-based block-sparse attention, and the lifecycle management for paged decode via the `SparseDecodePagedAttentionWrapper`.

## Overview of the Public API

The CuTe-DSL stack exposes three primary interfaces for high-performance block-sparse attention on NVIDIA Blackwell (SM100) GPUs:

1.  **`sparse_atten_func`**: The main entry point for variable-length CSR-based sparse prefill using BF16 or FP8 data types.
2.  **`sparse_decode_atten_func`**: A low-level interface for paged decode attention.
3.  **`SparseDecodePagedAttentionWrapper`**: A high-level class that manages the `plan` and `run` lifecycle for decode operations, including workspace management and split-KV reduction.

The bridge between the dense-focused JIT stack and this sparse-focused CuTe stack is provided by `sparse_fmha_adapter.py` [python/fmha_sm100/sparse_fmha_adapter.py:4-13]().

### Data Flow and Entity Mapping

The following diagram illustrates how the Python public interface maps to the underlying CuTe-DSL kernel components and metadata.

**Diagram: Public API to Kernel Entity Mapping**
```mermaid
graph TD
    subgraph "Python API Layer"
        SAF["sparse_atten_func"]
        SDPW["SparseDecodePagedAttentionWrapper"]
        SFA["sparse_fmha_adapter"]
    end

    subgraph "Metadata & Scheduling"
        CSR["CSR Indices: k2q_row_ptr, k2q_q_indices"]
        SCHED["SparseAttentionSchedule"]
        DSCHED["DecodeAttentionSchedule"]
    end

    subgraph "CuTe-DSL Kernels"
        K_FWD["SparseAttentionForwardSm100"]
        K_NVFP4["SparseAttentionForwardNvfp4KvSm100"]
        K_COMB["SparseAttentionForwardCombine"]
        K_DCOMB["SparseDecodeForwardCombine"]
    end

    SFA -- "wraps" --> SAF
    SAF -- "uses" --> CSR
    SAF -- "uses" --> SCHED
    SAF -- "dispatches to" --> K_FWD
    SAF -- "dispatches to" --> K_NVFP4
    
    SDPW -- "plans" --> DSCHED
    SDPW -- "runs" --> K_DCOMB
    SDPW -- "calls" --> K_FWD
```
Sources: [python/fmha_sm100/cute/interface.py:9-21](), [python/fmha_sm100/sparse_fmha_adapter.py:4-13](), [python/fmha_sm100/cute/src/sm100/fwd/combine.py:37-50](), [python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py:21-30]()

---

## Sparse Prefill: sparse_atten_func

The `sparse_atten_func` is the primary interface for block-sparse prefill. It supports variable-length sequences (`varlen`) and uses a Compressed Sparse Row (CSR) format to define which Query (Q) blocks attend to which Key-Value (KV) blocks.

### Input Tensor Contracts
The kernel expects Q, K, and V tensors in specific shapes and dtypes. Notably, it currently supports a head dimension ($D$) of 128 [python/fmha_sm100/cute/interface.py:195-198]().

| Parameter | Shape | Description |
| :--- | :--- | :--- |
| `q` | `[total_q, Hq, D]` | Query tensor (BF16/FP8). |
| `k`, `v` | `[total_kv, Hkv, D]` | Key/Value tensors (BF16/FP8/NVFP4). |
| `k2q_row_ptr` | `[Hkv, total_kv_blocks + 1]` | CSR row pointers for KV-to-Q mapping. |
| `k2q_q_indices` | `[Hkv, total_q_blocks * topK]` | CSR column indices (Q block indices). |
| `cu_seqlens_q` | `[B + 1]` | Cumulative sequence lengths for Q. |
| `cu_seqlens_k` | `[B + 1]` | Cumulative sequence lengths for K. |

### Supported Dtypes and Staging
The interface supports mixed-precision staging, specifically BF16 queries with FP8 K/V caches [python/fmha_sm100/cute/interface.py:183-191]().
*   **QK Dtype**: Matches `q.dtype`. FP8 K can be staged to BF16 for QK compute [python/fmha_sm100/cute/interface.py:102-106]().
*   **PV Dtype**: Typically matches `v.dtype`. FP8 V can be staged to BF16 for PV compute [python/fmha_sm100/cute/interface.py:107-111]().

Sources: [python/fmha_sm100/cute/interface.py:157-210](), [python/fmha_sm100/cute/interface.py:98-112]()

---

## Sparse Decode: SparseDecodePagedAttentionWrapper

For decode operations, MSA uses a "Plan-Run" pattern. The `SparseDecodePagedAttentionWrapper` manages the complexities of Split-KV scheduling and partial reduction.

### The Plan-Run Pattern
1.  **Plan Phase**: The `plan()` method calculates the necessary work partitioning, determines the number of KV splits, and allocates workspace for partial outputs (`O_partial`) and Log-Sum-Exp (`LSE_partial`) [python/fmha_sm100/cute/interface.py:40-43]().
2.  **Run Phase**: The `run()` method executes the attention kernels and follows up with a `combine` kernel to reduce the partial results across splits [python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py:21-30]().

### Decode Combine Implementation
The `SparseDecodeForwardCombine` class implements the reduction of Split-KV partials. It uses `cpasync.CopyG2SOp` to stage partials into Shared Memory (SMEM) before performing the final FA-style reduction [python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py:24-30]().

**Diagram: Decode Plan-Run Lifecycle**
```mermaid
sequenceDiagram
    participant User
    participant Wrapper as SparseDecodePagedAttentionWrapper
    participant Sched as DecodeAttentionSchedule
    participant Kernel as SparseAttentionForwardSm100
    participant Combine as SparseDecodeForwardCombine

    User->>Wrapper: plan(cu_seqlens_q, cu_seqlens_k, ...)
    Wrapper->>Sched: prepare_decode_schedule()
    Sched-->>Wrapper: work_assignment, workspace_size
    Wrapper-->>User: plan_info

    User->>Wrapper: run(q, k, v, plan_info)
    Wrapper->>Kernel: Execute Attention (Compute Partials)
    Kernel-->>Wrapper: O_partial, LSE_partial
    Wrapper->>Combine: Execute SparseDecodeForwardCombine
    Combine-->>User: final_O, final_LSE
```
Sources: [python/fmha_sm100/cute/interface.py:40-43](), [python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py:21-30](), [python/fmha_sm100/cute/src/sm100/fwd/combine.py:37-50]()

---

## The Adapter Bridge: sparse_fmha_adapter

The `sparse_fmha_adapter.py` module allows the dense `fmha_sm100` API to transparently use the CuTe-DSL sparse backend.

### Key Functions
*   **`sparse_fmha_plan`**: Converts standard sequence length and head information into the CSR-based metadata and `SparseAttentionSchedule` required by the CuTe stack [python/fmha_sm100/sparse_fmha_adapter.py:67-80]().
*   **`_compute_aot_kernel_paths`**: Internal helper that resolves JIT/AOT compiled kernel binary paths based on the requested `head_dim`, `topk`, and `dtype` [python/fmha_sm100/sparse_fmha_adapter.py:35-43]().

### Schedule Parameters
The adapter calculates `target_q_per_cta` and `scheduler_metadata_capacity` to ensure optimal load balancing across SMs [python/fmha_sm100/sparse_fmha_adapter.py:154-169]().

Sources: [python/fmha_sm100/sparse_fmha_adapter.py:35-64](), [python/fmha_sm100/sparse_fmha_adapter.py:67-170]()

---

## Implementation Details: Forward Combine

Both prefill and decode paths utilize a "Combine" kernel to merge results when work is split across multiple CTAs (Split-KV).

### SparseAttentionForwardCombine (Prefill)
*   **SMEM Layout**: Uses specialized layouts for `O_partial` to handle SM100-specific column permutations (e.g., `stg128_fake_col_to_real_col`) [python/fmha_sm100/cute/src/sm100/fwd/combine.py:30-34]().
*   **Tiled Copy**: Employs `cute.make_tiled_copy_tv` with `cpasync` for efficient Global-to-Shared memory movement [python/fmha_sm100/cute/src/sm100/fwd/combine.py:123-135]().

### SparseDecodeForwardCombine (Decode)
*   **Partial Layout**: Uses a split-major padded layout: `partial_row = o_indptr[b] + split_idx * q_stride + q_token` [python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py:24-26]().
*   **Precision**: `O_partial` and `LSE_partial` are strictly `Float32` for decode to maintain numerical stability during split reduction [python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py:50-51]().

Sources: [python/fmha_sm100/cute/src/sm100/fwd/combine.py:37-77](), [python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py:21-68]()

---

# Page: Sparse Forward Kernels: BF16, FP8, and NVFP4

# Sparse Forward Kernels: BF16, FP8, and NVFP4

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/cute/src/common/blackwell_helpers.py](python/fmha_sm100/cute/src/common/blackwell_helpers.py)
- [python/fmha_sm100/cute/src/common/copy_utils.py](python/fmha_sm100/cute/src/common/copy_utils.py)
- [python/fmha_sm100/cute/src/common/mask.py](python/fmha_sm100/cute/src/common/mask.py)
- [python/fmha_sm100/cute/src/common/mma_sm100_desc.py](python/fmha_sm100/cute/src/common/mma_sm100_desc.py)
- [python/fmha_sm100/cute/src/common/pack_gqa.py](python/fmha_sm100/cute/src/common/pack_gqa.py)
- [python/fmha_sm100/cute/src/common/pipeline.py](python/fmha_sm100/cute/src/common/pipeline.py)
- [python/fmha_sm100/cute/src/common/softmax.py](python/fmha_sm100/cute/src/common/softmax.py)
- [python/fmha_sm100/cute/src/common/tma_utils.py](python/fmha_sm100/cute/src/common/tma_utils.py)
- [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py](python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py)
- [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py](python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py)

</details>



This page describes the internal implementation of the CuTe-DSL forward attention kernels for the NVIDIA Blackwell (SM100) architecture. These kernels implement block-sparse attention with support for various data types, including BF16, FP8, and 4-bit KV cache (NVFP4).

## Overview

The CuTe-DSL stack provides high-performance forward attention kernels specifically optimized for SM100 features such as **TMA (Tensor Memory Accelerator)**, **TMEM (Transaction Memory)**, and **UMMA (Universal Matrix Multiply-Accumulate)**.

The two primary kernel classes are:
1.  `SparseAttentionForwardSm100`: Supports BF16 and FP8 (E4M3) inputs for Q, K, and V [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:56-57]().
2.  `SparseAttentionForwardNvfp4KvSm100`: Specifically handles 4-bit quantized KV cache (NVFP4) with BF16 Queries [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py:58-59]().

Both kernels utilize a warp-specialized architecture where different groups of warps (Warp Groups) are assigned specific roles: Loading (Q, K, V, and Metadata), MMA (Matrix Multiply), Softmax, and Store (Epilogue).

### Code Entity Mapping: Kernel Roles
The following diagram maps the high-level attention roles to the specific code entities and warp groups defined in the kernel.

```mermaid
graph TD
    subgraph "Warp Specialization (Total 16 Warps)"
        W_LOAD_KV["KV Load (Warps 13-14)"] -- "TMA Load" --> SMEM_KV["Shared Memory (K, V)"]
        W_LOAD_Q["Q Load / Epilogue (Warps 8-11)"] -- "TMA Load" --> SMEM_Q["Shared Memory (Q)"]
        W_MMA["MMA Issue (Warp 12)"] -- "UMMA Instruction" --> TMEM["TMEM (S, P, O)"]
        W_SOFTMAX0["Softmax WG 0 (Warps 0-3)"] -- "Online Softmax" --> TMEM
        W_SOFTMAX1["Softmax WG 1 (Warps 4-7)"] -- "Online Softmax" --> TMEM
    end

    W_LOAD_Q -- "Store O" --> GMEM_O["Global Memory (Output)"]

    Sources["Sources: python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:130-148"]
```

## Warp Specialization and TMEM Allocation

The kernels use 16 warps per CTA [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:143](). The SM100 TMEM is partitioned to store intermediate Attention scores ($S$), probabilities ($P$), and accumulated outputs ($O$).

*   **TMEM Partitioning**:
    *   $S$ tiles (0 and 1) occupy the first 256 columns [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:151]().
    *   $O$ tiles (0 and 1) occupy the next 256 columns [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:152]().
    *   $P$ (BF16/FP8) is packed into the $S$ tile space once softmax is computed [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:148-155]().

### Pipeline Synchronization
The kernels use a multi-stage pipeline managed via `mbarrier` and `cutlass.pipeline` to overlap data movement with computation:

| Pipeline | Purpose | Stages | Source |
| :--- | :--- | :--- | :--- |
| `pipeline_q` | Manages TMA loading of Q tiles | 2 | [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:116]() |
| `pipeline_kv` | Manages TMA loading of K/V tiles | 1 | [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:119]() |
| `pipeline_s` | Synchronizes $QK^T$ MMA into TMEM | 2 | [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:117]() |
| `pipeline_p` | Signals $P$ is ready in TMEM for $PV$ MMA | 2 | [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:118]() |
| `pipeline_o` | Synchronizes Epilogue (Store O) | 2 | [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:118]() |

Sources: [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:110-123]()

## Sparse Metadata and CSR Path

The kernels process block-sparse attention using CSR (Compressed Sparse Row) metadata.
- `k2q_row_ptr`: Points to the start of Q-block indices for a given KV-block.
- `k2q_q_indices`: Contains the actual indices of Q-blocks that attend to the current KV-block.

The kernel iterates over KV-blocks as the outer loop. For each KV-block, it fetches the corresponding Q-blocks defined in the CSR structure [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:8-11]().

## NVFP4 Dequantization Path

The `SparseAttentionForwardNvfp4KvSm100` kernel is specialized for 4-bit KV cache. It leverages the SM100's ability to perform MMA directly on quantized formats or dequantize on-the-fly.

Key features of the NVFP4 path:
- **Tiled Scales**: Supports E4M3 per-1x16 K/V scales in the 128x4 tiled layout [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py:12]().
- **Global Scales**: Supports FP32 per-tensor scales [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py:13]().
- **Dequantization**: Implements the NVFP4 dequantization path using `fp8_pair_dequant` logic to prepare operands for the MMA unit [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py:97]().

### Data Flow: NVFP4 Forward Attention
The following diagram illustrates the data flow for the NVFP4-specific kernel, highlighting the dequantization step.

```mermaid
graph LR
    subgraph "Global Memory"
        Q_BF16["Q (BF16)"]
        K_NVFP4["K (NVFP4)"]
        V_NVFP4["V (NVFP4)"]
        Scales["Scales (E4M3/FP32)"]
    end

    subgraph "SMEM"
        sQ["sQ (BF16)"]
        sK["sK (NVFP4)"]
        sV["sV (NVFP4)"]
    end

    Q_BF16 -- "TMA Load" --> sQ
    K_NVFP4 -- "TMA Load" --> sK
    V_NVFP4 -- "TMA Load" --> sV

    subgraph "Execution"
        Dequant["Dequantization Path"]
        MMA_QK["MMA: Q * K^T"]
        Softmax["SoftmaxSm100"]
        MMA_PV["MMA: P * V"]
    end

    sQ --> MMA_QK
    sK --> Dequant --> MMA_QK
    MMA_QK -- "TMEM S" --> Softmax
    Softmax -- "TMEM P" --> MMA_PV
    sV --> Dequant --> MMA_PV

    Sources["Sources: python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py:4-14, 150-175"]
```

## Key Components

### SoftmaxSm100
A specialized class for SM100 that implements online softmax directly in TMEM. It uses packed `fmul.f32x2` and `fma.f32x2` instructions to double the throughput of the scaling and subtract stages compared to scalar implementations [python/fmha_sm100/cute/src/common/softmax.py:8-12]().

### TMA Utilities
The kernels rely on `tma_utils.py` for raw PTX orchestration of TMA operations:
- `tma_tile_load`: Standard tile loading [python/fmha_sm100/cute/src/common/tma_utils.py:28-39]().
- `tma_gather4`: Used for GQA where multiple Q heads might be gathered into a single SMEM tile [python/fmha_sm100/cute/src/common/tma_utils.py:69-83]().
- `prefetch_tma_desc_raw`: Warmup for the TMA descriptor cache [python/fmha_sm100/cute/src/common/tma_utils.py:116-117]().

### MMA Descriptor Construction
SM100 UMMA instructions require a 32-bit descriptor that encodes matrix shapes, layouts (K-major vs MN-major), and data types. This is handled by `mma_sm100_desc.py` [python/fmha_sm100/cute/src/common/mma_sm100_desc.py:115-133]().

Sources: [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py](), [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py](), [python/fmha_sm100/cute/src/common/softmax.py](), [python/fmha_sm100/cute/src/common/tma_utils.py](), [python/fmha_sm100/cute/src/common/mma_sm100_desc.py]().

---

# Page: Paged FP8 Decode Kernel and Decode Schedule

# Paged FP8 Decode Kernel and Decode Schedule

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/cute/src/sm100/decode_schedule.py](python/fmha_sm100/cute/src/sm100/decode_schedule.py)
- [python/fmha_sm100/cute/src/sm100/fwd_decode/__init__.py](python/fmha_sm100/cute/src/sm100/fwd_decode/__init__.py)
- [python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py](python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py)
- [python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/__init__.py](python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/__init__.py)
- [python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/build_decode_schedule.cu](python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/build_decode_schedule.cu)
- [python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py](python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py)

</details>



The paged FP8 decode path in MSA is a specialized stack optimized for low-latency inference on Blackwell (SM100) GPUs. It utilizes **CuTe-DSL** to implement a warp-specialized attention kernel that operates on paged KV caches quantized to FP8. To maintain high GPU utilization during the decode phase (where query lengths are small), the system employs a GPU-resident scheduler that dynamically decides on **Split-KV** chunking and work distribution.

## System Architecture and Lifecycle

The decode process is managed by the `SparseDecodePagedAttentionWrapper` which follows a **Plan-then-Run** lifecycle. This separation allows the expensive scheduling logic and workspace allocation to be performed once (or updated only when sequence lengths change significantly), while the execution remains on the fast path.

### Lifecycle Flow
1.  **Planning (`prepare_decode_schedule`)**: A dedicated CUDA kernel analyzes the current `seqused_k` (sequence lengths) and determines if Split-KV is required to fill the GPU. It generates tile indices and work counts.
2.  **Execution (`decode_forward_paged_fp8`)**:
    *   **Main Kernel**: `SparseDecodeAttentionForwardSm100` executes the attention computation. If Split-KV is active, it writes partial results ($O$ and $LSE$) to a workspace.
    *   **Combine Kernel**: `SparseDecodeForwardCombine` performs a final reduction across the Split-KV chunks to produce the final output.

### Data Flow and Entity Mapping
The following diagram maps the high-level natural language concepts to the specific code entities implementing them.

**Decode System Mapping**
```mermaid
graph TD
    subgraph "Scheduling & Planning"
        A["Sequence Lengths (seqused_k)"] --> B["build_decode_schedule.cu"]
        B --> C["DecodeAttentionSchedule (Dataclass)"]
        C --> D["DecodeTileScheduler (Python/DSL)"]
    end

    subgraph "Kernel Execution"
        D --> E["SparseDecodeAttentionForwardSm100 (Kernel)"]
        E --> F["atten_fwd.py (run_decode_attention)"]
        F --> G["combine.py (run_decode_combine)"]
    end

    subgraph "Memory Management"
        H["Page Table"] --> E
        I["FP8 KV Cache"] --> E
        J["Partial Workspace"] -- "If Split-KV" --> G
    end

    style B stroke-width:2px
    style E stroke-width:2px
    style G stroke-width:2px
```
**Sources:** [python/fmha_sm100/cute/src/sm100/decode_schedule.py:20-41](), [python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py:47-62](), [python/fmha_sm100/cute/src/sm100/fwd_decode/__init__.py:14-42]()

---

## GPU-Resident Decode Scheduler

The `build_decode_schedule_gpu_kernel` is a specialized CUDA kernel that computes the entire execution schedule in-place on the GPU [python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/build_decode_schedule.cu:98-120](). This avoids expensive CPU-GPU synchronization during the decode loop.

### Key Scheduling Heuristics
*   **Split-KV Decision**: The scheduler calculates the total number of KV pages across the batch. If the workload is insufficient to saturate the GPU's Streaming Multiprocessors (SMs), it triggers `split_kv` and determines an optimal `kv_chunk_size_pages` [python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/build_decode_schedule.cu:43-45]().
*   **Load Balancing**: It uses a binary search and variable-KV heuristic to ensure that work tiles are distributed evenly across the grid [python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/build_decode_schedule.cu:43-44]().
*   **Work Tile Generation**: The kernel produces several index tensors used by the `DecodeTileScheduler`:
    *   `request_indices`: Maps CTAs to batch slots.
    *   `qo_tile_indices`: Maps CTAs to specific query tiles.
    *   `kv_tile_indices`: Maps CTAs to specific KV chunks.
    *   `block_valid_mask`: Handles padding for non-uniform work distributions.

**Sources:** [python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/build_decode_schedule.cu:34-57](), [python/fmha_sm100/cute/src/sm100/decode_schedule.py:55-78]()

---

## Sparse Decode Attention Kernel

The `SparseDecodeAttentionForwardSm100` class implements the main forward pass. It is designed for SM100 using **UTCMMA** (Unit-Tile Cooperative MMA) and persistent scheduling [python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py:47-50]().

### Kernel Configuration
| Parameter | Value | Description |
| :--- | :--- | :--- |
| **Tile M** | 128 | Fixed tile size for Query [python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py:111]() |
| **Tile N** | 128 | Fixed tile size for KV (matches `page_size`) [python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py:112]() |
| **Head Dim** | 128 | Currently optimized for D=128 [python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py:106]() |
| **KV Stages** | 4 | Deep pipeline to overlap TMA loads with MMA [python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py:135]() |
| **Warps** | 16 | 512 threads per CTA [python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py:168-169]() |

### Warp Specialization
The kernel partitions its 16 warps into functional groups to achieve high overlap:
*   **Warps 0-7**: Softmax Work Groups (WGs) for exponentiation and normalization [python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py:151-152]().
*   **Warps 8-11**: Correction WG for rescaling across pages and final epilogue [python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py:153-154]().
*   **Warp 12**: MMA Issue warp [python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py:155]().
*   **Warp 14**: Load warp (handles serial Q, K, and V TMA loads) [python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py:157]().

**Sources:** [python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py:128-170]()

---

## Split-KV Combine Kernel

When `split_kv` is enabled, the main attention kernel writes partial $O$ and $LSE$ values. The `SparseDecodeForwardCombine` class manages the reduction of these partials [python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py:21-22]().

### Implementation Details
*   **LDGSTS Staging**: Uses `cpasync.CopyG2SOp` to load partials into SMEM asynchronously [python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py:28-29]().
*   **Layout**: Operates on a split-major padded layout where `partial_row = o_indptr[b] + split_idx * q_stride + q_token` [python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py:24-26]().
*   **Reduction**: Performs a numerically stable FlashAttention-style reduction across the split dimension to produce the final `out` (BF16/FP16) and `lse` (FP32) [python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py:48-50]().

**Sources:** [python/fmha_sm100/cute/src/sm100/fwd_decode/combine.py:21-66]()

---

## Execution Pipeline

The execution flow within `decode_forward_paged_fp8` orchestrates the two kernels.

**Execution Flow Diagram**
```mermaid
sequenceDiagram
    participant P as Python Wrapper
    participant S as DecodeTileScheduler
    participant K1 as SparseDecodeAttentionForward (Kernel)
    participant K2 as SparseDecodeForwardCombine (Kernel)

    P->>S: Instantiate with Schedule
    P->>K1: run_decode_attention()
    Note over K1: TMA Loads Q, K, V
    Note over K1: MMA (UTCMMA)
    Note over K1: Softmax & Correction
    K1-->>P: Write O_partial / LSE_partial
    
    alt is split_kv == True
        P->>K2: run_decode_combine()
        Note over K2: Load Partials via cpasync
        Note over K2: Reduce across splits
        K2-->>P: Write final O / LSE
    else split_kv == False
        Note over K1: Write final O / LSE directly
    end
```

**Sources:** [python/fmha_sm100/cute/src/sm100/fwd_decode/__init__.py:51-92](), [python/fmha_sm100/cute/src/sm100/fwd_decode/atten_fwd.py:47-62]()

---

# Page: Tile Schedulers: Static, Persistent, and CLC

# Tile Schedulers: Static, Persistent, and CLC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/cute/src/common/block_info.py](python/fmha_sm100/cute/src/common/block_info.py)
- [python/fmha_sm100/cute/src/common/seqlen_info.py](python/fmha_sm100/cute/src/common/seqlen_info.py)
- [python/fmha_sm100/cute/src/common/tile_scheduler.py](python/fmha_sm100/cute/src/common/tile_scheduler.py)
- [python/fmha_sm100/cute/src/sm100/fwd_decode/tile_scheduler.py](python/fmha_sm100/cute/src/sm100/fwd_decode/tile_scheduler.py)
- [python/fmha_sm100/cute/src/sm100/prepare_scheduler.py](python/fmha_sm100/cute/src/sm100/prepare_scheduler.py)

</details>



Tile schedulers in the CuTe-DSL stack are responsible for mapping Cooperative Thread Arrays (CTAs) to logical work tiles. This mapping determines how attention computations (over Query, Key, and Value blocks) are distributed across the GPU's Streaming Multiprocessors (SMs). The system supports various modes, from simple static grid-stride loops to hardware-assisted Cluster Launch Control (CLC) on Blackwell (SM100) architectures.

## Scheduler Architecture and Protocol

All schedulers in the CuTe-DSL stack adhere to the `TileSchedulerProtocol`. This protocol abstracts the logic of fetching the next unit of work, allowing kernels to remain agnostic of whether they are using a static, persistent, or hardware-managed scheduling backend.

### TileSchedulerProtocol Interface
The protocol defines several key lifecycle methods:
*   `initial_work_tile_info()`: Returns the first work tile assigned to a CTA [python/fmha_sm100/cute/src/common/tile_scheduler.py:112-114]().
*   `get_current_work()`: Returns the `WorkTileInfo` for the current iteration [python/fmha_sm100/cute/src/common/tile_scheduler.py:108-110]().
*   `advance_to_next_work()`: Advances the consumer state to the next available tile [python/fmha_sm100/cute/src/common/tile_scheduler.py:116-122]().
*   `prefetch_next_work()`: (Producer-side) Issues a request for the next tile. For CLC, this triggers the hardware scheduler query [python/fmha_sm100/cute/src/common/tile_scheduler.py:124-130]().

### WorkTileInfo Coordinate System
The `WorkTileInfo` object represents a logical coordinate in the attention work space, typically consisting of:
1.  **Block**: The sequence block index (M-axis for Q, or CSR row index).
2.  **Head**: The attention head index.
3.  **Batch**: The sequence index within a batch.
4.  **Split**: The Split-KV chunk index (if applicable).

[python/fmha_sm100/cute/src/common/tile_scheduler.py:88-96]()

### Relationship between Entities
The following diagram bridges the abstract scheduling concepts to the specific code entities implementing them.

**Diagram: Scheduler Entity Mapping**
```mermaid
graph TD
    subgraph "Logic Space"
        Work["Work Unit"]
        Loop["Work Loop"]
        HW["HW Dispatcher"]
    end

    subgraph "Code Entity Space"
        WTI["WorkTileInfo (tile_scheduler.py)"]
        TSP["TileSchedulerProtocol (tile_scheduler.py)"]
        CLC["ClcDynamicPersistentTileScheduler (cutlass.utils)"]
        CS["ClcState (tile_scheduler.py)"]
    end

    Work -.-> WTI
    Loop -.-> TSP
    HW -.-> CLC
    TSP --> CS
    CS --> CLC
```
Sources: [python/fmha_sm100/cute/src/common/tile_scheduler.py:34-87](), [python/fmha_sm100/cute/src/common/tile_scheduler.py:100-138]()

---

## Static and Persistent Schedulers

### SingleTileLPTScheduler
The `SingleTileLPTScheduler` implements a "Longest Processing Time" (LPT) inspired heuristic for better load balancing. It uses a grid-stride approach where CTAs are persistent, continuing to fetch work until the total capacity is exhausted.

Key features include:
*   **L2 Swizzling**: Reorders tile indices to improve L2 cache hit rates by processing tiles that share data in temporal proximity [python/fmha_sm100/cute/src/common/tile_scheduler.py:159]().
*   **Coordinate Mapping**: Converts a linear `tile_idx` into `(m_block, head, batch, split)` using `FastDivmodDivisor` for performance [python/fmha_sm100/cute/src/common/tile_scheduler.py:184]().

### SingleTileVarlenScheduler
Designed for variable-length batches (Varlen), this scheduler uses a warp-level prefix scan to determine which batch a specific global `m_block` belongs to. It utilizes `mCuSeqlensQ` to map a global linear Q-tile index back to a specific `(batch, local_m_block)` pair [python/fmha_sm100/cute/src/common/tile_scheduler.py:141-153]().

Sources: [python/fmha_sm100/cute/src/common/tile_scheduler.py:140-190](), [python/fmha_sm100/cute/src/common/tile_scheduler.py:321-420]()

---

## CLC: Cluster Launch Control

CLC is a hardware-assisted scheduling mechanism available on SM100. It offloads the work distribution logic to a dedicated hardware unit, which is particularly effective for balancing dynamic workloads like sparse attention.

### ClcState Pipeline Lifecycle
The `ClcState` class manages the runtime state required for hardware scheduling. It coordinates between a producer (the scheduler warp) and consumers (the worker warps).

| Method | Role | Hardware Interaction |
| :--- | :--- | :--- |
| `prefetch_next_work` | Producer | Issues `advance_to_next_work` to hardware and advances producer pipeline state [python/fmha_sm100/cute/src/common/tile_scheduler.py:71-75](). |
| `consumer_wait` | Consumer | Blocks until the hardware scheduler returns the next tile metadata into shared memory [python/fmha_sm100/cute/src/common/tile_scheduler.py:77-78](). |
| `get_current_work` | Consumer | Reads the `clc_response` from the designated shared memory buffer [python/fmha_sm100/cute/src/sm100/fwd_decode/tile_scheduler.py:200-215](). |
| `consumer_release` | Consumer | Signals completion of the current tile to the pipeline [python/fmha_sm100/cute/src/common/tile_scheduler.py:80-82](). |

### DecodeTileScheduler CLC Integration
In the decode path, `DecodeTileScheduler` maps hardware-returned coordinates back to the logical task space of `(work_idx, head_kv_idx)`. 

**Diagram: CLC Data Flow**
```mermaid
sequenceDiagram
    participant HW as CLC Hardware Unit
    participant P as Scheduler Warp (Producer)
    participant C as Worker Warps (Consumer)
    participant SMEM as ClcResponseBuffer (Shared Memory)

    P->>HW: advance_to_next_work(mbarrier_addr)
    Note over P: producer_acquire
    HW-->>SMEM: Write tile metadata (m, n, l, valid)
    HW-->>SMEM: Signal mbarrier
    C->>C: consumer_wait(mbarrier)
    C->>SMEM: clc_response(response_ptr)
    Note over C: Execute Attention Tile
    C->>P: consumer_release
    P->>P: advance producer_state
```
Sources: [python/fmha_sm100/cute/src/common/tile_scheduler.py:34-87](), [python/fmha_sm100/cute/src/sm100/fwd_decode/tile_scheduler.py:173-215]()

---

## Sparse Schedule Preparation

For sparse attention, the scheduler must convert uneven CSR (Compressed Sparse Row) fanouts into a flat, load-balanced worklist. This is handled by the `SparseAttentionPrepareFlatScheduleSm100` class.

### Worklist Generation
The preparation kernel splits each CSR row into contiguous Q-index chunks based on a `target_q_per_cta` heuristic [python/fmha_sm100/cute/src/sm100/prepare_scheduler.py:59-81](). 

The resulting `SparseAttentionSchedule` contains:
1.  **scheduler_metadata**: A tensor where each entry defines `(head_kv_idx, row_linear, q_begin, q_count, batch_idx, kv_block_idx)` [python/fmha_sm100/cute/src/sm100/prepare_scheduler.py:150-156]().
2.  **work_count**: The total number of valid work items generated.

### Balancing Heuristic
The `balanced_target_q_per_cta` function calculates the optimal work unit size by considering:
*   Total SM count of the device [python/fmha_sm100/cute/src/sm100/prepare_scheduler.py:69]().
*   The `topk` and `head_kv` count to ensure enough parallelism to saturate the GPU [python/fmha_sm100/cute/src/sm100/prepare_scheduler.py:73-75]().
*   A "sink balance cap" to prevent extremely large work units from creating stragglers [python/fmha_sm100/cute/src/sm100/prepare_scheduler.py:102]().

Sources: [python/fmha_sm100/cute/src/sm100/prepare_scheduler.py:31-46](), [python/fmha_sm100/cute/src/sm100/prepare_scheduler.py:82-104](), [python/fmha_sm100/cute/src/sm100/prepare_scheduler.py:124-157]()

---

# Page: CSR Metadata: Building and Using Sparse Indices

# CSR Metadata: Building and Using Sparse Indices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/cute/sparse_index_utils.py](python/fmha_sm100/cute/sparse_index_utils.py)
- [python/fmha_sm100/cute/src/sm100/build_k2q_csr/__init__.py](python/fmha_sm100/cute/src/sm100/build_k2q_csr/__init__.py)
- [python/fmha_sm100/cute/src/sm100/build_k2q_csr/build_k2q_csr.cu](python/fmha_sm100/cute/src/sm100/build_k2q_csr/build_k2q_csr.cu)
- [python/fmha_sm100/cute/src/sm100/prepare_k2q_csr.py](python/fmha_sm100/cute/src/sm100/prepare_k2q_csr.py)

</details>



The CuTe-DSL stack in MSA utilizes a Compressed Sparse Row (CSR) format to represent the sparse attention relationship between Query (Q) tokens and Key-Value (KV) blocks. While the selection process (Top-K) naturally produces a mapping from Q to KV blocks (`q2k`), the attention kernels require a reverse index (`k2q`) to efficiently iterate over Q tokens that attend to a specific KV block.

## Sparse Index Formats

MSA handles two primary sparse index representations:

1.  **q2k_indices**: A direct mapping where each Q token lists the indices of the KV blocks it attends to. This is typically the output of the `sparse_topk_select` pass.
2.  **k2q CSR**: A reverse mapping consisting of `k2q_row_ptr` and `k2q_q_indices`. This format allows the attention kernel to find all Q tokens associated with a KV block in $O(1)$ time per block.

### Runtime Metadata Contract
The CSR metadata is defined with the following shapes and properties:
*   **`q2k_indices`**: `[head_kv, total_q, topK]` (int32). Values are batch-local KV block indices [python/fmha_sm100/cute/sparse_index_utils.py:22-22]().
*   **`k2q_row_ptr`**: `[head_kv, total_rows + 1]` (int32). `total_rows` is the sum of KV blocks across all batches [python/fmha_sm100/cute/sparse_index_utils.py:23-23]().
*   **`k2q_q_indices`**: `[head_kv, total_q * topK]` (int32). Values are batch-local Q indices [python/fmha_sm100/cute/sparse_index_utils.py:24-24]().

**Sources:** [python/fmha_sm100/cute/sparse_index_utils.py:10-25]()

---

## The k2q CSR Builder Pipeline

The conversion from `q2k` to `k2q` is performed by a high-performance CUDA pipeline implemented in `build_k2q_csr.cu`. This pipeline ensures that Q-indices within each CSR row remain sorted to preserve memory access locality during attention [python/fmha_sm100/cute/src/sm100/build_k2q_csr/build_k2q_csr.cu:4-9]().

### Pipeline Stages
The builder executes a five-stage sequence:

| Stage | Function | Description |
| :--- | :--- | :--- |
| **M** | `build_row_map` | Performs round-robin packing of KV rows across batches into a linear index [python/fmha_sm100/cute/src/sm100/build_k2q_csr/build_k2q_csr.cu:11-11](). |
| **H** | `histogram` | Each warp computes a local histogram of Q-to-KV assignments for its assigned Q-sub-range [python/fmha_sm100/cute/src/sm100/build_k2q_csr/build_k2q_csr.cu:12-12](). |
| **PR** | `row_prefix` | Computes the global `row_ptr` by scanning `row_counts` [python/fmha_sm100/cute/src/sm100/build_k2q_csr/build_k2q_csr.cu:13-13](). |
| **PT** | `tile_prefix` | Scans `tile_counts` along the (CTA, Warp) axis to determine exact scatter offsets for each unit [python/fmha_sm100/cute/src/sm100/build_k2q_csr/build_k2q_csr.cu:14-14](). |
| **S** | `scatter` | Writes Q-indices into `k2q_q_indices` using precomputed offsets, preserving Q-ascending order [python/fmha_sm100/cute/src/sm100/build_k2q_csr/build_k2q_csr.cu:15-15](). |

### System Entity Mapping: Builder Logic
The following diagram bridges the Python API to the underlying CUDA implementation.

```mermaid
graph TD
    subgraph "Python Space"
        A["SparseK2qCsrBuilderSm100"] -- "calls" --> B["run_build_k2q_csr"]
    end

    subgraph "CUDA Kernel Space (build_k2q_csr.cu)"
        B --> K1["k2q_build_row_map_kernel"]
        K1 --> K2["k2q_hist_kernel"]
        K2 --> K3["k2q_row_prefix_kernel"]
        K3 --> K4["k2q_tile_prefix_smem_kernel"]
        K4 --> K5["k2q_scatter_kernel"]
    end

    subgraph "Memory Buffers"
        K1 -- "outputs" --> RM["row_map"]
        K2 -- "outputs" --> TC["tile_counts"]
        K3 -- "outputs" --> RP["k2q_row_ptr"]
        K5 -- "outputs" --> QI["k2q_q_indices"]
    end
```
**Sources:** [python/fmha_sm100/cute/src/sm100/prepare_k2q_csr.py:29-37](), [python/fmha_sm100/cute/src/sm100/build_k2q_csr/build_k2q_csr.cu:71-181](), [python/fmha_sm100/cute/src/sm100/build_k2q_csr/__init__.py:45-81]()

---

## Python Wrappers and Utilities

The CSR builder is exposed through several layers to support both runtime execution and offline testing.

### SparseK2qCsrBuilderSm100
This class acts as the primary dispatcher for the SM100 CSR builder. It validates input shapes, ensures tensors are on CUDA, and handles the JIT loading of the `sparse_build_k2q_csr_ext` extension [python/fmha_sm100/cute/src/sm100/prepare_k2q_csr.py:29-52]().
*   **Supported Top-K**: {4, 8, 16, 32} [python/fmha_sm100/cute/src/sm100/prepare_k2q_csr.py:21-21]().
*   **Supported Block Size**: `blk_kv` must be 128 [python/fmha_sm100/cute/src/sm100/prepare_k2q_csr.py:22-22]().

### Host-side Utilities
For testing and non-performance-critical paths, `sparse_index_utils.py` provides pure PyTorch implementations of the conversion logic:
*   **`q2k_to_k2q`**: Converts `q2k_indices` to a dense `k2q_indices` tensor (shape `[B, H, Nkv, Sq]`) [python/fmha_sm100/cute/sparse_index_utils.py:34-54]().
*   **`k2q_to_q2k`**: Reverses the process, converting dense `k2q` indices back to the `q2k` format [python/fmha_sm100/cute/sparse_index_utils.py:108-134]().

**Sources:** [python/fmha_sm100/cute/src/sm100/prepare_k2q_csr.py:69-120](), [python/fmha_sm100/cute/sparse_index_utils.py:1-157]()

---

## Schedule Fusion Path

The CSR builder also supports a "fused" mode where it generates attention scheduling metadata simultaneously with the CSR indices. This is triggered by setting `return_schedule=True` in the `SparseK2qCsrBuilderSm100` call [python/fmha_sm100/cute/src/sm100/prepare_k2q_csr.py:66-67]().

### Metadata Association
When fusion is enabled, the builder populates the `SparseAttentionSchedule` object, which includes:
*   **`scheduler_metadata`**: Flat buffer containing CTA work assignments [python/fmha_sm100/cute/src/sm100/prepare_k2q_csr.py:164-166]().
*   **`qsplit_idx` / `split_counts`**: Metadata for handling Q-tokens that are split across multiple CTAs for load balancing [python/fmha_sm100/cute/src/sm100/prepare_k2q_csr.py:168-171]().

### Data Flow: Fused CSR and Schedule Generation
The following diagram illustrates the data flow when `run_build_k2q_csr_with_schedule` is invoked.

```mermaid
graph LR
    subgraph "Inputs"
        Q2K["q2k_indices"]
        SQ["cu_seqlens_q"]
        SK["cu_seqlens_k"]
    end

    subgraph "Builder Pipeline (Fused)"
        direction TB
        F1["CSR Logic"]
        F2["Schedule Heuristic"]
    end

    subgraph "Outputs"
        direction TB
        O1["k2q_row_ptr"]
        O2["k2q_q_indices"]
        O3["scheduler_metadata"]
        O4["qsplit_idx"]
    end

    Q2K & SQ & SK --> F1 & F2
    F1 --> O1 & O2
    F2 --> O3 & O4
```
**Sources:** [python/fmha_sm100/cute/src/sm100/prepare_k2q_csr.py:148-185](), [python/fmha_sm100/cute/src/sm100/build_k2q_csr/__init__.py:84-102]()

---

# Page: FP4 Indexer: Block-Score Computation

# FP4 Indexer: Block-Score Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/cute/fp4_indexer_interface.py](python/fmha_sm100/cute/fp4_indexer_interface.py)
- [python/fmha_sm100/cute/src/sm100/fp4_indexer.py](python/fmha_sm100/cute/src/sm100/fp4_indexer.py)

</details>



The FP4 Indexer is a high-performance SM100 (Blackwell) kernel designed to compute block-level attention scores (often referred to as "proxy scores") using 4-bit floating-point (FP4) quantized Query (Q) and Key (K) tensors. This component is critical for the "proxy-to-sparse" pipeline, where a low-precision pass identifies the most relevant blocks before a high-precision (BF16/FP8) sparse attention kernel is executed.

## Purpose and Scope

The indexer operates on paged KV caches and supports two primary FP4 formats: **MXFP4** (OCP Microscaling) and **NVFP4** (NVIDIA native). Its primary output is a `block_scores` tensor of shape `[total_q, num_kv_heads, max_blocks_per_q]`, which is subsequently used by `sparse_topk_select` to build CSR metadata.

Key features include:
*   **Warp-Specialized MMA**: Leverages SM100-specific hardware instructions for FP4 block-scaled matrix multiplication.
*   **Scale Layout Management**: Handles conversion between "public" logical scale layouts and "preordered" layouts optimized for the `tcgen05` hardware.
*   **Dual Path**: Provides a high-throughput "Prefill" path (staged MMA) and a low-latency "Decode" path (packed Q).
*   **Causal Masking**: Supports both non-causal and causal masking with specialized compact scheduling to skip empty tiles.

## Supported FP4 Formats

The indexer handles format-specific requirements such as scale factor vector sizes and dtypes through `Fp4FormatSpec` [python/fmha_sm100/cute/src/sm100/fp4_indexer.py:40-47]().

| Format | Scale Vector Size | Scale Groups | Torch Scale Dtype | Description |
| :--- | :--- | :--- | :--- | :--- |
| **MXFP4** | 32 | 4 | `float8_e8m0fnu` | OCP Microscaling format |
| **NVFP4** | 16 | 8 | `float8_e4m3fn` | NVIDIA Blackwell native FP4 |

Sources: [python/fmha_sm100/cute/src/sm100/fp4_indexer.py:49-64]()

## System Architecture and Code Entities

The following diagram illustrates the relationship between the public Python interface and the underlying CuTe-DSL kernel classes.

### Interface to Kernel Mapping
```mermaid
graph TD
    A["fp4_indexer_block_scores (Public API)"] -- "Calls" --> B["Fp4IndexerStagedMmaSm100"]
    A -- "Calls (if Decode)" --> C["Fp4IndexerDecodePackedQSm100"]
    A -- "Reorders Scales" --> D["Fp4IndexerScaleReorderSm100"]

    subgraph "fp4_indexer.py (Kernel Classes)"
        B
        C
        D
        E["Fp4IndexerDecodeQPackSm100"]
    end

    subgraph "fp4_indexer_interface.py (Wrappers)"
        A
    end
```
Sources: [python/fmha_sm100/cute/fp4_indexer_interface.py:220-255](), [python/fmha_sm100/cute/src/sm100/fp4_indexer.py:201-218]()

## Data Flow: Block-Score Computation

The computation involves loading FP4 data and their corresponding scales into TMEM, performing MMA, and storing the resulting scores.

```mermaid
sequenceDiagram
    participant P as fp4_indexer_block_scores
    participant R as Fp4IndexerScaleReorderSm100
    participant K as Fp4IndexerStagedMmaSm100
    participant T as TMEM / MMA Hardware

    P->>R: Reorder scales (if scale_layout == 'public')
    R-->>P: Preordered Q/K Scales
    P->>K: Launch Indexer Kernel
    K->>T: TMA Load Q (FP4) + Q Scales
    K->>T: TMA Load K (FP4) + K Scales
    T->>T: tcgen05 MMA (Block-Scaled)
    T-->>K: Accumulate in TMEM
    K->>P: Store Block Scores (FP32)
```
Sources: [python/fmha_sm100/cute/fp4_indexer_interface.py:321-360](), [python/fmha_sm100/cute/src/sm100/fp4_indexer.py:108-141]()

## Scale Layouts

The indexer supports two scale layouts:
1.  **Public**: Logical tensors. Q scales: `[total_q, Hq, G]`. K scales: `[page_count, Hk, 128, G]`.
2.  **Preordered MMA**: Tensors swizzled for optimal TMA loading into the `tcgen05` MMA engine.

The `Fp4IndexerScaleReorderSm100` class [python/fmha_sm100/cute/src/sm100/fp4_indexer.py:83-91]() is responsible for converting public layouts to the 1CTA blockscaled MMA layout. It uses `cute.make_ordered_layout` with specific permutation orders (e.g., `(2, 1, 4, 0, 3, 5)`) to match hardware requirements [python/fmha_sm100/cute/src/sm100/fp4_indexer.py:128-135]().

## Input/Output Tensor Contracts

The `fp4_indexer_block_scores` entrypoint [python/fmha_sm100/cute/fp4_indexer_interface.py:220]() enforces strict tensor contracts:

*   **Q (FP4)**: Shape `[total_q, Hq, 64]`. The last dimension represents 128 elements packed into 64 bytes [python/fmha_sm100/cute/fp4_indexer_interface.py:131-134]().
*   **K (FP4)**: Shape `[total_pages, Hk, 128, 64]`. Paged KV cache format [python/fmha_sm100/cute/fp4_indexer_interface.py:141-147]().
*   **Block Scores (FP32)**: Shape `[total_q, Hk, max_blocks_per_q]`. These are the un-normalized dot products [python/fmha_sm100/cute/fp4_indexer_interface.py:314-319]().
*   **Metadata**: `q_seqlens`, `k_seqlens`, and `tile_indices` (for causal compact scheduling) [python/fmha_sm100/cute/fp4_indexer_interface.py:230-240]().

## Implementation Details

### Staged MMA Kernel
The `Fp4IndexerStagedMmaSm100` class implements the prefill path. It uses a warp-specialized architecture where different warps are assigned roles (Load vs. MMA). It utilizes `cutlass.pipeline` for software pipelining of TMA transfers and MMA instructions [python/fmha_sm100/cute/src/sm100/fp4_indexer.py:201-218]().

### Decode Short-Path
For inference scenarios where $Q_{len}=1$, the indexer uses a specialized "Decode" path:
1.  **Q Packing**: `Fp4IndexerDecodeQPackSm100` packs multiple Q heads into a single TMA-compatible tile to increase hardware utilization [python/fmha_sm100/cute/src/sm100/fp4_indexer.py:34-35]().
2.  **Packed Execution**: `Fp4IndexerDecodePackedQSm100` processes these packed tiles, significantly reducing the overhead of small $Q$ shapes.

### Causal Compact Scheduling
To handle causal masking efficiently, the indexer supports a "compact" mode. Instead of iterating over all $K$ tiles and masking out the future, it pre-calculates the number of visible tiles using `_causal_compact_task_count` [python/fmha_sm100/cute/fp4_indexer_interface.py:72-86](). The kernel then only launches threads for tiles that contain valid (non-masked) data.

Sources:
* `python/fmha_sm100/cute/src/sm100/fp4_indexer.py`
* `python/fmha_sm100/cute/fp4_indexer_interface.py`

---

# Page: Quantization Utilities: NVFP4 and FP8

# Quantization Utilities: NVFP4 and FP8

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/__init__.py](python/fmha_sm100/__init__.py)
- [python/fmha_sm100/cute/quantize.py](python/fmha_sm100/cute/quantize.py)

</details>



The `MSA` library provides specialized utilities for KV cache compression, focusing on the **NVFP4** (4-bit floating point) and **FP8** (8-bit floating point) formats supported by Blackwell (SM100) architecture. These utilities facilitate the conversion of standard BF16/FP16 tensors into packed formats and tiled scale layouts required by the high-performance CuTe-DSL kernels.

## NVFP4 Quantization Infrastructure

NVFP4 quantization in MSA is designed to interface with NVIDIA's **Transformer Engine (TE)** while providing custom swizzling logic to match the 128x4 tiled scale layout required by cuBLAS, cuDNN, and the MSA attention kernels.

### Nvfp4QuantizedTensor Dataclass
The `Nvfp4QuantizedTensor` is the primary container for packed 4-bit KV cache data and its associated dequantization metadata [python/fmha_sm100/cute/quantize.py:28-52]().

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `data` | `torch.Tensor` | Packed E2M1 FP4 data. Each byte stores two 4-bit values [python/fmha_sm100/cute/quantize.py:33-36](). |
| `scale_128x4` | `torch.Tensor` | E4M3 block scales swizzled into the 128x4 tiled rowwise storage [python/fmha_sm100/cute/quantize.py:37-38](). |
| `global_scale` | `torch.Tensor` | FP32 per-tensor global dequantization scale [python/fmha_sm100/cute/quantize.py:39-40](). |
| `logical_scale_shape` | `tuple[int, int]` | The 2D shape of scales before swizzling [python/fmha_sm100/cute/quantize.py:41-42](). |
| `original_shape` | `tuple[int, ...]` | Shape of the tensor before quantization [python/fmha_sm100/cute/quantize.py:43-44](). |

### Quantization Flow: BF16 to NVFP4
The `quantize_bf16_to_nvfp4_128x4` function orchestrates the conversion process [python/fmha_sm100/cute/quantize.py:174-194](). It requires the input tensor's last dimension and flattened row dimension to be divisible by the `NVFP4_BLOCK_SIZE` (16) [python/fmha_sm100/cute/quantize.py:202-215]().

**Quantization Pipeline:**
1.  **TE Quantization**: Invokes `transformer_engine.pytorch.tensor.NVFP4Quantizer` to generate raw E2M1 data and logical rowwise scales [python/fmha_sm100/cute/quantize.py:216-219]().
2.  **Global Scale Calculation**: Computes a global FP32 scale from the absolute maximum (`amax`) using the formula `amax / (448.0 * 6.0)`, where 448 is the FP8 E4M3 max and 6.0 is the FP4 max [python/fmha_sm100/cute/quantize.py:145-160]().
3.  **Scale Swizzling**: Transforms the logical scales into the hardware-friendly 128x4 layout [python/fmha_sm100/cute/quantize.py:228-233]().

### NVFP4 Entity Mapping
The following diagram maps the logical quantization concepts to the specific implementation entities in `quantize.py`.

**NVFP4 Quantization Logic Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["BF16/FP16 Tensor"]
        PackedData["Packed 4-bit Data"]
        BlockScales["Block-wise Scales (E4M3)"]
        GlobalScale["Per-tensor Scale (FP32)"]
    end

    subgraph "Code Entity Space (quantize.py)"
        QFunc["quantize_bf16_to_nvfp4_128x4"]
        DataClass["Nvfp4QuantizedTensor"]
        SwizzleFunc["swizzle_nvfp4_scale_to_128x4"]
        OffsetFunc["nvfp4_scale_128x4_offset"]
        GlobalCalc["nvfp4_global_scale_from_amax"]
    end

    Input --> QFunc
    QFunc --> GlobalCalc
    QFunc --> SwizzleFunc
    SwizzleFunc --> OffsetFunc
    
    GlobalCalc --> GlobalScale
    OffsetFunc --> BlockScales
    QFunc --> DataClass
    
    DataClass -- "contains" --> PackedData
    DataClass -- "contains" --> BlockScales
    DataClass -- "contains" --> GlobalScale
```
Sources: [python/fmha_sm100/cute/quantize.py:28-52](), [python/fmha_sm100/cute/quantize.py:93-115](), [python/fmha_sm100/cute/quantize.py:145-160](), [python/fmha_sm100/cute/quantize.py:174-233]().

---

## 128x4 Tiled Scale Layout

The attention kernels for NVFP4 require scales to be stored in a specific 128x4 tiled layout to optimize memory access patterns during dequantization.

### Layout Calculation
The `nvfp4_scale_128x4_offset` function calculates the flat index for a logical `(row, col)` scale position into the padded tiled storage [python/fmha_sm100/cute/quantize.py:58-90]().

The layout follows these constraints:
*   **Padding**: Rows are padded to multiples of 128; columns are padded to multiples of 4 [python/fmha_sm100/cute/quantize.py:122-123]().
*   **Tile Structure**: The storage is organized into 512-element tiles (128 rows x 4 columns) [python/fmha_sm100/cute/quantize.py:86]().
*   **Intra-tile Swizzle**:
    *   `outer % 32 * 16`
    *   `outer // 32 * 4`
    *   `inner` (column index within the 4-column block)

### Scale Swizzling Process
The `swizzle_nvfp4_scale_to_128x4` function performs the physical reorganization [python/fmha_sm100/cute/quantize.py:93-142](). It pads the logical scale tensor and then uses the offset map to populate a new `swizzled` tensor [python/fmha_sm100/cute/quantize.py:131-141]().

Sources: [python/fmha_sm100/cute/quantize.py:58-91](), [python/fmha_sm100/cute/quantize.py:93-142]().

---

## FP8 Dtype Handling and DLPack Workaround

The MSA library includes a specialized workaround for handling FP8 tensors when interfacing between **apache-tvm-ffi** and **PyTorch**.

### DLPack Type Code Patching
In `python/fmha_sm100/__init__.py`, the library addresses a limitation where `apache-tvm-ffi` (<= 0.1.10) incorrectly maps FP8 types to `kDLBool` (type code 10) instead of the standard FP8 codes [python/fmha_sm100/__init__.py:58-66]().

The function `_dlpack_capsule_set_dtype_int8` directly manipulates the DLPack capsule memory [python/fmha_sm100/__init__.py:67-75]():
1.  Retrieves the `dltensor` pointer from the Python capsule.
2.  Locates the `dtype` field (offset 20 bytes).
3.  Overwrites the type code to `kDLInt` (0) and bits to `8`.
4.  This allows `torch.from_dlpack` to accept the tensor as `int8`, which is then reinterpreted (viewed) as the correct `torch.float8_e4m3fn` or `torch.float8_e5m2` type [python/fmha_sm100/__init__.py:79-83]().

### FP8 FFI Data Flow
The following diagram illustrates how FP8 tensors move from the TVM-based FFI layer into the MSA Python API.

**FP8 FFI Conversion Flow**
```mermaid
graph LR
    subgraph "TVM FFI Layer"
        TVMTensor["tvm_ffi.Tensor (FP8)"]
    end

    subgraph "Internal Conversion (__init__.py)"
        ToTorch["_tvm_to_torch"]
        DLPackPatch["_dlpack_capsule_set_dtype_int8"]
        DTypeMap["_FP8_DTYPE_MAP"]
    end

    subgraph "PyTorch Space"
        TorchTensor["torch.Tensor (float8_e4m3fn/e5m2)"]
    end

    TVMTensor --> ToTorch
    ToTorch --> DLPackPatch
    DLPackPatch --> TorchTensor
    DTypeMap -.-> ToTorch
```
Sources: [python/fmha_sm100/__init__.py:53-56](), [python/fmha_sm100/__init__.py:58-75](), [python/fmha_sm100/__init__.py:77-87]().

## Summary of Quantization Constants

| Constant | Value | Description |
| :--- | :--- | :--- |
| `NVFP4_BLOCK_SIZE` | 16 | The alignment and block size for NVFP4 quantization [python/fmha_sm100/cute/quantize.py:22](). |
| `NVFP4_FP4_MAX` | 6.0 | Maximum representable value in E2M1 FP4 [python/fmha_sm100/cute/quantize.py:23](). |
| `NVFP4_FP8_E4M3_MAX` | 448.0 | Maximum representable value in E4M3 FP8 [python/fmha_sm100/cute/quantize.py:24](). |

Sources: [python/fmha_sm100/cute/quantize.py:22-24]().

---

# Page: CuTe-DSL Common Utilities

# CuTe-DSL Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/cute/src/__init__.py](python/fmha_sm100/cute/src/__init__.py)
- [python/fmha_sm100/cute/src/common/__init__.py](python/fmha_sm100/cute/src/common/__init__.py)
- [python/fmha_sm100/cute/src/common/aot_cache.py](python/fmha_sm100/cute/src/common/aot_cache.py)
- [python/fmha_sm100/cute/src/common/barrier.py](python/fmha_sm100/cute/src/common/barrier.py)
- [python/fmha_sm100/cute/src/common/cute_dsl_utils.py](python/fmha_sm100/cute/src/common/cute_dsl_utils.py)
- [python/fmha_sm100/cute/src/common/fast_math.py](python/fmha_sm100/cute/src/common/fast_math.py)
- [python/fmha_sm100/cute/src/common/named_barrier.py](python/fmha_sm100/cute/src/common/named_barrier.py)
- [python/fmha_sm100/cute/src/common/paged_kv.py](python/fmha_sm100/cute/src/common/paged_kv.py)
- [python/fmha_sm100/cute/src/common/utils.py](python/fmha_sm100/cute/src/common/utils.py)

</details>



The CuTe-DSL Common Utilities provide a shared foundation for the block-sparse attention kernels. These utilities encompass memory management for paged KV caches, hardware-level synchronization primitives, tensor conversion helpers for the TVM FFI bridge, and a persistent Ahead-Of-Time (AOT) caching system to mitigate JIT compilation overhead.

## Paged KV Management

The `PagedKVManager` class handles the mapping between logical sequence indices and physical memory locations in a paged KV cache. It ensures that kernels can transparently access non-contiguous memory blocks during prefill and decode operations.

### Key Implementation Details
- **Page Alignment**: The `page_size` must equal the `n_block_size` (typically 128 or 64) to ensure alignment with CuTe tiling requirements [python/fmha_sm100/cute/src/common/paged_kv.py:24-27]().
- **Logical to Physical Mapping**: The `physical_block_index` method retrieves the physical page ID from a provided `mPageTable` tensor using the `batch_idx` and `kv_block_idx` [python/fmha_sm100/cute/src/common/paged_kv.py:60-65]().
- **Dynamic Sequence Lengths**: `logical_length` computes the effective sequence length for a batch element, optionally using `mSeqUsedK` for variable-length sequences [python/fmha_sm100/cute/src/common/paged_kv.py:35-43]().

| Method | Purpose |
| :--- | :--- |
| `create` | Factory method to instantiate the manager with validation [python/fmha_sm100/cute/src/common/paged_kv.py:17-32](). |
| `valid_cols_in_block` | Calculates how many tokens are valid within a specific KV block, handling partial blocks at the end of a sequence [python/fmha_sm100/cute/src/common/paged_kv.py:46-57](). |

**Sources:** [python/fmha_sm100/cute/src/common/paged_kv.py:12-66]()

## Synchronization and Barriers

The library provides wrappers for NVIDIA `mbarrier` and named barrier hardware primitives to synchronize warps within a CTA and coordinate global memory updates across clusters.

### Named Barriers
The `NamedBarrierFwdSm100` enum defines specific barrier IDs for the SM100 forward pass to prevent resource contention in the warp-specialized pipeline [python/fmha_sm100/cute/src/common/named_barrier.py:7-23]().
- **Barrier 0**: Reserved for standard `sync_threads()`.
- **Epilogue / StoreEpilogue**: Coordinates data movement to the output buffer [python/fmha_sm100/cute/src/common/named_barrier.py:8-19]().
- **KvLoad / KvDequant**: Manages the pipeline for 4-bit and 8-bit KV loading and dequantization [python/fmha_sm100/cute/src/common/named_barrier.py:20-22]().

### Global Memory Barriers
For Split-KV and multi-CTA coordination, the library implements atomic lock-based synchronization using LLVM inline assembly [python/fmha_sm100/cute/src/common/barrier.py:11-55]().
- **`ld_acquire`**: Performs a `ld.global.acquire` to ensure memory visibility [python/fmha_sm100/cute/src/common/barrier.py:12-23]().
- **`red_release`**: Performs a `red.release.gpu.global.add` to signal completion of a work unit [python/fmha_sm100/cute/src/common/barrier.py:43-55]().
- **`wait_eq`**: A spinning wait loop that blocks until a memory flag reaches a target value [python/fmha_sm100/cute/src/common/barrier.py:59-66]().

**Sources:** [python/fmha_sm100/cute/src/common/barrier.py:11-75](), [python/fmha_sm100/cute/src/common/named_barrier.py:7-23]()

## AOT Caching System

To avoid the multi-second latency of JIT-compiling CuTe-DSL kernels on every execution, a persistent AOT (Ahead-Of-Time) cache is implemented in `aot_cache.py`.

### Cache Workflow
1. **Key Generation**: A unique hash is generated based on the kernel function name and its compilation parameters [python/fmha_sm100/cute/src/common/aot_cache.py:30-33]().
2. **Lookup**: `try_load_aot` checks for a corresponding `.o` file in `~/.cache/minfer/mm_sparse_attn` [python/fmha_sm100/cute/src/common/aot_cache.py:36-41]().
3. **Loading**: If found, the module is loaded via `cute.runtime.load_module` with TVM FFI enabled [python/fmha_sm100/cute/src/common/aot_cache.py:44-48]().
4. **Saving**: After a successful JIT compile, `save_aot` exports the compiled kernel to a binary object file [python/fmha_sm100/cute/src/common/aot_cache.py:54-68]().

**Sources:** [python/fmha_sm100/cute/src/common/aot_cache.py:21-73]()

## CuTe-DSL Helpers and Math

### Tensor Conversion
The `cute_dsl_utils.py` module provides bridging logic between PyTorch and CuTe.
- **`to_cute_tensor`**: Converts a PyTorch tensor to a `cute.Tensor` using DLPack, marking the layout as dynamic to support variable input shapes while maintaining memory alignment [python/fmha_sm100/cute/src/common/cute_dsl_utils.py:155-162]().
- **`assume_tensor_aligned`**: Rebuilds a tensor layout with 128-bit alignment assumptions, which is critical for generating efficient TMA (Tensor Memory Accelerator) instructions [python/fmha_sm100/cute/src/common/cute_dsl_utils.py:148-152]().

### Math and Intrinsics
- **Softmax Scaling**: `compute_softmax_scale_log2` converts standard softmax scales to $log_2$ space for use with high-performance exponential approximations [python/fmha_sm100/cute/src/common/utils.py:119-124]().
- **Warp Reductions**: `warp_reduce` implements a recursive butterfly shuffle to perform reductions across a warp [python/fmha_sm100/cute/src/common/utils.py:190-204]().
- **Polynomial Exp**: `POLY_EX2` contains coefficients for minimax polynomial approximations of $2^x$ for different degrees of precision [python/fmha_sm100/cute/src/common/utils.py:24-56]().

**Sources:** [python/fmha_sm100/cute/src/common/cute_dsl_utils.py:137-162](), [python/fmha_sm100/cute/src/common/utils.py:24-204]()

## Entity Relationship Diagrams

### AOT Cache Data Flow
The following diagram illustrates how the `aot_cache` interacts with the `cute.compile` process and the filesystem.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Persistent Cache"
        "JIT Compilation"
        "Binary Storage"
    end

    subgraph "Code Entity Space"
        A["cute_compile_patched"] --> B{"try_load_aot(key)"}
        B -- "Miss" --> C["cute_compile_og"]
        C --> D["save_aot(key, compiled)"]
        D --> E[".o Object File"]
        B -- "Hit" --> F["cute.runtime.load_module"]
        F --> G["_loaded_modules"]
    end

    "Persistent Cache" --- G
    "JIT Compilation" --- C
    "Binary Storage" --- E
```
Sources: [python/fmha_sm100/cute/src/common/aot_cache.py:36-73](), [python/fmha_sm100/cute/src/common/cute_dsl_utils.py:93-120]()

### Paged KV Resolution Logic
This diagram shows how `PagedKVManager` resolves physical addresses from logical block indices.

```mermaid
graph LR
    subgraph "Natural Language Space"
        "Sequence Index"
        "Page Table Lookup"
        "Memory Address"
    end

    subgraph "Code Entity Space"
        L["logical_length"] --> V["valid_cols_in_block"]
        V --> P["physical_block_index"]
        P --> T["mPageTable [Tensor]"]
        T --> M["Physical Page ID"]
    end

    "Sequence Index" --- L
    "Page Table Lookup" --- P
    "Memory Address" --- M
```
Sources: [python/fmha_sm100/cute/src/common/paged_kv.py:35-65]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/cute/pytest.ini](python/fmha_sm100/cute/pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_proxy_kv_e2e.py](tests/integration/test_proxy_kv_e2e.py)
- [tests/regression/test_correctness.py](tests/regression/test_correctness.py)
- [tests/regression/test_sparse_attn.py](tests/regression/test_sparse_attn.py)
- [tests/smoke/test_proxy_kv_smoke.py](tests/smoke/test_proxy_kv_smoke.py)

</details>



This page provides an overview of the MiniMax Sparse Attention (MSA) test infrastructure. The codebase utilizes a multi-tiered testing strategy comprising smoke tests for rapid verification, integration tests for end-to-end (E2E) pipeline validation, and regression suites for deep correctness checking of the JIT-compiled kernels.

## Test Infrastructure Overview

The MSA test suite is designed to validate the two primary execution stacks: the **csrc JIT stack** (dense FMHA and Top-K selection) and the **CuTe-DSL stack** (block-sparse kernels). Testing is coordinated via PyTorch-based reference implementations that verify numerical accuracy using cosine similarity and multiset comparisons.

### System Architecture for Testing

The following diagram illustrates how the test suites interact with the codebase entities to validate the system.

**Test-to-Code Mapping**
```mermaid
graph TD
    subgraph "Test Suites"
        SMOKE["Smoke Tests"]
        INT["Integration Tests"]
        REG["Regression Tests"]
        CUTE_TEST["CuTe-DSL Tests"]
    end

    subgraph "Code Entrypoints"
        FMHA_PLAN["fmha_sm100_plan"]
        FMHA_EXEC["fmha_sm100"]
        TOPK["sparse_topk_select"]
        SPARSE_FUNC["sparse_atten_func"]
        ADAPTER["sparse_fmha_adapter.py"]
    end

    SMOKE -->|Validates| FMHA_EXEC
    INT -->|Validates| ADAPTER
    REG -->|Stress Tests| FMHA_PLAN
    CUTE_TEST -->|Validates| SPARSE_FUNC
    
    ADAPTER --> FMHA_EXEC
    ADAPTER --> TOPK
```
**Sources:** [tests/smoke/test_proxy_kv_smoke.py:29-30](), [tests/integration/test_proxy_kv_e2e.py:44-45](), [tests/regression/test_sparse_attn.py:16-17]()

---

## Integration and Smoke Tests

Integration tests focus on the **Two-Stage Proxy Pipeline**. This pipeline is a critical feature of MSA where a "proxy" MQA-compressed KV cache is used to generate scores, followed by a Top-K selection to attend to a "real" GQA KV cache.

### Two-Stage Pipeline Validation
The integration suite verifies the following lifecycle:
1.  **Dense Pass**: `fmha_sm100` computes `max_score` on proxy KV cache [tests/integration/test_proxy_kv_e2e.py:8-10]().
2.  **Selection**: `sparse_topk_select` picks the best blocks [tests/integration/test_proxy_kv_e2e.py:12-14]().
3.  **Sparse Pass**: `fmha_sm100` executes the sparse attention using selected indices [tests/integration/test_proxy_kv_e2e.py:16-18]().

### Key Verification Metrics
*   **Multiset Verification**: The function `verify_topk_selection` ensures that the indices picked by the CUDA kernel match the score multiset produced by `torch.topk` [tests/integration/test_proxy_kv_e2e.py:77-116]().
*   **Cosine Similarity**: The final output `o` is compared against a PyTorch reference (`sparse_ref_real_kv`) with a default threshold of 0.999 [tests/integration/test_proxy_kv_e2e.py:56-74]().

For details, see [Integration and Smoke Tests](#4.1).

**Sources:** [tests/integration/test_proxy_kv_e2e.py:4-36](), [tests/smoke/test_proxy_kv_smoke.py:4-21]()

---

## Regression and CuTe-DSL Tests

The regression suite provides exhaustive coverage of kernel variants, including edge cases like extreme GQA ratios, heavy padding, and Split-KV configurations.

### Correctness Testing
The `test_correctness.py` script uses PyTorch Scaled Dot Product Attention (SDPA) as a reference [tests/regression/test_correctness.py:33-40](). It validates:
*   **Dense/Paged FMHA**: Standard attention paths across various tile sizes.
*   **Max-Score Accuracy**: Compares the `max_score` output against a CPU/PyTorch reference `ref_tile_max_score` [tests/regression/test_correctness.py:123-163]().

### CuTe-DSL and Sparse Regression
The `test_sparse_attn.py` script specifically targets the sparse paths. It handles:
*   **Varlen Batches**: Testing sequences with different `qo_lens` and `kv_lens` [tests/regression/test_sparse_attn.py:106-120]().
*   **Shuffled Pages**: Validating that the Paged KV mechanism correctly handles non-contiguous memory [tests/regression/test_sparse_attn.py:164-166]().

### Data Flow for Correctness
```mermaid
graph LR
    subgraph "Natural Language Space"
        REF["Reference Implementation"]
        KERNEL["MSA JIT Kernel"]
        COMPARE["Numerical Comparison"]
    end

    subgraph "Code Entity Space"
        SDPA["torch.nn.functional.scaled_dot_product_attention"]
        EXEC["fmha_sm100"]
        CHECK["check_maxscore"]
    end

    REF --- SDPA
    KERNEL --- EXEC
    COMPARE --- CHECK

    SDPA -->|Ref Tensor| CHECK
    EXEC -->|Kernel Output| CHECK
```
**Sources:** [tests/regression/test_correctness.py:33-94](), [tests/regression/test_correctness.py:110-120](), [tests/regression/test_correctness.py:167-182]()

For details, see [Regression Tests and CuTe-DSL Tests](#4.2).

**Sources:** [tests/regression/test_correctness.py:5-11](), [tests/regression/test_sparse_attn.py:4-8]()

---

# Page: Integration and Smoke Tests

# Integration and Smoke Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/integration/test_mixed_split.py](tests/integration/test_mixed_split.py)
- [tests/integration/test_onlyscore_pipeline.py](tests/integration/test_onlyscore_pipeline.py)
- [tests/integration/test_plan_correctness.py](tests/integration/test_plan_correctness.py)
- [tests/integration/test_proxy_kv_e2e.py](tests/integration/test_proxy_kv_e2e.py)
- [tests/integration/test_q_offset_override.py](tests/integration/test_q_offset_override.py)
- [tests/regression/test_sparse_attn.py](tests/regression/test_sparse_attn.py)
- [tests/smoke/test_proxy_kv_smoke.py](tests/smoke/test_proxy_kv_smoke.py)
- [tests/smoke/test_sparse_topk_forced.py](tests/smoke/test_sparse_topk_forced.py)

</details>



This page covers the integration and smoke test suites for the MiniMax Sparse Attention (MSA) library. These tests validate the end-to-end pipeline, including the two-stage proxy-to-sparse workflow, planning correctness, and specific runtime overrides.

## Overview

The testing infrastructure is divided into high-level integration tests that simulate production pipelines and lightweight smoke tests for rapid verification of kernel features.

- **Integration Tests**: Focus on the coordination between different components (e.g., dense pass, top-K selection, and sparse pass).
- **Smoke Tests**: Focus on specific kernel behaviors like forced block selection and basic E2E sanity.

### System Data Flow: Proxy-to-Sparse Pipeline

The following diagram illustrates the data flow and code entities involved in the standard two-stage pipeline tested in `test_proxy_kv_e2e.py`.

**Two-Stage Proxy Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Stage 1: Dense Proxy Pass"
        A["Q (Dense)"] --> D["fmha_sm100 (output_maxscore=True)"]
        B["K (Proxy MQA)"] --> D
        C["V (Proxy MQA)"] --> D
        D --> E["max_score (H, K, T)"]
    end

    subgraph "Stage 2: Top-K Selection"
        E --> F["sparse_topk_select"]
        F --> G["kv_block_indexes (T, H, topk)"]
    end

    subgraph "Stage 3: Sparse Real Pass"
        G --> J["fmha_sm100 (kv_block_num=topk)"]
        H["Q (Real)"] --> J
        I["KV (Real GQA)"] --> J
        J --> K["Final Output (O)"]
    end

    style D stroke-width:2px
    style F stroke-width:2px
    style J stroke-width:2px
```
Sources: [tests/integration/test_proxy_kv_e2e.py:8-36](), [tests/smoke/test_proxy_kv_smoke.py:4-21]()

---

## Integration Tests

### 1. Two-Stage Proxy Pipeline (`test_proxy_kv_e2e.py`)
This test validates the complete "Quest/MagicPIG" style pipeline [tests/integration/test_proxy_kv_e2e.py:4-36](). It uses a compressed MQA proxy KV cache to compute block scores, selects the top-K blocks, and runs a sparse GQA attention pass on the full-precision KV cache.

**Key Verifications**:
- **Top-K Multiset Match**: Ensures that `sparse_topk_select` picks indices whose score multiset matches `torch.topk` on the same `max_score` row [tests/integration/test_proxy_kv_e2e.py:77-117]().
- **Cosine Similarity**: Compares the sparse output against a PyTorch reference implementation (`sparse_ref_real_kv`) that manually gathers blocks [tests/integration/test_proxy_kv_e2e.py:119-147]().
- **Dispatch Paths**: Covers both the single-CTA path (max_k_tiles < 4096) and the Multi-CTA Lookback Fused path [tests/integration/test_proxy_kv_e2e.py:33-36]().

Sources: [tests/integration/test_proxy_kv_e2e.py:1-153]()

### 2. OnlyScore Pipeline (`test_onlyscore_pipeline.py`)
Validates the `SparseAttnMode::OnlyScore` (mode 2) where the kernel only computes the maximum attention score per block without performing the full attention reduction [tests/integration/test_onlyscore_pipeline.py:4-8]().

- **Functionality**: Triggers when `output_o=False` and `output_maxscore=True` are passed to `fmha_sm100` [tests/integration/test_onlyscore_pipeline.py:17-24]().
- **Correctness**: Compares the `max_score` output from `OnlyScore` mode against the `max_score` produced during a standard `Full` mode run [tests/integration/test_onlyscore_pipeline.py:108-145]().

Sources: [tests/integration/test_onlyscore_pipeline.py:1-145]()

### 3. Mixed Prefill/Decode Split (`test_mixed_split.py`)
Verifies the batch-splitting logic in `fmha_sm100_plan`. When a batch contains both short sequences (decode, $Q \le 128$) and long sequences (prefill, $Q > 128$), the library splits them into two kernel launches [tests/integration/test_mixed_split.py:5-10]().

- **Logic**: Asserts that `has_mixed` is true and `split_idx` correctly identifies the transition point [tests/integration/test_mixed_split.py:127-134]().
- **Verification**: Matches the combined output against independent runs of decode-only and prefill-only kernels [tests/integration/test_mixed_split.py:91-139]().

Sources: [tests/integration/test_mixed_split.py:1-141]()

### 4. Runtime Q-Offset Overrides (`test_q_offset_override.py`)
Tests the ability to override the `qo_offset` at execution time without re-running the planner [tests/integration/test_q_offset_override.py:5-17]().

- **Scenarios**: Includes uniform integer overrides, per-batch GPU tensor overrides, and planning with causal disabled followed by a runtime causal override [tests/integration/test_q_offset_override.py:10-17]().
- **Reference**: Uses `sdpa_ref` with custom masking to simulate the expected causal behavior at specific offsets [tests/integration/test_q_offset_override.py:28-62]().

Sources: [tests/integration/test_q_offset_override.py:1-149]()

### 5. Plan Correctness (`test_plan_correctness.py`)
Deep validation of the metadata produced by the `fmha_sm100_plan` kernel [tests/integration/test_plan_correctness.py:5-14]().

| Metric | Validation Logic |
| :--- | :--- |
| **Monotonicity** | `work_indptr` must be non-decreasing [tests/integration/test_plan_correctness.py:42-46](). |
| **Tile Coverage** | Every `(batch, head, qo_tile)` must appear exactly once (or cover the full KV range if split) [tests/integration/test_plan_correctness.py:121-153](). |
| **Split Uniqueness** | No duplicate `sub_ids` for Split-KV items [tests/integration/test_plan_correctness.py:104-107](). |
| **Range Integrity** | `kv_tile_begin` < `kv_tile_end` and no gaps/overlaps between split ranges [tests/integration/test_plan_correctness.py:90-102](). |

Sources: [tests/integration/test_plan_correctness.py:30-163]()

---

## Smoke Tests

### 1. Forced Block Selection (`test_sparse_topk_forced.py`)
Tests the `force_begin_blocks` and `force_end_blocks` parameters in `sparse_topk_select` [tests/smoke/test_sparse_topk_forced.py:4-8]().

- **Stress Test**: Deliberately assigns the worst possible scores (-1e10) to the blocks that are forced to be selected [tests/smoke/test_sparse_topk_forced.py:33-35]().
- **Verification**: Asserts that these block indices appear in the output regardless of their scores and that the final output remains in ascending order [tests/smoke/test_sparse_topk_forced.py:47-60]().
- **Fast Path**: Specifically tests the `XorF4` transpose fast path which requires `qo` and `K` dimensions to be multiples of 32 [tests/smoke/test_sparse_topk_forced.py:116-124]().

Sources: [tests/smoke/test_sparse_topk_forced.py:1-145]()

### 2. Proxy KV Smoke (`test_proxy_kv_smoke.py`)
A lightweight version of the E2E integration test designed for quick environment verification [tests/smoke/test_proxy_kv_smoke.py:4-21]().

- **Workflow**: Runs the 3-stage pipeline (Dense $\rightarrow$ Top-K $\rightarrow$ Sparse) with small shapes [tests/smoke/test_proxy_kv_smoke.py:115-161]().
- **Checks**: Performs shape, dtype, and NaN sanity checks by default, with optional full multiset and cosine similarity verification [tests/smoke/test_proxy_kv_smoke.py:18-21]().

Sources: [tests/smoke/test_proxy_kv_smoke.py:1-161]()

---

## Code Entity Map

The following diagram maps high-level test concepts to the specific Python and C++ entry points they exercise.

**Test-to-Entity Mapping**
```mermaid
graph LR
    subgraph "Test Suite"
        T1["test_plan_correctness.py"]
        T2["test_proxy_kv_e2e.py"]
        T3["test_q_offset_override.py"]
    end

    subgraph "Python API (fmha_sm100)"
        P1["fmha_sm100_plan"]
        P2["fmha_sm100"]
        P3["sparse_topk_select"]
    end

    subgraph "C++ Implementation"
        C1["fmha_sm100_plan.cu"]
        C2["fmha_sm100_inst.jinja"]
        C3["sparse_topk_select.cu"]
    end

    T1 -- "validates" --> P1
    T2 -- "sequences" --> P1
    T2 -- "sequences" --> P2
    T2 -- "sequences" --> P3
    T3 -- "exercises" --> P2
    
    P1 -- "calls" --> C1
    P2 -- "dispatches to" --> C2
    P3 -- "calls" --> C3
```
Sources: [tests/integration/test_plan_correctness.py:26-27](), [tests/integration/test_proxy_kv_e2e.py:44-45](), [tests/integration/test_q_offset_override.py:25]()

---

# Page: Regression Tests and CuTe-DSL Tests

# Regression Tests and CuTe-DSL Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/cute/test_fp4_indexer.py](python/fmha_sm100/cute/test_fp4_indexer.py)
- [python/fmha_sm100/cute/test_sparse_atten.py](python/fmha_sm100/cute/test_sparse_atten.py)
- [tests/regression/test_correctness.py](tests/regression/test_correctness.py)

</details>



This page covers the regression and functional testing suites for the MiniMax Sparse Attention (MSA) library. It details the testing infrastructure for both the **csrc JIT stack** (dense, paged, and Split-KV FMHA) and the **CuTe-DSL stack** (block-sparse attention and FP4 indexing). These tests ensure numerical correctness against PyTorch references and validate performance across diverse configurations such as extreme GQA ratios, heavy padding, and quantized KV caches.

## Regression Suite: test_correctness.py

The `test_correctness.py` script serves as the primary regression suite for the dense and paged FMHA implementations within the csrc JIT stack. It validates the CUTLASS-based kernels against a PyTorch Scaled Dot Product Attention (SDPA) reference.

### Key Components and Logic
- **Reference Implementation**: The `sdpa_ref` function [tests/regression/test_correctness.py:33-94]() computes the golden output. It handles GQA by repeating KV heads and implements custom causal masking using `qo_offset`.
- **Max Score Validation**: For sparse block selection, the suite verifies the `max_score` output (used by the proxy-pass) against `ref_tile_max_score` [tests/regression/test_correctness.py:123-163]().
- **Chaos Testing**: The script supports distributed testing across multiple GPUs using subprocesses to sweep through randomized shapes and configurations [tests/regression/test_correctness.py:10-20]().

### Data Flow for Dense FMHA Validation
The diagram below illustrates the flow from input generation to the comparison of the JIT-compiled kernel output against the SDPA reference.

**Dense FMHA Validation Flow**
```mermaid
graph TD
    subgraph "Input Generation"
        A["Random Q, K, V Tensors"] --> B["fmha_sm100_plan"]
    end

    subgraph "Execution Paths"
        B --> C["fmha_sm100 (JIT Kernel)"]
        A --> D["sdpa_ref (PyTorch)"]
    end

    subgraph "Verification"
        C --> E["cos_sim check"]
        D --> E
        C --> F["max_score check"]
        F -- "If output_maxscore=True" --> G["ref_tile_max_score"]
    end
```
Sources: [tests/regression/test_correctness.py:33-121](), [tests/regression/test_correctness.py:123-163]()

## CuTe-DSL Interface Tests: test_sparse_atten.py

The `test_sparse_atten.py` file provides interface-level tests and a benchmark harness for the CuTe-DSL sparse attention kernels. It focuses on `sparse_atten_func` and `sparse_atten_nvfp4_kv_func`.

### Features
- **Sparse Reference**: `sparse_attention_ref` [python/fmha_sm100/cute/test_sparse_atten.py:201-215]() constructs explicit masks based on the `q2k_indices` to validate block-sparse logic.
- **Pattern Generation**: Supports different sparse patterns including `SINK` and `UNIFORM` via the `Q2KPattern` class [python/fmha_sm100/cute/test_sparse_atten.py:77-81]().
- **Benchmark CLI**: Includes a comprehensive command-line interface for performance profiling, supporting customer-specific cases like `ring48k` and `ulysses384k` [python/fmha_sm100/cute/test_sparse_atten.py:89-117]().

### Implementation Details
- **Test Data Generation**: The `generate_test_data` function [python/fmha_sm100/cute/test_sparse_atten.py:142-198]() creates the necessary CSR-like `q2k_indices` required by the sparse kernels.
- **NVTX Instrumentation**: Uses `_nvtx_range` context managers to annotate execution for Nsight Systems profiling [python/fmha_sm100/cute/test_sparse_atten.py:64-71]().

Sources: [python/fmha_sm100/cute/test_sparse_atten.py:1-117](), [python/fmha_sm100/cute/test_sparse_atten.py:142-215]()

## FP4 Indexer Tests: test_fp4_indexer.py

This module targets the `fp4_indexer_block_scores` kernel, which computes block-level scores from FP4-quantized KV caches to drive the sparse selection logic.

### Testing Scope
- **Dequantization Logic**: Validates the hardware-accelerated FP4 path by comparing it to a software dequantizer `_dequantize_public_fp4` [python/fmha_sm100/cute/test_fp4_indexer.py:162-167]() using a lookup table (LUT) for `E2M1` format [python/fmha_sm100/cute/test_fp4_indexer.py:27-47]().
- **Scale Layouts**: Tests the reordering of scales for MMA compatibility via `fp4_indexer_reorder_scales_for_mma_cute` [python/fmha_sm100/cute/test_fp4_indexer.py:18]().
- **Format Support**: Sweeps across different FP4 variants like `mxfp4` and `nvfp4` [python/fmha_sm100/cute/test_fp4_indexer.py:181-183]().

### System Mapping: Indexer Logic to Code Entities
The following diagram maps the high-level indexing operation to the specific functions and classes in the CuTe-DSL stack.

**FP4 Indexer Entity Map**
```mermaid
graph LR
    subgraph "Python Interface"
        A["fp4_indexer_block_scores"] --> B["fp4_indexer_interface.py"]
    end

    subgraph "Core Logic"
        B --> C["SparseFp4IndexerSm100 (Class)"]
        C --> D["fp4_indexer.py"]
    end

    subgraph "Verification & Bench"
        E["test_fp4_indexer.py"] -- "Validates" --> A
        E -- "Reference" --> F["_dequantize_public_fp4"]
        E -- "Reference" --> G["_FP4_E2M1_LUT"]
    end
```
Sources: [python/fmha_sm100/cute/test_fp4_indexer.py:12-21](), [python/fmha_sm100/cute/test_fp4_indexer.py:27-47](), [python/fmha_sm100/cute/test_fp4_indexer.py:162-167]()

## Summary of Test Files

| File | Primary Target | Key Functions |
| :--- | :--- | :--- |
| `test_correctness.py` | Dense/Paged FMHA | `sdpa_ref`, `run_fmha_sm100`, `ref_tile_max_score` |
| `test_sparse_atten.py` | Sparse Attention | `sparse_atten_func`, `sparse_attention_ref`, `generate_test_data` |
| `test_fp4_indexer.py` | FP4 Block Scoring | `fp4_indexer_block_scores`, `_dequantize_public_fp4` |
| `test_sparse_attn.py` | Sparse Path Stress | Validates extreme GQA and SplitKV configurations. |

Sources: [tests/regression/test_correctness.py:1-32](), [python/fmha_sm100/cute/test_sparse_atten.py:4-16](), [python/fmha_sm100/cute/test_fp4_indexer.py:9-21]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_sparse_attention_ops.py](benchmarks/bench_sparse_attention_ops.py)
- [python/fmha_sm100/bench_utils.py](python/fmha_sm100/bench_utils.py)
- [python/fmha_sm100/cute/example.py](python/fmha_sm100/cute/example.py)

</details>



The MSA library provides a comprehensive benchmarking infrastructure designed to measure the performance of its dual JIT-compiled stacks on SM100 hardware. This infrastructure allows for detailed performance sweeps across different attention modes (dense, paged, sparse), data types (BF16, FP8, NVFP4), and sequence lengths.

The benchmarking suite is primarily divided into a high-level sweep script for the **csrc JIT stack** and specialized benchmark entry points for the **CuTe-DSL stack**.

### Infrastructure Overview

The benchmarking system relies on a set of core utilities to ensure accurate and reproducible results on high-performance GPUs.

*   **`bench_utils.py`**: Contains the foundational `bench_gpu_time` function, which uses CUDA events for timing and implements L2 cache flushing to simulate "cold" cache conditions [python/fmha_sm100/bench_utils.py:23-47](). It also provides `attention_tflops` to calculate throughput based on sequence lengths and causality [python/fmha_sm100/bench_utils.py:115-133]().
*   **Metrics**: The library tracks performance using **TFLOPS** (Tera-floating point operations per second) for compute-bound prefill kernels and **MBU** (Memory Bandwidth Utilization) for memory-bound decode kernels [benchmarks/bench_sparse_attention_ops.py:110-121]().

### Core Benchmarking Entities

The following diagram illustrates the relationship between the benchmarking scripts and the underlying code entities they measure.

**Benchmarking Architecture**
```mermaid
graph TD
    subgraph "Benchmarking Entrypoints"
        B1["bench_sparse_attention_ops.py"]
        B2["test_sparse_atten.py --benchmark"]
        B3["test_fp4_indexer.py"]
    end

    subgraph "Core API Layer"
        API1["fmha_sm100_plan"]
        API2["fmha_sm100"]
        API3["sparse_atten_func"]
        API4["SparseDecodePagedAttentionWrapper"]
    end

    subgraph "Backend Stacks"
        S1["csrc JIT (Dense/Paged)"]
        S2["CuTe-DSL (Sparse/NVFP4)"]
    end

    B1 --> API1
    B1 --> API2
    B1 --> API3
    
    B2 --> API3
    B2 --> API4
    
    API1 & API2 --> S1
    API3 & API4 --> S2
```
Sources: [benchmarks/bench_sparse_attention_ops.py:41-43](), [python/fmha_sm100/cute/example.py:42-43]().

---

### Main Sweep Benchmark: `bench_sparse_attention_ops.py`

This script serves as the primary tool for performance regression and comparison. It mirrors the layout of reference implementations to allow for row-for-row validation [benchmarks/bench_sparse_attention_ops.py:5-9]().

The benchmark is organized into several functional sections:
*   **Prefill**: Ragged dense attention with support for various Tensor Parallel (TP) head configurations [benchmarks/bench_sparse_attention_ops.py:14-14]().
*   **Paged Prefill**: Dense attention using page-table indirection [benchmarks/bench_sparse_attention_ops.py:15-15]().
*   **Sparse Prefill**: Block-sparse attention focusing on the top-K pages, supporting BF16, FP8, and NVFP4 [benchmarks/bench_sparse_attention_ops.py:16-16]().
*   **Decode Paths**: Includes standard, paged, and sparse decode variants, primarily measured via MBU [benchmarks/bench_sparse_attention_ops.py:17-19]().

For a detailed guide on CLI flags, output formats (TSV), and preset CI invocations, see **[bench_sparse_attention_ops.py: Full Sweep Benchmark](#5.1)**.

---

### CuTe-DSL and Indexer Benchmarks

Specialized benchmarks are integrated directly into the test suite for the CuTe-DSL stack to verify performance during development.

*   **Sparse Attention**: `test_sparse_atten.py` includes a CLI for benchmarking `sparse_atten_func`. It covers specific patterns like sink tokens and evaluates the impact of quantization (NVFP4/FP8) on performance.
*   **FP4 Indexer**: `test_fp4_indexer.py` measures the TFLOPS of the block-score computation kernels, sweeping through different FP4 formats and scale layouts.
*   **End-to-End Flow**: The `example.py` script provides an NVTX-instrumented flow, allowing developers to capture detailed Nsight Systems profiles of the `SparseDecodePagedAttentionWrapper` and CSR metadata building [python/fmha_sm100/cute/example.py:4-30]().

**CuTe-DSL Benchmarking Flow**
```mermaid
graph LR
    subgraph "Input Generation"
        IG1["make_sink_q2k"]
        IG2["build_k2q_csr"]
    end

    subgraph "Execution"
        EX1["sparse_atten_func"]
        EX2["SparseDecodePagedAttentionWrapper.run"]
    end

    subgraph "Profiling"
        P1["NVTX Ranges"]
        P2["bench_gpu_time"]
    end

    IG1 --> IG2
    IG2 --> EX1
    EX1 --> P1
    EX2 --> P1
    P1 --> P2
```
Sources: [python/fmha_sm100/cute/example.py:124-129](), [python/fmha_sm100/cute/example.py:139-184](), [python/fmha_sm100/bench_utils.py:23-32]().

For details on profiling and specialized CuTe-DSL benchmarks, see **[CuTe-DSL Benchmarks: Sparse Attention and FP4 Indexer](#5.2)**.

---
Sources: [benchmarks/bench_sparse_attention_ops.py:1-22](), [python/fmha_sm100/cute/example.py:1-30](), [python/fmha_sm100/bench_utils.py:1-20]().

---

# Page: bench_sparse_attention_ops.py: Full Sweep Benchmark

# bench_sparse_attention_ops.py: Full Sweep Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_sparse_attention_ops.py](benchmarks/bench_sparse_attention_ops.py)
- [python/fmha_sm100/bench_utils.py](python/fmha_sm100/bench_utils.py)
- [python/fmha_sm100/cute/example.py](python/fmha_sm100/cute/example.py)

</details>



The `bench_sparse_attention_ops.py` script is the primary performance evaluation tool for the MiniMax Sparse Attention (MSA) library on NVIDIA Blackwell (SM100) GPUs [benchmarks/bench_sparse_attention_ops.py:5-11](). It provides a comprehensive sweep of attention kernels, including dense, paged, and block-sparse variants across various data types (BF16, FP8, and NVFP4) [benchmarks/bench_sparse_attention_ops.py:13-22]().

## Purpose and Scope

The benchmark is designed to mirror the section layout and table format of reference implementations to allow for direct row-for-row performance comparisons [benchmarks/bench_sparse_attention_ops.py:7-9](). It exercises the public `fmha_sm100` API for dense and paged paths, and the specialized `cute` subdirectory API for NVFP4 sparse paths [benchmarks/bench_sparse_attention_ops.py:9-11](), [benchmarks/bench_sparse_attention_ops.py:35-37]().

### Key Performance Metrics
*   **TFLOPS**: Computed based on actual per-batch sequence lengths and head dimensions [python/fmha_sm100/bench_utils.py:115-133]().
*   **GB/s**: Measured memory bandwidth utilization.
*   **MFU/MBU**: Model Flops Utilization or Memory Bandwidth Utilization, relative to hardware peaks [benchmarks/bench_sparse_attention_ops.py:53-54]().
*   **Split Speedup**: Predicted speedup from using Split-KV partitioning [benchmarks/bench_sparse_attention_ops.py:114]().

## Benchmark Execution Flow

The script orchestrates the benchmarking process by initializing tensors, planning work partitioning, and measuring execution time using CUDA events with L2 cache flushing [python/fmha_sm100/bench_utils.py:23-47]().

### Data Flow and Code Entity Mapping

The following diagram illustrates how the benchmark script interacts with the core MSA components to execute a performance sweep.

**Benchmark Data Flow**
```mermaid
graph TD
    A["bench_sparse_attention_ops.py"] -- "calls" --> B["fmha_sm100_plan"]
    A -- "calls" --> C["fmha_sm100"]
    A -- "calls" --> D["bench_gpu_time"]
    D -- "records" --> E["torch.cuda.Event"]
    D -- "flushes" --> F["L2 Cache Buffer"]
    B -- "returns" --> G["PlanInfo (Split-KV, Tiles)"]
    G -- "passed to" --> C
    C -- "dispatches" --> H["JIT Compiled Kernels"]
    
    subgraph "Natural Language Space"
    A
    end
    
    subgraph "Code Entity Space"
    B["fmha_sm100_plan() [python/fmha_sm100/__init__.py]"]
    C["fmha_sm100() [python/fmha_sm100/__init__.py]"]
    D["bench_gpu_time() [python/fmha_sm100/bench_utils.py]"]
    H["CUDA FMHA Kernels [csrc/fmha_sm100_inst.jinja]"]
    end
```
**Sources:** [benchmarks/bench_sparse_attention_ops.py:41-42](), [python/fmha_sm100/bench_utils.py:23-32](), [benchmarks/bench_sparse_attention_ops.py:172-176]()

## Configuration Flags

### Section Selection (`--sections`)
Users can run specific subsets of the benchmark sweep [benchmarks/bench_sparse_attention_ops.py:13-19]():
*   `prefill`: Ragged dense, causal attention with TP1/TP2/TP4 configurations.
*   `paged_prefill`: Paged dense attention using page-table indirection.
*   `sparse_prefill`: Sparse paged attention targeting the first top-K pages.
*   `decode`: Ragged dense batch decoding.
*   `paged_decode`: Paged dense batch decoding.
*   `sparse_decode`: Paired rows of paged dense and sparse paged attention.

### Data Types (`--dtype`)
Supported types include:
*   `bf16`: Standard BFloat16 precision.
*   `fp8`: E4M3/E5M2 8-bit floating point.
*   `nvfp4`: NVIDIA 4-bit floating point (specifically for sparse KV paths) [benchmarks/bench_sparse_attention_ops.py:53](), [benchmarks/bench_sparse_attention_ops.py:150-156]().

### Output Modes (`--output_mode`)
*   `o`: Standard output (O tensor).
*   `maxscore`: Benchmarks the `maxscore` output path used for block selection [benchmarks/bench_sparse_attention_ops.py:183-188]().
*   `full`: Benchmarks both standard output and metadata.

## Core Implementation Details

### Benchmarking Logic (`bench_gpu_time`)
The `bench_gpu_time` function ensures accurate measurements by [python/fmha_sm100/bench_utils.py:23-112]():
1.  **Warmup**: Executing the kernel for a target duration (`dry_run_time_ms`) or iteration count [python/fmha_sm100/bench_utils.py:92-98]().
2.  **L2 Flushing**: Optionally zeroing a buffer twice the size of the L2 cache between iterations to simulate cold-cache performance [python/fmha_sm100/bench_utils.py:61-69]().
3.  **Measurement**: Recording per-iteration times using `torch.cuda.Event` [python/fmha_sm100/bench_utils.py:101-112]().

### NVFP4 Sparse Backend
For NVFP4 benchmarks, the script lazily loads specialized components from the `cute` stack [benchmarks/bench_sparse_attention_ops.py:45-50]():
*   `sparse_atten_nvfp4_kv_func`: The primary CuTe-DSL entry point for 4-bit KV attention.
*   `build_k2q_csr`: Utility to construct the CSR metadata required by sparse kernels.
*   `quantize_kv_bf16_to_nvfp4_128x4`: Helper to prepare 4-bit quantized KV tensors.

**NVFP4 Sparse Benchmarking Components**
```mermaid
graph LR
    subgraph "bench_sparse_attention_ops.py"
    A["_load_nvfp4_backend()"]
    end
    
    subgraph "CuTe-DSL Stack"
    B["sparse_atten_nvfp4_kv_func [python/fmha_sm100/cute/interface.py]"]
    C["build_k2q_csr [python/fmha_sm100/cute/sparse_index_utils.py]"]
    D["quantize_kv_bf16_to_nvfp4_128x4 [python/fmha_sm100/cute/quantize.py]"]
    end
    
    A --> B
    A --> C
    A --> D
```
**Sources:** [benchmarks/bench_sparse_attention_ops.py:45-50](), [python/fmha_sm100/cute/example.py:8-12]()

## Output Format

The benchmark produces dual-format output:
1.  **Console**: A fixed-width, right-aligned table for human readability [benchmarks/bench_sparse_attention_ops.py:74-88]().
2.  **TSV (Tab-Separated Values)**: A machine-readable format for automated analysis, written to the file specified by `--csv_file` [benchmarks/bench_sparse_attention_ops.py:95-98]().

### Column Definitions
| Column | Description |
| :--- | :--- |
| `lat(ms)` | Mean execution time in milliseconds [benchmarks/bench_sparse_attention_ops.py:82](). |
| `std(ms)` | Standard deviation of execution time [benchmarks/bench_sparse_attention_ops.py:83](). |
| `TFLOPs` | Tera-operations per second [benchmarks/bench_sparse_attention_ops.py:84](). |
| `MFU/MBU` | Efficiency relative to peak hardware specs [benchmarks/bench_sparse_attention_ops.py:86](). |

**Sources:** [benchmarks/bench_sparse_attention_ops.py:74-91](), [python/fmha_sm100/bench_utils.py:115-133]()

---

# Page: CuTe-DSL Benchmarks: Sparse Attention and FP4 Indexer

# CuTe-DSL Benchmarks: Sparse Attention and FP4 Indexer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_sparse_attention_ops.py](benchmarks/bench_sparse_attention_ops.py)
- [python/fmha_sm100/cute/example.py](python/fmha_sm100/cute/example.py)
- [python/fmha_sm100/cute/test_fp4_indexer.py](python/fmha_sm100/cute/test_fp4_indexer.py)
- [python/fmha_sm100/cute/test_sparse_atten.py](python/fmha_sm100/cute/test_sparse_atten.py)

</details>



This page details the benchmarking infrastructure for the CuTe-DSL stack within the MSA library. It focuses on the specialized performance evaluation of block-sparse prefill, paged decode, and the hardware-accelerated FP4 indexer on SM100 architecture.

## Overview of Benchmarking Scripts

The benchmarking suite is divided into three primary entry points:
1.  **`test_sparse_atten.py`**: A combined test and benchmark harness for the `sparse_atten_func` interface, covering sparse prefill, paged KV, and quantized (FP8/NVFP4) attention paths [python/fmha_sm100/cute/test_sparse_atten.py:4-16]().
2.  **`test_fp4_indexer.py`**: Dedicated performance and correctness sweep for the FP4 block-score indexer, measuring TFLOPS across various scale layouts and sequence lengths [python/fmha_sm100/cute/test_fp4_indexer.py:12-20]().
3.  **`bench_sparse_attention_ops.py`**: A high-level sweep script that compares the CuTe-DSL stack against the `csrc` JIT stack, providing TFLOPS, MFU/MBU, and memory bandwidth (GB/s) metrics [benchmarks/bench_sparse_attention_ops.py:5-22]().

## Sparse Attention Benchmarks (`test_sparse_atten.py`)

This script evaluates the `sparse_atten_func` and `sparse_atten_nvfp4_kv_func` interfaces. It supports benchmarking ad-hoc configurations or predefined "customer cases" representing realistic long-context workloads [python/fmha_sm100/cute/test_sparse_atten.py:89-117]().

### Key Features
*   **Pattern Generation**: Supports `SINK` (fixed first/last blocks) and `UNIFORM` (random) block-sparse patterns [python/fmha_sm100/cute/test_sparse_atten.py:77-81]().
*   **DType Sweeps**: Benchmarks BF16, FP8, and NVFP4 (4-bit KV) kernels [python/fmha_sm100/cute/test_sparse_atten.py:31-31]().
*   **NVTX Instrumentation**: Includes detailed ranges for `prepare_schedule`, `build_k2q_csr`, and the kernel execution itself for Nsight Systems profiling [python/fmha_sm100/cute/test_sparse_atten.py:64-75]().

### System Flow: Sparse Attention Benchmark
The following diagram maps the benchmark execution flow to the underlying code entities.

| Entity | Role |
| :--- | :--- |
| `generate_test_data` | Creates synthetic Q, K, V and the `q2k_indices` block map [python/fmha_sm100/cute/test_sparse_atten.py:142-156](). |
| `build_k2q_csr` | Converts Query-to-Key indices into the CSR format required by the GPU scheduler [python/fmha_sm100/cute/test_sparse_atten.py:32-32](). |
| `prepare_sparse_fwd_schedule_and_split` | Computes the CTA-to-tile mapping and Split-KV decisions [python/fmha_sm100/cute/test_sparse_atten.py:33-35](). |
| `sparse_atten_func` | The primary CuTe-DSL entry point for executing the sparse kernel [python/fmha_sm100/cute/test_sparse_atten.py:31-31](). |

```mermaid
graph TD
    subgraph "Benchmark Initialization"
        A["test_sparse_atten.py"] --> B["generate_test_data()"]
        B --> C["q2k_indices [B, H, SQ, TopK]"]
    end

    subgraph "Execution Pipeline"
        C --> D["build_k2q_csr()"]
        D --> E["k2q_row_ptr / k2q_q_indices"]
        E --> F["prepare_sparse_fwd_schedule_and_split()"]
        F --> G["tile_scheduler_metadata"]
        G --> H["sparse_atten_func()"]
    end

    subgraph "Kernel Execution"
        H --> I["SparseAttentionForwardSm100"]
    end
```
**Sources:** [python/fmha_sm100/cute/test_sparse_atten.py:31-35](), [python/fmha_sm100/cute/test_sparse_atten.py:142-156]().

## FP4 Indexer Benchmarks (`test_fp4_indexer.py`)

The FP4 Indexer is a specialized SM100 kernel that computes block-level attention scores using 4-bit quantized KV cache. Benchmarking focuses on the throughput of the `fp4_indexer_block_scores` entrypoint [python/fmha_sm100/cute/test_fp4_indexer.py:12-13]().

### Benchmark Configurations
The suite includes several "decode" and "prefill" scenarios with varying sequence lengths and batch sizes [python/fmha_sm100/cute/test_fp4_indexer.py:75-132]():
*   **Prefill**: Large $Q$ and $K$ lengths (e.g., 8k/64k) to saturate the MMA units.
*   **Decode**: Small $Q$ length (typically 8) with large $K$ lengths, simulating the "proxy" phase of a sparse attention pipeline.
*   **Skewed Batches**: Scenarios like `decode_1x4x` where one request in the batch has significantly more KV tokens than others, testing the scheduler's load balancing [python/fmha_sm100/cute/test_fp4_indexer.py:125-131]().

### Data Flow and Scale Reordering
The indexer requires specific scale layouts for optimal performance. The benchmark exercises the `fp4_indexer_reorder_scales_for_mma_cute` utility to convert public scale layouts into the `preordered_mma` format required by the hardware [python/fmha_sm100/cute/test_fp4_indexer.py:18-19]().

```mermaid
graph LR
    subgraph "Input Space"
        Q["Q (FP8/BF16)"]
        K["K (NVFP4)"]
        S["Public Scales"]
    end

    subgraph "Indexer Setup"
        S --> R["fp4_indexer_reorder_scales_for_mma_cute()"]
        R --> RS["Preordered Scales"]
    end

    subgraph "Core Operation"
        Q --> IDX["fp4_indexer_block_scores()"]
        K --> IDX
        RS --> IDX
        IDX --> OUT["Block Scores [B, H, SQ, NumBlocks]"]
    end
```
**Sources:** [python/fmha_sm100/cute/test_fp4_indexer.py:12-20](), [python/fmha_sm100/cute/test_fp4_indexer.py:153-167]().

## Full Sweep Benchmarks (`bench_sparse_attention_ops.py`)

This script provides a comparative analysis of different attention modes. It calculates TFLOPS and MFU/MBU (Model Bandwidth Utilization) based on theoretical peak performance of the SM100 [benchmarks/bench_sparse_attention_ops.py:52-54]().

### Measured Metrics
| Metric | Calculation Basis |
| :--- | :--- |
| **TFLOPS** | Standard $8 \cdot B \cdot S_q \cdot S_k \cdot H \cdot D$ for dense; adjusted for sparsity in sparse modes [benchmarks/bench_sparse_attention_ops.py:41-41](). |
| **GB/s** | Memory traffic for Q, K, V, and O tensors. NVFP4 calculations include scale metadata [benchmarks/bench_sparse_attention_ops.py:150-155](). |
| **MFU/MBU** | Ratio of achieved performance to hardware peaks (e.g., 4500 TFLOPS for FP8) [benchmarks/bench_sparse_attention_ops.py:53-54](). |

### Sections and Coverage
*   **`prefill`**: Ragged dense, causal attention [benchmarks/bench_sparse_attention_ops.py:14-14]().
*   **`sparse_prefill`**: Sparse paged attention using Top-K pages [benchmarks/bench_sparse_attention_ops.py:16-16]().
*   **`decode` / `paged_decode`**: Batch decode performance measuring memory bound efficiency [benchmarks/bench_sparse_attention_ops.py:17-18]().

**Sources:** [benchmarks/bench_sparse_attention_ops.py:13-22](), [benchmarks/bench_sparse_attention_ops.py:150-155]().

## End-to-End Profiling (`example.py`)

The `example.py` script provides a template for Nsight Systems profiling of the CuTe-DSL stack. It demonstrates two major flows:
1.  **Sparse Prefill**: Building CSR metadata via `SparseK2qCsrBuilderSm100` and executing `sparse_atten_func` [python/fmha_sm100/cute/example.py:8-11]().
2.  **Paged FP8 Decode**: Using the `SparseDecodePagedAttentionWrapper` to manage the plan-and-run lifecycle [python/fmha_sm100/cute/example.py:13-17]().

### Profiling Command
The script is designed to be run with the Nsight profiler, using `cudaProfilerApi` to capture only the relevant iterations [python/fmha_sm100/cute/example.py:21-29]():
```bash
nsys profile --trace=cuda,nvtx --capture-range=cudaProfilerApi \
  --stop-on-range-end=true -o sparse_profile \
  python example.py --case ulysses384k --warmup 2 --iters 1 --profile
```

**Sources:** [python/fmha_sm100/cute/example.py:1-30](), [python/fmha_sm100/cute/example.py:42-43]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [python/fmha_sm100/api.py](python/fmha_sm100/api.py)
- [python/fmha_sm100/csrc/fmha_sm100_inst.jinja](python/fmha_sm100/csrc/fmha_sm100_inst.jinja)
- [python/fmha_sm100/csrc/fmha_sm100_params.h](python/fmha_sm100/csrc/fmha_sm100_params.h)
- [python/fmha_sm100/csrc/fmha_sm100_reduction.cu](python/fmha_sm100/csrc/fmha_sm100_reduction.cu)
- [python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja](python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja)
- [python/fmha_sm100/csrc/include/sm100_fmha_fwd_kernel_tma_warpspecialized.hpp](python/fmha_sm100/csrc/include/sm100_fmha_fwd_kernel_tma_warpspecialized.hpp)
- [python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp](python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp)
- [python/fmha_sm100/csrc/sparse_topk_select.cu](python/fmha_sm100/csrc/sparse_topk_select.cu)
- [python/fmha_sm100/cute/src/common/tile_scheduler.py](python/fmha_sm100/cute/src/common/tile_scheduler.py)
- [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py](python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py)
- [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py](python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py)
- [python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/build_decode_schedule.cu](python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/build_decode_schedule.cu)
- [python/fmha_sm100/cute/src/sm100/fwd_decode/tile_scheduler.py](python/fmha_sm100/cute/src/sm100/fwd_decode/tile_scheduler.py)
- [python/fmha_sm100/jit.py](python/fmha_sm100/jit.py)
- [python/fmha_sm100/sparse.py](python/fmha_sm100/sparse.py)
- [scripts/warmup_fmha_sm100.py](scripts/warmup_fmha_sm100.py)

</details>



This page provides definitions for codebase-specific terms, hardware concepts, and data formats used within the MiniMax Sparse Attention (MSA) library. It serves as a technical reference for onboarding engineers to navigate the dual-stack architecture (csrc JIT and CuTe-DSL).

## Core Concepts

### csrc JIT Stack
The JIT-compiled stack focused on dense FMHA and the `sparse_topk_select` indexer. It uses Jinja2 templates to generate C++/CUDA source code at runtime, which is then compiled using `nvcc` and `ninja` [python/fmha_sm100/jit.py:12-22]().

### CuTe-DSL Stack
A stack built using the NVIDIA CuTe Domain Specific Language (via `nvidia-cutlass-dsl`). It implements block-sparse attention kernels for prefill and decode, supporting advanced quantization formats like NVFP4 and FP4 [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py:4-14]().

### Proxy-to-Sparse Pipeline
A two-stage execution flow:
1.  **Proxy Pass**: A dense attention pass on a low-dimension "proxy" slice of Query/Key to compute block-level scores (`max_score`) [README.md:78-90]().
2.  **Sparse Pass**: Uses the top-K selected indices from the proxy pass to perform full-dimension attention only on relevant KV blocks [README.md:97-108]().

---

## Hardware & Compilation Terms

| Term | Definition | Code Reference |
|:---|:---|:---|
| **SM100** | NVIDIA Blackwell architecture (SM10.0). The primary target for MSA kernels. | [README.md:28-29]() |
| **TMEM** | Transactional Memory. A Blackwell-specific hardware memory used for storing intermediate attention results (S and O matrices) during MMA operations. | [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:145-161]() |
| **TMA** | Tensor Memory Accelerator. Hardware unit for asynchronous multidimensional data movement between Global Memory and Shared Memory/TMEM. | [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:40-53]() |
| **JIT Cache** | Directory where compiled `.so` variants are stored (typically `~/.cache/minfer/fmha_sm100`). | [python/fmha_sm100/jit.py:24-39]() |
| **Warp Specialization** | A design pattern where different warps within a CTA are assigned specific roles (e.g., Load, MMA, Softmax, Epilogue) to maximize hardware utilization. | [python/fmha_sm100/csrc/include/sm100_fmha_fwd_kernel_tma_warpspecialized.hpp:53-74]() |

**Sources:** [README.md](), [python/fmha_sm100/jit.py](), [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py](), [python/fmha_sm100/csrc/include/sm100_fmha_fwd_kernel_tma_warpspecialized.hpp]()

---

## Data Formats & Metadata

### CSR (Compressed Sparse Row)
The CuTe-DSL stack uses CSR metadata to represent block-sparse patterns.
*   `k2q_row_ptr`: Pointers into the indices array for each KV block.
*   `k2q_q_indices`: The indices of Q blocks that attend to a specific KV block.

### NVFP4 / FP4
4-bit floating point formats used for KV cache compression.
*   **NVFP4**: NVIDIA's 4-bit format, often requiring specific dequantization logic in the MMA pipeline [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py:74-77]().
*   **128x4 Tiled Layout**: A specific memory layout for scales used in Blackwell 4-bit quantization [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd_nvfp4_kv.py:11-12]().

### Pack Factor
A technique to optimize Grouped Query Attention (GQA) by packing multiple Query heads into a single hardware coordinate when the Q-to-KV ratio is high [python/fmha_sm100/api.py:110-120]().

---

## Software Entities & Scheduling

### Tile Schedulers
Components responsible for mapping hardware CTAs to logical work tiles (batch, head, sequence-block).

*   **Static Scheduler**: Fixed grid-stride assignment.
*   **CLC (Cluster Launch Control)**: Hardware-assisted dynamic scheduling for SM100, using an asynchronous pipeline to fetch the next work tile [python/fmha_sm100/cute/src/common/tile_scheduler.py:35-48]().
*   **Split-KV**: A scheduling mode where the KV sequence is split across multiple CTAs, requiring a final reduction step to merge partial results [python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp:23-32]().

### Diagram: Execution Pipeline to Code Entities
This diagram maps the conceptual "Proxy-to-Sparse" flow to the specific classes and functions in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["1. Plan Dense Proxy"]
        B["2. Run Dense Proxy"]
        C["3. Select Top-K"]
        D["4. Plan Sparse Attention"]
        E["5. Run Sparse Attention"]
    end

    subgraph "Code Entity Space"
        A --> FA["fmha_sm100_plan() [python/fmha_sm100/api.py]"]
        B --> FB["fmha_sm100() [python/fmha_sm100/api.py]"]
        C --> FC["sparse_topk_select() [python/fmha_sm100/api.py]"]
        D --> FD["fmha_sm100_plan(kv_block_num=topk)"]
        E --> FE["sparse_fmha() [python/fmha_sm100/sparse_fmha_adapter.py]"]
        
        FB -.-> JIT["FMHAVariantRun [python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja]"]
        FE -.-> DSL["SparseAttentionForwardSm100 [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py]"]
    end
```
**Sources:** [python/fmha_sm100/api.py](), [python/fmha_sm100/sparse_fmha_adapter.py](), [python/fmha_sm100/csrc/fmha_sm100_variant_run.cu.jinja](), [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py]()

---

## Internal Components Reference

| Entity | Role | File Pointer |
|:---|:---|:---|
| `FMHAVariantManager` | Manages Jinja2 template rendering and Ninja build process for the csrc stack. | [python/fmha_sm100/jit.py:104]() |
| `Sm100FmhaReductionKernel` | CUDA kernel for merging Split-KV partials (O and LSE). | [python/fmha_sm100/csrc/include/sm100_fmha_reduction.hpp:32]() |
| `build_decode_schedule` | GPU kernel that computes the work partition for paged decode. | [python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/build_decode_schedule.cu:98]() |
| `ClcState` | Manages hardware CLC response buffers and mbarrier synchronization. | [python/fmha_sm100/cute/src/common/tile_scheduler.py:35]() |
| `SoftmaxSm100` | DSL-based implementation of the online softmax algorithm for Blackwell. | [python/fmha_sm100/cute/src/sm100/fwd/atten_fwd.py:34]() |

### Diagram: Tile Scheduling Data Flow
How the system decides which CTA processes which block of data.

```mermaid
graph LR
    subgraph "Input Metadata"
        SEQ["seqused_k [int32]"]
        Q_LEN["qo_segment_lens [int32]"]
    end

    subgraph "Scheduling Logic"
        SCHED["build_decode_schedule_gpu_kernel [build_decode_schedule.cu]"]
        LPT["SingleTileLPTScheduler [tile_scheduler.py]"]
    end

    subgraph "Output Work Info"
        TILE["WorkTileInfo (block, head, batch, split)"]
        PARAM["FMHACutlassSM100Params [fmha_sm100_params.h]"]
    end

    SEQ --> SCHED
    Q_LEN --> LPT
    SCHED --> TILE
    LPT --> TILE
    TILE --> PARAM
```
**Sources:** [python/fmha_sm100/cute/src/sm100/fwd_decode/build_decode_schedule/build_decode_schedule.cu](), [python/fmha_sm100/cute/src/common/tile_scheduler.py](), [python/fmha_sm100/csrc/fmha_sm100_params.h]()