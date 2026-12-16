<!-- source: DeepWiki mcp.deepwiki.com · repo mirage-project/mirage · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.md](README.md)
- [demo/demo_chameleon_attn.py](demo/demo_chameleon_attn.py)
- [demo/demo_group_query_attention.py](demo/demo_group_query_attention.py)
- [demo/demo_llama3-8b.py](demo/demo_llama3-8b.py)
- [include/mirage/kernel/graph.h](include/mirage/kernel/graph.h)
- [python/cython_setup.py](python/cython_setup.py)
- [python/mirage/__init__.py](python/mirage/__init__.py)
- [python/mirage/_cython/CCore.pxd](python/mirage/_cython/CCore.pxd)
- [python/mirage/_cython/core.pyx](python/mirage/_cython/core.pyx)
- [python/mirage/kernel.py](python/mirage/kernel.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

Mirage is a multi-level superoptimizer and runtime system that automatically transforms Large Language Model (LLM) inference and tensor algebra into high-performance GPU code. The system operates across multiple levels of abstraction, from high-level Python APIs down to architecture-specific CUDA kernels, enabling both full-model megakernel compilation and fine-grained operator superoptimization.

This document provides an architectural overview of the Mirage system, its core components, and execution models. For detailed installation instructions, see [Installation Guide](#1.1).

**Sources:** [README.md:12-14](), [python/mirage/kernel.py:208-219](), [python/cython_setup.py:72-74]()

## What is Mirage?

Mirage Persistent Kernel (MPK) is a compiler and runtime that transforms LLM inference workloads into optimized GPU kernels through two complementary approaches:

1. **PersistentKernel**: Compiles entire LLM models into a single persistent megakernel—a fused GPU kernel that performs all necessary computation and communication within a single kernel launch [README.md:14-15]().
2. **Graph API (KNGraph/TBGraph)**: Provides multi-level superoptimization for individual computational kernels at both device-level (`KNGraph`) and threadblock-level (`TBGraph`) abstractions [python/mirage/kernel.py:208-219](), [python/mirage/__init__.py:69-74]().

The system achieves 1.2× to 6.7× latency reduction for LLM inference through end-to-end GPU fusion, task-graph-based execution, and architecture-specific optimizations for NVIDIA Ampere, Hopper, and Blackwell GPUs [README.md:14-15]().

**Sources:** [README.md:12-15](), [python/mirage/kernel.py:208-219](), [python/mirage/__init__.py:64-74]()

## System Architecture

The following diagram maps the high-level system architecture to specific code entities and files.

### System Components and Code Mapping
```mermaid
graph TB
    subgraph "Python Frontend (mirage/python)"
        PK_API["PersistentKernel<br/>(python/mirage/mpk/persistent_kernel.py)"]
        KN_API["KNGraph<br/>(python/mirage/kernel.py)"]
        TB_API["TBGraph<br/>(python/mirage/threadblock.py)"]
    end
    
    subgraph "Cython Bridge & C++ Core"
        CY_CORE["core.pyx<br/>(python/mirage/_cython/core.pyx)"]
        CPP_KN["CyKNGraph<br/>(python/mirage/__init__.py:65)"]
        CPP_TB["CyTBGraph<br/>(python/mirage/__init__.py:72)"]
    end
    
    subgraph "Native Libraries & Superoptimization"
        SUBEXPR["libabstract_subexpr.so<br/>(python/mirage/__init__.py:34)"]
        VERIFIER["libformal_verifier.so<br/>(python/mirage/__init__.py:35)"]
        Z3["libz3.so<br/>(python/mirage/__init__.py:12)"]
    end
    
    subgraph "Compilation & Runtime"
        TRANS["Transpiler<br/>(src/transpiler/)"]
        LAUNCHER["mirage_runtime<br/>(setup.py:111)"]
    end
    
    PK_API --> CY_CORE
    KN_API --> CY_CORE
    TB_API --> CY_CORE
    
    CY_CORE --> CPP_KN
    CY_CORE --> CPP_TB
    
    CPP_KN --> SUBEXPR
    CPP_KN --> VERIFIER
    VERIFIER --> Z3
    
    CPP_KN --> TRANS
    TRANS --> LAUNCHER
```

**Sources:** [python/mirage/__init__.py:1-81](), [setup.py:83-142](), [python/mirage/kernel.py:208-219](), [python/mirage/mpk/persistent_kernel.py:1-50]()

## Core Components

The following table describes the key components in the Mirage system:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **PersistentKernel** | Main Python API for defining and compiling LLM models into megakernels | `python/mirage/mpk/persistent_kernel.py` |
| **KNGraph** | Kernel-level graph representation for device memory operations | `python/mirage/kernel.py`, `include/mirage/kernel/graph.h` |
| **TBGraph** | Threadblock-level graph for shared memory operations | `python/mirage/threadblock.py`, `include/mirage/threadblock/graph.h` |
| **Transpiler** | Converts computational graphs to optimized CUDA source code | `src/transpiler/` |
| **Superoptimizer** | Searches for optimal graph transformations using formal verification | `src/search/`, `python/mirage/__init__.py:34-37` |
| **Model Registry** | Infrastructure for defining LLM architectures (Qwen, Llama, etc.) | `python/mirage/mpk/models/` |

**Sources:** [python/mirage/__init__.py:34-46](), [python/mirage/kernel.py:208-219](), [README.md:47-59](), [include/mirage/kernel/graph.h:29-36]()

## Execution Modes

Mirage provides two primary execution strategies that share the same underlying transpilation and runtime infrastructure:

### Mode 1: Full Model Megakernel (PersistentKernel)
This mode compiles entire LLM models into a single persistent GPU kernel to minimize launch overhead [README.md:14-15]().
- **Workflow**: Users instantiate `mi.PersistentKernel`, attach inputs/weights, define the computation graph (e.g., `rmsnorm_linear_layer`), and call `compile()` [README.md:47-107]().
- **Resource Management**: Requires manual SM allocation via `num_workers` and `num_local_schedulers` [README.md:53-55]().

### Mode 2: Subgraph Superoptimization
This mode optimizes individual operations or subgraphs using a search-based approach to find mathematically equivalent but higher-performance implementations [demo/demo_group_query_attention.py:17]().
- **Workflow**: A `KNGraph` is defined with inputs and operators, and `superoptimize()` is called to search the implementation space [demo/demo_group_query_attention.py:7-18]().
- **Verification**: Uses Z3-based formal verification to ensure mathematical equivalence of discovered graphs [python/mirage/__init__.py:11-13](), [setup.py:34]().

### Workflow Mapping
```mermaid
graph LR
    subgraph "Frontend APIs"
        PK_API["PersistentKernel API<br/>(README.md:50)"]
        KN_API["KNGraph API<br/>(demo/demo_llama3-8b.py:16)"]
    end
    
    subgraph "Optimization Engine"
        SUPEROPT["superoptimize()<br/>(python/mirage/kernel.py:230)"]
        SEARCH["Abstract Subexpression Search<br/>(src/search/abstract_expr/)"]
    end
    
    subgraph "Code Generation"
        TRANS["Transpiler<br/>(src/transpiler/)"]
        NVCC["NVCC Compiler<br/>(setup.py:36)"]
    end
    
    PK_API --> TRANS
    KN_API --> SUPEROPT
    SUPEROPT --> SEARCH
    SEARCH --> TRANS
    TRANS --> NVCC
    NVCC --> RUNTIME["GPU Runtime Execution"]
```

**Sources:** [README.md:47-108](), [demo/demo_group_query_attention.py:7-18](), [setup.py:36-50](), [python/mirage/kernel.py:208-219]()

## Hardware & Backend Support

Mirage is primarily optimized for NVIDIA GPUs but supports multiple backends via its build system [setup.py:57-81]().

| Backend | Flag | Features |
|--------------|-------------------|--------------|
| **CUDA** | `USE_CUDA` | Primary backend; supports Ampere, Hopper, and Blackwell [setup.py:73-75](). |
| **NKI** | `USE_NKI` | AWS Trainium support [setup.py:76-78](). |
| **Triton** | N/A | Alternative transpiler target for GPU execution [README.md:31-33](). |

The build system integrates **Rust** for the abstract subexpression search and **Z3** for formal verification [setup.py:147-178](), [python/mirage/__init__.py:11-13]().

**Sources:** [setup.py:57-81](), [setup.py:147-178](), [python/mirage/__init__.py:1-38]()

## Multi-GPU Support

Mirage supports multi-GPU execution using **NVSHMEM** for remote memory access and **MPI** for orchestration [README.md:60-61]().
- **Tensors**: Tensors can be designated as `cuda_tensor` or `nvshmem_tensor` (required for remote access, e.g., all-reduce) [README.md:76-81]().
- **Configuration**: `world_size` and `mpi_rank` are used to initialize the distributed runtime [README.md:60-61]().

**Sources:** [README.md:50-81](), [setup.py:57-81]()

## Getting Started

To begin using Mirage, refer to the following resources:

- **Installation**: See the [Installation Guide](#1.1) for setup instructions including Rust, CUDA, and Z3 dependencies.
- **Demos**: Explore optimized implementations for Qwen3 and Llama models in the `demo/` directory [README.md:29-39](), [demo/demo_llama3-8b.py:1-73]().
- **API Reference**: Detailed documentation on `KNGraph` and `TBGraph` can be found in the [Graph API System](#2) section.

**Sources:** [README.md:16-45](), [demo/demo_group_query_attention.py:1-46]()

---

