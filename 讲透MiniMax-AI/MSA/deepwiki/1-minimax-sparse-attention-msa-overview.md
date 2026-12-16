<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MSA · page 1 MiniMax Sparse Attention (MSA) — Overview · fetched 2026-12-14 -->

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

