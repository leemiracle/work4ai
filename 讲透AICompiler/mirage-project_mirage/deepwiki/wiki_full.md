# Page: Overview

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

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/helpers/install_dependencies.sh](.github/workflows/helpers/install_dependencies.sh)
- [.github/workflows/helpers/install_dependencies_manylinux.sh](.github/workflows/helpers/install_dependencies_manylinux.sh)
- [.github/workflows/pypi-deploy.yml](.github/workflows/pypi-deploy.yml)
- [.github/workflows/release-wheels.yml](.github/workflows/release-wheels.yml)
- [.github/workflows/shell-check.yml](.github/workflows/shell-check.yml)
- [.gitignore](.gitignore)
- [INSTALL.md](INSTALL.md)
- [MANIFEST.in](MANIFEST.in)
- [config.cmake](config.cmake)
- [demo/qwen3/demo_modal.py](demo/qwen3/demo_modal.py)
- [docker-build/Dockerfile](docker-build/Dockerfile)
- [docker-build/build_wheel.sh](docker-build/build_wheel.sh)
- [docker/run_docker.sh](docker/run_docker.sh)
- [python/cython_setup.py](python/cython_setup.py)
- [python/mirage/__init__.py](python/mirage/__init__.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing Mirage, a multi-level superoptimizer for tensor algebra that optimizes deep learning inference workloads. It covers all supported installation methods, system requirements, and troubleshooting procedures.

For information about using Mirage APIs after installation, see **2. Graph API System**. For development and building from source, see **6. Build System and Development**.

## Overview

Mirage supports multiple installation methods to accommodate different use cases and environments:

"Mirage Installation Architecture"
```mermaid
graph TB
    subgraph "Installation_Methods"
        PyPI["PyPI Package<br/>pip install mirage-project"]
        Wheels["Pre-built Wheels<br/>GitHub Releases"]
        Source["Source Build<br/>git clone + pip install"]
        Docker["Docker Images<br/>mlso/mirage"]
        Modal["Modal Cloud<br/>GPU deployment"]
    end
    
    subgraph "System_Requirements"
        CUDA["CUDA 11.0+<br/>CUDNN 8.0+"]
        Python["Python 3.10+"]
        CMake["CMake 3.24+"]
        Rust["Rust/Cargo"]
        Z3["Z3 Solver 4.16"]
    end
    
    subgraph "Build_Components"
        CythonExt["Cython Extensions<br/>mirage._cython"]
        RustLibs["Rust Libraries<br/>abstract_subexpr<br/>formal_verifier"]
        CppRuntime["C++ Runtime<br/>libmirage_runtime"]
        Dependencies["External Dependencies<br/>CUTLASS, Z3, PyTorch"]
    end
    
    PyPI --> Python
    Wheels --> Python
    Source --> CUDA
    Source --> CMake
    Source --> Rust
    Docker --> CUDA
    Modal --> CUDA
    
    Source --> CythonExt
    Source --> RustLibs
    Source --> CppRuntime
    Source --> Dependencies
```

Sources: [setup.py:1-185](), [INSTALL.md:1-97](), [requirements.txt:1-14]()

## Quick Installation

For most users, the simplest installation method is via PyPI:

```bash
pip install mirage-project
```

This installs the latest stable release with pre-compiled binaries for common configurations.

Sources: [INSTALL.md:3-6](), [setup.py:53-55]()

## System Requirements

### Hardware Requirements

| Component | Minimum Version | Notes |
|-----------|----------------|-------|
| GPU | NVIDIA GPU with Compute Capability 7.0+ | Required for CUDA backend |
| CUDA | 11.0 | CUDA 12.x recommended |
| cuDNN | 8.0 | Required for optimized kernels |

### Software Requirements

| Component | Version | Installation |
|-----------|---------|-------------|
| Python | 3.10+ | System package manager |
| CMake | 3.24+ | `pip install cmake>=3.24` [requirements.txt:1]() |
| Cython | 0.28+ | `pip install cython>=0.28` [requirements.txt:2]() |
| Rust/Cargo | Latest stable | Auto-installed by `setup.py` [setup.py:148-161]() |
| Z3 Solver | 4.16 | `pip install z3-solver==4.16` [requirements.txt:3]() |

Sources: [requirements.txt:1-4](), [INSTALL.md:18-23](), [setup.py:147-162]()

## Installation Methods

### Method 1: PyPI Package (Recommended)

```bash
pip install mirage-project
```

This method installs pre-compiled binaries and handles all dependencies automatically.

### Method 2: Pre-built Wheels

Mirage provides binary wheels for various CUDA and Python versions on the [GitHub Releases](https://github.com/mirage-project/mirage/releases) page. The naming convention includes the CUDA version (e.g., `+cu122`) and Python version (e.g., `cp310`).

```bash
# Example: CUDA 12.2, Python 3.10
pip install https://github.com/mirage-project/mirage/releases/download/v0.2.2/mirage_project-0.2.2+cu122-cp310-cp310-linux_x86_64.whl
```

Sources: [INSTALL.md:10-14](), [.github/workflows/release-wheels.yml:141-144](), [docker-build/build_wheel.sh:6-30]()

### Method 3: Source Installation

Building from source allows for custom configurations and development access.

```bash
git clone --recursive https://github.com/mirage-project/mirage
cd mirage
pip install -e . -v
```

Sources: [INSTALL.md:25-35]()

### Method 4: Docker Installation

Docker images come pre-configured with all necessary system dependencies including CUDA and cuDNN. The default CUDA version in the runtime script is 12.4.

```bash
git clone --recursive https://github.com/mirage-project/mirage
# Run the docker image
./docker/run_docker.sh mlso/mirage
```

Sources: [INSTALL.md:68-80](), [docker/run_docker.sh:1-10]()

### Method 5: Modal Cloud Deployment

[Modal](https://modal.com) provides serverless GPU infrastructure to run Mirage with minimal setup.

```bash
pip install modal
modal setup
modal run demo/qwen3/demo_modal.py
```

Sources: [INSTALL.md:87-95](), [demo/qwen3/demo_modal.py:1-25]()

## Build Process Details

The source installation follows a multi-stage build process that integrates Rust, C++, and Cython. The `setup.py` script manages the compilation of Rust libraries before invoking Cython.

"Source Build Flow and Entity Mapping"
```mermaid
graph LR
    subgraph "Dependency_Phase"
        CheckRust["Check Rust Installation<br/>cargo --version"]
        InstallRust["Install Rust<br/>rustup.rs"]
        Z3Setup["Z3 Solver<br/>z3-solver 4.16"]
    end
    
    subgraph "Rust_Compilation"
        AbstractSubexpr["libabstract_subexpr.so<br/>cargo build --release"]
        FormalVerifier["libformal_verifier.so<br/>cargo build --release"]
    end
    
    subgraph "C_Plus_Plus_Runtime"
        CMakeConfig["config.cmake"]
        MakeRuntime["Build mirage_runtime<br/>make -j"]
        LibMirage["libmirage_runtime.so"]
    end
    
    subgraph "Python_Binding"
        CythonBuild["config_cython()<br/>Cythonize .pyx"]
        PackageSetup["setuptools.setup()"]
    end
    
    CheckRust --> InstallRust
    InstallRust --> AbstractSubexpr
    InstallRust --> FormalVerifier
    
    Z3Setup --> CythonBuild
    AbstractSubexpr --> CythonBuild
    FormalVerifier --> CythonBuild
    CMakeConfig --> MakeRuntime
    MakeRuntime --> LibMirage
    
    LibMirage --> CythonBuild
    CythonBuild --> PackageSetup
```

Sources: [setup.py:83-142](), [setup.py:147-185](), [python/cython_setup.py:29-58]()

### Native Library Components

The installation produces several native libraries that are preloaded by the Python package `mirage` in its `__init__.py`:

1.  **abstract_subexpr**: Symbolic expression manipulation for superoptimization.
    *   Path: `src/search/abstract_expr/abstract_subexpr` [setup.py:170]()
2.  **formal_verifier**: Equivalence verification using Z3.
    *   Path: `src/search/verification/formal_verifier_equiv` [setup.py:182]()
3.  **mirage_runtime**: The core C++ engine for graph execution and CUDA kernel management.
    *   Linked in Cython: `libraries=["mirage_runtime", ...]` [setup.py:111]()

The Python package `mirage` uses a `preload_so` helper to load these libraries in order to ensure symbols are available for the Cython extensions [python/mirage/__init__.py:5-37]().

Sources: [setup.py:163-185](), [python/mirage/__init__.py:34-37]()

### Cython Extension Configuration

The `config_cython` function in `setup.py` dynamically generates `Extension` objects for all `.pyx` files found in `python/mirage/_cython` [setup.py:92-94](). It includes headers from `deps/cutlass`, `deps/json`, and the local `include` directory [setup.py:100-109]().

Sources: [setup.py:83-142](), [python/cython_setup.py:29-58]()

## Configuration Options

### Backend Selection

The build system determines the target architecture via `config.cmake` [setup.py:57-81](). The `get_backend_macros` function parses this file to set appropriate compiler defines:

| Macro | CMake Variable | Purpose |
|-------|----------------|---------|
| `MIRAGE_BACKEND_USE_CUDA` | `USE_CUDA` | Enable NVIDIA GPU support [setup.py:74]() |
| `MIRAGE_BACKEND_USE_NKI` | `USE_NKI` | Enable AWS Trainium support [setup.py:77]() |

### Preloading and Shared Libraries

Mirage uses `ctypes.CDLL` to preload native libraries in a specific order to resolve dependencies [python/mirage/__init__.py:5-37]():
1.  `libz3.so`: Found via the `z3` python package [python/mirage/__init__.py:11-13]().
2.  `libabstract_subexpr.so`: Found in `build/abstract_subexpr/release` [python/mirage/__init__.py:34-36]().
3.  `libformal_verifier.so`: Found in `build/formal_verifier/release` [python/mirage/__init__.py:35-37]().

Sources: [python/mirage/__init__.py:5-37]()

## Installation Verification

Verify the installation by importing the package and initializing a graph. The `new_kernel_graph` function instantiates a `CyKNGraph` which is the Cython wrapper for the C++ kernel graph [python/mirage/__init__.py:64-66]().

```python
import mirage

# Set target device
mirage.set_gpu_device_id(0)

# Create a new kernel graph
kgraph = mirage.new_kernel_graph()
print(f"Mirage {mirage.__version__} installed successfully.")
```

Sources: [python/mirage/__init__.py:55-66](), [INSTALL.md:37-41]()

## Troubleshooting

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Rust Missing** | `cargo: command not found` | `setup.py` attempts auto-install via `rustup` [setup.py:151-161](). |
| **Z3 Version** | `ImportError: libz3.so.4.16` | Ensure `z3-solver==4.16.0.0` is installed via pip [requirements.txt:3](). |
| **Cython Missing** | `WARNING: cython is not installed!!!` | `pip install cython` [setup.py:143-145](). |
| **CUDA Path** | `nvcc` not found | Build system defaults to `/usr/local/cuda` [setup.py:36-40](). |
| **PyTorch Mismatch** | `ImportError` or CUDA errors | Use the helper script to install matching Torch/CUDA versions [install_dependencies.sh:32-43](). |

Sources: [setup.py:36-40](), [setup.py:143-161](), [.github/workflows/helpers/install_dependencies.sh:32-43]()

---

# Page: Graph API System

# Graph API System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/kernel/device_tensor.h](include/mirage/kernel/device_tensor.h)
- [include/mirage/kernel/graph.h](include/mirage/kernel/graph.h)
- [include/mirage/threadblock/graph.h](include/mirage/threadblock/graph.h)
- [include/mirage/threadblock/smem_tensor.h](include/mirage/threadblock/smem_tensor.h)
- [include/mirage/type.h](include/mirage/type.h)
- [python/mirage/_cython/CCore.pxd](python/mirage/_cython/CCore.pxd)
- [python/mirage/_cython/core.pyx](python/mirage/_cython/core.pyx)
- [python/mirage/kernel.py](python/mirage/kernel.py)
- [src/kernel/customized.cc](src/kernel/customized.cc)
- [src/kernel/device_tensor.cc](src/kernel/device_tensor.cc)
- [src/threadblock/graph.cc](src/threadblock/graph.cc)

</details>



## Overview

Mirage's Graph API System implements a **two-tier graph abstraction** for defining computational graphs on GPUs. This hierarchical design separates concerns between coarse-grained device-level operations and fine-grained threadblock-level optimizations:

- **KNGraph (Kernel-Level)**: Operates on device memory tensors (`DTensor`) and defines high-level computational workflows including matrix operations, reductions, and multi-GPU communication. See [KNGraph: Kernel-Level Graph API](#2.1).
- **TBGraph (ThreadBlock-Level)**: Operates on shared memory tensors (`STensor`) within GPU threadblocks, enabling fine-grained control over memory access patterns, warp-level operations, and loop-carried dependencies. See [TBGraph: Threadblock-Level Graph API](#2.2).

The key innovation is that `TBGraph` instances can be embedded within `KNGraph` via the `customized()` operator, creating a hierarchical composition that enables both high-level expressiveness and low-level optimization.

For operator types and the type system, see [Type System and Operators](#2.3). For graph optimization, see [Superoptimization](#2.4). For compilation, see [Transpilation System](#4). For runtime execution, see [Persistent Kernel System](#3).

## System Architecture

The Graph API System implements a three-layer architecture spanning Python, Cython, and C++:

Title: Three-Layer Graph API Architecture
```mermaid
graph TB
    subgraph "Python API Layer"
        KNGraph["KNGraph (python/mirage/kernel.py)"]
        TBGraph["TBGraph (python/mirage/threadblock.py)"]
    end
    
    subgraph "Cython Binding Layer"
        CyKNGraph["CyKNGraph (python/mirage/_cython/core.pyx)"]
        CyTBGraph["CyTBGraph (python/mirage/_cython/core.pyx)"]
    end
    
    subgraph "C++ Core Layer"
        CppKNGraph["mirage::kernel::Graph (include/mirage/kernel/graph.h)"]
        CppTBGraph["mirage::threadblock::Graph (include/mirage/threadblock/graph.h)"]
    end
    
    subgraph "Tensor Abstractions"
        DTensor["DTensor (include/mirage/kernel/device_tensor.h)"]
        STensor["STensor (include/mirage/threadblock/smem_tensor.h)"]
    end
    
    subgraph "Operator Hierarchy"
        KNOps["KNOperator (include/mirage/kernel/operator.h)"]
        TBOps["TBOperator (include/mirage/threadblock/operator.h)"]
        KNCustomized["KNCustomizedOp (include/mirage/kernel/customized.h)"]
    end
    
    KNGraph --> CyKNGraph
    TBGraph --> CyTBGraph
    CyKNGraph --> CppKNGraph
    CyTBGraph --> CppTBGraph
    
    CppKNGraph --> DTensor
    CppTBGraph --> STensor
    
    CppKNGraph --> KNOps
    CppTBGraph --> TBOps
    KNOps --> KNCustomized
    
    KNCustomized -.->|embeds| CppTBGraph
```
Sources: [python/mirage/kernel.py:208-215](), [python/mirage/_cython/core.pyx:669-680](), [include/mirage/kernel/graph.h:29-36](), [include/mirage/threadblock/graph.h:29-37](), [src/kernel/customized.cc:88-90]()

## Two-Tier Graph Abstraction

Mirage's distinguishing feature is its hierarchical graph representation that bridges high-level computational patterns with low-level GPU optimization. Tensors at the kernel level (`DTensor`) can be viewed or sliced without creating new operators [include/mirage/kernel/graph.h:147-151](), while threadblock tensors (`STensor`) manage shared memory offsets [include/mirage/threadblock/smem_tensor.h:176]().

Title: Two-Tier Graph Hierarchy with KNCustomizedOp Bridge
```mermaid
graph TB
    subgraph "Kernel Level (Device Memory)"
        KNInput["KN_INPUT_OP"]
        KNMatmul["KN_MATMUL_OP"]
        KNCustom["KN_CUSTOMIZED_OP"]
        KNAllreduce["KN_ALLREDUCE_OP"]
        KNOutput["KN_OUTPUT_OP"]
        
        DTensor1["DTensor"]
        DTensor2["DTensor"]
    end
    
    subgraph "ThreadBlock Level (Shared Memory)"
        TBInput["TB_INPUT_OP"]
        TBMatmul["TB_MATMUL_OP"]
        TBForloop["TB_FORLOOP_ACCUM"]
        TBOutput["TB_OUTPUT_OP"]
        
        STensor1["STensor"]
        STensor2["STensor"]
    end
    
    KNInput --> DTensor1
    DTensor1 --> KNCustom
    KNCustom --> DTensor2
    DTensor2 --> KNOutput
    
    KNCustom -.->|contains| TBInput
    TBInput --> STensor1
    STensor1 --> TBMatmul
    TBMatmul --> STensor2
    STensor2 --> TBForloop
    TBForloop --> TBOutput
    
    TBInput -.->|loads from| DTensor1
    TBOutput -.->|stores to| DTensor2
```

### KNGraph: Kernel-Level Operations

The `KNGraph` class defines coarse-grained operations on device memory:

Title: KNGraph and DTensor Implementation Classes
```mermaid
classDiagram
    class KNGraph {
        +cygraph: CyKNGraph
        +new_input(dims, strides, dtype) DTensor
        +mark_output(tensor, strides)
        +matmul(A, B) DTensor
        +customized(inputs, bgraph) list[DTensor]
    }
    
    class mirage_kernel_Graph {
        +operators: vector~KNOperator*~
        +gpu_dim: dim3
        +new_input_ptr()
        +matmul()
        +customized()
    }
    
    class DTensor {
        +data_type: DataType
        +layout: DmemLayout
        +num_dims: int
        +dim[4]: int
        +stride[4]: int64_t
        +guid: GuidType
        +base_guid: GuidType
        +view_offset: int64_t
    }
    
    class KNOperator {
        +op_type: KNOperatorType
        +input_tensors: vector~DTensor~
        +output_tensors: vector~DTensor~
    }
    
    KNGraph --> mirage_kernel_Graph
    mirage_kernel_Graph --> KNOperator
    mirage_kernel_Graph --> DTensor
    KNOperator --> DTensor
```
Sources: [python/mirage/kernel.py:208-284](), [include/mirage/kernel/graph.h:29-178](), [include/mirage/kernel/device_tensor.h:32-187](), [include/mirage/kernel/operator.h:25-40]()

### TBGraph: ThreadBlock-Level Operations

The `TBGraph` class defines fine-grained operations within GPU threadblocks:

Title: TBGraph and STensor Implementation Classes
```mermaid
classDiagram
    class TBGraph {
        +cygraph: CyTBGraph
        +grid_dim: tuple
        +block_dim: tuple
        +forloop_range: int
        +new_input(dtensor, input_map, forloop_dim) STensor
        +matmul(A, B) STensor
        +forloop_accum(A, acc) STensor
    }
    
    class mirage_threadblock_Graph {
        +operators: vector~TBOperator*~
        +grid_dim: dim3
        +block_dim: dim3
        +forloop_range: int
        +smem_offset: off_t
    }
    
    class STensor {
        +data_type: DataType
        +layout: SmemLayout
        +num_dims: int
        +dim[4]: int
        +smem_offset: int
        +after_accum: bool
        +store_in_dmem: bool
    }
    
    class TBOperator {
        +op_type: TBOperatorType
        +input_tensors: vector~STensor~
        +output_tensors: vector~STensor~
    }
    
    TBGraph --> mirage_threadblock_Graph
    mirage_threadblock_Graph --> TBOperator
    mirage_threadblock_Graph --> STensor
    TBOperator --> STensor
```
Sources: [python/mirage/threadblock.py:1-200](), [include/mirage/threadblock/graph.h:29-183](), [src/threadblock/graph.cc:31-47](), [include/mirage/threadblock/smem_tensor.h:33-189]()

## Hierarchical Composition with KNCustomizedOp

The `KN_CUSTOMIZED_OP` operator bridges the two graph levels by embedding a `TBGraph` within a `KNGraph`. This is implemented via the `KNCustomizedOp` class which stores a copy of the threadblock graph and maps its inputs/outputs to device tensors [src/kernel/customized.cc:92-154]().

Title: KNCustomizedOp Bridge Mechanism
```mermaid
graph LR
    KNG["mirage::kernel::Graph"]
    KNC["mirage::kernel::KNCustomizedOp"]
    TBG["mirage::threadblock::Graph"]
    
    KNG -- "contains" --> KNC
    KNC -- "bgraph" --> TBG
```
Sources: [include/mirage/kernel/customized.h:25-35](), [src/kernel/customized.cc:34-40](), [src/kernel/customized.cc:92-99]()

## Operator Type System

The graph system defines distinct operator type enumerations for kernel and threadblock levels. These are used to identify the logic for execution and transpilation.

| Level | Range | Examples |
| :--- | :--- | :--- |
| **KN (Kernel)** | 1000-1999 | `KN_MATMUL_OP` (1003), `KN_RMS_NORM_OP` (1350), `KN_CUSTOMIZED_OP` (1999) |
| **TB (Threadblock)** | 2000-2999 | `TB_MATMUL_OP` (2003), `TB_FORLOOP_ACCUM_RED_LD_SUM_OP` (2501) |

For complete operator type documentation, see [Type System and Operators](#2.3).

Sources: [include/mirage/type.h:80-124](), [include/mirage/type.h:168-229](), [python/mirage/_cython/core.pyx:111-188](), [python/mirage/_cython/core.pyx:190-290]()

## Memory Management

### KNGraph Device Memory Allocation

The `mirage::kernel::Graph` class manages device memory using offset-based allocation. It tracks offsets for tensor data and fingerprints, and handles virtual tensor views by referencing a `base_guid` and `view_offset` [include/mirage/kernel/device_tensor.h:165-173]().

Sources: [include/mirage/kernel/graph.h:180-202](), [include/mirage/kernel/device_tensor.h:127-134]()

### TBGraph Shared Memory Allocation

The `mirage::threadblock::Graph` manages shared memory via `smem_offset`. It includes logic to calculate total shared memory usage, accounting for in-place optimizations for element-wise unary operators and forloop accumulations [src/threadblock/graph.cc:134-181]().

Sources: [src/threadblock/graph.cc:63-145](), [include/mirage/threadblock/graph.h:185-189]()

## Graph Compilation and Execution

### Compilation Process

The `KNGraph.compile()` method transpiles graphs to CUDA code. It generates a launcher module using `HARD_CODE` [python/mirage/kernel.py:22-99](), invokes `nvcc` with appropriate architecture flags (e.g., `sm_90a` for Hopper) [python/mirage/kernel.py:157-170](), and produces a shared library.

Sources: [python/mirage/kernel.py:396-539](), [python/mirage/kernel.py:136-173]()

### Execution Model

Compiled graphs are executed by passing input and output tensor pointers to the generated `execute_mugraph` function via the Python `launch` entry point [python/mirage/kernel.py:26-72](). This allows for zero-overhead execution of the entire optimized computational graph.

Sources: [python/mirage/kernel.py:26-72](), [python/mirage/kernel.py:297-394]()

## Summary

The Graph API System provides a dual-level abstraction for GPU kernel definition:

- **KNGraph**: Coarse-grained, kernel-level operations on device memory.
- **TBGraph**: Fine-grained, threadblock-level operations on shared memory.
- **Hierarchical Composition**: `TBGraph` instances can be embedded in `KNGraph` via customized operators.
- **Virtual Tensors**: Support for views, splits, and chunks without data movement [include/mirage/kernel/graph.h:147-151]().
- **Integration**: Seamless connection to transpilation, superoptimization, and the persistent kernel runtime.

This system serves as the foundational representation for all computational graphs in Mirage, enabling both manual kernel construction and automated superoptimization.

---

# Page: KNGraph: Kernel-Level Graph API

# KNGraph: Kernel-Level Graph API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/kernel/customized.h](include/mirage/kernel/customized.h)
- [include/mirage/kernel/device_memory_manager.h](include/mirage/kernel/device_memory_manager.h)
- [include/mirage/kernel/device_tensor.h](include/mirage/kernel/device_tensor.h)
- [include/mirage/kernel/graph.h](include/mirage/kernel/graph.h)
- [include/mirage/kernel/operator.h](include/mirage/kernel/operator.h)
- [include/mirage/threadblock/operator.h](include/mirage/threadblock/operator.h)
- [include/mirage/threadblock/smem_tensor.h](include/mirage/threadblock/smem_tensor.h)
- [include/mirage/utils/cuda_helper.h](include/mirage/utils/cuda_helper.h)
- [python/mirage/_cython/CCore.pxd](python/mirage/_cython/CCore.pxd)
- [python/mirage/_cython/core.pyx](python/mirage/_cython/core.pyx)
- [python/mirage/kernel.py](python/mirage/kernel.py)
- [python/mirage/visualizer.py](python/mirage/visualizer.py)
- [src/kernel/cuda/all_reduce_kernel.cu](src/kernel/cuda/all_reduce_kernel.cu)
- [src/kernel/cuda/device_tensor_kernel.cu](src/kernel/cuda/device_tensor_kernel.cu)
- [src/kernel/cuda/element_binary_kernel.cu](src/kernel/cuda/element_binary_kernel.cu)
- [src/kernel/cuda/input_kernel.cu](src/kernel/cuda/input_kernel.cu)
- [src/kernel/cuda/matmul_kernel.cu](src/kernel/cuda/matmul_kernel.cu)
- [src/kernel/cuda/reduction_kernel.cu](src/kernel/cuda/reduction_kernel.cu)
- [src/kernel/cuda/rms_norm_kernel.cu](src/kernel/cuda/rms_norm_kernel.cu)
- [src/kernel/device_memory_manager.cu](src/kernel/device_memory_manager.cu)
- [src/kernel/device_tensor.cc](src/kernel/device_tensor.cc)
- [src/kernel/element_binary.cc](src/kernel/element_binary.cc)
- [src/kernel/matmul.cc](src/kernel/matmul.cc)
- [src/kernel/operator.cc](src/kernel/operator.cc)
- [src/kernel/reduction.cc](src/kernel/reduction.cc)
- [src/kernel/rms_norm.cc](src/kernel/rms_norm.cc)
- [src/threadblock/input_loader.cc](src/threadblock/input_loader.cc)
- [src/threadblock/operator.cc](src/threadblock/operator.cc)
- [src/threadblock/output.cc](src/threadblock/output.cc)

</details>



## Purpose and Scope

The `KNGraph` class provides a kernel-level graph API for defining computational graphs that operate on device memory tensors (`DTensor`). This is the higher-level abstraction layer in Mirage's dual-level graph system, where operations represent coarse-grained computations executed across CUDA thread blocks.

For fine-grained operations within shared memory at the threadblock level, see [TBGraph: Threadblock-Level Graph API](). For information on the complete set of operators and data types available, see [Type System and Operators](). For details on optimizing KNGraph instances, see [Superoptimization]().

**Sources:** [python/mirage/kernel.py:208-217](), [include/mirage/kernel/graph.h:28-215]()

---

## Architecture Overview

### Class Hierarchy

```mermaid
graph TB
    subgraph "Python Layer"
        PyKNGraph["KNGraph<br/>(kernel.py)"]
        PyDTensor["DTensor<br/>(kernel.py)"]
    end
    
    subgraph "Cython Binding Layer"
        CyKNGraph["CyKNGraph<br/>(core.pyx)"]
        CyDTensor["CyDTensor<br/>(core.pyx)"]
    end
    
    subgraph "C++ Core Layer"
        CppGraph["mirage::kernel::Graph<br/>(graph.h)"]
        CppDTensor["mirage::kernel::DTensor<br/>(device_tensor.h)"]
        CppOperators["KNOperator subclasses<br/>(operator.h)"]
    end
    
    PyKNGraph -->|"wraps via self.cygraph"| CyKNGraph
    PyDTensor -->|"wraps via self.c_ptr"| CyDTensor
    CyKNGraph -->|"wraps via p_kgraph"| CppGraph
    CyDTensor -->|"points to"| CppDTensor
    CppGraph -->|"contains vector of"| CppOperators
    CppOperators -->|"produces/consumes"| CppDTensor
```

**Sources:** [python/mirage/kernel.py:208-217](), [python/mirage/_cython/core.pyx:669-891](), [include/mirage/kernel/graph.h:28-215]()

---

## Core Components

### KNGraph Class

The `KNGraph` class is the primary interface for constructing kernel-level computational graphs. It maintains an ordered list of operators and manages device memory allocation.

| Component | Python Path | C++ Path | Description |
|-----------|-------------|----------|-------------|
| **Graph** | `mirage.KNGraph` | `mirage::kernel::Graph` | Main graph container |
| **Tensor** | `mirage.DTensor` | `mirage::kernel::DTensor` | Device memory tensor |
| **Operators** | Various methods | `mirage::kernel::KNOperator` | Computational operations |

**Key Fields:**
- `operators`: Vector of operator pointers representing the computation graph [include/mirage/kernel/graph.h:184-184]()
- `gpu_dim`: Dimension configuration for GPU execution [include/mirage/kernel/graph.h:183-183]()
- `dmem_data_offset`, `dmem_fp_offset`: Device memory allocators for data and fingerprints [include/mirage/kernel/graph.h:186-187]()

**Sources:** [python/mirage/kernel.py:208-217](), [include/mirage/kernel/graph.h:28-215](), [python/mirage/_cython/CCore.pxd:207-215]()

### DTensor: Device Memory Tensors

`DTensor` represents a tensor stored in device (GPU) global memory. Each tensor has:

| Property | Type | Description |
|----------|------|-------------|
| `num_dims` | int | Number of dimensions (up to 4) |
| `dim` | int[] | Size of each dimension |
| `data_type` | `mirage.dtype` | Data type (fp16, bf16, fp32, etc.) |
| `layout` | `DmemLayout` | Memory layout (row-major, column-major) |
| `guid` | size_t | Global unique identifier |
| `base_guid` | size_t | GUID of root storage for views |
| `view_offset` | int64_t | Byte offset for views |
| `data_offset` | int64_t | Offset in device memory |

**Sources:** [include/mirage/kernel/device_tensor.h:32-187](), [python/mirage/_cython/CCore.pxd:176-188]()

---

## Creating a KNGraph

### Initialization

```python
import mirage as mi

# Create a new kernel-level graph
graph = mi.new_kernel_graph()
```

The graph is initialized with default GPU dimensions (1×1×1) and fingerprint computation enabled.

**Sources:** [python/mirage/kernel.py:208-217](), [python/mirage/_cython/core.pyx:672-682]()

### Defining Input Tensors

Input tensors are created with explicit dimensions, strides, and data types:

```python
# Create input tensor: shape (batch, seq_len, hidden_dim)
input_tensor = graph.new_input(
    dims=(4, 128, 768),
    strides=None,  # Default row-major strides
    dtype=mi.float16
)
```

**Stride Specification:**
- If `strides=None`, default row-major strides are computed automatically [python/mirage/kernel.py:224-230]().
- Custom strides are validated using `check_stride()` function [python/mirage/kernel.py:175-189]().

**Sources:** [python/mirage/kernel.py:220-236](), [python/mirage/_cython/core.pyx:684-697]()

### Marking Output Tensors

Output tensors must be explicitly marked to be included in the graph's output:

```python
# Mark tensor as output
graph.mark_output(output_tensor)

# Or specify custom output strides
graph.mark_output(output_tensor, strides=(1, 768, 768*128))
```

**Sources:** [python/mirage/kernel.py:238-239](), [python/mirage/_cython/core.pyx:699-707](), [include/mirage/kernel/graph.h:54-57]()

---

## Operator Catalog

### Operator Categories Diagram

```mermaid
graph LR
    subgraph "Input/Output"
        INPUT["new_input()"]
        OUTPUT["mark_output()"]
    end
    
    subgraph "Matrix Operations"
        MATMUL["matmul(A, B)"]
    end
    
    subgraph "Element-wise Unary"
        EXP["exp(A)"]
        SQRT["sqrt(A)"]
        SQUARE["square(A)"]
        SILU["silu(A)"]
        GELU["gelu(A)"]
        RELU["relu(A)"]
        CLAMP["clamp(A, min, max)"]
    end
    
    subgraph "Element-wise Binary"
        ADD["add(A, B)"]
        MUL["mul(A, B)"]
        DIV["div(A, B)"]
        POW["pow(A, B)"]
    end
    
    subgraph "Reduction/Normalization"
        REDUCTION["reduction(A, dim)"]
        RMSNORM["rms_norm(A, shape)"]
    end
    
    subgraph "Views and Communication"
        VIEW["view(A, shape)"]
        SPLIT["split(A, sizes, dim)"]
        ALLREDUCE["all_reduce(A)"]
    end
```

**Sources:** [python/mirage/kernel.py:241-284](), [include/mirage/kernel/graph.h:59-153](), [python/mirage/_cython/CCore.pxd:58-101]()

### Matrix Multiplication

Matrix multiplication follows standard semantics with broadcasting support:

```python
# C = A @ B
C = graph.matmul(A, B)
```

**Implementation:**
- Python wrapper: [python/mirage/kernel.py:241-242]()
- Cython binding: [python/mirage/_cython/core.pyx:709-712]()
- C++ implementation: [include/mirage/kernel/graph.h:61-63]()
- Fingerprint implementation: [src/kernel/cuda/matmul_kernel.cu:63-102]()

### Element-wise Unary Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| Exponential | `exp(A)` | Element-wise e^x |
| Square Root | `sqrt(A)` | Element-wise √x |
| Square | `square(A)` | Element-wise x² |
| SiLU | `silu(A)` | x * sigmoid(x) |
| GELU | `gelu(A)` | Gaussian Error Linear Unit |
| ReLU | `relu(A)` | Rectified Linear Unit |
| Clamp | `clamp(A, min, max)` | Clamp values to [min, max] |

**Sources:** [python/mirage/kernel.py:247-267](), [python/mirage/_cython/core.pyx:728-751](), [include/mirage/kernel/graph.h:65-98]()

### Element-wise Binary Operations

```python
# Element-wise addition
C = graph.add(A, B)

# Element-wise multiplication
C = graph.mul(A, B)

# Element-wise division
C = graph.div(A, B)

# Element-wise power
C = graph.pow(A, B)
```

**Broadcasting Rules:**
- Tensors must be broadcastable according to standard rules.
- Implementation validates shapes in [src/kernel/cuda/element_binary_kernel.cu:137-148]().

**Sources:** [python/mirage/kernel.py:268-279](), [python/mirage/_cython/core.pyx:763-781](), [include/mirage/kernel/graph.h:101-118]()

### Reduction Operations

Reduction operations collapse a dimension through summation:

```python
# Reduce along dimension 1
reduced = graph.reduction(input_tensor, dim=1)
```

**Parameters:**
- `dim`: Dimension to reduce.
- Returns tensor with reduced dimension size [src/kernel/cuda/reduction_kernel.cu:52-92]().

**Sources:** [python/mirage/kernel.py:244-245](), [python/mirage/_cython/core.pyx:714-717](), [include/mirage/kernel/graph.h:120-122]()

---

## Graph Compilation and Execution

### Compilation Pipeline

```mermaid
graph TB
    GRAPH["KNGraph instance"]
    COMPILE["compile() method"]
    VALIDATE["Validate input strides"]
    TRANSPILE["transpile() via transpiler"]
    GENCODE["Generate CUDA code"]
    NVCC["nvcc compilation"]
    SO["Shared library .so"]
    LOAD["Dynamic loading"]
    READY["Ready for execution"]
    
    GRAPH --> COMPILE
    COMPILE --> VALIDATE
    VALIDATE --> TRANSPILE
    TRANSPILE --> GENCODE
    GENCODE --> NVCC
    NVCC --> SO
    SO --> LOAD
    LOAD --> READY
```

**Sources:** [python/mirage/kernel.py:396-539]()

### Compilation

The `compile()` method transpiles the graph to CUDA code and compiles it:

```python
# Compile the graph
result = graph.compile(
    inputs=[input_tensor1, input_tensor2],
    target_cc=90,  # Target CUDA compute capability
    num_warp_groups=2,
    pipeline_stages=2,
    profiling=False
)
```

**Sources:** [python/mirage/kernel.py:396-539](), [python/mirage/kernel.py:136-173]()

### Execution

Once compiled, the graph can be executed directly via the `__call__` operator:

```python
# Execute the graph
output_tensors = graph(
    inputs=[input_tensor1, input_tensor2],
    stream=torch.cuda.default_stream()
)
```

**Execution Flow:**
1. Call the generated `launch` function defined in [python/mirage/kernel.py:26-72]().
2. The `launch` function calls `execute_mugraph` [python/mirage/kernel.py:69]().

**Sources:** [python/mirage/kernel.py:297-394](), [python/mirage/kernel.py:22-99]()

---

## Superoptimization

### Overview

The `superoptimize()` method searches for optimized graph implementations using formal methods and profiling:

```python
# Superoptimize the graph
best_graph = graph.superoptimize(
    imaps=[(0, 0, 0)],
    omaps=[(0, 0, 0)],
    griddims=[(1, 1, 1)],
    blockdims=[(128, 1, 1)],
    verbose=True,
    backend="cuda"
)
```

**Sources:** [python/mirage/kernel.py:543-763]()

---

## Customized Operators

### Embedding TBGraph in KNGraph

Customized operators allow embedding fine-grained threadblock-level graphs (`TBGraph`) within kernel-level graphs:

```python
# Embed as customized operator
outputs = graph.customized(
    inputs=[input_dtensor1, input_dtensor2],
    bgraph=tbgraph
)
```

**Sources:** [python/mirage/kernel.py:283-284](), [python/mirage/_cython/core.pyx:783-800](), [include/mirage/kernel/graph.h:173-178]()

---

## Memory Management

### Device Memory Manager

The `DeviceMemoryManager` singleton manages allocation of fingerprints and lookup tables for modular arithmetic used in fingerprinting. It initializes tables for division and square roots in fields $P$ and $Q$ [src/kernel/device_memory_manager.cu:26-125]().

**Sources:** [src/kernel/device_memory_manager.cu:26-169](), [include/mirage/kernel/device_memory_manager.h:25-50]()

### Fingerprint Management

Fingerprints enable equivalence checking during superoptimization. Input fingerprints are initialized with unique primes to separate inputs [src/kernel/cuda/input_kernel.cu:32-47]().

```cpp
// From init_input_fingerprint in input_kernel.cu
size_t offset = (size_t)input_idx * 100003; 
fp_ptr[idx] = (offset + idx + gpu_id * num_elements) % FP_PQ;
```

**Sources:** [src/kernel/cuda/input_kernel.cu:49-83]()

### View and Stride Support

`DTensor` supports virtual tensors (views) that share underlying memory. These are identified by `base_guid` and `view_offset` [include/mirage/kernel/device_tensor.h:121-134]().

**Legacy Cache Support:**
The `fixup_legacy_strides` function recomputes row-major strides for tensors loaded from old JSON caches that lacked stride information [src/kernel/device_tensor.cc:152-174]().

**Sources:** [src/kernel/device_tensor.cc:112-150](), [include/mirage/kernel/device_tensor.h:189-205]()

---

# Page: TBGraph: Threadblock-Level Graph API

# TBGraph: Threadblock-Level Graph API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp_examples/group_query_attn_spec_decode.cc](cpp_examples/group_query_attn_spec_decode.cc)
- [include/mirage/kernel/element_unary.h](include/mirage/kernel/element_unary.h)
- [include/mirage/threadblock/cuda/element_binary.h](include/mirage/threadblock/cuda/element_binary.h)
- [include/mirage/threadblock/cuda/forloop_accum.h](include/mirage/threadblock/cuda/forloop_accum.h)
- [include/mirage/threadblock/cuda/rms_norm.h](include/mirage/threadblock/cuda/rms_norm.h)
- [include/mirage/threadblock/element_unary.h](include/mirage/threadblock/element_unary.h)
- [include/mirage/threadblock/graph.h](include/mirage/threadblock/graph.h)
- [include/mirage/threadblock/serializer/rms_norm_serializer.h](include/mirage/threadblock/serializer/rms_norm_serializer.h)
- [include/mirage/type.h](include/mirage/type.h)
- [src/kernel/customized.cc](src/kernel/customized.cc)
- [src/kernel/element_unary.cc](src/kernel/element_unary.cc)
- [src/threadblock/element_unary.cc](src/threadblock/element_unary.cc)
- [src/threadblock/forloop_accum.cc](src/threadblock/forloop_accum.cc)
- [src/threadblock/graph.cc](src/threadblock/graph.cc)
- [src/threadblock/rms_norm.cc](src/threadblock/rms_norm.cc)

</details>



## Purpose and Scope

This document describes the **threadblock-level graph API** (`TBGraph`), which defines fine-grained GPU operations that execute within individual CUDA threadblocks using **shared memory tensors** (`STensor`). TBGraph represents the lower tier of Mirage's two-tier graph abstraction system.

For the higher-level kernel graph API that operates on device memory tensors, see [KNGraph: Kernel-Level Graph API](). For general information about the two-tier system and operator types, see [Type System and Operators]().

**Key characteristics:**
- Operates on **shared memory (SMEM)** tensors, not device memory [include/mirage/threadblock/smem_tensor.h:23-50]().
- Embedded within `KN_CUSTOMIZED_OP` operators at the kernel level [src/kernel/customized.cc:34-40]().
- Supports forloop iteration ranges for repeated computation patterns [include/mirage/threadblock/graph.h:37-40]().
- Provides fine-grained control over threadblock execution (grid dimensions, block dimensions, forloop ranges) [src/threadblock/graph.cc:35-47]().

**Sources:** [include/mirage/threadblock/graph.h:29-210](), [src/kernel/customized.cc:34-40](), [src/threadblock/graph.cc:35-47]()

---

## System Overview

### TBGraph in the Two-Tier Architecture

The diagram below illustrates the relationship between `mirage::kernel::Graph` and `mirage::threadblock::Graph`.

**Threadblock Graph Entity Mapping**
```mermaid
graph TB
    subgraph "Kernel Level (Device Memory)"
        KNGraph["mirage::kernel::Graph"]
        KNCustomized["mirage::kernel::KNCustomizedOp"]
        DTensor1["mirage::kernel::DTensor<br/>(DRAM)"]
        DTensor2["mirage::kernel::DTensor<br/>(DRAM)"]
    end
    
    subgraph "ThreadBlock Level (Shared Memory)"
        TBGraph["mirage::threadblock::Graph"]
        TBInput["mirage::threadblock::TBInputOp<br/>(GMEM→SMEM)"]
        TBMatmul["mirage::threadblock::TBMatmulOp"]
        TBOutput["mirage::threadblock::TBOutputOp<br/>(SMEM→GMEM)"]
        STensor1["mirage::threadblock::STensor<br/>(SMEM)"]
        STensor2["mirage::threadblock::STensor<br/>(SMEM)"]
    end
    
    KNGraph -->|contains| KNCustomized
    KNCustomized -->|embeds| TBGraph
    
    KNCustomized -->|input| DTensor1
    KNCustomized -->|output| DTensor2
    
    TBGraph -->|contains| TBInput
    TBGraph -->|contains| TBMatmul
    TBGraph -->|contains| TBOutput
    
    TBInput -->|produces| STensor1
    TBMatmul -->|produces| STensor2
    TBOutput -->|consumes| STensor2
    
    DTensor1 -.maps to.-> TBInput
    TBOutput -.maps to.-> DTensor2
```

**Sources:** [include/mirage/threadblock/graph.h:29-210](), [include/mirage/kernel/graph.h:28-215](), [src/kernel/customized.cc:58-90]()

---

## Core Concepts

### Graph Configuration Parameters

A `mirage::threadblock::Graph` is initialized with parameters that define the execution environment for a persistent kernel.

| Parameter | Type | Description |
|-----------|------|-------------|
| `grid_dim` | `dim3` | Number of threadblocks in x, y, z dimensions [include/mirage/threadblock/graph.h:37-40]() |
| `block_dim` | `dim3` | Number of threads per block in x, y, z dimensions [include/mirage/threadblock/graph.h:37-40]() |
| `forloop_range` | `int` | Number of iterations in the forloop [include/mirage/threadblock/graph.h:37-40]() |
| `reduction_dimx` | `int` | Reduction dimension for specific operations like `reduction_to_dimx` [include/mirage/threadblock/graph.h:37-40]() |

**Sources:** [include/mirage/threadblock/graph.h:37-40](), [src/threadblock/graph.cc:35-47]()

### STensor: Shared Memory Tensors

Threadblock graphs operate on `STensor` objects, representing data residing in GPU shared memory.

**STensor Structure Mapping**
```mermaid
graph LR
    STensor["mirage::threadblock::STensor"]
    
    STensor --> DataType["mirage::type::DataType"]
    STensor --> Layout["mirage::layout::SmemLayout"]
    STensor --> Dims["num_dims, dim[4]"]
    STensor --> SmemOffset["smem_offset<br/>(byte offset in SMEM)"]
    STensor --> StoreFlag["store_in_dmem<br/>(GMEM offload)"]
    STensor --> AfterAccum["after_accum<br/>(forloop state)"]
```

**Key properties:**
- **Shared Memory Limits:** Checked during operator creation via `calculate_shared_memory_usage` against `MAX_SMEM_SIZE` [src/threadblock/graph.cc:90-220]().
- **In-place Optimization:** Element-wise unary operations (e.g., `TB_EXP_OP`) reuse the `smem_offset` of the input tensor to save memory [src/threadblock/graph.cc:142-145]().
- **GMEM Offloading:** Tensors can set `store_in_dmem=true` to bypass SMEM constraints [src/threadblock/graph.cc:127-129]().

**Sources:** [include/mirage/threadblock/smem_tensor.h:23-50](), [src/threadblock/graph.cc:63-88](), [src/threadblock/graph.cc:90-220]()

---

## Operator Categories

### TBOperator Type Hierarchy

All threadblock operations inherit from the `mirage::threadblock::TBOperator` base class.

```mermaid
graph TD
    TBOperator["mirage::threadblock::TBOperator"]
    
    TBOperator --> IO["I/O Operators"]
    TBOperator --> Compute["Compute Operators"]
    TBOperator --> Special["Special/Control Operators"]
    
    IO --> TBInput["TB_INPUT_OP<br/>(mirage::threadblock::TBInputOp)"]
    IO --> TBOutput["TB_OUTPUT_OP<br/>(mirage::threadblock::TBOutputOp)"]
    
    Compute --> MatMul["TB_MATMUL_OP<br/>(mirage::threadblock::TBMatmulOp)"]
    Compute --> ElemUnary["TBElementUnaryOp<br/>(EXP, SILU, etc.)"]
    Compute --> ElemBinary["TBElementBinaryOp<br/>(ADD, MUL, etc.)"]
    Compute --> Reduction["TBReductionOp<br/>(SUM, MAX)"]
    
    Special --> ForloopAccum["TBForloopAccumOp<br/>(Iteration reduction)"]
    Special --> RMSNorm["TBRMSNormOp"]
```

**Sources:** [include/mirage/type.h:168-229](), [include/mirage/threadblock/operator.h:25-50](), [src/threadblock/graph.cc:98-208]()

---

## Tensor Operations

### Input and Output Mapping

#### TBInputOp (GMEM to SMEM)
Maps a global `DTensor` to a threadblock-local `STensor`.
- **input_map (int3):** Maps `blockIdx` (x, y, z) to tensor dimensions [include/mirage/threadblock/graph.h:44-52]().
- **forloop_dim (int):** Specifies which dimension is sliced/iterated across the `forloop_range` [include/mirage/threadblock/graph.h:45-52]().

**Sources:** [include/mirage/threadblock/graph.h:43-57](), [src/threadblock/graph.cc:249-349]()

#### TBOutputOp (SMEM to GMEM)
Writes a shared `STensor` back to a global `DTensor`.
- **epilogue:** Supports `TB_EPILOGUE_ALLREDUCE` for cross-block communication or `TB_EPILOGUE_NONE` for direct writes [include/mirage/threadblock/graph.h:59-70]().

**Sources:** [include/mirage/threadblock/graph.h:59-70](), [src/threadblock/graph.cc:352-456]()

### Matrix and Element-wise Operations

#### Matrix Multiplication (`matmul`)
Computes matrix product in shared memory. Uses optimized backend paths (WMMA/WGMMA) during transpilation.
**Sources:** [include/mirage/threadblock/graph.h:72-74](), [src/threadblock/graph.cc:488-517]()

#### Element-wise Unary
Supported ops: `exp`, `square`, `sqrt`, `silu`, `gelu`, `relu`, `clamp`, `mul_scalar`.
- **Implementation:** `TBElementUnaryOp` uses in-place memory allocation by default to save shared memory [src/threadblock/graph.cc:142-145]().
- **Clamp:** Specifically handled by `TBClampUnaryOp` which stores `min_val` and `max_val` [include/mirage/threadblock/element_unary.h:39-49]().

**Sources:** [include/mirage/threadblock/graph.h:76-100](), [src/threadblock/graph.cc:135-145](), [src/threadblock/element_unary.cc:145-167]()

#### Element-wise Binary
Supported ops: `add`, `mul`, `div`, `sub`, `pow`.
- **Fingerprinting:** `TBElementBinaryFingerPrinter` handles verification using prime-field arithmetic [include/mirage/threadblock/cuda/element_binary.h:33-87]().

**Sources:** [include/mirage/threadblock/graph.h:113-132](), [include/mirage/threadblock/cuda/element_binary.h:33-87]()

### Forloop Accumulation

These operators manage state across iterations of the threadblock's main loop.

| Operator Type | Behavior |
|-----------|-------------|
| `TB_FORLOOP_ACCUM_NO_RED_OP` | Sums results across forloop iterations without spatial reduction [src/threadblock/forloop_accum.cc:136-139](). |
| `TB_FORLOOP_ACCUM_RED_LD_SUM_OP` | Sums across iterations and reduces the last dimension to 1 [src/threadblock/forloop_accum.cc:141-147](). |
| `TB_FORLOOP_ACCUM_RED_LD_RMS_OP` | Accumulates squares and computes Root Mean Square post-loop [include/mirage/threadblock/cuda/forloop_accum.h:68-73](). |
| `TB_FORLOOP_ACCUM_REDTOX_LD_SUM_OP` | Reduces the last dimension to the graph's `reduction_dimx` [src/threadblock/forloop_accum.cc:148-152](). |

**Sources:** [src/threadblock/forloop_accum.cc:23-208](), [include/mirage/threadblock/cuda/forloop_accum.h:32-117]()

---

## Memory Management

### Shared Memory Allocation Strategy

The `mirage::threadblock::Graph` tracks memory usage to ensure kernels fit within hardware constraints.

1. **Sequential Offsets:** `smem_offset` tracks the next available byte in SMEM [src/threadblock/graph.cc:63-74]().
2. **Alignment:** Tensors are aligned to 16-byte boundaries [src/threadblock/graph.cc:66-67]().
3. **Usage Calculation:** `calculate_shared_memory_usage` iterates through the graph, accounting for tensor sizes and in-place optimizations (like element-wise unary and non-reduction accumulators) [src/threadblock/graph.cc:90-220]().

**Sources:** [src/threadblock/graph.cc:63-88](), [src/threadblock/graph.cc:90-220]()

---

## Integration with Kernel Graphs

TBGraphs are integrated into the global `mirage::kernel::Graph` via the `customized` method.

**Customized Op Creation Sequence**
1. **Validation:** Ensure the `DTensor` inputs provided match the `TBInputOp` requirements in the `TBGraph` [src/kernel/customized.cc:58-72]().
2. **Allocation:** Calculate output `DTensor` sizes based on `TBOutputOp` definitions [src/kernel/customized.cc:74-82]().
3. **KNCustomizedOp:** Create the kernel-level operator that wraps the threadblock-level graph [src/kernel/customized.cc:88-90]().

**Sources:** [src/kernel/customized.cc:34-90](), [src/kernel/customized.cc:92-245]()

---

## C++ API Usage Example

The following demonstrates constructing a `TBGraph` for a specific computation (e.g., Attention sub-graph).

```cpp
#include "mirage/threadblock/graph.h"

// Define dimensions
dim3 grid(2, 16, 4), block(128, 1, 1);
int forloop = 4, red_dimx = 64;

// 1. Initialize Graph
mirage::threadblock::Graph bgraph(grid, block, forloop, red_dimx);

// 2. Define Inputs (Mapping DTensors to STensors)
// input_map {0, -1, 1} maps blockIdx.x to dim 0 and blockIdx.z to dim 1
mirage::threadblock::STensor bQ = bgraph.new_input(Q, {0, -1, 1}, -1, mirage::layout::SmemRowMajor);
mirage::threadblock::STensor bK = bgraph.new_input(K, {0, 2, -1}, 2, mirage::layout::SmemColumnMajor);

// 3. Define Compute
mirage::threadblock::STensor bA = bgraph.matmul(bQ, bK);
mirage::threadblock::STensor bE = bgraph.exp(bA);

// 4. Accumulate across forloop
mirage::threadblock::STensor bO = bgraph.forloop_accum(bE, mirage::type::TB_FORLOOP_ACCUM_RED_LD_SUM_OP);

// 5. Mark Output
bgraph.mark_output(bO, {0, 2, 1}, -1, mirage::type::TB_EPILOGUE_NONE);
```

**Sources:** [cpp_examples/group_query_attn_spec_decode.cc:61-82](), [src/threadblock/graph.cc:35-47]()

---

# Page: Type System and Operators

# Type System and Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/kernel/element_unary.h](include/mirage/kernel/element_unary.h)
- [include/mirage/threadblock/element_unary.h](include/mirage/threadblock/element_unary.h)
- [include/mirage/threadblock/graph.h](include/mirage/threadblock/graph.h)
- [include/mirage/transpiler/runtime/kernel/element_binary.h](include/mirage/transpiler/runtime/kernel/element_binary.h)
- [include/mirage/transpiler/runtime/threadblock/element_binary.h](include/mirage/transpiler/runtime/threadblock/element_binary.h)
- [include/mirage/transpiler/runtime/threadblock/profiler.h](include/mirage/transpiler/runtime/threadblock/profiler.h)
- [include/mirage/transpiler/runtime/threadblock/reduction.h](include/mirage/transpiler/runtime/threadblock/reduction.h)
- [include/mirage/type.h](include/mirage/type.h)
- [python/mirage/profiler.py](python/mirage/profiler.py)
- [src/base/data_type.cc](src/base/data_type.cc)
- [src/kernel/customized.cc](src/kernel/customized.cc)
- [src/kernel/element_binary.cc](src/kernel/element_binary.cc)
- [src/kernel/element_unary.cc](src/kernel/element_unary.cc)
- [src/kernel/matmul.cc](src/kernel/matmul.cc)
- [src/kernel/reduction.cc](src/kernel/reduction.cc)
- [src/kernel/rms_norm.cc](src/kernel/rms_norm.cc)
- [src/threadblock/element_unary.cc](src/threadblock/element_unary.cc)
- [src/threadblock/graph.cc](src/threadblock/graph.cc)
- [src/transpiler/resolve_tb_fusion.cc](src/transpiler/resolve_tb_fusion.cc)

</details>



This document provides a comprehensive reference for Mirage's type system and operator hierarchy. It covers data types, operator type enumerations, and the relationships between kernel-level (KN) and threadblock-level (TB) operators.

For information about using these operators in graph construction, see [KNGraph: Kernel-Level Graph API](#2.1) and [TBGraph: Threadblock-Level Graph API](#2.2). For implementation details of specific operators, see [CUDA Kernel Implementations](#3.5).

## Data Types

### Type Enumerations

Mirage defines a `DataType` enum in C++ that supports signed/unsigned integers, floating-point types, and brain float formats. These are categorized by bit-width for internal memory planning.

**Supported Data Types**:

| C++ Enum | Bit Width | Category | Range |
|----------|-----------|----------|-------|
| `DT_FLOAT4` | 4 | Float | 920 |
| `DT_INT4` | 4 | Signed Integer | 925 |
| `DT_FLOAT8` | 8 | Float | 930 |
| `DT_INT8` | 8 | Signed Integer | 935 |
| `DT_FLOAT16` | 16 | Float | 940 |
| `DT_BFLOAT16` | 16 | Brain Float | 941 |
| `DT_FLOAT32` | 32 | Float | 950 |
| `DT_INT32` | 32 | Signed Integer | 955 |
| `DT_DOUBLE` | 64 | Double | 960 |
| `DT_INT64` | 64 | Signed Integer | 965 |

**Sources**: [include/mirage/type.h:39-75]()

### Type Conversion and Utility Functions

The C++ core provides utility functions to resolve sizes and string representations for these types.

- `get_datatype_size(DataType type)`: Returns the size in bytes (e.g., `DT_FLOAT32` returns 4) [src/base/data_type.cc:21-45]().
- `get_datatype_str(DataType dtype)`: Returns the string identifier used in code generation (e.g., `DT_FLOAT16` returns "half_t") [src/base/data_type.cc:47-72]().

```mermaid
graph TB
    subgraph "C++ Layer [include/mirage/type.h]"
        CppDataType["DataType enum"]
        GetSize["get_datatype_size()"]
        GetStr["get_datatype_str()"]
    end
    
    subgraph "Internal State"
        FPType["FPType (uint16_t)"]
        GuidType["GuidType (int64_t)"]
    end
    
    CppDataType --> GetSize
    CppDataType --> GetStr
    FPType -.-> CppDataType
```

**Sources**: [include/mirage/type.h:28-78](), [src/base/data_type.cc:21-72]()

## Operator Type Hierarchy

Mirage implements a two-tier operator system with distinct types for kernel-level (KN) and threadblock-level (TB) operations.

### Kernel-Level Operator Types (KNOperatorType)

Kernel-level operators represent operations that execute across the entire GPU grid and typically interface with device memory (GMEM).

```mermaid
graph TD
    KNOps["KNOperatorType [include/mirage/type.h]"]
    
    KNOps --> IO["I/O Operations"]
    KNOps --> MatMul["Matrix Operations"]
    KNOps --> ElemUnary["Element-wise Unary"]
    KNOps --> ElemBinary["Element-wise Binary"]
    KNOps --> Reduction["Reduction & Norm"]
    KNOps --> Comm["Communication & Custom"]
    
    IO --> KN_INPUT_OP["KN_INPUT_OP [1001]"]
    IO --> KN_OUTPUT_OP["KN_OUTPUT_OP [1002]"]
    
    MatMul --> KN_MATMUL_OP["KN_MATMUL_OP [1003]"]
    
    ElemUnary --> KN_EXP_OP["KN_EXP_OP [1100]"]
    ElemUnary --> KN_SILU_OP["KN_SILU_OP [1104]"]
    ElemUnary --> KN_RELU_OP["KN_RELU_OP [1150]"]
    ElemUnary --> KN_CLAMP_OP["KN_CLAMP_OP [1151]"]
    
    ElemBinary --> KN_ADD_OP["KN_ADD_OP [1200]"]
    ElemBinary --> KN_MUL_OP["KN_MUL_OP [1201]"]
    
    Reduction --> KN_REDUCTION_0["KN_REDUCTION_0_OP [1300]"]
    Reduction --> KN_RMS_NORM["KN_RMS_NORM_OP [1350]"]
    
    Comm --> KN_ALLREDUCE["KN_ALLREDUCE_OP [1900]"]
    Comm --> KN_CUSTOMIZED["KN_CUSTOMIZED_OP [1999]"]
```

**Sources**: [include/mirage/type.h:80-124]()

### ThreadBlock-Level Operator Types (TBOperatorType)

Threadblock-level operators represent fine-grained operations within a single GPU threadblock, primarily interacting with shared memory (SMEM).

```mermaid
graph TD
    TBOps["TBOperatorType [include/mirage/type.h]"]
    
    TBOps --> TBIO["I/O Operations"]
    TBOps --> TBMatMul["Matrix Operations"]
    TBOps --> TBElemUnary["Element-wise Unary"]
    TBOps --> TBElemBinary["Element-wise Binary"]
    TBOps --> TBReduction["Reduction Ops"]
    TBOps --> TBForloop["Forloop Accum"]
    
    TBIO --> TB_INPUT_OP["TB_INPUT_OP [2001]"]
    TBIO --> TB_OUTPUT_OP["TB_OUTPUT_OP [2002]"]
    
    TBMatMul --> TB_MATMUL_OP["TB_MATMUL_OP [2003]"]
    
    TBElemUnary --> TB_EXP_OP["TB_EXP_OP [2100]"]
    TBElemUnary --> TB_SILU_OP["TB_SILU_OP [2104]"]
    TBElemUnary --> TB_MUL_SCALAR_OP["TB_MUL_SCALAR_OP [2103]"]
    
    TBElemBinary --> TB_ADD_OP["TB_ADD_OP [2200]"]
    TBElemBinary --> TB_SUB_OP["TB_SUB_OP [2203]"]
    
    TBReduction --> TB_REDUCTION_0["TB_REDUCTION_0_OP [2301]"]
    TBReduction --> TB_REDUCTION_0_TO_DIMX["TB_REDUCTION_0_TO_DIMX_OP [2304]"]
    TBReduction --> TB_REDUCTION_0_MAX["TB_REDUCTION_0_MAX_OP [2307]"]
    
    TBForloop --> TB_ACCUM_NO_RED["TB_FORLOOP_ACCUM_NO_RED_OP [2500]"]
    TBForloop --> TB_ACCUM_RED_SUM["TB_FORLOOP_ACCUM_RED_LD_SUM_OP [2501]"]
    TBForloop --> TB_ACCUM_MAX["TB_FORLOOP_ACCUM_MAX_OP [2506]"]
```

**Sources**: [include/mirage/type.h:168-229]()

## Operator Implementation and Data Flow

### The Customized Operator Bridge

The `KNCustomizedOp` is the fundamental bridge between the Kernel level and Threadblock level. It allows a sequence of TB operations to be treated as a single Kernel operation.

```mermaid
graph LR
    subgraph "mirage::kernel::Graph [src/kernel/customized.cc]"
        DT1["DTensor A"]
        DT2["DTensor B"]
        CustomOp["KNCustomizedOp"]
    end
    
    subgraph "mirage::threadblock::Graph (inside KNCustomizedOp)"
        TB_In1["TBInputOp 1"]
        TB_In2["TBInputOp 2"]
        TB_MatMul["TB_MATMUL_OP"]
        TB_Out["TBOutputOp"]
    end
    
    DT1 --> TB_In1
    DT2 --> TB_In2
    TB_In1 --> TB_MatMul
    TB_In2 --> TB_MatMul
    TB_MatMul --> TB_Out
    TB_Out -->|"mark_output"| DT3["DTensor C"]
```

- **Creation**: `Graph::create_customized_op` validates that the `threadblock::Graph` inputs align with the provided `DTensor` inputs [src/kernel/customized.cc:58-72]().
- **Data Initialization**: The `KNCustomizedOp` constructor replicates the threadblock graph structure and maps kernel-level `DTensor` inputs to `TBInputOp` instances [src/kernel/customized.cc:92-127]().
- **Output Resolution**: `TBOutputOp` instances within the customized graph are converted back to `DTensor` outputs, which are then allocated in device memory by the kernel graph [src/kernel/customized.cc:129-153]().

**Sources**: [src/kernel/customized.cc:34-154]()

### Element-Wise Unary Implementation

Element-wise unary operators (like `exp`, `square`, `silu`) are implemented at both levels.

- **KN Level**: These operators create a `KNElementUnaryOp` which performs a shape-preserving copy of the input `DTensor` metadata while allocating new device memory for the result [src/kernel/element_unary.cc:160-178]().
- **TB Level**: These operators use an **in-place optimization**. The `TBElementUnaryOp` reuses the shared memory offset of its input tensor for its output tensor [src/threadblock/element_unary.cc:152-167]().

**Sources**: [src/kernel/element_unary.cc:123-151](), [src/threadblock/element_unary.cc:120-143]()

### Element-Wise Binary Implementation

Element-wise binary operators (like `add`, `mul`, `div`) support broadcasting.

- **KN Level**: The `create_elementbinary_op` calculates the broadcasted output shape and allocates new device memory [src/kernel/element_binary.cc:76-100]().
- **TB Level**: The transpiler uses `ElementBinaryKernel` to handle physical position mapping for potentially broadcasted inputs using `DstCoord2SrcCoordGetter` [include/mirage/transpiler/runtime/threadblock/element_binary.h:37-97]().

**Sources**: [src/kernel/element_binary.cc:58-135](), [include/mirage/transpiler/runtime/threadblock/element_binary.h:47-97]()

## Shared Memory Management

Threadblock operators must fit within the GPU's shared memory constraints. The `mirage::threadblock::Graph` manages this via `calculate_shared_memory_usage`.

| Operator Type | SMEM Usage Strategy |
|---------------|---------------------|
| `TB_INPUT_OP` | Allocates SMEM based on `STensor` size unless `store_in_dmem` is true [src/threadblock/graph.cc:100-133](). |
| `TB_MATMUL_OP`| Allocates SMEM for its output tensor [src/threadblock/graph.cc:102-133](). |
| Element-wise Unary | **In-place**: Usage is 0 because it reuses input SMEM [src/threadblock/graph.cc:135-145](). |
| `TB_FORLOOP_ACCUM_NO_RED_OP` | **In-place**: No additional allocation [src/threadblock/graph.cc:147-150](). |
| `TB_FORLOOP_ACCUM_RED_LD_SUM_OP` | Allocates SMEM for the reduction result [src/threadblock/graph.cc:151-159](). |

**Sources**: [src/threadblock/graph.cc:90-181]()

## Operator Fusion Logic

The transpiler identifies opportunities to fuse threadblock operators to minimize shared memory traffic.

- **Fusion Candidates**: Element-wise unary operators and `TB_FORLOOP_ACCUM_NO_RED_OP` are fused with their producer if the producer has exactly one consumer [src/transpiler/resolve_tb_fusion.cc:39-65]().
- **Fusion Chains**: The transpiler constructs `fusion_chain` mappings to group these operators during code generation [src/transpiler/resolve_tb_fusion.cc:67-90]().

**Sources**: [src/transpiler/resolve_tb_fusion.cc:10-91]()

## Operator Summary Table

| Category | Level | Creation Function | Implementation Class |
|----------|-------|-------------------|----------------------|
| I/O | KN | `Graph::new_input` | `KNInputOp` |
| I/O | TB | `Graph::new_input` | `TBInputOp` [src/kernel/customized.cc:119-128]() |
| Matrix | KN | `Graph::matmul` | `KNMatmulOp` [src/kernel/matmul.cc:26-31]() |
| Matrix | TB | `Graph::matmul` | `TBMatmulOp` [src/threadblock/graph.cc:102]() |
| Reduction | KN | `Graph::reduction` | `KNReductionOp` [src/kernel/reduction.cc:26-31]() |
| Reduction | TB | `Graph::reduction` | `TBReductionOp` [src/threadblock/graph.cc:110-118]() |
| Custom | KN | `Graph::customized` | `KNCustomizedOp` [src/kernel/customized.cc:34-40]() |

**Sources**: [include/mirage/type.h:80-229](), [include/mirage/threadblock/graph.h:43-183]()

---

# Page: Superoptimization

# Superoptimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/gated_mlp.py](benchmark/gated_mlp.py)
- [benchmark/group_query_attention.py](benchmark/group_query_attention.py)
- [benchmark/lora.py](benchmark/lora.py)
- [benchmark/moe.py](benchmark/moe.py)
- [benchmark/multi_head_attention.py](benchmark/multi_head_attention.py)
- [benchmark/multi_query_attention.py](benchmark/multi_query_attention.py)
- [benchmark/norm_transformer.py](benchmark/norm_transformer.py)
- [benchmark/qknorm_gqa.py](benchmark/qknorm_gqa.py)
- [benchmark/rmsnorm.py](benchmark/rmsnorm.py)
- [cpp_examples/chameleon.cc](cpp_examples/chameleon.cc)
- [cpp_examples/gated_mlp.cc](cpp_examples/gated_mlp.cc)
- [cpp_examples/rms.cc](cpp_examples/rms.cc)
- [demo/demo_gated_mlp.py](demo/demo_gated_mlp.py)
- [demo/demo_lora.py](demo/demo_lora.py)
- [demo/reference_mugraphs/chameleon.py](demo/reference_mugraphs/chameleon.py)
- [demo/reference_mugraphs/gated_mlp.py](demo/reference_mugraphs/gated_mlp.py)
- [demo/reference_mugraphs/group_query_attention.py](demo/reference_mugraphs/group_query_attention.py)
- [demo/reference_mugraphs/lora.py](demo/reference_mugraphs/lora.py)
- [demo/reference_mugraphs/rms_norm.py](demo/reference_mugraphs/rms_norm.py)
- [include/mirage/search/abstract_expr/abstract_expr.h](include/mirage/search/abstract_expr/abstract_expr.h)
- [include/mirage/search/config.h](include/mirage/search/config.h)
- [include/mirage/search/dim_strategy.h](include/mirage/search/dim_strategy.h)
- [include/mirage/search/op_utils.h](include/mirage/search/op_utils.h)
- [include/mirage/search/search.h](include/mirage/search/search.h)
- [include/mirage/search/search_c.h](include/mirage/search/search_c.h)
- [include/mirage/search/search_context.h](include/mirage/search/search_context.h)
- [include/mirage/utils/containers.h](include/mirage/utils/containers.h)
- [include/mirage/utils/fingerprint_functions.h](include/mirage/utils/fingerprint_functions.h)
- [src/kernel/cuda/customized_kernel.cu](src/kernel/cuda/customized_kernel.cu)
- [src/kernel/cuda/element_unary_kernel.cu](src/kernel/cuda/element_unary_kernel.cu)
- [src/kernel/input.cc](src/kernel/input.cc)
- [src/search/abstract_expr/abstract_expr.cc](src/search/abstract_expr/abstract_expr.cc)
- [src/search/config.cc](src/search/config.cc)
- [src/search/dim_strategy.cc](src/search/dim_strategy.cc)
- [src/search/op_utils.cc](src/search/op_utils.cc)
- [src/search/search.cc](src/search/search.cc)
- [src/search/search_c.cc](src/search/search_c.cc)
- [src/search/search_context.cc](src/search/search_context.cc)

</details>



## Purpose and Scope

Mirage is a multi-level superoptimizer designed for tensor algebra and LLM inference. The superoptimization system automatically searches for optimal graph implementations by generating multiple equivalent graph variants, verifying their functional correctness, and selecting the best-performing one through empirical profiling. The system operates on two levels: high-level kernel graphs (KNGraph) and fine-grained threadblock graphs (TBGraph).

This page details the implementation of the search algorithm, the verification strategies (probabilistic and formal), and the profiling orchestration that enables zero-overhead execution of complex fused kernels.

## Superoptimization Entry Point

The primary entry point for the superoptimizer is the `superoptimize()` method on the `KNGraph` class. This method coordinates the search, verification, and profiling phases. At the C++ level, the `KernelGraphGenerator` class in `src/search/search.cc` implements the core generation logic [src/search/search.cc:20-41]().

**Superoptimization Pipeline Overview**

```mermaid
graph TB
    Input["mirage::kernel::Graph"]
    Config["mirage::search::GeneratorConfig"]
    Search["mirage::search::KernelGraphGenerator"]
    Verify["mirage::search::Verifier"]
    Transpile["mirage::kernel::Graph::generate_cuda_program"]
    Profile["mirage::kernel::Graph::profile"]
    Select["Minimum Latency Selection"]
    Output["Optimized mirage::kernel::Graph"]
    
    Input --> Config
    Config --> Search
    Search --> Verify
    Verify -->|"Valid Variant"| Transpile
    Transpile --> Profile
    Profile --> Select
    Select --> Output
```
Sources: [src/search/search.cc:20-41](), [src/search/search_c.cc:15-116]()

## Verification Strategies

Mirage ensures that discovered graph variants are functionally equivalent to the input computation graph using two distinct strategies.

### Probabilistic Verification

The `ProbabilisticVerifier` uses random input testing to verify equivalence. It computes "fingerprints" for tensors using a modular arithmetic system designed to minimize collisions while remaining computationally efficient on GPUs.

| Feature | Description |
| :--- | :--- |
| **Fingerprint Type** | `mirage::type::FPType` (uint32_t) |
| **Primes** | Uses two large primes `FP_P` and `FP_Q` for CRT-like verification [include/mirage/utils/fingerprint_functions.h:44-45]() |
| **GPU Acceleration** | `compute_customizedop_fingerprint` kernel executes TB graphs on fingerprints [src/kernel/cuda/customized_kernel.cu:46-55]() |
| **Lookup Tables** | Pre-computed tables for non-linear ops like `exp`, `sqrt`, and `div` [include/mirage/utils/fingerprint_functions.h:53-54]() |

Fingerprint calculation functions for operations like `add`, `mul`, `exp`, and `silu` are defined in `include/mirage/utils/fingerprint_functions.h` [include/mirage/utils/fingerprint_functions.h:35-93](). For customized operators, the system deserializes parameters to execute the logic within a CUDA kernel [src/kernel/cuda/customized_kernel.cu:96-150]().

Sources: [src/kernel/cuda/customized_kernel.cu:46-150](), [include/mirage/utils/fingerprint_functions.h:35-154](), [src/kernel/cuda/element_unary_kernel.cu:36-65]()

### Formal Verification

The `FormalVerifier` leverages the Z3 SMT solver and an e-graph-based expression rewriting system (using the `egg` library) to mathematically prove equivalence. The system represents computations as `AbstractExpr` objects [include/mirage/search/abstract_expr/abstract_expr.h:28-35]().

```mermaid
graph TB
    Graph["mirage::kernel::Graph"]
    Eval["mirage::search::abstract_expr_eval"]
    Expr["mirage::search::AbstractExpr"]
    Egg["mirage::search::egg_equiv"]
    Z3["z3::context"]
    Result["Equivalence Proof"]

    Graph --> Eval
    Eval --> Expr
    Expr --> Egg
    Expr --> Z3
    Egg --> Result
    Z3 --> Result
```
Sources: [include/mirage/search/abstract_expr/abstract_expr.h:1-207](), [src/search/search.cc:156-171]()

## Graph Search and Variant Generation

The search process is managed by `KernelGraphGenerator`, which explores the space of possible kernel and threadblock configurations using a depth-first search (DFS) with pruning.

### Search Algorithm Implementation

The core logic resides in `generate_next_operator()`, which recursively builds candidate graphs [src/search/search.cc:129-134](). It manages multithreading by spawning tasks when the search depth is below a threshold [src/search/search.cc:144-154]().

```cpp
void KernelGraphGenerator::generate_next_operator(
    SearchContext &c,
    std::function<bool(SearchContext const &)> const &verify,
    std::vector<SerializedSearchContext> &verified_graphs,
    size_t search_depth,
    bool is_a_new_thread_start)
```

**Key Search Pruning Mechanisms:**

1.  **Abstract Expression Pruning**: Before adding an operator, the system checks if its symbolic output expression is valid using `check_abstract_expr()` [src/search/search.cc:170-171]().
2.  **Order-Based Pruning**: Enforces a canonical ordering of operators using the `Order` class to avoid exploring symmetric graphs [src/search/search.cc:81-90]().
3.  **Dimension Strategy**: The `DimStrategy` class limits the search to valid hardware configurations such as grid dimensions and block dimensions based on the input tensor shapes [src/search/dim_strategy.cc:30-147]().

Sources: [src/search/search.cc:129-392](), [src/search/search.cc:81-90](), [src/search/dim_strategy.cc:10-147]()

### Two-Level Search Hierarchy

Mirage distinguishes between high-level kernel operations and low-level threadblock operations.

| Level | Class | Role |
| :--- | :--- | :--- |
| **Kernel (LV_KERNEL)** | `mirage::kernel::Graph` | Defines device-memory operations (Matmul, Add, etc.) and `KN_CUSTOMIZED_OP`. |
| **Threadblock (LV_THREADBLOCK)** | `mirage::threadblock::Graph` | Defines shared-memory operations within a `KN_CUSTOMIZED_OP`. |

**Search Context Transition:**
When the search encounters a `KN_CUSTOMIZED_OP` at the kernel level, it transitions to `LV_THREADBLOCK` to generate the internal threadblock-level graph [src/search/search.cc:210-220](). Once the threadblock graph is completed with a valid `TB_OUTPUT_OP`, it returns to the kernel level to continue exploration [src/search/search.cc:375-391]().

Sources: [src/search/search.cc:173-279](), [src/search/search.cc:280-391](), [include/mirage/search/search_context.h:18-35]()

## Search Configuration

The `GeneratorConfig` class controls the search space, specifying which operators to explore and the constraints on graph depth [src/search/config.cc:6-67]().

| Parameter | Default Value | Description |
| :--- | :--- | :--- |
| `max_num_kernel_graph_op` | 5 | Max operators in a KNGraph [src/search/config.cc:9]() |
| `max_num_threadblock_graph_op` | 9 | Max operators in a TBGraph [src/search/config.cc:8]() |
| `knop_to_explore` | Matmul, Exp, Add, etc. | List of enabled high-level ops [src/search/config.cc:15-30]() |
| `tbop_to_explore` | Matmul, Reduction, etc. | List of enabled threadblock ops [src/search/config.cc:31-50]() |
| `search_thread` | 16 | Number of parallel search threads [src/search/config.cc:13]() |

The configuration can be specialized for specific workloads like attention or LoRA using `enable_attention_specific_optimization()` and `enable_concat_matmul_transformation()` [src/search/config.cc:69-79]().

Sources: [src/search/config.cc:6-67](), [include/mirage/search/config.h:35-70]()

## Key System Components

### Symbolic Graph Representation

Mirage uses symbolic graphs to represent the search space before instantiation.

| Class | Source |
| :--- | :--- |
| `SymbolicKNGraph` | [include/mirage/search/symbolic_graph/symbolic_graph.h:111-125]() |
| `SymbolicTBGraph` | [include/mirage/search/symbolic_graph/symbolic_graph.h:127-143]() |
| `AbstractExpr` | [include/mirage/search/abstract_expr/abstract_expr.h:28-35]() |

### Operator Utilities

The `op_utils` module provides helper functions to determine operator properties and instantiate them during search.

| Function | Role |
| :--- | :--- |
| `is_binary` / `is_unary` | Identifies operator arity for input mapping [src/search/op_utils.cc:7-68]() |
| `get_input_number` | Returns required input count for an `OperatorType` [src/search/op_utils.cc:70-91]() |
| `create_op` | Factory function to instantiate operators in a `Graph` [src/search/op_utils.cc:93-147]() |

Sources: [src/search/op_utils.cc:7-147](), [include/mirage/search/op_utils.h:1-61]()

---

# Page: Persistent Kernel System

# Persistent Kernel System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.md](README.md)
- [demo/demo_chameleon_attn.py](demo/demo_chameleon_attn.py)
- [demo/demo_group_query_attention.py](demo/demo_group_query_attention.py)
- [demo/demo_llama3-8b.py](demo/demo_llama3-8b.py)
- [include/mirage/kernel/task_register.h](include/mirage/kernel/task_register.h)
- [include/mirage/persistent_kernel/persistent_kernel.cuh](include/mirage/persistent_kernel/persistent_kernel.cuh)
- [include/mirage/persistent_kernel/runtime_header.h](include/mirage/persistent_kernel/runtime_header.h)
- [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh](include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh)
- [include/mirage/persistent_kernel/tma.cuh](include/mirage/persistent_kernel/tma.cuh)
- [python/mirage/mpk/persistent_kernel.py](python/mirage/mpk/persistent_kernel.py)
- [src/kernel/graph.cc](src/kernel/graph.cc)
- [src/kernel/runtime.cc](src/kernel/runtime.cc)
- [src/kernel/task_register.cc](src/kernel/task_register.cc)

</details>



The Persistent Kernel System (also known as Mirage Persistent Kernel or MPK) is Mirage's core runtime infrastructure that transforms entire LLM inference workloads into a single persistent GPU megakernel. This architecture eliminates kernel launch overhead and CPU-GPU synchronization by executing all computation and communication within one long-running GPU kernel using a task-graph-based execution model.

**Key Innovation**: Instead of launching hundreds of small CUDA kernels for each LLM operation (attention, linear layers, normalization, etc.), MPK compiles the entire computation into a single persistent kernel where worker threads execute tasks and scheduler threads manage dependencies—all without returning control to the CPU.

**Performance Impact**: This approach reduces LLM inference latency by 1.2× to 6.7× compared to traditional kernel-launch-based approaches, particularly benefiting scenarios with small batch sizes where kernel launch overhead dominates [README.md:14-14]().

**Scope**: This page provides an overview of the Persistent Kernel System architecture and execution model. For detailed information, see:
- [Architecture and Design](#3.1) — Deep dive into the persistent kernel architecture: workers, schedulers, task/event model, and execution flow.
- [Python API and Layer Definitions](#3.2) — Documentation of the `PersistentKernel` Python API and available layer operations (embed, rmsnorm, linear, attention, etc.) [python/mirage/mpk/persistent_kernel.py:47-94]().
- [Task Graph Generation and Runtime](#3.3) — Explanation of how computational graphs are converted to task graphs, event creation, and runtime initialization [src/kernel/runtime.cc:76-162]().
- [Worker and Scheduler Execution](#3.4) — Detailed explanation of the worker CTA execution loop, scheduler CTA event processing, and producer-consumer model [include/mirage/persistent_kernel/persistent_kernel.cuh:109-142]().
- [CUDA Kernel Implementations](#3.5) — Overview of the architecture-specific CUDA kernel implementations for various operations, linking to child pages for linear algebra, attention, and Hopper/Blackwell optimizations.
- [Paged KV-Cache Management](#3.6) — Explanation of the paged KV-cache architecture for efficient memory usage in attention mechanisms [include/mirage/persistent_kernel/persistent_kernel.cuh:164-170]().
- [Speculative Decoding](#3.7) — Documentation of promptlookup, lookahead, and Eagle3 speculative decoding strategies for faster token generation [python/mirage/mpk/persistent_kernel.py:12-15]().
- [Multi-GPU Support](#3.8) — Explanation of multi-GPU execution using NVSHMEM, remote schedulers, and allreduce operations [include/mirage/persistent_kernel/persistent_kernel.cuh:23-41]().

## Architecture Overview

The Persistent Kernel System architecture consists of three main layers: the Python API layer for defining computation, the compilation layer for generating task graphs and CUDA code, and the GPU runtime layer for execution.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Python_API_Layer"
        PersistentKernel["PersistentKernel<br/>(persistent_kernel.py)"]
        LayerAPIs["Layer APIs:<br/>rmsnorm_linear_layer()<br/>attention_layer()<br/>new_tensor()"]
    end
    
    subgraph "Compilation_Layer"
        KNGraph["kernel::Graph<br/>(graph.cc)"]
        TaskRegister["TaskRegister<br/>(task_register.cc)"]
        TaskJSON["task_graph.json<br/>(TaskDesc[], EventDesc[])"]
        CUDACode["Generated CUDA:<br/>persistent_kernel.cu"]
        NVCC["nvcc compilation<br/>→ __mirage_launcher.so"]
    end
    
    subgraph "GPU_Runtime_Layer"
        init_kernel["init_kernel()"]
        prepare_kernel["prepare_kernel()"]
        PersistentKernel_GPU["Persistent Megakernel:<br/>execute_worker() +<br/>execute_scheduler()"]
    end
    
    subgraph "Runtime_Structures"
        RuntimeConfig["RuntimeConfig<br/>(runtime_header.h)"]
        TaskDesc_Array["TaskDesc*<br/>all_tasks"]
        EventDesc_Array["EventDesc*<br/>all_events"]
        EventCounters["EventCounter*<br/>all_event_counters"]
    end
    
    PersistentKernel --> LayerAPIs
    LayerAPIs --> KNGraph
    KNGraph --> TaskRegister
    TaskRegister --> TaskJSON
    TaskRegister --> CUDACode
    CUDACode --> NVCC
    TaskJSON --> NVCC
    
    NVCC --> init_kernel
    NVCC --> prepare_kernel
    NVCC --> PersistentKernel_GPU
    
    RuntimeConfig --> TaskDesc_Array
    RuntimeConfig --> EventDesc_Array
    RuntimeConfig --> EventCounters
    
    init_kernel --> RuntimeConfig
    prepare_kernel --> RuntimeConfig
    PersistentKernel_GPU --> RuntimeConfig
```

**Architecture Layers**:

1. **Python API Layer**: User-facing interface for defining LLM computations using high-level layer primitives [python/mirage/mpk/persistent_kernel.py:47-94]().
2. **Compilation Layer**: Transforms Python layer definitions into task graphs and optimized CUDA code via the `TaskRegister` [src/kernel/task_register.cc:36-47]().
3. **GPU Runtime Layer**: Single persistent kernel executing tasks via worker/scheduler pattern [include/mirage/persistent_kernel/persistent_kernel.cuh:109-142]().
4. **Runtime Structures**: Shared memory structures coordinating execution between threads [include/mirage/persistent_kernel/runtime_header.h:43-100]().

**Sources**: [python/mirage/mpk/persistent_kernel.py:21-167](), [src/kernel/graph.cc:29-40](), [include/mirage/persistent_kernel/persistent_kernel.cuh:1-142](), [include/mirage/persistent_kernel/runtime_header.h:43-100](), [src/kernel/task_register.cc:36-47]()

## Core Concepts

### Task-Based Execution Model

The Persistent Kernel System replaces traditional kernel launches with a task-based execution model where the CPU launches the megakernel once, and the GPU manages its own execution flow.

**Traditional Approach**: Each LLM operation (embedding, attention, MLP) launches a separate kernel, incurring ~5-10μs overhead per launch plus CPU-GPU synchronization.

**Persistent Kernel Approach**: A single megakernel runs continuously on the GPU, with internal task scheduling eliminating launch overhead and CPU involvement.

**Sources**: [include/mirage/persistent_kernel/persistent_kernel.cuh:109-142](), [include/mirage/persistent_kernel/runtime_header.h:101-190](), [README.md:14-14]()

### Task Graph Structure

Computation is represented as a directed acyclic graph (DAG) of tasks connected by events. The `TaskDesc` structure contains pointers to inputs and outputs, and links to events for synchronization [include/mirage/persistent_kernel/runtime_header.h:79-82]().

**Task Types** (defined in [include/mirage/persistent_kernel/runtime_header.h:84-201]()):
- `TASK_EMBEDDING`: Token embedding lookup.
- `TASK_RMS_NORM_LINEAR`: Fused RMSNorm and Linear layer.
- `TASK_PAGED_ATTENTION_HOPPER`: Hopper-optimized paged attention.
- `TASK_MLA_DECODE_SM100`: Blackwell-optimized MLA decode for DeepSeek models.
- `TASK_MOE_W13_FP8_SM100`: FP8 Mixture-of-Experts kernel for Blackwell.
- `TASK_EAGLE3_COMMIT`: Speculative decoding commit operation.

**Event Types** (defined in [include/mirage/persistent_kernel/runtime_header.h:203-211]()):
- `EVENT_LAUNCH_TASKS`: Launch small number of tasks.
- `EVENT_LAUNCH_MASSIVE_TASKS`: Launch large batch of tasks.
- `EVENT_END_OF_TASK_GRAPH`: End of current inference step.

**Sources**: [include/mirage/persistent_kernel/runtime_header.h:84-211](), [src/kernel/runtime.cc:30-41]()

## Worker-Scheduler Pattern

The persistent kernel employs a producer-consumer pattern with worker CTAs (Cooperative Thread Arrays) executing tasks and scheduler CTAs managing task dispatch.

**Key Functions**:
- `_execute_task()` [include/mirage/persistent_kernel/persistent_kernel.cuh:109-111](): Dispatches a `TaskDesc` to its specific CUDA implementation.
- `init_kernel()` [include/mirage/persistent_kernel/persistent_kernel.cuh:143-187](): Single-threaded metadata and page manager initialization.
- `prepare_kernel()` [include/mirage/persistent_kernel/persistent_kernel.cuh:189-216](): Parallel queue and counter initialization.

### GPU Thread Allocation

The persistent kernel allocates GPU threadblocks as workers and schedulers. Blackwell B200 has 148 SMs, so `MAX_NUM_WORKERS` is set to 160 to ensure full utilization [include/mirage/persistent_kernel/runtime_header.h:82]().

| Component | Threads per CTA | Function |
|-----------|-----------------|----------|
| **Workers** | 256 (Hopper/Blackwell), 128 (Ampere) | Execute computational tasks |
| **Schedulers** | 32 per scheduler | Dispatch tasks and manage events |
| **Init Kernel** | 128 | Metadata initialization |

**Thread Configuration** (defined in [include/mirage/persistent_kernel/persistent_kernel.cuh:63-73]()):
```cpp
#if defined(MIRAGE_GRACE_HOPPER) || defined(MIRAGE_GRACE_BLACKWELL)
#define WORKER_NUM_THREADS 256
#else
#define WORKER_NUM_THREADS 128
#endif
```

**Sources**: [include/mirage/persistent_kernel/persistent_kernel.cuh:63-73](), [include/mirage/persistent_kernel/runtime_header.h:82-100]()

## Compilation and Execution Flow

The Persistent Kernel System transforms Python layer definitions into an executable megakernel through a multi-stage compilation process.

**Compilation Steps** (implemented in [python/mirage/mpk/persistent_kernel.py:184-216]()):

1. **Task Graph Generation**: Converts Python layer definitions to task graph JSON and CUDA code.
2. **Python Wrapper Generation**: Creates a Python extension module (`__mirage_launcher`) wrapping initialization and launch functions [python/mirage/mpk/persistent_kernel.py:21-167]().
3. **NVCC Compilation**: Compiles CUDA code with architecture-specific flags (e.g., `-arch=sm_90a` for Hopper, `-arch=sm_100` for Blackwell) [python/mirage/mpk/persistent_kernel.py:200-220]().
4. **Runtime Initialization**: `init_func` allocates GPU memory and initializes structures [python/mirage/mpk/persistent_kernel.py:45-111]().

**Sources**: [python/mirage/mpk/persistent_kernel.py:21-220](), [src/kernel/task_register.cc:36-47]()

## Integration with Mirage System

The Persistent Kernel System integrates with the `KNGraph` for high-level graph management and `TaskRegister` for kernel code generation.

**Graph API vs Persistent Kernel API**:
- **Graph API** (`KNGraph`/`TBGraph`): Low-level operators for matmul, reduction, etc. [src/kernel/graph.cc:49-78]().
- **Persistent Kernel API**: High-level LLM layers like `rmsnorm_linear_layer` and `attention_layer` registered via `TaskRegister` [src/kernel/task_register.cc:49-172]().

**Sources**: [src/kernel/graph.cc:49-78](), [src/kernel/task_register.cc:49-172](), [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh:1-62]()

## Execution Modes and Configuration

### Supported Execution Modes

The Persistent Kernel System supports different execution modes for various deployment scenarios [python/mirage/mpk/persistent_kernel.py:153]():

- **Offline**: Batched inference mode.
- **Online / Online Pinned**: Low-latency streaming modes.
- **Multi-Turn**: Conversational state management.

**Hardware Support**:
- **Hopper**: Enabled via `MIRAGE_GRACE_HOPPER` with TMA support [include/mirage/persistent_kernel/tma.cuh:31-37]().
- **Blackwell**: Enabled via `MIRAGE_GRACE_BLACKWELL` with SM100 PTX, 2SM multicast, and FP8 optimizations [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh:22-62]().

**Sources**: [python/mirage/mpk/persistent_kernel.py:153-182](), [include/mirage/persistent_kernel/tma.cuh:31-37](), [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh:22-62]()

---

# Page: Architecture and Design

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/kernel/annotated_graph.h](include/mirage/kernel/annotated_graph.h)
- [include/mirage/kernel/task_register.h](include/mirage/kernel/task_register.h)
- [include/mirage/persistent_kernel/mpk_atoms.cuh](include/mirage/persistent_kernel/mpk_atoms.cuh)
- [include/mirage/persistent_kernel/persistent_kernel.cuh](include/mirage/persistent_kernel/persistent_kernel.cuh)
- [include/mirage/persistent_kernel/runtime_header.h](include/mirage/persistent_kernel/runtime_header.h)
- [include/mirage/persistent_kernel/tasks/ampere/identity.cuh](include/mirage/persistent_kernel/tasks/ampere/identity.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/reduction.cuh](include/mirage/persistent_kernel/tasks/ampere/reduction.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/task_header.cuh](include/mirage/persistent_kernel/tasks/ampere/task_header.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh](include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh)
- [include/mirage/persistent_kernel/tma.cuh](include/mirage/persistent_kernel/tma.cuh)
- [python/mirage/mpk/persistent_kernel.py](python/mirage/mpk/persistent_kernel.py)
- [src/kernel/annotated_graph.cc](src/kernel/annotated_graph.cc)
- [src/kernel/graph.cc](src/kernel/graph.cc)
- [src/kernel/runtime.cc](src/kernel/runtime.cc)
- [src/kernel/task_register.cc](src/kernel/task_register.cc)
- [tests/runtime_python/test_mode/test_case2_case3_negative_testmode.py](tests/runtime_python/test_mode/test_case2_case3_negative_testmode.py)

</details>



## Purpose and Scope

This document describes the core architecture and design principles of the PersistentKernel system, which enables entire LLM inference workloads to execute as a single persistent GPU megakernel. The focus is on the fundamental execution model, task graph representation, worker-scheduler pattern, and runtime data structures.

For information about the Python API for defining layers, see [Python API and Layer Definitions](3.2). For details on task graph generation and compilation, see [Task Graph Generation and Runtime](3.3). For worker and scheduler implementation details, see [Worker and Scheduler Execution](3.4).

## Overview: The Single Megakernel Approach

The PersistentKernel system implements LLM inference as a single, long-running GPU kernel that remains resident throughout the entire generation process. This approach eliminates per-iteration kernel launch overhead and enables fine-grained task scheduling entirely on the GPU without CPU intervention.

```mermaid
graph TB
    subgraph "Traditional Approach"
        CPU1["CPU Launch Loop"]
        K1["Kernel 1<br/>(Embedding)"]
        K2["Kernel 2<br/>(Attention)"]
        K3["Kernel 3<br/>(MLP)"]
        K4["Kernel 4<br/>(Output)"]
        
        CPU1 -->|"Launch"| K1
        K1 -->|"Return"| CPU1
        CPU1 -->|"Launch"| K2
        K2 -->|"Return"| CPU1
        CPU1 -->|"Launch"| K3
        K3 -->|"Return"| CPU1
        CPU1 -->|"Launch"| K4
        K4 -->|"Return"| CPU1
    end
    
    subgraph "PersistentKernel Approach"
        CPU2["CPU<br/>(One-time Launch)"]
        MEGA["Single Megakernel<br/>(Persistent Execution)"]
        
        WORKERS["Worker CTAs<br/>(Execute Tasks)"]
        SCHEDULERS["Scheduler CTAs<br/>(Manage Events)"]
        TASKS["Task Queue<br/>(Embed, Attn, MLP, Output)"]
        
        CPU2 -->|"Launch Once"| MEGA
        MEGA --> WORKERS
        MEGA --> SCHEDULERS
        WORKERS <-->|"Event-Driven"| SCHEDULERS
        SCHEDULERS -->|"Dispatch"| TASKS
        TASKS -->|"Execute"| WORKERS
    end
```

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:442-724](), [python/mirage/mpk/persistent_kernel.py:21-167]()

## Task Graph Execution Model

The execution model is based on a directed acyclic graph (DAG) of **tasks** connected by **events**. Each iteration of LLM inference executes the same task graph with different input data.

### Tasks and Events

```mermaid
graph LR
    subgraph "Task Graph Structure"
        T1["Task 1<br/>(Embedding)"]
        T2["Task 2<br/>(RMSNorm+Linear)"]
        T3["Task 3<br/>(Attention)"]
        T4["Task 4<br/>(Linear+Residual)"]
        T5["Task 5<br/>(Argmax)"]
        
        E1["Event 1"]
        E2["Event 2"]
        E3["Event 3"]
        E4["Event 4"]
        
        T1 -->|"Triggers"| E1
        E1 -->|"Launches"| T2
        T2 -->|"Triggers"| E2
        E2 -->|"Launches"| T3
        T3 -->|"Triggers"| E3
        E3 -->|"Launches"| T4
        T4 -->|"Triggers"| E4
        E4 -->|"Launches"| T5
    end
    
    subgraph "Iteration Mechanism"
        IT1["Iteration 0"]
        IT2["Iteration 1"]
        IT3["Iteration 2"]
        END["End Event"]
        
        IT1 --> IT2
        IT2 --> IT3
        IT3 --> END
    end
```

A **Task** (`TaskDesc`) represents a unit of computation (e.g., attention, linear layer) with:
- `task_type`: Identifies the kernel to execute (e.g., `TASK_ATTENTION_1`, `TASK_LINEAR`) [include/mirage/persistent_kernel/runtime_header.h:84-204]()
- `variant_id`: Selects among multiple implementations of the same task type [include/mirage/persistent_kernel/runtime_header.h:195-195]()
- `input_ptrs`/`output_ptrs`: Pointers to input and output tensors [include/mirage/persistent_kernel/runtime_header.h:196-197]()
- `trigger_event`: Event to signal when task completes [include/mirage/persistent_kernel/runtime_header.h:198-198]()
- `dependent_event`: Event to wait for before executing [include/mirage/persistent_kernel/runtime_header.h:199-199]()

An **Event** (`EventDesc`) represents a synchronization point with:
- `event_type`: `EVENT_LAUNCH_TASKS`, `EVENT_LAUNCH_MASSIVE_TASKS`, `EVENT_END_OF_TASK_GRAPH`, etc. [include/mirage/persistent_kernel/runtime_header.h:212-223]()
- `num_triggers`: Number of tasks that must trigger this event [include/mirage/persistent_kernel/runtime_header.h:226-226]()
- `first_task_id`/`last_task_id`: Range of tasks to launch when event fires [include/mirage/persistent_kernel/runtime_header.h:227-228]()

**Sources:** [include/mirage/persistent_kernel/runtime_header.h:84-228](), [src/kernel/runtime.cc:76-162]()

### Task and Event Data Structures

| Structure | Key Fields | Purpose |
|-----------|-----------|---------|
| `TaskDesc` | `task_type`, `variant_id`, `input_ptrs[7]`, `output_ptrs[3]`, `trigger_event`, `dependent_event` | Compact task descriptor loaded into shared memory for execution [include/mirage/persistent_kernel/runtime_header.h:193-204]() |
| `FullTaskDesc` | Same as `TaskDesc` plus `TensorDesc` metadata | Full task descriptor with tensor shapes/strides, used during compilation [include/mirage/persistent_kernel/runtime_header.h:243-254]() |
| `EventDesc` | `event_type`, `num_triggers`, `first_task_id`, `last_task_id` | Event descriptor defining synchronization and task launching behavior [include/mirage/persistent_kernel/runtime_header.h:225-231]() |
| `TensorDesc` | `num_dims`, `base_ptr`, `dim[]`, `stride[]`, `tma_desc_ptrs[]` | Tensor metadata including TMA descriptors for Hopper/Blackwell [include/mirage/persistent_kernel/runtime_header.h:233-241]() |

**Sources:** [include/mirage/persistent_kernel/runtime_header.h:193-254]()

### Iteration Management

Tasks are identified by a 64-bit `TaskId` encoding both iteration number and position:
- **Upper 32 bits**: Iteration number
- **Lower 32 bits**: Position index in task array

```c++
// From runtime_header.h
typedef unsigned long long int TaskId; // [include/mirage/persistent_kernel/runtime_header.h:68-68]
// From persistent_kernel.cuh
__device__ __forceinline__ TaskId compute_task_id(size_t iteration_num,
                                                  size_t position_index) {
  return ((iteration_num << 32) | position_index);
} // [include/mirage/persistent_kernel/persistent_kernel.cuh:138-141]
```

This encoding allows the same task graph to execute multiple iterations (e.g., generating multiple tokens) with the same physical tasks but different iteration counts. Event counters track how many times an event has been triggered to determine when to fire for a given iteration.

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:138-141](), [include/mirage/persistent_kernel/runtime_header.h:68-72]()

## Worker-Scheduler Pattern

The megakernel uses a worker-scheduler architecture where **workers** execute computational tasks and **schedulers** manage the event-driven task graph execution.

```mermaid
graph TB
    subgraph "GPU Execution Model"
        subgraph "Worker CTAs"
            W1["Worker 0"]
            W2["Worker 1"]
            W3["Worker ..."]
            WN["Worker N-1"]
        end
        
        subgraph "Scheduler CTAs"
            S1["Scheduler 0"]
            S2["Scheduler 1"]
            S3["Scheduler ..."]
            SM["Global Scheduler"]
        end
        
        subgraph "Shared State (Device Memory)"
            WQ["Worker Queues<br/>(TaskId arrays)"]
            SQ["Scheduler Queues<br/>(EventId arrays)"]
            EC["Event Counters<br/>(atomic counters)"]
            TASKS["Task Descriptors<br/>(all_tasks array)"]
            EVENTS["Event Descriptors<br/>(all_events array)"]
        end
    end
    
    W1 -->|"1. Fetch TaskId"| WQ
    WQ -->|"2. Load TaskDesc"| TASKS
    W1 -->|"3. Execute Task"| COMPUTE["Computation<br/>(Attention, Linear, etc.)"]
    W1 -->|"4. Increment Counter"| EC
    EC -->|"5. Fire EventId"| SQ
    S1 -->|"6. Fetch EventId"| SQ
    SQ -->|"7. Load EventDesc"| EVENTS
    S1 -->|"8. Enqueue Tasks"| WQ
```

### Worker Threads

Workers (one per SM, up to `MAX_NUM_WORKERS` [include/mirage/persistent_kernel/runtime_header.h:82-82]()) continuously:
1. **Fetch** the next `TaskId` from their queue using acquire semantics via `ld_acquire_gpu_u64` [include/mirage/persistent_kernel/mpk_atoms.cuh:49-54]().
2. **Load** the corresponding `TaskDesc` into shared memory.
3. **Wait** for `dependent_event` if specified by polling the `all_event_counters` [include/mirage/persistent_kernel/runtime_header.h:277-277]().
4. **Execute** the task kernel via `_execute_task` [include/mirage/persistent_kernel/persistent_kernel.cuh:109-111]().
5. **Trigger** the `trigger_event` by atomically incrementing its counter using `atom_add_release_gpu_u64` [include/mirage/persistent_kernel/mpk_atoms.cuh:26-35]().

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:442-724](), [include/mirage/persistent_kernel/mpk_atoms.cuh:17-98]()

### Scheduler Threads

Schedulers (configured via `num_local_schedulers` [include/mirage/persistent_kernel/runtime_header.h:258-258]()) continuously:
1. **Fetch** the next `EventId` from their queue.
2. **Load** the corresponding `EventDesc` [include/mirage/persistent_kernel/runtime_header.h:225-231]().
3. **Dispatch** tasks in range `[first_task_id, last_task_id)` to worker queues.
4. Use round-robin distribution across workers to balance load.

Special handling:
- **Massive task events**: `EVENT_LAUNCH_MASSIVE_TASKS` triggers parallel dispatch across multiple schedulers [src/kernel/runtime.cc:158-161]().
- **NVSHMEM events**: Identified by `EVENT_NVSHMEM_TAG` [include/mirage/persistent_kernel/runtime_header.h:75-75](), used for multi-GPU synchronization.

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:727-967](), [src/kernel/runtime.cc:30-40]()

### Queue Management

Worker and scheduler queues use lock-free atomic operations for high performance. Pointers and indices are managed within the `RuntimeConfig` structure [include/mirage/persistent_kernel/runtime_header.h:256-310]().

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:143-187](), [include/mirage/persistent_kernel/runtime_header.h:256-310]()

## Runtime Configuration and Memory Layout

The `RuntimeConfig` structure encapsulates all runtime state needed by workers and schedulers:

```mermaid
graph TB
    subgraph "RuntimeConfig Structure"
        DIMS["Configuration<br/>num_workers<br/>num_local_schedulers<br/>num_remote_schedulers<br/>num_gpus, my_gpu_id"]
        
        QUEUES["Task/Event Queues<br/>worker_queues**<br/>sched_queues**<br/>worker_queue_last_ready_task_id*<br/>sched_queue_last_ready_event_id*"]
        
        DESCS["Descriptors<br/>all_tasks*<br/>all_events*<br/>all_event_counters*<br/>all_event_num_triggers*"]
        
        META["LLM Metadata<br/>step*<br/>tokens*<br/>input_tokens*<br/>output_tokens*<br/>qo_indptr_buffer*<br/>paged_kv_indptr_buffer*<br/>paged_kv_indices_buffer*"]
        
        PROF["Profiling<br/>profiler_buffer*"]
    end
    
    DIMS --> QUEUES
    QUEUES --> DESCS
    DESCS --> META
    META --> PROF
```

| Field | Type | Purpose |
|-------|------|---------|
| `num_workers` | `int` | Number of worker CTAs (typically matches SM count) [include/mirage/persistent_kernel/runtime_header.h:257-257]() |
| `num_local_schedulers` | `int` | Number of local scheduler threads [include/mirage/persistent_kernel/runtime_header.h:258-258]() |
| `all_tasks` | `TaskDesc*` | Array of all task descriptors [include/mirage/persistent_kernel/runtime_header.h:275-275]() |
| `all_events` | `EventDesc*` | Array of all event descriptors [include/mirage/persistent_kernel/runtime_header.h:276-276]() |
| `all_event_counters` | `EventCounter*` | Atomic counters for event synchronization [include/mirage/persistent_kernel/runtime_header.h:277-277]() |
| `worker_queues` | `TaskId**` | Array of worker queue pointers [include/mirage/persistent_kernel/runtime_header.h:265-265]() |
| `step` | `int*` | Current generation step per request [include/mirage/persistent_kernel/runtime_header.h:284-284]() |
| `tokens` | `long long*` | Global token buffer [include/mirage/persistent_kernel/runtime_header.h:285-285]() |

**Sources:** [include/mirage/persistent_kernel/runtime_header.h:256-310]()

## Compilation and Execution Pipeline

The system transforms high-level layer definitions into an executable task graph through multiple stages:

```mermaid
graph TB
    subgraph "Python Space"
        USER["User Model Definition"]
        LAYERS["Layer API Calls<br/>PersistentKernel.linear()<br/>PersistentKernel.attention()"]
        KNG["KNGraph (Kernel-level Graph)"]
    end
    
    subgraph "Graph Transformation"
        CUSTOM["KNCustomizedOp (wraps TBGraph)"]
        TBG["TBGraph (ThreadBlock-level Graph)"]
        REGISTER["TaskRegister register_task_variant()"]
    end
    
    subgraph "Code Generation"
        TRANSPILE["Transpiler generate_task_graph()"]
        TASKGEN["Task/Event Generation"]
        JSON["task_graph.json"]
        CUDA["kernel.cu (Generated CUDA)"]
    end
    
    subgraph "Compilation"
        NVCC["nvcc Compilation"]
        SO["Shared Library (.so)"]
    end
    
    subgraph "Runtime Execution"
        LOAD["Dynamic Loading dlopen()"]
        INIT["init_persistent_kernel()"]
        LAUNCH["launch_persistent_kernel()"]
        GPU["GPU Execution (Workers + Schedulers)"]
    end
    
    USER --> LAYERS
    LAYERS --> KNG
    KNG --> CUSTOM
    CUSTOM --> TBG
    TBG --> REGISTER
    
    KNG --> TRANSPILE
    REGISTER --> TRANSPILE
    TRANSPILE --> TASKGEN
    TASKGEN --> JSON
    TASKGEN --> CUDA
    
    JSON --> NVCC
    CUDA --> NVCC
    NVCC --> SO
    
    SO --> LOAD
    LOAD --> INIT
    INIT --> LAUNCH
    LAUNCH --> GPU
```

### Stage 1: Layer Definition (Python)

Users define layers using the `PersistentKernel` API. Each layer call translates to a set of kernel operators managed within a `KNGraph` [src/kernel/graph.cc:29-33]().

**Sources:** [python/mirage/mpk/persistent_kernel.py:1-151](), [src/kernel/graph.cc:29-78]()

### Stage 2: Task Registration

The `TaskRegister` singleton [src/kernel/task_register.cc:25-34]() generates CUDA code snippets for each task type. For example, `register_embedding_task` uses `CodeKeeper` to emit the template instantiation for `kernel::embedding_kernel` [src/kernel/task_register.cc:75-88]().

**Sources:** [src/kernel/task_register.cc:36-124](), [include/mirage/kernel/task_register.h:24-130]()

### Stage 3: Task Graph Generation

The runtime system converts the computational graph into concrete tasks and events. This involves:
1. **Dependency Analysis**: Determining producer-consumer relationships between `KNOperator` instances.
2. **Event Creation**: Generating `EventDesc` structures using `dfs_create_events_add_tasks` [src/kernel/runtime.cc:76-162]().
3. **Task Slicing**: Mapping individual threadblocks from the grid dimensions to `TaskDesc` objects.

**Sources:** [src/kernel/runtime.cc:76-162](), [src/kernel/graph.cc:185-221]()

### Stage 4: CUDA Compilation

The `get_compile_command` function in Python constructs the `nvcc` command. It handles architecture detection (e.g., `MIRAGE_GRACE_HOPPER` or `MIRAGE_GRACE_BLACKWELL`) and links required libraries like `cutlass` and `nvshmem` [python/mirage/mpk/persistent_kernel.py:168-220]().

**Sources:** [python/mirage/mpk/persistent_kernel.py:155-220]()

### Stage 5: Runtime Execution

The compiled shared library is loaded via a Python C-extension launcher [python/mirage/mpk/persistent_kernel.py:21-151](). The persistent kernel is launched via `launch_persistent_kernel` [python/mirage/mpk/persistent_kernel.py:112-115](), which triggers the `init_kernel` and the main worker loops on the GPU.

**Sources:** [python/mirage/mpk/persistent_kernel.py:21-151](), [include/mirage/persistent_kernel/persistent_kernel.cuh:143-187]()

## Key Design Decisions

### Single Megakernel vs. Multi-Kernel

**Decision**: Execute entire inference as a single persistent kernel.

**Rationale**:
- Eliminates per-layer kernel launch overhead.
- Enables GPU-side scheduling via the worker-scheduler model.
- Reduces host-device synchronization during the generation loop.

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:442-724]()

### Event-Driven vs. Polling

**Decision**: Hybrid approach using events for global scheduling and polling for task-level dependencies.

**Rationale**:
- Events provide efficient notification for large task groups.
- Polling `all_event_counters` with `ld_acquire_gpu_u64` [include/mirage/persistent_kernel/mpk_atoms.cuh:49-54]() offers ultra-low latency synchronization between CTAs without involving the scheduler.

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:498-511](), [include/mirage/persistent_kernel/mpk_atoms.cuh:49-54]()

### Architecture-Specific Optimization

**Decision**: Use specialized tasks and memory paths for different GPU architectures (Ampere, Hopper, Blackwell).

**Rationale**:
- Hopper (SM90) and Blackwell (SM100) introduce hardware features like TMA (Tensor Memory Accelerator).
- The system selects architecture-specific task headers (e.g., `tasks/blackwell/task_header.cuh`) at compile time [include/mirage/persistent_kernel/persistent_kernel.cuh:47-53]().

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:47-72](), [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh:1-62]()

### TMA and Shared Memory Management

**Decision**: Heavy use of TMA for efficient data movement on SM90+.

**Rationale**:
- TMA offloads address calculation to hardware and reduces register pressure.
- `fill_tma_desc` [include/mirage/persistent_kernel/tma.cuh:31-37]() handles the complex descriptor initialization for various data types including FP8 [include/mirage/persistent_kernel/tma.cuh:41-57]().

**Sources:** [include/mirage/persistent_kernel/tma.cuh:1-171]()

---

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:1-200](), [python/mirage/mpk/persistent_kernel.py:1-220](), [include/mirage/persistent_kernel/runtime_header.h:1-310](), [src/kernel/runtime.cc:1-200](), [src/kernel/task_register.cc:1-170](), [include/mirage/persistent_kernel/tma.cuh:1-171]()

---

# Page: Python API and Layer Definitions

# Python API and Layer Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/add-mpk-task/SKILL.md](.claude/skills/add-mpk-task/SKILL.md)
- [.claude/skills/test-mode/SKILL.md](.claude/skills/test-mode/SKILL.md)
- [demo/qwen3/demo.py](demo/qwen3/demo.py)
- [demo/qwen3/models/modeling_qwen3.py](demo/qwen3/models/modeling_qwen3.py)
- [include/mirage/kernel/task_register.h](include/mirage/kernel/task_register.h)
- [include/mirage/persistent_kernel/persistent_kernel.cuh](include/mirage/persistent_kernel/persistent_kernel.cuh)
- [include/mirage/persistent_kernel/runtime_header.h](include/mirage/persistent_kernel/runtime_header.h)
- [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh](include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/allreduce.cuh](include/mirage/persistent_kernel/tasks/hopper/allreduce.cuh)
- [include/mirage/persistent_kernel/tma.cuh](include/mirage/persistent_kernel/tma.cuh)
- [python/mirage/mpk/__init__.py](python/mirage/mpk/__init__.py)
- [python/mirage/mpk/cuda_utils.py](python/mirage/mpk/cuda_utils.py)
- [python/mirage/mpk/models/qwen3/builder.py](python/mirage/mpk/models/qwen3/builder.py)
- [python/mirage/mpk/models/utils.py](python/mirage/mpk/models/utils.py)
- [python/mirage/mpk/mpk.py](python/mirage/mpk/mpk.py)
- [python/mirage/mpk/persistent_kernel.py](python/mirage/mpk/persistent_kernel.py)
- [python/mirage/mpk/profiler_persistent.py](python/mirage/mpk/profiler_persistent.py)
- [src/kernel/graph.cc](src/kernel/graph.cc)
- [src/kernel/runtime.cc](src/kernel/runtime.cc)
- [src/kernel/task_register.cc](src/kernel/task_register.cc)
- [tests/runtime_python/blackwell/sm100_moe_sigmoid/test_topk_sigmoid_testmode.py](tests/runtime_python/blackwell/sm100_moe_sigmoid/test_topk_sigmoid_testmode.py)
- [tests/runtime_python/test_mode/test_fp8_moe_pipeline_testmode.py](tests/runtime_python/test_mode/test_fp8_moe_pipeline_testmode.py)
- [tests/runtime_python/test_mode/test_moe_w13_linear_testmode.py](tests/runtime_python/test_mode/test_moe_w13_linear_testmode.py)
- [tests/runtime_python/test_mode/test_qwen3_mlp_testmode.py](tests/runtime_python/test_mode/test_qwen3_mlp_testmode.py)
- [tests/runtime_python/test_mode/test_rmsnorm_testmode.py](tests/runtime_python/test_mode/test_rmsnorm_testmode.py)

</details>



This page documents the Python API for the PersistentKernel system, which provides a high-level interface for defining and executing LLM inference workloads as GPU-resident megakernels. The `PersistentKernel` class allows users to construct inference graphs by attaching tensors and defining layers, which are then compiled into a task graph and executed on the GPU.

For information about the underlying architecture, see [Architecture and Design](3.1). For details on the generated task graph and runtime execution, see [Task Graph Generation and Runtime](3.3).

## PersistentKernel Class

The `PersistentKernel` class is the main entry point for building and executing persistent kernel workloads. It manages the lifecycle from graph construction to compilation and execution.

### Initialization Parameters

```mermaid
graph TB
    subgraph "PersistentKernel.__init__"
        MODE["mode: str<br/>(offline, online, online_notoken, etc.)"]
        WORLD["world_size: int<br/>mpi_rank: int"]
        WORKERS["num_workers: int<br/>num_local_schedulers: int<br/>num_remote_schedulers: int"]
        SEQ["max_seq_length: int<br/>max_num_batched_requests: int<br/>max_num_batched_tokens: int"]
        PAGES["max_num_pages: int<br/>page_size: int"]
        META["meta_tensors: dict<br/>profiler_tensor: Tensor"]
        CONFIG["eos_token_id: int64<br/>trace_name: str<br/>spec_decode_config"]
    end
    
    subgraph "Internal State"
        KNGRAPH["kn_graph: KNGraph<br/>(computation graph)"]
        COMPILED["_is_compiled: bool"]
        TARGET["target_cc: int<br/>(GPU compute capability)"]
        FUNCS["init_func, launch_func,<br/>finalize_func<br/>(compiled C functions)"]
    end
    
    MODE --> KNGRAPH
    WORLD --> KNGRAPH
    WORKERS --> KNGRAPH
    SEQ --> KNGRAPH
    PAGES --> KNGRAPH
    META --> KNGRAPH
    CONFIG --> KNGRAPH
    
    KNGRAPH --> COMPILED
    COMPILED --> FUNCS
```

The constructor accepts the following key parameters:

| Parameter Category | Parameters | Description |
|-------------------|------------|-------------|
| **Execution Mode** | `mode` | One of `"offline"`, `"online"`, `"online_notoken"`, `"onepass"`, `"online_multi_turn"`, `"online_pinned"` [python/mirage/mpk/persistent_kernel.py:153-153]() |
| **Multi-GPU** | `world_size`, `mpi_rank` | Number of GPUs and current rank for distributed execution |
| **Worker/Scheduler** | `num_workers`, `num_local_schedulers`, `num_remote_schedulers` | Configuration for the worker-scheduler execution model |
| **Sequence Configuration** | `max_seq_length`, `max_num_batched_requests`, `max_num_batched_tokens` | Limits for batching and sequence length |
| **KV-Cache** | `max_num_pages`, `page_size` | Paged KV-cache memory configuration |
| **Meta Tensors** | `meta_tensors` | Dictionary of PyTorch tensors for runtime state (see Meta Tensors section) |
| **Profiling** | `profiler_tensor`, `trace_name` | Optional profiling buffer and trace output name |
| **Speculative Decoding** | `spec_decode_config` | Configuration for speculative decoding strategies |

**Sources:** [python/mirage/mpk/persistent_kernel.py:153-153](), [python/mirage/mpk/persistent_kernel.py:200-220]()

### Execution Modes

The `mode` parameter determines how batches are processed:

- **`offline`**: Processes multiple requests in batches, suitable for offline batch inference.
- **`online`**: Processes requests as they arrive, suitable for online serving.
- **`online_notoken`**: Variant for serving without token-level overhead.
- **`onepass`**: Single-pass execution for benchmarking.
- **`online_pinned`**: Uses pinned CPU-GPU ring buffers for high-performance request handling.

**Sources:** [python/mirage/mpk/persistent_kernel.py:153-153](), [include/mirage/persistent_kernel/persistent_kernel.cuh:150-187]()

## Tensor Management

The PersistentKernel API provides methods for managing tensors in the computation graph, bridging the gap between PyTorch tensors and Mirage `DTensor` objects.

### attach_input Method

Attaches an existing PyTorch tensor to the computation graph:

```mermaid
graph LR
    TORCH["PyTorch Tensor<br/>(host or device)"]
    METHOD["attach_input()<br/>dims, strides, dtype<br/>extracted"]
    DTENSOR["DTensor<br/>(graph node)"]
    ATTACHED["Tensor registered<br/>in kn_graph with name"]
    
    TORCH --> METHOD
    METHOD --> DTENSOR
    DTENSOR --> ATTACHED
```

```python
def attach_input(self, torch_tensor: torch.Tensor, name: str = None) -> DTensor
```

- Extracts dimensions, strides, and dtype from the PyTorch tensor.
- Registers the tensor in the kernel graph (`KNGraph`) with the given name.
- Returns a `DTensor` handle for use in layer definitions.

**Sources:** [python/mirage/mpk/persistent_kernel.py:11-11](), [src/kernel/graph.cc:49-58]()

### new_tensor Method

Creates a new tensor in the computation graph without an initial PyTorch tensor:

```mermaid
graph LR
    DIMS["dims: tuple<br/>dtype: dtype<br/>name: str"]
    METHOD["new_tensor()<br/>io_category specified"]
    DTENSOR["DTensor<br/>(graph node)"]
    
    subgraph "I/O Categories"
        CUDA["cuda_tensor<br/>(standard GPU memory)"]
        NVSHMEM["nvshmem_tensor<br/>(multi-GPU shared memory)"]
    end
    
    DIMS --> METHOD
    METHOD --> DTENSOR
    DTENSOR --> CUDA
    DTENSOR --> NVSHMEM
```

- Creates intermediate or output tensors in the graph.
- `io_category` can be `"cuda_tensor"` or `"nvshmem_tensor"` for multi-GPU scenarios.
- Memory allocation and offsets are managed by the `Graph` class.

**Sources:** [src/kernel/graph.cc:100-119](), [src/kernel/graph.cc:138-159]()

## Layer Definition and Task Registration

Mirage uses a `TaskRegister` singleton to map high-level graph operations to specific CUDA task variants. When a layer is defined in Python, it eventually triggers registration in the C++ backend.

### Task Registration System

The `TaskRegister` class handles the generation of C++ code snippets for the megakernel based on the `threadblock::Graph` (TBGraph) configuration.

```mermaid
graph TB
    subgraph "TaskRegister Class"
        REG_EMB["register_embedding_task"]
        REG_RMS["register_rmsnorm_task"]
        REG_ATTN["register_dflash_attention_sm100_task"]
        VARIANTS["all_task_variants: map<TaskType, vector<string>>"]
    end

    subgraph "Code Generation (transpiler::CodeKeeper)"
        GEN["Generate C++ kernel call string"]
    end

    REG_EMB --> GEN
    REG_RMS --> GEN
    REG_ATTN --> GEN
    GEN --> VARIANTS
```

**Sources:** [src/kernel/task_register.cc:25-47](), [include/mirage/kernel/task_register.h:24-30]()

### Key Layer Operations

#### Embedding Layer
Performs token embedding lookup. The implementation supports reading from the global token buffer or specific input pointers.
- **Task Type:** `TASK_EMBEDDING` [include/mirage/persistent_kernel/runtime_header.h:88-88]()
- **Implementation:** `kernel::embedding_kernel` [src/kernel/task_register.cc:77-80]()

#### RMSNorm Layer
Root Mean Square Layer Normalization.
- **Task Type:** `TASK_RMS_NORM` [include/mirage/persistent_kernel/runtime_header.h:106-106]()
- **Implementation:** `kernel::rms_norm_impl` [src/kernel/task_register.cc:118-123]()

#### Attention Layers (Blackwell/SM100)
Optimized attention for Blackwell GPUs, including Multi-Latent Attention (MLA) and DFlash variants.
- **DFlash Attention:** `TASK_DFLASH_ATTENTION_SM100` [include/mirage/persistent_kernel/runtime_header.h:185-185]()
- **MLA Decode:** `TASK_MLA_DECODE_SM100` [include/mirage/persistent_kernel/runtime_header.h:150-150]()

**Sources:** [src/kernel/task_register.cc:126-171](), [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh:27-35]()

## Model Registry and Builder Pattern

Mirage provides a structured way to register new model architectures using the `@register_model_builder` decorator. This allows the system to resolve model configurations and instantiate the appropriate `GraphBuilder`.

### GraphBuilder Implementation
The `GraphBuilder` (e.g., `Qwen3Builder`) defines how a specific model architecture is constructed in Mirage, including weight loading and layer connectivity.

```python
@register_model_builder("Qwen3", "Qwen/Qwen3-8B")
class Qwen3Builder(GraphBuilder):
    def build_from_config(self, model_config: MirageModelConfig):
        # Define layers, attach weights, and setup KV-cache
        ...
```

**Sources:** [python/mirage/mpk/models/qwen3/builder.py:12-13](), [python/mirage/mpk/models/qwen3/builder.py:28-47]()

### Dynamic Shard Loading
For Large Language Models, Mirage supports dynamic loading of sharded safetensors from Hugging Face, applying Tensor Parallel (TP) or Expert Parallel (EP) slicing during materialization.

- **`BaseDynamicShardLoader`**: Abstract base class for sharded loading [python/mirage/mpk/base_dynamic_shard_loader.py:67-67]().
- **`ShardType`**: Supports `COL_PARALLEL`, `ROW_PARALLEL`, and `EXPERT_PARALLEL` [python/mirage/mpk/base_dynamic_shard_loader.py:54-65]().

**Sources:** [python/mirage/mpk/base_dynamic_shard_loader.py:118-136](), [demo/qwen3/models/qwen3_shard_loader.py:4-4]()

## Runtime Compilation and Launcher

The PersistentKernel system uses a "launcher" module generated at runtime. This module contains C++ wrappers for initializing and launching the persistent megakernel.

### Compiled Launcher Interface
The `HARD_CODE` string defines the Python-C++ bridge:
- `init_func`: Initializes the `RuntimeConfig` and metadata on the GPU [python/mirage/mpk/persistent_kernel.py:29-95]().
- `launch_func`: Executes `launch_persistent_kernel` on the provided CUDA stream [python/mirage/mpk/persistent_kernel.py:104-115]().
- `finalize_func`: Cleans up resources [python/mirage/mpk/persistent_kernel.py:117-121]().

**Sources:** [python/mirage/mpk/persistent_kernel.py:21-151](), [include/mirage/persistent_kernel/persistent_kernel.cuh:143-187]()

### Compilation Command
The `get_compile_command` function constructs the `nvcc` call, including architecture-specific flags (e.g., `-gencode arch=compute_90a,code=sm_90a` for Hopper/Blackwell) and library paths for CUTLASS and NVSHMEM.

**Sources:** [python/mirage/mpk/persistent_kernel.py:168-220]()

---

# Page: Task Graph Generation and Runtime

# Task Graph Generation and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/kernel/annotated_graph.h](include/mirage/kernel/annotated_graph.h)
- [include/mirage/kernel/task_register.h](include/mirage/kernel/task_register.h)
- [include/mirage/persistent_kernel/persistent_kernel.cuh](include/mirage/persistent_kernel/persistent_kernel.cuh)
- [include/mirage/persistent_kernel/runtime_header.h](include/mirage/persistent_kernel/runtime_header.h)
- [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh](include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh)
- [include/mirage/persistent_kernel/tma.cuh](include/mirage/persistent_kernel/tma.cuh)
- [python/mirage/mpk/persistent_kernel.py](python/mirage/mpk/persistent_kernel.py)
- [scripts/display_task_graph.py](scripts/display_task_graph.py)
- [src/kernel/annotated_graph.cc](src/kernel/annotated_graph.cc)
- [src/kernel/graph.cc](src/kernel/graph.cc)
- [src/kernel/runtime.cc](src/kernel/runtime.cc)
- [src/kernel/task_register.cc](src/kernel/task_register.cc)
- [tests/runtime_python/test_mode/test_case2_case3_negative_testmode.py](tests/runtime_python/test_mode/test_case2_case3_negative_testmode.py)

</details>



This document explains how high-level layer definitions in the PersistentKernel Python API are compiled into executable task graphs. The compilation process transforms sequences of operations like `linear_layer()`, `attention_layer()`, and `rmsnorm_layer()` into optimized task descriptors and event descriptors that coordinate GPU execution.

For information about defining layers in Python, see [Python API and Layer Definitions](3.2). For details about the runtime execution model, see [Worker and Scheduler Execution](3.4).

## Overview

The task graph generation process bridges the gap between high-level layer definitions and low-level GPU execution through several key stages:

1.  **Layer Definition**: Python API calls create kernel-level operators in a `KNGraph`.
2.  **Graph Construction**: Operators are analyzed for dependencies and partitioning.
3.  **Task Generation**: Each operator generates task descriptors with input/output tensors.
4.  **Event Creation**: Dependencies between operators become events that coordinate execution.
5.  **Code Generation**: Task variants are registered and CUDA code is emitted.
6.  **Runtime Configuration**: The complete task graph is serialized to JSON and compiled.

The result is a single persistent CUDA kernel that executes the entire computation graph with minimal CPU involvement.

## From Python Layers to Task Graph

### Layer Definition in Python

The PersistentKernel API provides high-level methods for defining neural network layers. Each method call creates operators in the underlying `KNGraph`:

```python
# Example from demo/qwen3/demo_30B_A3B.py
mpk = mi.PersistentKernel(...)

# Embedding layer
mpk.embed_layer(input=x, weight=w, output=y, 
                grid_dim=(1, 1, 1), block_dim=(128, 1, 1))

# RMSNorm layer
mpk.rmsnorm_layer(input=x, weight=w_norm, output=rmsnorm_out,
                  grid_dim=(mpk.max_num_batched_tokens, 1, 1))

# Linear layer  
mpk.linear_layer(input=rmsnorm_out, weight=w_qkv, output=attn_in,
                 grid_dim=(96, 1, 1), block_dim=(128, 1, 1))
```

Each layer method internally creates a `TBGraph` (threadblock-level graph) defining the kernel structure, calls `kn_graph.customized()` to add the operation to the kernel graph, and registers the task type with specific parameters [python/mirage/mpk/persistent_kernel.py:334-374]().

**Sources:** [python/mirage/mpk/persistent_kernel.py:334-374]()

### Annotated Graph Construction

Mirage uses an `AnnotatedGraph` to resolve dependencies between layers. It uses a "most-recent-writer" rule to bind inputs to producers, which avoids spurious cycles when physical tensor buffers (GUIDs) are reused aggressively [src/kernel/annotated_graph.cc:124-136]().

The pipeline for building an `AnnotatedGraph` includes:
1.  **DAG Construction**: Walking operations in insertion order and binding inputs to the latest prior writer of a GUID [src/kernel/annotated_graph.cc:132-154]().
2.  **Residual Stripping**: Removing direct edges that are redundant due to transitive dependencies (common in transformer blocks) [include/mirage/kernel/annotated_graph.h:168-174]().
3.  **Fork/Join Analysis**: Identifying layers that broadcast to multiple consumers or aggregate from multiple producers [include/mirage/kernel/annotated_graph.h:134-142]().

**Sources:** [src/kernel/annotated_graph.cc:124-154](), [include/mirage/kernel/annotated_graph.h:124-174]()

### Task Graph Generation Pipeline

When `kn_graph.generate_task_graph()` is called, the system converts the annotated graph into a list of tasks and events.

```mermaid
graph TB
    subgraph "Python Layer Definitions"
        LAYER1["mpk.embed_layer()"]
        LAYER2["mpk.rmsnorm_layer()"]
        LAYER3["mpk.linear_layer()"]
    end
    
    subgraph "KNGraph Construction"
        KNGRAPH["KNGraph.operators[]<br/>KNCustomizedOp objects"]
        ANNOTATED["AnnotatedGraph<br/>EdgeInfo / TaskView"]
    end
    
    subgraph "Task Generation (register_mugraph)"
        ANALYZE["Analyze operator dependencies<br/>via tensor sharing"]
        CREATE_TASKS["Create FullTaskDesc<br/>for each grid block"]
        CREATE_EVENTS["Create EventDesc<br/>for dependencies"]
        ALLREDUCE["Insert NVSHMEM tasks<br/>for multi-GPU"]
    end
    
    subgraph "Code Generation"
        REGISTER["TaskRegister.register_task_variant()<br/>Generate CUDA code"]
        TRANSPILE["print_task_graph()<br/>Emit task_graph.json + kernel.cu"]
    end
    
    subgraph "Output"
        JSON["task_graph.json<br/>Serialized tasks/events"]
        CUDA["kernel.cu<br/>CUDA kernel implementations"]
    end
    
    LAYER1 --> KNGRAPH
    LAYER2 --> KNGRAPH
    LAYER3 --> KNGRAPH
    
    KNGRAPH --> ANNOTATED
    ANNOTATED --> ANALYZE
    ANALYZE --> CREATE_TASKS
    CREATE_TASKS --> CREATE_EVENTS
    CREATE_EVENTS --> ALLREDUCE
    ALLREDUCE --> REGISTER
    REGISTER --> TRANSPILE
    TRANSPILE --> JSON
    TRANSPILE --> CUDA
```

The `register_mugraph()` function in `src/kernel/runtime.cc` orchestrates this process, iterating through operators and generating tasks with proper dependency events [src/kernel/runtime.cc:157-518]().

**Sources:** [src/kernel/runtime.cc:157-518](), [python/mirage/mpk/persistent_kernel.py:282-293](), [src/kernel/annotated_graph.cc:119-122]()

## Task Descriptor Generation

### Task Structure

Each task is represented by a `FullTaskDesc` structure that contains all execution information:

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `task_type` | `TaskType` | Identifies kernel operation (e.g., `TASK_EMBEDDING`, `TASK_PAGED_ATTENTION_HOPPER`) [include/mirage/persistent_kernel/runtime_header.h:84-190]() |
| `variant_id` | `unsigned` | Selects specific optimized implementation variant [src/kernel/task_register.cc:36-47]() |
| `trigger_event` | `EventId` | Event ID that triggers this task (64-bit: gpu_id + event_index) [src/kernel/runtime.cc:30-36]() |
| `dependent_event` | `EventId` | Event ID this task depends on before execution [include/mirage/persistent_kernel/runtime_header.h:72-76]() |
| `input_ptrs[]` | `void*[7]` | Base pointers for input tensors [include/mirage/persistent_kernel/runtime_header.h:79]() |
| `output_ptrs[]` | `void*[3]` | Base pointers for output tensors [include/mirage/persistent_kernel/runtime_header.h:80]() |

**Sources:** [include/mirage/persistent_kernel/runtime_header.h:68-190](), [src/kernel/runtime.cc:30-36](), [src/kernel/task_register.cc:36-47]()

### Task Generation per Operator

For each `KNCustomizedOp` in the graph, tasks are generated based on the `grid_dim` [src/kernel/runtime.cc:355-412]().

```mermaid
graph TB
    subgraph "Operator Definition"
        OP["KNCustomizedOp<br/>bgraph.grid_dim = (N, M, 1)"]
        TBGRAPH["TBGraph with<br/>input_ops[] and output_ops[]"]
    end
    
    subgraph "Task Creation Loop"
        LOOP["for bid.x in 0..N:<br/>  for bid.y in 0..M:<br/>    for bid.z in 0..1:"]
        CREATE["Create FullTaskDesc<br/>task_type from register_task()"]
        INPUTS["Set input_ptrs[] from<br/>input_ops tensors + offsets"]
        OUTPUTS["Set output_ptrs[] from<br/>output_ops tensors + offsets"]
        VARIANT["Set variant_id from<br/>TaskRegister"]
    end
    
    subgraph "Generated Tasks"
        T1["Task[0]: bid=(0,0,0)"]
        T2["Task[1]: bid=(0,1,0)"]
    end
    
    OP --> TBGRAPH
    TBGRAPH --> LOOP
    LOOP --> CREATE
    CREATE --> INPUTS
    INPUTS --> OUTPUTS
    OUTPUTS --> VARIANT
    VARIANT --> T1
    VARIANT --> T2
```

**Sources:** [src/kernel/runtime.cc:355-412](), [include/mirage/persistent_kernel/runtime_header.h:79-80]()

## Event Descriptor Generation

### Dependency Analysis

Events are created to represent dependencies between operators. The system analyzes which tensors are shared between consecutive operators using `dfs_create_events_add_tasks()` [src/kernel/runtime.cc:76-155](). This function uses `TaskView` information (derived from grid partitions) to map producer task blocks to consumer task blocks [src/kernel/annotated_graph.cc:42-58]().

**Sources:** [src/kernel/runtime.cc:76-155](), [src/kernel/annotated_graph.cc:42-58]()

### Event Types

Different event types control the task execution flow [include/mirage/persistent_kernel/runtime_header.h:111-119]():

| Event Type | Purpose |
| :--- | :--- |
| `EVENT_LAUNCH_TASKS` | Launch a small number of dependent tasks [src/kernel/runtime.cc:161]() |
| `EVENT_LAUNCH_MASSIVE_TASKS` | Launch 8+ dependent tasks (large fan-out) [src/kernel/runtime.cc:159-161]() |
| `EVENT_LAUNCH_DEPENDENT_TASKS` | Pre-launch all tasks at iteration start |
| `EVENT_EMPTY` | No-op event used after pre-launch optimization [src/kernel/runtime.cc:504-517]() |

**Sources:** [src/kernel/runtime.cc:158-162](), [include/mirage/persistent_kernel/runtime_header.h:111-119]()

### Pre-launch Optimization

To minimize scheduling overhead, Mirage pre-launches all tasks at the beginning of each iteration by converting dynamic launch events into `EVENT_EMPTY` and setting `task.dependent_event` [src/kernel/runtime.cc:504-517]().

**Sources:** [src/kernel/runtime.cc:504-517]()

## Task Variant Registration

### Code Generation per Task Type

Each task type has a registration function in `TaskRegister` that generates optimized CUDA code strings using a `CodeKeeper` [src/kernel/task_register.cc:75-80]().

| Registration Function | Task Type | Key Features |
| :--- | :--- | :--- |
| `register_embedding_task` | `TASK_EMBEDDING` | Handles token source selection [src/kernel/task_register.cc:49-89]() |
| `register_rmsnorm_task` | `TASK_RMS_NORM` | Hardcoded epsilon 1e-6f [src/kernel/task_register.cc:91-124]() |
| `register_linear_task` | `TASK_LINEAR` | Supports residual connections [src/kernel/task_register.cc:449-505]() |
| `register_linear_sm100_task` | `TASK_LINEAR_SM100` | SM100 specific optimized GEMM [src/kernel/task_register.cc:1134-1184]() |

**Sources:** [src/kernel/task_register.cc:36-124](), [src/kernel/task_register.cc:449-505](), [src/kernel/task_register.cc:1134-1184]()

### TMA Descriptor Generation

For Hopper and Blackwell architectures, the registration process generates code to initialize `CUtensorMap` descriptors using `fill_tma_desc` [include/mirage/persistent_kernel/tma.cuh:31-37](). This involves mapping global memory shapes/strides to shared memory box shapes and swizzle patterns [include/mirage/persistent_kernel/tma.cuh:72-112]().

```mermaid
graph LR
    subgraph "TMA Setup"
        TMA_FUNC["fill_tma_desc()"]
        GMEM["gmem_shape / stride"]
        SMEM["smem_shape / swizzle"]
    end
    
    subgraph "Hardware Descriptor"
        DESC["CUtensorMap<br/>128B aligned"]
        SWIZZLE["CU_TENSOR_MAP_SWIZZLE_128B"]
    end
    
    TMA_FUNC --> GMEM
    TMA_FUNC --> SMEM
    GMEM --> DESC
    SMEM --> SWIZZLE
    SWIZZLE --> DESC
```

**Sources:** [include/mirage/persistent_kernel/tma.cuh:31-171]()

## Runtime Configuration and Lifecycle

### RuntimeConfig Structure

The `RuntimeConfig` structure holds all state needed for persistent execution, including task/event arrays, queue pointers, and paged KV-cache metadata [include/mirage/persistent_kernel/runtime_header.h:206-244]().

### Runtime Lifecycle

1.  **Initialization**: `init_kernel` (on GPU) and `init_persistent_kernel` (on Host) are called to zero metadata, initialize request IDs, and set up the `page_queue` [include/mirage/persistent_kernel/persistent_kernel.cuh:143-187]().
2.  **Launch**: `launch_persistent_kernel` starts the worker and scheduler CTAs on a specific stream [python/mirage/mpk/persistent_kernel.py:104-115]().
3.  **Execution**: Workers poll `worker_queues` while schedulers process events and manage task dependencies [include/mirage/persistent_kernel/persistent_kernel.cuh:189-201]().
4.  **Finalization**: `finalize_persistent_kernel` cleans up GPU resources [python/mirage/mpk/persistent_kernel.py:117-121]().

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:143-201](), [python/mirage/mpk/persistent_kernel.py:104-121](), [include/mirage/persistent_kernel/runtime_header.h:206-244]()

## Multi-GPU Task Graph Generation

For multi-GPU execution, `TASK_NVSHMEM_ALLGATHER_STRIDED_PUT` and other communication tasks are inserted into the graph [src/kernel/runtime.cc:66-74](). Remote events are encoded using `EVENT_NVSHMEM_TAG` to signal inter-GPU synchronization [src/kernel/runtime.cc:30-35](). The runtime uses `get_event_gpu_id` and `get_event_position_index` to route signals across the NVLink fabric [include/mirage/persistent_kernel/persistent_kernel.cuh:122-128]().

**Sources:** [src/kernel/runtime.cc:29-74](), [include/mirage/persistent_kernel/runtime_header.h:75](), [include/mirage/persistent_kernel/persistent_kernel.cuh:122-128]()

---

# Page: Worker and Scheduler Execution

# Worker and Scheduler Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/kernel/task_register.h](include/mirage/kernel/task_register.h)
- [include/mirage/persistent_kernel/mpk_atoms.cuh](include/mirage/persistent_kernel/mpk_atoms.cuh)
- [include/mirage/persistent_kernel/persistent_kernel.cuh](include/mirage/persistent_kernel/persistent_kernel.cuh)
- [include/mirage/persistent_kernel/runtime_header.h](include/mirage/persistent_kernel/runtime_header.h)
- [include/mirage/persistent_kernel/tasks/ampere/identity.cuh](include/mirage/persistent_kernel/tasks/ampere/identity.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/reduction.cuh](include/mirage/persistent_kernel/tasks/ampere/reduction.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/task_header.cuh](include/mirage/persistent_kernel/tasks/ampere/task_header.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh](include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh)
- [include/mirage/persistent_kernel/tma.cuh](include/mirage/persistent_kernel/tma.cuh)
- [python/mirage/mpk/persistent_kernel.py](python/mirage/mpk/persistent_kernel.py)
- [scripts/parse_profile.py](scripts/parse_profile.py)
- [src/kernel/graph.cc](src/kernel/graph.cc)
- [src/kernel/runtime.cc](src/kernel/runtime.cc)
- [src/kernel/task_register.cc](src/kernel/task_register.cc)
- [tests/runtime_python/test_mode/test_diamond_fork_join_testmode.py](tests/runtime_python/test_mode/test_diamond_fork_join_testmode.py)
- [tests/runtime_python/test_mode/test_fork_point_testmode.py](tests/runtime_python/test_mode/test_fork_point_testmode.py)
- [tests/runtime_python/test_mode/test_grid_dim_sweep_testmode.py](tests/runtime_python/test_mode/test_grid_dim_sweep_testmode.py)
- [tests/runtime_python/test_mode/test_join_point_testmode.py](tests/runtime_python/test_mode/test_join_point_testmode.py)
- [tests/runtime_python/test_mode/test_residual_stripping_testmode.py](tests/runtime_python/test_mode/test_residual_stripping_testmode.py)

</details>



## Purpose and Scope

This page documents the GPU-resident execution model for workers and schedulers in Mirage's PersistentKernel runtime. It details how worker CTA (Cooperative Thread Array) execution loops fetch and execute tasks, how scheduler CTAs process events and dispatch new tasks, and the lock-free synchronization mechanisms that enable coordination without CPU intervention.

## Overview: Worker-Scheduler Model

The persistent kernel runtime employs a producer-consumer pattern where schedulers act as producers dispatching tasks into worker queues, and workers act as consumers executing those tasks. All orchestration occurs on the GPU, eliminating CPU-GPU synchronization overhead during inference.

### Component Responsibilities

| Component | Role | Grid Configuration |
|-----------|------|-------------------|
| **Worker CTAs** | Execute tasks, trigger events, notify schedulers | One CTA per worker (e.g., 128-160 workers) |
| **Local Scheduler CTAs** | Process local events, dispatch tasks to local workers | Configurable (e.g., 8-12 schedulers) |
| **Remote Scheduler CTAs** | Coordinate cross-GPU tasks (multi-GPU only) | 0 or configured count |
| **Global/Broadcast Scheduler** | Handle massive task launches | Single scheduler queue |

**Sources:** [include/mirage/persistent_kernel/runtime_header.h:81-82](), [include/mirage/persistent_kernel/persistent_kernel.cuh:703-720]()

### Execution Entry Points

```mermaid
graph TB
    subgraph "Host Launch (persistent_kernel.py)"
        LAUNCH["launch_persistent_kernel()"]
    end
    
    subgraph "GPU Kernel Entry (persistent_kernel.cuh)"
        PERSISTENT["persistent_kernel()"]
        WORKER["worker_kernel()"]
        SCHEDULER["scheduler_kernel()"]
    end
    
    subgraph "Execution Functions"
        EXEC_WORKER["execute_worker()"]
        EXEC_SCHED["execute_scheduler()"]
    end
    
    LAUNCH --> PERSISTENT
    LAUNCH --> WORKER
    LAUNCH --> SCHEDULER
    
    PERSISTENT --> EXEC_WORKER
    PERSISTENT --> EXEC_SCHED
    WORKER --> EXEC_WORKER
    SCHEDULER --> EXEC_SCHED
```

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:947-964](), [python/mirage/mpk/persistent_kernel.py:104-115]()

The runtime supports three launch modes:
- **Unified mode**: `persistent_kernel()` launches both workers and schedulers in a single kernel.
- **Split mode**: Separate `worker_kernel()` and `scheduler_kernel()` launches for independent SM assignment.

## Worker Execution

### Worker Main Loop

Each worker CTA continuously fetches and executes tasks from its assigned queue(s) until receiving a `TASK_TERMINATE` signal.

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> CheckLocalBuffer: Set up queues, shared memory
    
    CheckLocalBuffer --> FetchFromQueue: Buffer empty
    CheckLocalBuffer --> GetNextTask: Have buffered tasks
    
    FetchFromQueue --> WaitForTasks: Queue empty
    WaitForTasks --> FetchFromQueue: Spin-wait with nanosleep(10)
    FetchFromQueue --> LoadTaskDescs: Tasks available
    LoadTaskDescs --> GetNextTask: Copy to shared memory
    
    GetNextTask --> WaitForEvent: Task has dependent_event
    GetNextTask --> ExecuteTask: No dependency
    WaitForEvent --> WaitForEvent: Event counter < threshold
    WaitForEvent --> ExecuteTask: Dependency satisfied
    
    ExecuteTask --> TriggerEvent: Task complete
    TriggerEvent --> NotifyScheduler: Event counter reached threshold
    TriggerEvent --> CheckLocalBuffer: Continue
    NotifyScheduler --> CheckLocalBuffer: Event added to sched queue
    
    CheckLocalBuffer --> [*]: TASK_TERMINATE received
```

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:402-700](), [include/mirage/persistent_kernel/runtime_header.h:85-86]()

### Task Fetching and Buffering

Workers maintain a small shared memory buffer to batch task fetches and reduce queue contention.

```mermaid
graph LR
    subgraph "Worker Shared Memory"
        TASK_DESCS["task_descs[BUFFER_LEN]<br/>TaskDesc array"]
        TASK_IDS["task_ids[BUFFER_LEN]<br/>TaskId array"]
        QUEUES["worker_queues[2]<br/>Pointers to queues"]
        NEXT_POS["next_task_pos[2]<br/>Next fetch position"]
        LAST_POS["last_task_pos[2]<br/>Last ready position"]
    end
    
    subgraph "Global Memory"
        WORKER_Q0["worker_queues[worker_id]<br/>Local tasks"]
        WORKER_Q1["worker_queues[worker_id+num_workers]<br/>Remote tasks (multi-GPU)"]
        LAST_READY["worker_queue_last_ready_task_id[worker_id]<br/>Updated by schedulers"]
        ALL_TASKS["all_tasks[]<br/>Global task descriptor array"]
    end
    
    NEXT_POS -.ld_acquire_gpu_u64.-> LAST_READY
    LAST_READY --> LAST_POS
    QUEUES --> WORKER_Q0
    QUEUES --> WORKER_Q1
    WORKER_Q0 --> TASK_IDS
    ALL_TASKS --> TASK_DESCS
```

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:410-526](), [include/mirage/persistent_kernel/mpk_atoms.cuh:49-54]()

Key implementation details:
- `TASK_DESCS_BUFFER_LENGTH` is typically 16 [include/mirage/persistent_kernel/persistent_kernel.cuh:412-412]().
- Multi-GPU workers monitor two queues: local and remote [include/mirage/persistent_kernel/persistent_kernel.cuh:433-438]().
- Queue indexing uses modulo arithmetic: `queue[pos % per_worker_queue_len]` [include/mirage/persistent_kernel/persistent_kernel.cuh:472-473]().
- Task IDs are loaded with `ld_relaxed_gpu_u64()` [include/mirage/persistent_kernel/mpk_atoms.cuh:66-71]() then descriptors copied via `load_smem()` [include/mirage/persistent_kernel/persistent_kernel.cuh:514-521]().

### Task Execution Dispatch

Thread 0 calls `_execute_task()` which dispatches to specialized kernels.

| Task Type | Implementation Function | Description |
|-----------|-------------------------|-------------|
| `TASK_EMBEDDING` | `kernel::embedding_kernel` | Token to embedding lookup [src/kernel/task_register.cc:77-88]() |
| `TASK_RMS_NORM` | `kernel::rms_norm_impl` | RMS normalization [src/kernel/task_register.cc:118-123]() |
| `TASK_DFLASH_ATTENTION_SM100` | `kernel::dflash_attention_sm100` | Blackwell block attention [src/kernel/task_register.cc:166-182]() |
| `TASK_LINEAR_HOPPER` | `linear_hopper` | Hopper-specific matrix multiplication [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh:13-13]() |
| `TASK_MLA_DECODE_SM100` | `kernel::mla_decode_sm100` | Blackwell Multi-Latent Attention [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh:45-45]() |

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:557-601](), [include/mirage/persistent_kernel/runtime_header.h:88-190](), [src/kernel/task_register.cc:77-170]()

## Scheduler Execution

### Scheduler Main Loop

Schedulers process events from their assigned queues and dispatch tasks to workers in their partition.

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> DeterminePartition: Compute worker range
    DeterminePartition --> WaitForEvent
    
    WaitForEvent --> WaitForEvent: Spin with nanosleep(10)
    WaitForEvent --> ProcessEvent: Event available
    
    ProcessEvent --> CheckEventType
    
    CheckEventType --> Terminate: EVENT_TERMINATION
    CheckEventType --> EndOfGraph: EVENT_END_OF_TASK_GRAPH
    CheckEventType --> LaunchDependent: EVENT_LAUNCH_DEPENDENT_TASKS
    CheckEventType --> LaunchMassive: EVENT_LAUNCH_MASSIVE_TASKS
    CheckEventType --> LaunchTasks: EVENT_LAUNCH_TASKS
    
    Terminate --> TerminateWorkers: Send TASK_TERMINATE
    TerminateWorkers --> [*]
    
    EndOfGraph --> PrepareBatch: prepare_next_batch()
    PrepareBatch --> TerminateSchedulers: No more batches
    PrepareBatch --> LaunchBegin: Continue inference
    TerminateSchedulers --> [*]
    LaunchBegin --> WaitForEvent
    
    LaunchDependent --> IncrementIteration: iteration_num++
    IncrementIteration --> DispatchTasks
    LaunchMassive --> PartitionTasks: Split across local schedulers
    LaunchTasks --> DispatchTasks
    PartitionTasks --> DispatchTasks
    
    DispatchTasks --> UpdateWorkerQueue: For each task
    UpdateWorkerQueue --> WaitForEvent: All tasks dispatched
```

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:703-945](), [include/mirage/persistent_kernel/runtime_header.h:68-77]()

### Worker Partitioning

Local schedulers divide workers into partitions using `get_first_last_ids()`. This ensures that task dispatching is distributed across the SMs dedicated to scheduling.

| Architecture | Default Workers | Default Schedulers | Workers per Scheduler |
|--------------|-----------------|--------------------|-----------------------|
| Hopper (H100) | 108 | 12 | 9 |
| Blackwell (B200)| 160 | 12 | ~13 |
| Ampere (A100) | 96 | 8 | 12 |

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:63-72](), [include/mirage/persistent_kernel/persistent_kernel.cuh:722-743]()

### Event Processing and Task Dispatch

Each event type triggers specific scheduling behavior:

#### EVENT_LAUNCH_DEPENDENT_TASKS
This event type is used for subsequent iterations of the same task graph (e.g., token generation steps). It increments the `iteration_num` and dispatches the corresponding tasks to workers.

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:845-895](), [include/mirage/persistent_kernel/persistent_kernel.cuh:138-141]()

#### EVENT_END_OF_TASK_GRAPH
Triggers batch preparation in offline/online modes, updating request metadata and KV-cache pointers before restarting the graph execution.

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:812-844](), [include/mirage/persistent_kernel/persistent_kernel.cuh:120-272]()

## Synchronization Mechanisms

### Lock-Free Atomics

The runtime uses GPU atomic operations with explicit memory ordering to coordinate without locks:

| Operation | Semantics | Usage |
|-----------|-----------|-------|
| `ld_acquire_gpu_u64()` | Load with acquire | Read queue positions, event counters [include/mirage/persistent_kernel/mpk_atoms.cuh:49-54]() |
| `st_relaxed_gpu_u64()` | Store with relaxed | Write task IDs, event indices to queues [include/mirage/persistent_kernel/mpk_atoms.cuh:56-64]() |
| `atom_add_release_gpu_u64()` | Atomic add with release | Increment event counters, advance queue positions [include/mirage/persistent_kernel/mpk_atoms.cuh:26-34]() |
| `atom_cas_release_gpu_u64()` | Compare-and-swap with release | Update last_ready positions after queue writes [include/mirage/persistent_kernel/mpk_atoms.cuh:36-47]() |

**Sources:** [include/mirage/persistent_kernel/mpk_atoms.cuh:26-77]()

### Memory Ordering Guarantees

The runtime carefully orders memory operations to avoid races:

1.  **Worker event notification**:
    *   Task writes outputs.
    *   `atom_add_release_gpu_u64(&event_counter, 1)`: Release ensures outputs are visible [include/mirage/persistent_kernel/persistent_kernel.cuh:614-614]().
    *   `st_relaxed_gpu_u64(&sched_queue[pos], event_index)`: Write event to queue [include/mirage/persistent_kernel/persistent_kernel.cuh:667-667]().
    *   `atom_cas_release_gpu_u64(&last_ready, old, old+1)`: Release ensures queue write is visible [include/mirage/persistent_kernel/persistent_kernel.cuh:675-675]().

2.  **Scheduler task dispatch**:
    *   `st_relaxed_gpu_u64(&worker_queue[pos], task_id)`: Write task ID [include/mirage/persistent_kernel/persistent_kernel.cuh:826-826]().
    *   `atom_add_release_gpu_u64(&last_ready_task_id, 1)`: Release ensures task ID is visible [include/mirage/persistent_kernel/persistent_kernel.cuh:830-830]().

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:460-474](), [include/mirage/persistent_kernel/persistent_kernel.cuh:662-677](), [include/mirage/persistent_kernel/persistent_kernel.cuh:800-830]()

## Multi-GPU Coordination

### Remote Schedulers and Workers

In multi-GPU mode, each GPU allocates additional worker queues and remote schedulers. Remote workers (indices `worker_id + num_workers`) receive tasks triggered by remote GPUs via NVSHMEM.

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:433-438](), [include/mirage/persistent_kernel/persistent_kernel.cuh:734-743]()

### NVSHMEM Event Signaling

Cross-GPU events use NVSHMEM's remote atomic signaling. A local worker executing a task that produces data for a remote GPU triggers a remote event. The event ID encoding includes GPU ownership using `EVENT_NVSHMEM_TAG`.

**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:118-120](), [include/mirage/persistent_kernel/runtime_header.h:75-75]()

## Configuration and Tuning

### Shared Memory Allocation

Workers reserve static shared memory for queues and buffers, leaving the remainder for dynamic kernel-specific allocations. Blackwell/Hopper architectures reserve more space for TMA and enhanced synchronization.

| Architecture | Static Reserved SMEM | Max Dynamic SMEM |
|--------------|----------------------|------------------|
| Blackwell (B200) | 6 KB | ~207 KB |
| Hopper (H100) | 6 KB | ~220 KB |
| Ampere (A100) | 3 KB | ~160 KB |

**Sources:** [include/mirage/persistent_kernel/runtime_header.h:29-66]()

---

# Page: CUDA Kernel Implementations

# CUDA Kernel Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/config.h](include/mirage/config.h)
- [include/mirage/persistent_kernel/profiler.h](include/mirage/persistent_kernel/profiler.h)
- [include/mirage/persistent_kernel/tasks/ampere/argmax.cuh](include/mirage/persistent_kernel/tasks/ampere/argmax.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/element_binary.cuh](include/mirage/persistent_kernel/tasks/ampere/element_binary.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh](include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/linear.cuh](include/mirage/persistent_kernel/tasks/ampere/linear.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/norm.cuh](include/mirage/persistent_kernel/tasks/ampere/norm.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/rmsnorm.cuh](include/mirage/persistent_kernel/tasks/ampere/rmsnorm.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/rotary_embedding.cuh](include/mirage/persistent_kernel/tasks/ampere/rotary_embedding.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh](include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/norm_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/norm_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/rotary_embedding_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/rotary_embedding_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/common/copy_sm80.cuh](include/mirage/persistent_kernel/tasks/common/copy_sm80.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/norm_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/norm_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/rotary_embedding_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/rotary_embedding_hopper.cuh)
- [scripts/format.sh](scripts/format.sh)

</details>



## Purpose and Scope

This page provides an overview of the architecture-specific CUDA kernel implementations that power the Persistent Kernel system. These kernels are low-level, highly optimized CUDA C++ functions that execute the actual tensor computations on GPU hardware. The kernels are designed as device functions invoked by worker CTAs within the persistent kernel runtime.

Mirage provides separate kernel implementations optimized for different NVIDIA GPU architectures:
- **Ampere (A100)**: Uses traditional tensor core operations with `__syncthreads()` and async copy (`cp.async`).
- **Hopper (H100)**: Leverages WGMMA, TMA, and producer-consumer warpgroups for higher performance.
- **Blackwell (B200)**: Adds 2SM multicast, TMEM (Transaction Memory) allocation, and SM100-specific UMMA instructions for cluster-level operations.

For details on specific kernel families, see:
- [Linear Algebra Kernels](#3.5.1) — Documentation of linear, matmul, RMSNorm, and SiLU kernels with CUTLASS and non-CUTLASS variants.
- [Attention Kernels](#3.5.2) — Documentation of paged attention kernels, MLA (Multi-Latent Attention) kernels for DeepSeek-style models.
- [Hopper and Blackwell Optimizations](#3.5.3) — Explanation of Hopper (H100) and Blackwell (B200) specific optimizations: TMA, WGMMA, 2SM multicast, and SM100 PTX instructions.

For the overall persistent kernel architecture and task execution model, see [Architecture and Design](#3.1). For the transpilation system that generates calls to these kernels, see [Transpiler Architecture](#4.1).

## Kernel Organization

Kernel implementations are organized by target GPU architecture in `include/mirage/persistent_kernel/tasks/`. Each kernel is implemented as a templated `__device__` function (often `__forceinline__`) that can be instantiated with different compile-time parameters for various tensor sizes and configurations.

### Directory Structure

```mermaid
graph TB
    subgraph "tasks/"
        COMMON_DIR["common/<br/>Shared utilities"]
        AMPERE_DIR["ampere/<br/>A100 kernels"]
        HOPPER_DIR["hopper/<br/>H100 kernels"]
        BLACKWELL_DIR["blackwell/<br/>B200 kernels"]
    end
    
    subgraph "tasks/ampere/"
        AMP_LINEAR["linear.cuh<br/>Manual GEMM"]
        AMP_RMSNORM["rmsnorm.cuh<br/>RMS normalization"]
        AMP_SILU["element_unary.cuh<br/>SiLU activation"]
        AMP_LAYOUT["smem_layout.cuh<br/>Swizzled access"]
    end
    
    subgraph "tasks/blackwell/"
        BW_NORM["norm_sm100.cuh<br/>SM100 RMSNorm"]
        BW_ROPE["rotary_embedding_sm100.cuh<br/>SM100 RoPE"]
    end

    subgraph "tasks/hopper/"
        HP_NORM["norm_hopper.cuh<br/>Hopper RMSNorm"]
        HP_RMS_IMPL["rmsnorm_hopper.cuh<br/>Hopper RMS Implementation"]
    end
    
    AMPERE_DIR --> AMP_LINEAR
    AMPERE_DIR --> AMP_RMSNORM
    AMPERE_DIR --> AMP_LAYOUT
    
    BLACKWELL_DIR --> BW_NORM
    BLACKWELL_DIR --> BW_ROPE

    HOPPER_DIR --> HP_NORM
    HOPPER_DIR --> HP_RMS_IMPL
```

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/linear.cuh:1-35](), [include/mirage/persistent_kernel/tasks/blackwell/norm_sm100.cuh:1-20](), [include/mirage/persistent_kernel/tasks/hopper/norm_hopper.cuh:1-20]()

## Common Kernel Patterns

### Template Parameters

Kernels are heavily parameterized with compile-time template arguments to ensure zero runtime overhead for specific LLM configurations:

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `typename T` | Data type | `bfloat16_t`, `float` [include/mirage/persistent_kernel/tasks/ampere/linear.cuh:38]() |
| `BATCH_SIZE` | Number of sequences/tokens | `1`, `16` [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:19]() |
| `OUTPUT_SIZE` | Output dimension | `4096`, `12288` [include/mirage/persistent_kernel/tasks/ampere/linear.cuh:40]() |
| `REDUCTION_SIZE` | Input/reduction dimension | `4096` [include/mirage/persistent_kernel/tasks/ampere/linear.cuh:41]() |
| `HEAD_DIM` | Attention head dimension | `128` [include/mirage/persistent_kernel/tasks/blackwell/rotary_embedding_sm100.cuh:26]() |

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/linear.cuh:38-43](), [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:19-23](), [include/mirage/persistent_kernel/tasks/blackwell/rotary_embedding_sm100.cuh:22-30]()

### Memory Layout and Swizzling

Kernels use type-safe wrappers to manage shared memory (SMEM) layouts, crucial for avoiding bank conflicts and enabling vectorized loads:

- `smem_row_tiled`: Implements tiled row access with XOR-based swizzling logic `(col ^ (row & AtomRMask))` [include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh:27-61]().
- `smem_row`: General row-major SMEM wrapper providing physical offset calculations based on logical row/column indices [include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh:90-130]().
- `load_smem`: Utility for `cp.async` loads from global memory (GMEM) to SMEM [include/mirage/persistent_kernel/tasks/common/copy_sm80.cuh:43-57]().

```mermaid
graph LR
    subgraph "Logical Space"
        L_IDX["(row, col)"]
    end
    
    subgraph "Code Entity Space"
        S_TILE["smem_row_tiled::operator()"]
        S_ROW["smem_row::get_phy_offset"]
        CP_ASYNC["load_smem (cp.async)"]
    end

    subgraph "Physical Hardware"
        SMEM["Shared Memory Bank"]
    end

    L_IDX --> S_TILE
    L_IDX --> S_ROW
    S_TILE --> SMEM
    S_ROW --> SMEM
    CP_ASYNC --> SMEM
```

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh:57-76](), [include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh:115-130](), [include/mirage/persistent_kernel/tasks/common/copy_sm80.cuh:43-57]()

## Architecture-Specific Implementation Styles

### Ampere (A100)
Ampere kernels like `linear_kernel` use manual software pipelining. They calculate SMEM offsets for `shared_input_buffer` and `shared_weight_buffer` within the `smem` array and use `__syncthreads()` for synchronization [include/mirage/persistent_kernel/tasks/ampere/linear.cuh:117-183]().

### Hopper (H100)
Hopper implementations such as `rms_norm_hopper` leverage `cp_async_wait` and `cp_async_fence` for non-blocking memory transfers [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:82-103](). They often use `wg_sync` for warp-group level synchronization [include/mirage/persistent_kernel/tasks/hopper/norm_hopper.cuh:77]().

### Blackwell (B200)
Blackwell kernels like `rms_norm_sm100` utilize `cutlass::arch::NamedBarrier` for fine-grained synchronization within a Cluster or SM [include/mirage/persistent_kernel/tasks/blackwell/norm_sm100.cuh:40-46](). These kernels are designed to handle speculative decoding windows and rotary embeddings (RoPE) within the normalization pass [include/mirage/persistent_kernel/tasks/blackwell/norm_sm100.cuh:109-131]().

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/linear.cuh:117-183](), [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:82-103](), [include/mirage/persistent_kernel/tasks/blackwell/norm_sm100.cuh:40-131]()

## Kernel Categories

### Linear Algebra and Normalization
These kernels handle the bulk of LLM computation.
- **Linear**: `linear_kernel` implements GEMM with optional residual addition [include/mirage/persistent_kernel/tasks/ampere/linear.cuh:44-49]().
- **RMSNorm**: Architecture-specific versions like `rms_norm_hopper_impl` [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:20]() and `rms_norm_sm100` [include/mirage/persistent_kernel/tasks/blackwell/norm_sm100.cuh:31]().

### Element-wise Operations
Mirage uses a template-based chaining system to fuse multiple unary operations (e.g., `EXP`, `SILU`, `GELU`) into a single pass over shared memory using `perform_element_unary_chain_kernel` [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:88-104]().

### Performance Profiling
The `tb` namespace provides a low-overhead profiling system using `globaltimer_lo` and encoded tags to track kernel execution events across threadblocks [include/mirage/persistent_kernel/profiler.h:34-102]().

```mermaid
graph TB
    subgraph "Profiler Macros"
        P_INIT["PROFILER_INIT"]
        P_START["PROFILER_EVENT_START"]
        P_END["PROFILER_EVENT_END"]
    end

    subgraph "Internal Functions"
        E_TAG["encode_tag"]
        G_TS["get_timestamp"]
    end

    P_INIT --> E_TAG
    P_START --> G_TS
    P_END --> G_TS
```

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:19-29](), [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:88-104](), [include/mirage/persistent_kernel/profiler.h:34-102](), [include/mirage/persistent_kernel/profiler.h:116-149]()

---

# Page: Linear Algebra Kernels

# Linear Algebra Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/config.h](include/mirage/config.h)
- [include/mirage/persistent_kernel/profiler.h](include/mirage/persistent_kernel/profiler.h)
- [include/mirage/persistent_kernel/tasks/ampere/argmax.cuh](include/mirage/persistent_kernel/tasks/ampere/argmax.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/element_binary.cuh](include/mirage/persistent_kernel/tasks/ampere/element_binary.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh](include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/linear.cuh](include/mirage/persistent_kernel/tasks/ampere/linear.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/linear_cutlass.cuh](include/mirage/persistent_kernel/tasks/ampere/linear_cutlass.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/rmsnorm.cuh](include/mirage/persistent_kernel/tasks/ampere/rmsnorm.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh](include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/fp8_group_gemm_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/fp8_group_gemm_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/linear_fp8_1d2d_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/linear_fp8_1d2d_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/linear_fp8_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/linear_fp8_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/linear_sm100_mpk.cuh](include/mirage/persistent_kernel/tasks/blackwell/linear_sm100_mpk.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/moe_linear_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/moe_linear_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh](include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/sm100_utils.cuh](include/mirage/persistent_kernel/tasks/blackwell/sm100_utils.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/storage.cuh](include/mirage/persistent_kernel/tasks/blackwell/storage.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/topk_softmax_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/topk_softmax_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/common/copy_sm80.cuh](include/mirage/persistent_kernel/tasks/common/copy_sm80.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/speculative_decoding/mtp_token_ops.cuh](include/mirage/persistent_kernel/tasks/speculative_decoding/mtp_token_ops.cuh)
- [scripts/format.sh](scripts/format.sh)
- [tests/runtime_python/blackwell/sm100_linear/runtime_kernel_wrapper_sm100.cu](tests/runtime_python/blackwell/sm100_linear/runtime_kernel_wrapper_sm100.cu)
- [tests/runtime_python/blackwell/sm100_linear/test_matmul_mpk.py](tests/runtime_python/blackwell/sm100_linear/test_matmul_mpk.py)
- [tests/runtime_python/blackwell/sm100_linear_fp8/runtime_kernel_wrapper_sm100.cu](tests/runtime_python/blackwell/sm100_linear_fp8/runtime_kernel_wrapper_sm100.cu)
- [tests/runtime_python/blackwell/sm100_moe/test_gate_topk.py](tests/runtime_python/blackwell/sm100_moe/test_gate_topk.py)
- [tests/runtime_python/blackwell/sm100_moe/test_w13_linear.py](tests/runtime_python/blackwell/sm100_moe/test_w13_linear.py)

</details>



## Purpose and Scope

This document describes the linear algebra kernel implementations used by the Mirage Persistent Kernel System for LLM inference. These kernels implement optimized matrix multiplication (MatMul), RMSNorm, and specialized operations for Mixture-of-Experts (MoE) and FP8 quantization. The codebase supports multiple NVIDIA architectures, including **Ampere (SM80)**, **Hopper (SM90)**, and **Blackwell (SM100)**, utilizing both manual CUDA/PTX implementations and the **CUTLASS/CuTe** libraries for advanced hardware features like TMA (Tensor Memory Accelerator), UMMA (Unified Matrix Multiply-Accumulate), and TMEM (Tensor Memory).

## Kernel Overview

Mirage provides specialized kernels for various precision formats (FP16, BF16, FP8) and architectural features:

| Kernel Type | Architectures | Key Operations | Implementation |
| :--- | :--- | :--- | :--- |
| **Linear / MatMul** | SM80, SM100 | $Y = XW + b$ | Ampere: Manual/CUTLASS; Blackwell: CuTe/UMMA/TMEM |
| **MoE Linear** | SM100 | Gated Expert GEMM | Blackwell: FP8 Block-Scaled, UMMA |
| **RMSNorm** | SM80, SM90, SM100 | $Y = \frac{X}{\text{RMS}(X)} \cdot \gamma$ | Manual shared memory reduction |
| **Top-K Softmax** | SM100 | Expert Routing | Fused softmax, max, and argmax for MoE gating |
| **FP8 Quantization** | SM100 | Per-token scaling | Group-based quantization to E4M3 with UE8M0 scales |
| **Elementwise** | SM80 | SiLU, GeLU, ReLU | Fused unary and binary ops in shared memory |

**Sources:** [include/mirage/persistent_kernel/tasks/blackwell/linear_sm100_mpk.cuh:46-50](), [include/mirage/persistent_kernel/tasks/blackwell/moe_linear_sm100.cuh:52-59](), [include/mirage/persistent_kernel/tasks/blackwell/topk_softmax_sm100.cuh:65-80](), [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:48-55](), [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:19-29]()

## Blackwell (SM100) Linear Kernels

Blackwell implementations leverage the **SM100 UMMA** (Unified MMA) instructions and **TMEM** (Tensor Memory) for accumulation. The `linear_sm100_mpk_task_impl` uses CuTe's `SM100_MMA_F16BF16_SS` atom to execute matrix multiplication on the hardware [include/mirage/persistent_kernel/tasks/blackwell/linear_sm100_mpk.cuh:61-68]().

### Mixture-of-Experts (MoE) Kernels
The Blackwell MoE implementation (`moe_linear_sm100_task_impl`) is designed for high-throughput expert execution. It supports:
- **Expert Gating:** Routing indices and masks to handle token-to-expert mapping [include/mirage/persistent_kernel/tasks/blackwell/moe_linear_sm100.cuh:53-58]().
- **Top-K Softmax:** A fused kernel (`topk_softmax_task_impl`) that computes expert scores and handles routing indices. It uses warp-level reductions to eliminate inter-warp communication for expert counts up to 256 [include/mirage/persistent_kernel/tasks/blackwell/topk_softmax_sm100.cuh:47-50]().
- **Weight Scaling:** Support for `W13_LINEAR` fusion patterns common in Gated Linear Units (GLU) [include/mirage/persistent_kernel/tasks/blackwell/moe_linear_sm100.cuh:47-51]().

### FP8 Quantization and Scaling
Mirage implements per-token group quantization (`per_token_group_quantize_fp8_task_impl`) to support FP8 execution on Blackwell.
- **Scaling Factors:** Supports both standard `float` scales and packed `UE8M0` scales [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:46-47]().
- **Group Reduction:** Uses `group_reduce_max` to find the maximum absolute value within a token group (typically size 128) to calculate the scaling factor [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:24-31]().
- **UE8M0 Encoding:** Specialized `encode_ue8m0` function for hardware-accelerated scaling, calculating `ceil(log2(scale)) + 127` [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:33-37]().

**Sources:** [include/mirage/persistent_kernel/tasks/blackwell/moe_linear_sm100.cuh:31-59](), [include/mirage/persistent_kernel/tasks/blackwell/topk_softmax_sm100.cuh:52-80](), [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:48-55]()

### Code Entity Space: Blackwell Linear Operations
```mermaid
graph TD
    subgraph "Logic Space"
        MOE_GEMM["MoE Linear / Expert GEMM"]
        ROUTING["Top-K Expert Routing"]
        QUANT["FP8 Per-Token Quantization"]
    end

    subgraph "Code Entity Space (include/mirage/persistent_kernel/tasks/blackwell/)"
        MOE_IMPL["moe_linear_sm100.cuh"]
        TOPK_IMPL["topk_softmax_sm100.cuh"]
        FP8_QUANT["per_token_group_quantize_fp8.cuh"]
        TMEM_ALLOC["cute::tmem_allocator_sm100.hpp"]
        UMMA_ATOM["cute::SM100_MMA_F16BF16_SS"]
    end

    MOE_GEMM --> MOE_IMPL
    MOE_IMPL --> UMMA_ATOM
    MOE_IMPL --> TMEM_ALLOC
    ROUTING --> TOPK_IMPL
    QUANT --> FP8_QUANT
```
**Sources:** [include/mirage/persistent_kernel/tasks/blackwell/moe_linear_sm100.cuh:15-20](), [include/mirage/persistent_kernel/tasks/blackwell/topk_softmax_sm100.cuh:52-54](), [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:48-50]()

## Normalization and Elementwise Operations

Mirage implements optimized **RMSNorm** and elementwise activation kernels to minimize memory bandwidth overhead.

### RMSNorm Implementation
The `rms_norm_hopper_impl` and similar kernels perform:
1.  **Parallel Reduction:** Threads compute $x^2$ and use `shfl_xor_sync` for warp-level reduction [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:112-115]().
2.  **Block Reduction:** Warp results are stored in shared memory (`reduce_smem`) for final block-level reduction [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:116-128]().
3.  **Normalization:** Compute $rms\_rcp = \text{rsqrt}(\frac{\sum x^2}{N} + \epsilon)$ [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:130]().
4.  **Scaling:** Multiply normalized values by the learnable weight $\gamma$ [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:133-138]().

### Elementwise Operations (SiLU, GeLU)
The `perform_element_unary_op` function implements various activation functions:
- **SiLU:** $x \cdot \text{sigmoid}(x) = x \cdot (1 / (1 + \exp(-x)))$ [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:41-42]().
- **GeLU:** Standard approximation using `erff` [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:43-45]().
- **Chain Execution:** Mirage supports chaining multiple unary operations via `perform_element_unary_chain` to avoid multiple passes over memory [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:72-80]().

**Sources:** [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:19-23](), [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:33-63]()

## Multi-Token and Latent Operations

For models like DeepSeek V3, Mirage includes specialized kernels for Multi-Latent Attention (MLA) prep and multi-token processing.

- **MLA KV Cache Gather:** The `mla_kv_cache_gather_sm100_task_impl` gathers paged KV cache entries (c_latent and k_pe) into a contiguous buffer for TMA-based MLA decoding [include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh:40-49](). It uses vectorized `uint4` loads to handle the 512-dim latent and 64-dim RoPE components [include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh:93-107]().
- **Mul-Sum-Add:** A specialized expert output aggregator (`mul_sum_add_sm100_task_impl`) that computes the weighted sum of expert outputs across `NUM_TOPK` experts and adds a residual connection [include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh:24-32]().

**Sources:** [include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh:16-25](), [include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh:19-23]()

### Code Entity Space: Normalization and Attention Support
```mermaid
graph LR
    subgraph "Normalization & Elementwise"
        RMS_H["rms_norm_hopper_impl<br/>(rmsnorm_hopper.cuh)"]
        UNARY["perform_element_unary_op<br/>(element_unary.cuh)"]
        BINARY["div_col / mul<br/>(element_binary.cuh)"]
    end

    subgraph "Attention Support"
        MLA_GATHER["mla_kv_cache_gather_sm100_task_impl<br/>(mla_kv_cache_gather_sm100.cuh)"]
        MOE_SUM["mul_sum_add_sm100_task_impl<br/>(mul_sum_add_sm100.cuh)"]
    end

    RMS_H -- "Output" --> MOE_SUM
    UNARY -- "Activation" --> BINARY
    MLA_GATHER -- "Prepares" --> CONTIG_BUF["Contiguous KV Buffer"]
```
**Sources:** [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:19-23](), [include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh:43-44](), [include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh:24-28](), [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:33-35]()

---

# Page: Attention Kernels

# Attention Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention.cuh](include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_32_64.cuh](include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_32_64.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh](include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/single_batch_decoding.cuh](include/mirage/persistent_kernel/tasks/ampere/single_batch_decoding.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/attention_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/attention_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_prefill_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_prefill_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_sm100_2sm.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_sm100_2sm.cuh)
- [include/mirage/persistent_kernel/tasks/common/utils.cuh](include/mirage/persistent_kernel/tasks/common/utils.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/task_header.cuh](include/mirage/persistent_kernel/tasks/hopper/task_header.cuh)
- [tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_mla_decode.cu](tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_mla_decode.cu)
- [tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_mla_prefill.cu](tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_mla_prefill.cu)
- [tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_sm100_mla.cu](tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_sm100_mla.cu)
- [tests/runtime_python/blackwell/sm100_mla/setup.py](tests/runtime_python/blackwell/sm100_mla/setup.py)
- [tests/runtime_python/blackwell/sm100_mla/test_mla_attention.py](tests/runtime_python/blackwell/sm100_mla/test_mla_attention.py)
- [tests/runtime_python/blackwell/sm100_mla/test_mla_mtp.py](tests/runtime_python/blackwell/sm100_mla/test_mla_mtp.py)
- [tests/runtime_python/runtime_kernel_wrapper.cu](tests/runtime_python/runtime_kernel_wrapper.cu)
- [tests/runtime_python/setup.py](tests/runtime_python/setup.py)
- [tests/runtime_python/test_attention/runtime_kernel_wrapper.cu](tests/runtime_python/test_attention/runtime_kernel_wrapper.cu)
- [tests/runtime_python/test_attention/setup.py](tests/runtime_python/test_attention/setup.py)
- [tests/runtime_python/test_attention/test_multitoken_paged_attention.py](tests/runtime_python/test_attention/test_multitoken_paged_attention.py)
- [tests/runtime_python/test_linear.py](tests/runtime_python/test_linear.py)
- [tests/runtime_python/test_norm_linear.py](tests/runtime_python/test_norm_linear.py)
- [tests/runtime_python/test_silu_mul_linear.py](tests/runtime_python/test_silu_mul_linear.py)

</details>



This page documents the paged attention kernel implementations used by the PersistentKernel runtime system. These are custom CUDA kernels optimized for LLM inference that support multi-token prefill and decoding with paged KV-cache management, FlashAttention-2 optimizations, and architecture-specific features (Ampere, Hopper, Blackwell).

For attention kernel integration with the persistent kernel task system, see [Task Graph Generation and Runtime](3.3). For KV-cache page management and memory allocation, see [Paged KV-Cache Management](3.6). For other CUDA kernels like linear algebra operations, see [Linear Algebra Kernels](3.5.1).

## Overview

Mirage implements paged attention kernels that process multiple tokens per request in a single kernel invocation, supporting both prefill (processing multiple query tokens) and decoding (single query token) phases:

| Kernel Variant | Function Name | Architecture | Key Features |
|----------------|---------------|--------------|--------------|
| Ampere Multi-token | `multitoken_paged_attention_task_impl_4_16` | sm_80 | MMA m16n16k16, async copy, tiled layouts |
| Hopper Multi-token | `multitoken_paged_attention_hopper_impl` | sm_90a | WGMMA m64n64k16, TMA, producer-consumer warpgroups |
| Blackwell Multi-token | `multitoken_paged_attention_sm100_task_impl` | sm_100 | WGMMA m64n64k16, 2SM multicast, enhanced barriers |
| Blackwell MLA | `mla_decode_sm100_task_impl` | sm_100 | Multi-head Latent Attention, TMA tiled descriptors |
| Blackwell MLA MTP | `mla_mtp_decode_sm100_task_impl` | sm_100 | Multi-Token Prediction (Q_LEN 1-4), Split-K support |

All variants share common architectural patterns:
- **Paged KV-cache access**: Use indirect indexing through page tables to access non-contiguous memory [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:108-129]().
- **Multi-token processing**: Handle 1-8 query tokens per request with causal masking [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:39-40]().
- **Chunked KV processing**: Process KV cache in 64-128 token tiles to fit in shared memory [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:68-71]().
- **Double buffering**: Overlap memory loads with computation for KV tiles [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh:77-80]().
- **Online FlashAttention**: Track running max and sum to avoid materializing full attention matrix [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:480-550]().
- **Optional features**: RMS normalization and rotary position embeddings (RoPE) [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:51-57]().

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:1-689](), [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh:1-1000](), [include/mirage/persistent_kernel/tasks/blackwell/attention_sm100.cuh:1-689](), [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:1-91]()

## Paged Attention Architecture

The paged attention system uses an indirect memory access pattern where KV-cache is allocated in fixed-size pages, allowing non-contiguous memory allocation and efficient memory utilization for variable-length sequences.

**Title: Paged KV-Cache Access Pattern**

```mermaid
graph TB
    subgraph "Per-Request Metadata"
        QO_INDPTR["qo_indptr_buffer_ptr<br/>Token ranges per request"]
        KV_INDPTR["paged_kv_indptr_buffer_ptr<br/>Page ranges per request"]
        KV_INDICES["paged_kv_indices_buffer_ptr<br/>Physical page IDs"]
        LAST_LEN["paged_kv_last_page_len_buffer_ptr<br/>Tokens in final page"]
    end
    
    subgraph "Logical View"
        REQUEST["request_id<br/>Tokens: [first_token_pos - last_token_pos]<br/>Seq Length: seq_len"]
        LOGICAL["Logical KV sequence<br/>[0, 1, 2, ..., seq_len]"]
    end
    
    subgraph "Physical Memory"
        PAGE0["Page Index[0]<br/>Tokens [0-PAGE_SIZE]"]
        PAGE1["Page Index[1]<br/>Tokens [PAGE_SIZE-2*PAGE_SIZE]"]
        PAGEN["Page Index[N]<br/>Tokens in last page"]
    end
    
    REQUEST --> QO_INDPTR
    REQUEST --> KV_INDPTR
    KV_INDPTR --> KV_INDICES
    KV_INDICES --> PAGE0
    KV_INDICES --> PAGE1
    KV_INDICES --> PAGEN
    LOGICAL -.maps to.-> PAGE0
    LOGICAL -.maps to.-> PAGE1
    LOGICAL -.maps to.-> PAGEN
```

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:81-104](), [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh:91-113]()

The kernel loads page indices into shared memory at the start of execution and uses them to compute physical addresses for each KV tile access:

```cpp
// Load the paged KV indices into shared memory [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:108-116]
__shared__ __align__(16) int page_indices[MAX_PAGES_PER_REQUEST];
#pragma unroll
for (int i = threadIdx.x; i < num_pages * sizeof(int) / 16; i += NUM_THREADS) {
    __uint128_t const *src_ptr = reinterpret_cast<__uint128_t const *>(paged_kv_indices_buffer_ptr) + i;
    __uint128_t *dst_ptr = reinterpret_cast<__uint128_t *>(page_indices) + i;
    *dst_ptr = *src_ptr;
}
```

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:108-129](), [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:260-273]()

## Multitoken Paged Attention Kernel (Ampere)

The Ampere implementation serves as the baseline architecture, using traditional MMA instructions and async copy primitives available on sm_80 hardware.

### Template Parameters and Configuration

The `multitoken_paged_attention_task_impl_4_16` function is defined with the following template signature:

```cpp
template <typename T,
          int NUM_QO_HEADS,
          int NUM_KV_HEADS,
          int KV_CACHE_STRIDE,
          int QKV_STRIDE,
          int O_STRIDE,
          int HEAD_DIM,
          int MAX_SEQ_LEN,
          int PAGE_SIZE,
          int MAX_TOKENS = 8>
__device__ __forceinline__ void multitoken_paged_attention_task_impl_4_16(...)
```

Key compile-time constants:
- `MAX_TOKENS = 8`: Maximum query tokens processed per invocation [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:39]().
- `KV_TILE_SIZE = 64`: Number of KV tokens per shared memory tile [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:68]().
- `CP_CHUNK_SIZE = 16 / sizeof(T)`: Elements per async copy (8 for bfloat16) [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:67]().
- `MMA_ITERS_M = (MAX_TOKENS * NUM_QO_PER_KV + 15) / 16`: MMA iterations over M dimension [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:73]().

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:30-76]()

### Shared Memory Layout

The kernel uses carefully orchestrated shared memory buffers to enable double buffering and efficient tensor core operations:

**Title: Ampere Shared Memory Layout**

```mermaid
graph TB
    subgraph "Device Memory"
        QKV["qkv_ptr<br/>Packed QKV tensor"]
        PAGED_K["paged_k_cache_ptr<br/>K Cache Pages"]
        PAGED_V["paged_v_cache_ptr<br/>V Cache Pages"]
    end
    
    subgraph "Shared Memory"
        S_Q["S_Q_OFFSET<br/>Query buffer"]
        S_K["S_K_OFFSET<br/>K Tile 0"]
        S_K_BUF["S_K_BUFFER_OFFSET<br/>K Tile 1"]
        S_V["S_V_OFFSET<br/>V Tile 0"]
        S_V_BUF["S_V_BUFFER_OFFSET<br/>V Tile 1"]
        META["Flash Meta Buffers<br/>S_M_BUFFER_OFFSET<br/>S_D_BUFFER_OFFSET<br/>S_O_BUFFER_OFFSET"]
    end
    
    QKV --> S_Q
    PAGED_K --> S_K
    PAGED_K --> S_K_BUF
    PAGED_V --> S_V
    PAGED_V --> S_V_BUF
```

The shared memory layout carefully reuses space, with the output buffer overlapping with FlashAttention metadata buffers since they are used in different kernel phases [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:173-200]().

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:153-208]()

## Hopper Architecture Optimizations

The Hopper (sm_90a) implementation introduces significant architectural improvements through WGMMA instructions and producer-consumer warpgroups.

### Producer-Consumer Warpgroup Model

Hopper kernels utilize a split model where one warpgroup handles data movement (Producer) and another handles computation (Consumer).

**Title: Hopper Producer-Consumer Execution**

```mermaid
graph TB
    subgraph "Producer Warpgroup"
        LOAD_Q["load_smem(q_smem, q_dmem)"]
        LOAD_KV["cp_async_wait<0><br/>Load KV Tile into S_K/S_V"]
        ARRIVE["arrive(k_barrier, 1)<br/>arrive(v_barrier, 1)"]
    end
    
    subgraph "Consumer Warpgroup"
        WAIT["wait(k_barrier, phase)<br/>wait(v_barrier, phase)"]
        COMPUTE["WGMMA Q @ K^T<br/>Softmax<br/>WGMMA P @ V"]
        DONE["arrive(compute_done, 1)"]
    end
    
    ARRIVE --> WAIT
    DONE --> LOAD_KV
```

The producer-consumer model uses named barriers for synchronization [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh:79-80]().

**Sources:** [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh:73-90](), [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh:269-403]()

## Blackwell and MLA Kernels

Mirage includes specialized support for DeepSeek V3's Multi-head Latent Attention (MLA) on Blackwell (SM100) hardware.

### MLA Decode and MTP

The Blackwell implementation provides high-performance MLA kernels using `tcgen05` (Tensor Core Generation 5) instructions and TMA.

**Title: Blackwell MLA Decode Data Flow**

```mermaid
graph LR
    subgraph "Inputs"
        Q_TM["Q_tm_ptr<br/>TMA Descriptor for Q"]
        KV_TM["KV_tm_ptr<br/>TMA Descriptor for KV"]
    end
    
    subgraph "Kernel Pipeline"
        TMA_LD["TMA Load to SMEM<br/>mbar_tx & cp.async.bulk"]
        TC_MMA["tcgen05.mma<br/>m128n128k16 MMA"]
        SOFTMAX["Online Softmax<br/>row_max & row_sum"]
        TMA_ST["TMA Store to Global<br/>Oout"]
    end
    
    Q_TM --> TMA_LD
    KV_TM --> TMA_LD
    TMA_LD --> TC_MMA
    TC_MMA --> SOFTMAX
    SOFTMAX --> TMA_ST
```

**MLA Configuration Constants:**
- `MLA_D_K = 576`: Total latent key dimension [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh:31]().
- `MLA_D_V = 512`: Latent value dimension [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh:32]().
- `MLA_TILE_S = 128`: Sequence tile size [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh:33]().

The **MLA Multi-Token Prediction (MTP)** kernel variant (`mla_mtp_decode_sm100_task_impl`) supports processing multiple queries (`Q_LEN` up to 4) against the same KV cache, utilizing Split-K parallelism [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:17-23]().

**Sources:** [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh:30-50](), [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:35-63](), [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:78-91]()

### TMA Tiled Descriptors

Blackwell kernels heavily leverage TMA (Tensor Memory Accelerator) descriptors. In the MLA kernel, `tcgen05.mma` instructions reference shared memory offsets via `make_desc` and instruction descriptors (`idesc_qk`, `idesc_pv`) to control matrix shapes and layouts [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh:137-142]().

**Sources:** [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh:118-142](), [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:158-163]()

## Common Optimization Patterns

### Attention Scaling Optimization

All kernels use base-2 exponentials instead of natural exponentials for better performance by pre-multiplying the scale factor by `log2e`:

```cpp
// include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:76
float const sm_scale = 1.0f / sqrtf(static_cast<float>(HEAD_DIM)) * log2e;
```

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:76](), [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh:85]()

### Single Batch Decoding

For low-latency single-batch scenarios, Mirage provides a simplified `single_batch_decoding_kernel` that avoids the overhead of general paged metadata when processing a single request [include/mirage/persistent_kernel/tasks/ampere/single_batch_decoding.cuh:37-50](). This kernel uses a fixed `MAX_SEQ_LEN` of 512 and performs direct cache updates [include/mirage/persistent_kernel/tasks/ampere/single_batch_decoding.cuh:52-78]().

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/single_batch_decoding.cuh:28-78]()

---

# Page: Hopper and Blackwell Optimizations

# Hopper and Blackwell Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/qwen3/demo_hopper.py](demo/qwen3/demo_hopper.py)
- [include/mirage/persistent_kernel/tasks/blackwell/dflash_attention_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/dflash_attention_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/dflash_kv_store_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/dflash_kv_store_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/dflash_norm_rope_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/dflash_norm_rope_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/sm100_ptx.cuh](include/mirage/persistent_kernel/tasks/blackwell/sm100_ptx.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/barrier.cuh](include/mirage/persistent_kernel/tasks/hopper/barrier.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/linear_swapAB_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/linear_swapAB_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/matmul_demo_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/matmul_demo_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/moe_linear_swapAB_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/moe_linear_swapAB_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/tma.cuh](include/mirage/persistent_kernel/tasks/hopper/tma.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/utils.cuh](include/mirage/persistent_kernel/tasks/hopper/utils.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/wgmma.cuh](include/mirage/persistent_kernel/tasks/hopper/wgmma.cuh)
- [python/mirage/mpk/models/dflash/__init__.py](python/mirage/mpk/models/dflash/__init__.py)
- [python/mirage/mpk/models/dflash/builder.py](python/mirage/mpk/models/dflash/builder.py)
- [tests/runtime_python/cute/hopper/gemm.cu](tests/runtime_python/cute/hopper/gemm.cu)
- [tests/runtime_python/hopper-moe/runtime_kernel_wrapper_moe_hopper.cu](tests/runtime_python/hopper-moe/runtime_kernel_wrapper_moe_hopper.cu)
- [tests/runtime_python/hopper-moe/setup.py](tests/runtime_python/hopper-moe/setup.py)
- [tests/runtime_python/hopper-moe/test_moe_w13_linear_hopper.py](tests/runtime_python/hopper-moe/test_moe_w13_linear_hopper.py)
- [tests/runtime_python/hopper-moe/test_moe_w2_linear_hopper.py](tests/runtime_python/hopper-moe/test_moe_w2_linear_hopper.py)
- [tests/runtime_python/hopper/runtime_kernel_wrapper_hopper.cu](tests/runtime_python/hopper/runtime_kernel_wrapper_hopper.cu)
- [tests/runtime_python/hopper/setup.py](tests/runtime_python/hopper/setup.py)
- [tests/runtime_python/hopper/test_multitoken_paged_attention_hopper.py](tests/runtime_python/hopper/test_multitoken_paged_attention_hopper.py)

</details>



This page documents architecture-specific optimizations for NVIDIA Hopper (compute capability 9.0+) and Blackwell (compute capability 10.0+) GPUs in Mirage. These optimizations leverage hardware features like TMA (Tensor Memory Accelerator), WGMMA (Warp Group Matrix Multiply Accumulate), and SM100-specific instructions to achieve superior performance for LLM inference workloads.

For general kernel implementations that work across architectures, see [Linear Algebra Kernels](3.5.1) and [Attention Kernels](3.5.2).

## Architecture Feature Overview

Hopper and Blackwell architectures introduce significant hardware improvements over previous generations:

```mermaid
graph TB
    subgraph "Ampere (SM 8.x)"
        A_SMEM["96KB Shared Memory"]
        A_ASYNC["cp.async<br/>Software-managed"]
        A_MMA["WMMA Instructions<br/>Standard MMA"]
    end
    
    subgraph "Hopper (SM 9.x)"
        H_SMEM["227KB Shared Memory"]
        H_TMA["TMA Units<br/>Hardware-accelerated<br/>Async Copy"]
        H_WGMMA["WGMMA Instructions<br/>Warp Group Level<br/>64x64x16 atoms"]
        H_BARRIER["Async Barriers<br/>Transaction-based"]
    end
    
    subgraph "Blackwell (SM 10.x)"
        B_SMEM["Enhanced Memory"]
        B_UMMA["UMMA Instructions<br/>Universal MMA"]
        B_SM100["SM100 PTX<br/>dflash optimizations"]
        B_MULTICAST["2SM Multicast<br/>Hardware-level data sharing"]
    end
    
    A_SMEM --> H_SMEM
    A_ASYNC --> H_TMA
    A_MMA --> H_WGMMA
    H_SMEM --> B_SMEM
    H_WGMMA --> B_UMMA
    H_TMA --> B_SM100
```

**Sources:** [demo/qwen3/demo_hopper.py:12-49](), [include/mirage/persistent_kernel/tasks/hopper/wgmma.cuh:93-100]()

### Key Features by Architecture

| Feature | Hopper (SM 9.0) | Blackwell (SM 10.0) |
|---------|-----------------|---------------------|
| Shared Memory | Up to 227KB | Enhanced capacity |
| Async Copy | TMA (hardware-accelerated) | Enhanced TMA / dflash |
| Matrix Multiply | WGMMA (warp group level) | UMMA / SM100 Specialized |
| Barriers | Async transaction barriers | Enhanced barriers |
| Attention | Paged Attention (Hopper) | dflash Attention (Blackwell) |

**Sources:** [include/mirage/persistent_kernel/tasks/hopper/wgmma.cuh:93-100](), [include/mirage/persistent_kernel/tasks/blackwell/dflash_attention_sm100.cuh:1-50]()

## TMA (Tensor Memory Accelerator)

TMA is a hardware unit in Hopper that accelerates asynchronous memory transfers between global and shared memory. Unlike software-managed `cp.async`, TMA operations are managed by dedicated hardware using descriptors.

### TMA Descriptor Creation
Mirage uses `fill_tma_desc` to populate the `CUtensorMap` structure, which defines the global memory shape, stride, and shared memory box size.

```mermaid
graph TB
    INPUT["Tensor Metadata<br/>dims, strides, ptr"]
    
    INPUT --> SHAPE["Global Memory Shape<br/>gmem_shape[2]"]
    INPUT --> STRIDE["Global Memory Stride<br/>gmem_stride[2]"]
    INPUT --> BOX["Shared Memory Box<br/>smem_shape[2]"]
    
    SHAPE --> DESC["CUtensorMap<br/>TMA Descriptor"]
    STRIDE --> DESC
    BOX --> DESC
    
    DESC --> API["fill_tma_desc<br/>Runtime Utility"]
```

**Sources:** [tests/runtime_python/hopper-moe/runtime_kernel_wrapper_moe_hopper.cu:151-165]()

The `tma_2d` class encapsulates these descriptors for specific kernel configurations, such as weights in MoE or Linear layers [tests/runtime_python/hopper/runtime_kernel_wrapper_hopper.cu:103-161]().

### TMA in Linear Kernels
The Hopper linear kernel (`linear_swapAB_kernel_hopper`) demonstrates TMA usage with explicit barrier synchronization [include/mirage/persistent_kernel/tasks/hopper/linear_swapAB_hopper.cuh:212-264](). It calculates offsets for `SHARED_INPUT_BARRIER_OFFSET` and `SHARED_WEIGHT_BARRIER_OFFSET` to track data arrival [include/mirage/persistent_kernel/tasks/hopper/linear_swapAB_hopper.cuh:115-121]().

## WGMMA (Warp Group Matrix Multiply Accumulate)

WGMMA operates at warp group granularity (128 threads) and provides higher throughput than previous MMA instructions.

### Matrix Descriptors
WGMMA uses matrix descriptors (`mma_descriptor`) that encode shared memory addresses and swizzle modes [include/mirage/persistent_kernel/tasks/hopper/wgmma.cuh:46-91]().

```mermaid
graph LR
    SMEM["Shared Memory<br/>Swizzled Layout<br/>smem_tma<B,M,S>"]
    
    SMEM --> DESC_CLASS["mma_descriptor<SMEM>"]
    DESC_CLASS --> DESC_VAL["Descriptor Value<br/>64-bit encoded"]
    
    DESC_VAL --> WGMMA["wgmma.mma_async.sync.aligned"]
```

**Sources:** [include/mirage/persistent_kernel/tasks/hopper/wgmma.cuh:46-91]()

### WGMMA in Linear Kernel
Example from `linear_swapAB_kernel_hopper` using `wgmma_m64n16k16_bf16bf16bf32` [include/mirage/persistent_kernel/tasks/hopper/linear_swapAB_hopper.cuh:269-314]():
1. **Arrive**: `warpgroup_arrive()` starts the operation.
2. **Commit**: `warpgroup_commit_batch()` tracks the group [include/mirage/persistent_kernel/tasks/hopper/wgmma.cuh:93-100]().
3. **Wait**: `wgmma_async_wait<0>()` ensures completion before reading results.

## MoE (Mixture of Experts) Optimizations

Mirage implements specialized MoE kernels for Hopper using TMA and WGMMA via the `moe_linear_sm90_task_impl` function [include/mirage/persistent_kernel/tasks/hopper/moe_linear_swapAB_hopper.cuh:95-102]().

### MoE Shared Storage
The `MoESharedStorage` struct manages pipelined buffers for A and B matrices [include/mirage/persistent_kernel/tasks/hopper/moe_linear_swapAB_hopper.cuh:50-74]():
- `A`, `B`: Shared memory for weights and inputs.
- `a_full_mbar_ptr`, `b_full_mbar_ptr`: Barriers for TMA transaction tracking.

### MoE Implementation
The implementation uses `cute::local_tile` and `cute::make_tiled_mma` to partition work across the warp group [include/mirage/persistent_kernel/tasks/hopper/moe_linear_swapAB_hopper.cuh:118-139]().

## Blackwell (SM100) Specific Optimizations

Blackwell optimizations focus on the **dflash** attention mechanism and SM100 PTX instructions.

### dflash Attention Mechanism
The `dflash` implementation includes several specialized kernels for Blackwell:
- `dflash_attention_sm100`: Main attention loop using Blackwell-specific UMMA/MMA instructions [include/mirage/persistent_kernel/tasks/blackwell/dflash_attention_sm100.cuh:185-200]().
- `dflash_norm_rope_sm100`: Per-head RMSNorm and RoPE application within the persistent kernel [include/mirage/persistent_kernel/tasks/blackwell/dflash_norm_rope_sm100.cuh:35-42]().
- `dflash_kv_store_sm100`: Standalone paged KV-cache store for writing projected K/V tokens into the draft cache [include/mirage/persistent_kernel/tasks/blackwell/dflash_kv_store_sm100.cuh:39-45]().

### SM100 Instruction Mapping
The codebase maps system-level attention logic to SM100-specific code entities:

```mermaid
graph TB
    subgraph "Blackwell Runtime Space"
        MODEL["DFlash Builder<br/>builder.py"]
        K_STORE["KV Store<br/>dflash_kv_store_sm100"]
        ATTN_EXEC["Attention Execution<br/>dflash_attention_sm100"]
    end
    
    subgraph "Code Entity Space"
        PTX["sm100_ptx.cuh<br/>Inline Assembly"]
        ROPE["dflash_norm_rope_sm100.cuh<br/>RMSNorm + RoPE"]
        TMA_2D["tma.cuh<br/>TMA Descriptors"]
    end
    
    MODEL --> ATTN_EXEC
    ATTN_EXEC --> PTX
    K_STORE --> TMA_2D
    ATTN_EXEC --> ROPE
```

**Sources:** [include/mirage/persistent_kernel/tasks/blackwell/dflash_attention_sm100.cuh:1-50](), [include/mirage/persistent_kernel/tasks/blackwell/sm100_ptx.cuh:1-30](), [python/mirage/mpk/models/dflash/builder.py:1-40]()

## Performance Tuning

### Grid Size Heuristics
For Hopper, grid sizes are tuned based on layer characteristics [demo/qwen3/demo_hopper.py:12-29]():
- **Linear with Residual**: Typically `size // 64` as they are more memory-bound [demo/qwen3/demo_hopper.py:15-18]().
- **LM Head**: Partitioned to `size // 256` due to large output dimensions [demo/qwen3/demo_hopper.py:20-21]().
- **Standard Linear**: Optimized to use 128, 96, or 64 SMs [demo/qwen3/demo_hopper.py:22-28]().

### Build Configuration
Hopper and Blackwell kernels require specific NVCC flags for the SM90a and SM100 architectures [tests/runtime_python/hopper/setup.py:46-58]():
- `-DMIRAGE_GRACE_HOPPER` [tests/runtime_python/hopper/setup.py:47]()
- `-DMPK_TARGET_CC=90` (for Hopper) [tests/runtime_python/hopper/setup.py:49]()
- `-gencode=arch=compute_90a,code=sm_90a` [tests/runtime_python/hopper/setup.py:52]()

**Sources:** [demo/qwen3/demo_hopper.py:12-29](), [tests/runtime_python/hopper/setup.py:46-58]()

---

# Page: Paged KV-Cache Management

# Paged KV-Cache Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/llama3/models/rope.py](demo/llama3/models/rope.py)
- [include/mirage/kernel/task_register.h](include/mirage/kernel/task_register.h)
- [include/mirage/persistent_kernel/persistent_kernel.cuh](include/mirage/persistent_kernel/persistent_kernel.cuh)
- [include/mirage/persistent_kernel/runtime_header.h](include/mirage/persistent_kernel/runtime_header.h)
- [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention.cuh](include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/single_batch_decoding.cuh](include/mirage/persistent_kernel/tasks/ampere/single_batch_decoding.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh](include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh)
- [include/mirage/persistent_kernel/tasks/common/utils.cuh](include/mirage/persistent_kernel/tasks/common/utils.cuh)
- [include/mirage/persistent_kernel/tma.cuh](include/mirage/persistent_kernel/tma.cuh)
- [python/mirage/mpk/persistent_kernel.py](python/mirage/mpk/persistent_kernel.py)
- [src/kernel/graph.cc](src/kernel/graph.cc)
- [src/kernel/runtime.cc](src/kernel/runtime.cc)
- [src/kernel/task_register.cc](src/kernel/task_register.cc)
- [tests/runtime_python/test_attention/runtime_kernel_wrapper.cu](tests/runtime_python/test_attention/runtime_kernel_wrapper.cu)
- [tests/runtime_python/test_attention/setup.py](tests/runtime_python/test_attention/setup.py)
- [tests/runtime_python/test_attention/test_multitoken_paged_attention.py](tests/runtime_python/test_attention/test_multitoken_paged_attention.py)
- [tests/runtime_python/test_multitoken_paged_attention.py](tests/runtime_python/test_multitoken_paged_attention.py)
- [tests/runtime_python/test_paged_attention.py](tests/runtime_python/test_paged_attention.py)

</details>



## Purpose and Scope

This page documents the paged KV-cache management system in Mirage's Persistent Kernel (MPK) runtime. Paging enables efficient memory allocation for variable-length sequences in batched LLM inference by organizing key-value caches into fixed-size pages and using indirection buffers for non-contiguous memory access.

For information about the overall Persistent Kernel architecture, see [3.1](). For attention kernel implementations that consume paged KV-caches, see [3.5.2](). For the Python API to define paged attention layers, see [3.2]().

---

## Overview

Paged KV-cache management solves the problem of efficiently storing and accessing variable-length key-value sequences across multiple batched requests. Instead of pre-allocating contiguous memory for the maximum sequence length, the system:

1.  Divides memory into fixed-size **pages** (e.g., 64 tokens per page) [[include/mirage/persistent_kernel/persistent_kernel.cuh:61]]().
2.  Maintains a **page queue** for tracking free pages [[include/mirage/persistent_kernel/persistent_kernel.cuh:165-169]]().
3.  Uses **indirection buffers** to map logical sequence positions to physical pages [[include/mirage/persistent_kernel/persistent_kernel.cuh:161-163]]().
4.  Dynamically allocates/deallocates pages as requests progress [[include/mirage/persistent_kernel/persistent_kernel.cuh:202-213]]().

This approach significantly reduces memory waste and enables higher batch sizes.

### System Architecture to Code Entity Mapping

The following diagram bridges the high-level paged memory concept to the specific `RuntimeConfig` members and CUDA kernels that manage them.

```mermaid
graph TB
    subgraph "Request Management [RuntimeConfig]"
        REQ["Active Requests<br/>(MPK_MAX_NUM_BATCHED_REQUESTS)"]
        TOKENS["config.tokens buffer"]
        STEP["config.step[request_id]"]
    end
    
    subgraph "Page Allocation [init_kernel]"
        QUEUE["config.page_queue"]
        HEAD["*config.page_queue_head"]
        TAIL["*config.page_queue_tail"]
    end
    
    subgraph "Indirection Buffers [RuntimeConfig]"
        QO_INDPTR["config.qo_indptr_buffer"]
        KV_INDPTR["config.paged_kv_indptr_buffer"]
        KV_INDICES["config.paged_kv_indices_buffer"]
    end
    
    subgraph "Physical KV Cache [DTensor]"
        K_CACHE["K Cache Tensor"]
        V_CACHE["V Cache Tensor"]
    end
    
    REQ --> QO_INDPTR
    REQ --> KV_INDPTR
    KV_INDPTR --> KV_INDICES
    KV_INDICES --> K_CACHE
    KV_INDICES --> V_CACHE
    QUEUE --> HEAD
    QUEUE --> TAIL
    HEAD -. "pop page" .-> KV_INDICES
    TAIL -. "push page" .-> QUEUE
```

**Diagram: Paged KV-Cache Architecture Overview**

Sources: [[include/mirage/persistent_kernel/persistent_kernel.cuh:143-187]](), [[include/mirage/persistent_kernel/persistent_kernel.cuh:1153-1180]]()

---

## Configuration Parameters

The paged KV-cache system is configured through compile-time macros and runtime parameters:

| Parameter | Description | Typical Value | Source |
|-----------|-------------|---------------|---------|
| `MPK_MAX_NUM_BATCHED_REQUESTS` | Maximum concurrent requests in a batch | 16 | [[include/mirage/persistent_kernel/persistent_kernel.cuh:58]]() |
| `MPK_MAX_NUM_BATCHED_TOKENS` | Maximum tokens processed per iteration | 64 | [[include/mirage/persistent_kernel/persistent_kernel.cuh:59]]() |
| `MPK_MAX_NUM_PAGES` | Total number of physical pages | 1024 | [[include/mirage/persistent_kernel/persistent_kernel.cuh:60]]() |
| `MPK_PAGE_SIZE` | Tokens per page | 64 | [[include/mirage/persistent_kernel/persistent_kernel.cuh:61]]() |

Sources: [[include/mirage/persistent_kernel/persistent_kernel.cuh:58-61]]()

---

## Data Structures and Initialization

### RuntimeConfig Metadata

The paged KV-cache system requires several meta tensors to be allocated and passed to the persistent kernel. These are managed within the `RuntimeConfig` struct.

- **`qo_indptr_buffer`**: Stores the starting offset for each request's query/output tokens within a flattened batch [[include/mirage/persistent_kernel/persistent_kernel.cuh:161]]().
- **`paged_kv_indptr_buffer`**: Stores the starting index in the `paged_kv_indices_buffer` for each request [[include/mirage/persistent_kernel/persistent_kernel.cuh:162]]().
- **`paged_kv_indices_buffer`**: A flattened array containing the physical page IDs assigned to every active request [[include/mirage/persistent_kernel/persistent_kernel.cuh:202]]().

### Page Queue Management

The page queue tracks which physical memory slots are available. It is initialized by `init_kernel` on the GPU [[include/mirage/persistent_kernel/persistent_kernel.cuh:143-148]]().

```cpp
// include/mirage/persistent_kernel/persistent_kernel.cuh:165-169
*config.page_queue_head = 0;
*config.page_queue_tail = MPK_MAX_NUM_PAGES;
for (int i = 0; i < MPK_MAX_NUM_PAGES; i++) {
  config.page_queue[i] = i;
}
```

Sources: [[include/mirage/persistent_kernel/persistent_kernel.cuh:143-187]]()

---

## Batch Preparation Logic

The `prepare_kernel` orchestrates page allocation/deallocation when transitioning between inference iterations.

```mermaid
flowchart TD
    START["prepare_kernel()"]
    
    subgraph "Iteration Transition"
        STEP1["Finalize Completed Requests"]
        FREE_PAGES["Push pages back to tail of config.page_queue"]
        
        STEP2["Prepare Active Requests"]
        CALC_PAGES["Calculate required pages based on config.step"]
        ALLOC_NEW["Pop new pages from head of config.page_queue"]
    end
    
    subgraph "Metadata Update"
        UPDATE_INDPTR["Update config.qo_indptr_buffer"]
        UPDATE_KV_INDPTR["Update config.paged_kv_indptr_buffer"]
        UPDATE_INDICES["Populate config.paged_kv_indices_buffer"]
    end
    
    START --> STEP1
    STEP1 --> FREE_PAGES
    FREE_PAGES --> STEP2
    STEP2 --> CALC_PAGES
    CALC_PAGES --> ALLOC_NEW
    ALLOC_NEW --> UPDATE_INDPTR
    UPDATE_INDPTR --> UPDATE_KV_INDPTR
    UPDATE_KV_INDPTR --> UPDATE_INDICES
```

**Diagram: Batch Preparation Flow**

During `prepare_kernel` execution, the scheduler determines how many new pages are required for each request based on the current `step` and the number of new tokens to be processed [[include/mirage/persistent_kernel/persistent_kernel.cuh:189-210]]().

Sources: [[include/mirage/persistent_kernel/persistent_kernel.cuh:143-210]]()

---

## Integration with Attention Kernels

### Paged Attention Tasks

Mirage supports multiple paged attention variants across different architectures, registered via `TaskType` [[include/mirage/persistent_kernel/runtime_header.h:84-190]]():

*   **`TASK_PAGED_ATTENTION_1` / `TASK_PAGED_ATTENTION_2`**: Standard paged attention variants [[include/mirage/persistent_kernel/runtime_header.h:103-104]]().
*   **`TASK_PAGED_ATTENTION_HOPPER`**: SM90 optimized paged attention [[include/mirage/persistent_kernel/runtime_header.h:113]]().
*   **`TASK_PAGED_ATTENTION_SPLIT_KV_HOPPER`**: Split-KV variant for long-context sequences on Hopper [[include/mirage/persistent_kernel/runtime_header.h:124]]().
*   **`TASK_PAGED_ATTENTION_SPLIT_KV_SM100`**: Blackwell-specific split-KV paged attention [[include/mirage/persistent_kernel/runtime_header.h:147]]().
*   **`TASK_DFLASH_ATTENTION_SM100`**: DFlash block attention implementation on Blackwell [[include/mirage/persistent_kernel/runtime_header.h:185]]().

### Kernel Registration and Code Generation

The `TaskRegister` singleton handles the mapping between high-level graph operators and specific paged attention kernel implementations.

*   **Registration**: `register_paged_attention_task` defines the parameters (head counts, rotary embeddings) required for the attention task [[include/mirage/kernel/task_register.h:39-40]]().
*   **Code Generation**: The transpiler uses `register_paged_attention_task` (and Hopper/SM100 variants) to emit CUDA code that accesses the `paged_kv_indptr_buffer` and `paged_kv_indices_buffer`. For example, `register_dflash_attention_sm100_task` generates calls to `kernel::dflash_attention_sm100` with appropriate head and stride parameters [[src/kernel/task_register.cc:166-182]]().

Sources: [[include/mirage/persistent_kernel/runtime_header.h:84-190]](), [[include/mirage/kernel/task_register.h:24-130]](), [[src/kernel/task_register.cc:126-182]]()

---

## Blackwell (SM100) and Multi-Latent Attention (MLA)

On Blackwell architectures, Mirage implements optimized **Multi-Head Latent Attention (MLA)** with paged support to handle compressed KV-caches (e.g., DeepSeek-V3).

*   **TMA Descriptors**: The system uses `fill_tma_desc` to configure hardware-accelerated Tensor Memory Accelerator (TMA) transfers. This allows kernels to fetch paged KV data directly into shared memory with minimal overhead by mapping global shapes and strides to smem box shapes [[include/mirage/persistent_kernel/tma.cuh:31-37]]().
*   **MLA Kernels**: Specific tasks like `TASK_MLA_DECODE_SM100` [[include/mirage/persistent_kernel/runtime_header.h:150]]() and `TASK_MLA_KV_GATHER_SM100` [[include/mirage/persistent_kernel/runtime_header.h:162]]() are designed to work with paged layouts.
*   **DFlash Support**: The `TASK_DFLASH_KV_STORE_SM100` [[include/mirage/persistent_kernel/runtime_header.h:189]]() handles standalone paged KV-cache materialization for DFlash attention, while `TASK_DFLASH_NORM_ROPE_SM100` [[include/mirage/persistent_kernel/runtime_header.h:187]]() handles per-head normalization and RoPE before materialization.

Sources: [[include/mirage/persistent_kernel/tma.cuh:31-171]](), [[include/mirage/persistent_kernel/runtime_header.h:150-190]](), [[include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh:27-41]]()

---

# Page: Speculative Decoding

# Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/qwen3/demo_30B_A3B_eagle3.py](demo/qwen3/demo_30B_A3B_eagle3.py)
- [demo/qwen3/demo_sampling.py](demo/qwen3/demo_sampling.py)
- [include/mirage/persistent_kernel/tasks/common/sampling.cuh](include/mirage/persistent_kernel/tasks/common/sampling.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/silu_mul_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/silu_mul_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/speculative_decoding/eagle3_ops.cuh](include/mirage/persistent_kernel/tasks/speculative_decoding/eagle3_ops.cuh)
- [python/mirage/mpk/models/eagle3/__init__.py](python/mirage/mpk/models/eagle3/__init__.py)
- [python/mirage/mpk/models/eagle3/builder.py](python/mirage/mpk/models/eagle3/builder.py)
- [python/mirage/mpk/speculative.py](python/mirage/mpk/speculative.py)

</details>



## Purpose and Scope

This document describes Mirage's speculative decoding support, which enables faster LLM inference by predicting multiple tokens at once and verifying them against the target model. Speculative decoding reduces the number of full model forward passes required during generation by using draft methods to propose candidate tokens.

Mirage supports several speculative decoding strategies, including **Prompt Lookup Decoding** (pattern matching in the prompt), **Lookahead Decoding**, and **Eagle3** (a draft-head based speculative architecture).

For information about the overall PersistentKernel system that executes these operations, see [Architecture and Design](3.1). For details on specific CUDA kernel implementations, see [CUDA Kernel Implementations](3.5).

## Configuration and API

Speculative decoding is configured via the `SpecDecodeConfig` hierarchy in Python. Users can select a strategy and tune parameters such as speculation length and n-gram size.

| Strategy | Config Class | Key Parameters |
| :--- | :--- | :--- |
| **Lookahead** | `LookaheadConfig` | `spec_length` [python/mirage/mpk/speculative.py:13-15]() |
| **Prompt Lookup** | `PromptLookupConfig` | `ngram_size`, `spec_length` [python/mirage/mpk/speculative.py:18-21]() |
| **Eagle3** | `Eagle3Config` | `draft_model_path`, `spec_length`, `rejection_sample_method` [python/mirage/mpk/speculative.py:24-31]() |

The `spec_decode_class` helper function instantiates these configurations based on user input strings [python/mirage/mpk/speculative.py:34-56]().

**Sources:** [python/mirage/mpk/speculative.py:8-57]()

## Conceptual Overview

Speculative decoding in Mirage follows a draft-verify pattern optimized for the Persistent Kernel architecture. The system uses specialized tasks for token management, such as remapping vocabulary IDs and committing verified sequences.

### System Data Flow (Eagle3)

The diagram below bridges the Python configuration space to the CUDA kernel implementation space, showing how Eagle3-specific operations interact with the runtime.

```mermaid
graph TB
    subgraph "Python Entity Space (mirage.mpk.models.eagle3)"
        EB["Eagle3Builder"]
        CFG["Eagle3Config"]
    end

    subgraph "CUDA Kernel Space (kernel namespace)"
        COPY["copy_layer_kernel"]
        CONCAT["concat_kernel"]
        REMAP["eagle3_d2t_remap_kernel"]
        COMMIT["eagle3_commit_kernel"]
        SAMP["sampling_from_logits_kernel"]
    end

    subgraph "Hardware/Runtime Buffers"
        AUX["Aux Hidden States"]
        D2T["d2t_table (Draft-to-Target)"]
        TOK["tokens_buffer"]
    end

    EB -- "uses" --> CFG
    CFG -- "configures" --> REMAP
    COPY -- "captures" --> AUX
    CONCAT -- "prepares QKV input" --> SAMP
    SAMP -- "generates hot_id" --> REMAP
    REMAP -- "reads" --> D2T
    REMAP -- "outputs target_id" --> COMMIT
    COMMIT -- "updates" --> TOK
```

**Sources:** [python/mirage/mpk/speculative.py:24-31](), [include/mirage/persistent_kernel/tasks/speculative_decoding/eagle3_ops.cuh:34-157](), [include/mirage/persistent_kernel/tasks/common/sampling.cuh:162-167]()

## Eagle3 Speculative Decoding

Eagle3 is a speculative decoding method that uses a lightweight draft model (typically a single Transformer layer with a "hot" vocabulary head) to predict future tokens. Mirage provides a suite of specialized kernels and a builder class to support the Eagle3 workflow.

### Eagle3Builder and Weights
The `Eagle3Builder` class manages the construction of the draft and verification task graphs [python/mirage/mpk/models/eagle3/builder.py:34-56](). It handles weight shuffling for fused layouts:
*   **Fused QKV**: Eagle3 Q/K/V weights take input dimension `2 * hidden_size` (concatenated embedding and hidden state) [python/mirage/mpk/models/eagle3/builder.py:124-131]().
*   **Vocabulary Padding**: The draft LM head is padded to 32,256 to ensure 16B alignment for TMA descriptors [python/mirage/mpk/models/eagle3/builder.py:157-162]().

### Key Eagle3 Kernels

1.  **`copy_layer_kernel`**: Captures target model intermediate hidden states into dedicated auxiliary buffers. This is necessary because the MPK runtime reuses intermediate buffers across layers [include/mirage/persistent_kernel/tasks/speculative_decoding/eagle3_ops.cuh:34-48]().
2.  **`concat_kernel`**: Combines auxiliary hidden states (3H → H) before projection, or combines embeddings and hidden states (2H) for draft attention input [include/mirage/persistent_kernel/tasks/speculative_decoding/eagle3_ops.cuh:60-80]().
3.  **`eagle3_d2t_remap_kernel`**: Converts tokens from the draft model's "hot" vocabulary to the target model's full vocabulary using a `d2t` lookup table: `target_id = hot_id + d2t[hot_id]` [include/mirage/persistent_kernel/tasks/speculative_decoding/eagle3_ops.cuh:102-122]().
4.  **`eagle3_commit_kernel`**: An atomic operation that writes verified prefixes, publishes `accepted_count` to the runtime, and snapshots draft tokens for the next iteration [include/mirage/persistent_kernel/tasks/speculative_decoding/eagle3_ops.cuh:157-166]().

**Sources:** [include/mirage/persistent_kernel/tasks/speculative_decoding/eagle3_ops.cuh:20-166](), [python/mirage/mpk/models/eagle3/builder.py:119-173]()

## Prompt Lookup and Lookahead Decoding

### Prompt Lookup Decoding
Prompt lookup searches for n-gram matches in the existing prompt to predict continuations. This is configured via `PromptLookupConfig` [python/mirage/mpk/speculative.py:18-21]().

### Lookahead Decoding
Lookahead decoding uses the model itself to speculate on future tokens by maintaining a fixed-size lookahead window. It is configured via `LookaheadConfig` with a default `spec_length` of 7 [python/mirage/mpk/speculative.py:13-15]().

## Sampling and Verification

### Gumbel-Max Sampling
Mirage implements a `sampling_from_logits_kernel` using the Gumbel-Max trick. It uses `cub::BlockReduce` for reduction across threads and `curandStatePhilox4_32_10_t` for parallel noise generation [include/mirage/persistent_kernel/tasks/common/sampling.cuh:104-108, 179-210]().

### Verification Flow
In Eagle3, the `verify_strict` output (`accepted_count`) is used by `eagle3_commit_kernel` to advance the sequence step. The system is designed to handle cases where the draft model's argmax lands in padded vocabulary regions by emitting a sentinel value (0) that the verification step will naturally reject [include/mirage/persistent_kernel/tasks/speculative_decoding/eagle3_ops.cuh:116-120]().

## Implementation Details

### Hardware Constraints
In Eagle3 demos, a specific smem overflow constraint exists on Blackwell: the `MAX_TOKENS` constant in `attention_sm100.cuh` must be adjusted to accommodate the batch size (K+1). For `K=5`, `MAX_TOKENS` should be set to 6 [demo/qwen3/demo_30B_A3B_eagle3.py:11-13]().

### Grid Sizing
For operations like RMSNorm and Linear layers, Mirage uses helper functions to determine optimal grid sizes (e.g., 64 or 96) to cover model dimensions efficiently [demo/qwen3/demo_30B_A3B_eagle3.py:19-31]().

## Usage Examples

Speculative decoding is enabled via command-line arguments in demo scripts.

### Prompt Lookup Example
```bash
python demo_sampling.py \
  --use-mirage \
  --spec-decode promptlookup \
  --ngram-size 3 \
  --spec-length 3
```
**Sources:** [demo/qwen3/demo_sampling.py:57-83]()

### Eagle3 Example
```bash
python demo_30B_A3B_eagle3.py \
  --use-mirage \
  --eagle3 \
  --eagle3-draft-path lmsys/SGLang-EAGLE3-Qwen3-30B-A3B-Instruct \
  --num-draft-steps 4
```
**Sources:** [demo/qwen3/demo_30B_A3B_eagle3.py:99-110]()

**Sources:** [python/mirage/mpk/speculative.py:1-57](), [include/mirage/persistent_kernel/tasks/speculative_decoding/eagle3_ops.cuh:1-166](), [include/mirage/persistent_kernel/tasks/common/sampling.cuh:1-210](), [demo/qwen3/demo_30B_A3B_eagle3.py:1-111](), [python/mirage/mpk/models/eagle3/builder.py:1-173]()

---

# Page: Multi-GPU Support

# Multi-GPU Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/kernel/task_register.h](include/mirage/kernel/task_register.h)
- [include/mirage/persistent_kernel/persistent_kernel.cuh](include/mirage/persistent_kernel/persistent_kernel.cuh)
- [include/mirage/persistent_kernel/runtime_header.h](include/mirage/persistent_kernel/runtime_header.h)
- [include/mirage/persistent_kernel/tasks/ampere/allreduce.cuh](include/mirage/persistent_kernel/tasks/ampere/allreduce.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh](include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/allreduce.cuh](include/mirage/persistent_kernel/tasks/hopper/allreduce.cuh)
- [include/mirage/persistent_kernel/tma.cuh](include/mirage/persistent_kernel/tma.cuh)
- [python/mirage/mpk/cuda_utils.py](python/mirage/mpk/cuda_utils.py)
- [python/mirage/mpk/persistent_kernel.py](python/mirage/mpk/persistent_kernel.py)
- [src/kernel/graph.cc](src/kernel/graph.cc)
- [src/kernel/runtime.cc](src/kernel/runtime.cc)
- [src/kernel/task_register.cc](src/kernel/task_register.cc)

</details>



## Purpose and Scope

This document explains Mirage's multi-GPU execution support, which enables the persistent kernel to execute across multiple GPUs with minimal inter-device synchronization overhead. Multi-GPU support leverages NVSHMEM for direct GPU-to-GPU communication and introduces remote schedulers to coordinate tasks across devices. This page covers the architecture, event system, task types, and NVSHMEM integration for multi-GPU execution.

For information about the persistent kernel architecture and single-GPU execution, see [3.1 Architecture and Design](3.1). For details on task graph generation, see [3.3 Task Graph Generation and Runtime](3.3).

---

## Architecture Overview

Mirage's multi-GPU support extends the persistent kernel architecture with **remote schedulers** and **remote worker queues** to coordinate execution across devices. Each GPU runs its own persistent kernel instance, with local workers, local schedulers, and remote schedulers.

### Multi-GPU Runtime Architecture

```mermaid
graph TB
    subgraph GPU0["GPU 0"]
        W0["Local Workers<br/>(MAX_NUM_WORKERS)"]
        LS0["Local Schedulers"]
        RS0["Remote Schedulers"]
        LWQ0["Local Worker Queue"]
        RWQ0["Remote Worker Queue"]
    end
    
    subgraph GPU1["GPU 1"]
        W1["Local Workers"]
        LS1["Local Schedulers"]
        RS1["Remote Schedulers"]
        LWQ1["Local Worker Queue"]
        RWQ1["Remote Worker Queue"]
    end
    
    subgraph SharedState["NVSHMEM Shared State"]
        EC["all_event_counters<br/>(atomic counters)"]
        NT["NVSHMEM Tensors<br/>(symmetric heap)"]
    end
    
    W0 -->|"fetch local tasks"| LWQ0
    W0 -->|"fetch remote tasks"| RWQ0
    LS0 -->|"enqueue"| LWQ0
    RS0 -->|"enqueue to GPU 1"| RWQ1
    
    W1 -->|"fetch local tasks"| LWQ1
    W1 -->|"fetch remote tasks"| RWQ1
    LS1 -->|"enqueue"| LWQ1
    RS1 -->|"enqueue to GPU 0"| RWQ0
    
    W0 -.->|"increment via NVSHMEM"| EC
    W1 -.->|"increment via NVSHMEM"| EC
    
    RS0 -.->|"monitor"| EC
    RS1 -.->|"monitor"| EC
    
    W0 -.->|"read/write"| NT
    W1 -.->|"read/write"| NT
```

**Key Components:**

| Component | Description | Code Entity |
|-----------|-------------|---------------|
| **Local Workers** | Execute tasks from local and remote worker queues | `MAX_NUM_WORKERS` [include/mirage/persistent_kernel/runtime_header.h:82]() |
| **Local Schedulers** | Dispatch tasks to local workers | `num_local_schedulers` [include/mirage/persistent_kernel/persistent_kernel.cuh:772]() |
| **Remote Schedulers** | Dispatch tasks to remote GPU worker queues | `num_remote_schedulers` [include/mirage/persistent_kernel/persistent_kernel.cuh:772]() |
| **Worker Queues** | Queues for tasks executing on this GPU | `config.worker_queues` [include/mirage/persistent_kernel/runtime_header.h:302]() |

Sources: [include/mirage/persistent_kernel/persistent_kernel.cuh:772-785](), [include/mirage/persistent_kernel/runtime_header.h:82, 302]()

---

## Event System for Multi-GPU Coordination

Events in the multi-GPU system encode both the **owner GPU ID** and whether the event requires **NVSHMEM signaling** for cross-GPU synchronization.

### Event ID Encoding

Event IDs are 64-bit values with the following bit layout:

```mermaid
graph LR
    E["EventId (64 bits)"]
    E --> Tag["EVENT_NVSHMEM_TAG<br/>Bit 60<br/>(0x1e00000000000000)"]
    E --> GPU["GPU ID<br/>Bits 48-32<br/>(16 bits)"]
    E --> Idx["Event Index<br/>Bits 31-0<br/>(32 bits)"]
```

| Field | Bits | Purpose |
|-------|------|---------|
| **NVSHMEM Tag** | Bit 60 | If set, event requires NVSHMEM signaling |
| **GPU ID** | Bits 48-32 | Owner GPU ID (0 to num_gpus-1) |
| **Event Index** | Bits 31-0 | Event position in the event array |

**Helper Functions:**

- `get_event_id(my_gpu_id, event_pos, nvshmem_event)` constructs an event ID [src/kernel/runtime.cc:30-36]()
- `is_nvshmem_event(event_id)` checks if NVSHMEM signaling is required [src/kernel/runtime.cc:38-40]()
- `get_event_gpu_id(event_id)` extracts the owner GPU ID [include/mirage/persistent_kernel/persistent_kernel.cuh:122-124]()
- `get_event_position_index(event_id)` extracts the event array index [include/mirage/persistent_kernel/persistent_kernel.cuh:126-128]()

Sources: [include/mirage/persistent_kernel/runtime_header.h:72-76](), [src/kernel/runtime.cc:30-40](), [include/mirage/persistent_kernel/persistent_kernel.cuh:122-128]()

---

## Multi-GPU Task Types

Mirage supports specialized task types for multi-GPU operations that perform cross-GPU communication and synchronization.

### Task Type Enumeration

```mermaid
graph TB
    MGT["Multi-GPU Tasks"]
    MGT --> AG["TASK_NVSHMEM_ALLGATHER_STRIDED_PUT<br/>(301)"]
    MGT --> AR["TASK_NVSHMEM_TILE_ALLREDUCE<br/>(302)"]
    MGT --> RED["TASK_REDUCE<br/>(107)"]
    
    AG --> AGD["Strided put operation<br/>Each subtask writes to<br/>one remote GPU"]
    AR --> ARD["Tile-based allreduce<br/>Sums data across all GPUs"]
```

**Task Types:**

| Task Type | ID | Description | Subtasks |
|-----------|--|----|----------|
| `TASK_NVSHMEM_ALLGATHER_STRIDED_PUT` | 301 | Strided put operation for allgather | `num_gpus - 1` per block |
| `TASK_NVSHMEM_TILE_ALLREDUCE` | 302 | Tile-based allreduce across GPUs | 1 per block |
| `TASK_REDUCE` | 107 | General reduction task | 1 per block |
| `TASK_MLA_MTP_DECODE_TP2_SM100` | 287 | TP=2 MLA decode for Blackwell | 1 per block |
| `TASK_MLA_PREFILL_TP8_SM100` | 295 | TP=8 MLA prefill for Blackwell | 1 per block |

**Subtask Model:**

Multi-GPU tasks can spawn multiple subtasks per thread block. For example, `TASK_NVSHMEM_ALLGATHER_STRIDED_PUT` creates `num_gpus - 1` subtasks for each thread block, where each subtask is responsible for putting data to one remote GPU [src/kernel/runtime.cc:66-74]().

Sources: [include/mirage/persistent_kernel/runtime_header.h:94, 171-183, 203-204](), [src/kernel/runtime.cc:66-74]()

---

## NVSHMEM Integration

NVSHMEM provides the low-level communication primitives for direct GPU-to-GPU data transfer and synchronization. Mirage handles architectural differences between Ampere/Hopper and Blackwell for NVSHMEM.

### NVSHMEM Architecture Specifics

On Blackwell (SM100a), Mirage uses a specialized approach to avoid register inflation and compilation issues:
- **Host-only headers** are included in the main persistent kernel to avoid device-side symbol conflicts [include/mirage/persistent_kernel/persistent_kernel.cuh:25-35]().
- **Device-side allreduce** is self-contained in `tasks/blackwell/allreduce.cuh` for Blackwell and `tasks/hopper/allreduce.cuh` for Hopper [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh:23-25]().
- **Launcher stubs** are provided in the Python launcher to initialize the runtime with rank and scheduler counts [python/mirage/mpk/persistent_kernel.py:21-92]().

### NVSHMEM Communication Flow

```mermaid
sequenceDiagram
    participant W0 as Worker (GPU 0)
    participant EC1 as Event Counter (GPU 1)
    participant RS1 as Remote Scheduler (GPU 1)
    participant WQ1 as Worker Queue (GPU 1)
    
    W0->>W0: Execute NVSHMEM task
    W0->>EC1: nvshmem_signal (GPU 1)
    Note over W0,EC1: Direct GPU-to-GPU write
    
    RS1->>EC1: nvshmem_signal_wait_until
    Note over RS1,EC1: Wait for count to reach threshold
    
    RS1->>WQ1: Enqueue dependent tasks
```

**NVSHMEM Operations:**

1. **Signal (Event Triggering)**: Workers use `nvshmemx_signal_op` to atomically increment event counters on remote GPUs [include/mirage/persistent_kernel/tasks/ampere/allreduce.cuh:52-57]().
2. **Data Transfer**: Workers use `nvshmemx_putmem_nbi_block` for non-blocking strided data transfers [include/mirage/persistent_kernel/tasks/ampere/allreduce.cuh:41-48]().

Sources: [include/mirage/persistent_kernel/persistent_kernel.cuh:23-41](), [include/mirage/persistent_kernel/tasks/ampere/allreduce.cuh:41-58](), [python/mirage/mpk/persistent_kernel.py:92]()

---

## Worker and Scheduler Execution

### Worker Execution with Multi-GPU

Workers in a multi-GPU setup fetch tasks from both **local** and **remote** worker queues. The `prepare_kernel` initializes these queues for each worker CTA.

```cpp
// Worker initialization in persistent_kernel
for (int i = blockIdx.x * blockDim.x + threadIdx.x;
     i < config.num_workers; i += gridDim.x * blockDim.x) {
    // Each worker maintains a local and a remote worker queue
    // ...
}
```

[include/mirage/persistent_kernel/persistent_kernel.cuh:193-200]()

### Scheduler Execution with Multi-GPU

**Local Schedulers** enqueue tasks to local worker queues, while **Remote Schedulers** monitor events and enqueue tasks to worker queues on other GPUs.

**Scheduler Logic:**
- `num_local_schedulers`: Handle events that trigger tasks on the local GPU.
- `num_remote_schedulers`: Handle events that trigger tasks on remote GPUs via NVSHMEM signaling.

Sources: [include/mirage/persistent_kernel/persistent_kernel.cuh:193-205, 772-785]()

---

## Reduction Tasks

The reduction task implements **allreduce** functionality across multiple GPUs using specialized kernels like `nvshmem_tile_allreduce` or `reduction_kernel`.

### Reduction Task Implementation

The `register_reduction_task` function generates the CUDA implementation for cross-GPU reduction, handling the data flow between input, buffer, and output pointers:

```cpp
int TaskRegister::register_reduction_task(threadblock::Graph const &bgraph,
                                        std::vector<int> const &params) {
  // params[0]: num_gpus
  // params[1]: my_gpu_id
  // ...
  mirage::transpiler::CodeKeeper code;
  code.e("kernel::reduction_kernel<bfloat16, $, $, $, $, $>(",
         params[0], params[1], batch_size, output_size, output_stride);
  // ...
  return register_task_variant(TASK_REDUCE, code.to_string());
}
```

[src/kernel/task_register.cc:538-592]()

### Blackwell and Hopper Allreduce
On Hopper and Blackwell, a dedicated `nvshmem_tile_allreduce` is implemented using `nvshmemx::tile_sum_reduce_block` with the `NVLS_ONE_SHOT_PULL_NBI` algorithm for high-performance cross-GPU summation.

```cpp
template <typename T, int BATCH_SIZE, int OUTPUT_SIZE, int OUTPUT_STRIDE>
__device__ __forceinline__ void nvshmem_tile_allreduce(void *input_ptr,
                                                       void *output_ptr,
                                                       void *_teams,
                                                       int task_offset,
                                                       int active_tokens) {
  // Uses NVLS (NVIDIA Link Service) for one-shot reduction
  nvshmemx::tile_sum_reduce_block<..., nvshmemx::tile_coll_algo_t::NVLS_ONE_SHOT_PULL_NBI>(...);
}
```

Sources: [src/kernel/task_register.cc:538-592](), [include/mirage/persistent_kernel/tasks/hopper/allreduce.cuh:29-63](), [include/mirage/persistent_kernel/runtime_header.h:94]()

---

## Summary of Multi-GPU Components

| Entity | Role | File Reference |
|--------|------|----------------|
| `RuntimeConfig` | Holds `num_gpus`, `my_gpu_id`, and `nvshmem_teams` | [include/mirage/persistent_kernel/runtime_header.h:263-307]() |
| `EVENT_NVSHMEM_TAG` | Bit tag to identify cross-GPU events | [include/mirage/persistent_kernel/runtime_header.h:75]() |
| `TASK_NVSHMEM_TILE_ALLREDUCE` | Specialized task for tile-based allreduce | [include/mirage/persistent_kernel/runtime_header.h:204]() |
| `nvshmem_tile_allreduce` | Device-side implementation of allreduce using NVSHMEM | [include/mirage/persistent_kernel/tasks/hopper/allreduce.cuh:29]() |

Sources: [include/mirage/persistent_kernel/runtime_header.h](), [include/mirage/persistent_kernel/persistent_kernel.cuh](), [src/kernel/task_register.cc]()

---

# Page: Transpilation System

# Transpilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/transpiler/runtime/runtime.h](include/mirage/transpiler/runtime/runtime.h)
- [include/mirage/transpiler/runtime/threadblock/hopper_matmul.h](include/mirage/transpiler/runtime/threadblock/hopper_matmul.h)
- [include/mirage/transpiler/runtime/threadblock/input.h](include/mirage/transpiler/runtime/threadblock/input.h)
- [include/mirage/transpiler/runtime/threadblock/utils.h](include/mirage/transpiler/runtime/threadblock/utils.h)
- [include/mirage/transpiler/structs.h](include/mirage/transpiler/structs.h)
- [include/mirage/transpiler/transpiler.h](include/mirage/transpiler/transpiler.h)
- [include/mirage/transpiler/utils.h](include/mirage/transpiler/utils.h)
- [src/transpiler/plan_stensor_memory.cc](src/transpiler/plan_stensor_memory.cc)
- [src/transpiler/plan_tb_swizzle_hopper.cc](src/transpiler/plan_tb_swizzle_hopper.cc)
- [src/transpiler/resolve_tensor_layout.cc](src/transpiler/resolve_tensor_layout.cc)
- [src/transpiler/transpile.cc](src/transpiler/transpile.cc)
- [src/transpiler/transpiler_kn.cc](src/transpiler/transpiler_kn.cc)
- [src/transpiler/transpiler_tb.cc](src/transpiler/transpiler_tb.cc)
- [src/transpiler/transpiler_tb_hopper.cc](src/transpiler/transpiler_tb_hopper.cc)

</details>



The Transpilation System converts high-level computational graphs into optimized, architecture-specific CUDA code. It takes `kernel::Graph` objects containing both kernel-level (`KNGraph`) and threadblock-level (`TBGraph`) operators and produces executable CUDA source code with associated metadata for compilation and execution.

The transpiler is the bridge between Mirage's graph representation and runnable GPU kernels. It operates through multiple phases: metadata resolution, operator fusion analysis, memory layout optimization, and architecture-specific code generation targeting Ampere (A100), Hopper (H100), and Blackwell (B200) GPUs.

**Related Systems:**
- Input: [Graph API System](#2) defines the `kernel::Graph` and `threadblock::Graph` structures
- Output: [Persistent Kernel System](#3) executes the transpiled code
- Configuration: [Superoptimization](#2.4) produces optimized graphs for transpilation

**Sources:** [include/mirage/transpiler/transpiler.h:34-139](), [src/transpiler/transpiler_kn.cc:24-117]()

## Architecture Overview

The transpiler operates through a multi-phase pipeline that progressively transforms abstract graph representations into executable CUDA code:

```mermaid
graph TB
    Input["KNGraph / TBGraph<br/>Computational Graphs"]
    Config["TranspilerConfig<br/>target_cc, profiling, pipeline_stages"]
    
    subgraph "Transpiler Pipeline"
        Init["Initialization<br/>Transpiler::Transpiler()"]
        ResolveDistributed["Distributed Config<br/>resolve_distributed_config()"]
        ResolveDTensor["DTensor Metadata<br/>resolve_dtensor_meta()"]
        ResolveFusion["Fusion Analysis<br/>resolve_tb_fusion()"]
        ResolveLayout["Tensor Layout<br/>resolve_tensor_layout()"]
        PlanDMem["Device Memory Planning<br/>plan_dtensor_memory()"]
        
        subgraph "Per-Custom-Op Processing"
            Schedule["TB Scheduling<br/>get_threadblock_schedule()"]
            Swizzle["Swizzle Planning<br/>get_threadblock_swizzle_plan_*()"]
            PlanSMem["Shared Memory Planning<br/>get_threadblock_memory_plan()"]
            CodeGen["Code Generation<br/>transpile_kn_custom_op_*()"]
        end
        
        FinalCode["Final Code Assembly<br/>transpile_ugraph()"]
    end
    
    Output["TranspileResult<br/>CUDA code + metadata"]
    
    Input --> Init
    Config --> Init
    Init --> ResolveDistributed
    ResolveDistributed --> ResolveDTensor
    ResolveDTensor --> ResolveFusion
    ResolveFusion --> ResolveLayout
    ResolveLayout --> PlanDMem
    PlanDMem --> Schedule
    Schedule --> Swizzle
    Swizzle --> PlanSMem
    PlanSMem --> CodeGen
    CodeGen --> FinalCode
    FinalCode --> Output
```

For a deep dive into the internal stages and data flow, see [Transpiler Architecture](#4.1).

**Sources:** [include/mirage/transpiler/transpiler.h:34-136](), [src/transpiler/transpiler_kn.cc:85-117](), [src/transpiler/transpiler_kn.cc:91-117]()

## Main Entry Point

The transpilation process begins with the `Transpiler` constructor and `generate_code()` method:

**Diagram: Transpiler Class Interface**
```mermaid
classDiagram
    class Transpiler {
        -shared_ptr~kn_Graph~ g
        -TranspilerConfig config
        -vector~vector~size_t~~ input_strides
        -vector~kn_DTensor~ all_dtensors
        -unordered_map~dguid_t_DTensorMeta~ dtensor_metas
        -unordered_map~sguid_t_STensorMeta~ stensor_metas
        -size_t d_buf_size
        -int num_gpus
        -bool use_nvshmem
        +Transpiler(kn_Graph, TranspilerConfig, input_strides)
        +generate_code() TranspileResult
        -resolve_distributed_config()
        -resolve_dtensor_meta()
        -resolve_tb_fusion()
        -resolve_tensor_layout()
        -plan_dtensor_memory()
        -transpile_ugraph() TranspileResult
        -transpile_kn_custom_op() CustomOPTranspileResult
        -transpile_kn_custom_op_hopper() CustomOPTranspileResult
        -transpile_kn_custom_op_blackwell() CustomOPTranspileResult
        -get_dtensor_ptr() pair~string_string~
        -get_threadblock_schedule() TBSched
        -get_threadblock_swizzle_plan_hopper()
        -get_threadblock_swizzle_plan_blackwell()
        -get_threadblock_memory_plan() TBMemoryPlan
    }
    
    class TranspilerConfig {
        +int target_cc
        +bool profiling
        +int num_consumer_wgs
        +int num_producer_wgs
        +int pipeline_stages
        +bool enable_online_softmax
    }
    
    class TranspileResult {
        +TranspileErrorType error_type
        +string code
        +size_t buf_size
        +size_t max_smem_size
        +size_t profiler_buf_size
        +vector~OutputTensorDirective~ output_directives
    }
    
    Transpiler --> TranspilerConfig
    Transpiler --> TranspileResult
```

The `generate_code()` method orchestrates the entire pipeline by calling internal resolution and planning methods before generating the final `uGraph` code.

**Sources:** [include/mirage/transpiler/transpiler.h:123-136](), [include/mirage/transpiler/structs.h:31-45](), [include/mirage/transpiler/structs.h:63-81]()

## Core Data Structures

### Tensor Metadata

The transpiler maintains metadata for device tensors (`DTensorMeta`) and shared memory tensors (`STensorMeta`):

| Structure | Key Fields | Purpose |
|-----------|------------|---------|
| `DTensorMeta` | `strides[MAX_TENSOR_DIMS]`, `innermost_dim`, `addr`, `num_phy_elems` | Device memory layout and allocation |
| `STensorMeta` | `strides[MAX_TENSOR_DIMS]`, `innermost_dim`, `swizzled_dim`, `xor_swizzle_b/m/s` | Shared memory layout and swizzling |

**Sources:** [include/mirage/transpiler/structs.h:173-203](), [include/mirage/transpiler/structs.h:207-236]()

## Transpilation Phases

### Phase 1: Metadata Resolution

The transpiler resolves metadata for all tensors, determining their physical layout and strides. This involves determining the `innermost_dim` (the dimension with stride 1) and calculating physical element counts considering alignment requirements.

The `resolve_tensor_layout()` method uses a **Z3 optimizer** to find an optimal layout that minimizes costs associated with bank conflicts and inefficient memory copies. For details on how Z3 is used to resolve these constraints, see [Memory Layout Optimization](#4.3).

**Sources:** [src/transpiler/resolve_tensor_layout.cc:121-197](), [src/transpiler/resolve_tensor_layout.cc:78-115]()

### Phase 2: Fusion Analysis

The `resolve_tb_fusion()` method analyzes which threadblock operators can be fused together to reduce shared memory traffic. Fusion chains group consecutive operations that can share accumulator storage or be computed in a single memory transaction.

**Sources:** [include/mirage/transpiler/transpiler.h:67-75]()

### Phase 3: Memory Planning

Device memory is planned via `plan_dtensor_memory()`, while shared memory is allocated using online memory allocation algorithms. The `get_threadblock_memory_plan()` method evaluates multiple heuristics (such as `FirstFitMemoryPlanner`) to minimize peak memory usage. For details on these algorithms, see [Memory Layout Optimization](#4.3).

**Sources:** [include/mirage/transpiler/transpiler.h:78-79](), [src/transpiler/plan_stensor_memory.cc:184-196]()

### Phase 4: Swizzling Optimization

For Hopper and Blackwell architectures, the transpiler applies XOR-based swizzling to avoid shared memory bank conflicts. The swizzling parameters follow the CuTe `Swizzle<B, M, S>` pattern, where parameters like `xor_swizzle_b` determine the swizzle width based on the dimension size.

**Sources:** [src/transpiler/transpiler_tb.cc:83-96](), [include/mirage/transpiler/transpiler.h:92-102]()

### Phase 5: Code Generation

The final phase generates CUDA code for each operator type. Specialized handling is provided for `KN_CUSTOMIZED_OP`, which invokes the threadblock-level transpiler to generate fine-grained kernels. The `CodeKeeper` class is used to emit formatted CUDA code with smart indentation. For details on the generation of `__global__` functions and launch logic, see [CUDA Code Generation](#4.2).

**Sources:** [src/transpiler/transpiler_kn.cc:151-190](), [include/mirage/transpiler/utils.h:120-186]()

## Alternative Backends

Beyond the standard CUDA generator, Mirage supports graph rewriting for specialized operations like online softmax before final code generation.

For details on architecture-specific generators and alternative backends, see [CUDA Code Generation](#4.2) and [Triton and NKI Transpilers](#4.4).

**Sources:** [src/transpiler/transpile.cc:101-182]() (Context for graph rewriting prior to backend-specific generation).

---

# Page: Transpiler Architecture

# Transpiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/transpiler/runtime/kernel/element_unary.h](include/mirage/transpiler/runtime/kernel/element_unary.h)
- [include/mirage/transpiler/runtime/runtime.h](include/mirage/transpiler/runtime/runtime.h)
- [include/mirage/transpiler/runtime/threadblock/element_unary.h](include/mirage/transpiler/runtime/threadblock/element_unary.h)
- [include/mirage/transpiler/runtime/threadblock/epilogues.h](include/mirage/transpiler/runtime/threadblock/epilogues.h)
- [include/mirage/transpiler/runtime/threadblock/hopper_matmul.h](include/mirage/transpiler/runtime/threadblock/hopper_matmul.h)
- [include/mirage/transpiler/runtime/threadblock/input.h](include/mirage/transpiler/runtime/threadblock/input.h)
- [include/mirage/transpiler/runtime/threadblock/matmul.h](include/mirage/transpiler/runtime/threadblock/matmul.h)
- [include/mirage/transpiler/runtime/threadblock/utils.h](include/mirage/transpiler/runtime/threadblock/utils.h)
- [include/mirage/transpiler/structs.h](include/mirage/transpiler/structs.h)
- [include/mirage/transpiler/transpiler.h](include/mirage/transpiler/transpiler.h)
- [include/mirage/transpiler/utils.h](include/mirage/transpiler/utils.h)
- [src/transpiler/plan_stensor_memory.cc](src/transpiler/plan_stensor_memory.cc)
- [src/transpiler/plan_tb_swizzle_hopper.cc](src/transpiler/plan_tb_swizzle_hopper.cc)
- [src/transpiler/resolve_tensor_layout.cc](src/transpiler/resolve_tensor_layout.cc)
- [src/transpiler/sched_tb_graph.cc](src/transpiler/sched_tb_graph.cc)
- [src/transpiler/transpile.cc](src/transpiler/transpile.cc)
- [src/transpiler/transpiler_kn.cc](src/transpiler/transpiler_kn.cc)
- [src/transpiler/transpiler_tb.cc](src/transpiler/transpiler_tb.cc)
- [src/transpiler/transpiler_tb_hopper.cc](src/transpiler/transpiler_tb_hopper.cc)
- [tests/python/test_tensor_program.py](tests/python/test_tensor_program.py)

</details>



The Transpiler is Mirage's code generation system that converts kernel graphs into optimized, architecture-specific CUDA code. This page documents the transpiler pipeline's high-level architecture, the stages of transpilation, and the orchestration of metadata resolution, memory planning, scheduling, and code generation. For details on the actual CUDA code generation strategies, see [CUDA Code Generation](4.2). For memory layout optimization techniques, see [Memory Layout Optimization](4.3).

## Overview

The transpiler transforms Mirage's two-tier graph abstraction (kernel-level and threadblock-level) into executable CUDA code through a multi-stage pipeline. The central class is `Transpiler`, which orchestrates metadata resolution, operator fusion analysis, memory planning, and code generation for multiple GPU architectures.

**Sources:** [include/mirage/transpiler/transpiler.h:34-136](), [src/transpiler/transpiler_kn.cc:332-881]()

## Transpiler Pipeline

The transpilation process follows a sequential pipeline implemented in `Transpiler::generate_code()`:

```mermaid
graph TB
    Input["KNGraph (mirage::kernel::Graph)"]
    Config["TranspilerConfig (target_cc, profiling, etc.)"]
    
    Stage1["resolve_distributed_config()<br/>Determine multi-GPU settings"]
    Stage2["resolve_dtensor_meta()<br/>Compute DTensor metadata"]
    Stage3["resolve_tb_fusion()<br/>Analyze operator fusion"]
    Stage4["resolve_tensor_layout()<br/>Compute layouts & strides"]
    Stage5["plan_dtensor_memory()<br/>Allocate device memory"]
    Stage6["transpile_ugraph()<br/>Generate CUDA code"]
    
    Output["TranspileResult (code, buf_size, directives)"]
    
    Input --> Stage1
    Config --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5
    Stage5 --> Stage6
    Stage6 --> Output
```

**Pipeline Stages:**

| Stage | Method | Purpose | Output |
|-------|--------|---------|--------|
| 1 | `resolve_distributed_config()` | Determine if multi-GPU execution is needed | `num_gpus`, `use_nvshmem` |
| 2 | `resolve_dtensor_meta()` | Identify all DTensors, compute physical sizes | `all_dtensors`, `dtensor_metas` |
| 3 | `resolve_tb_fusion()` | Analyze which threadblock operators can be fused | `fusion_chain`, `is_fused_with_*` |
| 4 | `resolve_tensor_layout()` | Compute strides, padding, innermost dimensions via Z3 solver | Updated `dtensor_metas`, `stensor_metas` |
| 5 | `plan_dtensor_memory()` | Allocate device memory addresses | `d_buf_size`, DTensor addresses |
| 6 | `transpile_ugraph()` | Generate final CUDA code | `TranspileResult` |

**Sources:** [include/mirage/transpiler/transpiler.h:128-136](), [src/transpiler/resolve_tensor_layout.cc:121-140]()

## Core Data Structures

### Transpiler Class

The `Transpiler` class maintains all state during transpilation:

```mermaid
classDiagram
    class Transpiler {
        -shared_ptr~KNGraph~ g
        -TranspilerConfig config
        -vector~DTensor~ all_dtensors
        -unordered_map dtensor_metas
        -unordered_map stensor_metas
        -unordered_map fusion_chain
        -size_t d_buf_size
        +Transpiler(Graph, TranspilerConfig, input_strides)
        +generate_code() TranspileResult
        -resolve_distributed_config()
        -resolve_dtensor_meta()
        -resolve_tb_fusion()
        -resolve_tensor_layout()
        -plan_dtensor_memory()
        -transpile_ugraph() TranspileResult
        -transpile_kn_custom_op() CustomOPTranspileResult
        -get_threadblock_schedule() TBSched
        -get_threadblock_memory_plan() TBMemoryPlan
    }
    
    class TranspilerConfig {
        +int target_cc
        +bool profiling
        +int num_consumer_wgs
        +int num_producer_wgs
        +int pipeline_stages
    }
    
    class DTensorMeta {
        +bool is_input
        +bool is_output
        +size_t strides[]
        +int innermost_dim
        +size_t addr
        +size_t num_phy_elems
    }
    
    class STensorMeta {
        +int innermost_dim
        +int swizzled_dim
        +size_t strides[]
        +size_t num_phy_elems
        +bool is_xor_swizzled
        +int xor_swizzle_b
        +int xor_swizzle_m
        +int xor_swizzle_s
    }
    
    Transpiler --> TranspilerConfig
    Transpiler --> DTensorMeta
    Transpiler --> STensorMeta
```

**Sources:** [include/mirage/transpiler/transpiler.h:34-136](), [include/mirage/transpiler/structs.h:30-248]()

### Key Metadata Structures

**DTensorMeta** (Device Memory Tensor Metadata):
- Tracks whether tensor is input/output [include/mirage/transpiler/structs.h:174-178]().
- Stores strides after padding and layout optimization [include/mirage/transpiler/structs.h:184]().
- Contains physical address in device buffer [include/mirage/transpiler/structs.h:196]().
- Records innermost dimension for coalesced access [include/mirage/transpiler/structs.h:187]().

**STensorMeta** (Shared Memory Tensor Metadata):
- Stores strides within shared memory [include/mirage/transpiler/structs.h:215]().
- Tracks swizzling configuration (XOR or SHIFT) [include/mirage/transpiler/structs.h:211-214]().
- Contains swizzle parameters (b, m, s for XOR) [include/mirage/transpiler/structs.h:219-221]().
- Identifies which dimension is swizzled [include/mirage/transpiler/structs.h:211]().

**Sources:** [include/mirage/transpiler/structs.h:171-248]()

## Two-Level Transpilation

The transpiler handles two levels of graph abstraction:

### Kernel-Level Transpilation

The `transpile_ugraph()` method processes kernel-level operators:

```mermaid
graph TB
    Start["transpile_ugraph()"]
    Header["Generate header<br/>(defines, includes)"]
    
    LoopStart["for each KNOperator"]
    
    CheckType{"Operator Type?"}
    
    Matmul["KN_MATMUL_OP<br/>Generate cuBLAS call"]
    Unary["KN_EXP/SILU/etc<br/>Generate element kernel"]
    Binary["KN_ADD/MUL/etc<br/>Generate binary kernel"]
    Reduction["KN_REDUCTION_*<br/>Generate reduction kernel"]
    Custom["KN_CUSTOMIZED_OP<br/>Call TB transpiler"]
    
    TBHopper["transpile_kn_custom_op_hopper()"]
    TBBlackwell["transpile_kn_custom_op_blackwell()"]
    TBGeneric["transpile_kn_custom_op()"]
    
    Combine["Combine code sections<br/>(header + custom_kernels + init + exec)"]
    Return["Return TranspileResult"]
    
    Start --> Header
    Header --> LoopStart
    LoopStart --> CheckType
    
    CheckType -->|MATMUL| Matmul
    CheckType -->|UNARY| Unary
    CheckType -->|BINARY| Binary
    CheckType -->|REDUCTION| Reduction
    CheckType -->|CUSTOMIZED| Custom
    
    Custom -->|H100| TBHopper
    Custom -->|B200| TBBlackwell
    Custom -->|Other| TBGeneric
    
    Matmul --> LoopStart
    Unary --> LoopStart
    Binary --> LoopStart
    Reduction --> LoopStart
    TBHopper --> LoopStart
    TBBlackwell --> LoopStart
    TBGeneric --> LoopStart
    
    LoopStart -->|Done| Combine
    Combine --> Return
```

**Kernel-Level Operator Handling:**
- **INPUT/OUTPUT**: No code generation (metadata only).
- **MATMUL**: Generates cuBLAS `gemm` call with strided batch support.
- **Element Unary** (EXP, SILU, etc.): Generates `kn::ElementUnaryKernel` instantiation [src/transpiler/transpiler_kn.cc:127-149]().
- **Element Binary** (ADD, MUL, etc.): Generates `kn::ElementBinaryKernel` instantiation.
- **Reduction**: Generates `kn::ReductionKernel` instantiation.
- **CUSTOMIZED**: Delegates to threadblock transpiler.

**Sources:** [src/transpiler/transpiler_kn.cc:332-881]()

### Threadblock-Level Transpilation

Custom operators containing threadblock graphs require specialized transpilation:

```mermaid
graph TB
    Start["transpile_kn_custom_op_hopper()"]
    
    GetSched["get_threadblock_schedule()<br/>Schedule ops into pre_loop/loop/post_loop"]
    GetSwizzle["get_threadblock_swizzle_plan_hopper()<br/>Determine XOR swizzling params"]
    GetMem["get_threadblock_memory_plan()<br/>Allocate shared memory addresses"]
    
    GenPrologue["Generate prologue:<br/>- Declare STensor pointers<br/>- Define TMA copy atoms<br/>- Set up pipeline barriers"]
    
    GenPreLoop["Generate pre-loop ops:<br/>- Non-pipelined inputs<br/>- Accumulator clearing"]
    
    GenLoop["Generate for-loop:<br/>- Pipelined input loads<br/>- Matmul operations<br/>- Accumulator updates"]
    
    GenPostLoop["Generate post-loop ops:<br/>- Final reductions<br/>- Output stores"]
    
    GenKernel["Wrap in __global__ kernel:<br/>- Template parameters for TMA<br/>- Grid/block dimensions<br/>- Shared memory size"]
    
    Return["Return CustomOPTranspileResult"]
    
    Start --> GetSched
    GetSched --> GetSwizzle
    GetSwizzle --> GetMem
    GetMem --> GenPrologue
    GenPrologue --> GenPreLoop
    GenPreLoop --> GenLoop
    GenLoop --> GenPostLoop
    GenPostLoop --> GenPostLoop
    GenPostLoop --> GenKernel
    GenKernel --> Return
```

**Sources:** [src/transpiler/transpiler_tb_hopper.cc:299-881]()

## Scheduling and Memory Planning

### Threadblock Scheduling

The `get_threadblock_schedule()` method partitions threadblock operators into three groups:

```mermaid
graph LR
    subgraph "TBSched Structure"
        PreLoop["pre_loop_nodes<br/>Non-forloop inputs"]
        Loop["loop_nodes<br/>Forloop-dimension ops"]
        PostLoop["post_loop_nodes<br/>Final reduction/output"]
    end
    
    PreLoop --> Loop
    Loop -->|forloop_range iterations| Loop
    Loop --> PostLoop
```

**Scheduling Rules:**
- **pre_loop_nodes**: TB_INPUT_OP with `forloop_dim == -1`.
- **loop_nodes**: Operators with `forloop_dim >= 0` or accumulator ops.
- **post_loop_nodes**: Final reductions, outputs, and ops consuming accumulators.

**Sources:** [src/transpiler/transpiler_tb_hopper.cc:336-338](), [include/mirage/transpiler/transpiler.h:90]()

### Shared Memory Planning

The `get_threadblock_memory_plan()` method allocates shared memory using multiple allocation strategies implemented in the `memory_planner` namespace [src/transpiler/plan_stensor_memory.cc:15-18]():

```mermaid
graph TB
    TensorDecls["Generate TensorDecl for all STensors:<br/>- Compute physical sizes<br/>- Determine lifecycles (alloc_time, free_time)"]
    
    RunPlanners["Run multiple memory planners in parallel"]
    
    FirstFit["FirstFitMemoryPlanner<br/>Allocate in first available space"]
    BestFit["BestFitMemoryPlanner<br/>Allocate in smallest sufficient space"]
    WorseFit["WorseFitMemoryPlanner<br/>Allocate in largest available space"]
    
    SelectBest["Select planner with<br/>smallest peak memory usage"]
    
    AddAlignment["Add 128-byte alignment<br/>+ Reserve first 16 bytes for matmul"]
    
    Result["TBMemoryPlan:<br/>- addrs map<br/>- smem_size<br/>- buffer offsets"]
    
    TensorDecls --> RunPlanners
    RunPlanners --> FirstFit
    RunPlanners --> BestFit
    RunPlanners --> WorseFit
    
    FirstFit --> SelectBest
    BestFit --> SelectBest
    WorseFit --> SelectBest
    
    SelectBest --> AddAlignment
    AddAlignment --> Result
```

**Memory Planning Features:**
- **Lifecycle analysis**: Tensors allocated at first use (`alloc_time`), freed after last use (`free_time`) [src/transpiler/plan_stensor_memory.cc:32-34]().
- **Online allocation**: `FirstFitMemoryPlanner`, `BestFitMemoryPlanner`, and `WorseFitMemoryPlanner` strategies compete [src/transpiler/plan_stensor_memory.cc:184-210]().
- **Alignment**: 128-byte alignment for all STensors enforced by `ALIGNMENT` constant [src/transpiler/plan_stensor_memory.cc:18]().
- **Coalescing**: Adjacent free ranges are merged in `free_and_coalesce` [src/transpiler/plan_stensor_memory.cc:82-97]().

**Sources:** [src/transpiler/plan_stensor_memory.cc:15-549]()

## Architecture-Specific Code Generation

The transpiler generates different code paths for different GPU architectures:

| Architecture | Compute Capability | Key Features | Transpiler Method |
|--------------|-------------------|--------------|-------------------|
| Ampere (A100) | 80 | Standard `__syncthreads`, `cp.async` | `transpile_kn_custom_op()` |
| Hopper (H100) | 90 | TMA, WGMMA, named barriers, warpgroups | `transpile_kn_custom_op_hopper()` |
| Blackwell (B200) | 100 | 2SM multicast, UMMA, cluster layout | `transpile_kn_custom_op_blackwell()` |

### TMA Descriptor Generation (Hopper+)

For Hopper and Blackwell, the transpiler generates TMA (Tensor Memory Accelerator) descriptors via `generate_tma_code_hopper` [src/transpiler/transpiler_kn.cc:151-154]():

```mermaid
graph TB
    TMAInput["Pipelined TB_INPUT_OP"]
    
    ExtractInfo["Extract layout information:<br/>- Source gmem layout<br/>- Destination smem layout<br/>- Partition logic (imap)<br/>- Forloop dimension"]
    
    GenLayout["Generate partitioned layout:<br/>generate_partitioned_and_expanded_layout()"]
    
    CreateParams["Create TMAParams:<br/>- guid, sguid<br/>- srcLayout, dstLayout<br/>- m_input flag<br/>- multicast_direction<br/>- tiled_mma"]
    
    GenCode["Generate TMA initialization code:<br/>- SmemLayoutAtom (ss_smem_selector)<br/>- DstPipeLayout (tile_to_shape)<br/>- g_tensor (make_gmem_ptr)<br/>- tma_X (make_tma_copy)"]
    
    TMAInput --> ExtractInfo
    ExtractInfo --> GenLayout
    GenLayout --> CreateParams
    CreateParams --> GenCode
```

**TMA Configuration:**
- **Major mode**: `GMMA::Major::K` for inputs, `GMMA::Major::MN` for outputs [src/transpiler/transpiler_kn.cc:158-164]().
- **Swizzling**: Automatic layout atom selection based on tile size using `ss_smem_selector` [src/transpiler/transpiler_kn.cc:173-182]().
- **Pipeline stages**: Configurable buffering depth via `pipeline_stages` [include/mirage/transpiler/structs.h:41]().

**Sources:** [src/transpiler/transpiler_kn.cc:151-330](), [src/transpiler/transpiler_tb_hopper.cc:471-549]()

## Code Generation Utilities

### CodeKeeper

The `CodeKeeper` class manages code generation with automatic indentation [include/mirage/transpiler/utils.h:118]():

```mermaid
classDiagram
    class CodeKeeper {
        -int cur_indent_level
        -vector~string~ lines
        +e(fmt_str, args...) void
        +e_front(fmt_str, args...) void
        +inc_indent() void
        +dec_indent() void
        +to_string() string
    }
```

**Features:**
- **Smart indenting**: Automatically increases/decreases indent levels [include/mirage/transpiler/utils.h:129-130]().
- **Template formatting**: Uses `fmt()` function for string interpolation [include/mirage/transpiler/utils.h:121]().
- **Front insertion**: `e_front()` prepends lines (used for template declarations) [include/mirage/transpiler/utils.h:125]().

**Sources:** [include/mirage/transpiler/utils.h:118-186]()

### Layout Generation Helpers

Several helper functions convert between Mirage layouts and CuTe layouts:

```cpp
// Generate CuTe Layout<Shape<...>, Stride<...>> string
string get_cute_layout(vector<int> dims, vector<size_t> strides) [src/transpiler/transpiler_kn.cc:39-46]()

// Move innermost dimension to last position for element-wise ops
string mov_last_and_get_layout(Tensor, Meta, innermost_dim) [src/transpiler/transpiler_kn.cc:76-83]()
```

**Dimension Reversal**: CuTe uses reverse dimension ordering (first dimension is "innermost"), so layouts are reversed before formatting [src/transpiler/transpiler_kn.cc:33-42]().

**Sources:** [src/transpiler/transpiler_kn.cc:31-83](), [include/mirage/transpiler/utils.h:292-414]()

## Output and Interface

### TranspileResult Structure

The transpiler returns a `TranspileResult` containing the final code and memory requirements [include/mirage/transpiler/structs.h:63-81]():

```cpp
struct TranspileResult {
  TranspileErrorType error_type;        // Success or error code
  std::string code;                     // Generated CUDA source code
  size_t buf_size;                      // Device buffer size (bytes)
  size_t max_smem_size;                 // Peak shared memory usage (bytes)
  size_t profiler_buf_size;             // Profiling buffer size
  std::vector<OutputTensorDirective> output_directives;  // Output tensor specs
};
```

**Output Directives**: Tell Python interface how to allocate output tensors:
- `alloc_size`: Physical elements to allocate [include/mirage/transpiler/structs.h:53]().
- `shape`: Logical tensor dimensions [include/mirage/transpiler/structs.h:56]().
- `strides`: Layout for accessing tensor [include/mirage/transpiler/structs.h:59]().

**Sources:** [include/mirage/transpiler/structs.h:63-81]()

### Generated Code Structure

The final generated CUDA code is exposed via the `execute_mugraph` entrypoint [include/mirage/transpiler/runtime/runtime.h:31-43]():

```cpp
// Main execution function generated by transpiler
extern "C" void execute_mugraph(
    std::vector<void const *> input_tensors,
    std::vector<void *> output_tensors,
    void *buf,
    cudaStream_t stream,
    void *profiler_buffer
) {
  static bool inited = false;
  if (!inited) {
    _init(); // Initialization logic
    inited = true;
  }
  _execute_mugraph(input_tensors, output_tensors, buf, stream, profiler_buffer);
}
```

**Sources:** [include/mirage/transpiler/runtime/runtime.h:1-61](), [src/transpiler/transpiler_kn.cc:332-881]()

## Configuration and Tuning

### TranspilerConfig Parameters

```cpp
struct TranspilerConfig {
  int target_cc;                  // Target compute capability (80, 90, 100)
  bool profiling;                 // Enable profiling instrumentation
  int num_consumer_wgs;           // Consumer warpgroups (Hopper+)
  int num_producer_wgs;           // Producer warpgroups (Hopper+)
  int pipeline_stages;            // TMA pipeline depth (Hopper+)
  bool enable_online_softmax;     // Enable online softmax optimization
};
```

**Architecture-Specific Settings:**
- **Ampere (80)**: Only `target_cc` used.
- **Hopper (90)**: All parameters used, typically `num_consumer_wgs=3`, `num_producer_wgs=1`, `pipeline_stages=2-4` [include/mirage/transpiler/structs.h:39-41]().
- **Blackwell (100)**: Adds cluster-aware scheduling support.

**Sources:** [include/mirage/transpiler/structs.h:30-45]()

---

# Page: CUDA Code Generation

# CUDA Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/search/abstract_expr/abstract_expr.h](include/mirage/search/abstract_expr/abstract_expr.h)
- [include/mirage/transpiler/runtime/kernel/element_unary.h](include/mirage/transpiler/runtime/kernel/element_unary.h)
- [include/mirage/transpiler/runtime/kernel/matmul.h](include/mirage/transpiler/runtime/kernel/matmul.h)
- [include/mirage/transpiler/runtime/runtime.h](include/mirage/transpiler/runtime/runtime.h)
- [include/mirage/transpiler/runtime/threadblock/element_unary.h](include/mirage/transpiler/runtime/threadblock/element_unary.h)
- [include/mirage/transpiler/runtime/threadblock/epilogues.h](include/mirage/transpiler/runtime/threadblock/epilogues.h)
- [include/mirage/transpiler/runtime/threadblock/hopper_matmul.h](include/mirage/transpiler/runtime/threadblock/hopper_matmul.h)
- [include/mirage/transpiler/runtime/threadblock/input.h](include/mirage/transpiler/runtime/threadblock/input.h)
- [include/mirage/transpiler/runtime/threadblock/matmul.h](include/mirage/transpiler/runtime/threadblock/matmul.h)
- [include/mirage/transpiler/runtime/threadblock/utils.h](include/mirage/transpiler/runtime/threadblock/utils.h)
- [include/mirage/transpiler/structs.h](include/mirage/transpiler/structs.h)
- [include/mirage/transpiler/transpiler.h](include/mirage/transpiler/transpiler.h)
- [include/mirage/transpiler/utils.h](include/mirage/transpiler/utils.h)
- [include/mirage/utils/fingerprint_functions.h](include/mirage/utils/fingerprint_functions.h)
- [src/kernel/cuda/customized_kernel.cu](src/kernel/cuda/customized_kernel.cu)
- [src/kernel/cuda/element_unary_kernel.cu](src/kernel/cuda/element_unary_kernel.cu)
- [src/search/abstract_expr/abstract_expr.cc](src/search/abstract_expr/abstract_expr.cc)
- [src/transpiler/plan_stensor_memory.cc](src/transpiler/plan_stensor_memory.cc)
- [src/transpiler/plan_tb_swizzle_hopper.cc](src/transpiler/plan_tb_swizzle_hopper.cc)
- [src/transpiler/resolve_tensor_layout.cc](src/transpiler/resolve_tensor_layout.cc)
- [src/transpiler/sched_tb_graph.cc](src/transpiler/sched_tb_graph.cc)
- [src/transpiler/transpile.cc](src/transpiler/transpile.cc)
- [src/transpiler/transpiler_kn.cc](src/transpiler/transpiler_kn.cc)
- [src/transpiler/transpiler_tb.cc](src/transpiler/transpiler_tb.cc)
- [src/transpiler/transpiler_tb_hopper.cc](src/transpiler/transpiler_tb_hopper.cc)
- [tests/python/test_tensor_program.py](tests/python/test_tensor_program.py)

</details>



This page documents the CUDA code generation subsystem of Mirage's transpiler. It explains how the transpiler converts kernel graphs (`KNGraph`) and threadblock graphs (`TBGraph`) into optimized, architecture-specific CUDA code that can be compiled with `nvcc` and executed on NVIDIA GPUs.

For information about the overall transpilation pipeline including metadata resolution and memory planning, see [Transpiler Architecture](#4.1). For details about memory layout optimization including swizzling strategies, see [Memory Layout Optimization](#4.3).

## Code Generation Pipeline

The code generation process transforms high-level graph representations into executable CUDA code through a multi-stage pipeline:

```mermaid
graph TB
    subgraph "Input Graphs"
        KNGraph["KNGraph<br/>(Kernel-Level)"]
        TBGraph["TBGraph<br/>(ThreadBlock-Level)"]
    end
    
    subgraph "Metadata Resolution"
        DTensorMeta["DTensorMeta<br/>Layout & Memory"]
        STensorMeta["STensorMeta<br/>Swizzle & Layout"]
    end
    
    subgraph "Code Generation"
        KNCodeGen["transpile_ugraph()<br/>Kernel-Level Codegen"]
        TBCodeGen["transpile_kn_custom_op()<br/>ThreadBlock Codegen"]
        TBHopperGen["transpile_kn_custom_op_hopper()<br/>H100-specific"]
        TBBlackwellGen["transpile_kn_custom_op_blackwell()<br/>B200-specific"]
    end
    
    subgraph "Generated Artifacts"
        Header["Header<br/>#includes, defines"]
        CustomKernels["Custom Kernels<br/>__global__ functions"]
        InitFunc["_init()<br/>Setup function"]
        ExecFunc["_execute_mugraph()<br/>Launch function"]
    end
    
    subgraph "Output"
        CUDACode[".cu File"]
        CompiledLib["Compiled .so"]
    end
    
    KNGraph --> DTensorMeta
    TBGraph --> STensorMeta
    DTensorMeta --> KNCodeGen
    STensorMeta --> TBCodeGen
    
    KNCodeGen --> Header
    KNCodeGen --> InitFunc
    KNCodeGen --> ExecFunc
    KNCodeGen -.delegates.-> TBCodeGen
    
    TBCodeGen --> TBHopperGen
    TBCodeGen --> TBBlackwellGen
    TBHopperGen --> CustomKernels
    TBBlackwellGen --> CustomKernels
    
    Header --> CUDACode
    CustomKernels --> CUDACode
    InitFunc --> CUDACode
    ExecFunc --> CUDACode
    
    CUDACode --> CompiledLib
```

**Sources:** [src/transpiler/transpiler_kn.cc:332-881](), [include/mirage/transpiler/transpiler.h:120-135]()

### Key Code Generation Entry Points

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `Transpiler::transpile_ugraph()` | Generates complete CUDA program for kernel graph | `TranspileResult` |
| `Transpiler::transpile_kn_custom_op()` | Generates CUDA kernel for Ampere threadblock graph | `CustomOPTranspileResult` |
| `Transpiler::transpile_kn_custom_op_hopper()` | Generates CUDA kernel for Hopper threadblock graph | `CustomOPTranspileResult` |
| `Transpiler::transpile_kn_custom_op_blackwell()` | Generates CUDA kernel for Blackwell threadblock graph | `CustomOPTranspileResult` |

**Sources:** [src/transpiler/transpiler_kn.cc:332-881](), [include/mirage/transpiler/transpiler.h:109-115]()

## Kernel-Level Code Generation

The kernel-level code generator in `transpile_ugraph()` produces the main execution function that orchestrates all operations in the kernel graph.

### Generated Code Structure

```mermaid
graph TB
    subgraph "Generated CUDA File"
        Header["Header Section<br/>#define NUM_GPUS<br/>#include runtime.h"]
        CustomKernels["Custom Kernel Definitions<br/>__global__ custom_kernel_N"]
        InitFunction["_init() Function<br/>cudaFuncSetAttribute calls"]
        ExecFunction["_execute_mugraph() Function<br/>Kernel launches"]
    end
    
    subgraph "_execute_mugraph() Structure"
        PtrDecl["DTensor Pointer Declarations<br/>dtensor1000000_ptr"]
        KNInput["KN_INPUT_OP<br/>(no-op)"]
        KNMatmul["KN_MATMUL_OP<br/>kn::gemm()"]
        KNCustom["KN_CUSTOMIZED_OP<br/>custom_kernel<<<>>>"]
        KNElemwise["Element-wise Ops<br/>kn::ElementUnaryKernel"]
        KNOutput["KN_OUTPUT_OP<br/>(no-op)"]
    end
    
    Header --> CustomKernels
    CustomKernels --> InitFunction
    InitFunction --> ExecFunction
    
    ExecFunction --> PtrDecl
    PtrDecl --> KNInput
    KNInput --> KNMatmul
    KNMatmul --> KNCustom
    KNCustom --> KNElemwise
    KNElemwise --> KNOutput
```

**Sources:** [src/transpiler/transpiler_kn.cc:332-881]()

### Operator Code Generation Patterns

#### Matrix Multiplication (cuBLAS)

For `KN_MATMUL_OP`, the transpiler generates cuBLAS GEMM calls with batched support:

```cpp
// Generated pattern from transpiler_kn.cc:372-435
kn::gemm<CUBLAS_COMPUTE_16F>(
    dtensor_out_ptr, dtensor_in0_ptr, dtensor_in1_ptr,
    m, n, k,
    stride_A_row, stride_A_col,
    stride_B_row, stride_B_col,
    stride_C_row, stride_C_col,
    batch_size, batch_stride_A, batch_stride_B, batch_stride_C
);
```

The transpiler:
1. Extracts tensor pointers using `get_dtensor_ptr()` [src/transpiler/transpiler_kn.cc:91-117]()
2. Computes matrix dimensions from tensor shapes [src/transpiler/transpiler_kn.cc:392-397]()
3. Calculates batch strides from metadata [src/transpiler/transpiler_kn.cc:406-411]()
4. Generates the `kn::gemm` template instantiation [src/transpiler/transpiler_kn.cc:416-434]()

**Sources:** [src/transpiler/transpiler_kn.cc:372-435]()

#### Element-wise Operations

For unary operations (`KN_EXP_OP`, `KN_SILU_OP`, etc.), the transpiler generates CuTe-based kernels:

```cpp
// Generated pattern from transpiler_kn.cc:437-485
using kernel = kn::ElementUnaryKernel<
    half_t,
    kn::ElementUnaryOpType::EXP,
    Layout<Shape<...>, Stride<...>>,  // Input layout
    Layout<Shape<...>, Stride<...>>   // Output layout
>;
kernel::run(output_ptr, input_ptr);
```

The layout generation uses `mov_last_and_get_layout()` to reorder dimensions for coalesced memory access [src/transpiler/transpiler_kn.cc:66-83](). The runtime implementation of these operations is defined in `kn::perform_element_unary_op` [include/mirage/transpiler/runtime/kernel/element_unary.h:15-38]().

**Sources:** [src/transpiler/transpiler_kn.cc:437-485](), [include/mirage/transpiler/runtime/kernel/element_unary.h:15-38]()

#### Reduction Operations

Reduction operators generate kernels with dimension-specific reordering:

```cpp
// Generated pattern from transpiler_kn.cc:553-616
using kernel = kn::ReductionKernel<
    half_t,
    Layout<Shape<...>, Stride<...>>,  // Input layout
    Layout<Shape<...>, Stride<...>>,  // Output layout
    reduction_dim
>;
kernel::run(output_ptr, input_ptr);
```

**Sources:** [src/transpiler/transpiler_kn.cc:553-616]()

### Custom Operator Integration

When encountering a `KN_CUSTOMIZED_OP`, the transpiler:

1. **Extracts tensor pointers** for all input/output DTensors [src/transpiler/transpiler_kn.cc:628-633]()
2. **Delegates to architecture-specific transpiler** based on `config.target_cc` [src/transpiler/transpiler_kn.cc:643-653]()
3. **Validates grid/block dimensions** against hardware limits [src/transpiler/transpiler_kn.cc:666-686]()
4. **Generates TMA descriptors** for Hopper/Blackwell using `generate_tma_code_hopper` [src/transpiler/transpiler_kn.cc:151-209]()
5. **Emits kernel launch code** with proper configuration [src/transpiler/transpiler_kn.cc:819-841]()

```mermaid
graph LR
    KNCustomOp["KN_CUSTOMIZED_OP<br/>Contains TBGraph"]
    
    TargetCC{"target_cc"}
    
    AmpereTranspile["transpile_kn_custom_op()<br/>A100 codegen"]
    HopperTranspile["transpile_kn_custom_op_hopper()<br/>H100 codegen"]
    BlackwellTranspile["transpile_kn_custom_op_blackwell()<br/>B200 codegen"]
    
    TMAGen["generate_tma_code_hopper()<br/>TMA descriptors"]
    LaunchCode["Kernel Launch Code<br/>custom_kernel<<<grid,block,smem>>>"]
    
    KNCustomOp --> TargetCC
    TargetCC -->|sm_80| AmpereTranspile
    TargetCC -->|sm_90a| HopperTranspile
    TargetCC -->|sm_100| BlackwellTranspile
    
    HopperTranspile --> TMAGen
    BlackwellTranspile --> TMAGen
    TMAGen --> LaunchCode
    AmpereTranspile --> LaunchCode
```

**Sources:** [src/transpiler/transpiler_kn.cc:618-846](), [src/transpiler/transpiler_kn.cc:151-209]()

## ThreadBlock-Level Code Generation

ThreadBlock-level code generation produces highly optimized CUDA kernels for fine-grained operations within a GPU threadblock.

### Hopper Architecture Code Generation

The Hopper codegen (`transpile_kn_custom_op_hopper()`) implements advanced features like TMA and software pipelining.

#### TMA (Tensor Memory Accelerator) Integration

For inputs marked as pipelined, Hopper codegen generates TMA-based asynchronous copy operations. The TMA generation occurs in two phases:

**Phase 1: Host-side TMA Descriptor Creation** [src/transpiler/transpiler_kn.cc:151-209]()

```cpp
// Generated in _execute_mugraph() before kernel launch
using SmemLayoutAtom_GUID = decltype(/* CuTe layout selector */);
using DstPipeLayout_GUID = decltype(tile_to_shape(SmemLayoutAtom_GUID{}, ...));
auto g_tensor_GUID = make_tensor(make_gmem_ptr<half_t>(dtensorN), SrcMNKLayout{});
auto tma_GUID = make_tma_copy(SM90_TMA_LOAD{}, g_tensor_GUID, DstPipeLayout_GUID{});
```

**Phase 2: Device-side TMA Execution** [src/transpiler/transpiler_tb_hopper.cc:469-549]()

The device-side implementation uses `tb::InputTMAAsyncCopy` which coordinates with `HopperAsyncPipeline` for producer-consumer synchronization.

**Sources:** [src/transpiler/transpiler_kn.cc:151-209](), [src/transpiler/transpiler_tb_hopper.cc:469-549]()

#### Warpgroup GEMM Generation

For matmul operations on Hopper, the transpiler generates code using the `Hopper_Matmul` template, which leverages WGMMA (WarpGroup Matrix Multiply-Accumulate) instructions.

```cpp
// Accumulator allocation (pattern from transpiler_tb_hopper.cc:815-820)
auto mma_rC = MatmulGUIDKernel::get_mma_rC(thread_idx);

// Gemm execution
MatmulGUIDKernel::run(mma_rC, stensorA_ptr, stensorB_ptr, 
                      smem_allzero_ptr, thread_idx, read_stage);
```

**Sources:** [src/transpiler/transpiler_tb_hopper.cc:796-1042]()

### Blackwell Architecture Code Generation

Blackwell codegen extends Hopper with additional features like 2SM Multicast.

#### 2SM Multicast

For Blackwell, TMA operations can use 2SM multicast to broadcast data across multiple SMs within a cluster. This is handled in `generate_tma_code_sm100` [src/transpiler/transpiler_kn.cc:211-330]().

```cpp
// Generated TMA with 2SM multicast (pattern from transpiler_kn.cc:299-327)
auto tma_GUID = make_tma_atom_A_sm100(
    SM100_TMA_2SM_LOAD_MULTICAST{},
    g_tensor_GUID,
    ...
);
```

**Sources:** [src/transpiler/transpiler_kn.cc:211-330]()

## Architecture-Specific Optimizations

### CuTe Layout Generation

The transpiler extensively uses NVIDIA's CuTe library for expressing tensor layouts. Layout strings are generated using helper functions that reverse dimension order to match CuTe's innermost-first logical mapping [src/transpiler/transpiler_kn.cc:31-46]().

| Function | Purpose |
|----------|---------|
| `get_cute_layout` | Basic layout generation from dims and strides [src/transpiler/transpiler_kn.cc:39-46]() |
| `mov_last_and_get_layout` | Reorders dimensions to optimize for element-wise coalescing [src/transpiler/transpiler_kn.cc:76-83]() |
| `get_stensor_layout` | Handles XOR-based swizzling for shared memory [src/transpiler/transpiler_tb.cc:80-96]() |

**Sources:** [src/transpiler/transpiler_kn.cc:31-83](), [src/transpiler/transpiler_tb.cc:80-96]()

### Swizzle Pattern Generation

Mirage applies XOR-based swizzling to avoid shared memory bank conflicts. The layout generation logic in `get_stensor_layout` composes a `Swizzle` object with the base layout when `is_xor_swizzled` is true [src/transpiler/transpiler_tb.cc:89-94]().

**Sources:** [src/transpiler/transpiler_tb.cc:83-96]()

## Generated Code Structure and Runtime Integration

### Entry Point Functions

The generated CUDA file contains two main entry points:

**`_init()` Function** - Sets up CUDA function attributes like max dynamic shared memory size [src/transpiler/transpiler_kn.cc:356-360]().

**`_execute_mugraph()` Function** - Executes the kernel graph by extracting pointers via `get_dtensor_ptr` and launching kernels in dependency order [src/transpiler/transpiler_kn.cc:91-117]().

**Sources:** [src/transpiler/transpiler_kn.cc:356-360](), [src/transpiler/transpiler_kn.cc:91-117]()

### CodeKeeper Utility

The transpiler uses the `CodeKeeper` class for managing generated code with automatic indentation and template substitution using `fmt()` [include/mirage/transpiler/utils.h:120-186]().

**Sources:** [include/mirage/transpiler/utils.h:120-186]()

---

# Page: Memory Layout Optimization

# Memory Layout Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/config.h](include/mirage/config.h)
- [include/mirage/persistent_kernel/profiler.h](include/mirage/persistent_kernel/profiler.h)
- [include/mirage/persistent_kernel/tasks/ampere/element_binary.cuh](include/mirage/persistent_kernel/tasks/ampere/element_binary.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh](include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/linear.cuh](include/mirage/persistent_kernel/tasks/ampere/linear.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh](include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh)
- [include/mirage/transpiler/runtime/runtime.h](include/mirage/transpiler/runtime/runtime.h)
- [include/mirage/transpiler/runtime/threadblock/hopper_matmul.h](include/mirage/transpiler/runtime/threadblock/hopper_matmul.h)
- [include/mirage/transpiler/runtime/threadblock/input.h](include/mirage/transpiler/runtime/threadblock/input.h)
- [include/mirage/transpiler/runtime/threadblock/utils.h](include/mirage/transpiler/runtime/threadblock/utils.h)
- [include/mirage/transpiler/structs.h](include/mirage/transpiler/structs.h)
- [include/mirage/transpiler/transpiler.h](include/mirage/transpiler/transpiler.h)
- [include/mirage/transpiler/utils.h](include/mirage/transpiler/utils.h)
- [scripts/format.sh](scripts/format.sh)
- [src/transpiler/plan_stensor_memory.cc](src/transpiler/plan_stensor_memory.cc)
- [src/transpiler/plan_tb_swizzle_hopper.cc](src/transpiler/plan_tb_swizzle_hopper.cc)
- [src/transpiler/transpiler_kn.cc](src/transpiler/transpiler_kn.cc)
- [src/transpiler/transpiler_tb_hopper.cc](src/transpiler/transpiler_tb_hopper.cc)

</details>



This page documents the memory layout optimization system in Mirage's transpiler. The system determines physical memory layouts for all tensors in a computational graph by selecting innermost dimensions, computing strides, and applying shared memory swizzling strategies. Layout decisions directly affect memory bandwidth utilization and bank conflict rates.

For transpiler pipeline context, see page 4.1. For CUDA code generation details, see page 4.2.

## Overview

The `Transpiler::resolve_tensor_layout()` function determines optimal memory layouts by resolving constraints related to hardware alignment and operator requirements. The function operates on two tensor types:

| Tensor Type | Memory Location | Metadata Structure | Key Layout Parameters |
|-------------|----------------|-------------------|----------------------|
| `DTensor` | Global device memory | `DTensorMeta` | `innermost_dim`, `strides[]`, `num_phy_elems`, `addr` |
| `STensor` | Shared memory (per-threadblock) | `STensorMeta` | `innermost_dim`, `swizzled_dim`, `strides[]`, `xor_swizzle_b/m/s` |

The optimization determines:
1. Which dimension has stride 1 (innermost dimension) [include/mirage/transpiler/structs.h:187-187]().
2. Which dimensions require XOR-based swizzling (STensors only) [include/mirage/transpiler/structs.h:214-220]().
3. Physical stride values aligned to 16-byte boundaries to support vectorized instructions like `cp.async` or TMA [include/mirage/transpiler/structs.h:181-184]().
4. Total physical element count including padding [include/mirage/transpiler/structs.h:202-203]().

Layout constraints come from operator memory access patterns and architecture-specific instruction requirements (e.g., `ldmatrix`, `cp.async`, TMA).

**Sources:** [include/mirage/transpiler/structs.h:173-248](), [src/transpiler/transpiler_kn.cc:31-83]()

## Z3 Constraint System Architecture

Mirage maps layout optimization to a boolean satisfiability problem solved via Z3.

Diagram: Z3-based Layout Optimization Pipeline

```mermaid
graph TB
    subgraph "Transpiler::resolve_tensor_layout()"
        InputData["Input Data<br/>g (kernel::Graph*)<br/>all_dtensors<br/>all_stensors"]
        CreateContext["z3::context ctx<br/>z3::optimize opt(ctx)"]
    end
    
    subgraph "Variable Creation Space"
        DInnerVars["d_is_innermost (di_x_y)<br/>map<dguid, vector<z3::expr>>"]
        SInnerVars["s_is_innermost (si_x_y)<br/>map<sguid, vector<z3::expr>>"]
        SSwizzleVars["s_is_swizzled (sw_x_y)<br/>map<sguid, vector<z3::expr>>"]
    end
    
    subgraph "Constraint Engine"
        UniquenessConstr["opt.add(atmost/atleast)<br/>Exactly 1 innermost per tensor"]
        OpConstr["Iterate g->operators<br/>Add KN/TB Op constraints"]
        CostTerms["costs.push_back()<br/>z3::ite(condition, cost, 0)"]
    end
    
    subgraph "Solving and Mapping"
        MinimizeCall["opt.minimize(z3::sum(costs))"]
        CheckResult["opt.check() == z3::sat"]
        ExtractModel["m = opt.get_model()"]
    end
    
    subgraph "Code Entity: DTensorMeta/STensorMeta"
        SetMeta["Set innermost_dim<br/>Set swizzled_dim"]
        CalcStrides["calc_tensor_strides()<br/>Compute aligned strides"]
    end
    
    InputData --> CreateContext
    CreateContext --> DInnerVars
    CreateContext --> SInnerVars
    CreateContext --> SSwizzleVars
    
    DInnerVars --> UniquenessConstr
    SInnerVars --> UniquenessConstr
    SSwizzleVars --> UniquenessConstr
    
    UniquenessConstr --> OpConstr
    OpConstr --> CostTerms
    
    CostTerms --> MinimizeCall
    MinimizeCall --> CheckResult
    CheckResult --> ExtractModel
    
    ExtractModel --> SetMeta
    SetMeta --> CalcStrides
```

The system builds a cost expression based on penalties for non-optimal layouts. For example, if a layout prevents the use of `cp.async` for global-to-shared copies, a penalty is added to the optimization objective.

**Sources:** [include/mirage/transpiler/transpiler.h:65-65](), [include/mirage/transpiler/structs.h:181-184]()

## Shared Memory Planning

The `Transpiler::get_threadblock_memory_plan()` function allocates shared memory addresses for all STensors in a threadblock graph [include/mirage/transpiler/transpiler.h:104-107](). It uses a time-interval modeling where tensors are allocated at `alloc_time` and freed at `free_time` [src/transpiler/plan_stensor_memory.cc:23-34]().

Diagram: Shared Memory Allocation Pipeline

```mermaid
graph TB
    subgraph "Code Entity: TensorDecl"
        Input["Input<br/>tb::Graph tb_graph<br/>TBSched tb_sched"]
        TensorDecls["TensorDecl Structs<br/>sguid, phy_size<br/>alloc_time, free_time"]
    end
    
    subgraph "Code Entity: OnlineAllocMemoryPlannerBase"
        RunPlanners["Execute Planners:<br/>FirstFitMemoryPlanner<br/>BestFitMemoryPlanner<br/>WorseFitMemoryPlanner"]
        FreeRanges["std::set<Range> free_ranges"]
        Events["Process ALLOC/FREE Events"]
    end
    
    subgraph "Memory Operations"
        AllocSplit["alloc_and_split(range)"]
        FreeCoalesce["free_and_coalesce(range)"]
    end
    
    subgraph "Output: AllocResult"
        Addrs["addrs: sguid → byte_offset"]
        PeakUsage["peak_memory_usage"]
    end
    
    Input --> TensorDecls
    TensorDecls --> RunPlanners
    RunPlanners --> Events
    Events --> FreeRanges
    FreeRanges --> AllocSplit
    FreeRanges --> FreeCoalesce
    AllocSplit --> Addrs
    FreeCoalesce --> Addrs
    Addrs --> PeakUsage
```

### Online Allocation Algorithms

The transpiler uses an `OnlineAllocMemoryPlannerBase` to decide addresses instantly after a tensor is created [src/transpiler/plan_stensor_memory.cc:61-69](). Three allocation strategies compete to minimize `peak_memory_usage`:

| Class | `select_range()` Logic | File Location |
|-------|------------------------|---------------|
| `FirstFitMemoryPlanner` | Selects the first available free range that fits the tensor size. | [src/transpiler/plan_stensor_memory.cc:184-195]() |
| `BestFitMemoryPlanner` | Selects the smallest available free range that fits the tensor size. | [src/transpiler/plan_stensor_memory.cc:197-213]() |
| `WorseFitMemoryPlanner` | Selects the largest available free range to maximize remaining contiguous space. | [src/transpiler/plan_stensor_memory.cc:215-230]() |

The `OnlineAllocMemoryPlannerBase` manages `free_ranges` using `free_and_coalesce` to merge adjacent blocks [src/transpiler/plan_stensor_memory.cc:82-97]() and `alloc_and_split` to carve out space for new tensors [src/transpiler/plan_stensor_memory.cc:114-129]().

**Sources:** [src/transpiler/plan_stensor_memory.cc:48-230](), [include/mirage/transpiler/transpiler.h:104-107]()

## Swizzling for Bank Conflict Avoidance

Shared memory on NVIDIA GPUs is divided into banks. To avoid bank conflicts during parallel access, Mirage applies swizzling strategies.

### XOR-based Swizzling

For STensors, Mirage supports XOR-based swizzling, defined by parameters `xor_swizzle_b`, `xor_swizzle_m`, and `xor_swizzle_s` [include/mirage/transpiler/structs.h:218-220](). In the persistent kernel system, templates like `smem_row_tiled` implement these patterns to ensure 128-bit aligned access [include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh:27-81]().

```cpp
// include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh:71-73
uint32_t const c_swz = c_in ^ ((r_in & MASK_B) << M);
uint32_t const idx = (tile << AtomBits) | (r_in << AtomCBits) | c_swz;
```

### Hopper Swizzle Pattern Selection

The `Transpiler::get_threadblock_swizzle_plan_hopper()` function determines swizzle parameters for H100 architectures [include/mirage/transpiler/transpiler.h:97-98](). These plans are then used to generate CuTe `Swizzle` atoms [src/transpiler/transpiler_tb_hopper.cc:124-142]().

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh:57-75](), [src/transpiler/transpiler_tb_hopper.cc:109-144](), [include/mirage/transpiler/transpiler.h:90-102]()

## TMA Descriptor Generation

For Hopper (SM90) and Blackwell (SM100) architectures, Mirage generates Tensor Memory Accelerator (TMA) descriptors. The `TMAParams` struct captures the necessary metadata for hardware-accelerated asynchronous copies [include/mirage/transpiler/structs.h:109-149]().

### Hopper TMA Code Generation

The `generate_tma_code_hopper` function emits the specialized CuTe and CUTLASS types required to initialize TMA descriptors [src/transpiler/transpiler_kn.cc:151-182]().

```cpp
// src/transpiler/transpiler_kn.cc:173-182
exec.e(fmt("using SmemLayoutAtom_$ = "
           "decltype(cutlass::gemm::collective::detail::ss_smem_"
           "selector<"
           "GmmaMajor_$, $, decltype(get<0>(DstMNKLayout_${})), "
           "decltype(get<1>(DstMNKLayout_${}))>());",
           tmaParams.guid, tmaParams.guid, 
           get_datatype_str(cur_op->input_tensors[0].data_type),
           tmaParams.guid, tmaParams.guid));
```

This includes mapping `GmmaMajor` (K-major or MN-major) and generating `DstPipeLayout` for pipelined transfers [src/transpiler/transpiler_kn.cc:157-194]().

**Sources:** [src/transpiler/transpiler_kn.cc:151-280](), [include/mirage/transpiler/structs.h:109-149]()

## CuTe Layout String Generation

The transpiler converts logical tensor shapes and strides into CuTe layout strings. Due to CuTe's coordinate mapping, dimension vectors are reversed during stringification to match C/C++ row-major conventions [src/transpiler/transpiler_kn.cc:33-46]().

### STensor Layout with Swizzling

Shared memory tensors (`STensor`) often include a swizzling composition in their layout definition:

```cpp
// src/transpiler/transpiler_tb_hopper.cc:138-142
return fmt("decltype(composition(Swizzle<$, $, $>{}, ${}))",
           meta.xor_swizzle_b,
           meta.xor_swizzle_m,
           meta.xor_swizzle_s,
           get_layout_detail::get_cute_layout(stensor, meta, start_dim));
```

This `composition` ensures that any access to the `STensor` in generated CUDA code automatically applies the hardware-optimal bank-conflict-free address transformation.

**Sources:** [src/transpiler/transpiler_kn.cc:31-83](), [src/transpiler/transpiler_tb_hopper.cc:109-144](), [src/transpiler/transpiler_tb_hopper.cc:49-56]()

---

# Page: Triton and NKI Transpilers

# Triton and NKI Transpilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/triton_rms_norm.py](demo/triton_rms_norm.py)
- [include/mirage/nki_transpiler/transpile.h](include/mirage/nki_transpiler/transpile.h)
- [include/mirage/threadblock/cuda/element_unary.h](include/mirage/threadblock/cuda/element_unary.h)
- [include/mirage/triton_transpiler/runtime/triton_kernels.py](include/mirage/triton_transpiler/runtime/triton_kernels.py)
- [include/mirage/triton_transpiler/transpile.h](include/mirage/triton_transpiler/transpile.h)
- [python/mirage/triton_profiler.py](python/mirage/triton_profiler.py)
- [src/kernel/triton_code_gen.cc](src/kernel/triton_code_gen.cc)
- [src/nki_transpiler/transpile.cc](src/nki_transpiler/transpile.cc)
- [src/nki_transpiler/transpile_tb.cc](src/nki_transpiler/transpile_tb.cc)
- [src/search/range_propagation/irange.cc](src/search/range_propagation/irange.cc)
- [src/search/verification/formal_verifier.cc](src/search/verification/formal_verifier.cc)
- [src/triton_transpiler/transpile.cc](src/triton_transpiler/transpile.cc)
- [src/triton_transpiler/transpile_tb.cc](src/triton_transpiler/transpile_tb.cc)

</details>



Mirage provides alternative transpiler backends to support execution on diverse hardware architectures beyond standard CUDA. The **Triton Transpiler** targets NVIDIA GPUs via the OpenAI Triton language, enabling better portability and potential performance gains through Triton's compiler optimizations. The **NKI Transpiler** targets AWS Trainium and Inferentia devices using the Neuron Kernel Interface (NKI), allowing Mirage-optimized graphs to run on specialized AI accelerators.

### Transpiler Architecture and Flow

Both transpilers follow a similar pipeline to convert a kernel-level graph (`KNGraph`) and its constituent threadblock graphs (`TBGraph`) into target-specific Python code. Unlike the CUDA transpiler which generates C++/CUDA, these backends generate high-level Python source code that leverages JIT compilers (`@triton.jit` or `@nki.jit`).

#### Data Flow and Code Entity Mapping

The following diagram illustrates how the system maps Mirage graph entities to code structures in Triton and NKI.

**Diagram: Entity Mapping from Mirage to Backends**
```mermaid
graph TD
    subgraph "Mirage Internal (C++)"
        KNGraph["mirage::kernel::Graph"]
        KNCustomOp["mirage::kernel::KNCustomizedOp"]
        TBGraph["mirage::threadblock::Graph"]
        DTensor["mirage::kernel::DTensor"]
        STensor["mirage::threadblock::STensor"]
    end

    subgraph "Triton Backend"
        TTrans["triton_transpiler::TritonTranspiler"]
        TKernel["@triton.jit Kernel Function"]
        TLoad["tl.load / tl.store"]
        TAccum["Accumulation Tensors"]
    end

    subgraph "NKI Backend (AWS Trainium)"
        NTrans["nki_transpiler::NKITranspiler"]
        NKernel["@nki.jit Kernel Function"]
        NSBuf["nl.sbuf (SRAM)"]
        NHBM["nl.shared_hbm"]
    end

    KNGraph --> TTrans
    KNGraph --> NTrans
    KNCustomOp -->|Contains| TBGraph
    TBGraph --> TKernel
    TBGraph --> NKernel
    DTensor -->|Mapped to| TLoad
    DTensor -->|Mapped to| NHBM
    STensor -->|Mapped to| TAccum
    STensor -->|Mapped to| NSBuf
```
Sources: [src/triton_transpiler/transpile.cc:41-46](), [src/nki_transpiler/transpile.cc:47-55](), [include/mirage/triton_transpiler/transpile.h:58-73](), [include/mirage/nki_transpiler/transpile.h:99-112]()

---

### Triton Transpiler

The Triton transpiler converts Mirage's optimized graphs into Triton Python code. It handles memory mapping, block sizing, and operator conversion.

#### Key Implementation Details
- **Block Sizing**: The transpiler uses a default `BLOCK_SIZE_X` of 128 [src/triton_transpiler/transpile.cc:21-21](). It rounds up tensor dimensions to the nearest power of 2 to satisfy Triton requirements using `round_up_to_power_of_2` [src/triton_transpiler/transpile_tb.cc:24-35]().
- **Masking**: Since Triton operates on fixed-size blocks, the transpiler generates mask expressions in `generate_mask_expr` using `tl.arange` to handle boundary conditions where tensor dimensions are not multiples of the block size [src/triton_transpiler/transpile_tb.cc:95-144]().
- **Operator Mapping**: Mirage threadblock operators are mapped to Triton intrinsics in `operator_type_to_triton`. For example, `TB_EXP_OP` becomes `tl.exp`, and `TB_SILU_OP` is implemented via `tl.sigmoid` [src/triton_transpiler/transpile_tb.cc:69-93]().
- **Runtime Kernels**: Standard elementwise and reduction operations are supported via pre-defined Triton kernels like `elementwise_binary_kernel` and `reduce_sum_kernel` [include/mirage/triton_transpiler/runtime/triton_kernels.py:4-65]().

#### Profiling and Integration
The `TritonProfiler` class in `python/mirage/triton_profiler.py` manages the lifecycle of generated Triton kernels:
1. **Code Generation**: Calls `generate_triton_program` to get Python source [python/mirage/triton_profiler.py:32-33]().
2. **JIT Execution**: Wraps the code in a profiling harness (`profile_kernel`) that uses `torch.cuda.Event` for timing [python/mirage/triton_profiler.py:56-72]().
3. **Validation**: Supports a debug mode in `_generate_debug_code_file` that captures CUDA errors and tracebacks [python/mirage/triton_profiler.py:89-103]().

Sources: [src/triton_transpiler/transpile_tb.cc:69-93](), [src/triton_transpiler/transpile.cc:21-30](), [python/mirage/triton_profiler.py:12-27](), [include/mirage/triton_transpiler/runtime/triton_kernels.py:4-65]()

---

### NKI Transpiler (AWS Trainium)

The NKI transpiler targets the Amazon Neuron architecture. It must manage explicit memory movement between HBM and the On-Chip SRAM (SBUF).

#### Memory and Layout Resolution
NKI requires specific tensor layouts, particularly defining a "partition dimension" for parallel execution across Neuron cores.
- **STensorMeta**: Tracks the `partition_dim` and physical size of shared memory tensors [include/mirage/nki_transpiler/transpile.h:38-44]().
- **Memory Allocation**: Tensors are allocated using `nl.sbuf` for fast on-chip access or `nl.shared_hbm` for global memory via `allocate_nki_tensor` [src/nki_transpiler/transpile_tb.cc:135-175]().

#### Code Generation Flow
The `NKITranspiler::transpile_kn_custom_op` function handles the conversion of `TBGraph` to NKI code:
1. **Prologue**: Generates the `@nki.jit` decorator and function signature [src/nki_transpiler/transpile_tb.cc:114-121]().
2. **SPMD Simulation**: NKI uses for-loops over `nl.affine_range` to simulate the Single Program Multiple Data (SPMD) execution model [src/nki_transpiler/transpile_tb.cc:139-146]().
3. **Accumulator Initialization**: For operations involving `TB_FORLOOP_ACCUM_NO_RED_OP`, it initializes accumulators in `nl.sbuf` using `NKITensorInitializer::ZERO` [src/nki_transpiler/transpile_tb.cc:148-177]().

**Table: Operator Mapping (Mirage to NKI)**

| Mirage Operator | NKI Intrinsic | File Reference |
| :--- | :--- | :--- |
| `TB_EXP_OP` | `nl.exp` | [src/nki_transpiler/transpile_tb.cc:46-47]() |
| `TB_SILU_OP` | `nl.silu` | [src/nki_transpiler/transpile_tb.cc:48-49]() |
| `TB_ADD_OP` | `nl.add` | [src/nki_transpiler/transpile_tb.cc:60-61]() |
| `TB_MUL_OP` | `nl.multiply` | [src/nki_transpiler/transpile_tb.cc:62-63]() |
| `TB_DIV_OP` | `nl.divide` | [src/nki_transpiler/transpile_tb.cc:64-65]() |

Sources: [src/nki_transpiler/transpile_tb.cc:44-73](), [src/nki_transpiler/transpile_tb.cc:104-146](), [include/mirage/nki_transpiler/transpile.h:38-44]()

---

### Comparison of Transpilation Logic

The primary difference between the two backends lies in how they handle spatial parallelism and memory hierarchy.

**Diagram: Transpilation Logic Comparison**
```mermaid
sequenceDiagram
    participant G as mirage::kernel::Graph
    participant T as TritonTranspiler
    participant N as NKITranspiler

    G->>T: transpile_kn_custom_op()
    activate T
    T->>T: Round up dims to Power of 2
    T->>T: Generate tl.program_id() mapping
    T->>T: Generate tl.load(mask=...)
    T->>G: Return Triton Python Code
    deactivate T

    G->>N: transpile_kn_custom_op()
    activate N
    N->>N: Resolve partition_dim
    N->>N: Generate nl.affine_range() loops
    N->>N: Allocate nl.sbuf for accumulators
    N->>G: Return NKI Python Code
    deactivate N
```

Sources: [src/triton_transpiler/transpile_tb.cc:24-35](), [src/triton_transpiler/transpile_tb.cc:147-179](), [src/nki_transpiler/transpile_tb.cc:139-146](), [src/nki_transpiler/transpile_tb.cc:148-177]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.md](README.md)
- [demo/demo_chameleon_attn.py](demo/demo_chameleon_attn.py)
- [demo/demo_group_query_attention.py](demo/demo_group_query_attention.py)
- [demo/demo_llama3-8b.py](demo/demo_llama3-8b.py)
- [demo/demo_rms_norm.py](demo/demo_rms_norm.py)
- [demo/qwen2.5/demo.py](demo/qwen2.5/demo.py)
- [demo/qwen2.5/models/modeling_qwen2.py](demo/qwen2.5/models/modeling_qwen2.py)
- [demo/qwen2.5/models/rope.py](demo/qwen2.5/models/rope.py)
- [demo/qwen3/demo.py](demo/qwen3/demo.py)
- [demo/qwen3/models/modeling_qwen3.py](demo/qwen3/models/modeling_qwen3.py)
- [demo/reference_mugraphs/qwen_mlp_part2.py](demo/reference_mugraphs/qwen_mlp_part2.py)
- [python/mirage/global_config.py](python/mirage/global_config.py)
- [python/mirage/graph_dataset.py](python/mirage/graph_dataset.py)
- [python/mirage/mpk/__init__.py](python/mirage/mpk/__init__.py)
- [python/mirage/mpk/models/qwen3/builder.py](python/mirage/mpk/models/qwen3/builder.py)
- [python/mirage/mpk/models/utils.py](python/mirage/mpk/models/utils.py)
- [python/mirage/mpk/mpk.py](python/mirage/mpk/mpk.py)
- [python/mirage/utils.py](python/mirage/utils.py)
- [python/mirage/version.py](python/mirage/version.py)

</details>



This document provides an overview of how to integrate Mirage with large language models (LLMs) for optimized inference. Mirage offers two primary approaches: (1) the **Persistent Kernel** approach that compiles entire LLM inference workloads into a single megakernel, and (2) the **Selective Optimization** approach that optimizes individual operations as drop-in replacements for PyTorch kernels.

The Persistent Kernel approach is the recommended method for production LLM serving, as it achieves the lowest possible latency by eliminating kernel launch overhead and CPU-GPU synchronization. For full details on the Persistent Kernel system, see [Persistent Kernel System](#3). For selective optimization techniques, see [Graph API System](#2) and [Superoptimization](#2.4). For implementation examples, see [Integration Patterns](#5.1), [Qwen Model Example](#5.2), and [Demo Examples and Use Cases](#5.3).

## Integration Approaches

Mirage provides two complementary strategies for optimizing LLM inference:

**Diagram: Two Approaches to LLM Integration**

```mermaid
graph TB
    subgraph APPROACH1["Approach 1: Persistent Kernel (Recommended)"]
        PK_MODEL["LLM Model Weights<br/>(HuggingFace)"]
        PK_API["mpk = mi.PersistentKernel(...)"]
        PK_ATTACH["mpk.attach_input(torch_tensor)"]
        PK_LAYERS["Layer Definitions:<br/>mpk.embed_layer()<br/>mpk.rmsnorm_layer()<br/>mpk.linear_layer()<br/>mpk.paged_attention_layer()<br/>mpk.silu_mul_layer()"]
        PK_COMPILE["mpk.compile()"]
        PK_EXEC["mpk() - Single Kernel"]
        
        PK_MODEL --> PK_API
        PK_API --> PK_ATTACH
        PK_ATTACH --> PK_LAYERS
        PK_LAYERS --> PK_COMPILE
        PK_COMPILE --> PK_EXEC
    end
    
    subgraph APPROACH2["Approach 2: Selective Optimization (Alternative)"]
        KN_MODEL["Existing PyTorch Model"]
        KN_GRAPH["graph = mi.new_kernel_graph()"]
        KN_OPS["graph.new_input()<br/>graph.rms_norm()<br/>graph.matmul()<br/>graph.mul()"]
        KN_SUPER["graph.superoptimize()"]
        KN_CALL["optimized_graph(inputs=...)"]
        
        KN_MODEL --> KN_GRAPH
        KN_GRAPH --> KN_OPS
        KN_OPS --> KN_SUPER
        KN_SUPER --> KN_CALL
    end
    
    PK_EXEC -.-> BENEFIT1["✓ Lowest latency (sub-ms)<br/>✓ Single kernel launch<br/>✓ Zero CPU intervention<br/>✓ Task-graph scheduling"]
    KN_CALL -.-> BENEFIT2["✓ Drop-in replacement<br/>✓ Gradual integration<br/>✓ Mix with existing code<br/>✓ Operation-level optimization"]
```

### Approach 1: Persistent Kernel (Recommended)

The Persistent Kernel approach compiles the entire LLM inference workflow into a single GPU megakernel. The kernel remains resident on the device and uses internal task-graph scheduling to execute all operations. This eliminates kernel launch overhead and CPU-GPU synchronization, achieving the lowest possible latency [README.md:14-14]().

**Key Classes**: `mi.PersistentKernel` [python/mirage/mpk/mpk.py](), `mi.mpk.spec_decode_class` [demo/qwen3/demo.py:82-88]()

**Layer APIs**: `mpk.embed_layer()`, `mpk.rmsnorm_layer()`, `mpk.linear_layer()`, `mpk.paged_attention_layer()`, `mpk.silu_mul_layer()`, `mpk.allreduce_layer()` [README.md:84-94]().

This approach is demonstrated in [demo/qwen3/demo.py]() and detailed in [Persistent Kernel System](#3). For a structured way to register these models, Mirage uses a `GraphBuilder` pattern [python/mirage/mpk/models/qwen3/builder.py:13-13]().

### Approach 2: Selective Optimization (Alternative)

The Selective Optimization approach uses `KNGraph` to superoptimize individual operations or fused operation sequences. The resulting optimized kernels can be used as drop-in replacements for PyTorch operations within existing model implementations.

**Key Classes**: `mi.kernel.Graph` (KNGraph), `mi.threadblock.Graph` (TBGraph) [demo/demo_rms_norm.py:10-18]().

**Graph Operations**: `graph.new_input()`, `graph.rms_norm()`, `graph.matmul()`, `graph.mul()`, `graph.silu()`, `graph.mark_output()`, `graph.superoptimize()` [demo/qwen2.5/models/modeling_qwen2.py:140-157]().

This approach is demonstrated in [demo/qwen2.5/models/modeling_qwen2.py:138-157]() and detailed in [Graph API System](#2).

Sources: [README.md:12-29](), [demo/qwen3/demo.py:82-105](), [demo/qwen2.5/models/modeling_qwen2.py:133-172](), [python/mirage/mpk/models/qwen3/builder.py:1-13]()

## Key Components of LLM Integration

The following diagram maps high-level LLM operations to their Mirage implementations across both approaches:

**Diagram: LLM Operations to Mirage Components**

```mermaid
graph TB
    subgraph LLM_OPS["Common LLM Operations"]
        EMB["Token Embedding"]
        NORM["RMSNorm"]
        LINEAR["Linear Projection"]
        ATTN["Attention (QKV)"]
        MLP["MLP (Gate + Up + Down)"]
        RESIDUAL["Residual Connection"]
        FINAL["LM Head + Argmax"]
        ALLRED["Multi-GPU AllReduce"]
    end
    
    subgraph MPK_IMPL["Persistent Kernel APIs"]
        MPK_EMB["mpk.embed_layer()"]
        MPK_NORM["mpk.rmsnorm_layer()"]
        MPK_LINEAR["mpk.linear_layer()"]
        MPK_ATTN["mpk.paged_attention_layer()"]
        MPK_SILU["mpk.silu_mul_layer()"]
        MPK_RESIDUAL["mpk.linear_with_residual_layer()"]
        MPK_ARGMAX["mpk.argmax_partial_layer()<br/>mpk.argmax_reduce_layer()"]
        MPK_ALLRED["mpk.allreduce_layer()"]
    end
    
    subgraph KN_IMPL["KNGraph APIs"]
        KN_NORM["graph.rms_norm()"]
        KN_MM["graph.matmul()"]
        KN_MUL["graph.mul()"]
        KN_SILU["graph.silu()"]
        KN_DIV["graph.div()"]
        KN_EXP["graph.exp()"]
        KN_RED["graph.reduction()"]
    end
    
    EMB --> MPK_EMB
    NORM --> MPK_NORM
    NORM --> KN_NORM
    LINEAR --> MPK_LINEAR
    LINEAR --> KN_MM
    ATTN --> MPK_ATTN
    ATTN --> KN_MM
    MLP --> MPK_SILU
    MLP --> KN_SILU
    MLP --> KN_MUL
    RESIDUAL --> MPK_RESIDUAL
    FINAL --> MPK_ARGMAX
    ALLRED --> MPK_ALLRED
```

### Operation Mapping Table

| LLM Operation | Persistent Kernel Layer | KNGraph Operations | Notes |
|--------------|-------------------------|-------------------|-------|
| Token Embedding | `mpk.embed_layer()` | N/A | [python/mirage/mpk/models/qwen3/builder.py:122]() |
| RMSNorm | `mpk.rmsnorm_layer()` | `graph.rms_norm()` | [demo/demo_rms_norm.py:14]() |
| Linear (QKV, Gate/Up, Down) | `mpk.linear_layer()` | `graph.matmul()` | [demo/qwen3/demo.py:22]() |
| Linear + Residual | `mpk.linear_with_residual_layer()` | `graph.matmul()` + fusion | [python/mirage/mpk/models/qwen3/builder.py:137]() |
| Paged Attention | `mpk.paged_attention_layer()` | `graph.matmul()` + `graph.exp()` | [demo/demo_group_query_attention.py:11-12]() |
| SiLU + Multiply | `mpk.silu_mul_layer()` | `graph.silu()` + `graph.mul()` | [demo/qwen2.5/models/modeling_qwen2.py:154-155]() |
| AllReduce | `mpk.allreduce_layer()` | N/A | [demo/qwen3/demo.py:168]() |

Sources: [demo/qwen3/demo.py:14-30](), [demo/qwen2.5/models/modeling_qwen2.py:138-157](), [python/mirage/mpk/models/qwen3/builder.py:120-140]()

## Persistent Kernel Integration Workflow

The Persistent Kernel approach follows a structured workflow to compile LLM inference into a megakernel:

**Diagram: Persistent Kernel Compilation Flow**

```mermaid
graph TB
    LOAD["Load Model Weights<br/>from HuggingFace"]
    INIT["mpk = mi.PersistentKernel(...)<br/>Configure workers, schedulers, buffers"]
    ATTACH["Attach Input Tensors<br/>mpk.attach_input(torch_tensor)"]
    DEFINE["Define Layer Graph<br/>mpk.embed_layer()<br/>mpk.rmsnorm_layer()<br/>mpk.linear_layer()<br/>mpk.paged_attention_layer()"]
    TASK["Generate Task Graph<br/>mpk.kn_graph.generate_task_graph()"]
    COMPILE["Compile to CUDA<br/>mpk.compile()"]
    EXEC["Execute Megakernel<br/>mpk()"]
    
    LOAD --> INIT
    INIT --> ATTACH
    ATTACH --> DEFINE
    DEFINE --> TASK
    TASK --> COMPILE
    COMPILE --> EXEC
```

### PersistentKernel Initialization

The `mi.PersistentKernel` class is instantiated with configuration parameters that define the execution environment:

**Key Parameters**:
- `world_size`, `mpi_rank`: Multi-GPU configuration [README.md:51-52]()
- `num_workers`, `num_local_schedulers`: CTA allocation [README.md:53-54]()
- `meta_tensors`: Dictionary of control tensors (`step`, `tokens`) [README.md:62-63]()

Sources: [README.md:47-63](), [python/mirage/utils.py:33-53]()

### Layer Definition Pattern

Layers are defined by chaining `mpk.*_layer()` calls. The system automatically infers dependencies and constructs the task graph [README.md:84-98]().

```python
# Example: RMSNorm followed by Linear projection [README.md:86-93]
mpk.rmsnorm_linear_layer(
    input=x,
    weight_norm=w_norm,
    weight_linear=w_qkv,
    output=attn_in,
    grid_dim=(96, 1, 1),
    block_dim=(128, 1, 1),
)
```

Sources: [README.md:86-93](), [python/mirage/mpk/models/qwen3/builder.py:120-150]()

### Task Graph Generation and Compilation

After defining all layers, the task graph is generated and compiled [README.md:100-106]().

```python
# Compile to CUDA kernel
mpk.compile()

# Execute the megakernel
mpk()
```

Sources: [README.md:100-106]()

## Code Entity Reference

### Persistent Kernel Code Entities

**Diagram: Persistent Kernel Class Relationships**

```mermaid
graph TB
    subgraph DEMO["Demo Script"]
        DEMO_PY["demo/qwen3/demo.py"]
    end
    
    subgraph BUILDER["Model Builder"]
        Q3B["Qwen3Builder<br/>python/mirage/mpk/models/qwen3/builder.py"]
        REG["register_model_builder()"]
    end
    
    subgraph MPK["Mirage Persistent Kernel"]
        PK["mi.PersistentKernel<br/>python/mirage/mpk/mpk.py"]
        LAYERS["Layer APIs:<br/>embed_layer()<br/>rmsnorm_layer()<br/>linear_layer()<br/>paged_attention_layer()"]
    end
    
    subgraph UTILS["Utilities"]
        GET_CONFIG["mi.get_configurations_from_gpu()<br/>python/mirage/utils.py:33"]
        SHUFFLE["mpk.shuffle_tensors()<br/>python/mirage/mpk/models/utils.py:50"]
    end
    
    DEMO_PY --> PK
    DEMO_PY --> Q3B
    Q3B --> REG
    
    PK --> LAYERS
    DEMO_PY --> GET_CONFIG
    Q3B --> SHUFFLE
```

| Code Entity | Location | Purpose |
|-------------|----------|---------|
| `mi.PersistentKernel` | [README.md:50]() | Main MPK class, manages task graph and compilation |
| `Qwen3Builder` | [python/mirage/mpk/models/qwen3/builder.py:13]() | Handles weight loading and MPK graph construction for Qwen3 |
| `mpk.shuffle_tensors()` | [python/mirage/mpk/models/utils.py:50]() | Interleave weight tensors for task balance |
| `mi.get_configurations_from_gpu()` | [python/mirage/utils.py:33]() | Auto-detect worker/scheduler counts based on GPU SM count |
| `grid_for_rmsnorm_linear_layer` | [python/mirage/mpk/models/utils.py:3]() | Logic to determine optimal grid size for fused layers |

### Selective Optimization Code Entities

| Code Entity | Location | Purpose |
|-------------|----------|---------|
| `Qwen2MLP.superoptimize_kernels()` | [demo/qwen2.5/models/modeling_qwen2.py:138]() | Create optimized kernels for MLP via KNGraph |
| `mi.new_kernel_graph()` | [demo/demo_rms_norm.py:10]() | Create new KNGraph for optimization |
| `graph.superoptimize()` | [demo/demo_rms_norm.py:18]() | Search for optimal implementation for a kernel graph |

Sources: [demo/qwen3/demo.py:1-100](), [demo/qwen2.5/models/modeling_qwen2.py:1-200](), [python/mirage/utils.py:33-53](), [python/mirage/mpk/models/utils.py:1-130]()

## Choosing an Integration Approach

| Criteria | Persistent Kernel | Selective Optimization |
|----------|-------------------|------------------------|
| **Latency Goal** | Sub-millisecond per-token | Moderate improvement over PyTorch |
| **Integration Effort** | Moderate (define full layer graph) | Low (drop-in replacements) |
| **Multi-GPU** | Native support via NVSHMEM | Requires manual synchronization |
| **Speculative Decoding** | Built-in support | Not supported |
| **Compilation Time** | Minutes (CUDA compile) | Seconds (superoptimize search) |

### When to Use Persistent Kernel

Use the Persistent Kernel approach when:
- **Latency is critical**: The megakernel approach achieves 1.2x to 6.7x speedup [README.md:14]().
- **Multi-GPU execution**: Tensor parallelism is integrated into the megakernel [demo/qwen3/demo.py:168]().
- **Speculative decoding**: Built-in support for `promptlookup` and `lookahead` strategies [demo/qwen3/demo.py:82-87]().

### When to Use Selective Optimization

Use Selective Optimization when:
- **Incremental adoption**: You want to optimize specific hotspots like `RMSNorm` or `MLP` [demo/qwen2.5/models/modeling_qwen2.py:138-157]().
- **Mixed execution**: Need to mix Mirage kernels with existing PyTorch/FlashInfer kernels [demo/qwen2.5/models/modeling_qwen2.py:35-37]().

Sources: [README.md:12-15](), [demo/qwen3/demo.py:82-105](), [demo/qwen2.5/models/modeling_qwen2.py:138-171]()

## Advanced Features

### Speculative Decoding

The Persistent Kernel approach supports speculative decoding strategies to accelerate token generation [demo/qwen3/demo.py:82-107](). Configuration is handled during the model building phase [python/mirage/mpk/models/qwen3/builder.py:115-120]().

### Multi-GPU Execution

Multi-GPU execution uses NVSHMEM for zero-copy remote GPU access during operations like AllReduce [README.md:81-82](). The number of workers and schedulers must be tuned based on the physical SM count [python/mirage/utils.py:25-53]().

### Weight Shuffling for Load Balancing

To balance workload across CTAs, Mirage provides `shuffle_tensors` [python/mirage/mpk/models/utils.py:50](). This is used to interleave Q, K, and V weights so that each worker CTA processes a balanced set of attention heads [python/mirage/mpk/models/utils.py:51-55]().

Sources: [demo/qwen3/demo.py:82-107](), [python/mirage/utils.py:25-53](), [python/mirage/mpk/models/utils.py:50-130]()

---

# Page: Integration Patterns

# Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/demo_rms_norm.py](demo/demo_rms_norm.py)
- [demo/qwen2.5/demo.py](demo/qwen2.5/demo.py)
- [demo/qwen2.5/models/modeling_qwen2.py](demo/qwen2.5/models/modeling_qwen2.py)
- [demo/qwen2.5/models/rope.py](demo/qwen2.5/models/rope.py)
- [demo/qwen3/models/configuration_qwen3.py](demo/qwen3/models/configuration_qwen3.py)
- [demo/qwen3/models/convert.py](demo/qwen3/models/convert.py)
- [demo/qwen3/models/qwen3_shard_loader.py](demo/qwen3/models/qwen3_shard_loader.py)
- [demo/qwen3/models/rope.py](demo/qwen3/models/rope.py)
- [demo/reference_mugraphs/qwen_mlp_part2.py](demo/reference_mugraphs/qwen_mlp_part2.py)
- [demo/runtime/runtime.py](demo/runtime/runtime.py)
- [include/mirage/kernel/runtime.h](include/mirage/kernel/runtime.h)
- [python/mirage/global_config.py](python/mirage/global_config.py)
- [python/mirage/graph_dataset.py](python/mirage/graph_dataset.py)
- [python/mirage/mpk/base_dynamic_shard_loader.py](python/mirage/mpk/base_dynamic_shard_loader.py)
- [python/mirage/utils.py](python/mirage/utils.py)
- [python/mirage/version.py](python/mirage/version.py)

</details>



## Purpose and Scope

This page documents common patterns for integrating Mirage with transformer-based LLM models. It covers weight fusion strategies, kernel optimization workflows, and the model builder/registry abstraction that enables efficient LLM inference using Mirage's persistent kernel architecture.

**Key Topics Covered:**
- Weight fusion techniques for reducing memory operations
- Kernel graph creation and superoptimization
- Model Builder and Registry abstraction
- Dynamic weight loading and sharding patterns
- Conditional execution patterns (prefilling vs. decoding)

---

## Model Builder and Registry Abstraction

Mirage uses a `GraphBuilder` and `model_registry` system to abstract the construction of computational graphs and the management of model weights. This allows different architectures (e.g., Qwen, Llama, DeepSeek) to be integrated into the Mirage ecosystem using a standardized interface.

### Model Registry Architecture

```mermaid
graph TD
    subgraph "Registry Space"
        Registry["model_registry.py"]
        RegFn["register_model_builder()"]
        GetFn["get_builder()"]
    end

    subgraph "Code Entity Space"
        Qwen3B["Qwen3Builder"]
        GB["GraphBuilder"]
        PK["PersistentKernel"]
    end

    RegFn -- "Decorates" --> Qwen3B
    Qwen3B -- "Inherits" --> GB
    GetFn -- "Returns instance of" --> Qwen3B
    Qwen3B -- "Uses" --> PK
```

Sources: [python/mirage/mpk/models/qwen3/builder.py:12-15](), [python/mirage/mpk/mpk.py:4-6]()

### Implementation Pattern: The Builder Class

A model builder class (e.g., `Qwen3Builder`) is responsible for:
1.  **Metadata Resolution**: Extracting architectural parameters like `hidden_size`, `num_layers`, and `head_dim` from model configs [demo/qwen3/models/configuration_qwen3.py:1-50]().
2.  **Tensor Management**: Allocating intermediate tensors and attaching them to the `PersistentKernel` [include/mirage/kernel/runtime.h:24-44]().
3.  **Weight Mapping**: Converting standard Hugging Face state dicts into the fused/sharded format required by Mirage [demo/qwen3/models/convert.py:14-29]().

---

## Weight Fusion and Sharding Pattern

Weight fusion combines multiple weight matrices into a single contiguous tensor to reduce memory bandwidth requirements. Sharding handles distribution across multiple GPUs (Tensor Parallelism).

### Fused Memory Layouts

| Model Component | Fusion Strategy | Resulting Dimension |
| :--- | :--- | :--- |
| **Attention QKV** | Concatenate Q, K, and V projections | `[hidden_size, (local_q_heads + 2*local_kv_heads) * head_dim]` |
| **MLP Gate-Up** | Concatenate Gate and Up projections | `[hidden_size, 2 * intermediate_size]` |

Sources: [demo/qwen2.5/models/modeling_qwen2.py:135-136](), [demo/qwen3/models/convert.py:24-26]()

### Dynamic Shard Loading

Mirage provides a `BaseDynamicShardLoader` to handle loading weights from Hugging Face `safetensors` while applying sharding rules: `COL_PARALLEL`, `ROW_PARALLEL`, or `EXPERT_PARALLEL` [python/mirage/mpk/base_dynamic_shard_loader.py:54-66]().

```mermaid
graph TB
    subgraph "Loading Pipeline"
        HF["Hugging Face Safetensors"]
        Index["model.safetensors.index.json"]
        Loader["BaseDynamicShardLoader"]
        ShardLogic["shard_and_load()"]
        Model["Meta-device Model"]
    end

    HF --> Loader
    Index --> Loader
    Loader --> ShardLogic
    ShardLogic -- "Materializes on Device" --> Model
    
    subgraph "Logic Entities"
        LoaderDef["BaseDynamicShardLoader.__init__"]
        LoadMethod["BaseDynamicShardLoader.load"]
        Reinit["Qwen3ShardLoader.reinitialize_rope_buffers"]
    end
```

Sources: [python/mirage/mpk/base_dynamic_shard_loader.py:67-97](), [python/mirage/mpk/base_dynamic_shard_loader.py:118-136](), [demo/qwen3/models/qwen3_shard_loader.py:11-30]()

---

## Kernel Superoptimization Pattern

Mirage's superoptimization creates highly optimized GPU kernels by exploring equivalent computational graphs. This is typically done during model initialization.

### RMSNorm-Linear Fusion Example

A common pattern is fusing RMSNorm with a subsequent Linear projection to eliminate intermediate global memory roundtrips.

**Implementation in Mirage Graph API:**
```python
graph = mi.new_kernel_graph()
X = graph.new_input(dims=(1, 7168), dtype=mi.bfloat16)
W = graph.new_input(dims=(7168, 16384), dtype=mi.bfloat16)
D = graph.rms_norm(X, normalized_shape=(7168,))
O = graph.matmul(D, W)
graph.mark_output(O)
optimized_graph = graph.superoptimize(config="mlp")
```

Sources: [demo/demo_rms_norm.py:10-18](), [demo/qwen2.5/models/modeling_qwen2.py:140-148]()

### Execution Flow: Prefilling vs. Decoding

Integrated models use conditional logic to switch between standard PyTorch paths (for high-throughput prefilling) and Mirage-optimized paths (for latency-sensitive decoding where sequence length is 1).

```python
def forward(self, input_layernorm, hidden_state, stream=None):
    # Check if decoding (sequence length == 1)
    if hidden_state.shape[-2] == 1 and self.enable_mirage:
        # Use Mirage superoptimized kernels
        output = self.kernel1(inputs=(hidden_state, input_layernorm.weight, self.fused_weight), stream=stream)[0]
    else:
        # Standard PyTorch/FlashInfer path
        hidden_state = input_layernorm(hidden_state)
        output = torch.matmul(hidden_state, self.fused_weight)
```

Sources: [demo/qwen2.5/models/modeling_qwen2.py:159-172](), [demo/qwen2.5/demo.py:50-78]()

---

## Hardware-Aware Configuration

During integration, Mirage utilizes hardware properties to determine optimal execution parameters, such as the number of worker and scheduler CTAs.

| GPU Architecture | Compute Capability | Shared Memory Limit |
| :--- | :--- | :--- |
| **A100** | 80 | 163 KB |
| **H100** | 90 | 223 KB |
| **B200** | 100 | 227 KB |

Sources: [python/mirage/utils.py:5-22](), [python/mirage/utils.py:33-53]()

---

## Summary of Integration Workflow

1.  **Model Conversion**: Convert Hugging Face checkpoints to the Mirage-compatible format, handling sharding and weight naming [demo/qwen3/models/convert.py:44-77]().
2.  **Weight Preparation**: Use `fuse_weights()` to concatenate projections and `BaseDynamicShardLoader` to handle sharding [demo/qwen2.5/models/modeling_qwen2.py:135-136](), [python/mirage/mpk/base_dynamic_shard_loader.py:67-97]().
3.  **Kernel Optimization**: Define `KNGraph` representations of critical paths (MLP, Attention) and run `superoptimize(config="mlp"|"attention")` [demo/demo_rms_norm.py:10-18]().
4.  **Runtime Integration**: Implement the `forward` pass to use optimized kernels during decoding and manage KV-cache and RoPE embeddings (e.g., using Triton-based RoPE kernels) [demo/qwen2.5/models/modeling_qwen2.py:159-172](), [demo/qwen2.5/models/rope.py:72-121]().

Sources: [demo/qwen2.5/demo.py:1-99](), [demo/demo_rms_norm.py:1-43](), [demo/qwen3/models/qwen3_shard_loader.py:1-30]()

---

# Page: Qwen Model Example

# Qwen Model Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/add-mpk-model/SKILL.md](.claude/skills/add-mpk-model/SKILL.md)
- [.claude/skills/mpk-internals/SKILL.md](.claude/skills/mpk-internals/SKILL.md)
- [demo/demo_rms_norm.py](demo/demo_rms_norm.py)
- [demo/qwen2.5/demo.py](demo/qwen2.5/demo.py)
- [demo/qwen2.5/models/configuration_qwen2.py](demo/qwen2.5/models/configuration_qwen2.py)
- [demo/qwen2.5/models/modeling_qwen2.py](demo/qwen2.5/models/modeling_qwen2.py)
- [demo/qwen2.5/models/rope.py](demo/qwen2.5/models/rope.py)
- [demo/qwen3/demo.py](demo/qwen3/demo.py)
- [demo/qwen3/demo_30B_A3B.py](demo/qwen3/demo_30B_A3B.py)
- [demo/qwen3/models/modeling_qwen3.py](demo/qwen3/models/modeling_qwen3.py)
- [demo/reference_mugraphs/qwen_mlp.py](demo/reference_mugraphs/qwen_mlp.py)
- [demo/reference_mugraphs/qwen_mlp_part2.py](demo/reference_mugraphs/qwen_mlp_part2.py)
- [python/mirage/global_config.py](python/mirage/global_config.py)
- [python/mirage/graph_dataset.py](python/mirage/graph_dataset.py)
- [python/mirage/mpk/__init__.py](python/mirage/mpk/__init__.py)
- [python/mirage/mpk/models/qwen3/builder.py](python/mirage/mpk/models/qwen3/builder.py)
- [python/mirage/mpk/models/utils.py](python/mirage/mpk/models/utils.py)
- [python/mirage/mpk/mpk.py](python/mirage/mpk/mpk.py)
- [python/mirage/utils.py](python/mirage/utils.py)
- [python/mirage/version.py](python/mirage/version.py)
- [scripts/parse_task_graph.py](scripts/parse_task_graph.py)
- [tests/runtime_python/blackwell/sm100_fp8_moe/runtime_kernel_wrapper.cu](tests/runtime_python/blackwell/sm100_fp8_moe/runtime_kernel_wrapper.cu)
- [tests/runtime_python/blackwell/sm100_fp8_moe/test_fp8_moe_gemm.py](tests/runtime_python/blackwell/sm100_fp8_moe/test_fp8_moe_gemm.py)
- [tests/runtime_python/test_mode/.gitignore](tests/runtime_python/test_mode/.gitignore)

</details>



## Purpose and Scope

This page provides detailed walkthroughs of integrating Mirage with Qwen language models (Qwen2.5 and Qwen3) for optimized inference. Two complementary approaches are demonstrated:

1.  **Qwen2.5 Approach**: Kernel-level superoptimization using `KNGraph` with dual-phase execution (prefill and decode). This approach targets specific compute-heavy subgraphs like the MLP and Attention projections by generating optimized CUDA kernels via the superoptimizer [demo/qwen2.5/models/modeling_qwen2.py:138-158]().
2.  **Qwen3 Approach**: Full-model compilation using the `PersistentKernel` (MPK) architecture. This approach compiles the entire transformer block sequence into a single persistent GPU kernel that eliminates CPU-side launch overhead [python/mirage/mpk/models/qwen3/builder.py:13-26]().

Both approaches achieve significant performance improvements through different optimization strategies.

## Two Integration Approaches

```mermaid
graph TB
    subgraph "Qwen2.5: Kernel-Level Optimization"
        Q25_Model["Qwen2ForCausalLM<br/>demo/qwen2.5/models/modeling_qwen2.py"]
        Q25_Fuse["Weight Fusion<br/>fuse_weights()"]
        Q25_Super["Kernel Superoptimization<br/>superoptimize_kernels()"]
        Q25_Exec["Dual-Phase Execution<br/>Prefill: PyTorch<br/>Decode: Mirage kernels"]
        
        Q25_Model --> Q25_Fuse
        Q25_Fuse --> Q25_Super
        Q25_Super --> Q25_Exec
    end
    
    subgraph "Qwen3: Full-Model Megakernel"
        Q3_Model["Qwen3ForCausalLM<br/>demo/qwen3/models/modeling_qwen3.py"]
        Q3_PK["PersistentKernel Compilation<br/>GraphBuilder.build_from_model()"]
        Q3_Task["Task Graph Generation<br/>PersistentKernel.generate_task_graph()"]
        Q3_Compile["CUDA Compilation<br/>mpk.compile()"]
        Q3_Exec["Single Persistent Megakernel<br/>mpk()"]
        
        Q3_Model --> Q3_PK
        Q3_PK --> Q3_Task
        Q3_Task --> Q3_Compile
        Q3_Compile --> Q3_Exec
    end
```

**Key Differences:**

| Aspect | Qwen2.5 (KNGraph) | Qwen3 (PersistentKernel) |
| :--- | :--- | :--- |
| **Optimization Unit** | Individual operation subgraphs | Entire model as megakernel |
| **Execution Model** | Separate kernel launches | Single persistent kernel |
| **CPU Overhead** | Reduced via CUDA graphs | Zero (no CPU intervention) |
| **Flexibility** | Dual-phase (prefill/decode) | Unified execution |
| **Multi-GPU** | Standard PyTorch Distributed | NVSHMEM integration |

**Sources:** [demo/qwen2.5/demo.py:16-20](), [demo/qwen3/demo.py:72-88](), [demo/qwen2.5/models/modeling_qwen2.py:135-158](), [python/mirage/mpk/models/qwen3/builder.py:49-65]()

## Model Architecture Overview

Both Qwen2.5 and Qwen3 follow a standard transformer architecture with Mirage-specific optimizations applied at critical computational bottlenecks.

### Component Hierarchy and Code Entities

```mermaid
graph TB
    QwenCausalLM["Qwen3ForCausalLM<br/>demo/qwen3/models/modeling_qwen3.py"]
    QwenModel["Qwen3Model"]
    DecoderLayer["Qwen3DecoderLayer"]
    Attention["Qwen3Attention"]
    MLP["Qwen3MLP"]
    RMSNorm1["Qwen3RMSNorm<br/>input_layernorm"]
    RMSNorm2["Qwen3RMSNorm<br/>post_attention_layernorm"]
    
    Projections["Weight Projections"]
    QProj["q_proj: nn.Linear"]
    KProj["k_proj: nn.Linear"]
    VProj["v_proj: nn.Linear"]
    OProj["o_proj: nn.Linear"]
    
    MLPProj["MLP Projections"]
    GateProj["gate_proj: nn.Linear"]
    UpProj["up_proj: nn.Linear"]
    DownProj["down_proj: nn.Linear"]
    
    QwenCausalLM --> QwenModel
    QwenModel --> DecoderLayer
    DecoderLayer --> Attention
    DecoderLayer --> MLP
    DecoderLayer --> RMSNorm1
    DecoderLayer --> RMSNorm2
    
    Attention --> Projections
    Projections --> QProj
    Projections --> KProj
    Projections --> VProj
    Projections --> OProj
    
    MLP --> MLPProj
    MLPProj --> GateProj
    MLPProj --> UpProj
    MLPProj --> DownProj
```

**Sources:** [demo/qwen3/models/modeling_qwen3.py:41-54](), [demo/qwen3/models/modeling_qwen3.py:138-149](), [python/mirage/mpk/models/qwen3/builder.py:121-136]()

## Weight Fusion and Superoptimization (Qwen2.5)

Mirage optimizes performance by fusing multiple weight matrices into single contiguous tensors, reducing memory bandwidth requirements and enabling kernel fusion through `KNGraph`.

### MLP Weight Fusion and Kernel Generation

The MLP requires two optimized kernels generated via `graph.superoptimize()` in `Qwen2MLP.superoptimize_kernels` [demo/qwen2.5/models/modeling_qwen2.py:138-158]():

1.  **Kernel 1**: Fuses `RMSNorm` + `Mul` (scaling) + `MatMul` (Gate/Up projection).
2.  **Kernel 2**: Fuses `SiLU` + `Mul` (element-wise product) + `MatMul` (Down projection).

```python
# From Qwen2MLP.superoptimize_kernels()
graph = mi.new_kernel_graph()
X = graph.new_input(dims=(1, self.hidden_size), dtype=mi.bfloat16)
G = graph.new_input(dims=(1, self.hidden_size), dtype=mi.bfloat16)
# Fused weight for Gate and Up projections
W = graph.new_input(dims=(self.hidden_size, 2*self.intermediate_size), strides=(1, self.hidden_size), dtype=mi.bfloat16)
D = graph.rms_norm(X, normalized_shape=(self.hidden_size,))
D = graph.mul(D, G)
O = graph.matmul(D, W)
graph.mark_output(O)
self.kernel1 = graph.superoptimize(config="mlp")
```

**Sources:** [demo/qwen2.5/models/modeling_qwen2.py:135-158](), [demo/demo_rms_norm.py:10-18]()

### Dual-Phase Execution Flow

The implementation uses a dual-phase strategy in `Qwen2MLP.forward` [demo/qwen2.5/models/modeling_qwen2.py:159-172](). During prefill (sequence length > 1), it uses standard PyTorch. During decode (batch size 1), it invokes the optimized Mirage kernels.

```python
# From Qwen2MLP.forward()
if hidden_state.shape[-2] == 1 and self.enable_mirage:
    # use mirage kernels for decoding
    output = self.kernel1(inputs=(hidden_state, input_layernorm.weight, self.fused_weight), stream=stream)[0]
    gate_output, up_output = torch.chunk(output, 2, -1)
    output = self.kernel2(inputs=(gate_output, up_output, self.down_proj.weight), stream=stream)[0]
else:
    # prefill path using standard projections
    ...
```

**Sources:** [demo/qwen2.5/models/modeling_qwen2.py:159-172](), [demo/qwen2.5/demo.py:53-78]()

## Persistent Kernel Approach (Qwen3)

The Qwen3 implementation utilizes the Persistent Kernel architecture to define a task graph that executes the entire model on the GPU. The `Qwen3Builder` class in `python/mirage/mpk/models/qwen3/builder.py` is responsible for wiring the layers [python/mirage/mpk/models/qwen3/builder.py:13-26]().

### Multi-GPU Sharding Mapping

Qwen3 supports multi-GPU execution via NVSHMEM. This is handled by defining sharding types for each weight in the model mapping [demo/qwen3/demo.py:14-30]().

| Layer Name | MPK Name | Shard Type |
| :--- | :--- | :--- |
| `q_proj` | `wq` | `ShardType.COL_PARALLEL` |
| `k_proj` | `wk` | `ShardType.COL_PARALLEL` |
| `v_proj` | `wv` | `ShardType.COL_PARALLEL` |
| `o_proj` | `wo` | `ShardType.ROW_PARALLEL` |
| `gate_proj` | `w1` | `ShardType.COL_PARALLEL` |
| `down_proj` | `w2` | `ShardType.ROW_PARALLEL` |

**Sources:** [demo/qwen3/demo.py:14-30](), [demo/qwen3/models/modeling_qwen3.py:163-165]()

### Hardware Configuration and Grid Sizes

Mirage automatically probes GPU properties to determine the optimal number of worker and scheduler CTAs [python/mirage/utils.py:33-53](). For Qwen3, specific grid size logic is used to handle large linear layers and maintain TMA alignment [demo/qwen3/demo.py:38-55](), [python/mirage/mpk/models/utils.py:17-34]().

```python
# From demo/qwen3/demo.py
def grid_for_rmsnorm_linear_layer(size: int, use_cutlass_kernel: bool = True):
    if size % 64 == 0 and not use_cutlass_kernel:
        return size // 64
    if size / 96 > 400:
        assert size % 256 == 0
        return size // 256
    if size % 96 == 0:
        return 96
    ...
```

**Sources:** [demo/qwen3/demo.py:38-55](), [python/mirage/utils.py:33-53](), [python/mirage/mpk/models/utils.py:3-15]()

## Speculative Decoding Support

The Qwen3 demo includes support for speculative decoding strategies to accelerate token generation:
*   **Prompt Lookup**: Uses `promptlookup` mode to find matching n-grams in the prompt [demo/qwen3/demo.py:83-88]().
*   **Lookahead**: Uses `lookahead` mode with configurable `ngram-size` and `spec-length` [demo/qwen3/demo.py:89-106]().

**Sources:** [demo/qwen3/demo.py:83-106]()

## Mixture-of-Experts (MoE) Integration

For Qwen3 variants like `Qwen3-30B-A3B`, Mirage provides specialized support for MoE architectures [demo/qwen3/demo_30B_A3B.py:86-87](). This includes:
*   **Split-K Gating**: Efficient gating mechanisms for MoE routers [demo/qwen3/demo_30B_A3B.py:96]().
*   **Blackwell SM100 Attention**: Specialized attention kernels for the latest hardware architectures [demo/qwen3/demo_30B_A3B.py:11-12]().

**Sources:** [demo/qwen3/demo_30B_A3B.py:11-12](), [demo/qwen3/demo_30B_A3B.py:96](), [python/mirage/mpk/models/utils.py:17-34]()

---

# Page: Demo Examples and Use Cases

# Demo Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.md](README.md)
- [benchmark/gated_mlp.py](benchmark/gated_mlp.py)
- [benchmark/group_query_attention.py](benchmark/group_query_attention.py)
- [benchmark/lora.py](benchmark/lora.py)
- [benchmark/moe.py](benchmark/moe.py)
- [benchmark/multi_head_attention.py](benchmark/multi_head_attention.py)
- [benchmark/multi_query_attention.py](benchmark/multi_query_attention.py)
- [benchmark/norm_transformer.py](benchmark/norm_transformer.py)
- [benchmark/qknorm_gqa.py](benchmark/qknorm_gqa.py)
- [benchmark/rmsnorm.py](benchmark/rmsnorm.py)
- [cpp_examples/chameleon.cc](cpp_examples/chameleon.cc)
- [cpp_examples/gated_mlp.cc](cpp_examples/gated_mlp.cc)
- [cpp_examples/group_query_attn_inc_decode.cc](cpp_examples/group_query_attn_inc_decode.cc)
- [cpp_examples/group_query_attn_prefill.cc](cpp_examples/group_query_attn_prefill.cc)
- [cpp_examples/lora.cc](cpp_examples/lora.cc)
- [cpp_examples/mlp.cc](cpp_examples/mlp.cc)
- [cpp_examples/moe.cc](cpp_examples/moe.cc)
- [cpp_examples/multi_head_attn_inc_decode.cc](cpp_examples/multi_head_attn_inc_decode.cc)
- [cpp_examples/multi_head_attn_prefill.cc](cpp_examples/multi_head_attn_prefill.cc)
- [cpp_examples/multi_head_attn_spec_decode.cc](cpp_examples/multi_head_attn_spec_decode.cc)
- [cpp_examples/multi_query_attn_inc_decode.cc](cpp_examples/multi_query_attn_inc_decode.cc)
- [cpp_examples/multi_query_attn_prefill.cc](cpp_examples/multi_query_attn_prefill.cc)
- [cpp_examples/multi_query_attn_spec_decode.cc](cpp_examples/multi_query_attn_spec_decode.cc)
- [cpp_examples/rms.cc](cpp_examples/rms.cc)
- [demo/demo_chameleon_attn.py](demo/demo_chameleon_attn.py)
- [demo/demo_gated_mlp.py](demo/demo_gated_mlp.py)
- [demo/demo_group_query_attention.py](demo/demo_group_query_attention.py)
- [demo/demo_llama3-8b.py](demo/demo_llama3-8b.py)
- [demo/demo_lora.py](demo/demo_lora.py)
- [demo/pytorch/chameleon-7b.py](demo/pytorch/chameleon-7b.py)
- [demo/pytorch/llama3-8b.py](demo/pytorch/llama3-8b.py)
- [demo/reference_mugraphs/chameleon-7b.py](demo/reference_mugraphs/chameleon-7b.py)
- [demo/reference_mugraphs/chameleon.py](demo/reference_mugraphs/chameleon.py)
- [demo/reference_mugraphs/gated_mlp.py](demo/reference_mugraphs/gated_mlp.py)
- [demo/reference_mugraphs/group_query_attention.py](demo/reference_mugraphs/group_query_attention.py)
- [demo/reference_mugraphs/llama3-8b.py](demo/reference_mugraphs/llama3-8b.py)
- [demo/reference_mugraphs/lora.py](demo/reference_mugraphs/lora.py)
- [demo/reference_mugraphs/rms_norm.py](demo/reference_mugraphs/rms_norm.py)
- [src/kernel/input.cc](src/kernel/input.cc)

</details>



This document provides a comprehensive reference for all demonstration examples in the Mirage repository. The demos fall into two categories: **Persistent Kernel demos** that showcase end-to-end LLM inference with the megakernel architecture, and **Kernel-Level Graph demos** that demonstrate superoptimization and manual graph construction of specific computational patterns.

## Overview

Mirage provides two categories of demo examples:

### Persistent Kernel Demos
These demonstrate end-to-end LLM inference using the megakernel architecture, where a complete model is compiled into a single GPU kernel launch [README.md:12-14]().
- **Qwen3/Qwen2.5**: Compiles the Qwen model family into a megakernel using the `PersistentKernel` API [README.md:29-39]().
- **Llama3**: Demonstrates full transformer layer fusion, including attention and MLP blocks [demo/demo_llama3-8b.py:1-50]().
- **Speculative Decoding**: Implements promptlookup, lookahead, and Eagle3 strategies for faster token generation [README.md:62]().
- **Multi-GPU Execution**: Uses NVSHMEM for zero-overhead communication during inference, requiring `io_category="nvshmem_tensor"` for remote access [README.md:81-82]().

### Kernel-Level Graph Demos
Located in `demo/` and `demo/reference_mugraphs/`, these demonstrate the superoptimizer's ability to find optimized kernel implementations for specific tensor algebra patterns.
- **Group Query Attention (GQA)**: Superoptimizes attention mechanisms for large models like Llama-70B by searching for optimal micro-graphs [demo/demo_group_query_attention.py:17-18]().
- **LoRA Fusion**: Fuses low-rank adapter paths ($X \cdot A \cdot B$) with the main weight projection ($X \cdot W$) [demo/demo_lora.py:11-16]().
- **Gated MLP**: Fuses SiLU activation with dual matrix multiplications [demo/demo_gated_mlp.py:10-15]().
- **RMSNorm Fusion**: Demonstrates manual `TBGraph` construction to fuse normalization with following operations [demo/reference_mugraphs/rms_norm.py:16-24]().

## Persistent Kernel Workflow

The primary entry point for end-to-end demos is the `mi.PersistentKernel` class. This API allows users to define the high-level architecture which Mirage then compiles into a single persistent megakernel.

**Persistent Kernel System Mapping**

```mermaid
graph TB
    subgraph "Natural Language / User Space"
        UserScript["demo/qwen3/demo.py"]
        ModelArch["Qwen3-8B Architecture"]
        SpecDec["Speculative Decoding"]
    end
    
    subgraph "Code Entity Space (mirage.*)"
        PK["mi.PersistentKernel"]
        NewTensor["mpk.new_tensor()"]
        AttachInput["mpk.attach_input()"]
        RLayer["mpk.rmsnorm_linear_layer()"]
        ALayer["mpk.paged_attention_layer()"]
        Compile["mpk.compile()"]
    end
    
    UserScript -- "instantiates" --> PK
    ModelArch -- "defines layers via" --> RLayer
    ModelArch -- "defines layers via" --> ALayer
    SpecDec -- "passed to" --> PK
    PK -- "allocates" --> NewTensor
    PK -- "wraps torch" --> AttachInput
    PK -- "generates task graph" --> Compile
```
Sources: [README.md:46-59](), [README.md:83-98](), [README.md:99-107]()

### Configuration and Profiling
Demos support a `--profiling` flag which generates a timeline visualization of every task (RMSNorm, MatMul, Attention) within the megakernel execution [README.md:41-43](). The megakernel requires meta tensors like `step` (decoding step tracker) and `tokens` (stores prompts and generated tokens) [README.md:61-62]().

## Kernel-Level Graph Demos

These demos showcase Mirage's ability to optimize specific tensor algebra patterns using `KNGraph` (Kernel Graph) and `TBGraph` (Threadblock Graph).

### Group Query Attention (GQA)
Located at `demo/demo_group_query_attention.py`, this demo optimizes the attention pattern used in Llama-70B by searching for the best `muGraph` (micro-graph) implementation.

**GQA Superoptimization Logic**
```python
def optimize_llama_70B(checkpoint):
    graph = mi.new_kernel_graph()
    Q = graph.new_input(dims=(2, 256, 64), dtype=mi.float16)
    K = graph.new_input(dims=(2, 64, 4096), dtype=mi.float16)
    V = graph.new_input(dims=(2, 4096, 64), dtype=mi.float16)
    A = graph.matmul(Q, K)
    E = graph.exp(A)
    S = graph.reduction(E, 2)
    D = graph.div(E, S)
    O = graph.matmul(D, V)
    graph.mark_output(O)
    # The following line triggers the Mirage search engine
    best_graph = graph.superoptimize(config="attention") 
    return best_graph
```
Sources: [demo/demo_group_query_attention.py:6-18]()

### Gated MLP (SiLU Fusion)
The Gated MLP demo demonstrates the fusion of matrix multiplications with the SiLU activation function, a common bottleneck in transformer models.

**Gated MLP Implementation Flow**

```mermaid
graph LR
    subgraph "KNGraph (Kernel Level) [demo/demo_gated_mlp.py]"
        KN_X["X: Input"]
        KN_W1["W1: Weight"]
        KN_W2["W2: Weight"]
        KN_MatMul1["graph.matmul(X, W1)"]
        KN_MatMul2["graph.matmul(X, W2)"]
        KN_SiLU["graph.silu(O1)"]
        KN_Mul["graph.mul(O1, O2)"]
    end

    subgraph "TBGraph (Threadblock Level) [demo/reference_mugraphs/gated_mlp.py]"
        TB_MatMul1["tb_graph.matmul"]
        TB_MatMul2["tb_graph.matmul"]
        TB_SiLU["tb_graph.silu"]
        TB_Gating["tb_graph.mul"]
    end

    KN_SiLU -- "Superoptimized to" --> TB_SiLU
    KN_Mul -- "Fused into" --> TB_Gating
```
Sources: [demo/demo_gated_mlp.py:6-15](), [demo/reference_mugraphs/gated_mlp.py:22-27]()

## Reference muGraphs

Mirage includes a suite of reference `muGraph` implementations for common transformer components, located in `demo/reference_mugraphs/`. These serve as the "ground truth" or "best-known" implementations for the superoptimizer.

| Component | Implementation Detail | Source File |
|-----------|-----------------------|-------------|
| **RMSNorm** | Fuses reduction and division into one threadblock pass using `forloop_accum`. | [demo/reference_mugraphs/rms_norm.py:16-24]() |
| **Gated MLP** | Fuses two MatMuls and a SiLU activation into a single kernel using shared memory. | [demo/reference_mugraphs/gated_mlp.py:18-28]() |
| **LoRA** | Fuses $X \cdot W$ and $(X \cdot A) \cdot B$ into one kernel launch using `concat` transformations. | [demo/demo_lora.py:6-16](), [cpp_examples/lora.cc:60-65]() |
| **Chameleon** | Specialized attention for the Chameleon model architecture. | [cpp_examples/chameleon.cc:71-92]() |

## Architecture-Specific Examples

Mirage provides examples targeting specific GPU architectures.

### MatMul and Code Generation
The C++ examples demonstrate low-level control over graph construction and profiling.
- **Hopper/Blackwell**: The `target_cc` parameter in `mi.generate_cuda_program` (e.g., `target_cc=80` for Ampere, `target_cc=90` for Hopper) controls architecture-specific code generation, including TMA and WGMMA optimizations [demo/reference_mugraphs/rms_norm.py:33]().
- **C++ Search**: The `search::KernelGraphGenerator` class is used in C++ examples to trigger the superoptimization search from a reference graph [cpp_examples/rms.cc:68-70]().

## Performance Benchmarking Pattern

All demos follow a standardized benchmarking pattern to ensure accurate latency measurements:
1. **Warmup**: Executes 16 iterations to trigger JIT and cache warming [demo/reference_mugraphs/rms_norm.py:36-38]().
2. **Synchronization**: Calls `torch.cuda.synchronize()` to ensure the GPU is idle before timing [demo/reference_mugraphs/rms_norm.py:41]().
3. **Timing**: Uses `torch.cuda.Event` for high-resolution asynchronous timing [demo/reference_mugraphs/rms_norm.py:43-53]().
4. **Repetitions**: Typically runs 1000 iterations to calculate a stable mean latency [demo/reference_mugraphs/rms_norm.py:44-55]().

Sources: [demo/reference_mugraphs/rms_norm.py:35-57](), [demo/demo_group_query_attention.py:32-46](), [demo/demo_lora.py:25-38]()

---

# Page: Online Serving Engine

# Online Serving Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/gated_mlp.py](benchmark/gated_mlp.py)
- [benchmark/group_query_attention.py](benchmark/group_query_attention.py)
- [benchmark/lora.py](benchmark/lora.py)
- [benchmark/moe.py](benchmark/moe.py)
- [benchmark/multi_head_attention.py](benchmark/multi_head_attention.py)
- [benchmark/multi_query_attention.py](benchmark/multi_query_attention.py)
- [benchmark/norm_transformer.py](benchmark/norm_transformer.py)
- [benchmark/qknorm_gqa.py](benchmark/qknorm_gqa.py)
- [benchmark/rmsnorm.py](benchmark/rmsnorm.py)
- [demo/qwen3/demo.py](demo/qwen3/demo.py)
- [demo/qwen3/models/modeling_qwen3.py](demo/qwen3/models/modeling_qwen3.py)
- [include/mirage/kernel/task_register.h](include/mirage/kernel/task_register.h)
- [include/mirage/persistent_kernel/persistent_kernel.cuh](include/mirage/persistent_kernel/persistent_kernel.cuh)
- [include/mirage/persistent_kernel/runtime_header.h](include/mirage/persistent_kernel/runtime_header.h)
- [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh](include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh)
- [include/mirage/persistent_kernel/tma.cuh](include/mirage/persistent_kernel/tma.cuh)
- [python/mirage/mpk/__init__.py](python/mirage/mpk/__init__.py)
- [python/mirage/mpk/models/qwen3/builder.py](python/mirage/mpk/models/qwen3/builder.py)
- [python/mirage/mpk/models/utils.py](python/mirage/mpk/models/utils.py)
- [python/mirage/mpk/mpk.py](python/mirage/mpk/mpk.py)
- [python/mirage/mpk/persistent_kernel.py](python/mirage/mpk/persistent_kernel.py)
- [src/kernel/graph.cc](src/kernel/graph.cc)
- [src/kernel/runtime.cc](src/kernel/runtime.cc)
- [src/kernel/task_register.cc](src/kernel/task_register.cc)

</details>



The Online Serving Engine (`mirage.engine`) provides an OpenAI-compatible HTTP interface for high-performance LLM inference using the Mirage persistent kernel architecture. It leverages a multi-tier architecture consisting of an HTTP frontend, a request manager (`LLMEngine`), and a hardware-accelerated execution backend (`ModelRunner`).

## System Architecture

The serving engine is structured to bridge the gap between asynchronous HTTP requests and the synchronous, high-throughput execution of the Mirage Persistent Kernel (MPK).

### Serving Data Flow
The following diagram illustrates the lifecycle of a request from the REST API to the CUDA execution environment.

**Request Lifecycle and Code Entity Mapping**
```mermaid
graph TD
    subgraph "HTTP Frontend (FastAPI)"
        A["launch_server.py"] -- "POST /v1/chat/completions" --> B["chat_completions()"]
        B -- "Async Stream" --> C["_stream_bridge()"]
    end

    subgraph "Engine Layer (mirage.engine)"
        C -- "submit()" --> D["LLMEngine"]
        D -- "process_request()" --> E["TokenizerManager"]
        E -- "Tokens" --> F["ModelRunner"]
    end

    subgraph "MPK Backend (mirage.mpk)"
        F -- "execute()" --> G["OnlinePinnedRuntime"]
        G -- "Pinned Ring Buffer" --> H["PersistentKernel (CUDA)"]
    end

    H -- "Output Tokens" --> G
    G -- "Result" --> F
    F -- "Text" --> D
    D -- "Generator" --> C
```
**Sources:** `python/mirage/engine/launch_server.py`, `python/mirage/engine/__init__.py`

## Core Components

### 1. LLMEngine
The `LLMEngine` acts as the central coordinator for the serving stack. It manages the `TokenizerManager` for encoding/decoding and routes requests to the `ModelRunner`. It supports both blocking and streaming responses via Python generators.

### 2. ModelRunner
The `ModelRunner` is responsible for initializing the hardware-specific runtime and managing the model's state. It uses a `RunnerConfig` to define batching constraints and memory limits.

| Parameter | Description | File |
| :--- | :--- | :--- |
| `max_num_batched_requests` | Maximum concurrent sequences in a batch | [python/mirage/mpk/persistent_kernel.py:153]() |
| `max_num_batched_tokens` | Maximum tokens processed per iteration | [python/mirage/mpk/persistent_kernel.py:119]() |
| `max_seq_length` | Maximum context window per request | [python/mirage/mpk/persistent_kernel.py:34]() |
| `max_num_pages` | Capacity of the Paged KV-Cache | [python/mirage/mpk/persistent_kernel.py:16]() |

### 3. OnlinePinnedRuntime
To minimize CPU-GPU synchronization overhead, Mirage uses an `online_pinned` mode. This component manages a set of pinned memory ring buffers (`pinned_req_ready[]` and `pinned_comp_ready[]`) that allow the CPU to submit new requests and the GPU to return results without stopping the persistent kernel execution loop.

The initialization of these structures is handled in the `init_kernel` on the device [include/mirage/persistent_kernel/persistent_kernel.cuh:170-184]().

**Sources:** `python/mirage/engine/launch_server.py`, `include/mirage/persistent_kernel/persistent_kernel.cuh`, `python/mirage/mpk/persistent_kernel.py`

## OpenAI-Compatible API

The engine implements the OpenAI specification for `/v1/chat/completions` and `/v1/completions`.

### Server Launch
The server is launched via `mirage.engine.launch_server`. It initializes the `FastAPI` application and sets up the `LLMEngine` within the lifespan context.

```bash
python -m mirage.engine.launch_server \
    --model Qwen/Qwen3-8B \
    --max-num-batched-requests 4 \
    --port 8000
```

### Request Initialization
When a new request arrives, the system uses `init_request_resources` to prepare the necessary metadata for the MPK [python/mirage/mpk/persistent_kernel.py:97-102](). The persistent kernel itself is launched via `launch_persistent_kernel` [python/mirage/mpk/persistent_kernel.py:104-115]().

**Sources:** `python/mirage/engine/launch_server.py`, `python/mirage/mpk/persistent_kernel.py`

## Benchmarking and Profiling

Mirage includes dedicated tooling for measuring the performance of the serving engine and individual kernels under various loads.

### Serving Benchmark (`benchmark_serving.py`)
This tool measures three primary metrics using datasets like ShareGPT:
1.  **TTFT (Time To First Token):** Latency from request submission to the first generated chunk.
2.  **TPOT (Time Per Output Token):** Average latency between subsequent tokens.
3.  **Throughput:** Total tokens generated per second across all concurrent requests.

### Kernel Benchmarking
For lower-level optimization, Mirage provides benchmark scripts for specific operators. These scripts use `KNGraph` and `TBGraph` to define the operator and `graph.superoptimize()` to find the best implementation for the target backend.

| Operator | Benchmark Script | Key Operations |
| :--- | :--- | :--- |
| **Attention** | `multi_head_attention.py` | `matmul`, `softmax`, `paged_attention` [include/mirage/persistent_kernel/runtime_header.h:103-104]() |
| **Gated MLP** | `gated_mlp.py` | `matmul`, `silu`, `mul` [include/mirage/persistent_kernel/runtime_header.h:118-119]() |
| **MoE** | `moe.py` | `moe_linear_sm100`, `moe_topk_softmax` [include/mirage/persistent_kernel/runtime_header.h:138-144]() |
| **RMSNorm** | `rmsnorm.py` | `rms_norm_impl` [src/kernel/task_register.cc:118]() |

**Sources:** `benchmark/benchmark_serving.py`, `benchmark/multi_head_attention.py`, `benchmark/gated_mlp.py`, `benchmark/moe.py`, `include/mirage/persistent_kernel/runtime_header.h`, `src/kernel/task_register.cc`

## Runtime Execution and Task Management

The serving engine relies on the `TaskRegister` to map computational requirements to specific CUDA kernel implementations. For instance, the `register_embedding_task` handles token lookups using the `embedding_kernel` [src/kernel/task_register.cc:77-87]().

**Runtime Initialization Flow**
```mermaid
graph TD
    subgraph "Host (Python)"
        P1["PersistentKernel.init()"] -- "calls" --> C1["init_func (C++)"]
    end

    subgraph "Device (CUDA)"
        C1 -- "launches" --> IK["init_kernel"]
        IK -- "Zeroes" --> SC["config.step[]"]
        IK -- "Resets" --> RQ["config.request_ids[]"]
        IK -- "Populates" --> PQ["config.page_queue[]"]
    end

    subgraph "Execution Loop"
        PK["persistent_kernel"] -- "checks" --> GH["config.gpu_req_head"]
        GH -- "consumes" --> TD["TaskDesc"]
        TD -- "executes" --> ET["_execute_task()"]
    end
```

**Sources:** `include/mirage/persistent_kernel/persistent_kernel.cuh:143-187`, `python/mirage/mpk/persistent_kernel.py:29-95`, `src/kernel/task_register.cc:49-89`

---

# Page: DeepSeek V3 and MLA Models

# DeepSeek V3 and MLA Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/glm4_moe/demo.py](demo/glm4_moe/demo.py)
- [demo/glm4_moe/readme.md](demo/glm4_moe/readme.md)
- [include/mirage/persistent_kernel/tasks/blackwell/fp8_group_gemm_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/fp8_group_gemm_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/glm_moe_router_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/glm_moe_router_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/inkling_attention_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/inkling_attention_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/inkling_moe_router_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/inkling_moe_router_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/linear_fp8_1d2d_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/linear_fp8_1d2d_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/linear_fp8_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/linear_fp8_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_prefill_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_prefill_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_sm100_2sm.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_sm100_2sm.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh](include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/sm100_utils.cuh](include/mirage/persistent_kernel/tasks/blackwell/sm100_utils.cuh)
- [include/mirage/persistent_kernel/tasks/speculative_decoding/mtp_token_ops.cuh](include/mirage/persistent_kernel/tasks/speculative_decoding/mtp_token_ops.cuh)
- [tests/runtime_python/blackwell/sm100_linear_fp8/runtime_kernel_wrapper_sm100.cu](tests/runtime_python/blackwell/sm100_linear_fp8/runtime_kernel_wrapper_sm100.cu)
- [tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_mla_decode.cu](tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_mla_decode.cu)
- [tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_mla_prefill.cu](tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_mla_prefill.cu)
- [tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_sm100_mla.cu](tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_sm100_mla.cu)
- [tests/runtime_python/blackwell/sm100_mla/setup.py](tests/runtime_python/blackwell/sm100_mla/setup.py)
- [tests/runtime_python/blackwell/sm100_mla/test_mla_attention.py](tests/runtime_python/blackwell/sm100_mla/test_mla_attention.py)
- [tests/runtime_python/blackwell/sm100_mla/test_mla_mtp.py](tests/runtime_python/blackwell/sm100_mla/test_mla_mtp.py)

</details>



Mirage provides specialized support for the DeepSeek V3 architecture, focusing on the efficiency of **Multi-Latent Attention (MLA)**, **FP8 Mixed-Precision MoE**, and **Multi-Token Prediction (MTP)**. These optimizations are specifically tuned for the NVIDIA Blackwell (SM100) architecture, leveraging hardware features like `tcgen05` MMA instructions, Tensor Memory Accelerator (TMA), and warp-specialization.

## Multi-Latent Attention (MLA)

MLA is a core innovation in DeepSeek models that reduces KV cache memory footprint by compressing Key and Value vectors into a shared latent vector ($c_{kv}$) while maintaining a small decoupled RoPE-based Key ($k_{pe}$).

### Implementation Details
The MLA implementation in Mirage is split into three primary components: a prefill kernel, a gather task for cache management, and high-performance decode kernels.

1.  **MLA Prefill**: An Ampere-style `m16n8k16` MMA kernel using `cp.async` and online softmax. It handles one (head, query_block) pair per task and supports causal masking [include/mirage/persistent_kernel/tasks/blackwell/mla_prefill_sm100.cuh:16-19]().
2.  **MLA KV Cache Gather**: Gathers paged KV cache entries into a contiguous buffer for TMA-based access. It appends new $c_{latent}$ and $k_{pe}$ to the paged cache and flattens the sequence using vectorized `uint4` loads and ILP to maximize memory throughput [include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh:40-151]().
3.  **MLA Decode Kernel**: A warp-specialized kernel for Blackwell (SM100a) that uses a TMA/MMA pipeline. It performs QK and PV GEMMs using `tcgen05` instructions and split-KV parallelism [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh:16-203]().

### MLA Data Flow Diagram
This diagram shows the relationship between the paged cache management and the computational decode kernel.

**Title: MLA Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Metadata)"
        QO["qo_indptr_buffer_ptr"]
        PT["paged_kv_indices_buffer_ptr"]
    end

    subgraph "Code Entity Space (Kernels & Memory)"
        NEW_C["c_latent_new_ptr"]
        NEW_K["k_pe_new_ptr"]
        PAGED_MEM["paged_cache_ptr"]
        CONTIG_MEM["contiguous_kv_ptr"]
        
        GATHER["mla_kv_cache_gather_sm100_task_impl"]
        DECODE["mla_decode_sm100_task_impl"]
        
        GATHER -- "Step 1: Append" --> PAGED_MEM
        GATHER -- "Step 2: Flatten" --> CONTIG_MEM
        CONTIG_MEM -- "TMA Load" --> DECODE
        DECODE -- "tcgen05 MMA" --> OUTPUT["Oa (Output)"]
    end

    QO --> GATHER
    PT --> GATHER
    NEW_C --> GATHER
    NEW_K --> GATHER
```
Sources: [include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh:40-49](), [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh:56-66]()

## FP8 Quantization and MoE Kernels

DeepSeek V3 utilizes FP8 (E4M3) for weights and activations to improve throughput. Mirage implements block-scaled quantization and specialized MoE Group GEMMs.

### Per-Token Group Quantization
The kernel `per_token_group_quantize_fp8_task_impl` handles the conversion of BF16/FP32 tensors to FP8. It supports:
*   **UE8M0 Scaling**: Power-of-2 scaling for Blackwell compatibility, where the scale is encoded as a single byte `ue8m0` [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:33-37]().
*   **Group Reduction**: Uses `group_reduce_max` to find the scale factor per group of elements (typically 128) [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:24-31]().
*   **Source**: [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:48-163]()

### FP8 MoE Group GEMM
The MoE implementation handles the DeepSeek V3 configuration using a 2D work distribution strategy.
*   **Expert Parallelism**: Expert weights are processed in FP8 to reduce memory bandwidth requirements.
*   **Post-Processing**: The `mul_sum_add_sm100_task_impl` kernel performs the final expert reduction. It iterates through the `NUM_TOPK` expert outputs for each token, multiplies them by the routing `weight`, and accumulates the result into the output buffer, optionally adding a residual [include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh:25-49]().

| Parameter | Value (DS V3) | Code Reference |
| :--- | :--- | :--- |
| `NUM_EXPERTS` | 256 | [include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh:22]() |
| `NUM_TOPK` | 8 | [include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh:22]() |
| `BLOCK_K` | 128 | [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:75]() |

Sources: [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh](), [include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh]()

## Multi-Token Prediction (MTP)

DeepSeek V3 supports speculative decoding via Multi-Token Prediction (MTP). Mirage integrates this through a specialized MTP decode kernel that supports `Q_LEN > 1`.

### MTP Decode and Reduce
The MTP pipeline is split into two tasks:
1.  **mla_mtp_decode**: Performs attention for $Q_{len} \in [1, 4]$ (or up to 8). The KV latent is shared across all queries and loaded once into SMEM to save bandwidth. It uses `tcgen05` MMA and TMA for high efficiency [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:78-91]().
2.  **mla_mtp_reduce**: A separate reduction task that merges the partial results from the split-K tiles using coalesced reads and shared memory for LSE (Log-Sum-Exp) caching [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:21-23]().

**Title: MTP Multi-Query Data Flow**
```mermaid
graph LR
    subgraph "Query Context (MTP)"
        Q1["Query Token 1"]
        Q2["Query Token 2"]
        QN["Query Token N"]
    end

    subgraph "Mirage MTP Runtime"
        direction TB
        SMEM_KV["Shared KV (SMEM)"]
        K1["mla_mtp_decode_sm100_task_impl"]
        K2["mla_mtp_reduce"]
    end

    Q1 & Q2 & QN --> K1
    SMEM_KV --> K1
    K1 -- "Partial Sums" --> K2
    K2 --> FINAL_OUT["Merged Output"]
```
Sources: [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:16-23](), [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:79-91]()

## Multi-GPU Tensor Parallelism
Mirage's MLA kernels support Tensor Parallelism (TP) by allowing `local_num_heads` to be passed as a runtime parameter. This ensures that the per-rank head count is handled correctly without requiring padded buffers [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:91]().

Sources: [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:78-91]()

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/code-format.yml](.github/workflows/code-format.yml)
- [.github/workflows/gpu-tests.yml](.github/workflows/gpu-tests.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/cuda.cmake](cmake/cuda.cmake)
- [conda/mirage.yml](conda/mirage.yml)
- [python/cython_setup.py](python/cython_setup.py)
- [python/mirage/__init__.py](python/mirage/__init__.py)
- [python/mirage/threadblock.py](python/mirage/threadblock.py)
- [setup.py](setup.py)
- [src/threadblock/reduction.cc](src/threadblock/reduction.cc)

</details>



This document describes Mirage's multi-language build system, which compiles Rust verification libraries, C++/CUDA runtime components, and Cython Python extensions into a unified Python package. It covers the build architecture, component dependencies, build process, and development workflow.

For detailed information about the CI/CD pipeline and automated testing, see [CI/CD Pipeline](#6.2). For testing infrastructure documentation, see [Testing Infrastructure](#6.3).

## Build System Architecture

Mirage uses a hybrid build system that combines multiple build tools to handle its polyglot codebase:

```mermaid
graph TB
    subgraph "Build Orchestration"
        setup["setup.py<br/>Main build entry point"]
    end
    
    subgraph "Rust Components"
        cargo1["abstract_subexpr/<br/>Cargo.toml"]
        cargo2["formal_verifier/<br/>Cargo.toml"]
        rust_build["cargo build --release"]
        lib1["libabstract_subexpr.so"]
        lib2["libformal_verifier.so"]
    end
    
    subgraph "C++ Runtime"
        cmake["CMakeLists.txt"]
        cpp_src["src/**/*.cc<br/>src/**/*.cu"]
        make["make -j8"]
        runtime_lib["libmirage_runtime.so"]
    end
    
    subgraph "Python Extensions"
        cython_src["python/mirage/_cython/*.pyx"]
        config_cython["config_cython()"]
        cythonize["Cython.Build.cythonize"]
        ext_modules["Extension modules<br/>core.so"]
    end
    
    subgraph "Package Assembly"
        build_py["build_py command"]
        lib_dir["python/mirage/lib/"]
        package["mirage-project<br/>Python package"]
    end
    
    setup --> rust_build
    setup --> cmake
    setup --> config_cython
    
    cargo1 --> rust_build
    cargo2 --> rust_build
    rust_build --> lib1
    rust_build --> lib2
    
    cmake --> cpp_src
    cpp_src --> make
    make --> runtime_lib
    
    cython_src --> config_cython
    config_cython --> cythonize
    cythonize --> ext_modules
    
    lib1 --> build_py
    lib2 --> build_py
    runtime_lib --> config_cython
    ext_modules --> build_py
    build_py --> lib_dir
    lib_dir --> package
```

**Sources:** [setup.py:1-189](), [CMakeLists.txt:1-207]()

The build process is orchestrated by `setup.py`, which sequentially builds Rust libraries, compiles C++/CUDA code via CMake, generates Cython extensions, and assembles the final Python package.

## Component Build Details

### Rust Components

Mirage includes Rust libraries for verification and symbolic expression handling. The build process automatically detects or installs the Rust toolchain using `rustup` [setup.py:149-161]().

| Component | Purpose | Build Target Directory |
|-----------|---------|------------------------|
| `abstract_subexpr` | Abstract expression manipulation | `build/abstract_subexpr` |
| `formal_verifier` | Formal verification for graph equivalence | `build/formal_verifier` |

**Sources:** [setup.py:170-189](), [CMakeLists.txt:157-178]()

### C++ Runtime Library

The C++ runtime (`libmirage_runtime.so`) is built using CMake and contains the core graph data structures and CUDA kernel implementations [CMakeLists.txt:121-122]().

The CMake configuration manages several critical backend flags based on `config.cmake`:
- `MIRAGE_BACKEND_USE_CUDA`: Enabled if `USE_CUDA` is ON [CMakeLists.txt:185]().
- `MIRAGE_BACKEND_USE_NKI`: Enabled if `USE_NKI` is ON (for AWS Trainium) [CMakeLists.txt:190]().
- `MIRAGE_USE_FORMAL_VERIFIER`: Enabled if formal verification is required [CMakeLists.txt:195]().

**Sources:** [CMakeLists.txt:184-197](), [setup.py:57-81]()

### Cython Extensions

Cython extensions bridge C++ and Python. The `config_cython()` function in `setup.py` generates extensions for all `.pyx` files in `python/mirage/_cython` [setup.py:83-145]().

```mermaid
graph LR
    pyx["*.pyx files"]
    config["config_cython()"]
    ext["Extension objects"]
    cythonize["cythonize()"]
    cpp["Generated core.cpp"]
    compile["C++ compiler"]
    so["mirage.core.so"]
    
    pyx --> config
    config --> ext
    ext --> cythonize
    cythonize --> cpp
    cpp --> compile
    compile --> so
```

**Sources:** [setup.py:92-142](), [python/cython_setup.py:29-55]()

## Build Process Flow

The complete build sequence involves native compilation followed by Python package assembly:

1.  **Environment Setup**: Detects `nvcc`, `gcc`, and `g++` paths [setup.py:36-48]().
2.  **Rust Build**: Executes `cargo build --release` for `abstract_subexpr` and `formal_verifier` [setup.py:170-189]().
3.  **C++ Build**: CMake configures the project and builds `mirage_runtime` [CMakeLists.txt:121-198]().
4.  **Cython Build**: `cythonize` transforms `.pyx` into C++ and compiles them into shared objects linked against `libmirage_runtime.so`, `libz3.so`, and the Rust libraries [setup.py:110-121]().

**Sources:** [setup.py:147-189](), [CMakeLists.txt:1-207]()

## Native Library Loading

At runtime, Mirage uses a discovery mechanism in `python/mirage/__init__.py` to locate and preload native libraries.

```mermaid
graph TD
    init["python/mirage/__init__.py"]
    find["_find_native_lib()"]
    bundled["Check python/mirage/lib/"]
    editable["Check build/XXX/release/"]
    preload["preload_so()"]
    ctypes["ctypes.CDLL()"]
    
    init --> find
    find --> bundled
    bundled -- "Not Found" --> editable
    bundled -- "Found" --> preload
    editable -- "Found" --> preload
    preload --> ctypes
```

**Sources:** [python/mirage/__init__.py:5-37]()

The system preloads `libz3.so`, `libabstract_subexpr.so`, and `libformal_verifier.so` before importing the Cythonized `core` module to ensure all symbols are resolved [python/mirage/__init__.py:11-37]().

## Development Workflow

### Editable Installation
For development, Mirage is typically installed in editable mode:
```bash
pip install -e .
```
The build system respects the `--inplace` flag to place Cython extensions correctly for development [setup.py:27-32]().

### Build Configuration
Developers can toggle backends and features by modifying `config.cmake`. The `setup.py` script parses this file to set appropriate compiler macros [setup.py:57-81]().

### Source Code Organization
The codebase is organized into logical components:
- `src/`: C++ and CUDA implementations for the runtime and transpiler [CMakeLists.txt:31-47]().
- `python/mirage/`: Python API and Cython wrappers [setup.py:92]().
- `include/`: Header files for the C++ runtime [CMakeLists.txt:22]().
- `deps/`: External dependencies including `cutlass`, `json`, and `z3` [CMakeLists.txt:90-110]().

**Sources:** [CMakeLists.txt:1-207](), [setup.py:57-81]()

## Troubleshooting Common Build Issues

-   **Missing Rust**: `setup.py` will attempt to install Rust via `rustup` if `cargo` is not found [setup.py:149-161]().
-   **Z3 Location**: The build system looks for Z3 headers and libraries in the path provided by the `z3` Python package [setup.py:50-51](), [setup.py:107]().
-   **CUDA Architectures**: CMake is configured to target architectures `75;80;86;89;90` by default [CMakeLists.txt:28]().
-   **Separable Compilation**: Note that `CUDA_SEPARABLE_COMPILATION` is explicitly avoided to maintain compatibility with Cython's installation process [CMakeLists.txt:123-130]().

**Sources:** [setup.py:149-161](), [CMakeLists.txt:28-130]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/helpers/install_dependencies.sh](.github/workflows/helpers/install_dependencies.sh)
- [.github/workflows/helpers/install_dependencies_manylinux.sh](.github/workflows/helpers/install_dependencies_manylinux.sh)
- [.github/workflows/release-wheels.yml](.github/workflows/release-wheels.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/cuda.cmake](cmake/cuda.cmake)
- [pyproject.toml](pyproject.toml)
- [python/cython_setup.py](python/cython_setup.py)
- [python/mirage/__init__.py](python/mirage/__init__.py)
- [python/mirage/threadblock.py](python/mirage/threadblock.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/search/abstract_expr/abstract_subexpr/Cargo.lock](src/search/abstract_expr/abstract_subexpr/Cargo.lock)
- [src/search/verification/formal_verifier_equiv/Cargo.lock](src/search/verification/formal_verifier_equiv/Cargo.lock)
- [src/threadblock/reduction.cc](src/threadblock/reduction.cc)
- [tests/python/test_packaging.py](tests/python/test_packaging.py)

</details>



This document describes Mirage's multi-language build system, which orchestrates compilation of Rust components, C++ runtime libraries, and Python extensions. It covers the dependency requirements, build configuration, and the complete build process from source to installable package.

For information about CI/CD automation and deployment workflows, see [CI/CD Pipeline](6.2). For testing procedures and validation scripts, see [Testing Infrastructure](6.3).

## Overview and Architecture

Mirage employs a complex, multi-stage build system that integrates three distinct compilation pipelines: Rust (for formal verification components), C++ with CUDA (for runtime libraries), and Cython (for Python bindings). The build is orchestrated by Python's `setuptools` through [setup.py:1-189]() and uses CMake for C++ compilation [CMakeLists.txt:1-182]().

The system is designed to handle different hardware backends (CUDA or NKI) and manages dependencies like Z3 and CUTLASS internally during the build process.

### Build Entity Map

The following diagram bridges the high-level build stages with the specific code entities and output artifacts.

```mermaid
graph TB
    subgraph "Build Entry Point"
        Setup["setup.py"]
        PyProjectToml["pyproject.toml"]
        Requirements["requirements.txt"]
    end
    
    subgraph "Rust Build"
        CargoAbstract["cargo build abstract_subexpr"]
        CargoVerifier["cargo build formal_verifier"]
        AbstractSO["libabstract_subexpr.so"]
        VerifierSO["libformal_verifier.so"]
    end
    
    subgraph "C++ Build"
        CMake["cmake .. -DUSE_CUDA=ON"]
        Make["make mirage_runtime"]
        RuntimeSO["libmirage_runtime.so"]
    end
    
    subgraph "Python Extensions"
        ConfigCython["config_cython()"]
        CythonBuild["cythonize python/mirage/_cython/*.pyx"]
        CoreExt["mirage.core.so"]
    end
    
    subgraph "Package Assembly"
        BuildPy["build_py command"]
        CopyLibs["Copy .so to python/mirage/lib/"]
        Wheel["mirage_project.whl"]
    end
    
    Setup --> CargoAbstract
    Setup --> CargoVerifier
    CargoAbstract --> AbstractSO
    CargoVerifier --> VerifierSO
    
    AbstractSO --> CMake
    VerifierSO --> CMake
    CMake --> Make
    Make --> RuntimeSO
    
    RuntimeSO --> ConfigCython
    AbstractSO --> ConfigCython
    VerifierSO --> ConfigCython
    ConfigCython --> CythonBuild
    CythonBuild --> CoreExt
    
    CoreExt --> BuildPy
    AbstractSO --> BuildPy
    VerifierSO --> BuildPy
    BuildPy --> CopyLibs
    CopyLibs --> Wheel
    
    PyProjectToml -.defines build-requires.-> Setup
    Requirements -.runtime deps.-> Setup
```

**Build Execution Flow**: The build process begins with `setup.py`, which checks for Rust installation [setup.py:148-161](), builds two Rust libraries via Cargo [setup.py:169-189](), configures the C++ build with CMake (passing paths to the Rust libraries), compiles the C++ runtime [CMakeLists.txt:121](), generates Cython extensions [setup.py:83-145](), and finally assembles the package with native libraries bundled in `python/mirage/lib/`.

**Sources**: [setup.py:1-189](), [pyproject.toml:1-14](), [CMakeLists.txt:1-204](), [requirements.txt:1-15]()

## Dependency Categories

Mirage's dependencies span multiple categories, each serving distinct purposes in the compilation and runtime environments.

### Build-Time Dependencies

| Dependency | Version Requirement | Purpose |
|------------|-------------------|---------|
| setuptools | ≥49.4.0 | Python package distribution [pyproject.toml:3]() |
| cmake | ≥3.24 | C++ build system configuration [requirements.txt:1]() |
| cython | ≥0.28 | Compile Python extensions from .pyx files [requirements.txt:2]() |
| z3-solver | 4.16.0.0 | SMT solver for formal verification [requirements.txt:3]() |
| cargo/rustc | Latest stable | Rust component compilation [setup.py:148-161]() |

**Sources**: [pyproject.toml:2-13](), [requirements.txt:1-4](), [setup.py:148-161]()

### Runtime and Environment Dependencies

| Dependency | Purpose | Required By |
|------------|---------|-------------|
| CUDA Toolkit | GPU kernel execution | `mirage_runtime` [CMakeLists.txt:75-87]() |
| CUTLASS | GEMM/Attention templates | `mirage_runtime` [CMakeLists.txt:89-92]() |
| nlohmann_json | JSON serialization | `mirage_runtime` [CMakeLists.txt:110-111]() |
| torch | Tensor operations | Python API [requirements.txt:4]() |
| Z3 | Formal verification | `mirage_runtime` [CMakeLists.txt:96-108]() |

**Sources**: [CMakeLists.txt:89-111](), [requirements.txt:1-15]()

### System-Level Dependencies Mapping

The following diagram maps system-level requirements to the internal components that consume them, highlighting the specific `libz3` pinning logic used in the build scripts.

```mermaid
graph LR
    subgraph "External Toolchains"
        NVCC["nvcc (CUDA 12.x)"]
        RustToolchain["rustc/cargo"]
        Z3Solver["z3-solver==4.16.0.0"]
    end
    
    subgraph "Mirage Components"
        MIR_RUN["mirage_runtime (C++)"]
        ABS_SUB["abstract_subexpr (Rust)"]
        FORM_VER["formal_verifier (Rust)"]
        CY_CORE["mirage.core (Cython)"]
    end
    
    NVCC --> MIR_RUN
    NVCC --> CY_CORE
    RustToolchain --> ABS_SUB
    RustToolchain --> FORM_VER
    Z3Solver -- "libz3.so SONAME" --> MIR_RUN
    Z3Solver -- "libz3.so SONAME" --> CY_CORE
    
    ABS_SUB --> MIR_RUN
    FORM_VER --> MIR_RUN
    MIR_RUN --> CY_CORE
```

**Sources**: [.github/workflows/helpers/install_dependencies.sh:54-78](), [setup.py:36-50](), [CMakeLists.txt:75-87]()

## Rust Component Build

Mirage includes two Rust libraries that must be built before the C++ compilation phase: `abstract_subexpr` and `formal_verifier`. Both utilize the `egg` library for e-graph manipulation [src/search/verification/formal_verifier_equiv/Cargo.lock:51-69]().

### Abstract Expression Library
Located at `src/search/abstract_expr/abstract_subexpr`, this component provides symbolic expression manipulation for the superoptimizer. It is compiled into a shared library using Cargo [setup.py:169-178]().

### Formal Verifier Library
Located at `src/search/verification/formal_verifier_equiv`, this component implements equivalence checking for graph transformations. It depends on `egg`, `pyo3`, and `ordered-float` [src/search/verification/formal_verifier_equiv/Cargo.lock:93-100]().

**Sources**: [setup.py:169-189](), [src/search/verification/formal_verifier_equiv/Cargo.lock:1-100]()

## C++ Runtime Build with CMake

The C++ runtime library (`mirage_runtime`) is the central engine of the project [CMakeLists.txt:121]().

### Configuration and Backend Selection
CMake handles the configuration of backends through `USE_CUDA` and `USE_NKI` flags [CMakeLists.txt:12-17]().

**Key Features**:
- **CUDA Architecture**: Targets architectures 75, 80, 86, 89, and 90 by default [CMakeLists.txt:28]().
- **Dependency Linking**: Links against `nlohmann_json`, `z3`, and the compiled Rust libraries [CMakeLists.txt:108-114]().
- **Compile Definitions**: Sets `MIRAGE_BACKEND_USE_CUDA` and `MIRAGE_FINGERPRINT_USE_CUDA` when CUDA is enabled [CMakeLists.txt:184-187]().

**Sources**: [CMakeLists.txt:1-204](), [cmake/cuda.cmake:1-80]()

## Cython Compilation

Cython compiles `.pyx` files from `python/mirage/_cython/` into C++ extensions that provide the Python API for Mirage's C++ core [setup.py:92-99]().

### Extension Configuration
The `config_cython()` function [setup.py:83-145]() discovers `.pyx` files and creates `Extension` objects:

- **Include Dirs**: Includes project `include`, CUTLASS, JSON, and Rust build directories [setup.py:100-109]().
- **Libraries**: Links `mirage_runtime`, CUDA libraries (`cudart`, `cuda`), `z3`, `gomp`, and the Rust libraries [setup.py:110-121]().
- **RPath**: Sets `$ORIGIN/lib` and relative paths to Rust release directories to ensure libraries are found at runtime [setup.py:135-137]().

**Sources**: [setup.py:83-145](), [python/cython_setup.py:29-55]()

## Package Assembly and Runtime Discovery

### Runtime Library Discovery
At runtime, `python/mirage/__init__.py` handles the loading of these native libraries [python/mirage/__init__.py:1-38]().

1. **`preload_so`**: Uses `ctypes.CDLL` to load Z3 and Rust libraries into the process [python/mirage/__init__.py:5-13]().
2. **`_find_native_lib`**: Checks for libraries in the bundled location (for installed packages) or the build directory (for editable installs) [python/mirage/__init__.py:18-32]().

### Wheel Generation and Repair
For distribution, Mirage uses `auditwheel` to bundle shared libraries into the wheel [ .github/workflows/release-wheels.yml:63-84]().

- **SONAME Resolution**: The build script derives the real `libz3.so` SONAME at install time to avoid hard-coding version drifts [.github/workflows/helpers/install_dependencies.sh:59-75]().
- **Manylinux Support**: Uses `manylinux_2_28` containers to ensure compatibility across Linux distributions [.github/workflows/release-wheels.yml:21-22]().

**Sources**: [python/mirage/__init__.py:1-38](), [.github/workflows/release-wheels.yml:1-150](), [.github/workflows/helpers/install_dependencies.sh:1-98]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/code-format.yml](.github/workflows/code-format.yml)
- [.github/workflows/gpu-tests.yml](.github/workflows/gpu-tests.yml)
- [.github/workflows/helpers/build_mirage_from_source.sh](.github/workflows/helpers/build_mirage_from_source.sh)
- [.github/workflows/helpers/install_dependencies.sh](.github/workflows/helpers/install_dependencies.sh)
- [.github/workflows/helpers/install_dependencies_manylinux.sh](.github/workflows/helpers/install_dependencies_manylinux.sh)
- [.github/workflows/helpers/set_env.sh](.github/workflows/helpers/set_env.sh)
- [.github/workflows/pypi-deploy.yml](.github/workflows/pypi-deploy.yml)
- [.github/workflows/release-wheels.yml](.github/workflows/release-wheels.yml)
- [.github/workflows/shell-check.yml](.github/workflows/shell-check.yml)
- [conda/mirage.yml](conda/mirage.yml)
- [docker-build/Dockerfile](docker-build/Dockerfile)
- [docker-build/build_wheel.sh](docker-build/build_wheel.sh)
- [docker/run_docker.sh](docker/run_docker.sh)
- [requirements.txt](requirements.txt)
- [tests/ci-tests/run_python_tests.sh](tests/ci-tests/run_python_tests.sh)

</details>



## Purpose and Scope

This document describes Mirage's continuous integration and continuous deployment (CI/CD) infrastructure, which validates code quality, ensures successful compilation across platforms, runs performance tests on GPU hardware, and automates PyPI package deployment. The CI/CD system is implemented using GitHub Actions with workflows that execute on pull requests, pushes to main/mpk, or manual dispatch.

For information about the build system itself (CMake, Rust, Cython compilation), see [Build System and Dependencies](6.1). For testing infrastructure and test suites, see [Testing Infrastructure](6.3).

---

## CI/CD Architecture Overview

Mirage employs a multi-stage CI/CD pipeline that ensures code quality before merge and validates performance after merge. The pipeline consists of independent workflows that can run in parallel, with strategic concurrency controls to prevent resource contention.

```mermaid
graph TB
    subgraph "Pre-Merge Validation"
        PR["Pull Request"]
        Format["code-format.yml<br/>Clang Format Check"]
        Shell["shell-check.yml<br/>ShellCheck"]
        Build["build-test.yml<br/>Ubuntu Build + Import Test"]
    end
    
    subgraph "Post-Merge Validation"
        Main["Push to mpk/main"]
        GPU["gpu-tests.yml<br/>NVIDIA GPU Performance Tests"]
        BuildMain["build-test.yml<br/>Main Branch Build"]
    end
    
    subgraph "Deployment"
        Manual["workflow_dispatch<br/>Manual Trigger"]
        Deploy["pypi-deploy.yml<br/>PyPI Publishing"]
        TestPyPI["Test PyPI"]
        ProdPyPI["Production PyPI"]
        GitTag["Git Version Tag"]
    end
    
    subgraph "Concurrency Control"
        BuildGroup["build-$head_ref"]
        GPUGroup["gpu-ci-$run_id"]
    end
    
    PR --> Format
    PR --> Shell
    PR --> Build
    
    Main --> GPU
    Main --> BuildMain
    
    Manual --> Deploy
    Deploy --> TestPyPI
    Deploy --> ProdPyPI
    ProdPyPI --> GitTag
    
    Build -.cancel-in-progress.-> BuildGroup
    GPU -.cancel-in-progress.-> GPUGroup
    
    Format -.Pass.-> Build
    Shell -.Pass.-> Build
```

**Diagram: CI/CD Workflow Architecture**

The pipeline implements three validation layers:

1.  **Code Quality Layer**: Runs on every push/PR with `clang-format` and `ShellCheck`.
2.  **Build Validation Layer**: Compiles entire project on Ubuntu 22.04 with CUDA 12.1.1.
3.  **Performance Validation Layer**: Executes on real NVIDIA GPU hardware (currently migrating to self-hosted B200 runners for Qwen3).
4.  **Deployment Layer**: Manual workflow for publishing to PyPI with automatic versioning.

**Sources:** [.github/workflows/build-test.yml:1-54](), [.github/workflows/code-format.yml:1-24](), [.github/workflows/shell-check.yml:1-14](), [.github/workflows/gpu-tests.yml:1-55](), [.github/workflows/pypi-deploy.yml:1-69]()

---

## Build Test Workflow

The `build-test.yml` workflow validates that Mirage compiles successfully from source and can be imported as a Python module. This workflow runs on Ubuntu 22.04 with a 10-hour timeout to accommodate complex builds.

### Workflow Configuration

| Property | Value |
| :--- | :--- |
| Workflow File | `.github/workflows/build-test.yml` |
| Triggers | `pull_request`, `push` to `mpk`, `workflow_dispatch` |
| Runner | `ubuntu-22.04` |
| Timeout | 600 minutes |
| CUDA Version | 12.1.1 |
| Concurrency Group | `build-${{ github.head_ref \|\| github.run_id }}` |

The concurrency control ensures only one build runs per PR head ref, canceling in-progress builds when new commits are pushed [.github/workflows/build-test.yml:10-12]().

### Build Pipeline Stages

```mermaid
graph LR
    Checkout["Checkout Repository<br/>actions/checkout@v4<br/>with submodules"]
    FreeSpace["Free Space on Runner<br/>free_space_on_runner.sh"]
    InstallCUDA["Install CUDA<br/>Jimver/cuda-toolkit@v0.2.16<br/>CUDA 12.1.1"]
    InstallDeps["Install Dependencies<br/>install_dependencies.sh"]
    CheckZ3["Check Z3 Library Path<br/>find /usr -name libz3.so*"]
    BuildMirage["Build Mirage from Source<br/>build_mirage_from_source.sh"]
    TestImport["Test Mirage Import<br/>python -c 'import mirage'"]
    
    Checkout --> FreeSpace
    FreeSpace --> InstallCUDA
    InstallCUDA --> InstallDeps
    InstallDeps --> CheckZ3
    CheckZ3 --> BuildMirage
    BuildMirage --> TestImport
```

**Diagram: Build Test Workflow Execution Flow**

**Sources:** [.github/workflows/build-test.yml:19-54]()

### Key Build Steps

#### 1. Repository Checkout
The workflow checks out the repository with recursive submodule initialization [.github/workflows/build-test.yml:20-23]().

#### 2. Disk Space Management
GitHub Actions runners have limited disk space. The `free_space_on_runner.sh` script is executed to remove unnecessary system packages to accommodate the build artifacts [.github/workflows/build-test.yml:25-26]().

#### 3. CUDA Toolkit Installation
Installs CUDA 12.1.1 using the `Jimver/cuda-toolkit` action [.github/workflows/build-test.yml:28-33](). The action outputs `CUDA_PATH` used by subsequent build steps [.github/workflows/build-test.yml:45]().

#### 4. Dependency Installation
The `install_dependencies.sh` script installs system dependencies, Python packages, and configures the environment. Key components include:
*   **Z3 Solver**: Installed via `apt-get` and symlinked to enforce version 4.16 compatibility [.github/workflows/helpers/install_dependencies.sh:18-22](). The script derives the `SONAME` of the `z3-solver` pip package at runtime to ensure the dynamic loader resolves it correctly [.github/workflows/helpers/install_dependencies.sh:58-75]().
*   **CMake**: Installs version 3.27.0 [.github/workflows/helpers/install_dependencies.sh:24-28]().
*   **PyTorch**: Installs versions matching the target CUDA version (mapping `cu121` to `cu124` for compatibility where needed) [.github/workflows/helpers/install_dependencies.sh:32-43]().
*   **Rust**: Installed via `rustup` for compiling the `abstract_subexpr` search components [.github/workflows/helpers/install_dependencies.sh:89-94]().

#### 5. Mirage Compilation
The `build_mirage_from_source.sh` script executes the build [.github/workflows/helpers/build_mirage_from_source.sh:1-43]():
*   Detects `CUDA_PATH` from environment or default `/usr/local/cuda` [.github/workflows/helpers/build_mirage_from_source.sh:14-19]().
*   Sources `set_env.sh` to configure `CUDACXX`, `Z3_LIB_PATH`, and `Z3_INCLUDE_PATH` [.github/workflows/helpers/build_mirage_from_source.sh:23]().
*   Runs `cmake` passing `Z3_CXX_INCLUDE_DIRS` and `Z3_LIBRARIES` [.github/workflows/helpers/build_mirage_from_source.sh:30-34]().
*   Executes `make -j$(nproc)` [.github/workflows/helpers/build_mirage_from_source.sh:37]().
*   Installs the Python package in editable mode using `pip install -e .` [.github/workflows/helpers/build_mirage_from_source.sh:43]().

**Sources:** [.github/workflows/build-test.yml:1-54](), [.github/workflows/helpers/install_dependencies.sh:1-98](), [.github/workflows/helpers/build_mirage_from_source.sh:1-43]()

---

## Code Quality Workflows

### Clang Format Check
The `code-format.yml` workflow validates C++ code formatting using `clang-format` version 15 [.github/workflows/code-format.yml:1-28](). It checks `src`, `include`, `tests`, and `python` directories, excluding protocol buffer files [.github/workflows/code-format.yml:12-20]().

### Shell Script Validation
The `shell-check.yml` workflow validates shell script syntax using `ShellCheck` [.github/workflows/shell-check.yml:1-14](). It ignores third-party dependencies in `./deps/` and fails on errors [.github/workflows/shell-check.yml:11-14]().

**Sources:** [.github/workflows/code-format.yml:1-28](), [.github/workflows/shell-check.yml:1-14]()

---

## GPU Testing Workflow

The `gpu-tests.yml` workflow executes performance tests on actual NVIDIA GPU hardware. Note that as of April 2026, the `gpu-nvidia` cloud runner is unavailable, and CI for newer models like Qwen3 has migrated to self-hosted B200 runners [.github/workflows/gpu-tests.yml:1-4]().

### GPU Test Execution Flow

```mermaid
graph TB
    SetPath["Set PATH<br/>Add CUDA, OpenMPI, conda bins"]
    Checkout["Checkout Repository<br/>with submodules"]
    CondaSetup["Install conda and dependencies<br/>setup-miniconda@v3<br/>environment: mirage"]
    InstallDeps["Install Dependencies<br/>install_dependencies.sh"]
    BuildMirage["Build Mirage from Source<br/>build_mirage_from_source.sh"]
    RunTests["Run Performance Tests<br/>run_python_tests.sh"]
    ClearCache["Clear Cache<br/>rm -rf ~/.cache"]
    
    SetPath --> Checkout
    Checkout --> CondaSetup
    CondaSetup --> InstallDeps
    InstallDeps --> BuildMirage
    BuildMirage --> RunTests
    RunTests --> ClearCache
```

**Diagram: GPU Test Workflow Stages**

### Performance Validation Logic
The script `run_python_tests.sh` handles the execution and validation [.tests/ci-tests/run_python_tests.sh:1-97]():
1.  **Environment Setup**: Exports `MIRAGE_HOME` and `BUILD_FOLDER` [.tests/ci-tests/run_python_tests.sh:5-8]().
2.  **Rust Build**: Compiles `abstract_subexpr` using `cargo build --release` [.tests/ci-tests/run_python_tests.sh:13-16]().
3.  **Baseline Test**: Runs `demo.py` with `--disable-mirage` to establish a baseline latency [.tests/ci-tests/run_python_tests.sh:52]().
4.  **Optimized Test**: Runs `demo.py` with Mirage enabled [.tests/ci-tests/run_python_tests.sh:61]().
5.  **Validation**: 
    *   Compares output responses (`RESPONSE_BEFORE` vs `RESPONSE_AFTER`) to ensure identical content [.tests/ci-tests/run_python_tests.sh:64-68]().
    *   Compares latency to ensure no performance regressions [.tests/ci-tests/run_python_tests.sh:71-80]().
    *   Calculates and reports the percentage improvement [.tests/ci-tests/run_python_tests.sh:83-86]().

**Sources:** [.github/workflows/gpu-tests.yml:1-58](), [.tests/ci-tests/run_python_tests.sh:1-97]()

---

## PyPI Deployment Workflow

The `pypi-deploy.yml` workflow builds source distributions and publishes packages to PyPI.

### Build and Publish Steps
1.  **Environment Setup**: Installs CUDA 12.1.1 and dependencies [.github/workflows/pypi-deploy.yml:31-41]().
2.  **Source Distribution**: Builds the sdist using `python -m build --sdist` [.github/workflows/pypi-deploy.yml:45]().
3.  **Conditional Publish**:
    *   If `DEPLOY_TO_TEST_PYPI` is `true`, publishes to Test PyPI [.github/workflows/pypi-deploy.yml:48-51]().
    *   Otherwise, publishes to Production PyPI [.github/workflows/pypi-deploy.yml:53-55]().
4.  **Versioning and Tagging**:
    *   Extracts version from `python/mirage/version.py` [.github/workflows/pypi-deploy.yml:60]().
    *   Creates a Git tag matching the version using `mathieudutour/github-tag-action` [.github/workflows/pypi-deploy.yml:64-69]().

### Wheel Generation (Docker)
For binary distributions, the `docker-build/build_wheel.sh` script is used within a container to build wheels for multiple Python and CUDA versions [.docker-build/build_wheel.sh:1-31](). It iterates through CUDA 12.2 and 11.8, and Python versions 3.8 through 3.12, renaming wheels to include CUDA tags (e.g., `+cu122`) [.docker-build/build_wheel.sh:6-24]().

**Sources:** [.github/workflows/pypi-deploy.yml:1-69](), [.docker-build/build_wheel.sh:1-31]()

---

## Dependency Management

The CI system manages dependencies through several files:
*   **requirements.txt**: Lists core Python dependencies like `z3-solver`, `torch`, `transformers`, and `fastapi` [requirements.txt:1-14]().
*   **conda/mirage.yml**: Defines the Conda environment used in GPU tests, specifying Python 3.11 and PyTorch 2.6.0 with CUDA 11.8 [conda/mirage.yml:1-32]().
*   **install_dependencies.sh**: Handles system-level `apt` packages (Boost, Z3, cuDNN) and complex Python installs like PyTorch with specific CUDA indices [.github/workflows/helpers/install_dependencies.sh:15-88]().

**Sources:** [requirements.txt:1-14](), [conda/mirage.yml:1-32](), [.github/workflows/helpers/install_dependencies.sh:1-98]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/add-mpk-task/SKILL.md](.claude/skills/add-mpk-task/SKILL.md)
- [.claude/skills/test-mode/SKILL.md](.claude/skills/test-mode/SKILL.md)
- [.github/runs-on.yml](.github/runs-on.yml)
- [.github/workflows/ci-tests-qwen3.yml](.github/workflows/ci-tests-qwen3.yml)
- [python/mirage/mpk/profiler_persistent.py](python/mirage/mpk/profiler_persistent.py)
- [scripts/find_idle_gpus.sh](scripts/find_idle_gpus.sh)
- [scripts/parse_profile.py](scripts/parse_profile.py)
- [tests/ci-tests/perf_comparison.py](tests/ci-tests/perf_comparison.py)
- [tests/ci-tests/qwen2.5/demo.py](tests/ci-tests/qwen2.5/demo.py)
- [tests/ci-tests/qwen2.5/mirage_cached_mugraphs_64644b2e7bbffb94.json](tests/ci-tests/qwen2.5/mirage_cached_mugraphs_64644b2e7bbffb94.json)
- [tests/ci-tests/qwen2.5/mirage_cached_mugraphs_647dd41aeaf656b4.json](tests/ci-tests/qwen2.5/mirage_cached_mugraphs_647dd41aeaf656b4.json)
- [tests/ci-tests/qwen2.5/mirage_cached_mugraphs_6508b4ab6af4f866.json](tests/ci-tests/qwen2.5/mirage_cached_mugraphs_6508b4ab6af4f866.json)
- [tests/ci-tests/qwen2.5/mirage_cached_mugraphs_659704256b064506.json](tests/ci-tests/qwen2.5/mirage_cached_mugraphs_659704256b064506.json)
- [tests/ci-tests/qwen2.5/mirage_cached_mugraphs_659774a49fe1cbf2.json](tests/ci-tests/qwen2.5/mirage_cached_mugraphs_659774a49fe1cbf2.json)
- [tests/ci-tests/qwen2.5/mirage_cached_mugraphs_659774eb06d5ca86.json](tests/ci-tests/qwen2.5/mirage_cached_mugraphs_659774eb06d5ca86.json)
- [tests/ci-tests/qwen2.5/mirage_search_checkpoint.json](tests/ci-tests/qwen2.5/mirage_search_checkpoint.json)
- [tests/ci-tests/qwen2.5/models/modeling_qwen2.py](tests/ci-tests/qwen2.5/models/modeling_qwen2.py)
- [tests/ci-tests/run_batch_perf.py](tests/ci-tests/run_batch_perf.py)
- [tests/ci-tests/run_ci_tests_qwen3.sh](tests/ci-tests/run_ci_tests_qwen3.sh)
- [tests/ci-tests/test_inference_output.py](tests/ci-tests/test_inference_output.py)
- [tests/runtime_python/blackwell/sm100_moe_sigmoid/test_topk_sigmoid_testmode.py](tests/runtime_python/blackwell/sm100_moe_sigmoid/test_topk_sigmoid_testmode.py)
- [tests/runtime_python/runtime_kernel_wrapper.cu](tests/runtime_python/runtime_kernel_wrapper.cu)
- [tests/runtime_python/setup.py](tests/runtime_python/setup.py)
- [tests/runtime_python/test_linear.py](tests/runtime_python/test_linear.py)
- [tests/runtime_python/test_mode/test_diamond_fork_join_testmode.py](tests/runtime_python/test_mode/test_diamond_fork_join_testmode.py)
- [tests/runtime_python/test_mode/test_fork_point_testmode.py](tests/runtime_python/test_mode/test_fork_point_testmode.py)
- [tests/runtime_python/test_mode/test_fp8_moe_pipeline_testmode.py](tests/runtime_python/test_mode/test_fp8_moe_pipeline_testmode.py)
- [tests/runtime_python/test_mode/test_grid_dim_sweep_testmode.py](tests/runtime_python/test_mode/test_grid_dim_sweep_testmode.py)
- [tests/runtime_python/test_mode/test_join_point_testmode.py](tests/runtime_python/test_mode/test_join_point_testmode.py)
- [tests/runtime_python/test_mode/test_moe_w13_linear_testmode.py](tests/runtime_python/test_mode/test_moe_w13_linear_testmode.py)
- [tests/runtime_python/test_mode/test_qwen3_mlp_testmode.py](tests/runtime_python/test_mode/test_qwen3_mlp_testmode.py)
- [tests/runtime_python/test_mode/test_residual_stripping_testmode.py](tests/runtime_python/test_mode/test_residual_stripping_testmode.py)
- [tests/runtime_python/test_mode/test_rmsnorm_testmode.py](tests/runtime_python/test_mode/test_rmsnorm_testmode.py)
- [tests/runtime_python/test_norm_linear.py](tests/runtime_python/test_norm_linear.py)
- [tests/runtime_python/test_silu_mul_linear.py](tests/runtime_python/test_silu_mul_linear.py)

</details>



## Purpose and Scope

The Testing Infrastructure provides the framework for validating Mirage's correctness and performance across different build configurations and GPU architectures, including specialized support for NVIDIA Blackwell (B200) and Hopper (H100) platforms. This includes unit tests for individual CUDA kernels, integration tests for full model inference (e.g., Qwen3), and performance benchmarks. The infrastructure ensures that Mirage's persistent kernel architecture and superoptimized graphs maintain numerical parity with standard PyTorch implementations while delivering performance gains.

## Test Execution Framework

Mirage's testing infrastructure is organized around a multi-phase validation approach that verifies both functional correctness and performance characteristics.

### Test Execution Flow

```mermaid
graph TB
    subgraph "CI Pipeline (.github/workflows/ci-tests-qwen3.yml)"
        CHECKOUT["Checkout Repository<br/>submodules: recursive"]
        CONDA["Setup Conda Env<br/>conda create"]
        INSTALL["Install Mirage<br/>pip install -e ."]
        IDLE_GPU["Find Idle GPU<br/>scripts/find_idle_gpus.sh"]
        QWEN_CI["Qwen3 Validation<br/>run_ci_tests_qwen3.sh"]
        BATCH_PERF["Batch Perf Test<br/>run_batch_perf.py"]
    end
    
    CHECKOUT --> CONDA
    CONDA --> INSTALL
    INSTALL --> IDLE_GPU
    IDLE_GPU --> QWEN_CI
    QWEN_CI --> BATCH_PERF
```

**Sources:** [.github/workflows/ci-tests-qwen3.yml:26-66](), [scripts/find_idle_gpus.sh:1-49]()

## Runtime Kernel Validation

Mirage includes a specific validation suite for its high-performance CUDA kernels located in `tests/runtime_python/`. These tests compare Mirage's custom kernel implementations against standard PyTorch operations.

### Kernel Wrapper and Setup
To bridge C++/CUDA kernels to Python for testing, Mirage uses a `runtime_kernel` extension defined in `tests/runtime_python/setup.py` [tests/runtime_python/setup.py:23-51](). This extension compiles `runtime_kernel_wrapper.cu`, which exposes high-level kernel implementations to Python:
- **Linear Algebra**: `linear_kernel` [tests/runtime_python/runtime_kernel_wrapper.cu:14](), `moe_linear_kernel` [tests/runtime_python/runtime_kernel_wrapper.cu:15]().
- **Attention**: `multitoken_paged_attention_task_impl` [tests/runtime_python/runtime_kernel_wrapper.cu:16]().
- **Embeddings**: `embedding_kernel` [tests/runtime_python/runtime_kernel_wrapper.cu:11](), `rotary_embedding` [tests/runtime_python/runtime_kernel_wrapper.cu:19]().
- **Sampling**: `sampling_from_logits_kernel` [tests/runtime_python/runtime_kernel_wrapper.cu:20]().

### Functional and Performance Unit Tests
Individual test scripts validate specific fusions and operators:

| Test Script | Operation Validated | Reference Implementation |
|-------------|---------------------|--------------------------|
| `test_linear.py` | `MatMul + Residual` | `torch.matmul(x, w.T) + residual` [tests/runtime_python/test_linear.py:19]() |
| `test_norm_linear.py` | `RMSNorm + Linear` | `torch_rms_norm` helper [tests/runtime_python/test_norm_linear.py:13-19]() |
| `test_silu_mul_linear.py` | `SiLU(x1)*x2 + Linear` | `torch.mul(silu(x1), x2) @ w.T + res` [tests/runtime_python/test_silu_mul_linear.py:22-28]() |

These scripts perform a dual-check:
1. **Numerical Accuracy**: Calculating the ratio between kernel output and torch output (e.g., `output / torch_out`) [tests/runtime_python/test_linear.py:21-22]().
2. **Latency Benchmarking**: Using `torch.cuda.Event` to measure average time over 1000 repetitions [tests/runtime_python/test_linear.py:29-40]().

**Sources:** [tests/runtime_python/runtime_kernel_wrapper.cu:8-28](), [tests/runtime_python/test_linear.py:11-40](), [tests/runtime_python/test_norm_linear.py:22-58](), [tests/runtime_python/test_silu_mul_linear.py:13-50]()

## MPK "Test Mode" Infrastructure

Mirage provides a specialized "Test Mode" for the Persistent Kernel (MPK) runtime to validate graph-level transformations and scheduler behavior without requiring a full model serving environment.

### Test Mode Configuration
When `test_mode` is enabled in `PersistentKernel` parameters [tests/runtime_python/test_mode/test_grid_dim_sweep_testmode.py:49](), the runtime allows for fine-grained validation of:
- **Fork/Join Points**: Verifying that events are correctly emitted when a graph splits (forks) and merges (joins) [tests/runtime_python/test_mode/test_grid_dim_sweep_testmode.py:1-12]().
- **Grid Sweeps**: Testing different `grid_dim` configurations to ensure the scheduler correctly maps task-id layouts [tests/runtime_python/test_mode/test_grid_dim_sweep_testmode.py:104-110]().
- **Custom Layers**: Validating layers like `rmsnorm_layer` [tests/runtime_python/test_mode/test_grid_dim_sweep_testmode.py:69-74]() or MoE pipelines.

### Profiling and Trace Generation
The infrastructure includes a profiler (`profiler_persistent.py`) that decodes on-device buffers into human-readable traces.
- **Decoding**: The `decode_tag` function extracts `event_no`, `block_idx`, and `event_type` from 32-bit GPU timestamps [python/mirage/mpk/profiler_persistent.py:111-122]().
- **Perfetto Export**: Decoded events are exported to Perfetto-compatible JSON files for visualization of task execution across threadblocks [python/mirage/mpk/profiler_persistent.py:152-186]().

**Sources:** [tests/runtime_python/test_mode/test_grid_dim_sweep_testmode.py:34-101](), [python/mirage/mpk/profiler_persistent.py:11-102](), [python/mirage/mpk/profiler_persistent.py:152-186]()

## CI Integration Tests (Qwen3 Example)

The primary integration tests validate Mirage's impact on LLM inference using the Qwen3 model architecture, specifically targeting B200 GPU runners [.github/workflows/ci-tests-qwen3.yml:13-14]().

### Qwen3 Validation Logic
The integration test suite compares standard PyTorch execution against the Mirage Persistent Kernel (MPK) implementation:

```mermaid
graph TD
    subgraph "CI Validation (run_ci_tests_qwen3.sh)"
        TORCH["Torch Baseline<br/>demo/qwen3/demo.py"]
        MPK["MPK Execution<br/>--use-mirage"]
        COMPARE["Token Comparison<br/>test_inference_output.py"]
        PERF["Perf Comparison<br/>perf_comparison.py"]
    end
    
    subgraph "Verification (test_inference_output.py)"
        LOAD["Load JSON Outputs<br/>_load_tokens"]
        SLICE["Slice first N tokens<br/>NUM_TOKENS_TO_COMPARE"]
        ASSERT["Assert torch == mpk"]
    end

    TORCH --> MPK
    MPK --> COMPARE
    COMPARE --> LOAD
    LOAD --> SLICE
    SLICE --> ASSERT
    MPK --> PERF
```

1. **Token Parity**: The `test_qwen3_torch_vs_mpk_tokens` function ensures that the first 50 tokens generated by Mirage match the PyTorch baseline exactly [tests/ci-tests/test_inference_output.py:22-42]().
2. **Performance Monitoring**: The CI script `run_batch_perf.py` sweeps batch sizes (1, 2, 4, 8) to measure `ms/token` and `tokens/s` throughput, reporting results in a formatted table [.github/workflows/ci-tests-qwen3.yml:61-79]().
3. **GPU Management**: Uses `scripts/find_idle_gpus.sh` to select GPUs with 0% utilization and <=50% memory usage for stable benchmarking [scripts/find_idle_gpus.sh:33-35]().

**Sources:** [tests/ci-tests/run_ci_tests_qwen3.sh:1-19](), [tests/ci-tests/test_inference_output.py:5-42](), [.github/workflows/ci-tests-qwen3.yml:55-80](), [scripts/find_idle_gpus.sh:1-49]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.md](README.md)
- [demo/demo_chameleon_attn.py](demo/demo_chameleon_attn.py)
- [demo/demo_group_query_attention.py](demo/demo_group_query_attention.py)
- [demo/demo_llama3-8b.py](demo/demo_llama3-8b.py)
- [include/mirage/kernel/graph.h](include/mirage/kernel/graph.h)
- [include/mirage/kernel/task_register.h](include/mirage/kernel/task_register.h)
- [include/mirage/persistent_kernel/persistent_kernel.cuh](include/mirage/persistent_kernel/persistent_kernel.cuh)
- [include/mirage/persistent_kernel/runtime_header.h](include/mirage/persistent_kernel/runtime_header.h)
- [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_32_64.cuh](include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_32_64.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh](include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/attention_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/attention_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh](include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/task_header.cuh](include/mirage/persistent_kernel/tasks/hopper/task_header.cuh)
- [include/mirage/persistent_kernel/tma.cuh](include/mirage/persistent_kernel/tma.cuh)
- [include/mirage/search/config.h](include/mirage/search/config.h)
- [include/mirage/search/dim_strategy.h](include/mirage/search/dim_strategy.h)
- [include/mirage/search/op_utils.h](include/mirage/search/op_utils.h)
- [include/mirage/search/search.h](include/mirage/search/search.h)
- [include/mirage/search/search_context.h](include/mirage/search/search_context.h)
- [include/mirage/threadblock/graph.h](include/mirage/threadblock/graph.h)
- [include/mirage/type.h](include/mirage/type.h)
- [include/mirage/utils/containers.h](include/mirage/utils/containers.h)
- [python/mirage/_cython/CCore.pxd](python/mirage/_cython/CCore.pxd)
- [python/mirage/_cython/core.pyx](python/mirage/_cython/core.pyx)
- [python/mirage/kernel.py](python/mirage/kernel.py)
- [python/mirage/mpk/persistent_kernel.py](python/mirage/mpk/persistent_kernel.py)
- [src/kernel/customized.cc](src/kernel/customized.cc)
- [src/kernel/graph.cc](src/kernel/graph.cc)
- [src/kernel/runtime.cc](src/kernel/runtime.cc)
- [src/kernel/task_register.cc](src/kernel/task_register.cc)
- [src/search/config.cc](src/search/config.cc)
- [src/search/dim_strategy.cc](src/search/dim_strategy.cc)
- [src/search/op_utils.cc](src/search/op_utils.cc)
- [src/search/search.cc](src/search/search.cc)
- [src/search/search_context.cc](src/search/search_context.cc)
- [src/threadblock/graph.cc](src/threadblock/graph.cc)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and architectural concepts used in Mirage.

## Core Architectural Terms

### Persistent Kernel (MegaKernel)
A unified GPU kernel that executes an entire LLM inference pass (or a significant portion of it) within a single kernel launch [README.md:12-14](). By maintaining state in registers and shared memory across "iterations," it eliminates the overhead of launching multiple small kernels and transferring data back to device memory [README.md:12-14](). In the code, this is often referred to as **MPK** (Mirage Persistent Kernel) [README.md:10]().

### Worker CTA
A Cooperative Thread Array (CTA) or threadblock designated to perform actual computational tasks (e.g., MatMul, Softmax) [include/mirage/persistent_kernel/persistent_kernel.cuh:63-72](). The number of workers is typically tuned to match the physical SM count of the GPU [README.md:53-61](). The constant `MAX_NUM_WORKERS` is set to 160 to accommodate architectures like Blackwell [include/mirage/persistent_kernel/runtime_header.h:82]().

### Scheduler CTA
A specialized threadblock responsible for orchestrating the execution of the task graph [README.md:54-55](). Schedulers manage dependencies between tasks and dispatch work to available Worker CTAs [include/mirage/persistent_kernel/persistent_kernel.cuh:189-192](). Mirage supports both local and remote schedulers for multi-GPU execution [README.md:55]().

### KNGraph (Kernel-Level Graph)
The high-level representation of computational operations that typically involve global memory (DRAM) [python/mirage/kernel.py:208-210](). Operators at this level include `KN_MATMUL_OP`, `KN_RMS_NORM_OP`, and communication primitives like `KN_ALLREDUCE_OP` [include/mirage/_cython/CCore.pxd:58-100]().

### TBGraph (Threadblock-Level Graph)
A fine-grained representation of operations occurring within a single threadblock, primarily utilizing shared memory [python/mirage/kernel.py:12](). This level allows Mirage to superoptimize fusion patterns inside a kernel [include/mirage/_cython/CCore.pxd:101-160]().

---

## Data Structures and Code Entities

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **DTensor** | `mirage::kernel::DTensor` | Device Tensor. Represents a tensor in global memory [include/mirage/_cython/CCore.pxd:176-188](). |
| **STensor** | `mirage::threadblock::STensor` | Shared Tensor. Represents a tensor chunk stored in GPU shared memory (SRAM) [include/mirage/threadblock/graph.h:1-20](). |
| **TaskId** | `mirage::runtime::TaskId` | A 64-bit value encoding the iteration ID (high 32 bits) and task index (low 32 bits) [include/mirage/persistent_kernel/runtime_header.h:68-71](). |
| **EventId** | `mirage::runtime::EventId` | A 64-bit value encoding the NVSHMEM tag, owner node, and event index [include/mirage/persistent_kernel/runtime_header.h:72-75](). |
| **TaskRegister** | `mirage::runtime::TaskRegister` | A singleton registry that maps high-level task types to specific CUDA implementation variants [src/kernel/task_register.cc:25-34](). |

### Natural Language to Code Mapping: Persistent Kernel API
The following diagram bridges conceptual model definitions to the actual Python and C++ entities.

**Persistent Kernel API Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Define Model Layers"] 
        B["Register Custom Tasks"]
        C["Compile Megakernel"]
        D["Execute Inference"]
    end

    subgraph "Code Entity Space"
        A --> E["mirage.mpk.PersistentKernel"]
        B --> F["mirage::runtime::TaskRegister"]
        C --> G["mirage::kernel::Graph::generate_task_graph"]
        D --> H["launch_persistent_kernel"]
    end

    E["PersistentKernel (Python)"]
    F["TaskRegister (C++)"]
    G["generate_task_graph (C++)"]
    H["launch_persistent_kernel (C++)"]
```
**Sources:** [python/mirage/mpk/persistent_kernel.py:10-20](), [src/kernel/task_register.cc:36-47](), [src/kernel/runtime.cc:76-90](), [python/mirage/mpk/persistent_kernel.py:112-115]()

---

## Domain Concepts

### Fingerprint
A numerical value (often computed via randomized testing) used to verify the functional equivalence of two different graph structures [src/kernel/graph.cc:29-33](). Fingerprint memory allocation is managed within the `Graph` class [src/kernel/graph.cc:112-118]().

### TMA (Tensor Memory Accelerator)
A hardware feature in NVIDIA Hopper (H100) and Blackwell (B200) architectures for asynchronous data movement [include/mirage/persistent_kernel/persistent_kernel.cuh:18-20](). Mirage defines specific task types for TMA operations such as `TASK_SM100_TMA_START_TASK` [include/mirage/persistent_kernel/runtime_header.h:128]().

### Paged KV-Cache
A memory management strategy that stores Key and Value tensors in non-contiguous pages to handle variable sequence lengths efficiently [include/mirage/persistent_kernel/persistent_kernel.cuh:160-169](). The `RuntimeConfig` maintains `paged_kv_indptr_buffer` for this purpose [include/mirage/persistent_kernel/persistent_kernel.cuh:162]().

### Speculative Decoding
A technique to accelerate LLM inference by using a smaller draft model to predict multiple tokens, which are then verified by the larger target model [python/mirage/mpk/persistent_kernel.py:12-15](). Mirage implements specific tasks for this, such as `TASK_MTP_VERIFY_STRICT` [include/mirage/persistent_kernel/runtime_header.h:155]().

### Persistent Kernel Runtime Logic
The runtime flow involves an initialization phase followed by a persistent loop where workers poll for tasks.

**MegaKernel Runtime Execution Flow**
```mermaid
sequenceDiagram
    participant H as Host (Python)
    participant I as init_kernel
    participant P as prepare_kernel
    participant W as Worker CTA
    participant S as Scheduler CTA

    H->>I: Launch init_func
    I->>I: Initialize config.step & page_queue
    H->>P: Launch prepare_kernel
    P->>P: Setup Worker Queues
    loop Inference Iterations
        S->>S: Process Events (EventId)
        S->>W: Dispatch Task (TaskId)
        W->>W: _execute_task (e.g., TASK_MLA_DECODE_SM100)
        W->>S: Signal Task Completion
    end
```
**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:143-187](), [include/mirage/persistent_kernel/persistent_kernel.cuh:189-200](), [include/mirage/persistent_kernel/runtime_header.h:150](), [python/mirage/mpk/persistent_kernel.py:29-35]()

---

## Abbreviations

*   **CTA**: Cooperative Thread Array (NVIDIA term for a Thread Block).
*   **DFlash**: A specialized attention implementation for SM100 [include/mirage/persistent_kernel/runtime_header.h:185]().
*   **GQA**: Group Query Attention, supported via specific kernel variants [include/mirage/persistent_kernel/tasks/blackwell/attention_sm100.cuh:49]().
*   **MLA**: Multi-Latent Attention, a feature of DeepSeek models supported in Mirage [include/mirage/persistent_kernel/runtime_header.h:150]().
*   **MTP**: Multi-Token Prediction [include/mirage/persistent_kernel/runtime_header.h:153]().
*   **NVSHMEM**: A communication library for GPU-to-GPU memory access [include/mirage/persistent_kernel/persistent_kernel.cuh:23-41]().
*   **SM**: Streaming Multiprocessor.
*   **TMA**: Tensor Memory Accelerator [include/mirage/persistent_kernel/runtime_header.h:128]().

**Sources:**
- `PersistentKernel`: [include/mirage/persistent_kernel/persistent_kernel.cuh:1-53]()
- `Graph Types`: [include/mirage/_cython/CCore.pxd:58-160]()
- `Task Registration`: [src/kernel/task_register.cc:1-125]()
- `Runtime Headers`: [include/mirage/persistent_kernel/runtime_header.h:1-190]()
- `Python API`: [python/mirage/kernel.py:208-250]()
- `Attention Tasks`: [include/mirage/persistent_kernel/tasks/blackwell/attention_sm100.cuh:30-80]()