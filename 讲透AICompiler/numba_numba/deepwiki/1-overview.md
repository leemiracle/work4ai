<!-- source: DeepWiki mcp.deepwiki.com · repo numba/numba · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.readthedocs.yml](.readthedocs.yml)
- [CHANGE_LOG](CHANGE_LOG)
- [README.rst](README.rst)
- [buildscripts/condarecipe.local/meta.yaml](buildscripts/condarecipe.local/meta.yaml)
- [buildscripts/incremental/setup_conda_environment.cmd](buildscripts/incremental/setup_conda_environment.cmd)
- [buildscripts/incremental/setup_conda_environment.sh](buildscripts/incremental/setup_conda_environment.sh)
- [docs/environment.yml](docs/environment.yml)
- [docs/source/cuda/overview.rst](docs/source/cuda/overview.rst)
- [docs/source/developer/repomap.rst](docs/source/developer/repomap.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/reference/deprecation.rst](docs/source/reference/deprecation.rst)
- [docs/source/release-notes-overview.rst](docs/source/release-notes-overview.rst)
- [docs/source/release-notes.rst](docs/source/release-notes.rst)
- [docs/source/release/0.58.0-notes.rst](docs/source/release/0.58.0-notes.rst)
- [docs/source/release/0.58.1-notes.rst](docs/source/release/0.58.1-notes.rst)
- [docs/source/release/0.61.0-notes.rst](docs/source/release/0.61.0-notes.rst)
- [docs/source/user/5minguide.rst](docs/source/user/5minguide.rst)
- [docs/source/user/installing.rst](docs/source/user/installing.rst)
- [numba/__init__.py](numba/__init__.py)
- [numba/core/object_mode_passes.py](numba/core/object_mode_passes.py)
- [numba/cuda/tests/nocuda/test_import.py](numba/cuda/tests/nocuda/test_import.py)
- [numba/tests/test_deprecations.py](numba/tests/test_deprecations.py)
- [numba/tests/test_import.py](numba/tests/test_import.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



Numba is a just-in-time (JIT) compiler for Python that specializes in accelerating numerical functions. This page provides a high-level introduction to Numba's purpose, architecture, and main components. For installation instructions, see [Installation and Setup](#1.1).

## What is Numba?

Numba is an open-source, NumPy-aware optimizing compiler that translates a subset of Python syntax into optimized machine code at runtime using the LLVM compiler infrastructure. It allows Python code to approach the speeds of C or Fortran by generating specialized, type-specific code paths based on the types used when a function is called.

Sources: [README.rst:21-27](), [numba/__init__.py:1-3]()

## Key Features

Numba offers several key capabilities for numerical acceleration:

| Feature | Description |
|---------|-------------|
| **Just-in-time compilation** | Compiles Python functions on the fly using the LLVM compiler project via `llvmlite` [README.rst:24-26](), [setup.py:26-27](). |
| **NumPy acceleration** | Deeply integrated with NumPy arrays and functions, requiring NumPy 1.22+ [README.rst:28-29](), [numba/__init__.py:37-40](). |
| **Parallel computing** | Automatic parallelization of loops and creation of parallel ufuncs via `prange` and `vectorize` [README.rst:29-31](), [numba/__init__.py:91-94](). |
| **GPU support** | Generation of GPU-accelerated code for NVIDIA CUDA [README.rst:30-31](), [docs/source/user/installing.rst:49-53](). |
| **C Callbacks** | Creation of C-compatible callbacks via `cfunc` [numba/__init__.py:87-88](). |

Numba is designed to be used via simple function decorators like `jit`, `njit` (shorthand for `nopython=True`), and `vectorize` [numba/__init__.py:87-94]().

Sources: [numba/__init__.py:87-94](), [README.rst:21-32](), [setup.py:22-27]()

## High-Level Architecture

The following diagram illustrates the high-level architecture of Numba, showing how user code enters through decorators and flows through the compilation pipeline:

### System Workflow: Python to Machine Code
```mermaid
flowchart TD
    subgraph "Entry Points (numba.core.decorators)"
        A["Python Function"] --> B["jit / njit"]
        A --> C["vectorize / guvectorize"]
        A --> D["@cuda.jit"]
        A --> E["cfunc"]
    end
    
    subgraph "Compilation System (numba.core.compiler)"
        B --> F["Bytecode Analysis (numba.core.bytecode)"]
        C --> F
        D --> F
        E --> F
        
        F --> G["Numba IR Generation (numba.core.interpreter)"]
        G --> H["Type Inference (numba.core.typeinfer)"]
        H --> I["IR Transformations (numba.core.transforms)"]
        I --> J["LLVM IR Generation (numba.core.lowering)"]
    end
    
    subgraph "Target Backends"
        J --> K["CPU (llvmlite)"]
        J --> L["Parallel (TBB/OpenMP)"]
        J --> M["CUDA (PTX/NVVM)"]
    end
    
    K --> N["Machine Code"]
    L --> N
    M --> N
```

Numba transforms Python functions through a series of stages. The process begins with decorators in `numba.core.decorators` which mark functions for compilation [numba/core/decorators.py:1-51](). These functions go through bytecode analysis in `numba.core.bytecode` [numba/core/bytecode.py:108-110](), IR generation in `numba.core.interpreter` [numba/core/interpreter.py:109-110](), type inference in `numba.core.typeinfer` [numba/core/typeinfer.py:115-116](), and finally LLVM code generation in `numba.core.lowering` [numba/core/lowering.py:136-137](). For more details, see [Architecture Overview](#1.2).

Sources: [numba/__init__.py:87-94](), [docs/source/developer/repomap.rst:73-145]()

## Core Components

### Type System
Numba's type system bridges Python's dynamic types to statically typed machine code. It is defined in `numba.core.types` and is essential for generating efficient code that avoids the overhead of the Python C-API [numba/core/types/__init__.py:81-84](). The C++ side of type conversion is handled in `numba/core/typeconv/typeconv.cpp` [setup.py:160-161]().

Sources: [numba/__init__.py:69-84](), [setup.py:188-193](), [docs/source/developer/repomap.rst:152-162]()

### Compilation Pipeline
The pipeline, managed by `numba.core.compiler.Compiler`, handles the transition from Python bytecode to machine code [docs/source/developer/repomap.rst:105-106]().
* **nopython mode**: The most performant mode, producing code that does not rely on the Python C-API.
* **object mode**: A fallback mode that allows interaction with the Python interpreter, though it is significantly slower [numba/core/object_mode_passes.py:1-20]().

Sources: [numba/core/object_mode_passes.py:1-20](), [numba/__init__.py:87-88](), [docs/source/developer/repomap.rst:105-145]()

### NumPy Integration
Numba provides optimized implementations for a large subset of NumPy functions and supports NumPy array layouts directly in compiled code. The bridge between NumPy and Numba types is facilitated by `numba.np.numpy_support` [numba/__init__.py:97-98]().

Sources: [numba/__init__.py:97-98](), [docs/source/developer/repomap.rst:80-81]()

## Supported Platforms and Dependencies

Numba supports a range of platforms and has specific version requirements for its critical dependencies:

### Platform Support Matrix
| Component | Requirements |
|-----------|-------------|
| **Python** | 3.10 to 3.15 (exclusive) [setup.py:22-23]() |
| **NumPy** | 1.22 or greater [numba/__init__.py:37-40]() |
| **llvmlite** | 0.49.0dev0 to 0.50 [setup.py:26-27]() |
| **OS Support** | Linux (x86_64, arm64, ppc64le), Windows (64-bit), macOS (Intel/M1) [docs/source/user/installing.rst:16-24]() |
| **CUDA** | Toolkit 11.2+ and Compute Capability 5.0+ [buildscripts/condarecipe.local/meta.yaml:58-59](), [docs/source/user/installing.rst:20-22]() |

Sources: [setup.py:22-27](), [numba/__init__.py:27-54](), [docs/source/user/installing.rst:14-27](), [buildscripts/condarecipe.local/meta.yaml:41-63]()

## Key Deprecation Notices

Several features are currently undergoing transition or deprecation:

1.  **`numba.pycc`**: The module for Ahead-of-Time (AOT) compilation is deprecated as it relies on legacy `setuptools/distutils` and creates symbols incompatible with JIT calls [docs/source/reference/deprecation.rst:131-160]().
2.  **List/Set Reflection**: Ensuring changes to mutable Python containers are visible in the interpreter is deprecated. Users should migrate to `numba.typed.List` and `numba.typed.Dict` [docs/source/reference/deprecation.rst:37-62]().
3.  **CUDA Support**: CUDA 3.5 and 3.7 are supported but deprecated [docs/source/user/installing.rst:22-23]().

Sources: [docs/source/reference/deprecation.rst:37-173](), [docs/source/user/installing.rst:22-23]()

## Relation to Other Wiki Pages

This page serves as the entry point for technical documentation. Detailed information is split into the following child pages:

*   [Installation and Setup](#1.1): Build process and environment requirements.
*   [Architecture Overview](#1.2): Detailed subsystem interactions and compilation stages.
*   [Development and CI/CD](#1.3): Testing infrastructure and contribution workflows.

---

