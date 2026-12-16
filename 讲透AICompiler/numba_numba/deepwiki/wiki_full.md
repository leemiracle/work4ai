# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CHANGE_LOG](CHANGE_LOG)
- [README.rst](README.rst)
- [buildscripts/condarecipe.local/bld.bat](buildscripts/condarecipe.local/bld.bat)
- [buildscripts/condarecipe.local/build.sh](buildscripts/condarecipe.local/build.sh)
- [buildscripts/condarecipe.local/conda_build_config.yaml](buildscripts/condarecipe.local/conda_build_config.yaml)
- [buildscripts/condarecipe.local/meta.yaml](buildscripts/condarecipe.local/meta.yaml)
- [buildscripts/incremental/MacOSX10.10.sdk.checksum](buildscripts/incremental/MacOSX10.10.sdk.checksum)
- [buildscripts/incremental/build.cmd](buildscripts/incremental/build.cmd)
- [buildscripts/incremental/build.sh](buildscripts/incremental/build.sh)
- [buildscripts/incremental/setup_conda_environment.cmd](buildscripts/incremental/setup_conda_environment.cmd)
- [buildscripts/incremental/setup_conda_environment.sh](buildscripts/incremental/setup_conda_environment.sh)
- [docs/environment.yml](docs/environment.yml)
- [docs/source/cuda/overview.rst](docs/source/cuda/overview.rst)
- [docs/source/reference/deprecation.rst](docs/source/reference/deprecation.rst)
- [docs/source/release/0.61.0-notes.rst](docs/source/release/0.61.0-notes.rst)
- [docs/source/user/5minguide.rst](docs/source/user/5minguide.rst)
- [docs/source/user/installing.rst](docs/source/user/installing.rst)
- [numba/__init__.py](numba/__init__.py)
- [numba/core/object_mode_passes.py](numba/core/object_mode_passes.py)
- [numba/tests/test_deprecations.py](numba/tests/test_deprecations.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page details the process of installing Numba and configuring its environment. It covers installation methods, system requirements, dependencies, and configuration options. For information about Numba's architecture and how it works, see [Architecture Overview](#1.2).

## Overview

Numba is a Just-In-Time (JIT) compiler that translates a subset of Python and NumPy code into fast machine code using LLVM [README.rst:21-27](). Installation can be achieved via `conda`, `pip`, or from source. The project maintains strict version requirements for its core dependencies, particularly `llvmlite` and `numpy`, to ensure compatibility with the underlying LLVM infrastructure [setup.py:21-28]().

```mermaid
flowchart TD
    A["Choose Installation Method"] --> B["Conda Installation"]
    A --> C["Pip Installation"]
    A --> D["Source Installation"]
    
    B --> E["Install Numba Package"]
    B --> F["Install CUDA Support\n(Optional)"]
    
    C --> G["Install Numba Package"]
    C --> H["Install CUDA SDK\n(Optional)"]
    
    D --> I["Install llvmlite"]
    D --> J["Build Numba from source"]
    
    E --> K["Configure Environment\nVariables (Optional)"]
    G --> K
    J --> K
    
    F --> L["Verify Installation"]
    H --> L
    K --> L
```

Sources: [setup.py:110-128](), [docs/source/user/installing.rst:31-119]()

## System Requirements

### Compatibility

Numba supports the following platforms and architectures [docs/source/user/installing.rst:14-25]():

| Platform | Support Level |
|----------|--------------|
| Linux x86_64 | Fully supported |
| Linux arm64/aarch-64 | Fully supported |
| Windows 10+ (64-bit) | Fully supported |
| OS X 11.0+ (M1/Arm64) | Fully supported |
| NVIDIA GPUs (CC 5.0+) | Fully supported |
| Linux ppcle64 (POWER8/9) | Unofficial support |
| BSD | Unofficial support |

### Version Requirements

Numba enforces dependency versions at both build-time (via `setup.py`) and runtime (via `numba/__init__.py`).

| Software | Minimum Version | Maximum Version |
|----------|----------------|----------------|
| Python | 3.10 [setup.py:22]() | < 3.15 [setup.py:23]() |
| NumPy (Runtime) | 1.22 [setup.py:25]() | - |
| llvmlite | 0.49.0dev0 [setup.py:26]() | < 0.50 [setup.py:27]() |
| LLVM | 14.0.0 [numba/__init__.py:148]() | - |
| SciPy (Optional) | 1.0 [numba/__init__.py:48]() | - |

Sources: [setup.py:21-28](), [numba/__init__.py:13-54](), [numba/__init__.py:147-182]()

## Installation Methods

### Using Conda (Recommended)

Conda is the preferred method as it provides pre-compiled binaries for Numba and its complex dependencies like `llvmlite` and the CUDA toolkit [docs/source/user/installing.rst:31-41]().

```bash
# Basic installation
conda install numba

# For CUDA 12 support
conda install -c conda-forge cuda-nvcc cuda-nvrtc "cuda-version>=12.0"

# For CUDA 11 support
conda install -c conda-forge cudatoolkit "cuda-version>=11.2,<12.0"
```

### Using Pip

Binary wheels are available on PyPI. Note that while `pip` installs `llvmlite`, users requiring CUDA support must install the CUDA SDK manually from NVIDIA [docs/source/user/installing.rst:67-78]().

```bash
pip install numba
```

### Installing from Source

Building from source requires a C++11 compliant compiler [setup.py:148]().

1. **Clone the repository**:
   ```bash
   git clone https://github.com/numba/numba.git
   cd numba
   ```
2. **Build and install**:
   ```bash
   python setup.py build_ext --inplace
   python setup.py install
   ```

The build process uses a custom `NumbaBuildExt` class to handle specific compiler flags like `--noopt`, `--werror`, and `--wall` [setup.py:79-107]().

Sources: [setup.py:79-107](), [docs/source/user/installing.rst:84-119]()

## Dependencies and Extension Modules

Numba's build system compiles several C/C++ extension modules essential for performance and functionality [setup.py:131-215]():

| Module Name | Source Files | Purpose |
|-------------|--------------|---------|
| `numba._dispatcher` | `_dispatcher.cpp`, `_typeof.cpp`, `_hashtable.cpp` | Core JIT dispatch logic and type resolution |
| `numba._helperlib` | `_helpermod.c`, `utils.c`, `dictobject.c`, `listobject.c` | C-level helpers for Python containers and math |
| `numba._dynfunc` | `_dynfuncmod.c` | Dynamic function creation utilities |
| `numba._devicearray`| `_devicearray.cpp` | CUDA device array management |
| `numba.core.typeconv._typeconv` | `typeconv.cpp` | Type conversion and casting engine |

```mermaid
graph TD
    subgraph "Numba C-Extensions (setup.py)"
        D["numba._dispatcher"]
        H["numba._helperlib"]
        T["numba.core.typeconv._typeconv"]
        DA["numba._devicearray"]
    end

    subgraph "External Libraries"
        NP["NumPy C-API (numpy.get_include)"]
        LLVM["llvmlite (LLVM)"]
    end

    D --> NP
    H --> NP
    D --> T
    DA --> NP
```

Sources: [setup.py:143-215](), [buildscripts/condarecipe.local/meta.yaml:23-62]()

## CUDA Support and Deprecation

Numba's built-in CUDA target is currently in a transition phase. While still supported in the main repository, development has moved to the standalone `numba-cuda` package [docs/source/cuda/overview.rst:12-34]().

- **Current Status**: Deprecated but supported in version 0.61/0.62 [docs/source/cuda/overview.rst:30-34]().
- **Requirement**: NVIDIA GPU with Compute Capability 5.0+ (CC 3.5/3.7 are deprecated) [docs/source/cuda/overview.rst:87-92]().
- **Bindings**: Supports both internal ctypes-based bindings and the official `cuda-python` bindings (enabled via `NUMBA_CUDA_USE_NVIDIA_BINDING=1`) [docs/source/cuda/overview.rst:132-150]().

Sources: [docs/source/cuda/overview.rst:12-50](), [docs/source/cuda/overview.rst:87-111]()

## Configuration

### Environment Variables

Configuration is primarily managed through environment variables or a `.numba_config.yaml` file [docs/source/user/installing.rst:131-152]().

| Variable | Description |
|----------|-------------|
| `NUMBA_DISABLE_INTEL_SVML` | Disables use of Intel Short Vector Math Library [numba/__init__.py:189]() |
| `NUMBA_DISABLE_OPENMP` | Disables OpenMP backend at build time [docs/source/user/installing.rst:131]() |
| `NUMBA_DISABLE_TBB` | Disables TBB backend at build time [docs/source/user/installing.rst:143]() |
| `NUMBA_CUDA_DRIVER` | Manual path to the CUDA driver library [docs/source/cuda/overview.rst:171]() |

### Verification

To verify the installation and system environment, Numba provides a built-in diagnostic tool:

```bash
numba -s  # Executes numba.misc.numba_entry:main
```

At runtime, Numba performs critical dependency checks in `_ensure_critical_deps()` to prevent `SystemError` crashes caused by incompatible versions of NumPy or SciPy [numba/__init__.py:13-54]().

```mermaid
sequenceDiagram
    participant User
    participant Init as numba.__init__._ensure_critical_deps
    participant LLVM as numba.__init__._ensure_llvm
    participant Config as numba.core.config
    
    User->>Init: import numba
    Init->>Init: Check Python >= 3.10
    Init->>Init: Check NumPy >= 1.22
    Init->>Init: Check SciPy >= 1.0 (if present)
    Init->>LLVM: _ensure_llvm()
    LLVM->>LLVM: Check llvmlite version
    LLVM->>LLVM: Check LLVM version >= 14.0.0
    Init->>Config: Load configuration
```

Sources: [numba/__init__.py:13-56](), [numba/__init__.py:150-184](), [buildscripts/condarecipe.local/meta.yaml:11-12](), [docs/source/user/installing.rst:131-152]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [CHANGE_LOG](CHANGE_LOG)
- [README.rst](README.rst)
- [docs/source/cuda/fastmath.rst](docs/source/cuda/fastmath.rst)
- [docs/source/cuda/overview.rst](docs/source/cuda/overview.rst)
- [docs/source/developer/architecture.rst](docs/source/developer/architecture.rst)
- [docs/source/developer/generators.rst](docs/source/developer/generators.rst)
- [docs/source/developer/repomap.rst](docs/source/developer/repomap.rst)
- [docs/source/developer/rewrites.rst](docs/source/developer/rewrites.rst)
- [docs/source/glossary.rst](docs/source/glossary.rst)
- [docs/source/reference/aot-compilation.rst](docs/source/reference/aot-compilation.rst)
- [docs/source/reference/deprecation.rst](docs/source/reference/deprecation.rst)
- [docs/source/release/0.59.0-notes.rst](docs/source/release/0.59.0-notes.rst)
- [docs/source/user/5minguide.rst](docs/source/user/5minguide.rst)
- [docs/source/user/installing.rst](docs/source/user/installing.rst)
- [docs/source/user/jit.rst](docs/source/user/jit.rst)
- [docs/source/user/performance-tips.rst](docs/source/user/performance-tips.rst)
- [docs/source/user/pycc.rst](docs/source/user/pycc.rst)
- [docs/source/user/troubleshoot.rst](docs/source/user/troubleshoot.rst)
- [numba/core/base.py](numba/core/base.py)
- [numba/core/compiler.py](numba/core/compiler.py)
- [numba/core/cpu.py](numba/core/cpu.py)
- [numba/core/decorators.py](numba/core/decorators.py)
- [numba/core/object_mode_passes.py](numba/core/object_mode_passes.py)
- [numba/core/options.py](numba/core/options.py)
- [numba/cuda/tests/nocuda/test_import.py](numba/cuda/tests/nocuda/test_import.py)
- [numba/tests/test_deprecations.py](numba/tests/test_deprecations.py)
- [numba/tests/test_fastmath.py](numba/tests/test_fastmath.py)
- [numba/tests/test_import.py](numba/tests/test_import.py)

</details>



This page provides a high-level overview of Numba's architecture, covering the major subsystems and how they interact to transform Python functions into optimized machine code.

## System Overview

Numba is structured as a series of compilation stages that transform Python bytecode into optimized machine code. The architecture consists of:

- **Frontend**: Bytecode parsing and IR generation.
- **Type Inference**: Constraint-based type analysis.
- **IR Transformations**: Multiple optimization and rewriting passes.
- **Specialized Subsystems**: NumPy integration, automatic parallelization, and CUDA support.
- **Backend**: LLVM code generation and optimization.
- **Runtime**: Function dispatch, caching, and memory management.

### High-Level Compilation Flow

The following diagram maps the logical compilation stages to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "User Layer"
        DECO["@jit/@njit decorators<br/>numba.core.decorators.jit"]
        PYCODE["Python Function"]
    end
    
    subgraph "Frontend: Bytecode to IR"
        BC["ByteCode<br/>numba.core.bytecode.ByteCode"]
        INTERP["Interpreter<br/>numba.core.interpreter.Interpreter"]
        FLOW["Flow Analysis<br/>numba.core.controlflow.ControlFlowAnalysis"]
        IR["Numba IR<br/>numba.core.ir"]
    end
    
    subgraph "Untyped Passes"
        EXTRACT["ExtractByteCode"]
        TRANSLATE["TranslateByteCode"]
        REWRITES["GenericRewrites<br/>numba.core.rewrites"]
        INLINE_C["InlineClosureLikes<br/>numba.core.inline_closurecall"]
        LIFT["WithLifting<br/>numba.core.untyped_passes.WithLifting"]
    end
    
    subgraph "Type System"
        TINFER["TypeInferer<br/>numba.core.typeinfer.TypeInferer"]
        TCTX["TypingContext<br/>numba.core.typing"]
        TYPEMAP["TypeMap"]
    end
    
    subgraph "Typed Passes"
        NPTYP["NopythonTypeInference<br/>numba.core.typed_passes"]
        LEGAL["IRLegalization"]
        INLINE_O["InlineOverloads"]
        SSA["ReconstructSSA<br/>numba.core.untyped_passes.ReconstructSSA"]
    end
    
    subgraph "Lowering & Backend"
        LOWER["Lower<br/>numba.core.lowering.Lower"]
        LLVM["LLVM IR Generation<br/>llvmlite"]
        CPU["CPUContext<br/>numba.core.cpu.CPUContext"]
    end
    
    subgraph "Runtime"
        DISP["Dispatcher<br/>numba.core.dispatcher.Dispatcher"]
        CACHE["FunctionCache<br/>numba.core.caching"]
        NRT["Numba Runtime (NRT)<br/>numba.core.runtime"]
    end
    
    PYCODE --> DECO
    DECO --> DISP
    DISP --> BC
    BC --> INTERP
    INTERP --> FLOW
    FLOW --> IR
    
    IR --> EXTRACT
    EXTRACT --> TRANSLATE
    TRANSLATE --> REWRITES
    REWRITES --> INLINE_C
    INLINE_C --> LIFT
    
    LIFT --> TINFER
    TINFER --> TCTX
    TCTX --> TYPEMAP
    
    TYPEMAP --> NPTYP
    NPTYP --> LEGAL
    LEGAL --> INLINE_O
    INLINE_O --> SSA
    
    SSA --> LOWER
    LOWER --> LLVM
    LLVM --> CPU
    
    CPU --> DISP
    DISP --> CACHE
    LOWER --> NRT
```

**Sources**: [numba/core/compiler.py:1-40](), [numba/core/decorators.py:27-141](), [numba/core/cpu.py:35-52](), [docs/source/developer/architecture.rst:62-81](), [docs/source/developer/repomap.rst:102-147]()

---

## Compilation Pipeline Stages

Numba's compilation occurs in distinct phases, managed by the `PassManager` [numba/core/compiler_machinery.py](). Each phase transforms the function representation.

### Phase 1: Bytecode Extraction and Translation
The compilation starts by extracting Python bytecode and converting it to Numba's intermediate representation (IR).

- **`ExtractByteCode`**: Extracts bytecode from the Python function using `numba.core.bytecode.ByteCode` [numba/core/compiler.py:14-14]().
- **`TranslateByteCode`**: Converts bytecode to Numba IR using the `Interpreter` [numba/core/compiler.py:14-14]().
- **`Interpreter`**: Performs a partial interpretation of bytecode, converting instructions into IR nodes like `Assign`, `Branch`, and `Expr` [docs/source/developer/architecture.rst:112-125]().
- **`ControlFlowAnalysis`**: Analyzes bytecode to find the control flow graph (CFG) [docs/source/developer/architecture.rst:116-119]().

### Phase 2: Untyped IR Transformations
Before type inference, several transformation passes modify the IR to enable better analysis.

- **`RewriteSemanticConstants`**: Evaluates compile-time constants [numba/core/compiler.py:16-16]().
- **`InlineClosureLikes`**: Inlines body of closure functions to call sites [numba/core/compiler.py:131-133]().
- **`WithLifting`**: Scaffolding for implementing context managers in nopython mode [numba/core/compiler.py:18-18]().

### Phase 3: Type Inference
Type inference determines the types of all variables in the IR using constraint-based propagation.

- **`TypeInferer`**: Implements the core algorithm [docs/source/developer/repomap.rst:115-115](). It seeds initial types, builds constraints from IR operations, and unifies them [docs/source/developer/architecture.rst:65-71]().
- **`TypingContext`**: A hardware-independent context used to perform type inference on operations and values [docs/source/developer/architecture.rst:89-95]().

### Phase 4: Typed IR Transformations & Lowering
After type inference, the IR is optimized and then lowered to LLVM IR.

- **`NopythonRewrites`**: Applies type-specific optimizations [numba/core/compiler.py:27-30]().
- **`NativeLowering`**: General implementation of lowering Numba IR to LLVM [numba/core/compiler.py:32-32]().
- **`CPUContext`**: Specialized `BaseContext` that manages LLVM code generation for the CPU target, including the `JITCPUCodegen` [numba/core/cpu.py:35-52]().

**Sources**: [numba/core/compiler.py:14-35](), [numba/core/cpu.py:35-52](), [docs/source/developer/architecture.rst:105-125](), [docs/source/developer/repomap.rst:102-147]()

---

## Major Subsystems

### NumPy Integration
Numba provides comprehensive support for NumPy operations by bridging NumPy's `dtype` system with Numba's `Type` hierarchy.

| Component | Description |
|-----------|-------------|
| `npydecl.py` | Defines typing for NumPy functions and ufuncs [docs/source/developer/repomap.rst:219-219](). |
| `arrayobj.py` | Implements lowering for array operations like indexing and slicing [numba/core/cpu.py:118-118](). |
| `ufunc_db` | A registry mapping NumPy ufuncs to their implementation signatures [numba/core/cpu.py:19-19](). |

**Sources**: [numba/core/cpu.py:113-135](), [docs/source/developer/repomap.rst:173-180]()

### Automatic Parallelization (Parfors)
Setting `parallel=True` enables a transformation pass that identifies data-parallel patterns and fuses them into kernels.

- **`ParforPass`**: Recognizes operations like `np.sum` or `prange` and converts them into `Parfor` IR nodes [numba/core/compiler.py:29-29]().
- **`Array Analysis`**: Analyzes array shapes and equivalences to ensure safe parallelization [docs/source/developer/repomap.rst:179-179]().
- **`Threading Backends`**: Numba can use TBB, OpenMP, or a workqueue for executing parallel regions [docs/source/user/installing.rst:131-152]().

**Sources**: [numba/core/compiler.py:28-35](), [docs/source/developer/repomap.rst:179-179](), [docs/source/user/installing.rst:131-152]()

---

## Runtime and Dispatching

### The Dispatcher
The `Dispatcher` is the object produced by the `@jit` decorator. It manages multiple compiled "overloads" of a single Python function.

```mermaid
graph LR
    subgraph "Dispatcher Execution"
        CALL["Function Call<br/>Dispatcher.__call__"] --> LOOKUP["_dispatcher.cpp<br/>Lookup compiled overload"]
    end
    
    subgraph "Decision Path"
        LOOKUP -->|Found| EXEC["Execute Native Code"]
        LOOKUP -->|Not Found| COMPILE["numba.core.compiler.compile_extra"]
    end
    
    subgraph "Compilation & Storage"
        COMPILE --> CRES["CompileResult"]
        CRES --> STORE["Add to overloads dict"]
        STORE --> EXEC
    end
```

- **`Dispatcher`**: Produced by `@jit`, it handles lazy compilation at the call site based on argument types [docs/source/developer/repomap.rst:95-99]().
- **`OverloadSelector`**: Matches actual argument signatures against a registry of formal signatures to choose the best implementation [numba/core/base.py:27-35]().
- **`CompileResult`**: A structure holding results from the compilation of a function, including the library and environment [numba/core/compiler.py:189-195]().

**Sources**: [numba/core/base.py:27-54](), [numba/core/compiler.py:189-210](), [docs/source/developer/repomap.rst:95-99]()

### Numba Runtime (NRT)
The NRT provides reference-counted memory management for objects like NumPy arrays that are allocated inside nopython mode code.

- **`rtsys`**: The runtime system initialized during `CPUContext` setup [numba/core/cpu.py:108-108]().
- **`NRT_MemInfo`**: Internal structure for tracking allocations and reference counts [docs/source/developer/repomap.rst:173-175]().

**Sources**: [numba/core/cpu.py:98-108](), [docs/source/developer/repomap.rst:173-175]()

---

## Contexts and Targets

Numba uses two primary context types to abstract hardware differences:

1.  **`TypingContext`**: Handles type inference and function signature resolution. It is generally hardware-independent [docs/source/developer/architecture.rst:91-95]().
2.  **`TargetContext`**: Handles code generation for a specific architecture (e.g., `CPUContext` for x86/ARM/s390x, `CUDAContext` for NVIDIA GPUs) [docs/source/developer/architecture.rst:97-103]().

The `BaseContext` [numba/core/base.py:167-177]() provides the shared infrastructure for these contexts, such as managing data models and constant handling.

**Sources**: [numba/core/base.py:167-185](), [numba/core/cpu.py:35-42](), [docs/source/developer/architecture.rst:84-103]()

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/first_rc_checklist.md](.github/ISSUE_TEMPLATE/first_rc_checklist.md)
- [.github/ISSUE_TEMPLATE/sub_rc_checklist.md](.github/ISSUE_TEMPLATE/sub_rc_checklist.md)
- [.github/workflows/numba_linux-64_conda_builder.yml](.github/workflows/numba_linux-64_conda_builder.yml)
- [.github/workflows/numba_linux-64_wheel_builder.yml](.github/workflows/numba_linux-64_wheel_builder.yml)
- [.github/workflows/numba_linux-aarch64_conda_builder.yml](.github/workflows/numba_linux-aarch64_conda_builder.yml)
- [.github/workflows/numba_linux-aarch64_wheel_builder.yml](.github/workflows/numba_linux-aarch64_wheel_builder.yml)
- [.github/workflows/numba_osx-arm64_conda_builder.yml](.github/workflows/numba_osx-arm64_conda_builder.yml)
- [.github/workflows/numba_osx-arm64_wheel_builder.yml](.github/workflows/numba_osx-arm64_wheel_builder.yml)
- [.github/workflows/numba_win-64_conda_builder.yml](.github/workflows/numba_win-64_conda_builder.yml)
- [.github/workflows/numba_win-64_wheel_builder.yml](.github/workflows/numba_win-64_wheel_builder.yml)
- [.github/workflows/test_matrix_evaluate.yml](.github/workflows/test_matrix_evaluate.yml)
- [.github/workflows/towncrier.yml](.github/workflows/towncrier.yml)
- [.github/workflows/upload_packages.yml](.github/workflows/upload_packages.yml)
- [azure-pipelines.yml](azure-pipelines.yml)
- [buildscripts/azure/azure-linux-macos.yml](buildscripts/azure/azure-linux-macos.yml)
- [buildscripts/azure/azure-windows.yml](buildscripts/azure/azure-windows.yml)
- [buildscripts/condarecipe.local/bld.bat](buildscripts/condarecipe.local/bld.bat)
- [buildscripts/condarecipe.local/build.sh](buildscripts/condarecipe.local/build.sh)
- [buildscripts/condarecipe.local/conda_build_config.yaml](buildscripts/condarecipe.local/conda_build_config.yaml)
- [buildscripts/condarecipe.local/run_test.bat](buildscripts/condarecipe.local/run_test.bat)
- [buildscripts/condarecipe.local/run_test.sh](buildscripts/condarecipe.local/run_test.sh)
- [buildscripts/gpuci/axis.yaml](buildscripts/gpuci/axis.yaml)
- [buildscripts/gpuci/build.sh](buildscripts/gpuci/build.sh)
- [buildscripts/incremental/MacOSX10.10.sdk.checksum](buildscripts/incremental/MacOSX10.10.sdk.checksum)
- [buildscripts/incremental/build.cmd](buildscripts/incremental/build.cmd)
- [buildscripts/incremental/build.sh](buildscripts/incremental/build.sh)
- [buildscripts/incremental/install_miniconda.sh](buildscripts/incremental/install_miniconda.sh)
- [buildscripts/incremental/test.sh](buildscripts/incremental/test.sh)
- [docs/source/developer/coding_guidelines.rst](docs/source/developer/coding_guidelines.rst)
- [docs/source/developer/contributing.rst](docs/source/developer/contributing.rst)
- [docs/source/developer/hashing.rst](docs/source/developer/hashing.rst)
- [docs/source/developer/index.rst](docs/source/developer/index.rst)
- [docs/source/developer/release.rst](docs/source/developer/release.rst)
- [docs/source/reference/fpsemantics.rst](docs/source/reference/fpsemantics.rst)
- [docs/source/reference/index.rst](docs/source/reference/index.rst)
- [docs/source/reference/support_tiers.rst](docs/source/reference/support_tiers.rst)
- [docs/source/reference/utils.rst](docs/source/reference/utils.rst)
- [docs/source/user/cfunc.rst](docs/source/user/cfunc.rst)
- [maint/requirements_pyrefly.txt](maint/requirements_pyrefly.txt)
- [maint/stubtest.py](maint/stubtest.py)
- [maint/stubtest/allowlist.txt](maint/stubtest/allowlist.txt)
- [maint/stubtest/mypy.ini](maint/stubtest/mypy.ini)
- [maint/stubtest/requirements_stubtest.txt](maint/stubtest/requirements_stubtest.txt)
- [numba/core/extending.pyi](numba/core/extending.pyi)
- [numba/core/imputils.py](numba/core/imputils.py)
- [numba/cuda/tests/cudapy/test_transpose.py](numba/cuda/tests/cudapy/test_transpose.py)
- [numba/runtests.py](numba/runtests.py)
- [numba/testing/__init__.py](numba/testing/__init__.py)
- [numba/testing/__main__.py](numba/testing/__main__.py)
- [numba/testing/loader.py](numba/testing/loader.py)
- [numba/testing/main.py](numba/testing/main.py)
- [numba/tests/__init__.py](numba/tests/__init__.py)
- [numba/tests/npyufunc/__init__.py](numba/tests/npyufunc/__init__.py)
- [numba/tests/test_api.py](numba/tests/test_api.py)
- [numba/tests/test_numconv.py](numba/tests/test_numconv.py)
- [numba/tests/test_runtests.py](numba/tests/test_runtests.py)
- [pyrefly.toml](pyrefly.toml)
- [runtests.py](runtests.py)

</details>



This page documents Numba's development workflow, testing infrastructure, and continuous integration/continuous deployment (CI/CD) processes. It provides technical details about how Numba's codebase is built, tested, and deployed across multiple platforms and environments.

## Development Workflow

Numba employs a comprehensive CI/CD system that tests across multiple combinations of Python versions, NumPy versions, and operating systems. The workflow is designed to catch regressions across the matrix of supported configurations.

```mermaid
flowchart TD
    subgraph "Development_Workflow"
        A["Code Changes"] --> B["Local Testing"]
        B --> C["Pull Request"]
        C --> D["CI/CD Pipeline"]
        D --> E["Code Review"]
        E --> F["Merge to Main"]
    end

    subgraph "CI_CD_Pipeline_Details"
        D --> G["Azure Pipelines<br>(Linux/Windows)"]
        D --> H["GitHub Actions<br>(Wheel/Conda Builders)"]
        D --> I["GPU CI<br>(CUDA testing)"]
        
        G --> J["setup_conda_environment.cmd/sh"]
        J --> K["python setup.py build_ext --inplace"]
        K --> L["numba.runtests"]
        
        L --> M["Shard tests based on<br>TEST_START_INDEX"]
    end
```

Sources: [azure-pipelines.yml:1-139](), [buildscripts/azure/azure-windows.yml:5-81](), [docs/source/developer/contributing.rst:112-117]()

## CI/CD Platform Architecture

Numba's CI/CD system primarily uses Azure Pipelines for core testing and GitHub Actions for packaging (wheels and conda packages). 

```mermaid
flowchart TD
    subgraph "CI_CD_Platform_Architecture"
        A["Azure Pipelines"] --> B["azure-pipelines.yml"]
        B --> C["azure-linux-macos.yml"]
        B --> D["azure-windows.yml"]
        
        E["GitHub Actions Packaging"] --> F["numba_linux-64_wheel_builder.yml"]
        E --> G["numba_osx-arm64_wheel_builder.yml"]
        E --> H["numba_win-64_wheel_builder.yml"]
        
        I["Test_Matrix_Execution"]
        I --> J["Linux: 17 Shards (0-16)"]
        I --> L["Windows: 4 Shards (17-20)"]
        
        M["numba.testing.main.parse_slice"] --> N["TEST_START_INDEX : TEST_COUNT"]
    end
```

Sources: [azure-pipelines.yml:6-133](), [buildscripts/azure/azure-windows.yml:15-30](), [numba/testing/main.py:91-122]()

### Test Matrix

Numba's test matrix spans multiple dimensions. Note that macOS testing on Azure is currently commented out as Azure does not support `osx-arm64` [azure-pipelines.yml:10-11](). Packaging and testing for `osx-arm64` is handled via GitHub Actions [ .github/workflows/numba_osx-arm64_wheel_builder.yml:1-5]().

| Platform | Python Versions | NumPy Versions | Special Configurations |
|----------|----------------|----------------|------------------------|
| Linux    | 3.10, 3.11, 3.12, 3.13, 3.14 | 1.23 - 2.4 | Coverage, Flake8, Pyrefly, SVML, Stubtest |
| Windows  | 3.10, 3.12, 3.13, 3.14 | 1.24 - 2.4 | Reduced testing mode |
| macOS (arm64)| 3.10 - 3.14 | 1.23 - 2.4 | Wheel/Conda builders |
| GPU (CUDA) | 3.10 - 3.12 | 1.24 - 2.1 | NVIDIA Bindings, Minor Version Compatibility |

Sources: [azure-pipelines.yml:38-133](), [buildscripts/azure/azure-windows.yml:11-30](), [buildscripts/gpuci/build.sh:38-42]()

## Testing Infrastructure

The testing infrastructure is built around `numba.runtests`, a custom test runner that wraps `unittest` to provide sharding, tagging, and parallel execution.

### Test Runner and Sharding
To reduce execution time in CI, tests are sharded using a CRC32-based selection mechanism. The `parse_slice` function in `numba/testing/main.py` converts a string like `index:count` into a filter [numba/testing/main.py:91-122]().

```mermaid
classDiagram
    class NumbaTestProgram {
        +multiprocess: bool
        +useslice: str
        +tags: list
        +runTests()
    }
    class TestLoader {
        +discover()
    }
    class TestLister {
        +run(test)
    }
    class SerialSuite {
        +addTest(test)
        +run(result)
    }
    NumbaTestProgram --> TestLoader : uses
    NumbaTestProgram --> TestLister : if -l flag
    NumbaTestProgram --> SerialSuite : for non-parallel tests
```

Sources: [numba/testing/main.py:192-212](), [numba/testing/main.py:124-140](), [numba/testing/main.py:142-163]()

### GPU Testing
CUDA testing is performed via `buildscripts/gpuci/build.sh`, which sets up a Mamba environment with specific `cudatoolkit` versions and runs `numba.cuda.tests` [buildscripts/gpuci/build.sh:54-93](). It tests various configurations such as `NUMBA_CUDA_USE_NVIDIA_BINDING` [buildscripts/gpuci/build.sh:22]().

## Package Building (CI/CD)

Numba uses GitHub Actions to build and validate wheels and conda packages for release.

### Wheel Building
Wheels are built using `manylinux2014` Docker containers for Linux [ .github/workflows/numba_linux-64_wheel_builder.yml:97-105]() and native runners for Windows and macOS.
1. **Dependency Installation**: Installing `llvmlite` and `numpy` [ .github/workflows/numba_win-64_wheel_builder.yml:81-87]().
2. **Build**: Running `python -m build --wheel --no-isolation` [ .github/workflows/numba_win-64_wheel_builder.yml:120]().
3. **Repair/Patch**: 
    - Linux: `repair_wheel_linux.sh` handles library repair [ .github/workflows/numba_linux-64_wheel_builder.yml:123-126]().
    - macOS: `patch_wheel_dylib.py` fixes library paths [ .github/workflows/numba_osx-arm64_wheel_builder.yml:133]().
4. **Validation**: `test_wheel_osx_arm64.py` or `twine check` is used to validate artifacts [ .github/workflows/numba_osx-arm64_wheel_builder.yml:139](), [ .github/workflows/numba_win-64_wheel_builder.yml:181]().

### Conda Building
Conda packages are built using `conda-build` with recipes in `buildscripts/condarecipe.local/` [ .github/workflows/numba_osx-arm64_conda_builder.yml:104-109]().

## Code Quality and Static Analysis

Numba enforces code quality through several automated checks:
- **Pyrefly**: Static analysis for Python code [azure-pipelines.yml:72]().
- **Stubtest**: Validating type stubs against implementation using `maint/stubtest/allowlist.txt` [azure-pipelines.yml:73]().
- **Flake8**: Linting for PEP 8 compliance [azure-pipelines.yml:48]().
- **Towncrier**: Managing changelog entries via PR fragments [ .github/workflows/towncrier.yml:1-5]().

Sources: [azure-pipelines.yml:44-51](), [azure-pipelines.yml:69-75]()

## Key Environment Variables

| Variable | Role |
|----------|------|
| `NUMBA_DEVELOPER_MODE` | Enables internal assertions and extra logging [buildscripts/incremental/test.sh:40](). |
| `NUMBA_ENABLE_CUDASIM` | Runs CUDA kernels on the CPU using the simulator [buildscripts/incremental/test.sh:113](). |
| `_NUMBA_REDUCED_TESTING` | Skips certain long-running tests to speed up CI [buildscripts/azure/azure-windows.yml:57](). |
| `NUMBA_THREADING_LAYER` | Selects the threading backend (tbb, omp, workqueue) [buildscripts/incremental/test.sh:50](). |
| `NUMBA_USE_TYPEGUARD` | Enables runtime type-checking during tests [docs/source/developer/contributing.rst:192](). |

Sources: [buildscripts/incremental/test.sh:38-58](), [buildscripts/azure/azure-windows.yml:54-68](), [docs/source/developer/contributing.rst:192-195]()

---

# Page: Core Compilation System

# Core Compilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [numba/core/base.py](numba/core/base.py)
- [numba/core/cgutils.py](numba/core/cgutils.py)
- [numba/core/compiler.py](numba/core/compiler.py)
- [numba/core/cpu.py](numba/core/cpu.py)
- [numba/core/debuginfo.py](numba/core/debuginfo.py)
- [numba/core/decorators.py](numba/core/decorators.py)
- [numba/core/fastmathpass.py](numba/core/fastmathpass.py)
- [numba/core/ir.py](numba/core/ir.py)
- [numba/core/lowering.py](numba/core/lowering.py)
- [numba/core/options.py](numba/core/options.py)
- [numba/core/typeinfer.py](numba/core/typeinfer.py)
- [numba/cuda/tests/cudapy/test_debuginfo.py](numba/cuda/tests/cudapy/test_debuginfo.py)
- [numba/cuda/tests/cudapy/test_lineinfo.py](numba/cuda/tests/cudapy/test_lineinfo.py)
- [numba/np/ufunc/array_exprs.py](numba/np/ufunc/array_exprs.py)
- [numba/tests/test_debuginfo.py](numba/tests/test_debuginfo.py)

</details>



The Core Compilation System in Numba transforms Python code into optimized machine code. This system is responsible for analyzing Python bytecode, inferring types, generating intermediate representations, applying optimizations, and ultimately producing efficient machine code via LLVM.

## Overall Architecture

The Numba compilation system takes Python functions and converts them into optimized machine code through a series of transformations managed by the `Dispatcher`. The process coordinates bytecode analysis, IR generation, and lowering to LLVM.

```mermaid
flowchart TD
    A["Python Function"] -->|"@jit/@njit decorator"| B["numba.core.dispatcher.Dispatcher"]
    B --> C["Cache Lookup"]
    C -->|"Cache Miss"| D["numba.core.compiler.Pipeline"]
    C -->|"Cache Hit"| L["Return Cached Function"]
    D --> E["numba.core.untyped_passes.ExtractByteCode"]
    E --> F["numba.core.untyped_passes.TranslateByteCode"]
    F --> G["numba.core.typed_passes.NopythonTypeInference"]
    G --> H["numba.core.compiler_machinery.PassManager (Transformations)"]
    H --> I["numba.core.lowering.BaseLower"]
    I --> J["LLVM IR / Machine Code"]
    J --> K["Cache Result"]
    K --> L
```

Sources:
[numba/core/compiler.py:12-35]()
[numba/core/lowering.py:25-50]()
[numba/core/decorators.py:27-40]()

## Key Components and Subsystems

### JIT Compilation Pipeline
The compilation pipeline is a sequence of stages that transform the function. It is orchestrated by the `numba.core.compiler.Pipeline` class (and associated `PassManager`), which executes a series of stages including the `nopython` frontend and backend. The pipeline uses `Flags` to configure behavior such as `nrt`, `boundcheck`, and `fastmath` [numba/core/compiler.py:42-142]().
For details, see [JIT Compilation Pipeline](#2.1).

### Bytecode Analysis and IR Generation
Numba does not compile Python source directly. Instead, it extracts bytecode using `ExtractByteCode` and translates it into Numba's own Intermediate Representation (IR) via `TranslateByteCode` [numba/core/compiler.py:14-15](). The IR is composed of blocks and statements defined in `numba.core.ir`, which include source location tracking through the `Loc` class [numba/core/ir.py:25-40]().
For details, see [Bytecode Analysis and IR Generation](#2.3).

### Type System and Inference
Since Numba produces machine code, every variable must have a concrete type. The `numba.core.typeinfer.TypeInference` engine uses a constraint-based algorithm (CPA) to propagate types across the IR [numba/core/typeinfer.py:1-13](). It uses `TypeVar` objects to track undecided types and unify them as constraints are propagated [numba/core/typeinfer.py:43-85]().
For details, see [Type System and Inference](#2.2).

### IR Transformations and Passes
Before lowering to LLVM, the IR undergoes several transformations. These include `ReconstructSSA` for static single assignment form [numba/core/compiler.py:23](), `InlineClosureLikes` [numba/core/compiler.py:17](), and `ParforPass` for automatic parallelization [numba/core/compiler.py:29]().
For details, see [IR Transformations and Passes](#2.4).

### Dispatcher and Caching
The `Dispatcher` is the entry point for JIT-compiled functions. It selects the appropriate compiled version (overload) based on the input argument types using an `OverloadSelector` [numba/core/base.py:27-35](). The `CompileResult` holds the final machine code and metadata, which can be serialized for disk-based caching [numba/core/compiler.py:189-210]().
For details, see [Dispatcher and Caching](#2.5).

## Code Generation Infrastructure

The transition from Numba IR to machine code is handled by the "Lowering" phase.

| Class | Responsibility | File |
| :--- | :--- | :--- |
| `BaseLower` | Orchestrates the translation of Numba IR blocks to LLVM IR. | [numba/core/lowering.py:25-30]() |
| `CPUContext` | Provides target-specific LLVM generation rules for the CPU. | [numba/core/cpu.py:35-41]() |
| `BaseContext` | Manages data models, registries, and the LLVM environment. | [numba/core/base.py:167-175]() |
| `JITCPUCodegen` | Handles LLVM module creation and execution engine management. | [numba/core/cpu.py:51-56]() |

```mermaid
flowchart LR
    subgraph "Numba IR Space"
        IR["numba.core.ir.FunctionIR"]
        VAR["numba.core.ir.Var"]
    end
    
    subgraph "Lowering Space"
        LOWER["numba.core.lowering.BaseLower"]
        CTX["numba.core.cpu.CPUContext"]
        DMM["numba.core.datamodel.DataModelManager"]
    end
    
    subgraph "LLVM Space"
        LLVM_MOD["llvmlite.ir.Module"]
        BUILDER["llvmlite.ir.IRBuilder"]
    end

    IR --> LOWER
    LOWER --> CTX
    CTX --> DMM
    LOWER --> BUILDER
    BUILDER --> LLVM_MOD
```

Sources:
[numba/core/lowering.py:30-60]()
[numba/core/cpu.py:35-55]()
[numba/core/base.py:167-200]()

## Performance and Debugging Features

The compilation system includes several auxiliary systems to aid performance and developer experience:
* **Debug Info**: Numba can emit DWARF debug information using `numba.core.debuginfo.DIBuilder`. This includes marking variables and source locations in the LLVM IR [numba/core/debuginfo.py:86-105]().
* **Exception Handling**: The system implements a custom exception propagation mechanism in `numba.core.lowering.BaseLower.return_exception` to bridge Python exceptions with native code [numba/core/lowering.py:165-171]().
* **Environment Management**: Compiled functions carry an `Environment` object that stores globals and constants. This is accessed during lowering via `EnvBody` structures [numba/core/cpu.py:28-32]().
* **Target Options**: User-facing decorators like `@jit` map options (e.g., `nogil`, `parallel`) to internal `Flags` using `TargetOptions` [numba/core/options.py:10-15]().

Sources:
[numba/core/lowering.py:159-180]()
[numba/core/cpu.py:164-171]()
[numba/core/compiler.py:42-142]()
[numba/core/debuginfo.py:28-58]()

---

# Page: JIT Compilation Pipeline

# JIT Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/developer/llvm_timings.rst](docs/source/developer/llvm_timings.rst)
- [docs/source/reference/jit-compilation.rst](docs/source/reference/jit-compilation.rst)
- [docs/source/user/examples.rst](docs/source/user/examples.rst)
- [docs/source/user/faq.rst](docs/source/user/faq.rst)
- [docs/source/user/parallel.rst](docs/source/user/parallel.rst)
- [docs/source/user/vectorize.rst](docs/source/user/vectorize.rst)
- [numba/core/base.py](numba/core/base.py)
- [numba/core/caching.py](numba/core/caching.py)
- [numba/core/codegen.py](numba/core/codegen.py)
- [numba/core/compiler.py](numba/core/compiler.py)
- [numba/core/compiler_lock.py](numba/core/compiler_lock.py)
- [numba/core/compiler_machinery.py](numba/core/compiler_machinery.py)
- [numba/core/cpu.py](numba/core/cpu.py)
- [numba/core/cpu_options.py](numba/core/cpu_options.py)
- [numba/core/decorators.py](numba/core/decorators.py)
- [numba/core/dispatcher.py](numba/core/dispatcher.py)
- [numba/core/event.py](numba/core/event.py)
- [numba/core/llvm_bindings.py](numba/core/llvm_bindings.py)
- [numba/core/options.py](numba/core/options.py)
- [numba/core/targetconfig.py](numba/core/targetconfig.py)
- [numba/core/typeconv/typeconv.py](numba/core/typeconv/typeconv.py)
- [numba/misc/llvm_pass_timings.py](numba/misc/llvm_pass_timings.py)
- [numba/tests/cache_usecases.py](numba/tests/cache_usecases.py)
- [numba/tests/cfunc_cache_usecases.py](numba/tests/cfunc_cache_usecases.py)
- [numba/tests/doc_examples/test_examples.py](numba/tests/doc_examples/test_examples.py)
- [numba/tests/doc_examples/test_llvm_pass_timings.py](numba/tests/doc_examples/test_llvm_pass_timings.py)
- [numba/tests/npyufunc/cache_usecases.py](numba/tests/npyufunc/cache_usecases.py)
- [numba/tests/npyufunc/test_caching.py](numba/tests/npyufunc/test_caching.py)
- [numba/tests/parfors_cache_usecases.py](numba/tests/parfors_cache_usecases.py)
- [numba/tests/test_boundscheck.py](numba/tests/test_boundscheck.py)
- [numba/tests/test_caching.py](numba/tests/test_caching.py)
- [numba/tests/test_cfunc.py](numba/tests/test_cfunc.py)
- [numba/tests/test_chrome_trace.py](numba/tests/test_chrome_trace.py)
- [numba/tests/test_compiler_flags.py](numba/tests/test_compiler_flags.py)
- [numba/tests/test_dispatcher.py](numba/tests/test_dispatcher.py)
- [numba/tests/test_event.py](numba/tests/test_event.py)
- [numba/tests/test_llvm_pass_timings.py](numba/tests/test_llvm_pass_timings.py)
- [numba/tests/test_parfors_caching.py](numba/tests/test_parfors_caching.py)
- [numba/tests/test_refop_pruning.py](numba/tests/test_refop_pruning.py)
- [numba/tests/test_vectorization.py](numba/tests/test_vectorization.py)

</details>



## Purpose and Scope

This document describes Numba's Just-In-Time (JIT) compilation pipeline, which transforms Python functions into optimized machine code. It covers the entire process from Python bytecode analysis through intermediate representation (IR) generation, type inference, optimization passes, and final machine code generation.

For information about the type system used during compilation, see [Type System and Inference](2.2).
For more details on bytecode analysis, see [Bytecode Analysis and IR Generation](2.3).
For information about the dispatcher mechanism and caching system, see [Dispatcher and Caching](2.5).

## High-Level Overview

When a function is decorated with Numba's `@jit`, `@njit`, or similar decorators, it undergoes a multi-stage compilation pipeline implemented through a series of passes in the compiler machinery. The `Dispatcher` manages these compiled overloads. [numba/core/dispatcher.py:190-202]()

**Compilation Pipeline Stages**

```mermaid
flowchart TB
    subgraph "Untyped Passes"
        A["ExtractByteCode"] --> B["TranslateByteCode"]
        B --> C["IRProcessing"]
        C --> D["InlineClosureLikes"]
        D --> E["GenericRewrites"]
        E --> F["WithLifting"]
        F --> G["InlineInlinables"]
        G --> H["ReconstructSSA"]
    end
    
    H --> I["NopythonTypeInference"]
    
    subgraph "Typed Passes"
        I --> J["NopythonRewrites"]
        J --> K["InlineOverloads"]
        K --> L["PreParforPass"]
        L --> M["ParforPass"]
        M --> N["ParforFusionPass"]
        N --> O["IRLegalization"]
        O --> P["NativeLowering / ParforLower"]
    end
    
    P --> Q["LLVM IR Generation"]
    Q --> R["Machine Code"]
    
    style I fill:#e1f5ff
    style P fill:#ffe1f5
```

**Key Pipeline Components**

The compilation pipeline is implemented via the `PassManager` class which orchestrates the execution of individual `FunctionPass` instances. [numba/core/compiler_machinery.py:12-12]() Each pass operates on the intermediate representation and may mutate the control flow graph (CFG). The core logic for selecting and running these passes is found in `numba.core.compiler`. [numba/core/compiler.py:12-38]()

Sources:
- [numba/core/compiler.py:12-38]()
- [numba/core/compiler_machinery.py:1-12]()
- [numba/core/dispatcher.py:190-202]()

## Bytecode Extraction and Analysis

The compilation begins with the `ExtractByteCode` pass which extracts Python bytecode from the function object.

**Bytecode Extraction Flow**

```mermaid
flowchart LR
    A["FunctionIdentity"] --> B["ByteCode.__init__"]
    B --> C["get_code_object()"]
    C --> D["code.co_code"]
    D --> E["_unpack_opargs()"]
    E --> F["List of ByteCodeInst"]
```

**Key Classes and Methods**

- `FunctionIdentity`: Represents a function's identity including module, function name, and source location. [numba/core/bytecode.py:23-31]()
- `ByteCode`: Parses and stores bytecode instructions from a Python code object. [numba/core/bytecode.py:279-389]()
- `ByteCodeInst`: Represents individual bytecode instructions with attributes `offset`, `opcode`, `arg`, `lineno`. [numba/core/bytecode.py:67-153]()
- `_unpack_opargs()`: Unpacks bytecode into individual instructions handling Python version differences. [numba/core/bytecode.py:162-221]()

The `ByteCode` class handles Python version-specific bytecode formats, including the transition from byte-addressed to word-addressed bytecode in Python 3.10+, and cache slot handling introduced in Python 3.12. [numba/core/bytecode.py:279-389]()

Sources:
- [numba/core/bytecode.py:23-221]()
- [numba/core/untyped_passes.py:14-14]()

## IR Generation via Interpreter

The `Interpreter` class translates bytecode and control flow information into Numba's intermediate representation (IR).

**IR Generation Architecture**

```mermaid
flowchart TD
    A["ByteCode"] --> B["Interpreter.interpret()"]
    B --> C["Flow.run()"]
    C --> D["AdaptDFA / AdaptCFA"]
    D --> E["FunctionIR creation"]
    E --> F["Populate ir.Block objects"]
    F --> G["Peephole optimizations"]
    G --> H["PostProcessor.run()"]
    H --> I["Final FunctionIR"]
```

**Key Classes and Methods**

- `Interpreter`: Translates bytecode to Numba IR. [numba/core/interpreter.py:1061-1873]()
  - `interpret(bytecode)`: Main entry point that produces a `FunctionIR` object. [numba/core/interpreter.py:1141-1191]()
- `FunctionIR`: Container for function IR. [numba/core/ir.py:1065-1244]()
  - Holds dictionary of `ir.Block` objects keyed by label. [numba/core/ir.py:1065-1080]()
- `Loc`: Source location information used throughout the IR. [numba/core/ir.py:25-68]()

**Peephole Optimizations**

The interpreter applies several peephole optimizations to improve generated IR:

- `peep_hole_call_function_ex_to_call_function_kw()`: Rewrites `CALL_FUNCTION_EX` bytecode patterns. [numba/core/interpreter.py:509-761]()
- `peep_hole_list_to_tuple()`: Converts list-building patterns to direct tuple construction. [numba/core/interpreter.py:764-1058]()

Sources:
- [numba/core/interpreter.py:45-1873]()
- [numba/core/ir.py:1065-1244]()

## Type Inference

After IR generation, the `NopythonTypeInference` pass determines types for all variables.

**Type Inference Flow**

```mermaid
flowchart TD
    A["FunctionIR"] --> B["TypeInferer.__init__()"]
    B --> C["seed_argument() for each arg"]
    C --> D["build_constraint()"]
    D --> E["propagate()"]
    E --> F["unify()"]
    F --> G["typemap, calltypes, restype"]
```

**Key Classes and Methods**

- `TypeVar`: Represents a type variable during inference, capable of holding a Numba type and locking it. [numba/core/typeinfer.py:43-134]()
- `ConstraintNetwork`: Manages and propagates type constraints. [numba/core/typeinfer.py:135-171]()
- `TypeInferer`: Main type inference engine. [numba/core/typeinfer.py:863-1050]()
  - `seed_argument(name, index, typ)`: Sets known types for function arguments. [numba/core/typeinfer.py:910-925]()
  - `propagate(errors)`: Iteratively executes constraints in the `ConstraintNetwork`. [numba/core/typeinfer.py:1020-1050]()

Sources:
- [numba/core/typeinfer.py:43-1050]()
- [numba/core/typed_passes.py:27-27]()

## IR Transformation and Optimization Passes

After type inference, the typed IR undergoes multiple transformation and optimization passes.

### NopythonRewrites
Applies various IR rewrites for nopython mode, such as simplifying control flow or performing dead code elimination. [numba/core/typed_passes.py:27-30]()

### InlineOverloads
Inlines `@overload` decorated functions and `@intrinsic` functions. [numba/core/typed_passes.py:31-31]()

### Loop Lifting
Loop lifting extracts loops into separate compiled functions to allow the surrounding code to run in object mode while the loop runs in nopython mode. This is enabled via the `enable_looplift` flag. [numba/core/compiler.py:45-49]()

### Parallel For-Loop Optimization (Parfors)
For functions with `parallel=True`, automatic parallelization is performed through a series of parfor passes:
- `PreParforPass`: Prepares IR for parallelization. [numba/core/typed_passes.py:28-28]()
- `ParforPass`: Main pass that creates `Parfor` IR nodes. [numba/core/typed_passes.py:29-29]()
- `ParforFusionPass`: Fuses adjacent parfors for better performance. [numba/core/typed_passes.py:34-34]()

Sources:
- [numba/core/compiler.py:42-164]()
- [numba/core/typed_passes.py:27-35]()

## LLVM Lowering and Code Generation

The final phase of the pipeline is lowering the Numba IR into LLVM IR and then to machine code.

**Lowering Architecture**

```mermaid
flowchart TD
    A["BaseLower.__init__"] --> B["lower()"]
    B --> C["lower_block()"]
    C --> D["lower_inst()"]
    D --> E["LLVM IR generation via IRBuilder"]
    E --> F["NativeLowering Pass"]
    F --> G["Codegen.compile_module()"]
    G --> H["Machine Code"]
```

**Key Components**

- `BaseContext`: Provides the target-specific environment for lowering. [numba/core/base.py:167-210]()
- `CPUContext`: Specializes `BaseContext` for CPU targets, managing external C math functions and NRT initialization. [numba/core/cpu.py:35-139]()
- `BaseLower`: The base class for lowering Numba IR to LLVM. [numba/core/lowering.py:25-117]()
  - `lower()`: Iterates through blocks and instructions to generate LLVM IR. [numba/core/lowering.py:188-200]()
- `JITCPUCodegen`: Handles the final compilation of LLVM modules into machine code using LLVM's JIT infrastructure. [numba/core/codegen.py:56-56]()

**Debug Information**

Numba can emit DWARF debug information during lowering if `debug=True` is set. [numba/core/base.py:187-188]()
- `DIBuilder`: Helper to build LLVM debuginfo metadata. [numba/core/debuginfo.py:86-201]()
- `mark_location()`: Associates an IR instruction with a source line number in the LLVM IR. [numba/core/debuginfo.py:37-40]()

Sources:
- [numba/core/lowering.py:25-200]()
- [numba/core/cpu.py:35-158]()
- [numba/core/base.py:167-210]()
- [numba/core/debuginfo.py:86-201]()
- [numba/core/codegen.py:56-56]()

## Compilation Result

The result of the pipeline is a `CompileResult` object, which encapsulates the compiled function and its environment.

- `CompileResult`: Holds the library, function descriptor, and environment. [numba/core/compiler.py:189-225]()
- `Environment`: Stores the Python execution environment (globals, constants) required by the compiled function. [numba/core/lowering.py:44-57]()

Sources:
- [numba/core/compiler.py:189-225]()
- [numba/core/lowering.py:44-57]()

---

# Page: Type System and Inference

# Type System and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/extending/index.rst](docs/source/extending/index.rst)
- [docs/source/extending/interval-example.rst](docs/source/extending/interval-example.rst)
- [docs/source/extending/low-level.rst](docs/source/extending/low-level.rst)
- [docs/source/reference/types.rst](docs/source/reference/types.rst)
- [docs/source/user/jitclass.rst](docs/source/user/jitclass.rst)
- [docs/upcoming_changes/10615.bug_fix.rst](docs/upcoming_changes/10615.bug_fix.rst)
- [numba/core/boxing.py](numba/core/boxing.py)
- [numba/core/ccallback.py](numba/core/ccallback.py)
- [numba/core/cgutils.py](numba/core/cgutils.py)
- [numba/core/datamodel/models.py](numba/core/datamodel/models.py)
- [numba/core/debuginfo.py](numba/core/debuginfo.py)
- [numba/core/extending.py](numba/core/extending.py)
- [numba/core/fastmathpass.py](numba/core/fastmathpass.py)
- [numba/core/ir.py](numba/core/ir.py)
- [numba/core/lowering.py](numba/core/lowering.py)
- [numba/core/typeinfer.py](numba/core/typeinfer.py)
- [numba/core/types/__init__.py](numba/core/types/__init__.py)
- [numba/core/types/abstract.py](numba/core/types/abstract.py)
- [numba/core/types/abstract.pyi](numba/core/types/abstract.pyi)
- [numba/core/types/function_type.py](numba/core/types/function_type.py)
- [numba/core/types/functions.py](numba/core/types/functions.py)
- [numba/core/types/misc.py](numba/core/types/misc.py)
- [numba/core/types/scalars.py](numba/core/types/scalars.py)
- [numba/core/typing/__init__.py](numba/core/typing/__init__.py)
- [numba/core/typing/asnumbatype.py](numba/core/typing/asnumbatype.py)
- [numba/core/typing/templates.py](numba/core/typing/templates.py)
- [numba/core/typing/typeof.py](numba/core/typing/typeof.py)
- [numba/core/utils.py](numba/core/utils.py)
- [numba/cpython/slicing.py](numba/cpython/slicing.py)
- [numba/cuda/tests/cudapy/test_debuginfo.py](numba/cuda/tests/cudapy/test_debuginfo.py)
- [numba/cuda/tests/cudapy/test_lineinfo.py](numba/cuda/tests/cudapy/test_lineinfo.py)
- [numba/experimental/jitclass/decorators.py](numba/experimental/jitclass/decorators.py)
- [numba/np/ufunc/array_exprs.py](numba/np/ufunc/array_exprs.py)
- [numba/tests/cffi_usecases.py](numba/tests/cffi_usecases.py)
- [numba/tests/ctypes_usecases.py](numba/tests/ctypes_usecases.py)
- [numba/tests/doc_examples/test_interval_example.py](numba/tests/doc_examples/test_interval_example.py)
- [numba/tests/doc_examples/test_jitclass.py](numba/tests/doc_examples/test_jitclass.py)
- [numba/tests/npyufunc/test_errors.py](numba/tests/npyufunc/test_errors.py)
- [numba/tests/test_asnumbatype.py](numba/tests/test_asnumbatype.py)
- [numba/tests/test_cffi.py](numba/tests/test_cffi.py)
- [numba/tests/test_conversion.py](numba/tests/test_conversion.py)
- [numba/tests/test_ctypes.py](numba/tests/test_ctypes.py)
- [numba/tests/test_debuginfo.py](numba/tests/test_debuginfo.py)
- [numba/tests/test_function_type.py](numba/tests/test_function_type.py)
- [numba/tests/test_slices.py](numba/tests/test_slices.py)
- [numba/tests/test_typeconv.py](numba/tests/test_typeconv.py)
- [numba/tests/test_typeinfer.py](numba/tests/test_typeinfer.py)
- [numba/tests/test_typenames.py](numba/tests/test_typenames.py)
- [numba/tests/test_typeof.py](numba/tests/test_typeof.py)

</details>



## Purpose and Scope

This document describes Numba's type system and type inference mechanism. The type system defines the internal representation of all data types that Numba can compile, including numbers, arrays, structures, and functions. The type inference engine analyzes Python bytecode to automatically determine the types of all variables and expressions in a function without requiring explicit type annotations.

For information about how types are used during code generation, see [JIT Compilation Pipeline](#2.1). For the NumPy-specific type integration details, see [NumPy Type System](#3.4).

## Type System Architecture

Numba maintains its own internal type system separate from Python's dynamic typing. This system is statically typed and designed to map efficiently to LLVM types during code generation.

### Core Type System Components

```mermaid
graph TB
    subgraph "Type Definition"
        TypeBase["types.Type<br/>(Base Class)"]
        TypeCache["_typecache<br/>(Type Registry)"]
    end
    
    subgraph "Scalar Types"
        Number["Number Types<br/>Integer/Float/Complex"]
        Boolean["types.Boolean"]
        NPTypes["NPDatetime/NPTimedelta"]
    end
    
    subgraph "Container Types"
        Array["types.Array"]
        Tuple["types.Tuple/UniTuple"]
        Record["types.Record"]
        List["types.List"]
        Set["types.Set"]
    end
    
    subgraph "Function Types"
        Dispatcher["types.Dispatcher"]
        Function["types.Function"]
        BoundFunc["types.BoundFunction"]
    end
    
    subgraph "Special Types"
        Optional["types.Optional"]
        Literal["types.Literal"]
        Omitted["types.Omitted"]
        Undefined["types.Undefined"]
    end
    
    TypeBase --> Number
    TypeBase --> Boolean
    TypeBase --> NPTypes
    TypeBase --> Array
    TypeBase --> Tuple
    TypeBase --> Record
    TypeBase --> List
    TypeBase --> Set
    TypeBase --> Dispatcher
    TypeBase --> Function
    TypeBase --> BoundFunc
    TypeBase --> Optional
    TypeBase --> Literal
    TypeBase --> Omitted
    TypeBase --> Undefined
    
    TypeCache -.manages.-> TypeBase
    
    style TypeBase fill:#e1f5ff
    style TypeCache fill:#ffe1f5
```

**Sources:** [numba/core/types/abstract.py:9-10](), [numba/core/types/functions.py:9-13](), [numba/core/types/misc.py:11-12]()

### Type Hierarchy

All Numba types inherit from the `types.Type` base class. Each type has:
- A unique `_code` for identification [numba/core/types/abstract.py:147-148]()
- A `key` property for hashing and equality comparison.
- A `name` property for display.
- A `is_precise()` method to check if the type is fully resolved [numba/core/types/abstract.py:156-160]().

| Type Category | Examples | Purpose |
|---------------|----------|---------|
| Number Types | `int8`, `int32`, `float64`, `complex128` | Scalar numeric values |
| Array Types | `Array(dtype, ndim, layout)` | NumPy arrays with specific element types |
| Tuple Types | `Tuple(types)`, `UniTuple(dtype, count)` | Fixed-size heterogeneous or homogeneous tuples |
| Record Types | `Record(fields, size, aligned)` | Structured data (NumPy structured arrays) |
| Optional Types | `Optional(type)` | Values that can be None |
| Function Types | `Function(template)`, `Dispatcher(obj)` | Callable objects |

**Sources:** [numba/core/typeinfer.py:24-31](), [numba/core/boxing.py:174-180](), [numba/core/typing/typeof.py:119-146]()

## Type Inference Engine

The type inference engine automatically determines types for all variables and expressions in a function by analyzing Python bytecode and applying typing rules.

### Type Inference Flow

```mermaid
graph TB
    subgraph "Input"
        Bytecode["Python Bytecode"]
        FuncIR["Untyped Function IR"]
        Annotations["Type Hints/Signatures"]
    end
    
    subgraph "Type Inference"
        TypeInferer["typeinfer.TypeInferer"]
        CN["ConstraintNetwork"]
        Propagate["Propagate Constraint"]
        Unify["Type Unification<br/>TypeVar.add_type()"]
    end
    
    subgraph "Typing Rules"
        TypingContext["typing.Context"]
        Templates["Typing Templates<br/>numba.core.typing.templates"]
        Registry["Type Registry"]
    end
    
    subgraph "Output"
        TypeMap["TypeMap<br/>(var → type)"]
        CallTypes["CallTypes<br/>(call → signature)"]
        Signature["Function Signature"]
    end
    
    Bytecode --> FuncIR
    FuncIR --> TypeInferer
    Annotations --> TypeInferer
    
    TypeInferer --> CN
    CN --> Propagate
    Propagate --> Unify
    
    Unify --> TypingContext
    TypingContext --> Templates
    TypingContext --> Registry
    
    Unify --> TypeMap
    Unify --> CallTypes
    Unify --> Signature
```

**Sources:** [numba/core/typeinfer.py:1-13](), [numba/core/typeinfer.py:135-153](), [numba/core/typeinfer.py:174-190]()

### Type Inference Process

The `TypeInferer` performs type inference through these steps:

1. **Seed initial types**: Lock types for arguments and constants [numba/core/typeinfer.py:87-109]().
2. **Build constraints**: Analyze IR nodes (assignments, calls, etc.) and append them to a `ConstraintNetwork` [numba/core/typeinfer.py:141-146]().
3. **Propagate constraints**: Iteratively call constraints to update `TypeVar` objects until no more changes occur [numba/core/typeinfer.py:147-171]().
4. **Unify types**: Resolve types at control flow merge points using `unify_pairs` [numba/core/typeinfer.py:72-83]().

**Sources:** [numba/core/typeinfer.py:1-13](), [numba/core/typeinfer.py:43-85]()

### Type Unification Rules

Numba uses rules to determine a common type that can represent multiple input types. This is essential for variables assigned different types in different branches.

| Type A | Type B | Unified Result | Logic |
|--------|--------|----------------|-------|
| `int8` | `uint8` | `int16` | Promotion to hold both ranges [numba/tests/test_typeinfer.py:96]() |
| `int16` | `uint16` | `int32` | Promotion [numba/tests/test_typeinfer.py:105]() |
| `uint64` | `int64` | `float64` | Precision loss accepted for range [numba/tests/test_typeinfer.py:130]() |
| `none` | `T` | `Optional(T)` | Wraps type in Optional [numba/tests/test_typeinfer.py:194]() |
| `bool` | `int32` | `int32` | Booleans are integers [numba/tests/test_typeinfer.py:160]() |

**Sources:** [numba/tests/test_typeinfer.py:86-131](), [numba/core/typeinfer.py:72-83]()

## Core Type Classes

### Number Types

Number types represent scalar numeric values with specific bit widths and signedness.

| Type Class | Examples | Attributes |
|------------|----------|------------|
| `Integer` | `int8`, `int32`, `int64` | `signed=True`, `bitwidth` |
| `Integer` | `uint8`, `uint32`, `uint64` | `signed=False`, `bitwidth` |
| `Float` | `float32`, `float64` | `bitwidth` |
| `Complex` | `complex64`, `complex128` | `bitwidth` |
| `Boolean` | `boolean` | Logical 1-bit value |

**Sources:** [numba/core/boxing.py:40-48](), [numba/core/boxing.py:65-72](), [numba/core/boxing.py:88-98]()

### Array Types

The `types.Array` class represents NumPy arrays. It tracks the element type, number of dimensions, and memory layout.

```python
# Array type definition
Array(dtype, ndim, layout, readonly=False, aligned=True)
```

**Sources:** [numba/tests/test_typeof.py:90-96](), [numba/core/boxing.py:174-180]()

### Record Types

The `types.Record` class represents structured data, mapping to NumPy structured dtypes. It stores field names, offsets, and types.

**Sources:** [numba/core/boxing.py:174-181](), [numba/tests/test_typeof.py:125-131]()

### Tuple Types

Numba supports two tuple variants:

**UniTuple (Homogeneous):**
```python
UniTuple(dtype, count)
# Example: UniTuple(int64, 2) for (1, 2)
```

**Tuple (Heterogeneous):**
```python
Tuple(types)
# Example: Tuple((int64, float64)) for (1, 2.5)
```

**Sources:** [numba/tests/test_typeof.py:187-194](), [numba/core/typing/templates.py:10-15]()

## NumPy Type Integration

Numba provides a bridge between NumPy's dynamic dtypes and Numba's static types.

### Type Conversion and typeof()

Numba uses `typeof_impl` to determine the Numba type of a Python object.

```mermaid
graph TB
    subgraph "Natural Language Space"
        PythonVal["Python Object (e.g., np.array)"]
        DtypeDesc["NumPy Dtype (e.g., 'f8')"]
    end
    
    subgraph "Code Entity Space"
        typeof_func["typeof() in special.py"]
        typeof_impl["typeof_impl() in typeof.py"]
        numpy_support["numpy_support.from_dtype()"]
        numba_type["Numba Type (e.g., types.float64)"]
    end
    
    PythonVal --> typeof_func
    typeof_func --> typeof_impl
    DtypeDesc --> numpy_support
    typeof_impl --> numba_type
    numpy_support --> numba_type
```

**Sources:** [numba/core/typing/typeof.py:12-13](), [numba/core/extending.py:12-13](), [numba/tests/test_typeof.py:15-20]()

### Boxing and Unboxing

Boxing and unboxing handle the transition between CPython objects and Numba's native representations.

| Numba Type | Boxing Function | Unboxing Function |
|------------|-----------------|-------------------|
| `Boolean` | `box_bool` [numba/core/boxing.py:21-23]() | `unbox_boolean` [numba/core/boxing.py:25-30]() |
| `Integer` | `box_integer` [numba/core/boxing.py:40-48]() | `unbox_integer` [numba/core/boxing.py:49-62]() |
| `Float` | `box_float` [numba/core/boxing.py:65-72]() | `unbox_float` [numba/core/boxing.py:74-85]() |
| `Complex` | `box_complex` [numba/core/boxing.py:88-98]() | `unbox_complex` [numba/core/boxing.py:100-121]() |
| `Record` | `box_record` [numba/core/boxing.py:174-180]() | `unbox_record` [numba/core/boxing.py:183-194]() |

**Sources:** [numba/core/boxing.py:1-122](), [numba/core/boxing.py:174-194]()

## Typing Templates and Overloads

Numba uses templates to define the typing behavior of functions and operations.

### Template Hierarchy

- **`Signature`**: Represents the argument and return types of a call [numba/core/typing/templates.py:27-35]().
- **`CallableTemplate`**: Base class for templates that can be called [numba/core/typing/templates.py:169-179]().
- **`ConcreteTemplate`**: A template with a fixed set of supported signatures [numba/core/typing/templates.py:163-166]().

```mermaid
graph TB
    subgraph "Template Registration"
        overload_dec["@overload decorator"]
        infer_global["infer_global()"]
        make_template["make_overload_template()"]
    end
    
    subgraph "Code Entities"
        templates_py["numba/core/typing/templates.py"]
        extending_py["numba/core/extending.py"]
        Signature_cls["Signature class"]
    end
    
    overload_dec --> extending_py
    extending_py --> make_template
    make_template --> templates_py
    templates_py --> Signature_cls
```

**Sources:** [numba/core/typing/templates.py:27-43](), [numba/core/extending.py:63-145](), [numba/core/extending.py:25-53]()

### Overload Resolution

The `@overload` decorator allows users to provide Numba implementations for existing functions [numba/core/extending.py:63-126](). During type inference, if a call to a function is encountered, the `TypeInferer` attempts to resolve the call by matching argument types against available templates.

**Sources:** [numba/core/extending.py:63-145](), [numba/core/typing/templates.py:163-180](), [numba/core/typeinfer.py:1-13]()

---

# Page: Bytecode Analysis and IR Generation

# Bytecode Analysis and IR Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/upcoming_changes/10618.performance.rst](docs/upcoming_changes/10618.performance.rst)
- [numba/core/analysis.py](numba/core/analysis.py)
- [numba/core/bytecode.py](numba/core/bytecode.py)
- [numba/core/byteflow.py](numba/core/byteflow.py)
- [numba/core/controlflow.py](numba/core/controlflow.py)
- [numba/core/funcdesc.py](numba/core/funcdesc.py)
- [numba/core/interpreter.py](numba/core/interpreter.py)
- [numba/core/itanium_mangler.py](numba/core/itanium_mangler.py)
- [numba/core/sigutils.py](numba/core/sigutils.py)
- [numba/core/ssa.py](numba/core/ssa.py)
- [numba/core/transforms.py](numba/core/transforms.py)
- [numba/core/withcontexts.py](numba/core/withcontexts.py)
- [numba/tests/test_analysis.py](numba/tests/test_analysis.py)
- [numba/tests/test_controlflow.py](numba/tests/test_controlflow.py)
- [numba/tests/test_flow_control.py](numba/tests/test_flow_control.py)
- [numba/tests/test_itanium_mangler.py](numba/tests/test_itanium_mangler.py)
- [numba/tests/test_mangling.py](numba/tests/test_mangling.py)
- [numba/tests/test_ssa.py](numba/tests/test_ssa.py)
- [numba/tests/test_try_except.py](numba/tests/test_try_except.py)
- [numba/tests/test_withlifting.py](numba/tests/test_withlifting.py)

</details>



This document explains how Numba analyzes Python bytecode and transforms it into its Intermediate Representation (IR). The bytecode analysis and IR generation phase is a fundamental part of Numba's compilation pipeline, occurring after function identification and before type inference.

## Overview

When compiling Python functions with Numba, the first technical challenge is to convert Python bytecode into a representation that enables optimization and efficient machine code generation. Numba does this by:

1. Analyzing Python bytecode to understand control flow.
2. Building a control flow graph (CFG).
3. Generating an intermediate representation (IR).
4. Performing transformations on the IR for optimization.

### Architecture Data Flow

The following diagram maps the high-level flow to the specific code entities responsible for each stage.

**Bytecode to IR Pipeline**
```mermaid
flowchart TD
    A["Python Function"] --> B["FunctionIdentity"]
    B --> C["ByteCode (bytecode.py)"]
    C --> D["Flow (byteflow.py)"]
    D --> E["CFGraph (controlflow.py)"]
    E --> F["Interpreter (interpreter.py)"]
    F --> G["Transformation Passes (transforms.py)"]
    G --> H["FunctionIR (ir.py)"]
```
Sources: [numba/core/bytecode.py:67-80](), [numba/core/byteflow.py:75-85](), [numba/core/interpreter.py:1532-1545]()

## ByteCode Analysis

### ByteCode Classes
Numba's bytecode analysis begins with classes that represent and process Python bytecode. The system must account for significant changes in Python's internal instruction format across versions (e.g., the introduction of 16-bit word addressing in 3.10 and cache slots in 3.12).

- `ByteCode`: Stores decoded bytecode and related information [numba/core/bytecode.py:279]().
- `ByteCodeInst`: Represents a single bytecode instruction, including offset, opcode, and jump targets [numba/core/bytecode.py:67]().
- `_unpack_opargs`: A version-specific generator that yields (offset, opcode, argument, next_offset) [numba/core/bytecode.py:164-182]().

The `ByteCodeInst` class calculates jump targets based on the Python version. For example, in Python 3.11+, backward jumps are handled differently than in previous versions [numba/core/bytecode.py:108-125](). Python 3.12 introduced cache slots which are accounted for during unpacking [numba/core/bytecode.py:194-200]().

Sources: [numba/core/bytecode.py:12-20](), [numba/core/bytecode.py:108-137](), [numba/core/bytecode.py:194-200]()

### Flow Analysis
The `Flow` class in `byteflow.py` performs data and control flow analysis by simulating execution. It gathers stack and control-flow information by partially interpreting each bytecode [numba/core/byteflow.py:75-90]().

**TraceRunner Simulation**
```mermaid
flowchart TD
    State["State (byteflow.py)"] -- "dispatch()" --> TR["TraceRunner (byteflow.py)"]
    TR -- "fork()" --> NewState["New Pending State"]
    TR -- "advance_pc()" --> State
    State -- "split_new_block()" --> Finished["Finished States"]
```

Key behaviors during flow analysis:
- **Stack Tracking**: Simulates the Python interpreter's stack to determine the depth and values at each PC [numba/core/byteflow.py:96-100]().
- **Exception Handling**: Detects `TRY` blocks and forks states to handle potential exception paths [numba/core/byteflow.py:145-171](). In Python 3.11+, it handles the exception table and stack adjustments specifically [numba/core/byteflow.py:144-152]().
- **Block Identification**: Identifies "blockers" like `FOR_ITER` or `SETUP_WITH` that force the creation of new basic blocks [numba/core/controlflow.py:11-18]().

Sources: [numba/core/byteflow.py:86-134](), [numba/core/byteflow.py:145-171](), [numba/core/controlflow.py:9-20]()

## Control Flow Graph

The `CFGraph` class represents the control flow graph. It is populated using the finished states from the `Flow` analysis [numba/core/byteflow.py:136]().

- **Nodes**: Basic blocks identified by their starting bytecode offset [numba/core/controlflow.py:103-108]().
- **Edges**: Links between blocks, including metadata like the number of stack pops required when traversing the edge [numba/core/controlflow.py:110-123]().
- **Analysis**: Computes dominators, post-dominators, and the dominance frontier, which are essential for SSA reconstruction [numba/core/controlflow.py:158-195]().

Sources: [numba/core/controlflow.py:91-101](), [numba/core/controlflow.py:158-195]()

## IR Generation

### Interpreter Class
The `Interpreter` class is the primary engine for generating Numba IR. It takes the results of the `Flow` analysis and translates bytecode into `ir.Inst` objects [numba/core/interpreter.py:1532]().

1. **Variable Management**: Uses `ir.Scope` to manage `ir.Var` instances [numba/core/interpreter.py:1536]().
2. **Assigner**: A helper class that tracks potential assignment simplifications (e.g., `$0.1 = x; y = $0.1` becomes `y = x`) [numba/core/interpreter.py:45-56]().
3. **Statement Generation**: Iterates through `block_infos` and generates IR for each bytecode [numba/core/interpreter.py:1560-1580]().
4. **Special Handling**: Includes logic for complex bytecode patterns like `CALL_FUNCTION_EX` with varying keyword argument sizes [numba/core/interpreter.py:122-207]().

Sources: [numba/core/interpreter.py:45-65](), [numba/core/interpreter.py:122-207](), [numba/core/interpreter.py:1532-1550]()

### SSA Reconstruction
After initial IR generation, the IR is typically in a non-SSA form with multiple assignments to the same variable name. The `reconstruct_ssa` function transforms this into Minimal SSA [numba/core/ssa.py:26-33]().

- **Violator Detection**: `_find_defs_violators` identifies variables assigned more than once or used where not dominated by a definition [numba/core/ssa.py:145-160]().
- **Phi Placement**: Uses iterated dominance frontiers (`_iterated_domfronts`) to place PHI nodes [numba/core/ssa.py:101-116]().
- **Variable Renaming**: `_fresh_vars` replaces violating assignments with fresh versions [numba/core/ssa.py:130-137]().

Sources: [numba/core/ssa.py:26-59](), [numba/core/ssa.py:101-116](), [numba/core/ssa.py:145-172]()

## Transformation Passes

### Loop Lifting
Loop lifting extracts top-level loops into separate functions. This is crucial for compiling functions that contain loops that Numba cannot otherwise compile in `nopython` mode [numba/core/transforms.py:19-22]().

- **Candidate Selection**: `_extract_loop_lifting_candidates` checks if a loop has a single entry, a single exit point, and no `yield` statements [numba/core/transforms.py:24-69]().
- **Variable Analysis**: `find_region_inout_vars` determines which variables must be passed as arguments to the lifted loop and which must be returned [numba/core/transforms.py:72-97]().
- **Dispatcher Creation**: Creates a `LiftedLoop` dispatcher for the extracted IR [numba/core/transforms.py:182-203]().

Sources: [numba/core/transforms.py:19-69](), [numba/core/transforms.py:72-97](), [numba/core/transforms.py:182-203]()

### With Lifting
`with_lifting` extracts the body of `with` statements. This is frequently used for `objmode` contexts [numba/core/transforms.py:370-380]().

- **WithContext**: Classes like `_ByPassContextType`, `_CallContextType`, and `_ObjModeContextType` define how the body is mutated [numba/core/withcontexts.py:68-154]().
- **Object Mode**: `_ObjModeContextType` allows a region of code to run in the Python interpreter while the rest of the function is compiled in `nopython` mode [numba/core/withcontexts.py:155-214]().

Sources: [numba/core/transforms.py:370-426](), [numba/core/withcontexts.py:68-154](), [numba/core/withcontexts.py:155-214]()

## Summary of Data Structures

| Entity | Role | Location |
| :--- | :--- | :--- |
| `ByteCode` | Decoded Python bytecode container | `bytecode.py` |
| `Flow` | Trace-based control/data flow analyzer | `byteflow.py` |
| `CFGraph` | Mathematical representation of control flow | `controlflow.py` |
| `Interpreter` | Bytecode-to-IR translator | `interpreter.py` |
| `Assigner` | IR-level assignment optimizer | `interpreter.py` |
| `FunctionIR` | Final IR object used by subsequent passes | `ir.py` |

Sources: [numba/core/bytecode.py:279](), [numba/core/byteflow.py:75](), [numba/core/controlflow.py:91](), [numba/core/interpreter.py:1532]()

---

# Page: IR Transformations and Passes

# IR Transformations and Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/upcoming_changes/10618.performance.rst](docs/upcoming_changes/10618.performance.rst)
- [numba/core/bytecode.py](numba/core/bytecode.py)
- [numba/core/byteflow.py](numba/core/byteflow.py)
- [numba/core/cgutils.py](numba/core/cgutils.py)
- [numba/core/controlflow.py](numba/core/controlflow.py)
- [numba/core/debuginfo.py](numba/core/debuginfo.py)
- [numba/core/fastmathpass.py](numba/core/fastmathpass.py)
- [numba/core/inline_closurecall.py](numba/core/inline_closurecall.py)
- [numba/core/interpreter.py](numba/core/interpreter.py)
- [numba/core/ir.py](numba/core/ir.py)
- [numba/core/ir_utils.py](numba/core/ir_utils.py)
- [numba/core/lowering.py](numba/core/lowering.py)
- [numba/core/postproc.py](numba/core/postproc.py)
- [numba/core/sigutils.py](numba/core/sigutils.py)
- [numba/core/transforms.py](numba/core/transforms.py)
- [numba/core/typed_passes.py](numba/core/typed_passes.py)
- [numba/core/typeinfer.py](numba/core/typeinfer.py)
- [numba/core/typing/builtins.py](numba/core/typing/builtins.py)
- [numba/core/untyped_passes.py](numba/core/untyped_passes.py)
- [numba/core/withcontexts.py](numba/core/withcontexts.py)
- [numba/cpython/builtins.py](numba/cpython/builtins.py)
- [numba/cpython/unsafe/numbers.py](numba/cpython/unsafe/numbers.py)
- [numba/cpython/unsafe/tuple.py](numba/cpython/unsafe/tuple.py)
- [numba/cuda/tests/cudapy/test_debuginfo.py](numba/cuda/tests/cudapy/test_debuginfo.py)
- [numba/cuda/tests/cudapy/test_device_func.py](numba/cuda/tests/cudapy/test_device_func.py)
- [numba/cuda/tests/cudapy/test_lineinfo.py](numba/cuda/tests/cudapy/test_lineinfo.py)
- [numba/np/types/datetime_registry.py](numba/np/types/datetime_registry.py)
- [numba/np/ufunc/array_exprs.py](numba/np/ufunc/array_exprs.py)
- [numba/parfors/parfor_lowering.py](numba/parfors/parfor_lowering.py)
- [numba/parfors/parfor_lowering_utils.py](numba/parfors/parfor_lowering_utils.py)
- [numba/stencils/stencil.py](numba/stencils/stencil.py)
- [numba/stencils/stencilparfor.py](numba/stencils/stencilparfor.py)
- [numba/tests/test_builtins.py](numba/tests/test_builtins.py)
- [numba/tests/test_closure.py](numba/tests/test_closure.py)
- [numba/tests/test_comprehension.py](numba/tests/test_comprehension.py)
- [numba/tests/test_controlflow.py](numba/tests/test_controlflow.py)
- [numba/tests/test_debuginfo.py](numba/tests/test_debuginfo.py)
- [numba/tests/test_flow_control.py](numba/tests/test_flow_control.py)
- [numba/tests/test_generators.py](numba/tests/test_generators.py)
- [numba/tests/test_ir_inlining.py](numba/tests/test_ir_inlining.py)
- [numba/tests/test_looplifting.py](numba/tests/test_looplifting.py)
- [numba/tests/test_try_except.py](numba/tests/test_try_except.py)
- [numba/tests/test_typingerror.py](numba/tests/test_typingerror.py)
- [numba/tests/test_unsafe_intrinsics.py](numba/tests/test_unsafe_intrinsics.py)
- [numba/tests/test_withlifting.py](numba/tests/test_withlifting.py)

</details>



## Purpose and Scope

This document describes the intermediate representation (IR) transformation passes that operate on Numba IR between bytecode translation and LLVM code generation. These passes perform optimizations, canonicalizations, and structural transformations that enable type inference and efficient code generation.

For information about bytecode analysis and initial IR generation, see [Bytecode Analysis and IR Generation](2.3). For details on type inference that runs between some of these passes, see [Type System and Inference](2.2). For parallelization transformations, see [Parallel Computing](4).

## Pass Organization and Infrastructure

Numba's compilation pipeline is organized as a sequence of transformation passes, each responsible for a specific aspect of IR manipulation. Passes are defined using the `FunctionPass` and `AnalysisPass` base classes from the compiler machinery.

### Pass Base Classes

The following diagram associates the compiler machinery classes with their specific pass implementations found in the codebase.

Title: Numba Pass Hierarchy and Entity Mapping
```mermaid
graph TB
    Pass["Pass (numba.core.compiler_machinery)"]
    FunctionPass["FunctionPass<br/>(Mutates IR)"]
    AnalysisPass["AnalysisPass<br/>(Computes Info)"]
    SSACompliantMixin["SSACompliantMixin<br/>(Requires SSA)"]
    
    Pass --> FunctionPass
    Pass --> AnalysisPass
    
    FunctionPass -.can mix with.-> SSACompliantMixin
    
    ExtractByteCode["ExtractByteCode<br/>(numba.core.untyped_passes)"]
    TranslateByteCode["TranslateByteCode<br/>(numba.core.untyped_passes)"]
    IRProcessing["IRProcessing<br/>(numba.core.untyped_passes)"]
    DeadBranchPrune["DeadBranchPrune<br/>(numba.core.untyped_passes)"]
    InlineClosureLikes["InlineClosureLikes<br/>(numba.core.untyped_passes)"]
    WithLifting["WithLifting<br/>(numba.core.untyped_passes)"]
    ReconstructSSA["reconstruct_ssa<br/>(numba.core.ssa)"]
    
    FunctionPass --> ExtractByteCode
    FunctionPass --> TranslateByteCode
    FunctionPass --> IRProcessing
    FunctionPass --> InlineClosureLikes
    FunctionPass --> WithLifting
    
    SSACompliantMixin --> DeadBranchPrune
    FunctionPass --> DeadBranchPrune
```
Sources: [numba/core/compiler_machinery.py:1-100](), [numba/core/untyped_passes.py:6-24](), [numba/core/ssa.py:26-33]()

### Pass Registration and Metadata

Passes are registered using the `@register_pass` decorator, which specifies metadata about the pass's behavior:

| Pass Attribute | Description |
|----------------|-------------|
| `mutates_CFG` | Whether the pass changes the control flow graph structure |
| `analysis_only` | Whether the pass only computes information without modifying IR |
| `_name` | Unique identifier for the pass |

Sources: [numba/core/untyped_passes.py:52-55](), [numba/core/untyped_passes.py:72-75](), [numba/core/untyped_passes.py:111-114]()

## Pre-Type-Inference Transformation Pipeline

The following sequence represents the typical order of passes in an untyped pipeline. The `Interpreter` first generates IR from bytecode, followed by a series of cleanup and normalization passes.

Title: Untyped Pipeline Flow
```mermaid
graph LR
    BC["ByteCode"] --> Extract["ExtractByteCode"]
    Extract --> Translate["TranslateByteCode"]
    Translate --> FixArgs["FixupArgs"]
    FixArgs --> IRProc["IRProcessing"]
    IRProc --> GenRewrites["GenericRewrites"]
    GenRewrites --> SemConst["RewriteSemanticConstants"]
    SemConst --> DeadBranch["DeadBranchPrune"]
    DeadBranch --> InlineClosure["InlineClosureLikes"]
    InlineClosure --> WithLift["WithLifting"]
    WithLift --> TypeInf["Type Inference"]
```
Sources: [numba/core/untyped_passes.py:53-214](), [numba/core/interpreter.py:1530-1550]()

## SSA Form Reconstruction

The `reconstruct_ssa` function converts IR into Static Single Assignment (SSA) form. This ensures each variable has exactly one definition site, which is a prerequisite for many optimization passes.

### SSA Reconstruction Logic Mapping
The implementation uses a dominance-frontier-based algorithm to insert Phi nodes and rename variables.

Title: SSA Reconstruction Logic Mapping
```mermaid
graph TB
    subgraph "Logic Flow (numba.core.ssa)"
        RunSSA["_run_ssa"]
        FindViolators["_find_defs_violators"]
        FreshVars["_fresh_vars"]
        FixVars["_fix_ssa_vars"]
        ComputePhi["_compute_phi_locations"]
        IterDF["_iterated_domfronts"]
    end

    subgraph "IR Entities"
        Blocks["ir.Block"]
        Assign["ir.Assign"]
        Phi["ir.Expr(op='phi')"]
    end

    RunSSA --> FindViolators
    FindViolators --> FreshVars
    FreshVars --> FixVars
    FixVars --> ComputePhi
    ComputePhi --> IterDF
    
    FixVars -.inserts.-> Phi
    Phi -.into.-> Blocks
    FreshVars -.modifies.-> Assign
```
Sources: [numba/core/ssa.py:26-33](), [numba/core/ssa.py:47-80](), [numba/core/ssa.py:145-172]()

### Key Components

| Function/Class | Purpose |
|-----------|---------|
| `_find_defs_violators` | Identify variables assigned multiple times or uses not dominated by a single definition. [numba/core/ssa.py:145-172]() |
| `_fresh_vars` | Rewrite assignments to put fresh variable names for each definition site. [numba/core/ssa.py:130-137]() |
| `_fix_ssa_vars` | Insert phi nodes and rewrite all uses of a variable to point to the reaching definition. [numba/core/ssa.py:83-98]() |
| `_iterated_domfronts` | Compute iterated dominance frontiers (DF+) using the CFG. [numba/core/ssa.py:101-117]() |

## Dead Branch Pruning

The `DeadBranchPrune` pass eliminates branches that can be statically determined as never taken based on constant/literal evaluation. This is critical for supporting features like `if isinstance(...)` or `if config.DEBUG` without incurring runtime overhead or compilation failures in the "dead" path.

Sources: [numba/core/untyped_passes.py:155-183](), [numba/core/untyped_passes.py:134-152]()

## Loop Lifting

Loop lifting extracts loops into separate compiled functions. This is primarily used in `object mode` when `looplift=True` is enabled. If a loop can be compiled in `nopython` mode even if the surrounding function cannot, Numba "lifts" the loop out.

### Implementation Details
- `find_setupwiths`: Identifies loop structures and context managers suitable for lifting. [numba/core/transforms.py:1-50]()
- Conditions for lifting:
    1. The loop must have a single exit point.
    2. The loop cannot contain `yield` statements.
    3. All variables modified inside the loop that are used outside must be identified as outputs.

Sources: [numba/core/untyped_passes.py:41-49](), [numba/tests/test_looplifting.py:32-130]()

## With-Statement Lifting

The `WithLifting` pass extracts the body of a `with` statement into a separate function. This is notably used for the `objmode` context manager to allow running specific blocks in object mode while the surrounding function remains in nopython mode.

- **Implementation**: `numba.core.transforms.with_lifting` performs the IR surgery to replace the `with` block with a call to a generated function containing the lifted body. [numba/core/transforms.py:100-250]()
- **Use Case**: Bypassing nopython limitations for specific sections (e.g., I/O or unsupported libraries). [numba/tests/test_withlifting.py:7-13]()

Sources: [numba/core/untyped_passes.py:27](), [numba/tests/test_withlifting.py:202-206]()

## Closure and Function Inlining

### InlineClosureLikes
This pass detects `make_function` calls (closures) and inlines their body directly into the caller if the closure is called immediately. This is essential for resolving higher-order functions like `map` or `filter` when the function argument is a local lambda.

Sources: [numba/core/untyped_passes.py:186-214](), [numba/core/inline_closurecall.py:1-100]()

### Typed Inlining
After type inference, Numba can perform more aggressive inlining because the exact signatures of called functions are known.
- `numba.core.inline_closurecall.inline_closure_call`: The core utility used to merge the IR of a callee into the caller's IR, handling variable name mapping and block label offsets. [numba/core/inline_closurecall.py:50-150]()

Sources: [numba/core/typed_passes.py:22-30](), [numba/tests/test_ir_inlining.py:1-50]()

## Post-Processing and Legalization

### PostProcessor
The `PostProcessor` runs as part of `IRProcessing`. It performs basic cleanup including:
- Building variable definition tables via `build_definitions`. [numba/core/ir_utils.py:16-20]()
- Running `postproc.PostProcessor.run()` to canonicalize the IR. [numba/core/postproc.py:1-100]()

Sources: [numba/core/untyped_passes.py:112-130]()

### IRLegalization
A typed pass that ensures the IR is in a valid state before lowering to LLVM. It checks for:
- **Return Type Validity**: Only accepts array return types if they were passed in as arguments (when NRT is disabled). [numba/core/typed_passes.py:129-160]()
- **Function Objects**: Rejects returning raw function objects in nopython mode. [numba/core/typed_passes.py:161-165]()

Sources: [numba/core/typed_passes.py:107-171](), [numba/core/ir_utils.py:22-25]()

---

# Page: Dispatcher and Caching

# Dispatcher and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [numba/_devicearray.cpp](numba/_devicearray.cpp)
- [numba/_dispatcher.cpp](numba/_dispatcher.cpp)
- [numba/_dynfunc.c](numba/_dynfunc.c)
- [numba/core/caching.py](numba/core/caching.py)
- [numba/core/callconv.py](numba/core/callconv.py)
- [numba/core/compiler_lock.py](numba/core/compiler_lock.py)
- [numba/core/compiler_machinery.py](numba/core/compiler_machinery.py)
- [numba/core/dispatcher.py](numba/core/dispatcher.py)
- [numba/core/event.py](numba/core/event.py)
- [numba/core/pylowering.py](numba/core/pylowering.py)
- [numba/core/pythonapi.py](numba/core/pythonapi.py)
- [numba/core/runtime/_nrt_python.c](numba/core/runtime/_nrt_python.c)
- [numba/core/serialize.py](numba/core/serialize.py)
- [numba/experimental/jitclass/_box.c](numba/experimental/jitclass/_box.c)
- [numba/mviewbuf.c](numba/mviewbuf.c)
- [numba/np/ufunc/_internal.c](numba/np/ufunc/_internal.c)
- [numba/tests/cache_usecases.py](numba/tests/cache_usecases.py)
- [numba/tests/cfunc_cache_usecases.py](numba/tests/cfunc_cache_usecases.py)
- [numba/tests/npyufunc/cache_usecases.py](numba/tests/npyufunc/cache_usecases.py)
- [numba/tests/npyufunc/test_caching.py](numba/tests/npyufunc/test_caching.py)
- [numba/tests/parfors_cache_usecases.py](numba/tests/parfors_cache_usecases.py)
- [numba/tests/serialize_usecases.py](numba/tests/serialize_usecases.py)
- [numba/tests/test_boundscheck.py](numba/tests/test_boundscheck.py)
- [numba/tests/test_caching.py](numba/tests/test_caching.py)
- [numba/tests/test_cfunc.py](numba/tests/test_cfunc.py)
- [numba/tests/test_chrome_trace.py](numba/tests/test_chrome_trace.py)
- [numba/tests/test_dispatcher.py](numba/tests/test_dispatcher.py)
- [numba/tests/test_event.py](numba/tests/test_event.py)
- [numba/tests/test_exceptions.py](numba/tests/test_exceptions.py)
- [numba/tests/test_object_mode.py](numba/tests/test_object_mode.py)
- [numba/tests/test_parfors_caching.py](numba/tests/test_parfors_caching.py)
- [numba/tests/test_serialize.py](numba/tests/test_serialize.py)
- [numba/tests/test_vectorization.py](numba/tests/test_vectorization.py)

</details>



This page documents Numba's Dispatcher and Caching systems, which are central components in Numba's JIT compilation architecture. The Dispatcher manages multiple compiled specialized versions of functions (overloads) for different input types, while the Caching system persists these compiled overloads to disk for reuse across program executions.

## Dispatcher Overview

The `Dispatcher` is the primary entry point for Numba-compiled functions. When a function is decorated with `@jit` or `@njit`, Numba creates an instance of a `Dispatcher` subclass (typically `_DispatcherBase` in [numba/core/dispatcher.py:190](), which inherits from the C++ implementation in `_dispatcher.Dispatcher` defined in [numba/_dispatcher.cpp]()).

### Natural Language to Code Entity Mapping: Dispatcher Flow

```mermaid
flowchart TD
    A["Python Function Call"] --> B["_dispatcher.Dispatcher::__call__"]
    B --> C["_dispatcher.Dispatcher::resolve"]
    C --> D{"Overload Found?"}
    D -->|"Yes"| E["Execute Native Code"]
    D -->|"No"| F["Dispatcher._compile_for_args"]
    F --> G["_FunctionCompiler.compile"]
    G --> H["compiler.compile_extra"]
    H --> I["Update Dispatcher.overloads"]
    I --> E
```
Sources: [numba/core/dispatcher.py:190-210](), [numba/_dispatcher.cpp:1134-1250](), [numba/core/dispatcher.py:79-116]()

The `Dispatcher` maintains an `overloads` dictionary mapping `Signature` objects to `CompileResult` objects [numba/core/dispatcher.py:202-202](). When called, the dispatcher performs the following:
1. **Type Discovery**: Uses `typeof` to determine the Numba types of the arguments [numba/core/dispatcher.py:20-20]().
2. **Resolution**: Checks if a compiled version for these types already exists in the `overloads` cache. This resolution logic is implemented in C++ for performance [numba/_dispatcher.cpp:1134-1150]().
3. **Compilation**: If no match is found, it triggers the `_FunctionCompiler` to generate a new specialization [numba/core/dispatcher.py:43-55]().

## Function Specialization and Overloads

The Dispatcher creates specialized implementations for each unique combination of argument types. This is managed by `_FunctionCompiler` or `_GeneratedFunctionCompiler` for `@generated_jit` [numba/core/dispatcher.py:128-133]().

### Dispatcher Entity Relationship

```mermaid
classDiagram
    class Dispatcher {
        +py_func: function
        +overloads: OrderedDict
        +targetdescr: TargetDescriptor
        +compile(sig)
        +recompile()
    }
    class _FunctionCompiler {
        +py_func: function
        +pysig: inspect.Signature
        +compile(args, return_type)
        +_compile_core(args, return_type)
    }
    class CompileResult {
        +entry_point: function
        +signature: Signature
        +library: Library
        +fndesc: FunctionDescriptor
    }
    Dispatcher "1" *-- "1" _FunctionCompiler : uses
    Dispatcher "1" o-- "*" CompileResult : stores
```
Sources: [numba/core/dispatcher.py:190-210](), [numba/core/dispatcher.py:43-55](), [numba/core/dispatcher.py:79-116]()

The `Dispatcher` handles ambiguous matches by checking the "closeness" of types using the `default_type_manager` [numba/core/dispatcher.py:198-199](). If multiple overloads match (e.g., calling a function with `int32` when `int64` and `float64` overloads exist), the dispatcher attempts to find the best fit or raises a `TypeError` [numba/tests/test_dispatcher.py:160-180]().

## Caching System Architecture

Numba's caching system allows compiled code to survive between different Python sessions. It is activated by setting `cache=True` in the `@jit` decorator. The core logic resides in `numba.core.caching`.

### Natural Language to Code Entity Mapping: Caching Hierarchy

```mermaid
flowchart LR
    subgraph "Logic Space"
        A["FunctionCache"] --> B["CompileResultCacheImpl"]
        B --> C["IndexDataCacheFile"]
    end
    subgraph "Storage Space"
        C --> D["CacheLocator"]
        D --> E["InTreeCacheLocator"]
        D --> F["UserWideCacheLocator"]
        D --> G["ZipCacheLocator"]
        D --> H["UserProvidedCacheLocator"]
    end
```
Sources: [numba/core/caching.py:40-80](), [numba/core/caching.py:103-130](), [numba/core/caching.py:192-212]()

### Cache Locators
Numba determines where to save `.nbi` (index) and `.nbc` (data) files using a list of locators:
- **`UserProvidedCacheLocator`**: Points to the directory specified in `numba.config.CACHE_DIR` [numba/core/caching.py:192-212]().
- **`InTreeCacheLocator`**: Attempts to use the `__pycache__` directory relative to the source file [numba/core/caching.py:214-228]().
- **`UserWideCacheLocator`**: Falls back to a user-specific directory (e.g., via `AppDirs`) if the source directory is read-only [numba/core/caching.py:241-255]().
- **`ZipCacheLocator`**: Used when the source is inside a zip file [numba/core/caching.py:321-340]().

## Cache Keys and Invalidation

To ensure a cached function is still valid, Numba generates a complex cache key. A cache miss occurs if any of these change:

| Component | Logic / Implementation |
| :--- | :--- |
| **Bytecode Hash** | A hash of the function's Python bytecode and constants [numba/core/caching.py:725-730](). |
| **Environment** | Includes Python version, Numba version, and `llvmlite` version [numba/core/caching.py:730-735](). |
| **CPU Features** | The specific instruction set (e.g., AVX2, SSE4.2) of the machine [numba/core/caching.py:735-740](). |
| **Closure Variables** | Hashes of captured variables in the function's closure [numba/core/caching.py:740-743](). |

Sources: [numba/core/caching.py:725-743](), [numba/tests/test_caching.py:458-487]()

## Dispatcher and Caching Integration

The `Dispatcher` interacts with `FunctionCache` (or `NullCache` if caching is disabled [numba/core/dispatcher.py:22]()) during the compilation phase.

```mermaid
sequenceDiagram
    participant D as Dispatcher
    participant FC as FunctionCache
    participant Comp as Compiler
    
    D->>FC: load_overload(sig)
    alt Cache Hit
        FC-->>D: CompileResult
    else Cache Miss
        D->>Comp: compile_extra()
        Comp-->>D: CompileResult
        D->>FC: save_overload(sig, CompileResult)
    end
```
Sources: [numba/core/dispatcher.py:80-112](), [numba/core/caching.py:50-60]()

## Limitations and Special Cases

### Non-Cacheable Functions
Numba will refuse to cache functions in several scenarios to avoid silent failures or invalid state:
- **Lifted Loops**: Functions containing loops that were "lifted" into separate dispatchers cannot be cached [numba/core/caching.py:444-450]().
- **Dynamic Globals**: If a function refers to global variables that are not constant or cannot be reliably hashed [numba/core/caching.py:455-460]().
- **Object Mode**: Caching is primarily designed for `nopython` mode; functions falling back to object mode often have serialization issues [numba/core/caching.py:620-630]().

### Parallelism
When `parallel=True` is used with `cache=True`, the caching system ensures that the thread-count-dependent code (like `parfors`) is handled. The system is designed so that the cache is independent of the number of threads used during the initial compilation [numba/tests/test_parfors_caching.py:50-83]().

### Dispatcher Events
Numba provides an event system to monitor dispatcher activity. The `"numba:compile"` event is broadcast whenever a dispatcher begins or ends a compilation task, providing data about the dispatcher, arguments, and return types [numba/core/event.py:7-14]().

Sources: [numba/core/caching.py:444-460](), [numba/core/event.py:7-14](), [numba/tests/test_parfors_caching.py:50-83]()

---

# Page: NumPy Integration

# NumPy Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/numpysupported.rst](docs/source/reference/numpysupported.rst)
- [numba/core/typing/arraydecl.py](numba/core/typing/arraydecl.py)
- [numba/core/typing/npydecl.py](numba/core/typing/npydecl.py)
- [numba/cpython/charseq.py](numba/cpython/charseq.py)
- [numba/np/arraymath.py](numba/np/arraymath.py)
- [numba/np/arrayobj.py](numba/np/arrayobj.py)
- [numba/np/npyimpl.py](numba/np/npyimpl.py)
- [numba/np/numpy_support.py](numba/np/numpy_support.py)
- [numba/np/ufunc/_ufunc.c](numba/np/ufunc/_ufunc.c)
- [numba/np/ufunc/decorators.py](numba/np/ufunc/decorators.py)
- [numba/np/ufunc/dufunc.py](numba/np/ufunc/dufunc.py)
- [numba/np/ufunc/gufunc.py](numba/np/ufunc/gufunc.py)
- [numba/np/ufunc/ufunc_base.py](numba/np/ufunc/ufunc_base.py)
- [numba/np/ufunc/ufuncbuilder.py](numba/np/ufunc/ufuncbuilder.py)
- [numba/tests/npyufunc/test_dufunc.py](numba/tests/npyufunc/test_dufunc.py)
- [numba/tests/npyufunc/test_gufunc.py](numba/tests/npyufunc/test_gufunc.py)
- [numba/tests/npyufunc/test_update_inplace.py](numba/tests/npyufunc/test_update_inplace.py)
- [numba/tests/test_array_manipulation.py](numba/tests/test_array_manipulation.py)
- [numba/tests/test_array_methods.py](numba/tests/test_array_methods.py)
- [numba/tests/test_array_reductions.py](numba/tests/test_array_reductions.py)
- [numba/tests/test_dyn_array.py](numba/tests/test_dyn_array.py)
- [numba/tests/test_fancy_indexing.py](numba/tests/test_fancy_indexing.py)
- [numba/tests/test_indexing.py](numba/tests/test_indexing.py)
- [numba/tests/test_np_functions.py](numba/tests/test_np_functions.py)

</details>



## Purpose and Scope

This document describes how Numba integrates with NumPy to provide high-performance compilation of NumPy array operations. It covers the type system bridge between NumPy dtypes and Numba types, the typing and lowering infrastructure for NumPy functions and array operations, universal function (ufunc) support, and memory management through the Numba Runtime (NRT).

For information about automatic parallelization of NumPy operations, see [Parallel Computing](#4). For CUDA array support, see [CUDA GPU Support](#5).

---

## Architecture Overview

Numba's NumPy integration follows a three-layer architecture: typing, type system representation, and lowering to LLVM IR.

### High-Level Flow

```mermaid
graph TB
    subgraph "User_Code"
        NPFUNC["np.sum(arr)<br/>np.mean(arr)<br/>np.dot(a, b)"]
        METHODS["arr.sum()<br/>arr.reshape()<br/>arr[index]"]
        UFUNCS["np.add(a, b)<br/>np.sin(x)<br/>Broadcasting"]
    end
    
    subgraph "Typing_Layer"
        NPYDECL["npydecl.py<br/>NumPy function typing<br/>Numpy_rules_ufunc"]
        ARRAYDECL["arraydecl.py<br/>Array method typing<br/>get_array_index_type"]
        NPSUPPORT["numpy_support.py<br/>from_dtype()<br/>as_dtype()"]
    end
    
    subgraph "Type_System"
        ARRAYTYPES["types.Array<br/>types.Record<br/>types.Buffer"]
        UFUNCDB["ufunc_db<br/>ufunc_find_matching_loop<br/>supported_ufunc_loop"]
    end
    
    subgraph "Lowering_Layer"
        ARRAYOBJ["arrayobj.py<br/>make_array()<br/>populate_array()<br/>getitem/setitem"]
        ARRAYMATH["arraymath.py<br/>array_sum()<br/>array_mean()<br/>array_prod()"]
    end
    
    subgraph "Code_Generation"
        CGUTILS["cgutils.py<br/>Code gen utilities"]
        NRT["Numba Runtime<br/>Memory management<br/>Reference counting"]
    end
    
    NPFUNC --> NPYDECL
    METHODS --> ARRAYDECL
    UFUNCS --> NPYDECL
    
    NPYDECL --> ARRAYTYPES
    ARRAYDECL --> ARRAYTYPES
    NPYDECL --> UFUNCDB
    
    ARRAYTYPES --> NPSUPPORT
    ARRAYTYPES --> ARRAYOBJ
    ARRAYTYPES --> ARRAYMATH
    
    ARRAYOBJ --> CGUTILS
    ARRAYMATH --> CGUTILS
    
    CGUTILS --> NRT
```

**Sources:** [numba/np/arrayobj.py:1-45](), [numba/np/arraymath.py:1-32](), [numba/core/typing/arraydecl.py:1-20]()

---

## Type System Bridge

### dtype to Type Conversion

The `numpy_support.py` module provides bidirectional conversion between NumPy dtypes and Numba types through `from_dtype()` and `as_dtype()` functions.

```mermaid
graph LR
    subgraph "NumPy_dtypes"
        NPD1["np.dtype('float64')"]
        NPD2["np.dtype('int32')"]
        NPD3["np.dtype('complex128')"]
        NPD4["np.dtype([('a','f8'),('b','i4')])"]
    end
    
    subgraph "Numba_Types"
        NBT1["types.float64"]
        NBT2["types.int32"]
        NBT3["types.complex128"]
        NBT4["types.Record"]
    end
    
    NPD1 -->|"from_dtype()"| NBT1
    NPD2 -->|"from_dtype()"| NBT2
    NPD3 -->|"from_dtype()"| NBT3
    NPD4 -->|"from_dtype()"| NBT4
    
    NBT1 -->|"as_dtype()"| NPD1
    NBT2 -->|"as_dtype()"| NPD2
    NBT3 -->|"as_dtype()"| NPD3
    NBT4 -->|"as_dtype()"| NPD4
```

**Key Mapping Concepts:**

| Numba Type | NumPy Equivalent | Implementation |
|------------|------------------|----------------|
| `types.Array` | `np.ndarray` | [numba/np/arrayobj.py:66-123]() |
| `types.Record` | Structured `np.dtype` | [numba/np/numpy_support.py:161-185]() |
| `types.Integer` | `np.int8..64` | [docs/source/reference/numpysupported.rst:42-42]() |
| `NPDatetime` | `np.datetime64` | [numba/np/numpy_support.py:70-83]() |

**Sources:** [numba/np/numpy_support.py:85-114](), [numba/np/numpy_support.py:116-159](), [docs/source/reference/numpysupported.rst:37-49]()

---

## Array Type System

### Array Type Representation

Numba represents NumPy arrays using `types.Array` which contains dtype, dimensionality (ndim), and layout information.

```mermaid
graph TB
    subgraph "Array_Type_Hierarchy"
        BUFFER["types.Buffer<br/>Base class for arrays"]
        ARRAY["types.Array<br/>dtype, ndim, layout"]
    end
    
    subgraph "Array_Struct_Components"
        DATA["data: void*<br/>Pointer to array data"]
        SHAPE["shape: intp[]<br/>Dimensions"]
        STRIDES["strides: intp[]<br/>Byte offsets"]
        ITEMSIZE["itemsize: intp<br/>Element size"]
        MEMINFO["meminfo: MemInfo*<br/>Memory management"]
        PARENT["parent: pyobject*<br/>Parent reference"]
    end
    
    BUFFER --> ARRAY
    
    ARRAY -.contains.-> DATA
    ARRAY -.contains.-> SHAPE
    ARRAY -.contains.-> STRIDES
    ARRAY -.contains.-> ITEMSIZE
    ARRAY -.contains.-> MEMINFO
    ARRAY -.contains.-> PARENT
```

**Key Data Structure Implementation:**

The `make_array()` function in `numba/np/arrayobj.py` creates the LLVM structure representation:

- **Shape Access:** Overridden to inform LLVM that elements are positive to assist optimization [numba/np/arrayobj.py:101-121]().
- **Population:** `populate_array()` handles the initialization of these structure fields, including the Numba Runtime (NRT) `meminfo` [numba/np/arrayobj.py:189-210]().
- **Item Loading:** `load_item()` and `store_item()` manage element-level access with alignment considerations [numba/np/arrayobj.py:134-148]().

**Sources:** [numba/np/arrayobj.py:66-123](), [numba/np/arrayobj.py:189-210]()

---

## NumPy Function and Method Support

### Array Reductions

Reduction operations like `sum()`, `mean()`, `min()`, `max()` are implemented in `arraymath.py` using `lower_builtin` decorators and internal loop generation.

```mermaid
graph TB
    subgraph "Reduction_Functions"
        SUM["np.sum(arr)<br/>arr.sum()"]
        MEAN["np.mean(arr)<br/>arr.mean()"]
        CUMSUM["np.cumsum(arr)<br/>arr.cumsum()"]
    end
    
    subgraph "Implementation_Strategy"
        NOAXIS["No axis parameter:<br/>Iterate all elements via np.nditer<br/>Return scalar"]
        WITHAXIS["With axis parameter:<br/>Iterate specific axis via _gen_index_tuple<br/>Return array"]
    end
    
    SUM --> NOAXIS
    SUM --> WITHAXIS
    MEAN --> NOAXIS
    CUMSUM --> WITHAXIS
```

**Implementation Details:**
- **Scalar Sum:** Uses `np.nditer` for a flat summation loop lowered directly to LLVM IR [numba/np/arraymath.py:163-176]().
- **Axis Sum:** Utilizes `_gen_index_tuple` to create indexing slices for specific dimensions at compile-time [numba/np/arraymath.py:87-157]().
- **Available Reductions:** Extensive support for `all`, `any`, `cumprod`, `mean`, `var`, `std`, and `argmin/argmax` [numba/tests/test_array_reductions.py:11-144]().

**Sources:** [numba/np/arraymath.py:163-176](), [numba/np/arraymath.py:87-157](), [numba/tests/test_array_reductions.py:11-144]()

### Array Manipulation and Indexing

Numba provides high-performance implementations for reshaping, transposing, and slicing.

- **Indexing:** Supports basic indexing, slicing, and advanced "fancy" indexing with arrays. The logic for result dimensionality and layout is handled in `get_array_index_type` [numba/core/typing/arraydecl.py:23-105]().
- **Fancy Indexing:** Manages complex indexing logic involving multiple arrays or boolean masks, returning copies in accordance with NumPy semantics [numba/tests/test_fancy_indexing.py:16-41]().
- **Reshaping:** `arr.reshape()` and `np.reshape()` are supported, including negative dimension inference [numba/tests/test_array_manipulation.py:39-46]().

**Sources:** [numba/core/typing/arraydecl.py:23-105](), [numba/tests/test_array_manipulation.py:39-46](), [numba/tests/test_fancy_indexing.py:16-41]()

---

## Universal Functions (UFuncs)

### Dynamic UFuncs (DUFuncs)

`DUFunc` provides a mechanism for JIT-compiling ufuncs that specialize to input types at call-time.

```mermaid
graph TB
    subgraph "DUFunc_Execution"
        CALL["dufunc(a, b)"]
        FIND["find_ewise_function()<br/>Check type registry"]
        COMPILE["_compile_ufunc()<br/>Generate LLVM kernel"]
    end
    
    subgraph "Code_Entities"
        DUF_CLASS["DUFunc class<br/>numba/np/ufunc/dufunc.py"]
    end
    
    CALL --> FIND
    FIND --> COMPILE
    COMPILE --> DUF_CLASS
```

**Generalized UFuncs (GUFuncs):**
- **Vectorization:** The `@guvectorize` decorator allow creating functions that operate on entire array slices, utilizing symbolic dimension strings [numba/tests/npyufunc/test_gufunc.py:41-51]().
- **Broadcasting:** Numba implements the standard NumPy broadcasting rules for ufuncs and gufuncs [docs/source/reference/numpysupported.rst:17-27]().

**Sources:** [numba/np/ufunc/dufunc.py:152-192](), [numba/tests/npyufunc/test_gufunc.py:41-51]()

---

## Detailed Integration Pages

For deep dives into specific NumPy integration subsystems, see the following child pages:

*   **[Array Support and Memory Management](#3.1)** — Detail Numba's support for NumPy arrays, including array creation via `np.empty`, memory management with NRT, and array layouts.
*   **[Universal Functions (ufuncs)](#3.2)** — Document support for NumPy universal functions, including ufunc typing, loop selection, and code generation.
*   **[Array Methods and Indexing](#3.3)** — Explain support for NumPy array methods (like `.T`, `.view()`) and advanced indexing schemes including fancy indexing and boolean masking.
*   **[NumPy Type System](#3.4)** — Document the bridge between NumPy's dtype system and Numba's type system, including structured records and datetime support.

**Sources:** [numba/np/arrayobj.py:1-45](), [numba/np/ufunc/dufunc.py:1-20](), [docs/source/reference/numpysupported.rst:1-15]()

---

# Page: Array Support and Memory Management

# Array Support and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/Bug_report.md](.github/ISSUE_TEMPLATE/Bug_report.md)
- [.github/ISSUE_TEMPLATE/Feature_request.md](.github/ISSUE_TEMPLATE/Feature_request.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/source/_ext/ghfiles.py](docs/source/_ext/ghfiles.py)
- [docs/source/developer/live_variable_analysis.rst](docs/source/developer/live_variable_analysis.rst)
- [docs/source/developer/numba-runtime.rst](docs/source/developer/numba-runtime.rst)
- [docs/source/reference/numpysupported.rst](docs/source/reference/numpysupported.rst)
- [numba/_helperlib.c](numba/_helperlib.c)
- [numba/_helpermod.c](numba/_helpermod.c)
- [numba/_numba_common.h](numba/_numba_common.h)
- [numba/cext/cext.h](numba/cext/cext.h)
- [numba/cext/dictobject.c](numba/cext/dictobject.c)
- [numba/cext/dictobject.h](numba/cext/dictobject.h)
- [numba/cext/listobject.c](numba/cext/listobject.c)
- [numba/cext/listobject.h](numba/cext/listobject.h)
- [numba/cext/utils.c](numba/cext/utils.c)
- [numba/core/typing/arraydecl.py](numba/core/typing/arraydecl.py)
- [numba/core/typing/npydecl.py](numba/core/typing/npydecl.py)
- [numba/misc/help/inspector.py](numba/misc/help/inspector.py)
- [numba/np/arraymath.py](numba/np/arraymath.py)
- [numba/np/arrayobj.py](numba/np/arrayobj.py)
- [numba/tests/test_array_manipulation.py](numba/tests/test_array_manipulation.py)
- [numba/tests/test_array_methods.py](numba/tests/test_array_methods.py)
- [numba/tests/test_array_reductions.py](numba/tests/test_array_reductions.py)
- [numba/tests/test_dictimpl.py](numba/tests/test_dictimpl.py)
- [numba/tests/test_dyn_array.py](numba/tests/test_dyn_array.py)
- [numba/tests/test_fancy_indexing.py](numba/tests/test_fancy_indexing.py)
- [numba/tests/test_indexing.py](numba/tests/test_indexing.py)
- [numba/tests/test_np_functions.py](numba/tests/test_np_functions.py)
- [numba/tests/test_nrt.py](numba/tests/test_nrt.py)
- [numba/tests/test_typedobjectutils.py](numba/tests/test_typedobjectutils.py)
- [numba/typed/typedobjectutils.py](numba/typed/typedobjectutils.py)

</details>



This document describes Numba's support for NumPy arrays, including how arrays are represented, accessed, and manipulated within JIT-compiled code. Array support is a core feature of Numba, providing near-native performance for operations on NumPy arrays.

## Overview of Array Support

Numba provides comprehensive support for NumPy arrays and array operations in nopython mode, enabling fast, compiled access to array data. This includes support for:

- Array creation and manipulation
- Array indexing (both basic and advanced)
- Array attributes and methods
- Calculations on arrays

```mermaid
flowchart TD
    A["NumPy Array in Python"] --> B["Numba Type System"]
    B --> |"Type Inference"| C["Buffer Type"]
    C --> |"JIT Compilation"| D["LLVM Instructions"]
    D --> E["Machine Code"]
    
    subgraph "Array Operations"
        F["Indexing"] 
        G["Attributes"]
        H["Methods"]
        I["Calculations"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
```

Sources: [numba/np/arrayobj.py:65-122](), [docs/source/reference/numpysupported.rst:155-163]()

## Array Types

Numba supports NumPy arrays of any of the following scalar types:

- **Integers**: all widths up to 64 bits (signed and unsigned) [docs/source/reference/numpysupported.rst:42-42]()
- **Floating point**: 32-bit and 64-bit [docs/source/reference/numpysupported.rst:44-44]()
- **Complex numbers**: 64-bit and 128-bit [docs/source/reference/numpysupported.rst:45-45]()
- **Boolean values** [docs/source/reference/numpysupported.rst:43-43]()
- **Structured data types**: (with limitations) [docs/source/reference/numpysupported.rst:48-48]()
- **Datetimes and Timedeltas**: [docs/source/reference/numpysupported.rst:46-46]()

Arrays can have any number of dimensions and can be in different memory layouts: C-contiguous ('C'), F-contiguous ('F'), or non-contiguous ('A') [numba/core/typing/arraydecl.py:158-178]().

```mermaid
flowchart TD
    A["Array Types in Numba"] --> B["Array Element Types"]
    A --> C["Array Dimensions"]
    A --> D["Memory Layouts"]
    
    B --> B1["Numeric Types"]
    B --> B2["Boolean Type"]
    B --> B3["Structured Types"]
    
    B1 --> B1a["Integer: int8-int64, uint8-uint64"]
    B1 --> B1b["Float: float32, float64"]
    B1 --> B1c["Complex: complex64, complex128"]
    
    C --> C1["1D Arrays"]
    C --> C2["Multi-dimensional Arrays"]
    
    D --> D1["C-contiguous ('C')"]
    D --> D2["F-contiguous ('F')"]
    D --> D3["Non-contiguous ('A')"]
```

Sources: [docs/source/reference/numpysupported.rst:40-49](), [numba/core/typing/arraydecl.py:158-178]()

## Internal Array Representation

In Numba, arrays are represented by the `types.Array` type in the type system. When an array is accessed in JIT-compiled code, Numba creates an internal structure that provides access to the array's data and metadata.

### ArrayStruct Creation

The `make_array()` function in [numba/np/arrayobj.py:66-123]() creates the runtime structure for arrays. This structure is constructed dynamically based on the array type and contains the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `data` | `void*` | Pointer to the array's data buffer |
| `shape` | `intp*` | Array of dimension sizes |
| `strides` | `intp*` | Array of byte strides per dimension |
| `itemsize` | `intp` | Size of each array element in bytes |
| `meminfo` | `MemInfo*` | Memory management metadata (for NRT) |
| `parent` | `PyObject*` | Reference to parent array (for views) |
| `nitems` | `intp` | Total number of elements (product of shape) |

### Array Structure Diagram

```mermaid
flowchart TD
    TA["types.Array<br/>(Type System)"] -->|"make_array()"|AS["ArrayStruct<br/>(Runtime)"]
    
    AS --> data["data: void*<br/>(buffer pointer)"]
    AS --> shape["shape: intp[ndim]<br/>(dimensions)"]
    AS --> strides["strides: intp[ndim]<br/>(byte strides)"]
    AS --> itemsize["itemsize: intp<br/>(element size)"]
    AS --> meminfo["meminfo: MemInfo*<br/>(NRT metadata)"]
    AS --> parent["parent: PyObject*<br/>(view parent)"]
    AS --> nitems["nitems: intp<br/>(total elements)"]
    
    meminfo --> NRT["Numba Runtime<br/>Memory Manager"]
    
    data --> buffer["Actual Data Buffer"]
```

### populate_array Function

The `populate_array()` helper function at [numba/np/arrayobj.py:189-254]() initializes all required fields of an array structure. This function:

1. Validates that the array datamodel has all required fields [numba/np/arrayobj.py:202-206]()
2. Sets `data`, `shape`, `strides`, and `itemsize` from parameters [numba/np/arrayobj.py:214-222]()
3. Creates a `meminfo` constant if none provided [numba/np/arrayobj.py:230-234]()
4. Sets `parent` reference (for views) or null constant [numba/np/arrayobj.py:241-244]()
5. Calculates `nitems` as the product of all shape dimensions [numba/np/arrayobj.py:246-252]()

Sources: [numba/np/arrayobj.py:66-123](), [numba/np/arrayobj.py:189-254]()

## Array Attributes

Numba supports most of the common NumPy array attributes:

| Attribute | Description |
|-----------|-------------|
| `dtype` | Data type of the array elements |
| `itemsize` | Size of each element in bytes [numba/np/arrayobj.py:126-131]() |
| `ndim` | Number of dimensions |
| `shape` | Tuple of dimension sizes [numba/np/arrayobj.py:101-121]() |
| `size` | Total number of elements |
| `strides` | Tuple of byte strides |
| `T` | Transposed view [numba/tests/test_array_methods.py:68-69]() |
| `real` | Real part (for complex arrays) [numba/tests/test_array_methods.py:236-237]() |
| `imag` | Imaginary part (for complex arrays) [numba/tests/test_array_methods.py:239-240]() |

Sources: [numba/np/arrayobj.py:101-131](), [numba/tests/test_array_methods.py:68-240]()

## Array Indexing

Numba supports both basic and advanced indexing of arrays.

### Basic Indexing

Basic indexing includes integer indexing, slicing, ellipsis, and `np.newaxis` [docs/source/reference/numpysupported.rst:168-172](). Basic indexing always returns a view of the original array [numba/core/typing/arraydecl.py:130-134]().

```mermaid
flowchart TD
    A["Array Indexing"] --> B["Basic Indexing"]
    A --> C["Advanced Indexing"]
    
    B --> B1["Integer Indexing"]
    B --> B2["Slice Indexing"]
    B --> B3["Ellipsis (...)"]
    B --> B4["None/newaxis"]
    
    B1 --> D["Dimension Removal"]
    B2 --> E["View with Subset"]
    B3 --> F["Handle Multiple Dimensions"]
    B4 --> G["Dimension Addition"]
```

Sources: [numba/core/typing/arraydecl.py:23-101](), [docs/source/reference/numpysupported.rst:168-172]()

### Advanced Indexing

Advanced indexing (fancy indexing) involves using arrays as indices. Numba supports:

1. **Boolean array indexing**: Selecting elements via a mask [numba/core/typing/arraydecl.py:87-94]().
2. **Integer array indexing**: Using arrays of integers as indices [numba/core/typing/arraydecl.py:87-94]().

Advanced indexing always returns a copy, not a view [numba/core/typing/arraydecl.py:125-127]().

Sources: [numba/core/typing/arraydecl.py:87-127](), [docs/source/reference/numpysupported.rst:174-177]()

## Array Methods and Functions

### Reductions and Calculations
Numba implements array reductions by compiling internal implementations [numba/np/arraymath.py:163-177]().

- `sum()`, `prod()` [numba/np/arraymath.py:163-177]()
- `mean()`, `std()`, `var()` [numba/tests/test_array_reductions.py:53-69]()
- `min()`, `max()`, `argmin()`, `argmax()` [numba/tests/test_array_reductions.py:71-99]()
- `cumsum()`, `cumprod()` [numba/tests/test_array_reductions.py:23-36]()

### Shape Manipulation
- `reshape()`: [numba/tests/test_array_manipulation.py:39-41]()
- `transpose()`: [numba/tests/test_array_manipulation.py:80-81]()
- `ravel()`, `flatten()`: [numba/tests/test_array_manipulation.py:64-69]()
- `expand_dims()`, `squeeze()`: [numba/tests/test_array_manipulation.py:118-123]()

### Data Access and Creation
- `copy()`: [numba/tests/test_array_methods.py:74-75]()
- `astype()`: [numba/tests/test_array_methods.py:143-146]()
- `empty()`, `zeros()`, `ones()`: [numba/tests/test_dyn_array.py:71-110]()
- `concatenate()`, `stack()`: [numba/tests/test_dyn_array.py:20-30]()

Sources: [numba/np/arraymath.py:163-177](), [numba/tests/test_array_reductions.py:10-127](), [numba/tests/test_array_manipulation.py:39-123](), [numba/tests/test_dyn_array.py:20-110]()

## Memory Management

Numba uses the Numba Runtime (NRT) for automatic memory management of arrays. This system provides reference counting and automatic cleanup of array memory.

### Numba Runtime (NRT) Architecture

The NRT manages memory through a `MemInfo` structure that tracks the reference count and deallocation callback.

```mermaid
flowchart TD
    subgraph "NRT Memory Management"
        MI["MemInfo Structure"]
        MI --> refcount["refcount: atomic_int<br/>(reference counter)"]
        MI --> data_ptr["data: void*<br/>(buffer pointer)"]
        MI --> dtor["dtor: function*<br/>(deallocator callback)"]
    end
    
    subgraph "Array Lifecycle"
        CREATE["Array Creation"] --> ALLOC["NRT Allocation"]
        ALLOC --> INCREF["Initial refcount = 1"]
        INCREF --> USE["Array Usage"]
        USE --> COPY["Array Copy/View"]
        COPY --> INCREF2["refcount++"]
        USE --> RELEASE["Array Release"]
        RELEASE --> DECREF["refcount--"]
        DECREF --> CHECK{{"refcount == 0?"}}
        CHECK -->|"Yes"| FREE["Call dtor<br/>Free memory"]
    end
```

### Reference Counting and Ownership

Numba tracks references to global arrays and arrays passed as arguments [numba/tests/test_dyn_array.py:182-208]().

- **Global Arrays**: Returning a global array from a JIT function increments its Python reference count [numba/tests/test_dyn_array.py:193-193]().
- **Array Views**: Views share the same `MemInfo` as the parent array. The parent's reference count is incremented to ensure data stays alive [numba/tests/test_dyn_array.py:209-223]().
- **Memory Leak Testing**: Numba uses `MemoryLeakMixin` to verify that reference counts return to baseline after execution [numba/tests/test_dyn_array.py:64-67]().

Sources: [numba/tests/test_dyn_array.py:64-223]()

### Indexing Implementation

Basic indexing is lowered to pointer arithmetic. `fix_integer_index()` and `normalize_index()` are used to prepare indices for LLVM code generation.

```mermaid
flowchart TD
    IDX["Array Index<br/>arr[i, j:k]"] --> NORM["normalize_index()<br/>Fix 0-d arrays"]
    NORM --> SPLIT{{"Index Type?"}}
    
    SPLIT -->|"Integer"| INT["fix_integer_index()<br/>Handle signed/unsigned"]
    SPLIT -->|"Slice"| SLC["Slicing Logic"]
    
    INT --> PTR["cgutils.get_item_pointer()<br/>Calculate offset"]
    SLC --> PTR
    
    PTR --> LOAD["load_item()<br/>Read from memory"]
    LOAD --> RESULT["Return value"]
```

Key functions:
- `normalize_index()`: Converts 0-d array indices to scalars [numba/np/arrayobj.py:163-174]().
- `fix_integer_index()`: Casts index to `intp` or `uintp` and handles negative indices [numba/np/arrayobj.py:151-161]().
- `load_item()`: Performs the actual memory load with proper alignment [numba/np/arrayobj.py:134-141]().
- `store_item()`: Performs the memory store [numba/np/arrayobj.py:143-149]().

Sources: [numba/np/arrayobj.py:134-174]()

---

# Page: Universal Functions (ufuncs)

# Universal Functions (ufuncs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [numba/cpython/charseq.py](numba/cpython/charseq.py)
- [numba/np/npdatetime.py](numba/np/npdatetime.py)
- [numba/np/npyfuncs.py](numba/np/npyfuncs.py)
- [numba/np/npyimpl.py](numba/np/npyimpl.py)
- [numba/np/numpy_support.py](numba/np/numpy_support.py)
- [numba/np/ufunc/_ufunc.c](numba/np/ufunc/_ufunc.c)
- [numba/np/ufunc/decorators.py](numba/np/ufunc/decorators.py)
- [numba/np/ufunc/dufunc.py](numba/np/ufunc/dufunc.py)
- [numba/np/ufunc/gufunc.py](numba/np/ufunc/gufunc.py)
- [numba/np/ufunc/ufunc_base.py](numba/np/ufunc/ufunc_base.py)
- [numba/np/ufunc/ufuncbuilder.py](numba/np/ufunc/ufuncbuilder.py)
- [numba/np/ufunc_db.py](numba/np/ufunc_db.py)
- [numba/tests/npyufunc/test_dufunc.py](numba/tests/npyufunc/test_dufunc.py)
- [numba/tests/npyufunc/test_gufunc.py](numba/tests/npyufunc/test_gufunc.py)
- [numba/tests/npyufunc/test_update_inplace.py](numba/tests/npyufunc/test_update_inplace.py)
- [numba/tests/test_conditions_as_predicates.py](numba/tests/test_conditions_as_predicates.py)
- [numba/tests/test_npdatetime.py](numba/tests/test_npdatetime.py)
- [numba/tests/test_numpy_support.py](numba/tests/test_numpy_support.py)
- [numba/tests/test_operators.py](numba/tests/test_operators.py)
- [numba/tests/test_record_dtype.py](numba/tests/test_record_dtype.py)
- [numba/tests/test_types.py](numba/tests/test_types.py)
- [numba/tests/test_ufuncs.py](numba/tests/test_ufuncs.py)

</details>



Universal Functions (ufuncs) are a core feature of NumPy that provide element-wise operations on arrays. Numba extends this functionality by allowing you to both use existing NumPy ufuncs in JIT-compiled code and create your own custom ufuncs with Python functions. This page documents the implementation details of ufunc support, including loop selection, typing, and code generation.

## What are Universal Functions?

Universal functions (ufuncs) are NumPy functions that operate element-by-element on arrays. They follow broadcasting rules to handle arrays of different shapes and provide consistent behavior across various array types.

### Ufunc Data Flow
The following diagram illustrates the relationship between Python-level ufunc calls and the underlying Numba entities that handle them.

Title: Ufunc System Entity Mapping
```mermaid
flowchart LR
    subgraph "Python Space"
        UserCode["np.add(a, b)"]
    end

    subgraph "Numba Code Entity Space"
        DUF["DUFunc [numba/np/ufunc/dufunc.py]"]
        GUF["GUFunc [numba/np/ufunc/gufunc.py]"]
        UBase["UfuncBase [numba/np/ufunc/ufunc_base.py]"]
        DUFKernel["DUFuncKernel [numba/np/ufunc/dufunc.py]"]
        GUFKernel["GUFuncKernel [numba/np/ufunc/gufunc.py]"]
    end

    subgraph "Execution Layer"
        Kernel["_Kernel [numba/np/npyimpl.py]"]
        Loop["numpy_ufunc_kernel [numba/np/npyimpl.py]"]
    end

    UserCode --> DUF
    DUF -- inherits --> UBase
    GUF -- inherits --> UBase
    DUF -- uses --> DUFKernel
    GUF -- uses --> GUFKernel
    DUFKernel -- inherits --> Kernel
    GUFKernel -- inherits --> Kernel
    Kernel -- generates --> Loop
```

In NumPy, ufuncs include arithmetic operations (`np.add`, `np.subtract`), mathematical functions (`np.sin`, `np.log`), and comparison operations. Numba provides specialized implementations for these in its ufunc database.

Sources: [numba/np/ufunc/dufunc.py:177-185](), [numba/np/ufunc/gufunc.py:59-68](), [numba/np/npyimpl.py:150-165](), [numba/np/ufunc/dufunc.py:147-164]().

## Numba's Support for NumPy Ufuncs

Numba provides robust support for NumPy ufuncs in JIT-compiled code. When a NumPy ufunc is encountered in a Numba function, the compiler selects an efficient machine code implementation.

### Compilation Pipeline for Ufuncs

Title: Ufunc Compilation and Selection Pipeline
```mermaid
flowchart TD
    A["Python Function using np.ufunc"] --> B["Numba Dispatcher"]
    B --> C["Type Inference (npydecl.py)"]
    C --> D["Loop Selection (numpy_support.py)"]
    D --> E["Lowering (npyimpl.py)"]
    E --> F["LLVM IR Generation"]
    
    subgraph "Loop Selection Details"
        D1["ufunc_find_matching_loop"]
        D2["Check Type Promotion Rules"]
    end
    
    D --> D1
    D1 --> D2
```

Numba supports almost all NumPy ufuncs across various categories, including mathematical, trigonometric, and bit-twiddling functions.

Sources: [numba/np/npyimpl.py:20-22](), [numba/np/ufunc/gufunc.py:5-9](), [numba/np/numpy_support.py:19-38]().

### Type Handling and Loop Selection
Numba's type system handles ufunc type selection by mimicking NumPy's dispatching. The function `ufunc_find_matching_loop` is critical for identifying the best available machine-code implementation for a given set of input types.

1. **Input Analysis**: The compiler checks the dtypes of the input arrays using `from_dtype`. [numba/np/numpy_support.py:85-113]()
2. **Promotion**: If no exact match exists, Numba applies NumPy-style type promotion rules via `_handle_inputs` in `Numpy_rules_ufunc`. [numba/np/ufunc/gufunc.py:174-177]()
3. **Loop Selection**: It iterates through the ufunc's supported signatures to find a match. [numba/np/numpy_support.py:20-22]()

Sources: [numba/np/ufunc/gufunc.py:149-180](), [numba/np/npyimpl.py:20-22](), [numba/np/numpy_support.py:85-113]().

## Creating Custom Ufuncs with Numba

Numba allows the creation of "Dynamic Universal Functions" (DUFuncs) and "Generalized Universal Functions" (GUFuncs) using the `@vectorize` and `@guvectorize` decorators.

### The @vectorize Decorator and DUFunc
The `@vectorize` decorator produces a `DUFunc` object. A `DUFunc` acts like a standard NumPy ufunc but is capable of call-time (JIT) compilation of fast loops specialized to inputs. [numba/np/ufunc/dufunc.py:177-185]()

*   **Eager Compilation**: Signatures are provided at decoration time.
*   **Lazy Compilation**: No signatures are provided; Numba compiles a new kernel when the ufunc is called with a new type via `find_ewise_function`. [numba/np/ufunc/dufunc.py:160-162]()

Sources: [numba/np/ufunc/dufunc.py:177-185](), [numba/tests/npyufunc/test_dufunc.py:40-42]().

### The @guvectorize Decorator and GUFunc
The `@guvectorize` decorator creates `GUFunc` objects. These operate on arrays with arbitrary dimensions using "core dimensions" specified in a signature string (e.g., `'(m,n),(n,p)->(m,p)'`). [numba/np/ufunc/gufunc.py:59-68]()

```python
@guvectorize(['void(float32[:,:], float32[:,:], float32[:,:])'], '(m,n),(n,p)->(m,p)')
def matmulcore(A, B, C):
    # Implementation of matrix multiply kernel
    ...
```

Sources: [numba/np/ufunc/gufunc.py:59-68](), [numba/tests/npyufunc/test_gufunc.py:48-51]().

## Implementation Details: Lowering and Kernels

When lowering a ufunc call, Numba uses a "Kernel" class to generate the inner loop logic.

### Internal Kernel Structure

| Class | Role | File Reference |
| :--- | :--- | :--- |
| `DUFuncLowerer` | Responsible for lowering calls to a specific `DUFunc`. | [numba/np/ufunc/dufunc.py:167-175]() |
| `GUFuncLowerer` | Responsible for lowering calls to a specific `GUFunc`. | [numba/np/ufunc/gufunc.py:49-57]() |
| `_Kernel` | Base class for element-wise function lowering inside a broadcast loop. | [numba/np/npyimpl.py:150-165]() |
| `_ArrayHelper` | Handles indexing and data loading/storing for array arguments. | [numba/np/npyimpl.py:121-128]() |

### Broadcasting Logic
Broadcasting is handled by generating nested loops. The `_ArrayIndexingHelper` updates indices based on the current loop iteration. If a dimension size is 1, the index for that dimension is kept at 0 to implement broadcasting. [numba/np/npyimpl.py:94-109]()

Sources: [numba/np/npyimpl.py:94-109](), [numba/np/npyimpl.py:129-138]().

## Advanced Ufunc Methods

Numba provides support for standard ufunc methods in compiled code:

*   **reduce**: Aggregates an array along an axis. [numba/tests/npyufunc/test_dufunc.py:158-161]()
*   **at**: Performs in-place unbuffered operations at specified indices. [numba/tests/npyufunc/test_dufunc.py:177-180]()
*   **reduceat**: Performs reductions over specified slices. [numba/tests/npyufunc/test_dufunc.py:167-170]()

### Ufunc.at Implementation
The `UfuncAtIterator` class manages the complex indexing required for `ufunc.at`. It handles both basic and advanced (fancy) indexing via `FancyIndexer` to ensure that operations are applied correctly even when indices are repeated. [numba/np/ufunc/dufunc.py:25-41]()

Sources: [numba/np/ufunc/dufunc.py:25-41](), [numba/tests/npyufunc/test_dufunc.py:192-200]().

## Summary Table of Ufunc Attributes

In compiled code, Numba exposes several ufunc attributes for both standard NumPy ufuncs and Numba-generated DUFuncs:

| Attribute | Description | Code Reference |
| :--- | :--- | :--- |
| `nin` | Number of input arguments. | [numba/np/ufunc/dufunc.py:101-102]() |
| `nout` | Number of output arguments. | [numba/np/ufunc/dufunc.py:103]() |
| `nargs` | Total number of arguments (`nin` + `nout`). | [numba/np/ufunc/dufunc.py:104]() |
| `identity` | The identity value (e.g., 0 for add, 1 for multiply). | [numba/np/ufunc/dufunc.py:107]() |
| `types` | List of supported type signatures. | [numba/np/ufunc/dufunc.py:106]() |

Sources: [numba/np/ufunc/dufunc.py:100-112](), [numba/tests/npyufunc/test_dufunc.py:100-112]().

---

# Page: Array Methods and Indexing

# Array Methods and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/numpysupported.rst](docs/source/reference/numpysupported.rst)
- [numba/_lapack.c](numba/_lapack.c)
- [numba/core/types/iterators.py](numba/core/types/iterators.py)
- [numba/core/typing/arraydecl.py](numba/core/typing/arraydecl.py)
- [numba/core/typing/npydecl.py](numba/core/typing/npydecl.py)
- [numba/misc/quicksort.py](numba/misc/quicksort.py)
- [numba/np/arraymath.py](numba/np/arraymath.py)
- [numba/np/arrayobj.py](numba/np/arrayobj.py)
- [numba/np/linalg.py](numba/np/linalg.py)
- [numba/tests/test_array_exprs.py](numba/tests/test_array_exprs.py)
- [numba/tests/test_array_iterators.py](numba/tests/test_array_iterators.py)
- [numba/tests/test_array_manipulation.py](numba/tests/test_array_manipulation.py)
- [numba/tests/test_array_methods.py](numba/tests/test_array_methods.py)
- [numba/tests/test_array_reductions.py](numba/tests/test_array_reductions.py)
- [numba/tests/test_dyn_array.py](numba/tests/test_dyn_array.py)
- [numba/tests/test_fancy_indexing.py](numba/tests/test_fancy_indexing.py)
- [numba/tests/test_indexing.py](numba/tests/test_indexing.py)
- [numba/tests/test_iteration.py](numba/tests/test_iteration.py)
- [numba/tests/test_linalg.py](numba/tests/test_linalg.py)
- [numba/tests/test_np_functions.py](numba/tests/test_np_functions.py)
- [numba/tests/test_sort.py](numba/tests/test_sort.py)

</details>



## Purpose and Scope

This page documents Numba's support for NumPy array methods and indexing operations. It covers how array element access (both basic and advanced indexing), array views, and array methods like `.sum()`, `.mean()`, and `.transpose()` are implemented in Numba's compilation pipeline.

For information about array creation and memory management, see [Array Support and Memory Management](3.1). For NumPy universal functions (ufuncs), see [Universal Functions (ufuncs)](3.2).

## Overview of Array Access Architecture

Numba provides comprehensive support for NumPy-style array indexing and methods through a multi-layered system that handles typing, intermediate representation, and LLVM code generation.

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Code"
        USEROP["arr[idx]<br/>arr.sum()<br/>arr.reshape()"]
    end
    
    subgraph "Typing Layer"
        TYPEDECL["numba.core.typing.arraydecl<br/>get_array_index_type<br/>Array method typing"]
        NPYDECL["numba.core.typing.npydecl<br/>NumPy function typing"]
    end
    
    subgraph "Lowering Layer"
        ARRAYOBJ["numba.np.arrayobj<br/>getitem/setitem<br/>basic_indexing<br/>fancy_getitem"]
        ARRAYMATH["numba.np.arraymath<br/>Array method lowering<br/>sum, mean, etc."]
    end
    
    subgraph "Code Generation"
        INDEXER["Indexer Classes<br/>EntireIndexer<br/>IntegerArrayIndexer<br/>BooleanArrayIndexer"]
        LLVMGEN["LLVM IR<br/>Memory access<br/>Loop generation"]
    end
    
    USEROP --> TYPEDECL
    USEROP --> NPYDECL
    TYPEDECL --> ARRAYOBJ
    NPYDECL --> ARRAYMATH
    ARRAYOBJ --> INDEXER
    ARRAYMATH --> LLVMGEN
    INDEXER --> LLVMGEN
```

**Sources:** [numba/np/arrayobj.py:1-123](), [numba/np/arraymath.py:1-160](), [numba/core/typing/arraydecl.py:1-21]()

## Basic Indexing

Basic indexing uses integers, slices, ellipsis (`...`), and `np.newaxis` (or `None`) to access array elements. Basic indexing always returns a view of the original array, not a copy.

### Indexing Types and Flow

```mermaid
graph TB
    subgraph "Index Type Processing"
        INPUT["Index Input"]
        NORMALIZE["normalize_indices()<br/>numba.np.arrayobj:176-187"]
        
        INTTYPE["Integer<br/>types.Integer"]
        SLICETYPE["Slice<br/>types.SliceType"]
        ELLIPSIS["Ellipsis<br/>types.ellipsis"]
        NEWAXIS["None/newaxis<br/>is_nonelike()"]
    end
    
    subgraph "Index Resolution"
        FIXINT["fix_integer_index()<br/>Handle negative indices<br/>numba.np.arrayobj:151-161"]
        FIXSLICE["slicing.fix_slice()<br/>Normalize slice bounds"]
        FILLMISSING["Fill missing dimensions<br/>with full slices"]
    end
    
    subgraph "View Construction"
        BASICIDX["basic_indexing()<br/>Calculate data pointer<br/>Apply strides"]
        MAKEVIEW["make_view()<br/>Build view structure"]
    end
    
    INPUT --> NORMALIZE
    NORMALIZE --> INTTYPE
    NORMALIZE --> SLICETYPE
    NORMALIZE --> ELLIPSIS
    NORMALIZE --> NEWAXIS
    
    INTTYPE --> FIXINT
    SLICETYPE --> FIXSLICE
    ELLIPSIS --> FILLMISSING
    NEWAXIS --> FILLMISSING
    
    FIXINT --> BASICIDX
    FIXSLICE --> BASICIDX
    FILLMISSING --> BASICIDX
    
    BASICIDX --> MAKEVIEW
```

**Sources:** [numba/np/arrayobj.py:151-187](), [numba/core/typing/arraydecl.py:23-102]()

### Implementation Details

Numba processes index tuples to resolve resulting array properties:
- A data pointer to the start of the indexed region.
- Shape tuple for the resulting view.
- Strides tuple for the resulting view.

Key functions:
- `normalize_indices()` [numba/np/arrayobj.py:176-187]() - Converts 0-d array indices to scalars by loading the item from the underlying data pointer [numba/np/arrayobj.py:167-171]().
- `fix_integer_index()` [numba/np/arrayobj.py:151-161]() - Handles negative indices and type casting using `slicing.fix_index`.
- `populate_array()` [numba/np/arrayobj.py:189-200]() - Helper function for populating array structures (shape, strides, data pointer).

### Lowering Implementations

Numba uses the `lower_builtin` mechanism to map indexing operations to LLVM code generation.

| Operation | Implementation Class/Function | File Location |
|-----------|------------------------------|---------------|
| `ArrayStruct` | `make_array` | [numba/np/arrayobj.py:66-123]() |
| Item Load | `load_item` | [numba/np/arrayobj.py:134-141]() |
| Item Store | `store_item` | [numba/np/arrayobj.py:143-149]() |

**Sources:** [numba/np/arrayobj.py:66-149]()

## Advanced/Fancy Indexing

Advanced indexing (fancy indexing) uses integer arrays or boolean arrays as indices. Unlike basic indexing, advanced indexing returns a **copy** of the data.

### Advanced Indexing Type Resolution

The typing system in `numba.core.typing.arraydecl` determines whether indexing is basic or advanced.

```mermaid
graph TB
    START["get_array_index_type()<br/>numba.core.typing.arraydecl:23-219"]
    
    subgraph "Type Analysis"
        INTIDX["Integer Index<br/>ndim -= 1"]
        SLICEIDX["Slice Index<br/>Keep ndim"]
        ARRIDX["Array Index<br/>Set advanced=True"]
        NEWAXIS["NewAxis Index<br/>ndim += 1"]
    end
    
    CHECKADV{"advanced<br/>flag set?"}
    
    BASICRES["Return view type<br/>layout='A'/'C'/'F'"]
    ADVRES["Return copy type<br/>layout='C'<br/>readonly=False"]
    
    START --> INTIDX
    START --> SLICEIDX
    START --> ARRIDX
    START --> NEWAXIS
    
    INTIDX --> CHECKADV
    SLICEIDX --> CHECKADV
    ARRIDX --> CHECKADV
    NEWAXIS --> CHECKADV
    
    CHECKADV -->|No| BASICRES
    CHECKADV -->|Yes| ADVRES
```

**Sources:** [numba/core/typing/arraydecl.py:23-219]()

### Implementation Constraints

Numba's advanced indexing implementation has specific constraints compared to NumPy:
- Multiple contiguous advanced indices are tracked as subspaces [numba/core/typing/arraydecl.py:44-48]().
- Only one ellipsis is allowed in indices [numba/core/typing/arraydecl.py:54-58]().
- If advanced indexing is used on a non-Array Buffer type, it returns `None` (unsupported) [numba/core/typing/arraydecl.py:107-108]().

### Boolean Array Indexing (Masking)

Boolean masking is supported for NumPy arrays. Numba supports fancy indexing with multiple array indices and/or multidimensional array indices [docs/source/reference/numpysupported.rst:174-177]().

**Sources:** [numba/core/typing/arraydecl.py:87-94](), [docs/source/reference/numpysupported.rst:174-196]()

## Array Methods

Array methods are implemented through the `@overload_method` and `lower_builtin` infrastructure.

### Reduction Methods: sum() Implementation

The `sum()` method demonstrates the general pattern for reduction operations using `np.nditer`.

```mermaid
graph TB
    subgraph "Typing"
        SUMTYPE["@lower_builtin(np.sum, Array)"]
    end
    
    subgraph "Implementation"
        INTERNAL["compile_internal<br/>numba.np.arraymath:163-176"]
        NDITER["np.nditer(arr)<br/>Iterate elements"]
        ACCUMULATE["c += v.item()"]
    end
    
    SUMTYPE --> INTERNAL
    INTERNAL --> NDITER
    NDITER --> ACCUMULATE
```

**Sources:** [numba/np/arraymath.py:163-176]()

### Axis-Aware Reductions

For reductions involving an `axis` parameter, Numba uses intrinsics to generate specialized code:
- **`_create_tuple_result_shape`**: Converts a shape list (with axis removed) back to a tuple for the result array [numba/np/arraymath.py:47-84]().
- **`_gen_index_tuple`**: Generates a tuple (containing `slice(None)` and an integer for the axis) used to index specific slices from the input array [numba/np/arraymath.py:88-157]().

**Sources:** [numba/np/arraymath.py:47-157]()

### Supported Methods and Attributes

| Category | Examples | Implementation Reference |
|----------|----------|--------------------------|
| Attributes | `.shape`, `.ndim`, `.T`, `.size` | [numba/np/arrayobj.py:101-121]() |
| Reductions | `.sum()`, `.prod()`, `.mean()`, `.std()`, `.var()` | [numba/np/arraymath.py:163-176]() |
| Extrema | `.min()`, `.max()`, `.argmin()`, `.argmax()` | [numba/tests/test_array_reductions.py:71-99]() |
| Manipulation | `.reshape()`, `.transpose()`, `.flatten()`, `.ravel()` | [numba/tests/test_array_manipulation.py:40-81]() |
| Element Access | `.item()`, `.itemset()`, `.take()`, `.nonzero()` | [numba/tests/test_array_methods.py:89-194]() |
| Complex | `.real`, `.imag`, `.conj()` | [numba/tests/test_array_methods.py:236-240]() |

**Sources:** [numba/np/arrayobj.py:101-121](), [numba/np/arraymath.py:163-176](), [numba/tests/test_array_reductions.py:71-99](), [numba/tests/test_array_manipulation.py:40-81](), [numba/tests/test_array_methods.py:89-240]()

## Supported NumPy Functions

Numba provides overloads for many NumPy functions that operate on arrays, often mirroring the array methods.

| Function | Method Equivalent | Implementation / Test |
|----------|-------------------|-----------------------|
| `np.reshape(a, newshape)` | `a.reshape(newshape)` | [numba/tests/test_array_manipulation.py:44-45]() |
| `np.transpose(a)` | `a.transpose()` | [numba/tests/test_array_manipulation.py:84-85]() |
| `np.concatenate((a, b))` | N/A | [numba/tests/test_dyn_array.py:20-21]() |
| `np.stack((a, b))` | N/A | [numba/tests/test_dyn_array.py:26-27]() |
| `np.dot(a, b)` | N/A | [numba/tests/test_linalg.py:19-20]() |
| `np.around(a, decimals)` | N/A | [numba/tests/test_array_methods.py:21-22]() |

**Sources:** [numba/tests/test_array_manipulation.py:44-85](), [numba/tests/test_dyn_array.py:20-27](), [numba/tests/test_linalg.py:19-20](), [numba/tests/test_array_methods.py:21-22]()

### Linear Algebra and Products

Numba supports core linear algebra functions, including `np.dot`, `np.vdot`, and matrix multiplication (`@`). These often dispatch to BLAS implementations when available [numba/np/arraymath.py:34-43]().

**Sources:** [numba/np/arraymath.py:34-43](), [numba/tests/test_linalg.py:19-28]()

### Temporal Array Operations

Arrays of `datetime64` and `timedelta64` support basic arithmetic (addition, subtraction) and comparison operations. Numba provides helpers for casting and conversion between different temporal units (e.g., 'Y' to 'M' or 'W' to 'h') [numba/np/types/datetime.py:12-13]().

**Sources:** [numba/np/arraymath.py:12](), [numba/tests/test_array_methods.py:17-18]()

### Sorting and Partitioning

Numba implements sorting algorithms in nopython mode, including `np.sort`, `np.argsort`, `np.partition`, and `np.argpartition`. These are backed by optimized implementations of quicksort and mergesort [numba/np/arrayobj.py:34]().

**Sources:** [numba/tests/test_np_functions.py:310-315](), [numba/np/arrayobj.py:34]()

---

# Page: NumPy Type System

# NumPy Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [numba/core/types/common.py](numba/core/types/common.py)
- [numba/core/types/npytypes.py](numba/core/types/npytypes.py)
- [numba/cpython/charseq.py](numba/cpython/charseq.py)
- [numba/np/npdatetime.py](numba/np/npdatetime.py)
- [numba/np/npyfuncs.py](numba/np/npyfuncs.py)
- [numba/np/npyimpl.py](numba/np/npyimpl.py)
- [numba/np/numpy_support.py](numba/np/numpy_support.py)
- [numba/np/polynomial/__init__.py](numba/np/polynomial/__init__.py)
- [numba/np/polynomial/polynomial_core.py](numba/np/polynomial/polynomial_core.py)
- [numba/np/random/_constants.py](numba/np/random/_constants.py)
- [numba/np/random/distributions.py](numba/np/random/distributions.py)
- [numba/np/random/generator_core.py](numba/np/random/generator_core.py)
- [numba/np/random/generator_methods.py](numba/np/random/generator_methods.py)
- [numba/np/random/random_methods.py](numba/np/random/random_methods.py)
- [numba/np/ufunc/_ufunc.c](numba/np/ufunc/_ufunc.c)
- [numba/np/ufunc/decorators.py](numba/np/ufunc/decorators.py)
- [numba/np/ufunc/dufunc.py](numba/np/ufunc/dufunc.py)
- [numba/np/ufunc/gufunc.py](numba/np/ufunc/gufunc.py)
- [numba/np/ufunc/ufunc_base.py](numba/np/ufunc/ufunc_base.py)
- [numba/np/ufunc/ufuncbuilder.py](numba/np/ufunc/ufuncbuilder.py)
- [numba/np/ufunc_db.py](numba/np/ufunc_db.py)
- [numba/tests/doc_examples/test_numpy_generators.py](numba/tests/doc_examples/test_numpy_generators.py)
- [numba/tests/npyufunc/test_dufunc.py](numba/tests/npyufunc/test_dufunc.py)
- [numba/tests/npyufunc/test_gufunc.py](numba/tests/npyufunc/test_gufunc.py)
- [numba/tests/npyufunc/test_update_inplace.py](numba/tests/npyufunc/test_update_inplace.py)
- [numba/tests/test_conditions_as_predicates.py](numba/tests/test_conditions_as_predicates.py)
- [numba/tests/test_np_randomgen.py](numba/tests/test_np_randomgen.py)
- [numba/tests/test_npdatetime.py](numba/tests/test_npdatetime.py)
- [numba/tests/test_numpy_support.py](numba/tests/test_numpy_support.py)
- [numba/tests/test_polynomial.py](numba/tests/test_polynomial.py)
- [numba/tests/test_record_dtype.py](numba/tests/test_record_dtype.py)
- [numba/tests/test_types.py](numba/tests/test_types.py)

</details>



## Purpose and Scope

This document describes Numba's type system bridge between NumPy's `dtype` system and Numba's internal type representation. It details the implementation of the `numpy_support` module, bidirectional type conversion rules, support for temporal types, structured records, and the logic for resolving ufunc loop signatures.

---

## System Architecture

The NumPy type system bridge is implemented primarily in `numba/np/numpy_support.py`. It provides the glue between NumPy's dynamic C-based type descriptors and Numba's static class-based type hierarchy.

### Type System Components

Title: NumPy to Numba Type Mapping Architecture
```mermaid
graph TB
    subgraph "NumPy Domain"
        NPDTYPE["np.dtype objects<br/>(int32, float64, etc.)"]
        NPSCALAR["NumPy scalars<br/>(np.generic)"]
        NPSTRUCT["Structured dtypes<br/>(void dtypes)"]
    end
    
    subgraph "numba.np.numpy_support"
        FROM["from_dtype(dtype)"]
        AS["as_dtype(nbtype)"]
        MAP["map_arrayscalar_type(val)"]
    end
    
    subgraph "Numba Type System"
        NUMTYPES["Numeric Types<br/>Integer, Float, Complex"]
        SPECTYPES["Temporal Types<br/>NPDatetime, NPTimedelta"]
        RECTYPES["Record Types<br/>types.Record"]
        STRTYPES["String Types<br/>CharSeq, UnicodeCharSeq"]
    end
    
    NPDTYPE --> FROM
    FROM --> NUMTYPES
    FROM --> SPECTYPES
    FROM --> RECTYPES
    
    NPSTRUCT --> FROM
    
    NPSCALAR --> MAP
    MAP --> NUMTYPES
    MAP --> SPECTYPES
    
    NUMTYPES --> AS
    SPECTYPES --> AS
    RECTYPES --> AS
    STRTYPES --> AS
    AS --> NPDTYPE
```

**Sources:** [numba/np/numpy_support.py:19-38](), [numba/np/numpy_support.py:85-113](), [numba/np/numpy_support.py:116-159]()

---

## Core Conversion Functions

### `from_dtype()`
Defined in `numba/np/numpy_support.py`, this function converts a NumPy `dtype` into a Numba `Type` instance.

**Implementation Logic:** [numba/np/numpy_support.py:85-113]()
1.  **Direct Mapping**: Uses the `FROM_DTYPE` dictionary for standard numeric types (bool, int8-64, uint8-64, float16-64, complex64-128) [numba/np/numpy_support.py:19-38]().
2.  **Structured Types**: If `dtype.fields` exists, it delegates to `from_struct_dtype` [numba/np/numpy_support.py:92-93]().
3.  **String Types**: For dtypes with char codes 'S' or 'U', it calls `_from_str_dtype` [numba/np/numpy_support.py:45-68]().
4.  **Temporal Types**: For char codes 'm' or 'M', it calls `_from_datetime_dtype` [numba/np/numpy_support.py:70-83]().
5.  **Nested Arrays**: Handles 'V' types with subdtypes as `types.NestedArray` [numba/np/numpy_support.py:109-111]().

### `as_dtype()`
The inverse of `from_dtype`, defined in `numba/np/numpy_support.py`.

**Implementation Logic:** [numba/np/numpy_support.py:116-159]()
-   **Numeric**: Converts Numba `Integer`, `Float`, and `Complex` classes back to standard NumPy dtypes via `np.dtype(str(nbtype))` [numba/np/numpy_support.py:130-131]().
-   **Temporal**: Appends unit strings to 'M8' or 'm8' base strings [numba/np/numpy_support.py:134-139]().
-   **Records**: Delegates to `as_struct_dtype(nbtype)` [numba/np/numpy_support.py:161-185]().
-   **Nested Arrays**: Recursively calls `as_dtype` on the subtype and combines with the shape [numba/np/numpy_support.py:151-153]().

### `map_arrayscalar_type()`
Used to type literal NumPy scalars. It handles cases where calling `np.dtype()` directly might lose precision or unit information (e.g., for `datetime64` and `timedelta64` scalars).

**Sources:** [numba/np/numpy_support.py:203-214]()

---

## Numeric Type Mappings

Standard numeric mappings are defined in the `FROM_DTYPE` registry:

| NumPy dtype | Numba Type (numba.core.types) |
| :--- | :--- |
| `np.dtype('bool')` | `boolean` |
| `np.dtype('int32')` | `int32` |
| `np.dtype('float64')` | `float64` |
| `np.dtype('complex128')` | `complex128` |
| `np.dtype(object)` | `pyobject` |

**Sources:** [numba/np/numpy_support.py:19-38]()

---

## Temporal Types: Datetime and Timedelta

Numba supports NumPy's micro-architecture for temporal types, specifically preserving time units (e.g., 'ns', 'D', 'M').

### Unit Resolution and Scaling
Temporal operations require scaling values to a common unit. The `npdatetime_helpers.py` module provides the logic for unit conversion factors.

**Unit Comparison Logic:** [numba/np/npdatetime_helpers.py:114-142]()
-   **`same_kind`**: Determines if two units are in the same group (Y/M vs W/D/h/m/s...).
-   **`get_timedelta_conversion_factor`**: Calculates the integer multiplier between two units.
-   **`combine_datetime_timedelta_units`**: Determines the resulting unit for an operation between a datetime and a timedelta [numba/np/npdatetime_helpers.py:190-200]().

**Lowering Implementation:**
The scaling logic uses these factors to generate LLVM instructions for unit conversion during JIT compilation. For example, `get_datetime_timedelta_conversion` calculates the scaling needed for both operands to reach a common denominator unit [numba/tests/test_npdatetime.py:150-188]().

**Sources:** [numba/tests/test_npdatetime.py:98-150](), [numba/np/npdatetime_helpers.py:114-142]()

---

## Structured/Record Types

NumPy structured dtypes are mapped to `numba.core.types.Record`.

### Record Type Structure
A `Record` instance stores:
-   `fields`: A dictionary mapping field names to field metadata (type, offset, title).
-   `size`: Total byte size of the structure.
-   `aligned`: Boolean indicating if the record follows ABI alignment rules.

### Alignment Validation
Numba performs strict alignment checks to ensure compatibility with NumPy's memory layout.

Title: Structured DType Alignment Validation
```mermaid
graph LR
    subgraph "numba.np.numpy_support"
        NB_REC["types.Record(aligned=True)"]
        NP_DT["np.dtype(align=True)"]
        CHECK["_check_struct_alignment(rec, fields)"]
        
        NB_REC -- "as_struct_dtype()" --> CHECK
        CHECK -- "Iterates fields" --> VAL["Compare rec.alignof(k) vs dt.alignment"]
        VAL -- "Mismatch" --> ERR["ValueError: likely a NumPy bug"]
    end
```

**Sources:** [numba/np/numpy_support.py:188-201](), [numba/np/numpy_support.py:161-185]()

---

## Universal Function (ufunc) Type Support

Numba integrates with NumPy's ufunc system by bridging the gap between array-level dispatch and scalar kernel execution.

### DUFunc and GUFunc
-   **`DUFunc`**: Dynamic Universal Function. Capable of call-time JIT compilation of loops specialized to input types [numba/np/ufunc/dufunc.py:177-185]().
-   **`GUFunc`**: Generalized Universal Function. Handles core dimensions and signatures (e.g., `(m,n),(n,p)->(m,p)`) [numba/np/ufunc/gufunc.py:59-68]().

### Loop Selection and Kernel Generation
When a ufunc is called, Numba must find or compile a matching element-wise (ewise) function.
-   **`find_ewise_function`**: Searches for a compiled version of the kernel that matches the input dtypes [numba/np/ufunc/dufunc.py:160-162]().
-   **`DUFuncKernel`**: An `_Kernel` subclass that lowers the actual call to the compiled ewise function within the broadcast loop [numba/np/ufunc/dufunc.py:150-164]().

**Sources:** [numba/np/ufunc/dufunc.py:147-164](), [numba/np/ufunc/gufunc.py:13-46]()

---

## Layout and Memory Ordering

The `numpy_support` module provides utilities to interpret NumPy's array flags into Numba's layout strings ('C', 'F', or 'A').

-   **`map_layout(val)`**: Returns 'C' for C-contiguous, 'F' for Fortran-contiguous, and 'A' otherwise [numba/np/numpy_support.py:221-227]().
-   **`is_contiguous() / is_fortran()`**: Manual calculation of contiguity based on shapes and strides for internal use [numba/np/numpy_support.py:229-250]().

**Sources:** [numba/np/numpy_support.py:221-250]()

---

# Page: Parallel Computing

# Parallel Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/developer/threading_implementation.rst](docs/source/developer/threading_implementation.rst)
- [docs/source/user/threading-layer.rst](docs/source/user/threading-layer.rst)
- [numba/_pymodule.h](numba/_pymodule.h)
- [numba/core/typing/setdecl.py](numba/core/typing/setdecl.py)
- [numba/cpython/setobj.py](numba/cpython/setobj.py)
- [numba/np/ufunc/_num_threads.c](numba/np/ufunc/_num_threads.c)
- [numba/np/ufunc/gufunc_scheduler.cpp](numba/np/ufunc/gufunc_scheduler.cpp)
- [numba/np/ufunc/gufunc_scheduler.h](numba/np/ufunc/gufunc_scheduler.h)
- [numba/np/ufunc/omppool.cpp](numba/np/ufunc/omppool.cpp)
- [numba/np/ufunc/parallel.py](numba/np/ufunc/parallel.py)
- [numba/np/ufunc/tbbpool.cpp](numba/np/ufunc/tbbpool.cpp)
- [numba/np/ufunc/workqueue.c](numba/np/ufunc/workqueue.c)
- [numba/np/ufunc/workqueue.h](numba/np/ufunc/workqueue.h)
- [numba/parfors/parfor.py](numba/parfors/parfor.py)
- [numba/tests/doc_examples/test_parallel_chunksize.py](numba/tests/doc_examples/test_parallel_chunksize.py)
- [numba/tests/support.py](numba/tests/support.py)
- [numba/tests/test_interpreter.py](numba/tests/test_interpreter.py)
- [numba/tests/test_mixed_tuple_unroller.py](numba/tests/test_mixed_tuple_unroller.py)
- [numba/tests/test_parfors.py](numba/tests/test_parfors.py)
- [numba/tests/test_parfors_passes.py](numba/tests/test_parfors_passes.py)
- [numba/tests/test_sets.py](numba/tests/test_sets.py)
- [numba/tests/test_stencils.py](numba/tests/test_stencils.py)

</details>



This page documents Numba's automatic parallelization capabilities, which allow efficient multi-core execution of Python and NumPy code. It covers the architecture of the parallelization system, the transformation of data-parallel patterns into parallel regions (parfors), and the underlying threading infrastructure.

## Overview

Numba's parallel computing system is activated by the `parallel=True` keyword argument in the `@jit` or `@njit` decorators. It automatically transforms data-parallel operations—such as NumPy array math, ufuncs, and explicit `prange` loops—into a specialized Intermediate Representation (IR) node called a `Parfor` [[numba/parfors/parfor.py:5-14]]().

The system relies on three major subsystems:
1.  **Array Analysis**: A symbolic reasoning engine that proves array shapes are compatible, enabling safe fusion and parallelization [[numba/parfors/parfor.py:89-92]]().
2.  **Parfor Transformations**: A series of compiler passes that identify parallel patterns, fuse adjacent loops, and optimize data access [[numba/parfors/parfor.py:7-10]]().
3.  **Threading Backends**: Low-level execution engines (TBB, OpenMP, or a built-in Workqueue) that manage thread pools and task scheduling [[docs/source/user/threading-layer.rst:20-27]]().

### System Architecture

The following diagram illustrates the flow from Python source to parallel execution backends.

```mermaid
graph TD
    subgraph "Compilation Pipeline"
        A["Python Source"] --> B["Numba IR"]
        B --> C["Type Inference"]
        C --> D["Array Analysis"]
        D --> E["Parfor Pass"]
        E --> F["Parfor Fusion"]
        F --> G["Parfor Lowering"]
    end

    subgraph "Runtime Execution"
        G --> H["GUFunc Kernel"]
        H --> I["Thread Scheduler"]
        I --> J["Threading Backend"]
        J --> K1["TBB"]
        J --> K2["OpenMP"]
        J --> K3["Workqueue"]
    end

    style E fill:none
    style F fill:none
    style G fill:none
```
**Sources:** [[numba/parfors/parfor.py:6-14]](), [[numba/np/ufunc/parallel.py:49-72]](), [[docs/source/user/threading-layer.rst:20-27]]()

## Parallel For-Loops (Parfors)

The `Parfor` is a high-level IR node representing a data-parallel loop nest [[numba/parfors/parfor.py:6-10]](). Unlike standard Python loops, `Parfor` nodes explicitly encode the iteration space and are designed for transformation into multi-threaded kernels.

The transformation pipeline involves:
*   **Pattern Recognition**: Identifying NumPy functions (e.g., `np.dot`, `np.sum`) and converting them to `Parfor` nodes [[numba/parfors/parfor.py:131-163]]().
*   **Loop Fusion**: Combining multiple `Parfor` nodes into a single loop to improve cache locality and reduce synchronization overhead [[numba/parfors/parfor.py:9-10]]().
*   **Stencil Optimization**: Special handling for stencil patterns via `StencilPass` [[numba/parfors/parfor.py:37-37]]().

For details, see [Parallel For-Loops (Parfors)](#4.1).

**Sources:** [[numba/parfors/parfor.py:1-14]](), [[numba/parfors/parfor.py:131-163]](), [[numba/parfors/parfor.py:37-37]]()

## Array Analysis System

Array analysis is the mathematical foundation of Numba's parallelizer. It uses symbolic reasoning to track relationships between array dimensions [[numba/parfors/parfor.py:89-92]](). This system allows Numba to:
*   Verify that arrays in an expression like `A + B` have the same shape without knowing the exact runtime dimensions.
*   Insert `assert_equiv` checks to ensure runtime safety [[numba/parfors/parfor.py:92-92]]().
*   Inform the fusion pass when two parallel regions share the same iteration space.

For details, see [Array Analysis System](#4.2).

**Sources:** [[numba/parfors/parfor.py:89-99]]()

## Parfor Lowering and Code Generation

Lowering transforms high-level `Parfor` nodes into LLVM-compatible instructions. This process extracts the loop body into a kernel suitable for parallel execution.

Key steps in lowering include:
*   **GUFunc Generation**: The body of the parfor is extracted into a "Generalized Universal Function" kernel [[numba/np/ufunc/parallel.py:49-72]]().
*   **Scheduling**: Code is generated to call `numba_parallel_for`, which invokes the underlying scheduler to distribute work across threads [[numba/np/ufunc/parallel.py:140-143]]().
*   **GIL Management**: The parallel wrapper handles ensuring the GIL is released/acquired correctly during thread dispatch [[numba/np/ufunc/parallel.py:125-127]]().

For details, see [Parfor Lowering and Code Generation](#4.3).

**Sources:** [[numba/np/ufunc/parallel.py:49-176]]()

## Threading Backends

Numba abstracts the underlying hardware concurrency through a "Threading Layer". Users can select between different backends via the `NUMBA_THREADING_LAYER` environment variable or `numba.config.THREADING_LAYER` [[docs/source/user/threading-layer.rst:50-52]]().

| Backend | Requirements | Best For |
| :--- | :--- | :--- |
| `tbb` | `tbb` package installed [[docs/source/user/threading-layer.rst:30-33]]() | Complex workloads, Intel CPUs |
| `omp` | OpenMP runtime (e.g., `libgomp`) [[docs/source/user/threading-layer.rst:29-29]]() | Standard Linux/Windows environments |
| `workqueue` | None (Built-in) [[docs/source/user/threading-layer.rst:28-28]]() | Lightweight tasks, zero dependencies |

For details, see [Threading Backends](#4.4).

**Sources:** [[docs/source/user/threading-layer.rst:20-38]](), [[docs/source/user/threading-layer.rst:142-160]]()

## Code Entity Map

The following diagram maps high-level parallel concepts to the specific classes and functions in the Numba codebase.

```mermaid
graph LR
    subgraph "Logic Space"
        L1["IR Transformation"]
        L2["Shape Reasoning"]
        L3["LLVM Generation"]
        L4["Thread Management"]
    end

    subgraph "Code Space"
        C1["Parfor"]
        C2["array_analysis"]
        C3["ParallelUFuncBuilder"]
        C4["numba_parallel_for"]
    end

    L1 --- C1
    L2 --- C2
    L3 --- C3
    L4 --- C4

    subgraph "File Locations"
        F1["numba/parfors/parfor.py"]
        F2["numba/parfors/array_analysis.py"]
        F3["numba/np/ufunc/parallel.py"]
        F4["numba/np/ufunc/workqueue.c"]
    end

    C1 --- F1
    C2 --- F2
    C3 --- F3
    C4 --- F4
```
**Sources:** [[numba/parfors/parfor.py:6-33]](), [[numba/np/ufunc/parallel.py:140-160]](), [[numba/np/ufunc/parallel.py:181-181]]()

---

# Page: Parallel For-Loops (Parfors)

# Parallel For-Loops (Parfors)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/jit-compilation.rst](docs/source/reference/jit-compilation.rst)
- [docs/source/user/examples.rst](docs/source/user/examples.rst)
- [docs/source/user/faq.rst](docs/source/user/faq.rst)
- [docs/source/user/parallel.rst](docs/source/user/parallel.rst)
- [docs/source/user/vectorize.rst](docs/source/user/vectorize.rst)
- [numba/core/typeconv/typeconv.py](numba/core/typeconv/typeconv.py)
- [numba/core/typing/setdecl.py](numba/core/typing/setdecl.py)
- [numba/cpython/setobj.py](numba/cpython/setobj.py)
- [numba/parfors/parfor.py](numba/parfors/parfor.py)
- [numba/tests/doc_examples/test_examples.py](numba/tests/doc_examples/test_examples.py)
- [numba/tests/support.py](numba/tests/support.py)
- [numba/tests/test_interpreter.py](numba/tests/test_interpreter.py)
- [numba/tests/test_mixed_tuple_unroller.py](numba/tests/test_mixed_tuple_unroller.py)
- [numba/tests/test_parfors.py](numba/tests/test_parfors.py)
- [numba/tests/test_parfors_passes.py](numba/tests/test_parfors_passes.py)
- [numba/tests/test_sets.py](numba/tests/test_sets.py)
- [numba/tests/test_stencils.py](numba/tests/test_stencils.py)

</details>



Parallel For-Loops (Parfors) is Numba's subsystem for automatically parallelizing loops and array operations to run efficiently on multi-core CPUs. This system transforms sequential loops and data-parallel patterns into a special IR node called `Parfor`. These nodes are then processed through several compiler phases that convert them into parallel execution regions using threading backends like OpenMP, TBB, or Numba's internal workqueue system.

## Overview

The Parfors system identifies loops with parallelizable patterns in user code and transforms them into a special IR node. This transformation occurs when users enable the `parallel=True` option in the `@njit` decorator or use the `prange` function [docs/source/user/parallel.rst:10-13]().

### Compilation Flow

```mermaid
flowchart TB
    A["Python Code with loops"] -->|"@njit(parallel=True)"| B["Numba Compiler"]
    B --> C["Type Inference"]
    C --> D["PreParforPass"]
    D --> E["ParforPass"]
    E --> F["ParforFusionPass"]
    F --> G["ParforPreLoweringPass"]
    G --> H["Parallel GUFunc Generation"]
    H --> I["Native Lowering"]
    I --> J["Parallel Machine Code"]
    
    subgraph "Execution Backends"
        K["TBB Backend"]
        L["OpenMP Backend"]
        M["Workqueue Backend"]
    end
    
    J --> K
    J --> L
    J --> M
```
Sources: [numba/parfors/parfor.py:6-14](), [numba/core/compiler.py:42-43]()

## Parfor Architecture

The Parfors subsystem consists of several key components that work together to transform sequential loops into parallel execution.

### The Parfor IR Node
At the heart of the system is the `Parfor` IR node. It extends the standard Numba IR to represent a data-parallel loop.

```mermaid
classDiagram
    class Parfor {
        +id: int
        +loop_nests: List[LoopNest]
        +init_block: Block
        +loop_body: Dict[int, Block]
        +index_var: Var
        +equiv_set: EquivSet
        +patterns: List[Tuple]
        +flags: Dict
        +races: Set
        +redvars: List
        +reddict: Dict
        +params: List
    }
    
    class LoopNest {
        +index_variable: Var
        +start: int/Var
        +stop: int/Var
        +step: int/Var
    }
    
    Parfor --> LoopNest: contains
```
Sources: [numba/parfors/parfor.py:31-33](), [numba/parfors/parfor.py:524-603]() (Note: Parfor is an IR extension defined in this module).

### Compiler Pipeline Stages

| Pass Name | File/Class | Responsibility |
| :--- | :--- | :--- |
| **PreParforPass** | `numba/parfors/parfor.py` | Replaces NumPy functions (like `sum`, `dot`, `mean`) with parallel implementations [numba/parfors/parfor.py:131-163](). |
| **ParforPass** | `numba/parfors/parfor.py` | Recognizes `prange` and array expressions, transforming them into `Parfor` nodes [numba/parfors/parfor.py:33-38](). |
| **ParforFusionPass** | `numba/parfors/parfor.py` | Analyzes data flow between adjacent Parfors to merge them, reducing synchronization overhead [numba/parfors/parfor.py:9-10](). |
| **StencilPass** | `numba/stencils/stencilparfor.py` | Converts stencil kernels into Parfor nodes [numba/parfors/parfor.py:37-38](). |

Sources: [numba/parfors/parfor.py:6-14](), [numba/core/compiler.py:42-43]()

## Data-Parallel Pattern Recognition

The system automatically identifies and parallelizes several patterns:

1.  **Explicit Loops**: Loops using `numba.prange` are directly converted [docs/source/user/parallel.rst:77-81]().
2.  **NumPy Ufuncs**: Element-wise operations on arrays (unary, binary, comparison) are lowered into parallel loops [docs/source/user/parallel.rst:35-44]().
3.  **Reductions**: Operations like `np.sum`, `np.prod`, `np.min`, or `np.max` are transformed into parallel reductions [docs/source/user/parallel.rst:46-48]().
4.  **Array Creation**: Functions like `np.zeros`, `np.ones`, and `np.arange` [docs/source/user/parallel.rst:49-53]().

### Array Analysis
Before parallelization, Numba performs symbolic shape analysis. It uses an `EquivSet` to track which array dimensions are guaranteed to be the same size, ensuring that parallelizing across them is safe [numba/parfors/parfor.py:89-92](). This is handled by the `array_analysis` module [numba/parfors/array_analysis.py:1-5]().

Sources: [numba/parfors/parfor.py:89-92](), [docs/source/user/parallel.rst:32-70]()

## Parfor Lowering and Code Generation

The lowering process transforms a `Parfor` node into a parallel task.

### GUFunc Generation
The loop body is extracted into a "Generalized Universal Function" (GUFunc). This function contains the logic for a subset of the iteration space. This is often triggered when `parallel=True` is set [docs/source/user/parallel.rst:10-25]().

### Thread Scheduling and Reductions
For a Parfor with reductions, the system handles the following:
1.  **Reduction Variables**: A reduction is inferred if a variable is updated by a supported operator (e.g., `+=`, `*=`, `min()`) [docs/source/user/parallel.rst:82-87]().
2.  **Scheduling**: The compiler generates code that calls the threading backend to partition the iteration space [numba/tests/test_stencils.py:130-131]().
3.  **Internal Prange**: Numba uses `internal_prange` as a sentinel for parallel loop boundaries during transformation [numba/parfors/parfor.py:125-128]().

```mermaid
sequenceDiagram
    participant Lowerer as "ParforLower"
    participant GUFunc as "Generated GUFunc"
    participant Scheduler as "Threading Backend"
    
    Lowerer->>Lowerer: Allocate Reduction Arrays (per-thread)
    Lowerer->>Scheduler: Call do_scheduling(loop_bounds)
    Scheduler->>GUFunc: Execute chunk on Thread N
    GUFunc->>Lowerer: Store partial result in RedArray[N]
    Lowerer->>Lowerer: Final sequential reduction over RedArray
```
Sources: [numba/parfors/parfor.py:141-163](), [numba/tests/test_stencils.py:130-131](), [docs/source/user/parallel.rst:82-97]()

## Optimization: Parfor Fusion

The `ParforFusionPass` merges adjacent Parfor nodes when they share compatible iteration spaces and there are no data dependencies preventing it. This minimizes synchronization overhead and improves cache locality [numba/parfors/parfor.py:9-10]().

Key mechanisms for fusion:
- **Dependency Analysis**: Checking if the output of one Parfor is consumed by another.
- **Loop Alignment**: Ensuring the bounds of the loops match symbolically using `array_analysis`.

Sources: [numba/parfors/parfor.py:6-14](), [numba/parfors/parfor.py:89-92]()

## Implementation Details

### File Mapping and Key Symbols

| Code Entity | Location | Role |
| :--- | :--- | :--- |
| `Parfor` | `numba/parfors/parfor.py` | IR node class for parallel loops. |
| `init_prange` | `numba/parfors/parfor.py:116` | Sentinel call for reduction initialization. |
| `internal_prange` | `numba/parfors/parfor.py:125` | Internal representation of parallel ranges. |
| `min_parallel_impl` | `numba/parfors/parfor.py:131` | Parallel implementation for `min` reduction. |
| `StencilPass` | `numba/parfors/parfor.py:37` | Transformation of stencil kernels. |
| `array_analysis` | `numba/parfors/array_analysis.py` | Symbolic shape and dependency analysis. |

Sources: [numba/parfors/parfor.py:31-40](), [numba/parfors/parfor.py:116-130](), [numba/parfors/parfor.py:131-163]()

---

# Page: Array Analysis System

# Array Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [numba/parfors/array_analysis.py](numba/parfors/array_analysis.py)
- [numba/tests/test_array_analysis.py](numba/tests/test_array_analysis.py)
- [numba/tests/test_copy_propagate.py](numba/tests/test_copy_propagate.py)
- [numba/tests/test_inlining.py](numba/tests/test_inlining.py)
- [numba/tests/test_ir_utils.py](numba/tests/test_ir_utils.py)
- [numba/tests/test_remove_dead.py](numba/tests/test_remove_dead.py)

</details>



## Purpose and Scope

The Array Analysis System is responsible for tracking and reasoning about array shapes and sizes during compilation to enable safe automatic parallelization. It performs equivalence analysis to determine when arrays have compatible dimensions, enabling the compiler to safely fuse operations and generate parallel code. This system is a prerequisite for the Parfor transformation passes.

The analysis is implemented primarily in `numba/parfors/array_analysis.py` and is integrated into the compilation pipeline as a specialized IR transformation pass.

Sources: `[numba/parfors/array_analysis.py:1-844]()`

## Core Concepts

The array analysis system solves a fundamental problem in automatic parallelization: proving that arrays involved in operations have compatible shapes. When NumPy operations like `A + B` are encountered, the compiler must verify that `A` and `B` have equivalent shapes to safely parallelize the operation.

The system operates through three key mechanisms:

1.  **Equivalence Tracking**: Maintains relationships between array dimensions, variables, and constants.
2.  **Symbolic Reasoning**: Derives new equivalences through arithmetic relationships (e.g., if `m = n + 1` and `p = n + 1`, then `m` equals `p`).
3.  **Runtime Assertions**: Inserts checks when compile-time proof is insufficient.

The analysis runs as a dataflow analysis pass over the Numba IR, propagating equivalence information through control flow and inserting `assert_equiv()` calls where needed.

Sources: `[numba/parfors/array_analysis.py:207-359]()`, `[numba/tests/test_array_analysis.py:174-204]()`

## Architecture Overview

Title: Array Analysis System Pipeline and Integration
```mermaid
graph TB
    subgraph "Analysis Pipeline"
        IR["numba.core.ir.FunctionIR<br/>(blocks)"]
        AA["numba.parfors.array_analysis.ArrayAnalysis<br/>run(blocks)"]
        EQUIV["EquivSet<br/>Management"]
        ASSERT["assert_equiv()<br/>Insertion"]
    end
    
    subgraph "Equivalence Classes"
        BASE["numba.parfors.array_analysis.EquivSet<br/>Base Class"]
        SHAPE["numba.parfors.array_analysis.ShapeEquivSet<br/>Shape Tracking"]
        SYMB["numba.parfors.array_analysis.SymbolicEquivSet<br/>Symbolic Reasoning"]
    end
    
    subgraph "Analysis State"
        TYPEMAP["state.typemap<br/>Variable Types"]
        DEFS["ir_utils.build_definitions<br/>SSA/Multiple"]
        EXTSHP["SymbolicEquivSet.ext_shapes<br/>Extended Shapes"]
    end
    
    subgraph "Integration Points"
        TEST_PASS["numba.tests.test_array_analysis.ArrayAnalysisPass<br/>Test Entry"]
        COMPILER["numba.core.compiler.Compiler<br/>Pipeline"]
        RM_DEAD["numba.core.ir_utils.remove_dead<br/>Cleanup"]
    end
    
    IR --> AA
    AA --> EQUIV
    AA --> ASSERT
    
    BASE --> SHAPE
    SHAPE --> SYMB
    
    EQUIV --> BASE
    AA --> SYMB
    
    TYPEMAP --> AA
    DEFS --> AA
    EXTSHP --> SYMB
    
    COMPILER --> TEST_PASS
    TEST_PASS --> AA
    AA --> RM_DEAD
```

The system consists of three equivalence set classes that form a hierarchy, with each adding more sophisticated reasoning capabilities. The `ArrayAnalysis` class orchestrates the analysis by maintaining equivalence sets per basic block and propagating them through control flow.

Sources: `[numba/parfors/array_analysis.py:207-844]()`, `[numba/tests/test_array_analysis.py:92-109]()`, `[numba/tests/test_remove_dead.py:75-80]()`

## EquivSet Class Hierarchy

Title: Array Analysis Equivalence Class Structure
```mermaid
graph TB
    subgraph "EquivSet - Base Equivalence Tracking"
        ES_DATA["obj_to_ind: dict<br/>ind_to_obj: dict<br/>next_ind: int"]
        ES_OPS["insert_equiv(*objs)<br/>is_equiv(*objs)<br/>intersect(other)<br/>get_equiv_const(obj)"]
    end
    
    subgraph "ShapeEquivSet - Array Shape Tracking"
        SES_DATA["typemap: dict<br/>defs: dict<br/>ind_to_var: dict<br/>ind_to_const: dict"]
        SES_OPS["get_shape(name)<br/>get_shape_classes(name)<br/>has_shape(name)<br/>define(name, redefined)"]
    end
    
    subgraph "SymbolicEquivSet - Symbolic Reasoning"
        SYMS_DATA["def_by: dict<br/>ref_by: dict<br/>ext_shapes: dict<br/>rel_map: dict<br/>wrap_map: dict"]
        SYMS_OPS["get_rel(name)<br/>insert_equiv_symbolic()<br/>reason about slices"]
    end
    
    ES_DATA --> ES_OPS
    ES_OPS --> SES_DATA
    SES_DATA --> SES_OPS
    SES_OPS --> SYMS_DATA
    SYMS_DATA --> SYMS_OPS
```

| Class | Purpose | Key Data Structures |
| :--- | :--- | :--- |
| `EquivSet` | Track arbitrary object equivalences | `obj_to_ind`, `ind_to_obj` mappings |
| `ShapeEquivSet` | Track array shape equivalences with type awareness | `typemap`, `ind_to_var`, `defs` |
| `SymbolicEquivSet` | Perform symbolic arithmetic reasoning | `def_by`, `ref_by`, `ext_shapes` |

Sources: `[numba/parfors/array_analysis.py:207-359]()`, `[numba/parfors/array_analysis.py:360-669]()`, `[numba/parfors/array_analysis.py:741-844]()`

## EquivSet: Base Equivalence Tracking

The `EquivSet` class implements the fundamental equivalence tracking mechanism using a union-find-like structure. Objects are mapped to equivalence class indices, allowing efficient membership testing and set operations.

**Core Operations:**

*   `insert_equiv(*objs)`: Merges objects into the same equivalence class at `[numba/parfors/array_analysis.py:329-333]()`.
*   `is_equiv(*objs)`: Tests if all objects belong to the same class at `[numba/parfors/array_analysis.py:298-307]()`.
*   `intersect(equiv_set)`: Computes intersection of two equivalence sets at `[numba/parfors/array_analysis.py:335-357]()`.
*   `get_equiv_const(obj)`: Retrieves constant value if equivalent to one at `[numba/parfors/array_analysis.py:309-319]()`.

The `_insert()` method at `[numba/parfors/array_analysis.py:266-296]()` is the core algorithm that merges equivalence classes. When inserting multiple objects, it finds the minimum existing index and reassigns all objects and their existing equivalents to this index.

Sources: `[numba/parfors/array_analysis.py:207-357]()`, `[numba/tests/test_array_analysis.py:53-90]()`

## ShapeEquivSet: Array Shape Tracking

`ShapeEquivSet` extends `EquivSet` to handle Numba IR variables and constants, with special handling for multi-dimensional arrays. It breaks down arrays and tuples into per-dimension equivalence tracking.

**Key Features:**

1.  **Type-Aware Decomposition**: Arrays are decomposed into per-dimension shape components at `[numba/parfors/array_analysis.py:420-461]()`.
    *   `array_name` becomes `("array_name#0", "array_name#1", ...)` for each dimension.
    *   0D arrays are treated as scalars.
2.  **Variable Definition Tracking**: The `defs` dictionary tracks how many times variables are defined at `[numba/parfors/array_analysis.py:671-729]()`.
    *   Single-definition variables can be used for shape reasoning.
    *   Multi-definition variables are invalidated from equivalence sets.
3.  **Shape Retrieval**: `get_shape(name)` returns a tuple of variables representing the shape at `[numba/parfors/array_analysis.py:602-624]()`.

The `define()` method at `[numba/parfors/array_analysis.py:671-729]()` handles variable redefinitions by removing them from equivalence sets when they're assigned multiple times, preventing incorrect shape reasoning for non-SSA variables.

Sources: `[numba/parfors/array_analysis.py:360-669]()`, `[numba/tests/test_array_analysis.py:269-480]()`

## SymbolicEquivSet: Symbolic Reasoning

`SymbolicEquivSet` extends `ShapeEquivSet` with the ability to reason about arithmetic relationships between variables. This enables deriving equivalences for array slices and offset-based indexing patterns.

**Symbolic Relationship Tracking:**

The system maintains two key mappings:

1.  **`def_by` Dictionary**: Maps a variable to its definition as `(base_var, offset)`.
    *   Example: if `p = m + 1`, then `def_by['p'] = ('m', 1)`.
2.  **`ref_by` Dictionary**: Maps a variable to all variables defined relative to it.
    *   Example: if `p = m + 1` and `q = m + 2`, then `ref_by['m'] = [('p', -1), ('q', -2)]`.

**Slice Equivalence Reasoning:**

When arrays are sliced with expressions like `A[1:n-1]` and `B[2:n]`, the system can prove the resulting shapes are equivalent by symbolically comparing the slice boundaries.

**Extended Shape Storage:**

The `ext_shapes` dictionary at `[numba/parfors/array_analysis.py:778]()` stores shapes for IR nodes beyond simple variables, particularly:
*   `ir.SetItem` nodes: shape of target array.
*   Slice objects: wrapped indices after `wrap_index()` processing.

**Relative Size Mapping:**

The `rel_map` at `[numba/parfors/array_analysis.py:779-783]()` associates symbolic size expressions with equivalence classes, enabling reuse of computed relationships.

Sources: `[numba/parfors/array_analysis.py:741-844]()`, `[numba/tests/test_array_analysis.py:524-633]()`

## ArrayAnalysis Pass

The `ArrayAnalysis` class orchestrates the complete analysis by performing dataflow analysis over the IR. It maintains per-block equivalence sets and iteratively propagates information until reaching a fixed point.

Title: ArrayAnalysis Pass Logic Flow
```mermaid
graph TB
    subgraph "Initialization"
        INIT["ArrayAnalysis.__init__()<br/>Create SymbolicEquivSet"]
        TM_STORE["Store state.typemap<br/>state.calltypes"]
    end
    
    subgraph "Main Analysis Loop"
        RUN["run(blocks)"]
        TOPO["Find topological order<br/>ir_utils.find_topo_order()"]
        ITER["Iterate until fixed point"]
    end
    
    subgraph "Per-Block Processing"
        BLOCK["run_on_block(equiv_set, block)"]
        STMT["Process each statement"]
        PROP["Propagate to successors"]
    end
    
    subgraph "Statement Handlers"
        ASSIGN["Handle ir.Assign<br/>_analyze_op_*()"]
        CALL["Handle function calls<br/>_analyze_op_call()"]
        SETITEM["Handle array updates<br/>_analyze_op_setitem()"]
    end
    
    subgraph "Output Generation"
        INSERT["Insert assert_equiv()"]
        EQUIV_SETS["Store ArrayAnalysis.equiv_sets<br/>per block"]
    end
    
    INIT --> TM_STORE
    TM_STORE --> RUN
    RUN --> TOPO
    TOPO --> ITER
    ITER --> BLOCK
    BLOCK --> STMT
    STMT --> ASSIGN
    STMT --> CALL
    STMT --> SETITEM
    STMT --> PROP
    ASSIGN --> INSERT
    CALL --> INSERT
    INSERT --> EQUIV_SETS
    PROP --> ITER
```

**Key Methods:**

| Method | Purpose | Location |
| :--- | :--- | :--- |
| `run(blocks)` | Main analysis entry point | `[numba/parfors/array_analysis.py:1016-1107]()` |
| `run_on_block(equiv_set, block)` | Process single basic block | `[numba/parfors/array_analysis.py:1111-1369]()` |
| `_analyze_op_call(lhs, func_var, args)` | Handle function calls | `[numba/parfors/array_analysis.py:1438-1763]()` |
| `_analyze_op_setitem(equiv_set, stmt)` | Handle array updates | `[numba/parfors/array_analysis.py:1902-1960]()` |
| `_insert_equiv_assert(equiv_set, msg, loc, *vars)` | Insert runtime checks | `[numba/parfors/array_analysis.py:2098-2110]()` |

**Analysis Algorithm:**

1.  **Compute CFG**: Build control flow graph at `[numba/parfors/array_analysis.py:1016-1017]()`.
2.  **Initialize**: Create empty `equiv_set` for each block at `[numba/parfors/array_analysis.py:1020-1023]()`.
3.  **Topological Processing**: Process blocks in topological order at `[numba/parfors/array_analysis.py:1028-1032]()`.
4.  **Fixed-Point Iteration**: Continue until no changes at `[numba/parfors/array_analysis.py:1035-1072]()`.
5.  **Equivalence Intersection**: Merge equivalences at join points at `[numba/parfors/array_analysis.py:1056-1072]()`.

Sources: `[numba/parfors/array_analysis.py:975-2110]()`, `[numba/tests/test_array_analysis.py:92-172]()`

## Statement Analysis Patterns

The array analysis handles different IR statement types to extract and propagate equivalence information. The handlers at `[numba/parfors/array_analysis.py:1438-1960]()` implement these patterns, extracting size information from function signatures and operation semantics.

**Recognized Patterns:**

| Pattern | Handler | Equivalence Generated |
| :--- | :--- | :--- |
| `np.zeros(n)` | `_analyze_call_np_zeros` | `result.shape[0] ≡ n` |
| `A + B` | `_analyze_broadcast_op` | `A.shape ≡ B.shape ≡ result.shape` |
| `A.shape` | `_analyze_op_getattr` | `result ≡ (A#0, A#1, ...)` |
| `A[i:j]` | `_analyze_op_getitem` | complex slice equivalence |
| `A = B` | `_analyze_op_assign` | `A ≡ B` (shape-wise) |

Sources: `[numba/parfors/array_analysis.py:1438-1960]()`, `[numba/tests/test_array_analysis.py:269-373]()`

## Runtime Assertion Insertion

When the analysis cannot prove shape equivalence at compile time, it inserts calls to `assert_equiv()` to verify compatibility at runtime.

**Assertion Intrinsic:**

The `assert_equiv()` function is defined at `[numba/parfors/array_analysis.py:142-204]()` as an intrinsic that:
1.  Accepts a tuple of arrays, tuples, or integers.
2.  Compares dimensions pairwise at runtime using `cgutils.unpack_tuple`.
3.  Raises `AssertionError` with custom message if shapes mismatch via `context.call_conv.return_user_exc`.

**Insertion Strategy:**

Assertions are inserted in these scenarios:
1.  **Binary Operations**: When operand shapes are not provably equivalent at `[numba/parfors/array_analysis.py:1856-1862]()`.
2.  **Function Calls**: When array arguments don't have proven compatible shapes.
3.  **Array Creation**: When size arguments are not in the same equivalence class.
4.  **Assignments**: When LHS and RHS shapes differ in equivalence sets.

The insertion logic at `[numba/parfors/array_analysis.py:2098-2110]()` creates the IR nodes that call the intrinsic with appropriate error messages.

Sources: `[numba/parfors/array_analysis.py:142-204]()`, `[numba/parfors/array_analysis.py:2098-2110]()`, `[numba/tests/test_array_analysis.py:286-373]()`

## wrap_index Intrinsic

The `wrap_index()` intrinsic at `[numba/parfors/array_analysis.py:81-126]()` handles Python's negative index semantics for symbolic reasoning.

**Purpose:**

When analyzing slices like `A[i:j]`, the analysis must account for negative indices that wrap around (e.g., `-1` means last element). The intrinsic computes the effective index given a dimension size.

**Computation Logic:**

The intrinsic handles bounds checking and wrapping using LLVM IR `builder.icmp_signed` and `builder.select` at `[numba/parfors/array_analysis.py:115-124]()`. The corresponding literal implementation at `[numba/parfors/array_analysis.py:129-139]()` provides a Python version for compile-time constant folding.

**Usage in Analysis:**

The `wrap_map` dictionary at `[numba/parfors/array_analysis.py:790]()` caches equivalence classes for wrapped indices, enabling the system to recognize that `A[1:n-1]` and `B[1:m-1]` have equivalent slice sizes when `n` and `m` are equivalent.

Sources: `[numba/parfors/array_analysis.py:81-139]()`, `[numba/parfors/array_analysis.py:790]()`

---

# Page: Parfor Lowering and Code Generation

# Parfor Lowering and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/developer/threading_implementation.rst](docs/source/developer/threading_implementation.rst)
- [docs/source/user/threading-layer.rst](docs/source/user/threading-layer.rst)
- [numba/_pymodule.h](numba/_pymodule.h)
- [numba/core/inline_closurecall.py](numba/core/inline_closurecall.py)
- [numba/core/ir_utils.py](numba/core/ir_utils.py)
- [numba/core/postproc.py](numba/core/postproc.py)
- [numba/core/typed_passes.py](numba/core/typed_passes.py)
- [numba/np/ufunc/_num_threads.c](numba/np/ufunc/_num_threads.c)
- [numba/np/ufunc/gufunc_scheduler.cpp](numba/np/ufunc/gufunc_scheduler.cpp)
- [numba/np/ufunc/gufunc_scheduler.h](numba/np/ufunc/gufunc_scheduler.h)
- [numba/np/ufunc/omppool.cpp](numba/np/ufunc/omppool.cpp)
- [numba/np/ufunc/parallel.py](numba/np/ufunc/parallel.py)
- [numba/np/ufunc/tbbpool.cpp](numba/np/ufunc/tbbpool.cpp)
- [numba/np/ufunc/workqueue.c](numba/np/ufunc/workqueue.c)
- [numba/np/ufunc/workqueue.h](numba/np/ufunc/workqueue.h)
- [numba/parfors/parfor_lowering.py](numba/parfors/parfor_lowering.py)
- [numba/parfors/parfor_lowering_utils.py](numba/parfors/parfor_lowering_utils.py)
- [numba/stencils/stencil.py](numba/stencils/stencil.py)
- [numba/stencils/stencilparfor.py](numba/stencils/stencilparfor.py)
- [numba/tests/doc_examples/test_parallel_chunksize.py](numba/tests/doc_examples/test_parallel_chunksize.py)
- [numba/tests/test_ir_inlining.py](numba/tests/test_ir_inlining.py)

</details>



This document describes how Parfor nodes in Numba's intermediate representation (IR) are lowered to executable LLVM code. For information about Parfor creation and pattern recognition, see [Parallel For-Loops (Parfors)](#4.1). For details on the array analysis that enables safe parallelization, see [Array Analysis System](#4.2).

## Overview

Parfor lowering is the process of converting high-level Parfor IR nodes into LLVM code that executes in parallel. This involves:

1.  Transforming the Parfor body into a generalized universal function (GUFunc).
2.  Generating code to divide iteration space across threads via a scheduler.
3.  Handling reductions across thread-local results.
4.  Integrating with threading backends (see [Threading Backends](#4.4)).

The lowering process occurs after type inference and optimization passes, immediately before final LLVM code generation [numba/parfors/parfor_lowering.py:73-85]().

Sources: [numba/parfors/parfor_lowering.py:1-100](), [numba/parfors/parfor.py:6-14]()

## Lowering Architecture

### ParforLower Class

The `ParforLower` class extends Numba's standard `Lower` class to handle `parfor.Parfor` nodes during LLVM code generation.

Title: Parfor Lowering Class Hierarchy and Entry Point
```mermaid
graph TB
    Lower["numba.core.lowering.Lower<br/>(Base Class)"]
    ParforLower["numba.parfors.parfor_lowering.ParforLower<br/>(Parfor Extension)"]
    
    Lower --> ParforLower
    
    ParforLower -->|"lower_inst()"| CheckInst{"isinstance(inst,<br/>parfor.Parfor)?"}
    CheckInst -->|Yes| LowerParfor["_lower_parfor_parallel()"]
    CheckInst -->|No| StandardLower["super().lower_inst()"]
    
    LowerParfor --> CustomLowerer{"parfor.lowerer<br/>is None?"}
    CustomLowerer -->|Yes| StdLowering["_lower_parfor_parallel_std()"]
    CustomLowerer -->|No| UsrLowering["parfor.lowerer()"]
    
    StdLowering --> InitBlock["Lower init_block"]
    InitBlock --> CreateGUFunc["_create_gufunc_for_parfor_body()"]
    CreateGUFunc --> CallGUFunc["call_parallel_gufunc()"]
```

**Key Implementation Points:**

*   **Custom Instruction Lowering**: `ParforLower.lower_inst()` intercepts Parfor nodes [numba/parfors/parfor_lowering.py:50-54]().
*   **Pluggable Lowerers**: Parfors can specify custom lowerers via `parfor.lowerer`, allowing specialized code generation for certain operations (e.g., stencil-specific lowering) [numba/parfors/parfor_lowering.py:66-71]().
*   **SROA Disabled**: Static single assignment (SSA) style optimizations (Scalar Replacement of Aggregates) are explicitly disabled because Parfor use-def analysis is incompatible with standard SROA [numba/parfors/parfor_lowering.py:57-63]().

Sources: [numba/parfors/parfor_lowering.py:45-71](), [numba/core/typed_passes.py:17]()

## Standard Parfor Lowering Pipeline

The `_lower_parfor_parallel_std()` function implements the main lowering algorithm. It divides the process into initialization, function creation, and parallel invocation.

Title: Standard Lowering Pipeline Stages
```mermaid
graph LR
    subgraph "Phase 1: Setup"
        A["Parse Parfor<br/>Structure"] --> B["Lower init_block<br/>Instructions"]
        B --> C["Allocate Reduction<br/>Arrays"]
    end
    
    subgraph "Phase 2: GUFunc Creation"
        C --> D["Extract Parfor<br/>Body"]
        D --> E["Create Function<br/>Signature"]
        E --> F["Compile as<br/>Sequential Code"]
        F --> G["Wrap in<br/>GUFunc"]
    end
    
    subgraph "Phase 3: Scheduling"
        G --> H["Generate Shape<br/>Signature"]
        H --> I["Call do_scheduling()"]
        I --> J["Execute GUFunc<br/>in Parallel"]
    end
    
    subgraph "Phase 4: Finalization"
        J --> K["Combine Thread<br/>Results"]
        K --> L["Finalize<br/>Reductions"]
    end
```

### Phase 1: Initialization and Setup

The `init_block` contains code that must execute before the parallel loop (e.g., allocating output arrays).

Title: Initialization Block Processing
```mermaid
graph TB
    InitBlock["Parfor.init_block"] --> LowerInsts["Lower Each<br/>Instruction"]
    LowerInsts --> RaceVars["Allocate Race<br/>Variables"]
    RaceVars --> AliasAnalysis["find_potential_aliases_parfor()"]
    
    AliasAnalysis --> RedArrays{"Reductions<br/>Present?"}
    RedArrays -->|Yes| AllocReduce["Allocate Per-Thread<br/>Reduction Arrays"]
    RedArrays -->|No| Continue["Continue"]
    
    AllocReduce --> GetThreads["Call _iget_num_threads()"]
    GetThreads --> CreateArrays["Create np.empty()<br/>for Each Reduction"]
```

**Reduction Array Allocation**: For each reduction variable, a per-thread array is created. If the reduction is scalar, the array has shape `(num_threads,)`. If it is an array reduction, the shape is `(num_threads, *original_shape)` [numba/parfors/parfor_lowering.py:142-245]().

**ParforLoweringBuilder Usage**: The helper class `ParforLoweringBuilder` is used to programmatically construct the IR for these allocations and initializations [numba/parfors/parfor_lowering_utils.py:10-189]().

Sources: [numba/parfors/parfor_lowering.py:73-245](), [numba/parfors/parfor_lowering_utils.py:10-189]()

## GUFunc Generation

Parfors are lowered as **Generalized Universal Functions** (GUFuncs). This allows Numba to reuse the parallel dispatch infrastructure originally built for NumPy ufuncs.

### GUFunc Structure and Transformation

Title: Parfor to GUFunc Transformation Mapping
```mermaid
graph TB
    subgraph "Original Parfor IR"
        P1["for i in prange(N):<br/>  for j in prange(M):<br/>    out[i,j] = func(a[i], b[j])"]
    end
    
    subgraph "Generated GUFunc"
        G1["gufunc_kernel(sched, a, b, out):"]
        G1 --> G2["start, stop = sched"]
        G2 --> G3["for _i in range(start, stop):<br/>  i, j = unravel(_i)"]
        G3 --> G4["  out[i,j] = func(a[i], b[j])"]
    end
    
    subgraph "Main Function Lowering"
        C1["ranges = compute_ranges()"]
        C1 --> C2["sched = do_scheduling(ranges)"]
        C2 --> C3["numba_parallel_for(gufunc_kernel, sched, ...)"]
    end
    
    P1 -.Transforms To.-> G1
    C3 -.Invokes.-> G1
```

### Function Creation Process

The `_create_gufunc_for_parfor_body()` function performs the following steps:

1.  **Extract Body**: Copies loop body blocks into a new Function IR [numba/parfors/parfor_lowering.py:346-354]().
2.  **Parameter Identification**: Determines which variables are inputs, outputs, or reductions using `parfor.params` [numba/parfors/parfor_lowering.py:358-373]().
3.  **Signature Construction**: Builds a function signature where the first argument is always the scheduler [numba/parfors/parfor_lowering.py:366-375]().
4.  **Sequential Compilation**: The Parfor body is compiled as sequential code within the GUFunc [numba/parfors/parfor_lowering.py:344]().

Sources: [numba/parfors/parfor_lowering.py:346-396]()

## Reduction Handling

Reductions combine thread-local results into a final result after the parallel region completes.

### Reduction Lowering Logic

Title: Reduction Type Dispatch and Lowering
```mermaid
graph TB
    RedType{"Reduction<br/>Type"}
    
    RedType -->|"Trivial Inplace<br/>Binop"| TrivRed["operator.iadd<br/>operator.imul<br/>etc."]
    RedType -->|"Non-Trivial"| NonTrivRed["functools.reduce<br/>custom functions"]
    
    TrivRed --> BinopHandler["_lower_trivial_inplace_binops()"]
    NonTrivRed --> CustomHandler["_lower_non_trivial_reduce()"]
    
    BinopHandler --> EmitLoop["Generate Loop<br/>Over Thread Results"]
    CustomHandler --> EmitSeq["Generate Sequence<br/>of Operations"]
    
    EmitLoop --> FinalValue["Store Final<br/>Result"]
    EmitSeq --> FinalValue
```

**Implementation Details**:
*   **Trivial Reductions**: Uses predefined identity values (e.g., 0 for add, 1 for mul) and standard binary operators [numba/parfors/parfor_lowering.py:469-504]().
*   **Non-Trivial Reductions**: Handles complex reduction logic by generating a sequence of calls to the reduction function [numba/parfors/parfor_lowering.py:506-542]().
*   **Finalization**: `_parfor_lowering_finalize_reduction()` emits the LLVM instructions to perform the final accumulation across the per-thread reduction arrays [numba/parfors/parfor_lowering.py:428-461]().

Sources: [numba/parfors/parfor_lowering.py:414-626]()

## Scheduler Integration

The scheduler is responsible for dividing the total iteration space among the available threads.

### Scheduling and Dispatch

Title: Thread Dispatch and Scheduler Interaction
```mermaid
graph TB
    subgraph "Pre-Scheduling"
        A["Compute Loop<br/>Ranges"] --> B["loop_ranges =<br/>[(start, stop, step), ...]"]
    end
    
    subgraph "GUFunc Call Setup"
        B --> D["call_parallel_gufunc()"]
        D --> E["Build Argument<br/>List"]
        E --> F["sched + inputs +<br/>outputs + reductions"]
    end
    
    subgraph "Parallel Execution"
        F --> G["ParallelGUFuncBuilder"]
        G --> H["numba_parallel_for"]
        H --> I["do_scheduling()"]
        I --> J["Execute GUFunc<br/>in Each Thread"]
    end
    
    subgraph "Threading Backends"
        J --> K["TBB / OpenMP / Workqueue"]
    end
```

**numba_parallel_for**: This is the C-level entry point that links Numba's generated code to the selected threading layer [numba/np/ufunc/parallel.py:142-143](). It receives the GUFunc pointer and the scheduler array.

**Thread Count**: The available thread count is determined via `get_thread_count()` which reads `config.NUMBA_NUM_THREADS` [numba/np/ufunc/parallel.py:36-46]().

Sources: [numba/parfors/parfor_lowering.py:378-396](), [numba/np/ufunc/parallel.py:49-176]()

## Integration with Compilation Pipeline

Parfor lowering is integrated into the Numba compiler machinery as a specialized lowering pass.

Title: Parfor Lowering in the Compiler Pipeline
```mermaid
graph LR
    subgraph "Typed Passes"
        A["NopythonTypeInference"] --> B["PreParforPass"]
        B --> C["ParforPass"]
        C --> D["ParforFusionPass"]
        D --> E["ParforPreLoweringPass"]
    end
    
    subgraph "Lowering Stage"
        E --> F["IRLegalization"]
        F --> G["NativeParforLowering<br/>(Uses ParforLower)"]
    end
```

**NativeParforLowering**: This pass initializes the `ParforLower` instance and triggers the lowering of the Function IR into LLVM [numba/core/typed_passes.py:543-574]().

Sources: [numba/core/typed_passes.py:11-20](), [numba/core/typed_passes.py:543-574]()

## ParforLoweringBuilder Helper

The `ParforLoweringBuilder` class provides a high-level API for generating IR nodes during the lowering phase.

| Method | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `bind_global_function()` | Creates a reference to a global function (e.g., `np.empty`) | Uses `ir.Global` and updates `typemap` [numba/parfors/parfor_lowering_utils.py:114-142]() |
| `make_tuple_variable()` | Builds an IR tuple from a list of variables | Uses `ir.Expr.build_tuple` [numba/parfors/parfor_lowering_utils.py:144-154]() |
| `call()` | Emits a function call IR node | Uses `ir.Expr.call` and updates `calltypes` [numba/parfors/parfor_lowering_utils.py:168-189]() |
| `assign()` | Creates an assignment and lowers it immediately | Calls `lowerer.lower_inst()` [numba/parfors/parfor_lowering_utils.py:156-166]() |

Sources: [numba/parfors/parfor_lowering_utils.py:10-189]()

## Diagnostics and Debugging

### Configuration Options
*   `DEBUG_ARRAY_OPT`: If set to true, prints the Parfor IR and lowering steps to stdout [numba/parfors/parfor_lowering.py:97-104]().

### Safety Warnings
*   `NumbaParallelSafetyWarning`: Issued if a potential race condition is detected during lowering that cannot be automatically resolved [numba/parfors/parfor_lowering.py:40]().

Sources: [numba/parfors/parfor_lowering.py:38-41](), [numba/parfors/parfor.py:105-110]()

---

# Page: Threading Backends

# Threading Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/developer/threading_implementation.rst](docs/source/developer/threading_implementation.rst)
- [docs/source/reference/jit-compilation.rst](docs/source/reference/jit-compilation.rst)
- [docs/source/user/examples.rst](docs/source/user/examples.rst)
- [docs/source/user/faq.rst](docs/source/user/faq.rst)
- [docs/source/user/parallel.rst](docs/source/user/parallel.rst)
- [docs/source/user/threading-layer.rst](docs/source/user/threading-layer.rst)
- [docs/source/user/vectorize.rst](docs/source/user/vectorize.rst)
- [numba/_pymodule.h](numba/_pymodule.h)
- [numba/core/typeconv/typeconv.py](numba/core/typeconv/typeconv.py)
- [numba/np/ufunc/__init__.py](numba/np/ufunc/__init__.py)
- [numba/np/ufunc/_num_threads.c](numba/np/ufunc/_num_threads.c)
- [numba/np/ufunc/gufunc_scheduler.cpp](numba/np/ufunc/gufunc_scheduler.cpp)
- [numba/np/ufunc/gufunc_scheduler.h](numba/np/ufunc/gufunc_scheduler.h)
- [numba/np/ufunc/omppool.cpp](numba/np/ufunc/omppool.cpp)
- [numba/np/ufunc/parallel.py](numba/np/ufunc/parallel.py)
- [numba/np/ufunc/tbbpool.cpp](numba/np/ufunc/tbbpool.cpp)
- [numba/np/ufunc/workqueue.c](numba/np/ufunc/workqueue.c)
- [numba/np/ufunc/workqueue.h](numba/np/ufunc/workqueue.h)
- [numba/parfors/__init__.py](numba/parfors/__init__.py)
- [numba/tests/doc_examples/test_examples.py](numba/tests/doc_examples/test_examples.py)
- [numba/tests/doc_examples/test_parallel_chunksize.py](numba/tests/doc_examples/test_parallel_chunksize.py)
- [numba/tests/test_num_threads.py](numba/tests/test_num_threads.py)
- [numba/tests/test_parallel_backend.py](numba/tests/test_parallel_backend.py)
- [numba/tests/threading_backend_usecases.py](numba/tests/threading_backend_usecases.py)

</details>



This page documents the available threading backends in Numba for parallel execution on CPU targets: Intel Threading Building Blocks (TBB), OpenMP, and Workqueue. It explains their implementation, configuration, and selection mechanisms. For details on how parallel code is generated, see [Parallel For-Loops (Parfors)](#4.1) and [Parfor Lowering and Code Generation](#4.3).

## Overview of Numba's Threading Architecture

Numba performs parallel execution through a threading layer that manages a persistent thread pool. This layer is initialized lazily upon the first call to a parallel target (e.g., `@njit(parallel=True)` or `@vectorize(target='parallel')`) [numba/np/ufunc/parallel.py:181-184]().

Numba supports three backends:
- **TBB**: Intel Threading Building Blocks, providing task-stealing and sophisticated load balancing.
- **OpenMP**: Industry-standard parallel programming API.
- **Workqueue**: A built-in, simple task scheduler with no external dependencies [docs/source/user/threading-layer.rst:22-28]().

### Threading Layer Selection Logic

The selection of a backend is governed by environment variables and availability.

**Backend Selection Flow**
```mermaid
flowchart TD
    subgraph "Selection Logic Space"
        CONFIG["numba.core.config"]
        PRIO["THREADING_LAYER_PRIORITY"]
        LAYER["THREADING_LAYER"]
    end

    subgraph "Code Entity Space"
        LAUNCH["numba.np.ufunc.parallel._launch_threads()"]
        TBB_MOD["numba.np.ufunc.tbbpool"]
        OMP_MOD["numba.np.ufunc.omppool"]
        WQ_MOD["numba.np.ufunc.workqueue"]
    end

    CONFIG -->|Reads| LAYER
    LAYER -->|If 'default'| PRIO
    PRIO -->|Order| TBB_MOD
    PRIO -->|Order| OMP_MOD
    PRIO -->|Order| WQ_MOD
    
    LAUNCH -->|Initializes| TBB_MOD
    LAUNCH -->|Initializes| OMP_MOD
    LAUNCH -->|Initializes| WQ_MOD
```
Sources:
- [numba/core/config.py:399-406]()
- [numba/np/ufunc/parallel.py:181-184]()
- [docs/source/user/threading-layer.rst:59-78]()

## Thread Pool Configuration

### Thread Count and Masking
Numba determines the maximum number of threads at startup, typically matching the CPU core count [numba/np/ufunc/parallel.py:36-46](). Numba never launches new threads beyond this initial set. Instead, it uses **Thread Masking** to programmatically limit the number of active threads for a specific region [docs/source/developer/threading_implementation.rst:49-61]().

- `set_num_threads(n)`: Sets a thread-local mask to use $n$ threads for subsequent parallel regions [numba/np/ufunc/tbbpool.cpp:52-56]().
- `get_num_threads()`: Returns the current active mask [numba/np/ufunc/tbbpool.cpp:58-69]().

### Implementation of Thread Local Storage (TLS)
To prevent race conditions in nested parallel regions, the thread mask is stored in Thread Local Storage (TLS) [docs/source/developer/threading_implementation.rst:94-98](). When a "main" thread launches a parallel region, it propagates its mask to the worker threads [docs/source/developer/threading_implementation.rst:111-126]().

**Thread Mask Propagation Sequence**
```mermaid
sequenceDiagram
    participant M as Main Thread (TLS)
    participant W as Worker Threads (TLS)
    participant B as Backend (parallel_for)

    Note over M: set_num_threads(4)
    M->>B: parallel_for(mask=4)
    B->>W: Update TLS mask = 4
    Note over W: Execute Kernel
    W->>B: Nested parallel call?
    B->>W: Use inherited mask=4
```
Sources:
- [numba/np/ufunc/tbbpool.cpp:49-50]()
- [numba/np/ufunc/omppool.cpp:58]()
- [numba/np/ufunc/workqueue.c:319]()
- [docs/source/developer/threading_implementation.rst:111-126]()

## Backend Implementations

### Intel TBB (`tbbpool`)
Implemented in C++ using `tbb::task_arena` and `tbb::parallel_for`. It supports a `fix_tls_observer` to ensure that any thread joining the TBB arena inherits the correct Numba thread mask [numba/np/ufunc/tbbpool.cpp:88-100]().

- **Minimum Version**: TBB 2021.6 [numba/np/ufunc/tbbpool.cpp:25-27]().
- **Key Function**: `parallel_for` uses `tbb::blocked_range` to partition the iteration space [numba/np/ufunc/tbbpool.cpp:161-164]().

### OpenMP (`omppool`)
Uses standard OpenMP pragmas. It is highly dependent on the system compiler (GNU, Intel, or MSVC) [numba/np/ufunc/omppool.cpp:30-39]().

- **Implementation**: Uses `#pragma omp parallel num_threads(num_threads)` to set the region size [numba/np/ufunc/omppool.cpp:159]().
- **Fork Safety**: GNU OpenMP is explicitly flagged as not fork-safe. The backend checks the PID and terminates if a fork is detected after initialization [numba/np/ufunc/omppool.cpp:113-123]().

### Workqueue (`workqueue`)
A custom C implementation using pthreads (Unix) or Windows Threads [numba/np/ufunc/workqueue.c:69-71](). It maintains a set of worker threads that spin on a task queue [numba/np/ufunc/workqueue.c:1-10]().

- **Nesting**: Workqueue does not support nested parallelism; it will abort if a nested parallel region is entered [numba/np/ufunc/workqueue.c:54-59]().

## Parallel Scheduling and Chunking

The `gufunc_scheduler.cpp` provides logic to divide the iteration space [numba/np/ufunc/gufunc_scheduler.cpp:224-230]().

### Parallel Chunksize
Users can control the granularity of work distribution using `set_parallel_chunksize(n)`.
- If `chunksize == 0` (default), the scheduler creates one evenly-sized chunk per worker thread [numba/np/ufunc/gufunc_scheduler.cpp:22-23]().
- If `chunksize > 0`, the iteration space is divided into chunks of size $n$, potentially creating more tasks than threads to improve load balancing [numba/np/ufunc/gufunc_scheduler.cpp:113-121]().

```python
from numba import njit, prange, set_parallel_chunksize

@njit(parallel=True)
def work(n):
    for i in prange(n): # Scheduler uses chunksize
        pass

set_parallel_chunksize(4)
work(12) # Creates 3 chunks of size 4
```
Sources:
- [numba/np/ufunc/gufunc_scheduler.cpp:103-111]()
- [numba/tests/doc_examples/test_parallel_chunksize.py:58-66]()

## Runtime API and Selection Summary

| Feature | TBB | OpenMP | Workqueue |
| :--- | :--- | :--- | :--- |
| **Safety** | Fork & Thread Safe | Thread Safe (mostly) | Fork & Thread Safe |
| **Load Balancing** | Task Stealing | Static/Dynamic | Work Sharing |
| **Nested Parallel** | Supported | Supported | Not Supported |
| **Library Req.** | `tbb` | `libgomp`/`libiomp5` | None |

### Configuration Variables
- `NUMBA_THREADING_LAYER`: `tbb`, `omp`, `workqueue`, `safe`, `forksafe`, `threadsafe` [docs/source/user/threading-layer.rst:102-106]().
- `NUMBA_NUM_THREADS`: Integer limit for the pool [numba/np/ufunc/parallel.py:40-43]().
- `NUMBA_THREADING_LAYER_PRIORITY`: Space-separated list of backend names [docs/source/user/threading-layer.rst:62-65]().

Sources:
- [numba/np/ufunc/parallel.py:36-46]()
- [numba/tests/test_parallel_backend.py:32-47]()
- [docs/source/user/threading-layer.rst:145-160]()

---

# Page: CUDA GPU Support

# CUDA GPU Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/numba-white-icon-rgb.svg](docs/_static/numba-white-icon-rgb.svg)
- [docs/source/cuda-reference/kernel.rst](docs/source/cuda-reference/kernel.rst)
- [docs/source/cuda/cuda_array_interface.rst](docs/source/cuda/cuda_array_interface.rst)
- [docs/source/cuda/external-memory.rst](docs/source/cuda/external-memory.rst)
- [numba/cuda/api.py](numba/cuda/api.py)
- [numba/cuda/codegen.py](numba/cuda/codegen.py)
- [numba/cuda/compiler.py](numba/cuda/compiler.py)
- [numba/cuda/cudadecl.py](numba/cuda/cudadecl.py)
- [numba/cuda/cudadrv/devicearray.py](numba/cuda/cudadrv/devicearray.py)
- [numba/cuda/cudadrv/driver.py](numba/cuda/cudadrv/driver.py)
- [numba/cuda/cudaimpl.py](numba/cuda/cudaimpl.py)
- [numba/cuda/decorators.py](numba/cuda/decorators.py)
- [numba/cuda/device_init.py](numba/cuda/device_init.py)
- [numba/cuda/dispatcher.py](numba/cuda/dispatcher.py)
- [numba/cuda/simulator/kernelapi.py](numba/cuda/simulator/kernelapi.py)
- [numba/cuda/stubs.py](numba/cuda/stubs.py)
- [numba/cuda/target.py](numba/cuda/target.py)
- [numba/cuda/tests/cudadrv/test_linker.py](numba/cuda/tests/cudadrv/test_linker.py)
- [numba/cuda/tests/cudapy/test_atomics.py](numba/cuda/tests/cudapy/test_atomics.py)
- [numba/cuda/tests/cudapy/test_cuda_array_interface.py](numba/cuda/tests/cudapy/test_cuda_array_interface.py)
- [numba/cuda/tests/cudapy/test_dispatcher.py](numba/cuda/tests/cudapy/test_dispatcher.py)
- [numba/cuda/tests/cudapy/test_inspect.py](numba/cuda/tests/cudapy/test_inspect.py)
- [numba/cuda/tests/cudapy/test_intrinsics.py](numba/cuda/tests/cudapy/test_intrinsics.py)
- [numba/cuda/tests/cudapy/test_ipc.py](numba/cuda/tests/cudapy/test_ipc.py)
- [numba/cuda/tests/cudapy/test_operator.py](numba/cuda/tests/cudapy/test_operator.py)
- [numba/cuda/tests/cudapy/test_optimization.py](numba/cuda/tests/cudapy/test_optimization.py)

</details>



This document describes Numba's CUDA GPU compilation and runtime system. It covers the architecture for compiling Python functions to PTX/cubin code, managing GPU memory, launching kernels, and providing device interoperability through the CUDA Array Interface.

For specific CUDA compilation details, see [CUDA Compilation System](#5.1). For memory management internals, see [CUDA Memory Management](#5.3). For writing CUDA kernels, see [CUDA Kernel Programming](#5.4).

---

## System Overview

Numba's CUDA support enables users to write GPU kernels and device functions in Python using the `@cuda.jit` decorator. The system compiles Python code to PTX (Parallel Thread Execution) or LTO-IR (Link-Time Optimization Intermediate Representation), manages GPU memory through a sophisticated memory management layer, and provides interoperability with other GPU libraries via the CUDA Array Interface.

The CUDA target is a complete alternate compilation path from Numba's CPU target, with its own type system, calling conventions, and code generation pipeline.

**Key Components:**
- **Decorators**: `@cuda.jit` for marking GPU code, supporting both kernels and device functions [numba/cuda/decorators.py:14-55]().
- **Compilation Pipeline**: `CUDACompiler` defines the pipeline for generating PTX/cubin via NVVM [numba/cuda/compiler.py:119-149]().
- **Dispatcher**: `CUDADispatcher` manages kernel specialization and launch configuration [numba/cuda/dispatcher.py:576-616]().
- **Driver Wrapper**: `Driver` class (singleton) abstracting CUDA driver API calls [numba/cuda/cudadrv/driver.py:212-226]().
- **Memory Management**: `DeviceNDArray` provides a NumPy-like interface for GPU allocations [numba/cuda/cudadrv/devicearray.py:62-117]().

Sources: [numba/cuda/decorators.py:14-175](), [numba/cuda/compiler.py:119-209](), [numba/cuda/dispatcher.py:41-99](), [numba/cuda/cudadrv/driver.py:212-226]()

---

## CUDA Subsystem Architecture

The following diagram maps high-level system components to their implementation entities in the codebase.

### System Architecture Diagram
```mermaid
graph TB
    subgraph "User Layer"
        ["@cuda.jit decorator"] -- "numba/cuda/decorators.py:14" --> DECORATOR["jit()"]
        ["cuda.to_device()"] -- "numba/cuda/api.py:97" --> USERAPI["to_device()"]
    end
    
    subgraph "Dispatcher Layer"
        ["CUDADispatcher"] -- "numba/cuda/dispatcher.py:576" --> CUDADISP["CUDADispatcher"]
        ["_Kernel"] -- "numba/cuda/dispatcher.py:41" --> KERNEL["_Kernel"]
        ["_LaunchConfiguration"] -- "numba/cuda/dispatcher.py:514" --> LAUNCHCFG["_LaunchConfiguration"]
    end
    
    subgraph "Compilation System"
        ["CUDACompiler"] -- "numba/cuda/compiler.py:119" --> CUDACOMP["CUDACompiler"]
        ["CUDATargetContext"] -- "numba/cuda/target.py:67" --> CUDATARGET["CUDATargetContext"]
        ["CUDACodeLibrary"] -- "numba/cuda/codegen.py:55" --> CODELIB["CUDACodeLibrary"]
        ["nvvm.compile_ir"] -- "numba/cuda/cudadrv/nvvm.py" --> NVVM["NVVM Compiler"]
    end
    
    subgraph "Driver & Runtime"
        ["Driver (singleton)"] -- "numba/cuda/cudadrv/driver.py:212" --> DRIVER["Driver"]
        ["Device"] -- "numba/cuda/cudadrv/driver.py:547" --> DEVICE["Device"]
        ["Context"] -- "numba/cuda/cudadrv/devices.py" --> CONTEXT["get_context()"]
    end
    
    subgraph "Memory Management"
        ["DeviceNDArray"] -- "numba/cuda/cudadrv/devicearray.py:62" --> DEVARRAY["DeviceNDArrayBase"]
        ["Memory Manager"] -- "numba/cuda/cudadrv/driver.py:709" --> MEMMGR["BaseCUDAMemoryManager"]
        ["MemoryPointer"] -- "numba/cuda/cudadrv/driver.py" --> MEMPTR["MemoryPointer"]
    end
    
    subgraph "Interoperability"
        ["CUDA Array Interface"] -- "numba/cuda/cudadrv/devicearray.py:120" --> CAI["__cuda_array_interface__"]
        ["IPC Support"] -- "numba/cuda/cudadrv/driver.py" --> IPC["IpcHandle"]
    end
    
    DECORATOR --> CUDADISP
    CUDADISP --> KERNEL
    CUDADISP --> LAUNCHCFG
    
    KERNEL --> CUDACOMP
    CUDACOMP --> CUDATARGET
    CUDATARGET --> CODELIB
    CODELIB --> NVVM
    
    LAUNCHCFG --> DRIVER
    DRIVER --> DEVICE
    DEVICE --> CONTEXT
    
    USERAPI --> DEVARRAY
    DEVARRAY --> MEMMGR
    MEMMGR --> MEMPTR
    
    DEVARRAY --> CAI
    DEVARRAY --> IPC
    
    NVVM --> CODELIB
    CODELIB --> KERNEL
```

**Description**: The CUDA subsystem is organized into layers. User code interacts through decorators and API functions. The dispatcher manages kernel compilation and launch configuration. The compilation system generates PTX/cubin code via NVVM. The driver layer wraps CUDA driver API calls. Memory management handles device allocations and provides interoperability.

Sources: [numba/cuda/decorators.py:14-175](), [numba/cuda/dispatcher.py:576-800](), [numba/cuda/compiler.py:119-209](), [numba/cuda/codegen.py:55-109](), [numba/cuda/cudadrv/driver.py:212-475](), [numba/cuda/cudadrv/devicearray.py:62-117]()

---

## Compilation Pipeline Flow

The CUDA compilation pipeline translates Python functions into executable GPU code through several intermediate stages.

### Pipeline Stage Diagram
```mermaid
graph LR
    subgraph "Frontend"
        PY["Python Function"] --> DISP["CUDADispatcher<br/>.compile()"]
        DISP --> COMP["CUDACompiler<br/>compiler.py:119"]
    end
    
    subgraph "CUDA Lowering"
        COMP --> CREATELIB["CreateLibrary pass<br/>compiler.py:96"]
        CREATELIB --> LOWER["NativeLowering<br/>to LLVM IR"]
        LOWER --> BACKEND["CUDABackend<br/>compiler.py:68"]
    end
    
    subgraph "Code Generation"
        BACKEND --> WRAP["Kernel Wrapper<br/>target.py:149"]
        WRAP --> NVVMIR["LLVM IR Modules"]
        NVVMIR --> NVVMCOMP["NVVM Compilation<br/>nvvm.compile_ir()"]
        NVVMCOMP --> PTX["PTX Code"]
    end
    
    subgraph "Linking"
        PTX --> LINKER["Linker<br/>driver.Linker"]
        LINKER --> CUBIN["Cubin Binary"]
        CUBIN --> MODULE["CUDAModule<br/>ctx.create_module_image()"]
        MODULE --> CUFUNC["CUfunction Handle"]
    end
```

**Description**: CUDA compilation starts with a Python function, performs type inference, and enters the `CUDACompiler` pipeline [numba/cuda/compiler.py:119-149](). It lowers to LLVM IR, wraps the device function in a kernel entry point [numba/cuda/target.py:149-183](), compiles to PTX via NVVM [numba/cuda/codegen.py:127-154](), and links with any external code to produce a cubin binary loaded as a `CUfunction` [numba/cuda/codegen.py:201-224]().

Sources: [numba/cuda/compiler.py:152-209](), [numba/cuda/target.py:149-183](), [numba/cuda/codegen.py:127-199]()

---

## Driver and Context Management

The CUDA driver layer provides a Python interface to the CUDA Driver API. The `Driver` class is a singleton that lazily initializes and wraps driver functions [numba/cuda/cudadrv/driver.py:212-226]().

### Driver Initialization

The `Driver` singleton manages CUDA initialization. It locates the driver library using `locate_driver_and_loader()` [numba/cuda/cudadrv/driver.py:101-141]() and initializes it via `cuInit(0)` during the first call to `ensure_initialized()` [numba/cuda/cudadrv/driver.py:243-262]().

**Driver API Access**: All CUDA driver functions are accessed through the `driver` singleton. Numba supports both standard ctypes-based bindings and the NVIDIA Python binding controlled by `config.CUDA_USE_NVIDIA_BINDING` [numba/cuda/cudadrv/driver.py:40-48]().

**Device Management**: The `Device` class represents a CUDA device [numba/cuda/cudadrv/driver.py:547-707](). It owns its primary context, which is lazily created and retained on first access [numba/cuda/cudadrv/driver.py:661-683]().

Sources: [numba/cuda/cudadrv/driver.py:212-707]()

---

## Memory Management Architecture

Memory management in Numba CUDA is handled through a system of pointers and managers. The primary interface for users is `DeviceNDArray` [numba/cuda/cudadrv/devicearray.py:62]().

### Allocation Strategy

When a `DeviceNDArray` is created, it requests memory from the active context [numba/cuda/cudadrv/devicearray.py:98-113](). Numba supports several allocation types:
- **Device Memory**: Allocated via `device_array()` [numba/cuda/api.py:137-145]().
- **Managed Memory**: Unified memory accessible by CPU and GPU, allocated via `managed_array()` [numba/cuda/api.py:149-175]().
- **Pinned Memory**: Pagelocked host memory, allocated via `pinned_array()` [numba/cuda/api.py:179-191]().

### Memory Manager Plugin System

Numba supports pluggable memory managers via the `BaseCUDAMemoryManager` interface [numba/cuda/cudadrv/driver.py:709-823](). This allows users to implement custom caching or allocation strategies.

Sources: [numba/cuda/api.py:97-247](), [numba/cuda/cudadrv/devicearray.py:62-117](), [numba/cuda/cudadrv/driver.py:709-823]()

---

## DeviceNDArray and Interoperability

`DeviceNDArray` is the GPU-side equivalent of a NumPy ndarray. It maintains metadata (shape, strides, dtype) and a `gpu_data` pointer [numba/cuda/cudadrv/devicearray.py:62-117]().

### CUDA Array Interface (CAI)

To facilitate zero-copy data exchange with other GPU libraries (like CuPy or PyTorch), `DeviceNDArray` implements the `__cuda_array_interface__` [numba/cuda/cudadrv/devicearray.py:119-139]().

| Key | Description |
|-----|-------------|
| `shape` | Tuple of dimension sizes [numba/cuda/cudadrv/devicearray.py:133]() |
| `data` | 2-tuple of (pointer, read_only_flag) [numba/cuda/cudadrv/devicearray.py:135]() |
| `typestr` | NumPy-style type string [numba/cuda/cudadrv/devicearray.py:136]() |
| `stream` | Associated CUDA stream handle [numba/cuda/cudadrv/devicearray.py:137]() |

Sources: [numba/cuda/cudadrv/devicearray.py:119-139](), [numba/cuda/api.py:22-85]()

---

## Kernel Execution Model

### CUDADispatcher and _Kernel

The `@cuda.jit` decorator returns a `CUDADispatcher` [numba/cuda/decorators.py:119](). When called, the dispatcher performs type inference and retrieves or compiles a specialized `_Kernel` object [numba/cuda/dispatcher.py:41-99]().

**Specialization**: `_Kernel` instances are compiled for specific argument types. The compilation result is a `CUDACodeLibrary` containing the PTX and eventually a `CUfunction` handle for the device [numba/cuda/dispatcher.py:123-134]().

### Launch Configuration

Kernels are launched using the bracket syntax `kernel[griddim, blockdim](*args)`. This configuration is captured by a `_LaunchConfiguration` object [numba/cuda/dispatcher.py:514](), which sets the grid dimensions, block dimensions, stream, and shared memory size for the subsequent call.

Sources: [numba/cuda/dispatcher.py:41-142](), [numba/cuda/dispatcher.py:514-574](), [numba/cuda/decorators.py:14-175]()

---

## Inspection and Debugging

Numba provides several tools to inspect the generated code at various stages of the compilation pipeline:

- **inspect_llvm()**: Returns the LLVM IR for the kernel [numba/cuda/dispatcher.py:234-238]().
- **inspect_asm()**: Returns the PTX assembly [numba/cuda/dispatcher.py:240-252]().
- **inspect_sass()**: Returns the SASS (Shader Assembly) using `nvdisasm` [numba/cuda/dispatcher.py:254-260]().
- **inspect_types()**: Provides a type-annotated version of the source code [numba/cuda/dispatcher.py:262-265]().

Sources: [numba/cuda/dispatcher.py:234-265](), [numba/cuda/codegen.py:16-53]()

---

# Page: CUDA Compilation System

# CUDA Compilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/cuda/cuda_compilation.rst](docs/source/cuda/cuda_compilation.rst)
- [docs/source/cuda/cuda_ffi.rst](docs/source/cuda/cuda_ffi.rst)
- [numba/cuda/codegen.py](numba/cuda/codegen.py)
- [numba/cuda/compiler.py](numba/cuda/compiler.py)
- [numba/cuda/cudadrv/nvvm.py](numba/cuda/cudadrv/nvvm.py)
- [numba/cuda/decorators.py](numba/cuda/decorators.py)
- [numba/cuda/dispatcher.py](numba/cuda/dispatcher.py)
- [numba/cuda/libdevicedecl.py](numba/cuda/libdevicedecl.py)
- [numba/cuda/nvvmutils.py](numba/cuda/nvvmutils.py)
- [numba/cuda/target.py](numba/cuda/target.py)
- [numba/cuda/tests/cudadrv/test_inline_ptx.py](numba/cuda/tests/cudadrv/test_inline_ptx.py)
- [numba/cuda/tests/cudadrv/test_linker.py](numba/cuda/tests/cudadrv/test_linker.py)
- [numba/cuda/tests/cudadrv/test_nvvm_driver.py](numba/cuda/tests/cudadrv/test_nvvm_driver.py)
- [numba/cuda/tests/cudapy/cache_usecases.py](numba/cuda/tests/cudapy/cache_usecases.py)
- [numba/cuda/tests/cudapy/cache_with_cpu_usecases.py](numba/cuda/tests/cudapy/cache_with_cpu_usecases.py)
- [numba/cuda/tests/cudapy/test_caching.py](numba/cuda/tests/cudapy/test_caching.py)
- [numba/cuda/tests/cudapy/test_casting.py](numba/cuda/tests/cudapy/test_casting.py)
- [numba/cuda/tests/cudapy/test_cffi.py](numba/cuda/tests/cudapy/test_cffi.py)
- [numba/cuda/tests/cudapy/test_compiler.py](numba/cuda/tests/cudapy/test_compiler.py)
- [numba/cuda/tests/cudapy/test_dispatcher.py](numba/cuda/tests/cudapy/test_dispatcher.py)
- [numba/cuda/tests/cudapy/test_inspect.py](numba/cuda/tests/cudapy/test_inspect.py)
- [numba/cuda/tests/cudapy/test_libdevice.py](numba/cuda/tests/cudapy/test_libdevice.py)
- [numba/cuda/tests/cudapy/test_mandel.py](numba/cuda/tests/cudapy/test_mandel.py)
- [numba/cuda/tests/cudapy/test_optimization.py](numba/cuda/tests/cudapy/test_optimization.py)
- [numba/cuda/tests/cudapy/test_userexc.py](numba/cuda/tests/cudapy/test_userexc.py)
- [numba/cuda/tests/doc_examples/ffi/functions.cu](numba/cuda/tests/doc_examples/ffi/functions.cu)
- [numba/cuda/tests/doc_examples/test_ffi.py](numba/cuda/tests/doc_examples/test_ffi.py)
- [numba/cuda/tests/nocuda/test_nvvm.py](numba/cuda/tests/nocuda/test_nvvm.py)
- [numba/tests/test_casting.py](numba/tests/test_casting.py)

</details>



The CUDA Compilation System in Numba is responsible for transforming Python code decorated with `@cuda.jit` into optimized GPU kernels that can execute on NVIDIA GPUs. This page explains the architecture and key components of this system, detailing how Python functions move through various compilation stages before becoming executable CUDA kernels.

## Overview of the CUDA Compilation Process

The CUDA compilation process transforms a Python function through multiple stages to produce executable GPU code. At a high level, the process follows these steps:

1. Python function is decorated with `@cuda.jit`.
2. When first invoked, the function enters the compilation pipeline via `CUDADispatcher`.
3. Type inference determines types for all variables.
4. IR (Intermediate Representation) is generated and legalized.
5. IR is lowered to LLVM IR.
6. LLVM IR is compiled to PTX (Parallel Thread Execution) via `libNVVM`.
7. Optionally, PTX is compiled to cubin (CUDA binary) via the CUDA driver's linker.
8. The resulting kernel is loaded onto the GPU and executed.

### Compilation Pipeline Flow
The following diagram bridges the high-level compilation stages to the specific code entities responsible for them.

Title: CUDA Compilation Pipeline Code Mapping
```mermaid
flowchart TD
    A["Python Function"] -->|"@cuda.jit"| B["CUDADispatcher"]
    B -->|"compile()"| C["CUDACompiler"]
    C -->|"run_pass()"| D["NativeLowering"]
    D -->|"create_library()"| E["CUDACodeLibrary"]
    E -->|"get_asm_str()"| F["nvvm.compile_ir()"]
    F -->|"NVVM Singleton"| G["libNVVM (PTX)"]
    G --> H["driver.Linker (Cubin)"]
    H --> I["_Kernel.launch()"]
    
    subgraph "numba.cuda.compiler"
    C["CUDACompiler"]
    D["NativeLowering"]
    end
    subgraph "numba.cuda.codegen"
    E["CUDACodeLibrary"]
    end
    subgraph "numba.cuda.cudadrv.nvvm"
    F["nvvm.compile_ir()"]
    G["NVVM Singleton"]
    end
```
Sources: [numba/cuda/compiler.py:119-150](), [numba/cuda/dispatcher.py:84-99](), [numba/cuda/codegen.py:127-154]()

## Key Components

### CUDADispatcher
The `CUDADispatcher` serves as the entry point. When a function is decorated with `@cuda.jit`, a `CUDADispatcher` instance is created to manage overloads and kernel launches [numba/cuda/dispatcher.py:576-623](). It handles the specialization of kernels based on argument types via the `specialize` method [numba/cuda/dispatcher.py:821-846]().

### CUDACompiler
The `CUDACompiler` class defines the pipeline by extending `CompilerBase`. It defines three primary stages: untyped, typed, and cuda_lowering [numba/cuda/compiler.py:119-134]().

The `cuda_lowering` pipeline specifically includes:
*   `IRLegalization`: Ensures IR is valid for GPU lowering [numba/cuda/compiler.py:139-140]().
*   `AnnotateTypes`: Generates type annotations for the function [numba/cuda/compiler.py:141]().
*   `CreateLibrary`: Initializes a `CUDACodeLibrary` with specific `nvvm_options` [numba/cuda/compiler.py:96-116]().
*   `NativeLowering`: Standard Numba lowering to LLVM IR [numba/cuda/compiler.py:145]().
*   `CUDABackend`: Finalizes the `CUDACompileResult` [numba/cuda/compiler.py:68-92]().

### _Kernel Class
The `_Kernel` class represents a specialized version of a Python function for specific argument types [numba/cuda/dispatcher.py:41-45](). It is responsible for:
*   Calling `compile_cuda` to generate LLVM IR [numba/cuda/dispatcher.py:84-90]().
*   Invoking `target_context.prepare_cuda_kernel` to create the entry point wrapper [numba/cuda/dispatcher.py:95-98]().
*   Managing cooperative launch requirements (e.g., linking `cudadevrt` if `grid_sync` is used) [numba/cuda/dispatcher.py:103-107]().
*   Linking external files or CUDA C++ wrappers for specialized math functions like `hsin`, `hcos`, etc. [numba/cuda/dispatcher.py:109-117]().

Sources: [numba/cuda/compiler.py:136-150](), [numba/cuda/dispatcher.py:41-139](), [numba/cuda/target.py:149-178]()

## NVVM and PTX Generation

Numba interfaces with `libNVVM` (NVIDIA's LLVM-to-PTX compiler) through the `numba.cuda.cudadrv.nvvm` module. 

### NVVM Singleton and Compilation Unit
The `NVVM` class is a process-wide singleton that loads the `nvvm` library and provides access to its API [numba/cuda/cudadrv/nvvm.py:75-153](). 
*   **Data Layout**: NVVM requires specific data layouts depending on the IR version. Numba handles the transition to 128-bit integer support (introduced in NVVM IR 1.8/CUDA 11.6) [numba/cuda/cudadrv/nvvm.py:164-169]().
*   **CompilationUnit**: Encapsulates an `nvvmProgram` handle, allowing modules and math libraries (`libdevice`) to be added before final PTX generation [numba/cuda/cudadrv/nvvm.py:201-210]().

### PTX vs. Cubin
*   **PTX**: Generated by `CUDACodeLibrary.get_asm_str()`. It uses `nvvm.compile_ir()` to transform LLVM IR into assembly [numba/cuda/codegen.py:127-154]().
*   **Cubin**: Generated by `CUDACodeLibrary.get_cubin()`. This uses the `driver.Linker` to assemble PTX into a device-specific binary. It also handles linking external files and `cudadevrt` [numba/cuda/codegen.py:174-199]().
*   **LTO-IR**: For CUDA toolkits 11.5+, Numba can generate Link Time Optimization IR using the `-gen-lto` option [numba/cuda/codegen.py:156-172]().

Title: NVVM Code Entity Interaction
```mermaid
classDiagram
    class NVVM {
        +nvvmCreateProgram()
        +nvvmCompileProgram()
        +get_ir_version()
        +data_layout
    }
    class CompilationUnit {
        +add_module()
        +compile()
        +get_result()
    }
    class CUDACodeLibrary {
        +get_asm_str()
        +get_cubin()
        +get_ltoir()
        -_ptx_cache
        -_cubin_cache
    }
    CUDACodeLibrary ..> CompilationUnit : uses
    CompilationUnit ..> NVVM : invokes API
```
Sources: [numba/cuda/cudadrv/nvvm.py:75-172](), [numba/cuda/codegen.py:55-199]()

## Specialization and Dispatch

The `CUDADispatcher` manages "overloads" (specializations). Unlike the CPU dispatcher which stores pointers to machine code, the CUDA dispatcher stores `_Kernel` instances [numba/cuda/dispatcher.py:48-50]().

### CUDA Flags and Options
Compilation is controlled by `CUDAFlags`, which include GPU-specific options:
*   `nvvm_options`: A dictionary passed directly to the NVVM compiler (e.g., `fastmath`, `opt` level) [numba/cuda/compiler.py:27-32]().
*   `compute_capability`: A tuple (major, minor) used to target specific GPU architectures [numba/cuda/compiler.py:33-37]().

### Compilation Entry Points
*   `compile_cuda`: The primary high-level function that runs the `CUDACompiler` pipeline [numba/cuda/compiler.py:152-208]().
*   `compile_ptx`: Used for inspection or manual compilation, returning the PTX string and return type [numba/cuda/tests/cudapy/test_compiler.py:24-33]().
*   `declare_device_function`: Allows declaring an external device function that will be linked later [numba/cuda/compiler.py:255-276]().

Sources: [numba/cuda/compiler.py:27-37](), [numba/cuda/compiler.py:152-208](), [numba/cuda/dispatcher.py:41-70]()

## Code Inspection Tools

Numba provides several methods for inspecting the results of the CUDA compilation system:

| Method | Output | Implementation |
| :--- | :--- | :--- |
| `inspect_llvm()` | LLVM IR | Returns strings from `CUDACodeLibrary.modules` [numba/cuda/codegen.py:112-119]() |
| `inspect_asm()` | PTX Assembly | Invokes `CUDACodeLibrary.get_asm_str()` [numba/cuda/codegen.py:127-154]() |
| `inspect_sass()` | SASS (Machine Code) | Uses `nvdisasm` on the result of `get_cubin()` [numba/cuda/codegen.py:43-46]() |
| `inspect_sass_cfg()`| Control Flow Graph | Uses `nvdisasm -cfg` on the cubin [numba/cuda/codegen.py:49-52]() |

Sources: [numba/cuda/codegen.py:16-52](), [numba/cuda/codegen.py:112-154]()

## Calling Conventions and ABI

The system supports specialized calling conventions:
*   **Numba CUDA ABI**: Default convention for Numba-compiled CUDA kernels.
*   **CUDACABICallConv**: Implements the C ABI for device functions, allowing them to return values directly rather than by reference [numba/cuda/compiler.py:15](), [numba/cuda/target.py:142-143]().
*   **C ABI Wrapper**: `cabi_wrap_function` generates a wrapper to allow Numba device functions to be called from external C/C++ CUDA code. This involves generating a specific LLVM wrapper that conforms to standard C calling conventions [numba/cuda/compiler.py:211-252]().

Sources: [numba/cuda/compiler.py:211-252](), [numba/cuda/target.py:142-143](), [numba/cuda/compiler.py:15]()

---

# Page: CUDA Driver and Runtime

# CUDA Driver and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/numba-white-icon-rgb.svg](docs/_static/numba-white-icon-rgb.svg)
- [docs/source/cuda/cuda_array_interface.rst](docs/source/cuda/cuda_array_interface.rst)
- [docs/source/cuda/external-memory.rst](docs/source/cuda/external-memory.rst)
- [numba/cuda/__init__.py](numba/cuda/__init__.py)
- [numba/cuda/api.py](numba/cuda/api.py)
- [numba/cuda/cuda_paths.py](numba/cuda/cuda_paths.py)
- [numba/cuda/cudadrv/devicearray.py](numba/cuda/cudadrv/devicearray.py)
- [numba/cuda/cudadrv/devices.py](numba/cuda/cudadrv/devices.py)
- [numba/cuda/cudadrv/driver.py](numba/cuda/cudadrv/driver.py)
- [numba/cuda/cudadrv/drvapi.py](numba/cuda/cudadrv/drvapi.py)
- [numba/cuda/cudadrv/enums.py](numba/cuda/cudadrv/enums.py)
- [numba/cuda/cudadrv/libs.py](numba/cuda/cudadrv/libs.py)
- [numba/cuda/cudadrv/ndarray.py](numba/cuda/cudadrv/ndarray.py)
- [numba/cuda/tests/cudadrv/test_context_stack.py](numba/cuda/tests/cudadrv/test_context_stack.py)
- [numba/cuda/tests/cudadrv/test_cuda_auto_context.py](numba/cuda/tests/cudadrv/test_cuda_auto_context.py)
- [numba/cuda/tests/cudadrv/test_cuda_driver.py](numba/cuda/tests/cudadrv/test_cuda_driver.py)
- [numba/cuda/tests/cudadrv/test_cuda_libraries.py](numba/cuda/tests/cudadrv/test_cuda_libraries.py)
- [numba/cuda/tests/cudadrv/test_cuda_memory.py](numba/cuda/tests/cudadrv/test_cuda_memory.py)
- [numba/cuda/tests/cudadrv/test_deallocations.py](numba/cuda/tests/cudadrv/test_deallocations.py)
- [numba/cuda/tests/cudadrv/test_pinned.py](numba/cuda/tests/cudadrv/test_pinned.py)
- [numba/cuda/tests/cudadrv/test_profiler.py](numba/cuda/tests/cudadrv/test_profiler.py)
- [numba/cuda/tests/cudadrv/test_reset_device.py](numba/cuda/tests/cudadrv/test_reset_device.py)
- [numba/cuda/tests/cudadrv/test_select_device.py](numba/cuda/tests/cudadrv/test_select_device.py)
- [numba/cuda/tests/cudadrv/test_streams.py](numba/cuda/tests/cudadrv/test_streams.py)
- [numba/cuda/tests/cudapy/test_cuda_array_interface.py](numba/cuda/tests/cudapy/test_cuda_array_interface.py)
- [numba/cuda/tests/cudapy/test_ipc.py](numba/cuda/tests/cudapy/test_ipc.py)
- [numba/cuda/tests/cudapy/test_multigpu.py](numba/cuda/tests/cudapy/test_multigpu.py)
- [numba/cuda/tests/nocuda/test_library_lookup.py](numba/cuda/tests/nocuda/test_library_lookup.py)
- [numba/misc/findlib.py](numba/misc/findlib.py)

</details>



This document describes Numba's interface to the NVIDIA CUDA driver and runtime APIs. This module serves as the foundation for Numba's CUDA support, providing direct interaction with NVIDIA GPUs, memory management, context handling, and stream synchronization.

## Overview

The CUDA Driver and Runtime module in Numba provides a comprehensive interface to NVIDIA's CUDA technology. It is responsible for:

- **Driver Initialization**: Locating and loading the CUDA shared library (`nvcuda.dll`, `libcuda.so`, or `libcuda.dylib`) [numba/cuda/cudadrv/driver.py:101-141]().
- **Device Management**: Discovering CUDA-capable GPUs and querying their compute capabilities and hardware attributes [numba/cuda/cudadrv/driver.py:543-655]().
- **Context Handling**: Managing the CUDA context stack, specifically focusing on Primary Contexts [numba/cuda/cudadrv/devices.py:90-144]().
- **Memory Management**: Allocating device memory, managed memory, and pinned host memory [numba/cuda/api.py:136-200]().
- **Stream and Event Synchronization**: Providing wrappers for asynchronous execution and timing [numba/cuda/cudadrv/driver.py:1515-1815]().

## Architecture

Numba interacts with the CUDA Driver API through two possible backends: a legacy `ctypes` wrapper or the official NVIDIA `cuda-python` bindings [numba/cuda/cudadrv/driver.py:40-53](). The `Driver` class acts as a singleton providing lazy access to these API functions [numba/cuda/cudadrv/driver.py:212-226]().

### Natural Language to Code Entity Space: Driver and Device

The following diagram maps high-level concepts to the specific Python classes and driver API prototypes that implement them.

**Driver and Device Entity Mapping**
```mermaid
graph TD
    subgraph "Numba Code Entities"
        D["Driver (numba.cuda.cudadrv.driver.Driver)"]
        DEV["Device (numba.cuda.cudadrv.driver.Device)"]
        RT["_Runtime (numba.cuda.cudadrv.devices._Runtime)"]
        CTX["Context (numba.cuda.cudadrv.driver.Context)"]
    end

    subgraph "CUDA Driver API (drvapi.py)"
        cuInit["cuInit"]
        cuDevGet["cuDeviceGet"]
        cuCtxPush["cuCtxPushCurrent"]
        cuPrimary["cuDevicePrimaryCtxRetain"]
    end

    D -- "calls" --> cuInit
    RT -- "manages" --> DEV
    DEV -- "id" --> cuDevGet
    CTX -- "handle" --> cuCtxPush
    DEV -- "get_primary_context()" --> cuPrimary

    Sources["Sources: [numba/cuda/cudadrv/driver.py:212-232], [numba/cuda/cudadrv/devices.py:90-108], [numba/cuda/cudadrv/drvapi.py:30-70]"]
```

Sources: [numba/cuda/cudadrv/driver.py:212-232](), [numba/cuda/cudadrv/devices.py:90-108](), [numba/cuda/cudadrv/drvapi.py:30-70]().

## Context Management

Numba implements a context management system that emulates the CUDA Runtime's behavior while working with the Driver API. It relies on a thread-local context stack [numba/cuda/cudadrv/devices.py:1-12]().

### Primary Contexts
Numba predominantly uses **Primary Contexts**. A primary context is unique to a device and can be shared between different libraries. Numba checks if an active context is the primary context for the device and will raise a `RuntimeError` if it is forced to operate on a non-primary context [numba/cuda/cudadrv/devices.py:146-172]().

### The Context Stack
The `_Runtime` singleton manages the context stack for each thread.
- `get_or_create_context(devnum)`: Retrieves the cached context for a device or creates it [numba/cuda/cudadrv/devices.py:130-144]().
- `ensure_context()`: A context manager that ensures a valid CUDA context is active for the duration of a block [numba/cuda/cudadrv/devices.py:110-129]().

Sources: [numba/cuda/cudadrv/devices.py:90-183](), [numba/cuda/cudadrv/driver.py:657-675]().

## Memory Management

Numba provides several allocation types to optimize data transfer and accessibility.

| Allocation Type | Function | Description |
| :--- | :--- | :--- |
| **Device** | `device_array` | Allocated on GPU VRAM. Inaccessible directly from host [numba/cuda/api.py:137-145](). |
| **Managed** | `managed_array` | Unified Memory (UM) accessible by both CPU and GPU. Handled by the driver page migrator [numba/cuda/api.py:148-175](). |
| **Pinned** | `pinned_array` | Page-locked host memory. Enables faster HtoD/DtoH transfers and async copies [numba/cuda/api.py:178-191](). |
| **Mapped** | `mapped_array` | Pinned host memory mapped into the GPU address space [numba/cuda/api.py:194-200](). |

### Memory Deallocation
Numba uses a deferred deallocation mechanism to prevent system crashes (especially on macOS) if the CUDA context is corrupted during resource cleanup [numba/cuda/cudadrv/driver.py:4-12](). Deallocations are queued in `_PendingDeallocs` and processed when the queue reaches a threshold or is explicitly flushed [numba/cuda/cudadrv/driver.py:1134-1180]().

Sources: [numba/cuda/api.py:136-200](), [numba/cuda/cudadrv/driver.py:4-12](), [numba/cuda/cudadrv/driver.py:1134-1180]().

## CUDA Array Interface (CAI)

The `__cuda_array_interface__` allows Numba to interoperate with other GPU libraries (like CuPy or PyTorch) without copying data [docs/source/cuda/cuda_array_interface.rst:9-20]().

### CAI Implementation in DeviceNDArray
The `DeviceNDArrayBase` class exports this interface, providing the following required fields:
- `shape`: Tuple of dimensions [numba/cuda/cudadrv/devicearray.py:133]().
- `typestr`: NumPy-style type string [numba/cuda/cudadrv/devicearray.py:136]().
- `data`: A 2-tuple of `(pointer, read-only-flag)` [numba/cuda/cudadrv/devicearray.py:135]().
- `version`: Currently version 3 [numba/cuda/cudadrv/devicearray.py:138]().
- `strides`: Byte strides for each dimension [numba/cuda/cudadrv/devicearray.py:134]().
- `stream`: The CUDA stream handle associated with the array [numba/cuda/cudadrv/devicearray.py:137]().

**CAI Data Flow: Host to Device Entity Space**
```mermaid
graph LR
    subgraph "Host Space (NumPy)"
        NP["ndarray"]
    end

    subgraph "Numba CUDA Logic"
        TD["to_device()"]
        DA["DeviceNDArray"]
        CAI["__cuda_array_interface__"]
    end

    subgraph "Driver API"
        cuMemAlloc["cuMemAlloc"]
        cuMemcpyHtoD["cuMemcpyHtoD"]
    end

    NP -- "data/dtype" --> TD
    TD -- "calls" --> cuMemAlloc
    cuMemAlloc -- "ptr" --> DA
    TD -- "calls" --> cuMemcpyHtoD
    DA -- "exports" --> CAI

    Sources["Sources: [numba/cuda/api.py:96-133], [numba/cuda/cudadrv/devicearray.py:119-139], [numba/cuda/cudadrv/drvapi.py:117-135]"]
```

Sources: [numba/cuda/api.py:96-133](), [numba/cuda/cudadrv/devicearray.py:119-139](), [numba/cuda/cudadrv/drvapi.py:117-135](), [docs/source/cuda/cuda_array_interface.rst:25-55]().

## Streams and Synchronization

Streams are used to manage concurrency. Work in the same stream is serialized, while work in different streams can overlap.

### Stream Types
Numba supports several stream variants:
1.  **Default Stream (0)**: The legacy synchronization point. In NVIDIA bindings, this is `CU_STREAM_DEFAULT` [numba/cuda/cudadrv/driver.py:47]().
2.  **Legacy Default Stream (1)**: Synchronizes with all other streams [docs/source/cuda/cuda_array_interface.rst:91]().
3.  **Per-thread Default Stream (2)**: Allows non-blocking execution relative to other threads [docs/source/cuda/cuda_array_interface.rst:92]().
4.  **External Streams**: Streams created by other libraries and wrapped by Numba via `numba.cuda.external_stream(ptr)` [numba/cuda/api.py:52]().

### Synchronization
- `numba.cuda.synchronize()`: Blocks the host until all preceding commands in the current context have completed [numba/cuda/cudadrv/driver.py:688-692]().
- `Stream.synchronize()`: Blocks until all operations in a specific stream are finished [numba/cuda/cudadrv/driver.py:1657-1662]().

Sources: [numba/cuda/api.py:325-407](), [numba/cuda/cudadrv/driver.py:1515-1675](), [numba/cuda/cudadrv/drvapi.py:25-29]().

## Inter-Process Communication (IPC)

On Linux systems, Numba supports IPC handles for sharing memory between processes without host-side serialization [numba/cuda/cudadrv/driver.py:50]().

- `Context.get_ipc_handle(memory)`: Creates a `IpcHandle` containing a `cu_ipc_mem_handle` [numba/cuda/cudadrv/driver.py:1085-1100]().
- `cuda.open_ipc_array(handle, ...)`: Reconstructs a `DeviceNDArray` in a target process from the IPC handle [numba/cuda/api.py:47-60]().

Sources: [numba/cuda/cudadrv/driver.py:1085-1100](), [numba/cuda/api.py:222-247](), [numba/cuda/tests/cudapy/test_ipc.py:88-115]().

---

# Page: CUDA Memory Management

# CUDA Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/numba-white-icon-rgb.svg](docs/_static/numba-white-icon-rgb.svg)
- [docs/source/cuda-reference/host.rst](docs/source/cuda-reference/host.rst)
- [docs/source/cuda/cuda_array_interface.rst](docs/source/cuda/cuda_array_interface.rst)
- [docs/source/cuda/device-functions.rst](docs/source/cuda/device-functions.rst)
- [docs/source/cuda/device-management.rst](docs/source/cuda/device-management.rst)
- [docs/source/cuda/external-memory.rst](docs/source/cuda/external-memory.rst)
- [docs/source/cuda/faq.rst](docs/source/cuda/faq.rst)
- [docs/source/cuda/index.rst](docs/source/cuda/index.rst)
- [docs/source/cuda/intrinsics.rst](docs/source/cuda/intrinsics.rst)
- [docs/source/cuda/kernels.rst](docs/source/cuda/kernels.rst)
- [docs/source/cuda/memory.rst](docs/source/cuda/memory.rst)
- [numba/cuda/api.py](numba/cuda/api.py)
- [numba/cuda/api_util.py](numba/cuda/api_util.py)
- [numba/cuda/cudadrv/devicearray.py](numba/cuda/cudadrv/devicearray.py)
- [numba/cuda/cudadrv/driver.py](numba/cuda/cudadrv/driver.py)
- [numba/cuda/tests/cudadrv/test_array_attr.py](numba/cuda/tests/cudadrv/test_array_attr.py)
- [numba/cuda/tests/cudadrv/test_cuda_array_slicing.py](numba/cuda/tests/cudadrv/test_cuda_array_slicing.py)
- [numba/cuda/tests/cudadrv/test_cuda_devicerecord.py](numba/cuda/tests/cudadrv/test_cuda_devicerecord.py)
- [numba/cuda/tests/cudadrv/test_cuda_ndarray.py](numba/cuda/tests/cudadrv/test_cuda_ndarray.py)
- [numba/cuda/tests/cudadrv/test_events.py](numba/cuda/tests/cudadrv/test_events.py)
- [numba/cuda/tests/cudapy/test_array.py](numba/cuda/tests/cudapy/test_array.py)
- [numba/cuda/tests/cudapy/test_cuda_array_interface.py](numba/cuda/tests/cudapy/test_cuda_array_interface.py)
- [numba/cuda/tests/cudapy/test_ipc.py](numba/cuda/tests/cudapy/test_ipc.py)
- [numba/cuda/tests/cudapy/test_record_dtype.py](numba/cuda/tests/cudapy/test_record_dtype.py)
- [numba/cuda/tests/cudapy/test_retrieve_autoconverted_arrays.py](numba/cuda/tests/cudapy/test_retrieve_autoconverted_arrays.py)

</details>



This page documents Numba's CUDA memory management system, including device memory allocation, host memory (pinned/mapped/managed), memory transfer operations, and inter-process memory sharing via IPC handles. For CUDA kernel programming concepts, see [5.4 CUDA Kernel Programming](). For the CUDA compilation system, see [5.1 CUDA Compilation System]().

## Overview

CUDA memory management in Numba provides multiple memory types optimized for different use cases: device memory on the GPU, pinned host memory for efficient transfers, mapped memory accessible from both host and device, and managed memory with automatic migration. The system includes an External Memory Management (EMM) plugin interface for custom allocators, deferred cleanup to avoid breaking asynchronous execution, and automatic retry on out-of-memory conditions.

**Sources**: [numba/cuda/cudadrv/driver.py:5-12](), [numba/cuda/cudadrv/devicearray.py:2-5]()

## Memory Types and Allocation

### Memory Type Hierarchy

```mermaid
graph TB
    subgraph "Memory Types"
        DeviceMem["Device Memory<br/>(GPU)"]
        HostPinned["Pinned Memory<br/>(Host, Page-locked)"]
        HostMapped["Mapped Memory<br/>(Host+Device)"]
        HostManaged["Managed Memory<br/>(Unified Memory)"]
    end
    
    subgraph "Python API Functions"
        device_array["cuda.device_array()<br/>api.py:137"]
        pinned_array["cuda.pinned_array()<br/>api.py:179"]
        mapped_array["cuda.mapped_array()<br/>api.py:195"]
        managed_array["cuda.managed_array()<br/>api.py:149"]
        to_device["cuda.to_device()<br/>api.py:97"]
    end
    
    subgraph "Core Memory Pointer Types"
        AutoFreePointer["AutoFreePointer<br/>driver.py:1073"]
        PinnedMemory["PinnedMemory<br/>driver.py:917"]
        MappedMemory["MappedMemory<br/>driver.py:913"]
        ManagedMemory["ManagedMemory<br/>driver.py:995"]
    end
    
    device_array --> DeviceMem
    pinned_array --> HostPinned
    mapped_array --> HostMapped
    managed_array --> HostManaged
    to_device --> DeviceMem
    
    DeviceMem --> AutoFreePointer
    HostPinned --> PinnedMemory
    HostMapped --> MappedMemory
    HostManaged --> ManagedMemory
```

**Sources**: [numba/cuda/api.py:97-195](), [numba/cuda/cudadrv/driver.py:913-1073]()

### Allocation API Functions

| Function | Memory Type | Use Case |
|----------|-------------|----------|
| `cuda.device_array()` | Device (GPU) | Standard GPU arrays for kernel computation [numba/cuda/api.py:137]() |
| `cuda.pinned_array()` | Host (pinned) | Host arrays with faster host↔device transfer [numba/cuda/api.py:179]() |
| `cuda.mapped_array()` | Host (mapped to device) | Arrays accessible from both CPU and GPU [numba/cuda/api.py:195]() |
| `cuda.managed_array()` | Managed (Unified Memory) | Automatic migration between host and device [numba/cuda/api.py:149]() |
| `cuda.to_device()` | Device (GPU) | Copy host array to device [numba/cuda/api.py:97]() |

**Sources**: [numba/cuda/api.py:97-195]()

## DeviceNDArray

`DeviceNDArray` is the primary interface for GPU arrays. It implements the CUDA array interface and provides NumPy-like operations.

### DeviceNDArray Architecture

```mermaid
graph TB
    subgraph "DeviceNDArray Class Hierarchy"
        DeviceArray["_devicearray.DeviceArray<br/>(Base class)"]
        DeviceNDArrayBase["DeviceNDArrayBase<br/>devicearray.py:62"]
        DeviceNDArray["DeviceNDArray<br/>devicearray.py:547"]
        DeviceRecord["DeviceRecord<br/>devicearray.py:400"]
    end
    
    subgraph "Key Attributes"
        shape["shape: tuple"]
        strides["strides: tuple"]
        dtype["dtype: np.dtype"]
        gpu_data["gpu_data: MemoryPointer"]
        stream["stream: int/Stream"]
        alloc_size["alloc_size: int"]
    end
    
    subgraph "Key Methods"
        copy_to_device["copy_to_device()<br/>devicearray.py:212"]
        copy_to_host["copy_to_host()<br/>devicearray.py:244"]
        get_ipc_handle["get_ipc_handle()<br/>devicearray.py:316"]
        reshape["reshape()<br/>devicearray.py:585"]
        __cuda_array_interface__["__cuda_array_interface__<br/>devicearray.py:120"]
    end
    
    DeviceArray --> DeviceNDArrayBase
    DeviceNDArrayBase --> DeviceNDArray
    DeviceNDArrayBase --> DeviceRecord
    
    DeviceNDArrayBase --> shape
    DeviceNDArrayBase --> strides
    DeviceNDArrayBase --> dtype
    DeviceNDArrayBase --> gpu_data
    DeviceNDArrayBase --> stream
    DeviceNDArrayBase --> alloc_size
    
    DeviceNDArray --> copy_to_device
    DeviceNDArray --> copy_to_host
    DeviceNDArray --> get_ipc_handle
    DeviceNDArray --> reshape
    DeviceNDArrayBase --> __cuda_array_interface__
```

**Sources**: [numba/cuda/cudadrv/devicearray.py:62-200](), [numba/cuda/cudadrv/devicearray.py:547-665]()

### Array Creation and Properties

`DeviceNDArray` objects are created with shape, strides, dtype, and an optional GPU memory pointer:

```python
# From devicearray.py:68-117
def __init__(self, shape, strides, dtype, stream=0, gpu_data=None):
    # If gpu_data is None, allocates memory via context.memalloc()
    # Otherwise uses provided memory pointer
```

Key properties:
- **shape**: Array dimensions as tuple [numba/cuda/cudadrv/devicearray.py:94]()
- **strides**: Byte strides for each dimension [numba/cuda/cudadrv/devicearray.py:95]()
- **dtype**: NumPy data type [numba/cuda/cudadrv/devicearray.py:96]()
- **gpu_data**: `MemoryPointer` object holding device memory [numba/cuda/cudadrv/devicearray.py:116]()
- **stream**: CUDA stream for asynchronous operations [numba/cuda/cudadrv/devicearray.py:117]()
- **alloc_size**: Total bytes allocated (may differ from `nbytes` for views) [numba/cuda/cudadrv/devicearray.py:101]()

**Sources**: [numba/cuda/cudadrv/devicearray.py:68-117]()

## Memory Manager Architecture

### EMM Plugin Interface

Numba provides an External Memory Management (EMM) plugin interface allowing custom memory allocators to replace the default implementation.

```mermaid
graph TB
    subgraph "EMM Plugin Interface"
        BaseCUDAMemoryManager["BaseCUDAMemoryManager<br/>driver.py:709"]
        HostOnlyCUDAMemoryManager["HostOnlyCUDAMemoryManager<br/>driver.py:825"]
        NumbaCUDAMemoryManager["NumbaCUDAMemoryManager<br/>driver.py:1045"]
        GetIpcHandleMixin["GetIpcHandleMixin<br/>driver.py:1020"]
    end
    
    subgraph "Required Methods"
        memalloc["memalloc(size)<br/>Allocate device memory"]
        memhostalloc["memhostalloc(size, ...)<br/>Allocate pinned host"]
        mempin["mempin(owner, ptr, size)<br/>Pin existing memory"]
        initialize["initialize()<br/>Setup allocator"]
        get_ipc_handle["get_ipc_handle(memory)<br/>Create IPC handle"]
        get_memory_info["get_memory_info()<br/>Query free/total"]
        reset["reset()<br/>Clear all allocations"]
        defer_cleanup["defer_cleanup()<br/>Context manager"]
    end
    
    subgraph "Internal State"
        allocations["allocations: UniqueDict<br/>Active allocations"]
        deallocations["deallocations: _PendingDeallocs<br/>Deferred frees"]
        context["context: Context<br/>CUDA context"]
    end
    
    BaseCUDAMemoryManager --> HostOnlyCUDAMemoryManager
    HostOnlyCUDAMemoryManager --> NumbaCUDAMemoryManager
    GetIpcHandleMixin --> NumbaCUDAMemoryManager
    
    BaseCUDAMemoryManager --> memalloc
    BaseCUDAMemoryManager --> memhostalloc
    BaseCUDAMemoryManager --> mempin
    BaseCUDAMemoryManager --> initialize
    BaseCUDAMemoryManager --> get_ipc_handle
    BaseCUDAMemoryManager --> get_memory_info
    BaseCUDAMemoryManager --> reset
    BaseCUDAMemoryManager --> defer_cleanup
    
    HostOnlyCUDAMemoryManager --> allocations
    HostOnlyCUDAMemoryManager --> deallocations
    BaseCUDAMemoryManager --> context
```

**Sources**: [numba/cuda/cudadrv/driver.py:709-1045](), [docs/source/cuda/external-memory.rst:91-139]()

### NumbaCUDAMemoryManager Implementation

The default `NumbaCUDAMemoryManager` implements device memory allocation and management:

| Method | Description |
|--------|-------------|
| `memalloc(size)` | Allocates device memory via `cuMemAlloc`, returns `AutoFreePointer` [numba/cuda/cudadrv/driver.py:1055]() |
| `memhostalloc(size, mapped, portable, wc)` | Allocates pinned host memory via `cuMemHostAlloc` [numba/cuda/cudadrv/driver.py:1062]() |
| `mempin(owner, pointer, size, mapped)` | Pins existing host memory via `cuMemHostRegister` [numba/cuda/cudadrv/driver.py:1066]() |
| `get_memory_info()` | Returns `MemoryInfo(free, total)` via `cuMemGetInfo` [numba/cuda/cudadrv/driver.py:1077]() |
| `get_ipc_handle(memory)` | Creates IPC handle via `cuIpcGetMemHandle` [numba/cuda/cudadrv/driver.py:1024]() |

**Sources**: [numba/cuda/cudadrv/driver.py:1024-1077]()

### Deferred Cleanup and Pending Deallocations

Memory deallocation is deferred to prevent corruption when CUDA context is invalid and to avoid breaking asynchronous execution. The `_PendingDeallocs` class helps prevent system crashes by managing resource deallocation outside of direct object destructors [numba/cuda/cudadrv/driver.py:5-12]().

```mermaid
graph LR
    subgraph "Memory Deallocation Flow"
        AllocMem["Allocate Memory<br/>memalloc()"]
        CreateFinalizer["Create Finalizer<br/>_alloc_finalizer"]
        UseMemory["Use Memory<br/>in kernel/copy"]
        RefCountZero["Reference Count = 0<br/>finalizer called"]
        AddToPending["Add to PendingDeallocs<br/>deallocations.add()"]
        DeferredFree["Deferred Free<br/>cuMemFree when safe"]
    end
    
    AllocMem --> CreateFinalizer
    CreateFinalizer --> UseMemory
    UseMemory --> RefCountZero
    RefCountZero --> AddToPending
    AddToPending --> DeferredFree
```

**Sources**: [numba/cuda/cudadrv/driver.py:5-12](), [numba/cuda/cudadrv/driver.py:846-869]()

## Memory Allocation and Deallocation

### Allocation with Retry

The `_attempt_allocation` method retries allocation once after clearing pending deallocations if an out-of-memory error occurs [numba/cuda/cudadrv/driver.py:848-869]().

**Sources**: [numba/cuda/cudadrv/driver.py:848-869]()

### Device Memory Allocation

```mermaid
sequenceDiagram
    participant User
    participant cuda_api as "cuda.device_array()"
    participant DeviceNDArray
    participant Context
    participant MemoryManager as "NumbaCUDAMemoryManager"
    participant Driver as "CUDA Driver"
    
    User->>cuda_api: device_array(shape, dtype)
    cuda_api->>DeviceNDArray: __init__(shape, strides, dtype)
    DeviceNDArray->>Context: memalloc(size)
    Context->>MemoryManager: memalloc(size)
    MemoryManager->>Driver: cuMemAlloc(size)
    Driver-->>MemoryManager: device_ptr
    MemoryManager-->>Context: AutoFreePointer
    Context-->>DeviceNDArray: gpu_data
    DeviceNDArray-->>User: DeviceNDArray instance
```

**Sources**: [numba/cuda/api.py:137-145](), [numba/cuda/cudadrv/devicearray.py:99-117](), [numba/cuda/cudadrv/driver.py:1055-1075]()

### Memory Pointer Types

The following memory pointer classes wrap CUDA memory allocations:

| Class | File Location | Purpose |
|-------|---------------|---------|
| `MemoryPointer` | driver.py (base) | Abstract base for all memory pointers |
| `AutoFreePointer` | driver.py:1073 | Device memory with automatic deallocation |
| `PinnedMemory` | driver.py:917 | Pinned (page-locked) host memory |
| `MappedMemory` | driver.py:913 | Host memory mapped to device address space |
| `ManagedMemory` | driver.py:995 | Unified Memory with automatic migration |

**Sources**: [numba/cuda/cudadrv/driver.py:913-1073]()

## Host Memory Management

### Pinned (Page-Locked) Memory

Pinned memory is allocated on the host but locked in physical RAM, enabling faster DMA transfers. Implementation uses `cuMemHostAlloc` with appropriate flags [numba/cuda/cudadrv/driver.py:871-917]().

**Sources**: [numba/cuda/api.py:179-191](), [numba/cuda/cudadrv/driver.py:871-917]()

### Mapped Memory

Mapped memory is pinned host memory that is also mapped into the device address space, allowing both CPU and GPU to access it [numba/cuda/api.py:195-217]().

**Sources**: [numba/cuda/api.py:195-217]()

### Managed (Unified) Memory

Managed memory uses CUDA Unified Memory, providing a single pointer accessible from both CPU and GPU with automatic migration [numba/cuda/api.py:149-176]().

**Sources**: [numba/cuda/api.py:149-176](), [numba/cuda/cudadrv/driver.py:961-997]()

## Memory Transfer Operations

### Copy Operations

`DeviceNDArray` provides methods for copying data between host and device.

```mermaid
graph TB
    subgraph "Copy Methods"
        copy_to_device["copy_to_device(ary, stream=0)<br/>devicearray.py:212"]
        copy_to_host["copy_to_host(ary=None, stream=0)<br/>devicearray.py:244"]
    end
    
    subgraph "Transfer Types"
        H2D["Host → Device<br/>driver.host_to_device()"]
        D2H["Device → Host<br/>driver.device_to_host()"]
        D2D["Device → Device<br/>driver.device_to_device()"]
    end
    
    subgraph "Validation"
        sentry_contiguous["sentry_contiguous()<br/>Check array contiguity"]
        check_compatibility["check_array_compatibility()<br/>Verify shapes/dtypes"]
        array_core["array_core()<br/>Handle broadcast arrays"]
    end
    
    copy_to_device --> H2D
    copy_to_device --> D2D
    copy_to_host --> D2H
    
    copy_to_device --> sentry_contiguous
    copy_to_device --> check_compatibility
    copy_to_device --> array_core
    
    copy_to_host --> check_compatibility
```

**Sources**: [numba/cuda/cudadrv/devicearray.py:212-288]()

### Handling Broadcast and Non-Contiguous Arrays

The `array_core()` function extracts the non-broadcast core of an array for transfer by creating a tuple of slices where dimensions with stride 0 are indexed at 0 [numba/cuda/cudadrv/devicearray.py:807-822]().

**Sources**: [numba/cuda/cudadrv/devicearray.py:807-822]()

## IPC Memory Sharing

IPC (Inter-Process Communication) handles allow sharing GPU memory between processes on the same machine. This feature is supported on Linux [numba/cuda/cudadrv/driver.py:50]().

### IPC Architecture

```mermaid
graph TB
    subgraph "Process A (Source)"
        DevArray_A["DeviceNDArray"]
        get_ipc["get_ipc_handle()"]
        IpcArrayHandle_A["IpcArrayHandle<br/>devicearray.py:732"]
        serialize["pickle.dumps()"]
    end
    
    subgraph "IPC Handle Components"
        handle["cu_ipc_mem_handle<br/>CUDA handle (64 bytes)"]
        size["size: int<br/>Memory size"]
        offset["offset: int<br/>Byte offset"]
        source_info["source_info: dict<br/>Device identity"]
    end
    
    subgraph "Process B (Consumer)"
        deserialize["pickle.loads()"]
        IpcArrayHandle_B["IpcArrayHandle"]
        open_ipc["open()<br/>or open_ipc_array()"]
        DevArray_B["DeviceNDArray<br/>(shared memory)"]
    end
    
    DevArray_A --> get_ipc
    get_ipc --> IpcArrayHandle_A
    IpcArrayHandle_A --> serialize
    
    IpcArrayHandle_A --> handle
    IpcArrayHandle_A --> size
    IpcArrayHandle_A --> offset
    IpcArrayHandle_A --> source_info
    
    serialize -.transfer.-> deserialize
    deserialize --> IpcArrayHandle_B
    IpcArrayHandle_B --> open_ipc
    open_ipc --> DevArray_B
```

**Sources**: [numba/cuda/cudadrv/devicearray.py:316-325](), [numba/cuda/cudadrv/devicearray.py:732-773](), [numba/cuda/cudadrv/driver.py:1024-1042]()

### IPC Handle Implementation

The IPC handle uses CUDA's `cuIpcGetMemHandle` and `cuIpcOpenMemHandle` APIs. It determines the base pointer of the allocation using `cuMemGetAddressRange` to calculate offsets correctly [numba/cuda/cudadrv/driver.py:1024-1042]().

**Sources**: [numba/cuda/cudadrv/driver.py:1024-1042](), [numba/cuda/tests/cudapy/test_ipc.py:88-115]()

## CUDA Array Interface

The CUDA Array Interface (CAI) is a standard protocol for sharing GPU array data between libraries without copying [docs/source/cuda/cuda_array_interface.rst:9-11]().

### Interface Structure

The `__cuda_array_interface__` property exposes array metadata including shape, typestr, data pointer, and stream [numba/cuda/cudadrv/devicearray.py:120-139]().

| Field | Type | Description |
|-------|------|-------------|
| `shape` | tuple | Array dimensions [docs/source/cuda/cuda_array_interface.rst:28]() |
| `typestr` | str | NumPy-style type string [docs/source/cuda/cuda_array_interface.rst:32]() |
| `data` | (int, bool) | (pointer address, read-only flag) [docs/source/cuda/cuda_array_interface.rst:37]() |
| `version` | int | Current version is 3 [docs/source/cuda/cuda_array_interface.rst:53]() |
| `stream` | int/None | Synchronization stream [docs/source/cuda/cuda_array_interface.rst:81]() |

**Sources**: [numba/cuda/cudadrv/devicearray.py:120-139](), [docs/source/cuda/cuda_array_interface.rst:20-101]()

### Consuming External Arrays

The `as_cuda_array()` function creates a `DeviceNDArray` view of an external object implementing CAI without copying data [numba/cuda/api.py:63-77]().

**Sources**: [numba/cuda/api.py:63-77](), [numba/cuda/api.py:23-60]()

## Memory Context and Lifecycle

### Memory Context Association

All memory allocations are associated with a CUDA context. The `NumbaCUDAMemoryManager` tracks active `allocations` and deferred `deallocations` per context [numba/cuda/cudadrv/driver.py:825-869]().

**Sources**: [numba/cuda/cudadrv/driver.py:825-869](), [numba/cuda/cudadrv/driver.py:1045-1092]()

### Deferred Cleanup Context Manager

The `defer_cleanup()` context manager temporarily disables memory deallocation to prevent resource cleanup from breaking asynchronous execution [numba/cuda/cudadrv/driver.py:1008-1017]().

**Sources**: [numba/cuda/cudadrv/driver.py:1008-1017]()

## Special Memory Operations

### Array Views and Slicing

`DeviceNDArray` supports NumPy-style slicing, creating views that share the underlying memory. Slicing logic is implemented in `__getitem__` [numba/cuda/cudadrv/devicearray.py:627-664]().

**Sources**: [numba/cuda/cudadrv/devicearray.py:627-664](), [numba/cuda/tests/cudadrv/test_cuda_array_slicing.py:89-130]()

### Reshape and Ravel

Arrays can be reshaped or flattened (`ravel`) if the operation doesn't require copying. `ravel` returns a new array object but shares the underlying buffer if the layout is contiguous [numba/cuda/cudadrv/devicearray.py:585-625]().

**Sources**: [numba/cuda/cudadrv/devicearray.py:585-625](), [numba/cuda/tests/cudadrv/test_array_attr.py:44-88]()

### Memory Queries

Users can query memory information such as free and total bytes on the device via the context [numba/cuda/cudadrv/driver.py:1077-1087]().

**Sources**: [numba/cuda/cudadrv/driver.py:1077-1087]()

---

# Page: CUDA Kernel Programming

# CUDA Kernel Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/cuda-reference/kernel.rst](docs/source/cuda-reference/kernel.rst)
- [docs/source/cuda/cooperative_groups.rst](docs/source/cuda/cooperative_groups.rst)
- [docs/source/cuda/cudapysupported.rst](docs/source/cuda/cudapysupported.rst)
- [docs/source/cuda/examples.rst](docs/source/cuda/examples.rst)
- [docs/source/cuda/laplace_final.svg](docs/source/cuda/laplace_final.svg)
- [docs/source/cuda/laplace_initial.svg](docs/source/cuda/laplace_initial.svg)
- [docs/source/cuda/random.rst](docs/source/cuda/random.rst)
- [docs/source/cuda/simulator.rst](docs/source/cuda/simulator.rst)
- [numba/cuda/args.py](numba/cuda/args.py)
- [numba/cuda/cudadecl.py](numba/cuda/cudadecl.py)
- [numba/cuda/cudaimpl.py](numba/cuda/cudaimpl.py)
- [numba/cuda/cudamath.py](numba/cuda/cudamath.py)
- [numba/cuda/device_init.py](numba/cuda/device_init.py)
- [numba/cuda/libdevice.py](numba/cuda/libdevice.py)
- [numba/cuda/mathimpl.py](numba/cuda/mathimpl.py)
- [numba/cuda/models.py](numba/cuda/models.py)
- [numba/cuda/random.py](numba/cuda/random.py)
- [numba/cuda/simulator/api.py](numba/cuda/simulator/api.py)
- [numba/cuda/simulator/cudadrv/devicearray.py](numba/cuda/simulator/cudadrv/devicearray.py)
- [numba/cuda/simulator/kernel.py](numba/cuda/simulator/kernel.py)
- [numba/cuda/simulator/kernelapi.py](numba/cuda/simulator/kernelapi.py)
- [numba/cuda/simulator/vector_types.py](numba/cuda/simulator/vector_types.py)
- [numba/cuda/stubs.py](numba/cuda/stubs.py)
- [numba/cuda/tests/cudadrv/test_is_fp16.py](numba/cuda/tests/cudadrv/test_is_fp16.py)
- [numba/cuda/tests/cudapy/extensions_usecases.py](numba/cuda/tests/cudapy/extensions_usecases.py)
- [numba/cuda/tests/cudapy/recursion_usecases.py](numba/cuda/tests/cudapy/recursion_usecases.py)
- [numba/cuda/tests/cudapy/test_array_args.py](numba/cuda/tests/cudapy/test_array_args.py)
- [numba/cuda/tests/cudapy/test_atomics.py](numba/cuda/tests/cudapy/test_atomics.py)
- [numba/cuda/tests/cudapy/test_blackscholes.py](numba/cuda/tests/cudapy/test_blackscholes.py)
- [numba/cuda/tests/cudapy/test_constmem.py](numba/cuda/tests/cudapy/test_constmem.py)
- [numba/cuda/tests/cudapy/test_exception.py](numba/cuda/tests/cudapy/test_exception.py)
- [numba/cuda/tests/cudapy/test_fastmath.py](numba/cuda/tests/cudapy/test_fastmath.py)
- [numba/cuda/tests/cudapy/test_forall.py](numba/cuda/tests/cudapy/test_forall.py)
- [numba/cuda/tests/cudapy/test_frexp_ldexp.py](numba/cuda/tests/cudapy/test_frexp_ldexp.py)
- [numba/cuda/tests/cudapy/test_gufunc.py](numba/cuda/tests/cudapy/test_gufunc.py)
- [numba/cuda/tests/cudapy/test_idiv.py](numba/cuda/tests/cudapy/test_idiv.py)
- [numba/cuda/tests/cudapy/test_intrinsics.py](numba/cuda/tests/cudapy/test_intrinsics.py)
- [numba/cuda/tests/cudapy/test_laplace.py](numba/cuda/tests/cudapy/test_laplace.py)
- [numba/cuda/tests/cudapy/test_localmem.py](numba/cuda/tests/cudapy/test_localmem.py)
- [numba/cuda/tests/cudapy/test_math.py](numba/cuda/tests/cudapy/test_math.py)
- [numba/cuda/tests/cudapy/test_matmul.py](numba/cuda/tests/cudapy/test_matmul.py)
- [numba/cuda/tests/cudapy/test_operator.py](numba/cuda/tests/cudapy/test_operator.py)
- [numba/cuda/tests/cudapy/test_powi.py](numba/cuda/tests/cudapy/test_powi.py)
- [numba/cuda/tests/cudapy/test_py2_div_issue.py](numba/cuda/tests/cudapy/test_py2_div_issue.py)
- [numba/cuda/tests/cudapy/test_random.py](numba/cuda/tests/cudapy/test_random.py)
- [numba/cuda/tests/cudapy/test_recursion.py](numba/cuda/tests/cudapy/test_recursion.py)
- [numba/cuda/tests/cudapy/test_slicing.py](numba/cuda/tests/cudapy/test_slicing.py)
- [numba/cuda/tests/cudapy/test_sm.py](numba/cuda/tests/cudapy/test_sm.py)
- [numba/cuda/tests/cudapy/test_sm_creation.py](numba/cuda/tests/cudapy/test_sm_creation.py)
- [numba/cuda/tests/cudapy/test_sync.py](numba/cuda/tests/cudapy/test_sync.py)
- [numba/cuda/tests/cudapy/test_ufuncs.py](numba/cuda/tests/cudapy/test_ufuncs.py)
- [numba/cuda/tests/cudapy/test_vector_type.py](numba/cuda/tests/cudapy/test_vector_type.py)
- [numba/cuda/tests/cudapy/test_vectorize.py](numba/cuda/tests/cudapy/test_vectorize.py)
- [numba/cuda/tests/cudapy/test_vectorize_device.py](numba/cuda/tests/cudapy/test_vectorize_device.py)
- [numba/cuda/tests/cudapy/test_vectorize_scalar_arg.py](numba/cuda/tests/cudapy/test_vectorize_scalar_arg.py)
- [numba/cuda/tests/cudapy/test_warp_ops.py](numba/cuda/tests/cudapy/test_warp_ops.py)
- [numba/cuda/tests/cudasim/test_cudasim_issues.py](numba/cuda/tests/cudasim/test_cudasim_issues.py)
- [numba/cuda/tests/doc_examples/__init__.py](numba/cuda/tests/doc_examples/__init__.py)
- [numba/cuda/tests/doc_examples/test_cg.py](numba/cuda/tests/doc_examples/test_cg.py)
- [numba/cuda/tests/doc_examples/test_cpu_gpu_compat.py](numba/cuda/tests/doc_examples/test_cpu_gpu_compat.py)
- [numba/cuda/tests/doc_examples/test_laplace.py](numba/cuda/tests/doc_examples/test_laplace.py)
- [numba/cuda/tests/doc_examples/test_montecarlo.py](numba/cuda/tests/doc_examples/test_montecarlo.py)
- [numba/cuda/tests/doc_examples/test_random.py](numba/cuda/tests/doc_examples/test_random.py)
- [numba/cuda/tests/doc_examples/test_reduction.py](numba/cuda/tests/doc_examples/test_reduction.py)
- [numba/cuda/tests/doc_examples/test_sessionize.py](numba/cuda/tests/doc_examples/test_sessionize.py)
- [numba/cuda/tests/doc_examples/test_ufunc.py](numba/cuda/tests/doc_examples/test_ufunc.py)
- [numba/cuda/tests/doc_examples/test_vecadd.py](numba/cuda/tests/doc_examples/test_vecadd.py)
- [numba/cuda/types.py](numba/cuda/types.py)
- [numba/cuda/ufuncs.py](numba/cuda/ufuncs.py)
- [numba/cuda/vector_types.py](numba/cuda/vector_types.py)

</details>



## Purpose and Scope

This page documents how to write and launch CUDA kernels using Numba's `@cuda.jit` decorator. It covers kernel decoration options, launch configuration syntax, argument marshalling, intrinsics, and debugging tools. For details on the underlying compilation pipeline, see [CUDA Compilation System](#5.1). For memory management of device arrays, see [CUDA Memory Management](#5.3).

---

## Kernel Decoration

CUDA kernels and device functions are created using the `@cuda.jit` decorator. The decorator compiles Python functions to PTX code that can execute on CUDA GPUs.

### Basic Usage

```python
from numba import cuda

@cuda.jit
def kernel(result, a, b):
    i = cuda.grid(1)
    if i < result.size:
        result[i] = a[i] + b[i]
```

### Kernel vs Device Functions

Kernels are entry points launched from host code and must have `void` return type [docs/source/cuda/examples.rst:30-33](). Device functions are called from other device code and can return values. Device functions are compiled with the `device=True` parameter [docs/source/cuda-reference/kernel.rst:72-73]().

```python
@cuda.jit(device=True)
def device_add(a, b):
    return a + b

@cuda.jit
def kernel(result, a, b):
    i = cuda.grid(1)
    result[i] = device_add(a[i], b[i])
```

**Sources:** [docs/source/cuda/examples.rst:25-41](), [docs/source/cuda-reference/kernel.rst:9-12](), [numba/cuda/simulator/kernel.py:84-87]()

---

## Launch Configuration

CUDA kernels require a launch configuration specifying grid dimensions, block dimensions, and optionally stream and shared memory.

### Launch Configuration Syntax

```mermaid
graph LR
    KERNEL["kernel function"] --> CONFIG["kernel[griddim, blockdim]"]
    CONFIG --> LAUNCH["kernel[griddim, blockdim](args)"]
    KERNEL --> FULL["kernel[griddim, blockdim,<br/>stream, sharedmem]"]
    FULL --> LAUNCH2["kernel[...](args)"]
    
    CONFIG --> LCOBJ["_LaunchConfiguration<br/>object"]
    FULL --> LCOBJ
    LCOBJ --> CALL["__call__(*args)"]
    CALL --> DISPATCH["CUDADispatcher.call()"]
```
*Diagram: Kernel launch configuration flow*

The subscript syntax `kernel[griddim, blockdim]` configures the dispatcher [docs/source/cuda-reference/kernel.rst:18-24](). The `griddim` and `blockdim` specify the size of the grid and thread blocks, which may be integers or tuples of length up to 3 [docs/source/cuda-reference/kernel.rst:27-31]().

```python
# func is some function decorated with @cuda.jit
func[griddim, blockdim, stream, sharedmem](x, y, z)
```

Note that the order of `stream` and `sharedmem` is reversed in Numba compared to CUDA C/C++ (`<<<grid, block, shared, stream>>>`) [docs/source/cuda-reference/kernel.rst:55-56]().

### ForAll Helper

The `forall()` method provides automatic grid sizing for 1D problems by calculating a grid size sufficient for the number of tasks [docs/source/cuda/examples.rst:57-60]():

```python
# Automatically compute grid size for ntasks
kernel.forall(ntasks, tpb=256)(args)
```

**Sources:** [docs/source/cuda-reference/kernel.rst:18-56](), [docs/source/cuda/examples.rst:57-68](), [numba/cuda/simulator/kernel.py:147-151]()

---

## Kernel Arguments

Kernel arguments are marshalled from Python types to CUDA-compatible representations. Numba examines the types of arguments passed at runtime to generate specialized kernels [docs/source/cuda/examples.rst:25-28]().

### Argument Preparation Flow

```mermaid
graph TB
    ARGS["Python arguments"] --> EXT["Dispatcher.prepare_args()"]
    EXT --> TYPE{"Argument type?"}
    
    TYPE -->|Array| WRAP["wrap_arg().to_device()"]
    TYPE -->|Scalar| CTYPES["ctypes conversion"]
    
    WRAP --> DEVARY["DeviceNDArray"]
    DEVARY --> DESC["Array descriptor<br/>(shape, strides, data)"]
    
    DESC --> KERNELARGS["kernelargs list"]
    CTYPES --> KERNELARGS
    
    KERNELARGS --> LAUNCH["driver.launch_kernel()"]
```
*Diagram: Kernel argument preparation and marshalling*

### Supported Argument Types
Numba supports passing various types to kernels:
* **NumPy Arrays:** Automatically converted to device descriptors [numba/cuda/simulator/kernel.py:110-111]().
* **Scalars:** `int`, `float`, `complex`, `bool` [docs/source/cuda/cudapysupported.rst:126-134]().
* **Built-in types:** `tuple`, `Enum`, `None` [docs/source/cuda/cudapysupported.rst:133-135]().

**Sources:** [docs/source/cuda/examples.rst:25-28](), [docs/source/cuda/cudapysupported.rst:121-136](), [numba/cuda/simulator/kernel.py:99-122]()

---

## Intrinsics and Special Attributes

Numba provides access to CUDA special registers and hardware-accelerated functions through the `cuda` module.

### Thread Indexing and Grid Info

| Attribute | Description | Components | Implementation |
|-----------|-------------|------------|----------------|
| `cuda.threadIdx` | Thread index within a block | `x`, `y`, `z` | `tid.x/y/z` [numba/cuda/cudaimpl.py:32-34]() |
| `cuda.blockIdx` | Block index within the grid | `x`, `y`, `z` | `ctaid.x/y/z` [numba/cuda/cudaimpl.py:42-44]() |
| `cuda.blockDim` | Dimensions of a block | `x`, `y`, `z` | `ntid.x/y/z` [numba/cuda/cudaimpl.py:37-39]() |
| `cuda.gridDim` | Dimensions of the grid | `x`, `y`, `z` | `nctaid.x/y/z` [numba/cuda/cudaimpl.py:47-49]() |
| `cuda.laneid` | Thread index within a warp | Scalar | `laneid` [numba/cuda/cudaimpl.py:52-54]() |
| `cuda.warpsize` | Size of a warp (usually 32) | Scalar | [numba/cuda/stubs.py:93-98]() |

### High-level Intrinsics
* `cuda.grid(ndim)`: Returns the absolute position of the current thread in the entire grid [docs/source/cuda-reference/kernel.rst:112-126]().
* `cuda.gridsize(ndim)`: Returns the absolute size in threads of the entire grid [docs/source/cuda-reference/kernel.rst:127-139]().

**Sources:** [numba/cuda/cudaimpl.py:32-54](), [docs/source/cuda-reference/kernel.rst:75-139](), [numba/cuda/stubs.py:41-108]()

---

## Memory Management (Inside Kernel)

Numba allows kernels to allocate memory in different GPU address spaces.

| Function | Space | Visibility | Implementation |
|----------|-------|------------|----------------|
| `cuda.shared.array(shape, dtype)` | Shared | Block-wide | `ADDRSPACE_SHARED` [numba/cuda/cudaimpl.py:94-112]() |
| `cuda.local.array(shape, dtype)` | Local | Thread-private | `ADDRSPACE_LOCAL` [numba/cuda/cudaimpl.py:115-133]() |
| `cuda.const.array_like(ary)` | Constant | Grid-wide | `make_constant_array` [numba/cuda/cudaimpl.py:74-78]() |

**Sources:** [numba/cuda/cudaimpl.py:94-133](), [docs/source/cuda-reference/kernel.rst:143-169](), [numba/cuda/cudadecl.py:26-68]()

---

## Synchronization and Atomics

### Barriers
* `cuda.syncthreads()`: Synchronizes all threads in a block [numba/cuda/simulator/kernelapi.py:48]().
* `cuda.syncwarp(mask)`: Synchronizes threads within a warp using `llvm.nvvm.bar.warp.sync` [numba/cuda/cudaimpl.py:169-183]().
* `cuda.threadfence()`: Memory fence at device level (`llvm.nvvm.membar.gl`) [numba/cuda/cudaimpl.py:158-166]().
* `cuda.threadfence_block()`: Memory fence at block level (`llvm.nvvm.membar.cta`) [numba/cuda/cudaimpl.py:136-144]().

### Atomic Operations
Atomic operations ensure safe updates to memory from multiple threads. Supported operations include `add`, `sub`, `and_`, `or_`, `xor`, `inc`, `dec`, `exch`, `max`, `min`, `nanmax`, `nanmin`, and `compare_and_swap` [numba/cuda/simulator/kernelapi.py:138-231]().

```python
# Atomic add example
cuda.atomic.add(array, index, value)
```

**Sources:** [numba/cuda/cudadecl.py:71-91](), [numba/cuda/cudaimpl.py:136-183](), [numba/cuda/simulator/kernelapi.py:138-231](), [docs/source/cuda-reference/kernel.rst:173-202]()

---

## Math and FP16 Support

Numba supports the standard `math` and `cmath` modules within kernels, mapping them to optimized CUDA device functions [docs/source/cuda/cudapysupported.rst:162-232]().

### Half-Precision (FP16)
Numba provides intrinsics for `float16` arithmetic (available on supported hardware, CC 5.3+):
* Arithmetic: `hadd`, `hsub`, `hmul`, `hdiv`, `hfma`, `hneg`, `habs` [numba/cuda/simulator/kernelapi.py:233-252]().
* Comparison: `heq`, `hne`, `hge`, `hgt`, `hle`, `hlt` [numba/cuda/tests/cudapy/test_intrinsics.py:135-161]().
* Math: `hsin`, `hcos`, `hlog`, `hsqrt`, `hceil`, `hfloor` [numba/cuda/tests/cudapy/test_intrinsics.py:202-283]().

**Sources:** [numba/cuda/cudadecl.py:183-225](), [numba/cuda/simulator/kernelapi.py:233-265](), [numba/cuda/tests/cudapy/test_intrinsics.py:75-265]()

---

## Debugging and Inspection

### Simulator Mode
Numba includes a CUDA Simulator that executes kernels on the CPU. This allows the use of standard Python debuggers and provides better error reporting [numba/cuda/simulator/kernel.py:60-160](). The simulator is implemented in `numba/cuda/simulator/`.

### Inspection Methods
`CUDADispatcher` objects provide methods to inspect the generated code [docs/source/cuda-reference/kernel.rst:61-65]():
* `inspect_llvm()`: Returns the LLVM IR.
* `inspect_asm()`: Returns the PTX assembly.
* `inspect_sass()`: Returns the SASS (machine code) disassembly.
* `inspect_types()`: Shows the type-annotated Numba IR.

### Debug Flags
Passing `debug=True` to `@cuda.jit` enables the Python error model (e.g., checking for division by zero) and supports `assert` and `raise` statements within kernels [docs/source/cuda/cudapysupported.rst:36-58]().

**Sources:** [numba/cuda/simulator/kernel.py:60-160](), [docs/source/cuda-reference/kernel.rst:58-65](), [docs/source/cuda/cudapysupported.rst:36-58]()

---

# Page: Python Language Support

# Python Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/pysupported.rst](docs/source/reference/pysupported.rst)
- [numba/core/typing/builtins.py](numba/core/typing/builtins.py)
- [numba/core/untyped_passes.py](numba/core/untyped_passes.py)
- [numba/cpython/builtins.py](numba/cpython/builtins.py)
- [numba/cpython/hashing.py](numba/cpython/hashing.py)
- [numba/cpython/heapq.py](numba/cpython/heapq.py)
- [numba/cpython/unicode.py](numba/cpython/unicode.py)
- [numba/cpython/unicode_support.py](numba/cpython/unicode_support.py)
- [numba/np/types/datetime_registry.py](numba/np/types/datetime_registry.py)
- [numba/tests/test_builtins.py](numba/tests/test_builtins.py)
- [numba/tests/test_hashing.py](numba/tests/test_hashing.py)
- [numba/tests/test_heapq.py](numba/tests/test_heapq.py)
- [numba/tests/test_unicode.py](numba/tests/test_unicode.py)

</details>



This page documents Python language features supported in Numba's nopython mode and their implementation. Numba compiles a strict subset of Python focused on numerical computing. Understanding what is and isn't supported is critical for writing JIT-compilable code.

For more specific details, see:
- [Supported Python Features](#6.1) - Language constructs and their limitations
- [Typed Containers](#6.2) - `numba.typed.List`, `numba.typed.Dict`, and `numba.typed.Set` implementations
- [Unicode and String Operations](#6.3) - String handling and method support
- [Built-in Function Support](#6.4) - Python built-ins and standard library modules

## Support Categories

Python features in Numba fall into three categories based on typing and lowering infrastructure:

Title: Numba Feature Support Pipeline
```mermaid
graph TB
    subgraph "Frontend Processing"
        A["Python Bytecode"]
        B["bytecode.py"]
        C["interpreter.py"]
    end
    
    subgraph "Type Inference Layer"
        D["typeinfer.py"]
        E["typing/ modules"]
        F["types.py"]
    end
    
    subgraph "Feature Categories"
        G["Language Constructs<br/>if/while/for/try/except"]
        H["Built-in Types<br/>int/float/str/tuple"]
        I["Typed Containers<br/>numba.typed.List/Dict"]
        J["Standard Library<br/>math/cmath/operator"]
    end
    
    subgraph "Lowering Layer"
        K["lowering.py"]
        L["Implementation modules<br/>cpython/unicode.py<br/>cpython/heapq.py<br/>cpython/builtins.py"]
    end
    
    A --> B --> C
    C --> D --> E --> F
    F --> G
    F --> H
    F --> I
    F --> J
    G --> K
    H --> K
    I --> K
    J --> K
    K --> L
```

**Type Inference Layer**: `numba/core/typeinfer.py` and modules in `numba/core/typing/` define typing rules for each supported feature. For example, binary operations are typed in `numba/core/typing/builtins.py` [numba/core/typing/builtins.py:168-173]().

**Lowering Layer**: `numba/core/lowering.py` and feature-specific modules like `numba/cpython/unicode.py` [numba/cpython/unicode.py:79-100]() and `numba/cpython/builtins.py` [numba/cpython/builtins.py:37-70]() generate LLVM IR.

Sources: [docs/source/reference/pysupported.rst:3-16](), [numba/core/untyped_passes.py:52-88](), [numba/cpython/builtins.py:1-27]()

## Language Construct Support Matrix

Numba's support for language constructs is determined during bytecode interpretation in `numba/core/interpreter.py`. The interpreter builds IR while checking for unsupported features.

| Construct | Support Level | Implementation | Limitations |
|-----------|---------------|----------------|-------------|
| `if`/`elif`/`else` | Full | Standard IR branching | None |
| `while` loops | Full | IR loop blocks | None |
| `for` loops | Full | `getiter`/`iternext` IR ops | Iterator must be typed [numba/core/typing/builtins.py:91-110]() |
| `break`/`continue` | Full | IR jump instructions | None |
| `assert` | Full | Conditional raise | None |
| `try`/`except` | Partial | Exception handling IR | No exception object access [docs/source/reference/pysupported.rst:180-182]() |
| `with` | Partial | Only `numba.objmode()` | Context managers not supported in nopython mode |
| List comprehensions | Partial | Rewritten as loops | Only for homogeneous lists |
| `yield` | Full | Generator lowering | No `send()`/`throw()`/`close()` [docs/source/reference/pysupported.rst:134-136]() |
| `async`/`await` | None | - | Not supported [docs/source/reference/pysupported.rst:50-50]() |
| `class` definitions | None | Use `@jitclass` | Regular classes unsupported [docs/source/reference/pysupported.rst:51-51]() |
| `del` statements | None | - | Not supported [docs/source/reference/pysupported.rst:54-54]() |

Title: Bytecode to IR Translation Flow
```mermaid
graph LR
    subgraph "Bytecode Analysis"
        A["interpreter.Interpreter"]
        B["_ControlFlowAnalysis"]
    end
    
    subgraph "IR Construction"
        C["Build IR blocks<br/>if/while/for/try"]
        D["PostProcessor.run()"]
        E["reconstruct_ssa"]
    end
    
    subgraph "Validation"
        F["Check unsupported<br/>async/class/del"]
        G["UnsupportedError"]
    end
    
    A --> B --> C
    C --> D --> E
    B --> F --> G
```

**Bytecode Processing**: `numba/core/untyped_passes.py` defines the `TranslateByteCode` pass [numba/core/untyped_passes.py:72-88]() which utilizes the `interpreter.Interpreter` [numba/core/untyped_passes.py:85-87]() to build the IR.

**Exception Handling**: Numba supports `try..except..else..finally` [docs/source/reference/pysupported.rst:193-219](), but exception objects are not materialized inside compiled functions [docs/source/reference/pysupported.rst:186-188]().

Sources: [docs/source/reference/pysupported.rst:17-55](), [docs/source/reference/pysupported.rst:132-219](), [numba/core/untyped_passes.py:72-88]()

## Built-in Type System

Numba's type system is defined in `numba/core/types/` with typing and lowering implementations in `numba/cpython/`.

| Type | Numba Type Class | Typing Module | Lowering Module | Notes |
|------|------------------|---------------|-----------------|-------|
| `int` | `types.Integer` | `typing/builtins.py` | `cpython/numbers.py` | Multiple widths (int8-int64) |
| `bool` | `types.Boolean` | `typing/builtins.py` | `cpython/builtins.py` | Implementation in [numba/cpython/builtins.py:88-104]() |
| `float` | `types.Float` | `typing/builtins.py` | `cpython/numbers.py` | IEEE float32/float64 |
| `str` | `types.UnicodeType` | `typing/unicode.py` | `cpython/unicode.py` | Data model in [numba/cpython/unicode.py:79-92]() |
| `tuple` | `types.BaseTuple` | `typing/builtins.py` | `cpython/tupleobj.py` | Typing in [numba/core/typing/builtins.py:50-68]() |

**String Implementation**: Strings are handled as `UnicodeType` [numba/cpython/unicode.py:79-80](). The data model includes the raw data pointer, length, kind (byte width), and a reference to the parent Python object for memory management [numba/cpython/unicode.py:80-92](). Hashing for strings is implemented to match CPython's behavior including hashseed randomization [numba/cpython/hashing.py:87-92]().

Sources: [docs/source/reference/pysupported.rst:220-253](), [numba/cpython/unicode.py:79-100](), [numba/core/typing/builtins.py:40-87](), [numba/cpython/hashing.py:24-41]()

## Built-in Functions and Standard Library

Numba implements built-in functions and standard library modules via overloads and intrinsics.

### Supported Built-in Functions

| Function | Implementation Site | Notes |
|----------|---------------------|-------|
| `abs()` | `typing/builtins.py` | Signature in [numba/core/typing/builtins.py:40-47]() |
| `len()` | `typing/builtins.py` | Supported for sequences and containers |
| `min()`/`max()` | `datetime_registry.py` | Overloaded for datetimes in [numba/np/types/datetime_registry.py:31-75]() |
| `range()` | `typing/builtins.py` | Signature in [numba/core/typing/builtins.py:70-87]() |
| `print()` | `typing/builtins.py` | Signature in [numba/core/typing/builtins.py:21-29]() |
| `hash()` | `cpython/hashing.py` | Overload in [numba/cpython/hashing.py:64-76]() |
| `isinstance()` | `typing/builtins.py` | Supported for many Numba and Python types [numba/tests/test_builtins.py:231-279]() |

### Heapq Module Implementation

The `heapq` module is implemented in `numba/cpython/heapq.py` using Numba's `@overload` system to provide high-performance versions of standard algorithms.

Title: Heapq Implementation Map
```mermaid
graph TD
    subgraph "Public API Overloads"
        H1["hq.heapify"]
        H2["hq.heappop"]
        H3["hq.heappush"]
        H4["hq.nsmallest"]
    end
    
    subgraph "Internal JIT Helpers"
        J1["_siftup"]
        J2["_siftdown"]
        J3["_heapify_max"]
    end
    
    subgraph "Validation"
        V1["assert_heap_type"]
        V2["check_input_types"]
    end

    H1 --> V1
    H1 --> J1
    H2 --> J1
    H3 --> J2
    H4 --> V2
    H4 --> J3
```

**Heap Algorithms**: Algorithms like `_siftdown` and `_siftup` are registered as `@register_jitable` to be reused across different heap operations.

**Type Safety**: Numba enforces that heaps must be lists [numba/tests/test_heapq.py:134-138]() and does not support complex numbers in heaps because they lack a natural ordering [numba/tests/test_heapq.py:140-145]().

Sources: [numba/tests/test_heapq.py:10-36](), [numba/core/typing/builtins.py:21-87](), [numba/cpython/hashing.py:64-76]()

## Limitations and Differences from Python

When using Numba, key differences from standard Python behavior include:

1. **Static Typing**: Numba requires consistent types for variables and container elements.
2. **Exception Objects**: While `try..except` works, the exception object itself is not materialized [docs/source/reference/pysupported.rst:186-188]().
3. **Global State**: Some built-ins like `globals()` or `locals()` have restricted or no support in compiled code [numba/tests/test_builtins.py:99-119]().
4. **Generator Methods**: `generator.send()`, `throw()`, and `close()` are unsupported [docs/source/reference/pysupported.rst:134-136]().
5. **Signals**: Numba currently masks signals like `KeyboardInterrupt` during execution of compiled code [docs/source/reference/pysupported.rst:181-184]().

Sources: [docs/source/reference/pysupported.rst:7-14](), [docs/source/reference/pysupported.rst:128-136](), [numba/tests/test_builtins.py:99-119]()

---

# Page: Supported Python Features

# Supported Python Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/pysupported.rst](docs/source/reference/pysupported.rst)
- [numba/core/typing/typeof.py](numba/core/typing/typeof.py)
- [numba/cpython/hashing.py](numba/cpython/hashing.py)
- [numba/cpython/heapq.py](numba/cpython/heapq.py)
- [numba/cpython/unicode.py](numba/cpython/unicode.py)
- [numba/cpython/unicode_support.py](numba/cpython/unicode_support.py)
- [numba/cpython/unsafe/numbers.py](numba/cpython/unsafe/numbers.py)
- [numba/cpython/unsafe/tuple.py](numba/cpython/unsafe/tuple.py)
- [numba/cuda/tests/cudapy/test_device_func.py](numba/cuda/tests/cudapy/test_device_func.py)
- [numba/tests/cffi_usecases.py](numba/tests/cffi_usecases.py)
- [numba/tests/ctypes_usecases.py](numba/tests/ctypes_usecases.py)
- [numba/tests/recursion_usecases.py](numba/tests/recursion_usecases.py)
- [numba/tests/test_cffi.py](numba/tests/test_cffi.py)
- [numba/tests/test_closure.py](numba/tests/test_closure.py)
- [numba/tests/test_comprehension.py](numba/tests/test_comprehension.py)
- [numba/tests/test_ctypes.py](numba/tests/test_ctypes.py)
- [numba/tests/test_generators.py](numba/tests/test_generators.py)
- [numba/tests/test_gil.py](numba/tests/test_gil.py)
- [numba/tests/test_hashing.py](numba/tests/test_hashing.py)
- [numba/tests/test_heapq.py](numba/tests/test_heapq.py)
- [numba/tests/test_looplifting.py](numba/tests/test_looplifting.py)
- [numba/tests/test_recursion.py](numba/tests/test_recursion.py)
- [numba/tests/test_typeof.py](numba/tests/test_typeof.py)
- [numba/tests/test_typingerror.py](numba/tests/test_typingerror.py)
- [numba/tests/test_unicode.py](numba/tests/test_unicode.py)
- [numba/tests/test_unsafe_intrinsics.py](numba/tests/test_unsafe_intrinsics.py)

</details>



This document outlines the Python language features that Numba supports in its compilation modes, with particular focus on what works in `nopython` mode (the primary optimization mode). Understanding which Python features are compatible with Numba is essential for writing efficient code that can be properly optimized.

## Overview of Numba Compilation Modes

```mermaid
flowchart TD
    A["Python Code"] --> B["Numba Compilation"]
    B --> C["Object Mode"]
    B --> D["Nopython Mode"]
    
    C --> E["Supports most Python features"]
    C --> F["Limited optimization"]
    
    D --> G["Restricted Python feature set"]
    D --> H["Maximum performance"]
    D --> I["JIT compilation to native code"]
```

Sources: [docs/source/reference/pysupported.rst:7-14](), [numba/tests/test_unicode.py:5-14]()

The document primarily focuses on features supported in **nopython mode**, which is Numba's high-performance compilation mode where code is translated directly to optimized machine code without any Python API calls. Object mode features are only mentioned briefly.

> **Note:** Numba's behavior can differ from standard Python semantics in some situations. See the section on semantic differences for details.

## Language Constructs

```mermaid
flowchart LR
    subgraph "Fully Supported"
        A["Conditional branching<br>if .. elif .. else"]
        B["Loops<br>while, for..in"]
        C["Loop control<br>break, continue"]
        D["Basic generators<br>yield"]
        E["Assertions<br>assert"]
    end
    
    subgraph "Partially Supported"
        F["Exceptions<br>try..except"]
        G["Context managers<br>with"]
        H["List comprehension"]
    end
    
    subgraph "Unsupported"
        I["Async features<br>async with/for/def"]
        J["Class definition<br>class"]
        K["Set/Dict comprehensions"]
        L["Generator delegation<br>yield from"]
        M["Deletion<br>del statements"]
    end
```

Sources: [docs/source/reference/pysupported.rst:19-55]()

### Supported Constructs

Numba fully supports these core Python language constructs:

- **Conditional branching**: `if ... elif ... else` [docs/source/reference/pysupported.rst:32-32]()
- **Loops**: `while`, `for ... in` [docs/source/reference/pysupported.rst:33-33]()
- **Loop control**: `break`, `continue` [docs/source/reference/pysupported.rst:33-33]()
- **Basic generators**: `yield` [docs/source/reference/pysupported.rst:34-34]()
- **Assertions**: `assert` [docs/source/reference/pysupported.rst:35-35]()

### Partially Supported Constructs

These constructs have limited support with specific caveats:

- **Exceptions**: `try ... except`, `raise`, `else` and `finally` are partially supported [docs/source/reference/pysupported.rst:39-40]().
- **Context managers**: Only supports `with numba.objmode()` [docs/source/reference/pysupported.rst:42-43]().
- **List comprehension**: Supported, but with performance and typing limitations [docs/source/reference/pysupported.rst:45-46](). Numba implements list comprehensions by transforming them into equivalent loop constructs during IR generation [numba/tests/test_comprehension.py:22-27]().

### Unsupported Constructs

These Python constructs cannot be used in nopython mode:

- **Async features**: `async with`, `async for`, `async def` [docs/source/reference/pysupported.rst:50-50]()
- **Class definition**: `class` (except via `@jitclass`) [docs/source/reference/pysupported.rst:51-51]()
- **Set, dict and generator comprehensions** [docs/source/reference/pysupported.rst:52-52]()
- **Generator delegation**: `yield from` [docs/source/reference/pysupported.rst:53-53]()
- **Deletion**: `del` statements [docs/source/reference/pysupported.rst:54-54]()

## Functions

### Function Calls and Arguments

Numba supports:
- Positional and named arguments [docs/source/reference/pysupported.rst:62-63]()
- Default values [docs/source/reference/pysupported.rst:63-63]()
- `*args` (only for tuple arguments, not lists) [docs/source/reference/pysupported.rst:63-65]()
- Function calls to inner functions (if they can be inlined) [docs/source/reference/pysupported.rst:67-68]()

Numba does not support:
- Explicit `**kwargs` [docs/source/reference/pysupported.rst:64-65]()
- Returning function objects [docs/source/reference/pysupported.rst:73-74]()

Sources: [docs/source/reference/pysupported.rst:56-99]()

### Inner Functions and Closures

Inner functions are supported as long as they:
- Are non-recursive [docs/source/reference/pysupported.rst:105-106]()
- Are only called locally [docs/source/reference/pysupported.rst:106-106]()
- Are not passed as arguments or returned as results [docs/source/reference/pysupported.rst:106-107]()

Closure variables (variables defined in outer scopes) are supported within inner functions [docs/source/reference/pysupported.rst:107-108](). Numba captures closure variables at the time of JIT compilation [numba/tests/test_closure.py:23-26]().

Sources: [docs/source/reference/pysupported.rst:102-108](), [numba/tests/test_closure.py:104-126]()

### Recursive Functions

Recursive calls are supported. The only restriction is that the recursive callee must have a control-flow path that returns without recursing [docs/source/reference/pysupported.rst:110-114](). Numba can type-infer recursive functions without explicit signature specifications [docs/source/reference/pysupported.rst:114-116]().

Sources: [docs/source/reference/pysupported.rst:110-117](), [numba/tests/test_recursion.py:12-25]()

## Generators

```mermaid
flowchart LR
    subgraph "Generator Support"
        A["Basic yield statements"] --> B["Can be compiled in nopython mode"]
        A --> C["Can be used from Python code"]
        A --> D["Can be used from Numba code"]
    end
    
    subgraph "Not Supported"
        E["Generator methods"] --> F["send()"]
        E --> G["throw()"]
        E --> H["close()"]
    end
```

Sources: [docs/source/reference/pysupported.rst:121-131]()

Numba supports basic generator functions with the `yield` statement in both object mode and nopython mode [docs/source/reference/pysupported.rst:123-125](). Generated values can be consumed from both regular Python code and Numba-compiled code [docs/source/reference/pysupported.rst:125-126]().

**Limitations:** Coroutine features of generators (`send()`, `throw()`, `close()`) are not supported [docs/source/reference/pysupported.rst:128-130](). Polymorphic yield types must be unified during type inference [numba/tests/test_generators.py:35-40]().

## Exception Handling

### `raise` Statement

Only these forms are supported:
- `raise SomeException` [docs/source/reference/pysupported.rst:141-141]()
- `raise SomeException(<arguments>)` [docs/source/reference/pysupported.rst:142-142]()

Re-raising an exception created in compiled code is not supported [docs/source/reference/pysupported.rst:145-145]().

Sources: [docs/source/reference/pysupported.rst:132-146]()

### `try...except`

Only these forms are supported:
- Bare `except` that catches all exceptions [docs/source/reference/pysupported.rst:153-160]()
- `except Exception` which catches all exceptions that are subclasses of `Exception` [docs/source/reference/pysupported.rst:162-169]()

Currently, exception objects are not materialized inside compiled functions, so they cannot be stored in variables or re-raised [docs/source/reference/pysupported.rst:180-182]().

Sources: [docs/source/reference/pysupported.rst:147-192]()

### `try...except...else...finally`

The `else` and `finally` blocks in a `try...except` are supported [docs/source/reference/pysupported.rst:196-197](), as is the `try...finally` construct without `except` [docs/source/reference/pysupported.rst:217-218]().

Sources: [docs/source/reference/pysupported.rst:193-218]()

## Built-in Types

### Numeric Types (int, bool, float, complex)

All arithmetic operations and truth values are supported, along with these attributes and methods:
- `.conjugate()` [docs/source/reference/pysupported.rst:238-238]()
- `.real` [docs/source/reference/pysupported.rst:239-239]()
- `.imag` [docs/source/reference/pysupported.rst:240-240]()

Sources: [docs/source/reference/pysupported.rst:225-246]()

### Strings (str)

Numba supports Unicode strings in Python 3 [docs/source/reference/pysupported.rst:250-250](). String operations include:
- **Slicing**: Returns a new string [docs/source/reference/pysupported.rst:252-253]().
- **Concatenation**: `+` [numba/tests/test_unicode.py:53-55]().
- **Repetition**: `*` [numba/tests/test_unicode.py:57-59]().
- **Comparison**: `==`, `<`, `<=`, etc. [numba/tests/test_unicode.py:29-31](), [numba/tests/test_unicode.py:73-83]().
- **Methods**: `.strip()`, `.split()`, `.find()`, `.zfill()`, `.partition()`, `.replace()`, `.startswith()`, etc. [numba/tests/test_unicode.py:49-264]().

Implementation details for Unicode strings involve a `UnicodeModel` struct containing data pointers, length, kind (1, 2, or 4 byte), and hash [numba/cpython/unicode.py:79-92]().

Sources: [docs/source/reference/pysupported.rst:248-332](), [numba/cpython/unicode.py:79-108](), [numba/tests/test_unicode.py:21-264]()

### Tuples

Numba supports both homogeneous and heterogeneous tuples:
- **Homogeneous tuples**: Indexing, iteration, and comparison are fully supported [docs/source/reference/pysupported.rst:334-374]().
- **Heterogeneous tuples**: Indexing with constant indices and iteration via `literal_unroll` are supported [docs/source/reference/pysupported.rst:376-411]().

Sources: [docs/source/reference/pysupported.rst:334-411]()

### Lists and Containers

- **Lists**: Lists must be homogeneous. Numba supports reflected lists (synced with Python) and `numba.typed.List` [docs/source/reference/pysupported.rst:457-696]().
- **Sets**: Homogeneous sets are supported [docs/source/reference/pysupported.rst:699-714]().
- **Dicts**: `numba.typed.Dict` provides a high-performance typed dictionary implementation [docs/source/reference/pysupported.rst:714-898]().

## Built-in Functions

Numba provides lowering implementations for many Python built-ins.

```mermaid
graph TD
    subgraph "Python Built-in Support"
        A["abs()"] --> B["numba.core.typing.builtins.Abs"]
        C["range()"] --> D["numba.core.typing.builtins.Range"]
        E["print()"] --> F["numba.core.typing.builtins.Print"]
        G["iter()"] --> H["numba.core.typing.builtins.GetIter"]
        I["next()"] --> J["numba.core.typing.builtins.IterNext"]
        K["hash()"] --> L["numba.cpython.hashing.hash_overload"]
    end

    subgraph "Lowering Implementations"
        M["operator.is_"] --> N["numba.cpython.builtins.generic_is"]
        O["operator.eq"] --> P["numba.cpython.builtins.const_eq_impl"]
        Q["operator.truth"] --> R["numba.cpython.builtins.ol_truth"]
    end
```

Sources: [numba/core/typing/builtins.py:21-103](), [numba/cpython/builtins.py:29-115](), [numba/cpython/hashing.py:64-77]()

### Hashing Support
Numba replicates CPython's hashing algorithms (e.g., SipHash24, DjbA33X) to ensure `hash()` results match Python's results, including handling `PYTHONHASHSEED` [numba/cpython/hashing.py:26-40](), [numba/tests/test_hashing.py:85-118](). Special handling is provided for `NaN` values to reflect Python 3.10+ behavior [numba/cpython/hashing.py:89-114]().

## Standard Library Support

Numba provides optimized implementations for several standard library modules:

- **heapq**: `heapify`, `heappush`, `heappop`, `heappushpop`, `heapreplace`, `nsmallest`, `nlargest` [numba/tests/test_heapq.py:10-37]().
- **math/cmath**: Extensive support for mathematical functions like `hypot`, `sqrt`, `frexp` [numba/cpython/hashing.py:116-116](), [numba/tests/test_typingerror.py:34-35]().
- **operator**: Functional equivalents for Python operators [numba/cpython/builtins.py:29-43]().

### Loop Lifting

Numba can "lift" loops out of functions that contain unsupported object-mode code, allowing the loops themselves to be compiled in `nopython` mode. This is managed by the `looplift` flags and the compiler pipeline [numba/tests/test_looplifting.py:10-38]().

```mermaid
graph TD
    subgraph "Loop Lifting Pipeline"
        A["Function with Object-Mode code"] --> B["Identify Loop"]
        B --> C{"Is Loop Nopython compatible?"}
        C -- Yes --> D["Extract Loop to separate function"]
        D --> E["Compile Loop in Nopython Mode"]
        E --> F["Replace Loop in original with Call"]
        C -- No --> G["Execute Loop in Object Mode"]
    end
```

Sources: [numba/tests/test_looplifting.py:10-132](), [numba/tests/test_looplifting.py:148-152]()

---

# Page: Typed Containers

# Typed Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [numba/_helperlib.c](numba/_helperlib.c)
- [numba/_helpermod.c](numba/_helpermod.c)
- [numba/cext/setobject.c](numba/cext/setobject.c)
- [numba/cext/setobject.h](numba/cext/setobject.h)
- [numba/core/types/containers.py](numba/core/types/containers.py)
- [numba/core/typing/listdecl.py](numba/core/typing/listdecl.py)
- [numba/cpython/iterators.py](numba/cpython/iterators.py)
- [numba/cpython/listobj.py](numba/cpython/listobj.py)
- [numba/cpython/printimpl.py](numba/cpython/printimpl.py)
- [numba/cpython/tupleobj.py](numba/cpython/tupleobj.py)
- [numba/tests/test_dictimpl.py](numba/tests/test_dictimpl.py)
- [numba/tests/test_dictobject.py](numba/tests/test_dictobject.py)
- [numba/tests/test_listimpl.py](numba/tests/test_listimpl.py)
- [numba/tests/test_listobject.py](numba/tests/test_listobject.py)
- [numba/tests/test_lists.py](numba/tests/test_lists.py)
- [numba/tests/test_moved_modules.py](numba/tests/test_moved_modules.py)
- [numba/tests/test_setimpl.py](numba/tests/test_setimpl.py)
- [numba/tests/test_setobject.py](numba/tests/test_setobject.py)
- [numba/tests/test_struct_ref.py](numba/tests/test_struct_ref.py)
- [numba/tests/test_tuples.py](numba/tests/test_tuples.py)
- [numba/tests/test_typedlist.py](numba/tests/test_typedlist.py)
- [numba/tests/test_typedobjectutils.py](numba/tests/test_typedobjectutils.py)
- [numba/typed/dictobject.py](numba/typed/dictobject.py)
- [numba/typed/listobject.py](numba/typed/listobject.py)
- [numba/typed/setobject.py](numba/typed/setobject.py)
- [numba/typed/typeddict.py](numba/typed/typeddict.py)
- [numba/typed/typedlist.py](numba/typed/typedlist.py)
- [numba/typed/typedobjectutils.py](numba/typed/typedobjectutils.py)
- [numba/typed/typedset.py](numba/typed/typedset.py)
- [numba/types/__init__.py](numba/types/__init__.py)

</details>



## Purpose and Scope

This page documents Numba's typed container implementations, which provide type-safe, JIT-compiled data structures for use in nopython mode. Typed containers include `numba.typed.List`, `numba.typed.Dict`, and `numba.typed.Set`, which are compiled library-backed containers with predictable performance characteristics. This page covers their creation, implementation details in both Python and C, and their usage patterns.

For general Python language feature support, see [Supported Python Features](6.1). For string handling with containers, see [Unicode and String Operations](6.3).

---

## Overview of Typed Containers

Numba's typed containers are homogeneous data structures designed for efficient compilation to native code. Unlike Python's dynamic containers, typed containers require that all elements share the same type, enabling optimizations impossible with heterogeneous collections.

### Container Types

| Container Type | Description | Primary Use Case |
|---------------|-------------|------------------|
| `numba.typed.List` | Type-homogeneous list | Sequential collections with dynamic sizing [numba/typed/typedlist.py:193-197]() |
| `numba.typed.Dict` | Type-homogeneous dictionary | Key-value mappings with fixed types [numba/typed/typeddict.py:82-86]() |
| `numba.typed.Set` | Type-homogeneous set | Unique element collections [numba/_helpermod.c:166-179]() |
| Literal Lists | Compile-time constant lists | Configuration and dispatch [numba/core/types/containers.py:139-142]() |

**Key Characteristics:**
- **Type Homogeneity**: All elements must have the same type.
- **Native Performance**: Operations are lowered to C-API calls via `_helperlib` [numba/_helpermod.c:23-23]().
- **Numba Runtime Integration**: Memory managed by NRT (Numba Runtime) via `MemInfo` objects [numba/typed/typedlist.py:270-278]().

### Natural Language to Code Entity Space: Container Architecture
This diagram maps high-level container concepts to the specific C and Python entities in the Numba codebase.

```mermaid
graph TB
    subgraph "Python API Layer"
        PY_LIST["numba.typed.List"]
        PY_DICT["numba.typed.Dict"]
    end
    
    subgraph "Compiler IR Space"
        IR_LIST["ListType<br/>(numba.core.types.containers)"]
        IR_DICT["DictType<br/>(numba.core.types.containers)"]
        MODEL_DICT["DictModel<br/>(numba.typed.dictobject)"]
    end
    
    subgraph "Native C Runtime (numba/_helperlib.c)"
        C_DICT_NEW["numba_dict_new_sized"]
        C_LIST_NEW["numba_list_new"]
        C_SET_NEW["numba_set_new"]
    end
    
    PY_LIST -- "Lowered to" --> IR_LIST
    PY_DICT -- "Lowered to" --> IR_DICT
    IR_DICT -- "Mapped by" --> MODEL_DICT
    MODEL_DICT -- "Calls" --> C_DICT_NEW
    IR_LIST -- "Calls" --> C_LIST_NEW
```
**Sources:** [numba/typed/typedlist.py:193-197](), [numba/typed/typeddict.py:82-86](), [numba/typed/dictobject.py:88-95](), [numba/_helpermod.c:132-179]()

---

## Typed List

### Overview

`numba.typed.List` is a compiled library-backed list implementation. It provides improved performance and supports arbitrary nesting of typed containers. It inherits from `MutableSequence` to behave like a standard Python list [numba/typed/typedlist.py:11-13]().

### Creating Typed Lists

#### From Interpreted Code
```python
from numba.typed import List
from numba import int32

# Create empty list with explicit type
l = List.empty_list(int32) # [numba/typed/typedlist.py:213-226]()
l.append(10)               # [numba/typed/typedlist.py:81-83]()
```

#### From Compiled Code
Type inference within JIT-compiled functions automatically creates typed lists when using the `List()` constructor [numba/typed/typedlist.py:201-210](). If `config.DISABLE_JIT` is enabled, the constructor returns a standard Python `list` [numba/typed/typedlist.py:207-208]().

### Implementation Detail: listobject
The typed list is backed by a C implementation. Key functions are exposed via `numba/_helpermod.c`:
- `list_new`: Allocates the underlying C structure [numba/_helpermod.c:148-148]().
- `list_append`: Appends an item to the native list [numba/_helpermod.c:159-159]().
- `list_iter`: Initializes an iterator over the list [numba/_helpermod.c:163-163]().

**Sources:** [numba/typed/typedlist.py:49-53](), [numba/tests/test_listobject.py:104-114](), [numba/_helpermod.c:146-165]()

### Supported Operations
| Operation | Numba Internal Wrapper |
|-----------|-------------------------|
| `append`  | `_append(l, item)` [numba/typed/typedlist.py:80-82]() |
| `pop`     | `_pop(l, i)` [numba/typed/typedlist.py:105-107]() |
| `extend`  | `_extend(l, iterable)` [numba/typed/typedlist.py:115-117]() |
| `sort`    | `_sort(l, key, reverse)` [numba/typed/typedlist.py:180-182]() |

---

## Typed Dict

### Overview

`numba.typed.Dict` provides a type-homogeneous dictionary implementation using a layout that maintains insertion order [numba/typed/dictobject.py:1-6]().

### Implementation Detail: DictModel
The internal representation of a typed dictionary in the Numba IR uses a `StructModel` containing a pointer to the NRT `meminfo` and the raw C data pointer [numba/typed/dictobject.py:88-95]().

```mermaid
classDiagram
    class DictModel {
        +MemInfoPointer meminfo
        +voidptr data
    }
    class DictType {
        +Type key_type
        +Type value_type
    }
    DictModel --|> StructModel
    DictType --|> Type
```

**Sources:** [numba/typed/dictobject.py:88-96](), [numba/core/types/containers.py:233-237]()

### Creating Typed Dicts
Typed dicts can be created using `Dict.empty(key_type, value_type)` [numba/typed/typeddict.py:94-105](). If `config.DISABLE_JIT` is set, it falls back to a standard Python `dict` [numba/typed/typeddict.py:89-90]().

### Status Codes
Dictionary operations return status codes defined in the `Status` enum [numba/typed/dictobject.py:61-71]():
- `OK = 0`
- `ERR_NO_MEMORY = -1`
- `ERR_DICT_MUTATED = -2` (Raised during iteration if the dict is modified)
- `ERR_ITER_EXHAUSTED = -3`

---

## Type System and Inference

### Container Types in `numba.core.types`
Numba defines several container types to represent these structures during compilation:
- `UniTuple`: Homogeneous tuples [numba/core/types/containers.py:228-232]().
- `Tuple`: Heterogeneous tuples [numba/core/types/containers.py:273-277]().
- `ListType`: Represents a `numba.typed.List` [numba/typed/typedlist.py:13]().
- `DictType`: Represents a `numba.typed.Dict` [numba/typed/typeddict.py:5]().

### Literal Containers
When a list or dict is defined with constant values, Numba may type it as a `Literal` container. `BaseTuple.from_types` determines if a tuple should be a `UniTuple` or a `NamedTuple` based on homogeneity [numba/core/types/containers.py:144-169]().

### Natural Language to Code Entity Space: Tuple Inference
This diagram shows the decision logic for selecting a Numba type for a Python tuple based on its contents.

```mermaid
graph TD
    INPUT["Tuple of Types (tys)"]
    IS_NAMED{"Is NamedTuple?<br/>(pyclass._asdict)"}
    HOMO{"Are types<br/>homogeneous?"}
    UNI["UniTuple(dtype, count)"]
    HET["Tuple(tys)"]
    NAMED_UNI["NamedUniTuple"]
    NAMED_HET["NamedTuple"]

    INPUT --> IS_NAMED
    IS_NAMED -- "No" --> HOMO
    IS_NAMED -- "Yes" --> NAMED_HOMO{"Homogeneous?"}
    HOMO -- "Yes" --> UNI
    HOMO -- "No" --> HET
    NAMED_HOMO -- "Yes" --> NAMED_UNI
    NAMED_HOMO -- "No" --> NAMED_HET
```

**Sources:** [numba/core/types/containers.py:144-177]()

---

## Performance and Thread Safety

### Memory Management
Typed containers use the Numba Runtime (NRT). When a container is created, a `MemInfo` object is allocated with a destructor (dtor) that calls the appropriate C-API free function, such as `numba_dict_free` [numba/typed/dictobject.py:181-191](). The C-side `list_free`, `dict_free`, and `set_free` functions are exported via the `_helpermod` [numba/_helpermod.c:150-172]().

### Thread Safety
Typed containers are **not thread-safe** for concurrent mutation. The C implementation includes mutation counters to detect if a container is modified during iteration, which results in a `RuntimeError` ("dictionary mutated") [numba/typed/dictobject.py:67](). This is verified in the implementation tests where `LIST_ERR_MUTATED` is mapped to a Python `ValueError` [numba/tests/test_listimpl.py:169-172]().

### C-API Interface
The low-level interface for containers is defined in `numba/_helpermod.c` and implemented in `numba/_helperlib.c`. This includes methods for:
- **Dictionary**: `dict_lookup`, `dict_insert`, `dict_popitem` [numba/_helpermod.c:136-140]().
- **List**: `list_size_address`, `list_setitem`, `list_delitem` [numba/_helpermod.c:152-160]().
- **Set**: `set_add`, `set_contains`, `set_discard` [numba/_helpermod.c:173-175]().

**Sources:** [numba/typed/dictobject.py:181-216](), [numba/_helpermod.c:130-180](), [numba/tests/test_listimpl.py:12-17]()

---

# Page: Unicode and String Operations

# Unicode and String Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/pysupported.rst](docs/source/reference/pysupported.rst)
- [numba/cpython/hashing.py](numba/cpython/hashing.py)
- [numba/cpython/heapq.py](numba/cpython/heapq.py)
- [numba/cpython/unicode.py](numba/cpython/unicode.py)
- [numba/cpython/unicode_support.py](numba/cpython/unicode_support.py)
- [numba/tests/test_hashing.py](numba/tests/test_hashing.py)
- [numba/tests/test_heapq.py](numba/tests/test_heapq.py)
- [numba/tests/test_unicode.py](numba/tests/test_unicode.py)

</details>



This page documents Numba's Unicode string support and string operations available in nopython mode. Strings are implemented as first-class types in Numba's type system with comprehensive method support.

## String Type Implementation

Numba provides string support through the `types.UnicodeType` and `types.UnicodeCharSeq` types. Strings can be passed into nopython mode as arguments, constructed within compiled code, and returned as results. The implementation is located in [numba/cpython/unicode.py]() and uses Python 3.4+ string representation.

**String Type System Overview**

```mermaid
flowchart TB
    subgraph "Type System"
        UT["types.UnicodeType<br>(variable length)"]
        UCS["types.UnicodeCharSeq<br>(fixed length)"]
    end
    
    subgraph "Operations Module"
        UO["numba.cpython.unicode<br>String Operations"]
    end
    
    subgraph "Typing Templates"
        TD["unicode.UnicodeTypingTemplate"]
        MD["unicode method overloads"]
    end
    
    UT --> UO
    UCS --> UO
    UO --> TD
    TD --> MD
```

Sources: [docs/source/reference/pysupported.rst:247-263](), [numba/cpython/unicode.py:79-92]()

## String Memory Representation

Numba uses Python 3.4+ compact string representation with three character widths: 1-byte (ASCII/Latin-1), 2-byte (BMP), and 4-byte (full Unicode up to `_MAX_UNICODE`). Each string carries a kind tag indicating its width. The `UnicodeModel` structure in [numba/cpython/unicode.py:80-92]() tracks these properties.

**Character Width System**

```mermaid
flowchart TD
    subgraph "String Allocation"
        SA["String Creation"]
        SA --> CW["Choose Character Width"]
    end
    
    subgraph "Width Selection"
        CW --> W1["1-byte: max_char <= 0xFF"]
        CW --> W2["2-byte: max_char <= 0xFFFF"]
        CW --> W4["4-byte: max_char <= _MAX_UNICODE"]
    end
    
    subgraph "Operations"
        OP["String Operation<br>(concat, slice, etc.)"]
        OP --> WC["Width Coercion"]
        WC --> R["Result uses<br>max(width1, width2)"]
    end
    
    W1 --> OP
    W2 --> OP
    W4 --> OP
```

When combining strings of different widths (e.g., concatenation), the result uses the larger width. Slicing preserves the original string's width even if a narrower representation would suffice. This is transparent but impacts memory usage and performance.

Sources: [docs/source/reference/pysupported.rst:256-263](), [numba/cpython/unicode.py:71-71](), [numba/cpython/unicode.py:80-92]()

## Supported String Operations

### Basic Operations

Numba implements standard Python string operators through typed overloads in `numba.cpython.unicode`.

| Operation | Test Function | Behavior |
|-----------|--------------|----------|
| `+` | `concat_usecase` | String concatenation, widens to larger char width |
| `*` | `repeat_usecase` | String repetition with integer multiplier |
| `in` | `in_usecase` | Substring membership test |
| `==, !=` | `eq_usecase` | Equality and inequality comparison |
| `<, >, <=, >=` | `lt_usecase`, `gt_usecase` | Lexicographic ordering |
| `len()` | `len_usecase` | String length (number of characters) |
| `bool()` | `bool_usecase` | Empty string is `False`, non-empty is `True` |
| `[]` | `getitem_usecase` | Character indexing, returns new string |

Sources: [docs/source/reference/pysupported.rst:268-274](), [numba/tests/test_unicode.py:21-83]()

### String Methods

String methods are implemented as overloads in [numba/cpython/unicode.py](). Each method has comprehensive test coverage in [numba/tests/test_unicode.py](). Advanced Unicode property lookups (like `isnumeric` or `toupper`) are bridged to C-level helpers via `numba_gettyperecord` and `numba_get_PyUnicode_ExtendedCase` in [numba/cpython/unicode_support.py:108-110]().

**Method Categories and Implementation**

```mermaid
flowchart TB
    subgraph "Search Methods"
        find["find(sub, start?, end?)<br>rfind(sub, start?, end?)"]
        index["index(sub, start?, end?)<br>rindex(sub, start?, end?)"]
        count["count(sub, start?, end?)"]
        inop["in operator / contains()"]
    end
    
    subgraph "Comparison Methods"
        start["startswith(prefix, start?, end?)"]
        end["endswith(suffix, start?, end?)"]
        eq["==, !=, <, >, <=, >="]
    end
    
    subgraph "Case Methods"
        upper["upper() / lower()"]
        case["capitalize() / title()"]
        swap["swapcase() / casefold()"]
        iscase["isupper() / islower() / istitle()"]
    end
    
    subgraph "Split/Join Methods"
        split["split(sep?, maxsplit?)<br>rsplit(sep?, maxsplit?)"]
        splitlines["splitlines(keepends?)"]
        part["partition(sep)<br>rpartition(sep)"]
        join["join(iterable)"]
    end
    
    subgraph "Formatting Methods"
        strip["strip(chars?)<br>lstrip(chars?) / rstrip(chars?)"]
        just["ljust(width, fill?)<br>rjust(width, fill?)"]
        center["center(width, fill?)"]
        zfill["zfill(width)"]
        expandtabs["expandtabs(tabsize?)"]
    end
    
    subgraph "Character Test Methods"
        isalnum["isalnum() / isalpha()"]
        isdigit["isdigit() / isdecimal() / isnumeric()"]
        isspace["isspace() / isidentifier()"]
        isprint["isprintable()"]
    end
    
    subgraph "Other Methods"
        replace["replace(old, new, count?)"]
    end
```

#### Complete Method List

| Method | Test Function Example | Description |
|--------|---------------------|-------------|
| `.find(sub, start?, end?)` | `find_usecase` | Returns lowest index where substring is found, or -1 |
| `.rfind(sub, start?, end?)` | `rfind_usecase` | Returns highest index where substring is found, or -1 |
| `.index(sub, start?, end?)` | `index_usecase` | Like `find()` but raises exception if not found |
| `.rindex(sub, start?, end?)` | `rindex_usecase` | Like `rfind()` but raises exception if not found |
| `.count(sub, start?, end?)` | `count_usecase` | Count non-overlapping occurrences of substring |
| `.startswith(prefix, start?, end?)` | `startswith_usecase` | Test if string starts with prefix |
| `.endswith(suffix, start?, end?)` | `endswith_usecase` | Test if string ends with suffix |
| `.split(sep?, maxsplit?)` | `split_usecase` | Split string by separator |
| `.rsplit(sep?, maxsplit?)` | `rsplit_usecase` | Split string from right |
| `.splitlines(keepends?)` | `splitlines_usecase` | Split on line boundaries |
| `.partition(sep)` | `partition_usecase` | Split into (before, sep, after) tuple |
| `.rpartition(sep)` | `rpartition_usecase` | Partition from right |
| `.join(iterable)` | `join_usecase` | Join sequence of strings with separator |
| `.replace(old, new, count?)` | `replace_usecase` | Replace occurrences of substring |
| `.upper()` | `upper_usecase` | Convert to uppercase |
| `.lower()` | `lower_usecase` | Convert to lowercase |
| `.title()` | `title` | Convert to title case |
| `.strip(chars?)` | `strip_usecase` | Remove leading/trailing characters |
| `.lstrip(chars?)` | `lstrip_usecase` | Remove leading characters |
| `.rstrip(chars?)` | `rstrip_usecase` | Remove trailing characters |
| `.center(width, fillchar?)` | `center_usecase` | Center string in field of given width |
| `.ljust(width, fillchar?)` | `ljust_usecase` | Left-justify in field |
| `.rjust(width, fillchar?)` | `rjust_usecase` | Right-justify in field |
| `.zfill(width)` | `zfill_usecase` | Pad numeric string with zeros |
| `.expandtabs(tabsize?)` | `expandtabs_usecase` | Replace tabs with spaces |
| `.islower()` | `islower_usecase` | Test if all cased characters are lowercase |
| `.istitle()` | `istitle_usecase` | Test if string is titlecased |

Sources: [docs/source/reference/pysupported.rst:265-313](), [numba/tests/test_unicode.py:86-362](), [numba/cpython/unicode_support.py:182-200]()

### String Literals and F-strings

String literals and f-strings are supported with limitations:

- **String literals**: `"ABC"`, `'ABC'` - Full support in nopython mode, converted via `make_string_from_constant` in [numba/cpython/unicode.py:140-158]().
- **F-strings**: `f"ABC_{a+1}"` - Supported without format specs, limited to string and integer variables with `str()` overload.

F-strings are transformed during compilation but do not support Python's full format specification mini-language.

Sources: [docs/source/reference/pysupported.rst:315-318](), [numba/cpython/unicode.py:140-158](), [numba/tests/test_unicode.py:21-23]()

## Hashing and Comparisons

Numba implements Python-compatible hashing for strings to support them as keys in `typed.Dict`. The implementation replicates CPython's `SipHash24` or `djb2` (depending on `sys.hash_info.algorithm`) to ensure hash values match the interpreter for a given `PYTHONHASHSEED`.

**Hashing Code Entities**

```mermaid
flowchart LR
    subgraph "Python API"
        H["hash(string)"]
    end
    
    subgraph "Numba Implementation"
        HO["hashing.hash_overload"]
        PHD["hashing._Py_HashDouble"]
        LI["hashing._long_impl"]
    end
    
    subgraph "Unicode Hashing"
        UH["unicode.UnicodeModel.hash"]
        CT["unicode.compile_time_get_string_data"]
    end
    
    H --> HO
    HO --> UH
    CT --> UH
```

Sources: [numba/cpython/hashing.py:64-76](), [numba/cpython/unicode.py:112-137](), [numba/tests/test_hashing.py:85-118]()

## String Arrays

NumPy arrays with dtype `'U'` (Unicode) or `'S'` (bytes) are fully supported. String arrays behave similarly to scalar strings but with array semantics.

**String Array Type System**

```mermaid
flowchart TB
    subgraph "Array Types"
        UArr["Array[UnicodeCharSeq, ndim]<br>Fixed-width Unicode strings"]
        BArr["Array[CharSeq, ndim]<br>Fixed-width byte strings"]
    end
    
    subgraph "Operations"
        Idx["Indexing: arr[i]<br>Returns UnicodeCharSeq/CharSeq"]
        SetItm["SetItem: arr[i] = val<br>Truncates if val too long"]
        Methods["String methods: arr[i].upper()"]
        Compare["Comparisons: arr[i] == arr[j]"]
    end
    
    subgraph "Special Operations"
        Join["str.join(arr)<br>Joins array of strings"]
        Dict["Use as dict keys<br>Dict.empty(from_dtype(arr.dtype), ...)"]
    end
    
    UArr --> Idx
    BArr --> Idx
    Idx --> Methods
    Idx --> Compare
    Idx --> SetItm
    
    UArr --> Join
    UArr --> Dict
```

### Array Element Operations

String array elements support all string operations. Key operations:

| Operation | Notes |
|-----------|-------|
| `arr[i]` | Returns string element as `UnicodeCharSeq` |
| `arr[i][j]` | Character access within string element |
| `arr[i] = val` | Truncates if `val` exceeds array's dtype width |
| `len(arr[i])` | Length of string element |
| `arr[i].upper()` | Apply string methods |
| `sep.join(arr)` | Join array elements |

### Width Truncation Behavior

When assigning to a string array, values are truncated to fit the array's fixed width. This matches NumPy's behavior.

Sources: [docs/source/reference/pysupported.rst:757-760](), [numba/cpython/unicode.py:79-92]()

## Performance Characteristics

String operations in Numba have different performance profiles compared to CPython:

**Performance by Operation Category**

| Operation Category | Performance | Notes |
|-------------------|-------------|-------|
| Comparison (`==`, `<`, etc.) | Good | Simple memory comparison |
| Concatenation (`+`) | Good | Efficient memory allocation |
| Character access (`[i]`) | Moderate | Creates new string object |
| Substring search (`in`, `find()`) | Slower than CPython | Uses naive search algorithm |
| String creation (`.split()`, etc.) | Slower than CPython | Multiple allocations |
| Method calls (`.upper()`, etc.) | Good | Inlined and optimized |

### Performance Warning

From [docs/source/reference/pysupported.rst:324-332]():

> The performance of some operations is known to be slower than the CPython implementation. These include substring search (`in`, `.contains()` and `find()`) and string creation (like `.split()`). Improving string performance is an ongoing task, but the speed of CPython is unlikely to be surpassed for basic string operations in isolation.

Sources: [docs/source/reference/pysupported.rst:324-332]()

## Limitations and Unsupported Features

### Not Supported

1. **Python 2 strings/Unicode**: Python 2 `str` and `unicode` types are not supported.
2. **Full format specs in f-strings**: Format specifiers like `f"{x:.2f}"` are not supported [docs/source/reference/pysupported.rst:317-318]().
3. **Dynamic string array creation**: Cannot create variable-length string arrays (use typed lists instead).
4. **Some advanced operations**: Features like regex, locale-specific operations.

### Behavioral Differences from CPython

1. **Character access returns strings**: `s[0]` returns a length-1 string, not a character type [docs/source/reference/pysupported.rst:252-253]().
2. **Width preservation in slices**: Sliced strings maintain original character width.
3. **Array assignment truncation**: Assigning to fixed-width arrays truncates silently.

Sources: [docs/source/reference/pysupported.rst:252-253](), [docs/source/reference/pysupported.rst:317-318](), [docs/source/reference/pysupported.rst:320-332]()

## Type Conversion and Width Handling

### Automatic Width Conversion

String operations automatically widen to accommodate the largest character in either operand. The `_kind_to_byte_width` logic and coercion rules ensure the result string has sufficient width.

**Width Conversion Flow**

```mermaid
flowchart TD
    subgraph "Input Strings"
        S1["String 1<br>kind = 1-byte"]
        S2["String 2<br>kind = 2-byte"]
    end
    
    subgraph "Operation Processing"
        OP["Concatenation or<br>Other Binary Op"]
        OP --> WC["Width Coercion<br>max(kind1, kind2)"]
    end
    
    subgraph "Result"
        R["Result String<br>kind = 2-byte"]
    end
    
    S1 --> OP
    S2 --> OP
    WC --> R
```

Sources: [docs/source/reference/pysupported.rst:256-263](), [numba/cpython/unicode.py:135-135]()

### Constructor and Conversion Functions

| Function | Test Function | Behavior |
|----------|--------------|----------|
| `str(unicode)` | `passthrough_usecase` | Identity operation for strings |
| `chr(int)` | `chr_usecase` | Convert Unicode code point to character |
| `ord(char)` | `ord_usecase` | Convert single character to code point |

Sources: [numba/tests/test_unicode.py:25-27](), [numba/tests/test_unicode.py:355-361]()

---

# Page: Built-in Function Support

# Built-in Function Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/pysupported.rst](docs/source/reference/pysupported.rst)
- [numba/_random.c](numba/_random.c)
- [numba/core/typing/builtins.py](numba/core/typing/builtins.py)
- [numba/core/typing/cffi_utils.py](numba/core/typing/cffi_utils.py)
- [numba/core/typing/cmathdecl.py](numba/core/typing/cmathdecl.py)
- [numba/core/typing/mathdecl.py](numba/core/typing/mathdecl.py)
- [numba/core/untyped_passes.py](numba/core/untyped_passes.py)
- [numba/cpython/builtins.py](numba/cpython/builtins.py)
- [numba/cpython/cmathimpl.py](numba/cpython/cmathimpl.py)
- [numba/cpython/hashing.py](numba/cpython/hashing.py)
- [numba/cpython/heapq.py](numba/cpython/heapq.py)
- [numba/cpython/mathimpl.py](numba/cpython/mathimpl.py)
- [numba/cpython/numbers.py](numba/cpython/numbers.py)
- [numba/cpython/randomimpl.py](numba/cpython/randomimpl.py)
- [numba/cpython/rangeobj.py](numba/cpython/rangeobj.py)
- [numba/cpython/unicode.py](numba/cpython/unicode.py)
- [numba/cpython/unicode_support.py](numba/cpython/unicode_support.py)
- [numba/cuda/extending.py](numba/cuda/extending.py)
- [numba/cuda/intrinsics.py](numba/cuda/intrinsics.py)
- [numba/experimental/function_type.py](numba/experimental/function_type.py)
- [numba/np/types/datetime_registry.py](numba/np/types/datetime_registry.py)
- [numba/tests/test_builtins.py](numba/tests/test_builtins.py)
- [numba/tests/test_complex.py](numba/tests/test_complex.py)
- [numba/tests/test_hashing.py](numba/tests/test_hashing.py)
- [numba/tests/test_heapq.py](numba/tests/test_heapq.py)
- [numba/tests/test_mathlib.py](numba/tests/test_mathlib.py)
- [numba/tests/test_random.py](numba/tests/test_random.py)
- [numba/tests/test_range.py](numba/tests/test_range.py)
- [numba/tests/test_support.py](numba/tests/test_support.py)
- [numba/tests/test_svml.py](numba/tests/test_svml.py)
- [numba/tests/test_unicode.py](numba/tests/test_unicode.py)

</details>



This page documents Numba's support for Python built-in functions and standard library modules such as `math`, `heapq`, and `random`. Numba provides highly optimized, often parallel-friendly implementations of these functions in `nopython` mode to ensure that Python code can be compiled to native machine code without falling back to the Python interpreter.

## Overview of Built-in Support

Numba strives to support as much of the Python language as possible [docs/source/reference/pysupported.rst:25-27](). Support is generally categorized into:
1.  **Language Constructs**: `if`, `for`, `while`, `yield`, and `assert` [docs/source/reference/pysupported.rst:30-35]().
2.  **Built-in Functions**: `abs`, `len`, `enumerate`, `zip`, `min`, `max`, etc. [numba/cpython/builtins.py:1-20]().
3.  **Standard Library Modules**: Optimized versions of `math`, `cmath`, `random`, and `heapq` [numba/cpython/mathimpl.py:1-10](), [numba/cpython/randomimpl.py:1-5]().

### Data Flow for Built-in Implementation
The implementation of built-in functions follows a path from Python bytecode to Numba IR, and finally to LLVM lowering using `imputils` and `@overload`.

```mermaid
graph TD
    subgraph "Frontend_Pipeline"
        A["Python_Source"] --> B["ExtractByteCode"]
        B --> C["TranslateByteCode_to_IR"]
    end

    subgraph "Typing_and_Resolution"
        C --> D["TypingContext"]
        D --> E["builtins.py_Typing"]
    end

    subgraph "Lowering_and_Codegen"
        E --> F["Lowering_LLVM_IR"]
        F --> G["lower_builtin_Registry"]
        F --> H["mathimpl_randomimpl"]
    end

    G --> I["Native_Machine_Code"]
    H --> I
```
Sources: [numba/core/untyped_passes.py:53-87](), [numba/cpython/builtins.py:11-25]()

## Mathematical Functions (`math` and `cmath`)

Numba supports most functions from the `math` and `cmath` modules. These are implemented by mapping the Python call directly to the equivalent C standard library function or an LLVM intrinsic [numba/cpython/mathimpl.py:1-50]().

| Module | Supported Functions (Examples) | Implementation Strategy |
| :--- | :--- | :--- |
| `math` | `sin`, `cos`, `tan`, `exp`, `log`, `sqrt`, `gcd`, `erf` | LLVM Intrinsics or Libm calls |
| `cmath` | `phase`, `polar`, `rect`, `isnan`, `isinf` | Complex-specific lowering |

Sources: [numba/tests/test_mathlib.py:15-177](), [numba/cpython/mathimpl.py:1-100]()

## Random Number Generation (`random` and `np.random`)

Numba implements the Mersenne Twister (MT19937) PRNG to support both the standard library `random` and `numpy.random` modules [numba/cpython/randomimpl.py:2-9](). The implementation uses thread-local states to ensure safety and performance in parallel contexts.

### Random State Management
Numba maintains a `rnd_state_t` structure that mirrors the state used in CPython's `_random.c` [numba/cpython/randomimpl.py:34-46]().

```mermaid
classDiagram
    class "rnd_state_t" {
        +int32_t index
        +int32_t_array_624 mt
        +int32_t has_gauss
        +double gauss
        +int32_t is_initialized
    }
    class "randomimpl" {
        +get_state_ptr(name)
        +get_next_int32(state_ptr)
        +get_next_double(state_ptr)
    }
    randomimpl ..> rnd_state_t : manages
```
Sources: [numba/cpython/randomimpl.py:35-47](), [numba/cpython/randomimpl.py:50-65]()

### Key Implementation Details
- **Seeding**: Supported via `random.seed()` and `np.random.seed()` [numba/cpython/randomimpl.py:198-212]().
- **Distribution Support**: Functions like `gauss`, `normal`, `randint`, and `choice` are implemented by consuming raw bits from the MT engine [numba/tests/test_random.py:35-79]().
- **Bit Generation**: `get_next_int32` performs the standard MT tempering steps [numba/cpython/randomimpl.py:125-132]().

## Heap Queue (`heapq`)

The `heapq` module implementation in Numba provides min-heap operations. These functions are implemented using the `@overload` mechanism to provide native performance on `typed.List` or NumPy arrays [numba/cpython/heapq.py:1-20]().

| Function | Description | Implementation File |
| :--- | :--- | :--- |
| `heappush` | Push item onto heap | [numba/cpython/heapq.py:18-20]() |
| `heappop` | Pop smallest item from heap | [numba/cpython/heapq.py:14-15]() |
| `heapify` | Transform list into a heap in-place | [numba/cpython/heapq.py:10-11]() |

Sources: [numba/tests/test_heapq.py:10-37]()

## String and Unicode Support

Numba supports Unicode strings (`str`). Strings are represented as a structure containing raw data, length, kind (1, 2, or 4 bytes per character), and a hash [numba/cpython/unicode.py:79-92]().

### Unicode Data Model
```mermaid
classDiagram
    class "UnicodeModel" {
        +voidptr data
        +intp length
        +int32 kind
        +uint32 is_ascii
        +intp hash
        +MemInfoPointer meminfo
        +pyobject parent
    }
```
Sources: [numba/cpython/unicode.py:79-92]()

### Supported Operations
- **Methods**: `find()`, `startswith()`, `split()`, `join()`, `strip()`, `replace()`, `lower()`, `upper()` [numba/tests/test_unicode.py:86-265]().
- **Boxing/Unboxing**: String objects are unboxed by calling `string_as_string_size_and_kind` from the Python API [numba/cpython/unicode.py:177-184]().

## Built-in Functions and Operators

Numba implements Python built-ins using `lower_builtin` or `@overload`.

### Comparison and Identity
- **Identity**: `is` and `is not` compare pointers for opaque/mutable types [numba/cpython/builtins.py:72-83](). For booleans, it performs a cross-check between literal and non-literal types [numba/cpython/builtins.py:88-103]().
- **Equality**: `==` and `!=` are specialized for `Literal` types to allow compile-time constant folding [numba/cpython/builtins.py:107-128]().

### Iteration and Enumeration
- `enumerate(iterable, start)`: Supported for any iterable type [numba/tests/test_builtins.py:59-70]().
- `zip(*iterables)`: Supports multiple iterables; terminates when the shortest is exhausted [numba/tests/test_builtins.py:177-212]().
- `range()` / `prange()`: Optimized for loop generation, with `prange` and `internal_prange` enabling automatic parallelization [numba/core/typing/builtins.py:70-87]().

### Type Checking
- `isinstance(obj, type_or_tuple)`: Supported for basic types and Numba-specific types (like `typed.List` and `typed.Dict`) [numba/tests/test_builtins.py:231-278]().

## Hashing Support

Numba replicates Python's hashing algorithms (e.g., SipHash24) to ensure `hash(x)` in compiled code matches `hash(x)` in the interpreter [numba/tests/test_hashing.py:85-118]().

- **Integer Hashing**: Direct implementation of Python's numeric hashing [numba/tests/test_hashing.py:178-188]().
- **String Hashing**: Implements Python's hashing logic, which is sensitive to `PYTHONHASHSEED` [numba/tests/test_hashing.py:133-158]().

Sources: [numba/cpython/hashing.py:1-20](), [numba/cpython/builtins.py:1-160](), [numba/core/typing/builtins.py:1-140]()

---

# Page: Configuration and Debugging

# Configuration and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/envvars.rst](docs/source/reference/envvars.rst)
- [numba/core/callwrapper.py](numba/core/callwrapper.py)
- [numba/core/config.py](numba/core/config.py)
- [numba/core/errors.py](numba/core/errors.py)
- [numba/core/runtime/context.py](numba/core/runtime/context.py)
- [numba/core/runtime/nrtdynmod.py](numba/core/runtime/nrtdynmod.py)
- [numba/core/target_extension.py](numba/core/target_extension.py)
- [numba/core/typing/context.py](numba/core/typing/context.py)
- [numba/cuda/initialize.py](numba/cuda/initialize.py)
- [numba/cuda/testing.py](numba/cuda/testing.py)
- [numba/cuda/tests/cudapy/test_overload.py](numba/cuda/tests/cudapy/test_overload.py)
- [numba/cuda/tests/cudapy/test_warning.py](numba/cuda/tests/cudapy/test_warning.py)
- [numba/np/ufunc/wrappers.py](numba/np/ufunc/wrappers.py)
- [numba/tests/test_config.py](numba/tests/test_config.py)
- [numba/tests/test_errorhandling.py](numba/tests/test_errorhandling.py)
- [numba/tests/test_target_extension.py](numba/tests/test_target_extension.py)

</details>



This page documents Numba's configuration system and debugging features. It covers how to customize Numba's behavior through environment variables and configuration files, as well as various debugging options to help understand and troubleshoot Numba-compiled code.

## Configuration System

Numba's configuration is centralized in `numba/core/config.py`. The system uses a priority-based approach where environment variables override persistent settings stored in a YAML configuration file.

The `_EnvReloader` class is responsible for managing this state, updating internal configuration attributes whenever the environment changes or the config is manually reloaded [numba/core/config.py:116-156]().

### Configuration File
If `pyyaml` is installed, Numba looks for a file named `.numba_config.yaml` in the current working directory [numba/core/config.py:10-15, 28](). This file allows users to set permanent preferences using a dictionary format mapping environment variable names (minus the `NUMBA_` prefix) to values [docs/source/reference/envvars.rst:14-30]().

### Configuration Flow Diagram
The following diagram illustrates how configuration values flow from user input to the core compiler components.

Title: Numba Configuration Resolution
```mermaid
flowchart TD
    subgraph "Input Sources"
        ENV["Environment Variables (NUMBA_*)"]
        YAML[".numba_config.yaml"]
    end

    subgraph "Core Entity: _EnvReloader"
        REL["_EnvReloader.update()"]
        PROC["_EnvReloader.process_environ()"]
    end

    subgraph "Code Entity: numba/core/config.py"
        DEV["DEVELOPER_MODE"]
        OPT_LVL["OPT (as _OptLevel)"]
        DEBUG_NRT["DEBUG_NRT"]
    end

    YAML --> REL
    ENV --> REL
    REL --> PROC
    PROC --> DEV
    PROC --> OPT_LVL
    PROC --> DEBUG_NRT
```

Sources: [numba/core/config.py:116-200](), [docs/source/reference/envvars.rst:1-41]()

## Environment Variables Overview

Numba uses environment variables to control optimization, hardware targeting, and diagnostic output.

| Variable | Purpose | Code Reference |
| :--- | :--- | :--- |
| `NUMBA_DEVELOPER_MODE` | Enables full tracebacks and disables help instructions. | [numba/core/config.py:198]() |
| `NUMBA_OPT` | Optimization level (0, 1, 2, 3, or 'max'). | [numba/core/config.py:105-113]() |
| `NUMBA_DEBUG_NRT` | Prints NRT refcount ops and enables memory markers. | [docs/source/reference/envvars.rst:120]() |
| `NUMBA_BOUNDSCHECK` | Globally enables/disables array bounds checking. | [docs/source/reference/envvars.rst:47]() |
| `NUMBA_FULL_TRACEBACKS` | Shows internal compiler frames in exceptions. | [docs/source/reference/envvars.rst:71]() |

For details, see [Build System and Environment Variables](#7.1).

Sources: [numba/core/config.py:73-113](), [docs/source/reference/envvars.rst:47-148]()

## Debugging and Inspection Tools

Numba provides several tools to inspect the state of the compiler and the generated code at various stages of the pipeline.

### Pipeline Inspection
Users can dump the Intermediate Representation (IR) at different stages:
*   **Numba IR**: Controlled by `NUMBA_DEBUG_FRONTEND` [docs/source/reference/envvars.rst:114-119]().
*   **LLVM IR**: High-level and low-level LLVM can be inspected via `NUMBA_DUMP_LLVM`.
*   **Assembly**: Final machine code can be dumped using `NUMBA_DUMP_ASSEMBLY`.

### Runtime Debugging (NRT)
The Numba Runtime (NRT) manages memory for arrays and objects. When `NUMBA_DEBUG_NRT` is enabled, NRT uses "safe" API variants (`NRT_MemInfo_alloc_safe`) that initialize memory with `0xCB` on allocation and `0xDE` on deallocation to help detect use-after-free and leaks [numba/core/runtime/context.py:31-40](), [docs/source/reference/envvars.rst:120-128]().

Title: NRT Debugging Architecture
```mermaid
flowchart LR
    subgraph "Compiler Logic"
        NRTC["NRTContext"]
        NRTD["nrtdynmod.py"]
    end

    subgraph "C-API Entities"
        SAFE["NRT_MemInfo_alloc_safe"]
        DEF["NRT_MemInfo_alloc"]
    end

    NRTC -- "if config.DEBUG_NRT" --> SAFE
    NRTC -- "else" --> DEF
    NRTD -- "defines" --> INC["NRT_incref"]
    NRTD -- "defines" --> DEC["NRT_decref"]
```

For details, see [Debugging and Inspection Tools](#7.2).

Sources: [numba/core/runtime/context.py:31-40](), [numba/core/runtime/nrtdynmod.py:46-120](), [docs/source/reference/envvars.rst:120-142]()

## Error Handling and Warnings

Numba's error system is designed to catch Python-level issues during the typing and lowering phases.

### Error Categories
Numba defines a hierarchy of exceptions in `numba/core/errors.py`. Key classes include:
*   `TypingError`: Raised when the type inference engine cannot resolve types for an operation [numba/core/errors.py:53]().
*   `LoweringError`: Raised when LLVM code generation fails [numba/core/errors.py:27]().
*   `NumbaPerformanceWarning`: Issued for inefficient code patterns, such as unnecessary object mode fallbacks or inefficient CUDA grid sizes [numba/core/errors.py:98](), [numba/cuda/tests/cudapy/test_warning.py:11-22]().

### Diagnostic Highlighting
Numba uses the `colorama` package to provide syntax highlighting in error messages [numba/core/errors.py:224-238](). This can be customized via `NUMBA_COLOR_SCHEME` or disabled via `NUMBA_DISABLE_ERROR_MESSAGE_HIGHLIGHTING` [docs/source/reference/envvars.rst:80-96]().

For details, see [Error Handling and Warnings](#7.3).

Sources: [numba/core/errors.py:1-60, 75-104](), [numba/cuda/tests/cudapy/test_warning.py:11-50]()

## Child Pages
- [Build System and Environment Variables](#7.1) — Document the build system, compilation options, and environment variables for configuring Numba's behavior.
- [Debugging and Inspection Tools](#7.2) — Explain debugging capabilities including IR/LLVM/assembly inspection, profiling, GDB integration, and integration with tools like Valgrind.
- [Error Handling and Warnings](#7.3) — Document Numba's error handling system, warning categories, and how to diagnose common compilation issues.

---

# Page: Build System and Environment Variables

# Build System and Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [buildscripts/condarecipe.local/meta.yaml](buildscripts/condarecipe.local/meta.yaml)
- [buildscripts/incremental/setup_conda_environment.cmd](buildscripts/incremental/setup_conda_environment.cmd)
- [buildscripts/incremental/setup_conda_environment.sh](buildscripts/incremental/setup_conda_environment.sh)
- [docs/environment.yml](docs/environment.yml)
- [docs/source/reference/envvars.rst](docs/source/reference/envvars.rst)
- [docs/source/release/0.61.0-notes.rst](docs/source/release/0.61.0-notes.rst)
- [docs/source/user/cli.rst](docs/source/user/cli.rst)
- [numba/__init__.py](numba/__init__.py)
- [numba/__main__.py](numba/__main__.py)
- [numba/core/callwrapper.py](numba/core/callwrapper.py)
- [numba/core/config.py](numba/core/config.py)
- [numba/core/cpu_options.py](numba/core/cpu_options.py)
- [numba/core/runtime/context.py](numba/core/runtime/context.py)
- [numba/core/runtime/nrtdynmod.py](numba/core/runtime/nrtdynmod.py)
- [numba/core/targetconfig.py](numba/core/targetconfig.py)
- [numba/cuda/testing.py](numba/cuda/testing.py)
- [numba/cuda/tests/cudapy/test_warning.py](numba/cuda/tests/cudapy/test_warning.py)
- [numba/misc/numba_entry.py](numba/misc/numba_entry.py)
- [numba/misc/numba_gdbinfo.py](numba/misc/numba_gdbinfo.py)
- [numba/misc/numba_sysinfo.py](numba/misc/numba_sysinfo.py)
- [numba/np/ufunc/wrappers.py](numba/np/ufunc/wrappers.py)
- [numba/tests/test_cli.py](numba/tests/test_cli.py)
- [numba/tests/test_compiler_flags.py](numba/tests/test_compiler_flags.py)
- [numba/tests/test_config.py](numba/tests/test_config.py)
- [numba/tests/test_sysinfo.py](numba/tests/test_sysinfo.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page documents Numba's build system, dependency management, and the extensive environment variables used to configure the compiler's behavior at runtime.

## 1. Build System and Installation

Numba uses `setuptools` as its primary build system. The build process involves compiling several C++ and C extensions that provide core functionality like the dispatcher, Numba Runtime (NRT), and NumPy integration.

### 1.1 Core Build Components

The `setup.py` script manages the compilation of multiple extensions. Key extensions include:
*   `numba._dispatcher`: The C++ implementation of the call dispatcher, type conversion logic, and hash table. [setup.py:156-168]()
*   `numba._helperlib`: A collection of C helpers for math, random number generation, and list/dict/set operations. [setup.py:170-186]()
*   `numba._dynfunc`: Provides dynamic function creation capabilities. [setup.py:151-154]()
*   `numba.core.typeconv._typeconv`: The internal type conversion engine. [setup.py:188-193]()
*   `numba._devicearray`: C++ implementation for CUDA device array management. [setup.py:143-149]()

### 1.2 Dependency Management

Numba enforces strict version requirements for its critical dependencies (Python, NumPy, and llvmlite) both at build time and runtime. These checks are performed early in `numba/__init__.py` to prevent `SystemError` crashes in C-extensions. [numba/__init__.py:13-21]()

| Dependency | Min Version | Max Version | Source |
| :--- | :--- | :--- | :--- |
| Python | 3.10 | 3.15 (exclusive) | [setup.py:22-23](), [numba/__init__.py:29-32]() |
| NumPy (Build) | 1.11 | - | [setup.py:24]() |
| NumPy (Run) | 1.22 | - | [setup.py:25](), [numba/__init__.py:37-40]() |
| llvmlite | 0.49.0dev0 | 0.50 | [setup.py:26-27](), [numba/__init__.py:147-168]() |
| LLVM (via llvmlite) | 14.0.0 | - | [numba/__init__.py:148](), [numba/__init__.py:175-180]() |

### 1.3 Build System Flow

The following diagram illustrates the relationship between the build configuration and the generated artifacts.

**Build Entity Map**
```mermaid
flowchart TD
    subgraph "Source Files"
        S1["numba/_dispatcher.cpp"]
        S2["numba/core/typeconv/typeconv.cpp"]
        S3["numba/_helpermod.c"]
        S4["numba/cext/dictobject.c"]
        S5["numba/_devicearray.cpp"]
    end

    subgraph "Build Logic (setup.py)"
        B1["NumbaBuildExt(build_ext)"]
        B2["get_ext_modules()"]
        B3["NumbaBuildExt.run()"]
    end

    subgraph "Compiled Extensions"
        E1["numba._dispatcher.so/pyd"]
        E2["numba._helperlib.so/pyd"]
        E3["numba.core.typeconv._typeconv.so/pyd"]
        E4["numba._devicearray.so/pyd"]
    end

    S1 & S2 --> B2
    S3 & S4 --> B2
    S5 --> B2
    B2 --> B1
    B1 -- "injects -Werror/-Wall/-O0" --> B3
    B3 --> E1 & E2 & E3 & E4
```
Sources: [setup.py:79-107](), [setup.py:131-200]()

## 2. Configuration Loading Mechanism

Numba configuration is initialized during the first import. The `_EnvReloader` class in `numba/core/config.py` manages the priority of configuration sources.

1.  **YAML Config**: A file named `.numba_config.yaml` in the current working directory. [numba/core/config.py:28](), [numba/core/config.py:129]()
2.  **Environment Variables**: Variables prefixed with `NUMBA_`. These override YAML settings. [numba/core/config.py:144-146]()

### 2.1 Configuration Flow

```mermaid
flowchart TD
    A["numba/__init__.py"] --> B["import numba.core.config"]
    B --> C["_EnvReloader.update(force=True)"]
    C --> D{"File .numba_config.yaml exists?"}
    D -- "Yes" --> E["Load YAML via pyyaml"]
    E --> F["Set NUMBA_ keys in internal dict"]
    D -- "No" --> G["Scan os.environ for 'NUMBA_'"]
    F --> G
    G --> H["process_environ(environ_dict)"]
    H --> I["Update global config variables"]
    I --> J["validate() - Check CUDA/PTDS/SVML"]
```
Sources: [numba/core/config.py:116-156](), [numba/core/config.py:179-192](), [numba/core/config.py:158-178]()

## 3. Environment Variable Reference

### 3.1 JIT and Compilation Flags

| Variable | Default | Description |
| :--- | :--- | :--- |
| `NUMBA_BOUNDSCHECK` | None | 0/1 to disable/enable array bounds checking globally. [docs/source/reference/envvars.rst:47-53]() |
| `NUMBA_OPT` | 3 | Optimization level (0, 1, 2, 3, or "max"). [numba/core/config.py:105-113]() |
| `NUMBA_DISABLE_JIT` | 0 | If 1, the `@jit` decorator acts as a no-op (calls original Python). [docs/source/reference/envvars.rst:345-347]() |
| `NUMBA_LOOP_VECTORIZE` | 1 | Enables/disables LLVM loop vectorization. [docs/source/reference/envvars.rst:297-299]() |
| `NUMBA_DISABLE_INTEL_SVML` | 0 | If 0, Numba attempts to load `libsvml` for vectorized math. [numba/__init__.py:189-208]() |

### 3.2 Debugging and Inspection

| Variable | Default | Description |
| :--- | :--- | :--- |
| `NUMBA_DEVELOPER_MODE` | 0 | Enables full tracebacks and internal consistency checks. [numba/core/config.py:198]() |
| `NUMBA_FULL_TRACEBACKS` | Developer Mode | If 1, enable full tracebacks when an exception occurs. [docs/source/reference/envvars.rst:71-73]() |
| `NUMBA_DUMP_IR` | 0 | Dumps Numba IR to stdout during compilation. [docs/source/reference/envvars.rst:216-218]() |
| `NUMBA_DEBUG_NRT` | 0 | Enables NRT (Numba Runtime) debug info and memory tagging. [numba/core/runtime/context.py:36-39]() |
| `NUMBA_DEBUG_NRT_STACK_LIMIT` | 0 | Prints `n` frames of backtrace for NRT refcount operations. [docs/source/reference/envvars.rst:129-136]() |
| `NUMBA_GDB_BINARY` | "gdb" | Path or name of the GDB binary to use for debugging. [docs/source/reference/envvars.rst:163-171]() |

### 3.3 GPU and Threading

| Variable | Default | Description |
| :--- | :--- | :--- |
| `NUMBA_NUM_THREADS` | Cores | Number of threads for the parallel backend. [docs/source/reference/envvars.rst:583-587]() |
| `NUMBA_THREADING_LAYER` | "default" | Choice of "tbb", "omp", or "workqueue". [docs/source/reference/envvars.rst:589-598]() |
| `NUMBA_DISABLE_CUDA` | 0 | Disables CUDA support if set to 1. [docs/source/reference/envvars.rst:465-467]() |
| `NUMBA_ENABLE_CUDASIM` | 0 | Enables the CUDA simulator for CPU-based debugging. [docs/source/reference/envvars.rst:479-481]() |
| `NUMBA_CUDA_USE_NVIDIA_BINDING` | 0 | If 1, uses the `cuda-python` NVIDIA bindings instead of Numba's ctypes wrapper. [numba/core/config.py:161-170]() |

## 4. Internal Configuration Management

### 4.1 TargetConfig Implementation

The `TargetConfig` system manages compiler options within the pipeline. This allows options to be inherited or overridden at different stages of compilation.

```mermaid
classDiagram
    class TargetConfig {
        +_values: dict
        +inherit_if_not_set(name)
        +is_set(name)
    }
    class Option {
        +_type: callable
        +_default: any
        +_doc: str
    }
    class ConfigStack {
        +top()
        +enter(flags)
    }
    TargetConfig "1" *-- "n" Option : defines
    TargetConfig ..> ConfigStack : inherits from
```
Sources: [numba/core/targetconfig.py:13-45](), [numba/core/targetconfig.py:140-160](), [numba/core/targetconfig.py:216-236]()

### 4.2 Numba Runtime (NRT) Configuration
The Numba Runtime behavior changes based on `NUMBA_DEBUG_NRT`. When enabled, the `NRTContext` switches from standard allocation functions to "safe" variants (`NRT_MemInfo_alloc_safe`) which perform memory tagging (0xCB on allocation, 0xDE on deallocation) to help detect leaks and use-after-free errors.

Sources: [numba/core/runtime/context.py:16-39](), [docs/source/reference/envvars.rst:120-127]()

## 5. System Information Tools

Numba provides a command-line interface and utility module to inspect the build and environment state.

*   **Command Line**: `python -m numba -s` or `numba -s` (via entry point). [numba/misc/numba_entry.py:1-20]()
*   **Implementation**: `numba/misc/numba_sysinfo.py` collects data on hardware (CPU features, memory), OS (libc version, CFS quotas), and software (LLVM version, SVML state, threading backends). [numba/misc/numba_sysinfo.py:34-94]()

Sources: [numba/misc/numba_sysinfo.py:29-100](), [buildscripts/condarecipe.local/meta.yaml:11-12]()

---

# Page: Debugging and Inspection Tools

# Debugging and Inspection Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/developer/llvm_timings.rst](docs/source/developer/llvm_timings.rst)
- [docs/source/developer/sys_monitoring.rst](docs/source/developer/sys_monitoring.rst)
- [docs/source/user/cli.rst](docs/source/user/cli.rst)
- [numba/__main__.py](numba/__main__.py)
- [numba/core/cgutils.py](numba/core/cgutils.py)
- [numba/core/codegen.py](numba/core/codegen.py)
- [numba/core/debuginfo.py](numba/core/debuginfo.py)
- [numba/core/fastmathpass.py](numba/core/fastmathpass.py)
- [numba/core/ir.py](numba/core/ir.py)
- [numba/core/llvm_bindings.py](numba/core/llvm_bindings.py)
- [numba/core/lowering.py](numba/core/lowering.py)
- [numba/core/typeinfer.py](numba/core/typeinfer.py)
- [numba/cuda/tests/cudapy/test_debug.py](numba/cuda/tests/cudapy/test_debug.py)
- [numba/cuda/tests/cudapy/test_debuginfo.py](numba/cuda/tests/cudapy/test_debuginfo.py)
- [numba/cuda/tests/cudapy/test_lineinfo.py](numba/cuda/tests/cudapy/test_lineinfo.py)
- [numba/misc/cmdlang.gdb](numba/misc/cmdlang.gdb)
- [numba/misc/gdb_hook.py](numba/misc/gdb_hook.py)
- [numba/misc/gdb_print_extension.py](numba/misc/gdb_print_extension.py)
- [numba/misc/llvm_pass_timings.py](numba/misc/llvm_pass_timings.py)
- [numba/misc/numba_entry.py](numba/misc/numba_entry.py)
- [numba/misc/numba_gdbinfo.py](numba/misc/numba_gdbinfo.py)
- [numba/misc/numba_sysinfo.py](numba/misc/numba_sysinfo.py)
- [numba/np/ufunc/array_exprs.py](numba/np/ufunc/array_exprs.py)
- [numba/tests/doc_examples/test_llvm_pass_timings.py](numba/tests/doc_examples/test_llvm_pass_timings.py)
- [numba/tests/gdb/test_break_on_symbol.py](numba/tests/gdb/test_break_on_symbol.py)
- [numba/tests/gdb/test_break_on_symbol_version.py](numba/tests/gdb/test_break_on_symbol_version.py)
- [numba/tests/gdb/test_pretty_print.py](numba/tests/gdb/test_pretty_print.py)
- [numba/tests/gdb_support.py](numba/tests/gdb_support.py)
- [numba/tests/test_buffer_protocol.py](numba/tests/test_buffer_protocol.py)
- [numba/tests/test_cli.py](numba/tests/test_cli.py)
- [numba/tests/test_debug.py](numba/tests/test_debug.py)
- [numba/tests/test_debuginfo.py](numba/tests/test_debuginfo.py)
- [numba/tests/test_gdb_dwarf.py](numba/tests/test_gdb_dwarf.py)
- [numba/tests/test_jitmethod.py](numba/tests/test_jitmethod.py)
- [numba/tests/test_llvm_pass_timings.py](numba/tests/test_llvm_pass_timings.py)
- [numba/tests/test_numpyadapt.py](numba/tests/test_numpyadapt.py)
- [numba/tests/test_profiler.py](numba/tests/test_profiler.py)
- [numba/tests/test_refop_pruning.py](numba/tests/test_refop_pruning.py)
- [numba/tests/test_sys_monitoring.py](numba/tests/test_sys_monitoring.py)
- [numba/tests/test_sysinfo.py](numba/tests/test_sysinfo.py)
- [numba/tests/test_warnings.py](numba/tests/test_warnings.py)

</details>



## Purpose and Scope

This document describes Numba's debugging and inspection capabilities for examining compiled code at various stages of compilation. These tools allow developers to inspect Numba IR, LLVM IR, native assembly, control flow graphs, and type annotations for both CPU and CUDA compiled functions. It also covers integration with system-level tools like GDB, profilers, and hardware-specific monitors.

---

## Inspection Architecture Overview

Numba provides multiple inspection methods that expose different representations of compiled code. The inspection system differs between CPU and CUDA targets due to their distinct compilation pipelines.

```mermaid
graph TB
    subgraph "CPU_Target"
        CPUFunc["@jit Function"]
        CPUDisp["Dispatcher"]
        CPULLVM["LLVM IR"]
        CPUAsm["Native Assembly"]
        CPUCFG["_CFG"]
        CPUTypes["Type Annotations"]
    end
    
    subgraph "CUDA_Target"
        CUDAFunc["@cuda.jit Kernel"]
        CUDADisp["CUDADispatcher"]
        CUDALLVM["LLVM IR"]
        PTX["PTX Assembly"]
        SASS["SASS Disassembly"]
        SASSCFG["SASS CFG"]
        CUDATypes["Type Annotations"]
    end
    
    CPUFunc --> CPUDisp
    CPUDisp --> CPULLVM
    CPUDisp --> CPUAsm
    CPUDisp --> CPUCFG
    CPUDisp --> CPUTypes
    
    CUDAFunc --> CUDADisp
    CUDADisp --> CUDALLVM
    CUDADisp --> PTX
    CUDADisp --> SASS
    CUDADisp --> SASSCFG
    CUDADisp --> CUDATypes
```

**Sources:** [numba/core/codegen.py:83-91](), [numba/tests/test_debug.py:57-110](), [numba/cuda/tests/cudapy/test_debug.py:36-49]()

---

## CPU Dispatcher Inspection Methods

The `Dispatcher` class provides inspection methods for JIT-compiled functions targeting the CPU. These methods are accessible on any `@jit` or `@njit` decorated function after compilation.

### Method Reference

| Method | Returns | Description |
|--------|---------|-------------|
| `inspect_llvm(signature=None)` | `str` or `dict` | LLVM IR for compiled overloads. |
| `inspect_asm(signature=None)` | `str` or `dict` | Native assembly code. |
| `inspect_cfg(signature=None)` | `_CFG` object | Control flow graph visualization using `llvmlite.binding.get_function_cfg`. [numba/core/codegen.py:91-96]() |
| `inspect_types(signature=None)` | `None` | Type-annotated source code printed to stdout. |

### Inspection via Environment Variables

Numba can be configured to dump internal representations automatically during compilation using `numba.core.config` variables (often set via environment variables).

| Variable | Config Attribute | Effect |
|----------|------------------|--------|
| `NUMBA_DUMP_BYTECODE` | `DUMP_BYTECODE` | Dumps Python bytecode [numba/tests/test_debug.py:127-129]() |
| `NUMBA_DUMP_IR` | `DUMP_IR` | Dumps Numba IR [numba/tests/test_debug.py:132-134]() |
| `NUMBA_DUMP_LLVM` | `DUMP_LLVM` | Dumps unoptimized LLVM [numba/tests/test_debug.py:142-144]() |
| `NUMBA_DUMP_OPTIMIZED` | `DUMP_OPTIMIZED` | Dumps optimized LLVM [numba/tests/test_debug.py:152-154]() |
| `NUMBA_DUMP_ASSEMBLY` | `DUMP_ASSEMBLY` | Dumps machine code [numba/tests/test_debug.py:157-159]() |

**Sources:** [numba/tests/test_debug.py:124-160]()

---

## GDB Integration and DWARF Support

Numba supports generating DWARF debug information, allowing standard debuggers like `gdb` to step through JIT-compiled code, inspect variables, and set breakpoints.

### Debug Information Generation
When `debug=True` is passed to the JIT decorator, the `BaseLower` class initializes a `DIBuilder` (or `debuginfo.DIBuilder`). This builder emits DWARF metadata into the LLVM module, including file paths, line numbers, and variable locations.

*   **Subprogram Marking**: `BaseLower.pre_lower` calls `debuginfo.mark_subprogram` to associate the LLVM function with source metadata [numba/core/lowering.py:127-131]().
*   **Inlining Control**: When full debug info is enabled, Numba automatically adds the `noinline` attribute to functions (unless marked `alwaysinline`) to ensure a better debugging experience [numba/core/lowering.py:133-140]().
*   **Variable Tracking**: The `DIBuilder.mark_variable` method maps LLVM `alloca` values to Python variable names using `DILocalVariable` metadata [numba/core/debuginfo.py:30-34]().

### GDB Interaction Flow

```mermaid
graph TD
    subgraph "Numba_Compilation_Space"
        JIT["@jit(debug=True)"]
        LOWER["BaseLower"]
        DIB["DIBuilder"]
        DWARF["DWARF Metadata"]
    end

    subgraph "GDB_Entity_Space"
        GDB_BIN["config.GDB_BINARY"]
        HOOK["numba.misc.gdb_hook"]
        PRINT_EXT["numba.misc.gdb_print_extension"]
        PRINTER["NumbaArrayPrinter"]
    end

    JIT --> LOWER
    LOWER --> DIB
    DIB --> DWARF
    DWARF --> GDB_BIN
    GDB_BIN --> HOOK
    HOOK --> PRINT_EXT
    PRINT_EXT --> PRINTER
```

**Sources:** [numba/core/lowering.py:59-72](), [numba/core/debuginfo.py:86-104](), [numba/tests/test_debuginfo.py:170-182]()

### Numba Array Pretty Printer
Numba includes a GDB extension that allows GDB to display Numba-allocated NumPy arrays in a human-readable format. It uses the `NumbaArrayPrinter` class to reconstruct the array view by reading memory from the inferior process using the data model defined in `numba.core.datamodel`.

**Sources:** [numba/core/debuginfo.py:185-201](), [numba/tests/test_debuginfo.py:183-213]()

---

## Profiling and System Monitoring

### CPython Profiler Integration
Numba integrates with `cProfile` and `profile` modules. Compiled functions appear in profile statistics as regular Python functions.

### System Monitoring (Python 3.12+)
On Python 3.12 and later, Numba supports `sys.monitoring`. The `Dispatcher` can trigger events such as `PY_START` and `PY_RETURN` when compiled code is executed.

*   **Event Handling**: Numba maps its execution to `sys.monitoring.events` such as `PY_START` and `PY_RETURN` [numba/tests/test_sys_monitoring.py:33-39]().
*   **Dispatcher Support**: The dispatcher can be configured to notify the monitoring system, allowing tools to capture call counts and execution times for JIT-ed functions [numba/tests/test_sys_monitoring.py:103-115]().

**Sources:** [numba/tests/test_sys_monitoring.py:48-78](), [numba/tests/test_sys_monitoring.py:128-143]()

---

## System Information Tooling

Numba provides a comprehensive system information utility to aid in remote debugging and bug reporting.

### `numba -s` (sysinfo)
The command `python -m numba -s` invokes `numba.misc.numba_sysinfo.get_sysinfo()`. This tool collects:
- **Hardware**: CPU Name, Core Count, and SIMD features [numba/misc/numba_sysinfo.py:37-40]().
- **OS**: Platform name, release, and memory totals (via `psutil` if available) [numba/misc/numba_sysinfo.py:44-48]().
- **CUDA**: Driver and Runtime versions, and device initialization status [numba/misc/numba_sysinfo.py:58-67]().
- **Environment**: All `NUMBA_` prefixed environment variables currently set [numba/misc/numba_sysinfo.py:83]().

**Sources:** [numba/misc/numba_sysinfo.py:101-180](), [numba/misc/numba_sysinfo.py:181-192]()

---

## Error and Warning Management

Numba uses a specialized warning system to alert users of performance regressions or deprecations.

### Performance Warnings
The `NumbaPerformanceWarning` is issued when Numba's optimizations (like parallelization) fail to apply. Users can disable these using the `NUMBA_DISABLE_PERFORMANCE_WARNINGS` environment variable [numba/tests/test_warnings.py:136-137]().

### Warnings Fixer
The `numba.core.errors.WarningsFixer` class is used to capture and deduplicate warnings during the compilation pipeline, ensuring that the same warning isn't issued multiple times for a single compilation unit [numba/tests/test_warnings.py:85-94]().

**Sources:** [numba/tests/test_warnings.py:9-15](), [numba/tests/test_warnings.py:105-133]()

---

## Summary of Debugging Commands

| Task | Command / Method |
|------|------------------|
| Check System Config | `python -m numba -s` |
| Check GDB Status | `python -m numba -g` |
| Disable JIT for Debugging | `NUMBA_DISABLE_JIT=1` [numba/tests/test_debug.py:192]() |
| Inspect LLVM IR | `func.inspect_llvm()` |
| Inspect Assembly | `func.inspect_asm()` |
| Inspect Types | `func.inspect_types()` |

**Sources:** [numba/tests/test_debug.py:186-207](), [numba/misc/numba_sysinfo.py:29-30]()

---

# Page: Error Handling and Warnings

# Error Handling and Warnings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/cuda/fastmath.rst](docs/source/cuda/fastmath.rst)
- [docs/source/developer/architecture.rst](docs/source/developer/architecture.rst)
- [docs/source/developer/generators.rst](docs/source/developer/generators.rst)
- [docs/source/developer/rewrites.rst](docs/source/developer/rewrites.rst)
- [docs/source/glossary.rst](docs/source/glossary.rst)
- [docs/source/reference/aot-compilation.rst](docs/source/reference/aot-compilation.rst)
- [docs/source/release/0.59.0-notes.rst](docs/source/release/0.59.0-notes.rst)
- [docs/source/user/jit.rst](docs/source/user/jit.rst)
- [docs/source/user/performance-tips.rst](docs/source/user/performance-tips.rst)
- [docs/source/user/pycc.rst](docs/source/user/pycc.rst)
- [docs/source/user/troubleshoot.rst](docs/source/user/troubleshoot.rst)
- [numba/core/callconv.py](numba/core/callconv.py)
- [numba/core/errors.py](numba/core/errors.py)
- [numba/core/pylowering.py](numba/core/pylowering.py)
- [numba/core/pythonapi.py](numba/core/pythonapi.py)
- [numba/core/serialize.py](numba/core/serialize.py)
- [numba/core/target_extension.py](numba/core/target_extension.py)
- [numba/core/typing/context.py](numba/core/typing/context.py)
- [numba/cuda/initialize.py](numba/cuda/initialize.py)
- [numba/cuda/tests/cudapy/test_overload.py](numba/cuda/tests/cudapy/test_overload.py)
- [numba/tests/test_errorhandling.py](numba/tests/test_errorhandling.py)
- [numba/tests/test_exceptions.py](numba/tests/test_exceptions.py)
- [numba/tests/test_fastmath.py](numba/tests/test_fastmath.py)
- [numba/tests/test_object_mode.py](numba/tests/test_object_mode.py)
- [numba/tests/test_target_extension.py](numba/tests/test_target_extension.py)

</details>



This page documents Numba's error handling and warning systems, detailing the implementation of custom exception classes, warning categories, and the mechanisms for diagnosing compilation and runtime issues. It covers the core infrastructure used across all targets, as well as specific behaviors for managing the compilation pipeline and runtime exceptions.

For information about debugging tools and inspection capabilities, see [7.2](). For general configuration options, see [7.1]().

---

## Overview

Numba provides a multi-layered error handling system that distinguishes between bytecode analysis errors, type inference failures, and lowering/code generation issues. The system is designed to provide informative tracebacks that bridge the gap between Python source code and the Numba IR/LLVM representation.

Key components include:
- **Custom Exception Hierarchy**: Specialized classes for different compilation phases (e.g., `TypingError`, `LoweringError`).
- **Warning System**: Categories for performance, deprecation, and configuration issues.
- **Resolution Failures**: A sophisticated reporting mechanism for function overload resolution failures.
- **Calling Convention Status**: A system for propagating errors from native compiled code back to the Python interpreter.
- **Color Formatting**: Terminal-aware highlighting for error messages to improve readability.

---

## Error Class Hierarchy

Numba defines a rich set of exceptions in `numba.core.errors` to categorize failures throughout the pipeline.

```mermaid
graph TD
    subgraph "Python_Built-ins"
        Exception["Exception"]
        Warning["Warning"]
    end

    subgraph "Numba_Core_Errors"
        NumbaError["NumbaError"]
        CompilerError["CompilerError"]
        TypingError["TypingError"]
        LoweringError["LoweringError"]
        UnsupportedError["UnsupportedError"]
        InternalError["InternalError"]
        ConstantInferenceError["ConstantInferenceError"]
    end

    subgraph "Numba_Core_Warnings"
        NumbaWarning["NumbaWarning"]
        PerfWarning["NumbaPerformanceWarning"]
        DepWarning["NumbaDeprecationWarning"]
        SafetyWarning["NumbaParallelSafetyWarning"]
        ExperimentalWarning["NumbaExperimentalFeatureWarning"]
    end

    Exception --> NumbaError
    NumbaError --> CompilerError
    CompilerError --> TypingError
    CompilerError --> LoweringError
    CompilerError --> UnsupportedError
    CompilerError --> ConstantInferenceError
    NumbaError --> InternalError

    Warning --> NumbaWarning
    NumbaWarning --> PerfWarning
    NumbaWarning --> DepWarning
    NumbaWarning --> SafetyWarning
    NumbaWarning --> ExperimentalWarning
```

**Numba Error and Warning Hierarchy**: Core entities defined in `numba/core/errors.py`.

Sources: [numba/core/errors.py:16-60]()

---

## Warning Categories and Suppression

Numba uses the standard Python `warnings` module but defines specialized categories to help users distinguish between different types of feedback.

### Key Warning Categories

| Category | Description | Source |
| :--- | :--- | :--- |
| `NumbaPerformanceWarning` | Issued when an operation might be slower than expected (e.g., object mode fallback). | [numba/core/errors.py:98-102]() |
| `NumbaDeprecationWarning` | Used for features scheduled for removal. | [numba/core/errors.py:105-108]() |
| `NumbaParallelSafetyWarning` | Warns about potential race conditions or non-parallelizable loops in `prange`. | [numba/core/errors.py:117-121]() |
| `NumbaTypeSafetyWarning` | Warns about unsafe casting operations. | [numba/core/errors.py:124-128]() |
| `NumbaPedanticWarning` | High-level warnings about coding patterns that may lead to issues. | [numba/core/errors.py:142-148]() |
| `NumbaIRAssumptionWarning` | Reports violations of internal IR assumptions. | [numba/core/errors.py:150-154]() |

Sources: [numba/core/errors.py:98-166]()

---

## Runtime Error Propagation

When a Numba-compiled function encounters an error at runtime (e.g., `IndexError` or a user-raised `Exception`), it must communicate this back to the Python interpreter. This is handled by the calling convention and the `Status` structure.

### Native Status and Return Codes
The `numba.core.callconv` module defines the return codes used by native functions to signal success or specific error states.

| Constant | Value | Meaning |
| :--- | :--- | :--- |
| `RETCODE_OK` | 0 | Function returned successfully. |
| `RETCODE_EXC` | -1 | A Python exception is already set. |
| `RETCODE_NONE` | -2 | Function returned `None`. |
| `RETCODE_STOPIT` | -3 | `StopIteration` raised (generators). |
| `RETCODE_USEREXC` | 1 | A user-defined exception was raised. |

Sources: [numba/core/callconv.py:47-55]()

### Error Handling in Native Code
The `BaseCallConv.raise_error` method generates LLVM code to check the `Status` and call the appropriate `PythonAPI` functions to set the Python error state.

```mermaid
graph TD
    NativeCall["Native Function Call"] --> CheckStatus["Check Status.code"]
    CheckStatus -->|RETCODE_OK| Success["Continue"]
    CheckStatus -->|RETCODE_USEREXC| Unpack["unpack_exception()"]
    Unpack --> RaiseObj["pyapi.raise_object()"]
    CheckStatus -->|RETCODE_STOPIT| StopIt["pyapi.err_set_none(PyExc_StopIteration)"]
    CheckStatus -->|RETCODE_EXC| PyExc["Python Exception Already Set"]
    
    subgraph "PythonAPI_Interaction"
        RaiseObj
        StopIt
        SysErr["pyapi.err_set_string(PyExc_SystemError, ...)"]
    end
    
    CheckStatus -->|Unknown| SysErr
```

**Exception Propagation Flow**: Logic implemented in `BaseCallConv.raise_error`.

Sources: [numba/core/callconv.py:19-36](), [numba/core/callconv.py:122-150]()

---

## Compilation Error Diagnosis

### Typing Failures
`TypingError` is the most common compilation failure, occurring when `NopythonTypeInference` cannot resolve types.
- **Unification Failures**: Occur when a variable has conflicting types across different control flow paths (e.g., returning an `int` in one branch and a `tuple` in another). [docs/source/user/troubleshoot.rst:115-163]()
- **Unsupported NumPy Functions**: Numba identifies implemented NumPy functions via templates; missing implementations trigger a `TypingError`. [numba/tests/test_errorhandling.py:49-59]()
- **Untyped Lists**: Empty lists must have their type inferable from subsequent operations (like `.append()`). [docs/source/user/troubleshoot.rst:166-200]()

### Object Mode Fallback
In older Numba versions, failure to compile in `nopython` mode triggered an automatic fallback to `object mode`. This now generally requires explicit configuration or results in a `NumbaPerformanceWarning` if allowed. `PyLower` handles the lowering of IR to `PythonAPI` calls for object mode.

Sources: [numba/core/pylowering.py:79-185](), [numba/tests/test_object_mode.py:136-164]()

---

## Implementation Details

### Color Schemes and Highlighting
Numba uses `colorama` to provide syntax highlighting in error messages. This is managed by the `_ColorScheme` abstract base class and the `termcolor()` factory function.

- **`NUMBA_DISABLE_ERROR_MESSAGE_HIGHLIGHTING`**: This environment variable disables colors, which is recommended for CI systems. [numba/core/errors.py:243-245]()
- **`termcolor()`**: Returns a `NOPColorScheme` if colors are disabled or `colorama` is missing. [numba/core/errors.py:272-276]()

### Exception Serialization
User-defined exceptions must be serialized to be passed between native code and the Python runtime. This uses `numba.core.serialize` and `cloudpickle`.
- **`runtime_build_excinfo_struct`**: Reconstructs exception information at runtime. [numba/core/serialize.py:64-73]()
- **`ReduceMixin`**: A mixin for objects that require custom serialization via `NumbaPickler`. [numba/core/serialize.py:207-231]()

### Type Inference Caching
To improve performance during complex type inference, Numba maintains a `CallStack` with a `_fail_cache`.
- **`CallStack.lookup_resolve_cache`**: Checks if a specific function resolution has failed previously to avoid redundant work. [numba/core/typing/context.py:122-146]()
- **`_ResolveCache`**: Stores the status of a resolution attempt (e.g., "error", "failed"). [numba/core/typing/context.py:149-181]()

Sources: [numba/core/errors.py:170-220](), [numba/core/serialize.py:1-61](), [numba/core/typing/context.py:43-94]()

---

## Diagnostic Environment Variables

| Variable | Description |
| :--- | :--- |
| `NUMBA_DEVELOPER_MODE` | Enables more verbose error reporting and internal assertions. |
| `NUMBA_DISABLE_ERROR_MESSAGE_HIGHLIGHTING` | Disables ANSI colors in error messages. [numba/core/errors.py:243-244]() |
| `NUMBA_DUMP_CFG` | Dumps the control flow graph during compilation. [docs/source/developer/architecture.rst:126-127]() |
| `DISABLE_TYPEINFER_FAIL_CACHE` | Disables the internal cache for failed type inference attempts. [numba/core/typing/context.py:77-78]() |

Sources: [numba/core/errors.py:243-244](), [numba/core/typing/context.py:77-78](), [docs/source/developer/architecture.rst:126-127]()

---

# Page: Extension and Integration APIs

# Extension and Integration APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/developer/literal.rst](docs/source/developer/literal.rst)
- [docs/source/extending/entrypoints.rst](docs/source/extending/entrypoints.rst)
- [numba/core/ccallback.py](numba/core/ccallback.py)
- [numba/core/entrypoints.py](numba/core/entrypoints.py)
- [numba/core/extending.py](numba/core/extending.py)
- [numba/core/types/functions.py](numba/core/types/functions.py)
- [numba/core/typing/templates.py](numba/core/typing/templates.py)
- [numba/core/utils.py](numba/core/utils.py)
- [numba/extending.py](numba/extending.py)
- [numba/tests/doc_examples/test_literally_usage.py](numba/tests/doc_examples/test_literally_usage.py)
- [numba/tests/test_entrypoints.py](numba/tests/test_entrypoints.py)
- [numba/tests/test_extending.py](numba/tests/test_extending.py)
- [numba/tests/test_function_type.py](numba/tests/test_function_type.py)
- [numba/tests/test_literal_dispatch.py](numba/tests/test_literal_dispatch.py)

</details>



Numba provides a comprehensive set of APIs to extend its core compilation capabilities. These APIs allow developers to integrate third-party libraries, define how custom Python types are represented in LLVM, and provide optimized implementations for existing Python functions.

## High-Level Extension API

The high-level extension API is primarily centered around decorators that allow Numba to recognize and compile external functions or custom types. The most common tool is the `@overload` decorator, which allows you to provide a Numba-compatible implementation for a function that Numba does not natively support.

### Key Components
*   **`@overload`**: Registers a Numba implementation for a specific Python function. The decorated function (the "typer") receives the Numba types of the arguments and returns a callable (the "implementation") that defines the logic in a way Numba can compile [numba/core/extending.py:63-145]().
*   **`@intrinsic`**: Provides a way to write lower-level LLVM IR generation logic for a function, granting access to the `builder` and `context` [numba/tests/test_extending.py:44-45]().
*   **`@register_jitable`**: Marks a helper function as "jitable," allowing it to be called from both Python and other JIT-compiled functions. It is essentially a wrapper for `@overload` [numba/core/extending.py:148-178]().
*   **`literally`**: A mechanism to force the compiler to treat an argument as a literal value (e.g., a specific integer or string) rather than just a type, enabling specialization based on values [docs/source/developer/literal.rst:10-13](). This is supported by `SentryLiteralArgs` for validation [numba/tests/test_literal_dispatch.py:10-12]().

### Extension Mapping: Code to Logic
The following diagram illustrates how the `@overload` system bridges Python function calls to Numba-specific implementations.

**Overload Dispatch System**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCall["User calls my_func(x)"]
        TypeInference["Numba determines argument types"]
        ImplementationSelection["Numba selects matching implementation"]
    end

    subgraph "Code Entity Space"
        Dispatcher["Dispatcher (numba.core.dispatcher)"]
        OverloadDec["@overload(my_func)"]
        TyperFunc["overload_my_func(x_type)"]
        ImplFunc["my_func_impl(x)"]
    end

    UserCall --> Dispatcher
    Dispatcher --> OverloadDec
    OverloadDec --> TyperFunc
    TyperFunc -- "returns" --> ImplFunc
    ImplementationSelection -.-> ImplFunc
```
**Sources:** [numba/core/extending.py:63-145](), [numba/tests/test_extending.py:221-264]()

For details, see [High-Level Extension API](#8.1).

## JIT Classes

The `@jitclass` decorator allows for the compilation of entire Python classes. This is useful for creating data structures that can be passed efficiently between JIT-compiled functions without the overhead of Python object boxing and unboxing.

*   **Type Specification**: A jitclass requires a specification of the types for all data members to define the memory layout [numba/tests/test_entrypoints.py:137-142]().
*   **Methods**: Methods within the class are automatically compiled into nopython mode.
*   **Boxing/Unboxing**: Numba manages the transition between Python objects and native `StructModel` representations [numba/tests/test_entrypoints.py:144-166]().

For details, see [JIT Classes](#8.2).

## C Callbacks and AOT Compilation

Numba provides tools for integrating with external C environments and for compiling code ahead-of-time (AOT) to avoid JIT overhead during application startup.

*   **`cfunc`**: Creates a C-compatible callback function from a Python function. This is frequently used to pass Numba-compiled logic to external C/C++ libraries that expect function pointers [numba/tests/test_function_type.py:30-36]().
*   **`pycc`**: A tool for AOT compilation that packages Numba-compiled functions into a standard shared library (extension module).
*   **`WrapperAddressProtocol` (WAP)**: An interface for objects that can provide a C function pointer for use in Numba-compiled code [numba/tests/test_function_type.py:69-82]().

### C-Integration Workflow
The diagram below shows how Numba entities translate into C-compatible interfaces.

**C-Callback and AOT Entity Mapping**
```mermaid
graph LR
    subgraph "Python / Numba Space"
        PyFunc["Python Function"]
        CFuncDec["@cfunc(sig)"]
        Signature["numba.core.typing.templates.Signature"]
    end

    subgraph "Native / C Space"
        CPtr["_wrapper_address (C Pointer)"]
        SharedLib["Extension Module (.so / .pyd)"]
        ExternalLib["External C Library"]
    end

    PyFunc --> CFuncDec
    Signature --> CFuncDec
    CFuncDec -- "provides" --> CPtr
    CPtr -- "consumed by" --> ExternalLib
    PyFunc -- "pycc" --> SharedLib
```
**Sources:** [numba/tests/test_function_type.py:30-82](), [numba/core/typing/templates.py:27-43]()

For details, see [C Callbacks and AOT Compilation](#8.3).

## Low-Level Type Extension

For advanced users, Numba provides a low-level API to define how custom Python objects are represented in the Numba type system and how they are lowered to LLVM values.

| API Entity | Role | File Reference |
| :--- | :--- | :--- |
| `typeof_impl` | Maps a Python object/class to a Numba `Type` | [numba/core/extending.py:12]() |
| `register_model` | Associates a Numba `Type` with a data model (LLVM representation) | [numba/core/extending.py:19]() |
| `unbox` | Defines how to convert a Python object to a native value | [numba/core/extending.py:20]() |
| `box` | Defines how to convert a native value back to a Python object | [numba/core/extending.py:20]() |
| `lower_builtin` | Defines the LLVM lowering for a specific function/operation | [numba/core/extending.py:15-16]() |
| `lower_cast` | Defines how to convert between two Numba types at the LLVM level | [numba/tests/test_extending.py:95-96]() |

### Extension Discovery
Numba supports automatic discovery of extensions via `setuptools` entry points. The `numba_extensions` group allows third-party packages to register an `init` function that Numba calls before the first compilation [numba/core/entrypoints.py:11-47]().

**Sources:** [numba/core/extending.py:1-22](), [numba/tests/test_extending.py:31-50](), [docs/source/extending/entrypoints.rst:26-40]()

---

# Page: High-Level Extension API

# High-Level Extension API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/developer/literal.rst](docs/source/developer/literal.rst)
- [docs/source/extending/entrypoints.rst](docs/source/extending/entrypoints.rst)
- [docs/source/extending/index.rst](docs/source/extending/index.rst)
- [docs/source/extending/interval-example.rst](docs/source/extending/interval-example.rst)
- [docs/source/extending/low-level.rst](docs/source/extending/low-level.rst)
- [docs/source/extending/mynorm.py](docs/source/extending/mynorm.py)
- [docs/source/extending/overloading-guide.rst](docs/source/extending/overloading-guide.rst)
- [docs/source/extending/template.py](docs/source/extending/template.py)
- [docs/source/reference/types.rst](docs/source/reference/types.rst)
- [docs/source/user/jitclass.rst](docs/source/user/jitclass.rst)
- [numba/core/ccallback.py](numba/core/ccallback.py)
- [numba/core/entrypoints.py](numba/core/entrypoints.py)
- [numba/core/extending.py](numba/core/extending.py)
- [numba/core/types/functions.py](numba/core/types/functions.py)
- [numba/core/typing/__init__.py](numba/core/typing/__init__.py)
- [numba/core/typing/asnumbatype.py](numba/core/typing/asnumbatype.py)
- [numba/core/typing/templates.py](numba/core/typing/templates.py)
- [numba/core/utils.py](numba/core/utils.py)
- [numba/experimental/jitclass/decorators.py](numba/experimental/jitclass/decorators.py)
- [numba/extending.py](numba/extending.py)
- [numba/tests/doc_examples/test_interval_example.py](numba/tests/doc_examples/test_interval_example.py)
- [numba/tests/doc_examples/test_jitclass.py](numba/tests/doc_examples/test_jitclass.py)
- [numba/tests/doc_examples/test_literally_usage.py](numba/tests/doc_examples/test_literally_usage.py)
- [numba/tests/npyufunc/test_errors.py](numba/tests/npyufunc/test_errors.py)
- [numba/tests/test_asnumbatype.py](numba/tests/test_asnumbatype.py)
- [numba/tests/test_entrypoints.py](numba/tests/test_entrypoints.py)
- [numba/tests/test_extending.py](numba/tests/test_extending.py)
- [numba/tests/test_function_type.py](numba/tests/test_function_type.py)
- [numba/tests/test_literal_dispatch.py](numba/tests/test_literal_dispatch.py)

</details>



The High-Level Extension API provides decorators and utilities to extend Numba's type system and compiler behavior without needing to understand the internal details of the compilation pipeline or LLVM. It allows developers to add support for new types, implement Python functions for nopython mode, and create intrinsic operations.

## Overloading Functions

The `@overload` decorator is the primary mechanism for providing Numba-compatible implementations of existing Python functions (e.g., from NumPy or SciPy) that the user does not control [docs/source/extending/overloading-guide.rst:9-21]().

### Mechanism and Implementation
When Numba's type inference engine encounters a call to a function decorated with `@overload`, it calls the decorated "typer" function with the Numba types of the arguments [numba/core/extending.py:74-77](). The typer function must return a Python function (the "implementation") that will be compiled and substituted for the original call [numba/core/extending.py:79-87]().

**Key Features:**
- **Strictness:** Controlled by the `strict` argument (default `True`), ensuring the implementation signature matches the original [numba/core/extending.py:92-95]().
- **Inlining:** The `inline` argument allows forcing or preventing the inlining of the implementation into the caller [numba/core/extending.py:102-115]().
- **Literal Dispatch:** The `prefer_literal` flag allows the overload to specialize based on constant values passed to the function [numba/core/extending.py:117-121]().
- **JIT Options:** Users can pass compiler options (e.g., `nopython=True`) via the `jit_options` dictionary [numba/core/extending.py:129-132]().

**Overload Data Flow**
This diagram shows how a call to an external library function is resolved to a Numba implementation.

| Entity | Role in Codebase |
| :--- | :--- |
| `overload` | Decorator in `numba/core/extending.py` [numba/core/extending.py:63]() |
| `make_overload_template` | Factory creating typing templates in `numba/core/typing/templates.py` [numba/core/extending.py:138]() |
| `infer_global` | Registers the template in the typing context [numba/core/extending.py:142]() |

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCode["User JIT Function"]
        ExternalFunc["External Function (e.g. np.where)"]
        ImplFunc["Numba Implementation"]
    end

    subgraph "Code Entity Space"
        A["ir.Expr (op='call')"]
        B["templates.CallableTemplate"]
        C["extending.overload"]
        D["typing.Context.resolve_function_type"]
    end

    UserCode -- "calls" --> ExternalFunc
    ExternalFunc -- "registered via" --> C
    C -- "creates" --> B
    A -- "lookup" --> D
    D -- "matches" --> B
    B -- "returns" --> ImplFunc
```
Sources: [numba/core/extending.py:63-145](), [numba/core/typing/templates.py:127-142](), [numba/tests/test_extending.py:221-264]()

## Intrinsics and Low-Level Access

The `@intrinsic` decorator allows developers to write functions that emit LLVM IR directly or access the low-level `context` and `builder` objects. This is used when an operation cannot be expressed in pure Python.

- **Signature:** An intrinsic returns a tuple of `(signature, codegen_function)` [numba/core/extending.py:302-310]().
- **Codegen:** The `codegen_function` receives the `context` (BaseContext), `builder` (llvmlite.ir.IRBuilder), `signature` (Signature), and the LLVM values of the arguments [numba/tests/test_extending.py:328-335]().
- **Internal Representation:** Intrinsics are wrapped in `_Intrinsic` objects [numba/extending.py:3]().

Sources: [numba/core/extending.py:287-321](), [numba/tests/test_extending.py:324-340](), [numba/extending.py:3]()

## Type System Integration

Extending the type system involves defining how Python objects map to Numba types and how those types are represented in memory.

### Key Decorators and Functions
| Function/Decorator | Purpose | File Reference |
| :--- | :--- | :--- |
| `@typeof_impl.register` | Maps a Python class to a Numba `Type` | [numba/tests/test_extending.py:90]() |
| `as_numba_type` | Converts Python type annotations to Numba types | [numba/core/typing/asnumbatype.py:20]() |
| `register_model` | Associates a Numba `Type` with a `DataModel` (memory layout) | [numba/tests/test_extending.py:107]() |
| `@unbox` | Defines how to convert a Python object to a native value | [numba/tests/test_extending.py:110]() |
| `@box` | Defines how to convert a native value back to a Python object | [numba/core/extending.py:20]() |

**Type Registration Flow**
This diagram bridges the gap between a Python object and its representation in the Numba IR.

```mermaid
graph LR
    subgraph "Natural Language Space"
        PyObj["Python Object"]
        NativeVal["Native/LLVM Value"]
    end

    subgraph "Code Entity Space"
        T["typeof_impl"]
        M["datamodel.models"]
        U["pythonapi.unbox"]
        B["pythonapi.box"]
        ANT["asnumbatype.as_numba_type"]
    end

    PyObj -- "Inferred by" --> T
    PyObj -- "Annotation lookup" --> ANT
    T -- "Produces" --> NumbaType["types.Type"]
    ANT -- "Produces" --> NumbaType
    NumbaType -- "Memory layout via" --> M
    PyObj -- "Compiled via" --> U
    U -- "Produces" --> NativeVal
    NativeVal -- "Returned via" --> B
    B -- "Produces" --> PyObj
```
Sources: [numba/tests/test_extending.py:74-113](), [numba/core/extending.py:12-20](), [numba/core/typing/asnumbatype.py:20-50]()

## Attribute and Method Overloading

Numba allows adding attributes and methods to existing types using `@overload_attribute` and `@overload_method`.

- **`@overload_attribute(Type, "attr")`**: Implements a getter for an attribute. The decorated function should return a function that takes only the instance [numba/core/extending.py:180-194]().
- **`@overload_method(Type, "meth")`**: Implements a method. The decorated function receives the Numba types of the instance and arguments [numba/core/extending.py:203-214]().
- **`@overload_classmethod(Type, "meth")`**: Similar to `overload_method` but for class methods [numba/tests/test_extending.py:49-50]().

Sources: [numba/core/extending.py:180-214](), [numba/tests/test_extending.py:37-50]()

## Literal Values and `literally`

The `literally` function and the `SentryLiteralArgs` utility allow overloads to require that certain arguments be compile-time constants (Literals).

- **`literally(x)`**: A special marker used inside a JIT function to force Numba to re-dispatch the current function with a `Literal` type for `x` [numba/tests/test_literal_dispatch.py:13-20]().
- **`SentryLiteralArgs`**: Used inside an `@overload` typer to verify that arguments are literal. If not, it can be used to trigger the re-dispatch mechanism [numba/tests/test_literal_dispatch.py:11-13]().
- **Literal Dispatch Flow**: When `literally(x)` is called, the compiler raises a `LiteralTypingError` if the value cannot be made literal, or triggers a re-compilation with the constant value embedded in the type [numba/tests/test_literal_dispatch.py:114-117]().

Sources: [numba/tests/test_literal_dispatch.py:1-20](), [numba/core/extending.py:68-70](), [numba/tests/test_literal_dispatch.py:114-117]()

---

# Page: JIT Classes

# JIT Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/extending/index.rst](docs/source/extending/index.rst)
- [docs/source/extending/interval-example.rst](docs/source/extending/interval-example.rst)
- [docs/source/extending/low-level.rst](docs/source/extending/low-level.rst)
- [docs/source/reference/types.rst](docs/source/reference/types.rst)
- [docs/source/user/jitclass.rst](docs/source/user/jitclass.rst)
- [numba/core/typing/__init__.py](numba/core/typing/__init__.py)
- [numba/core/typing/asnumbatype.py](numba/core/typing/asnumbatype.py)
- [numba/experimental/jitclass/__init__.py](numba/experimental/jitclass/__init__.py)
- [numba/experimental/jitclass/base.py](numba/experimental/jitclass/base.py)
- [numba/experimental/jitclass/boxing.py](numba/experimental/jitclass/boxing.py)
- [numba/experimental/jitclass/decorators.py](numba/experimental/jitclass/decorators.py)
- [numba/experimental/jitclass/overloads.py](numba/experimental/jitclass/overloads.py)
- [numba/tests/doc_examples/test_interval_example.py](numba/tests/doc_examples/test_interval_example.py)
- [numba/tests/doc_examples/test_jitclass.py](numba/tests/doc_examples/test_jitclass.py)
- [numba/tests/npyufunc/test_errors.py](numba/tests/npyufunc/test_errors.py)
- [numba/tests/test_asnumbatype.py](numba/tests/test_asnumbatype.py)
- [numba/tests/test_jitclasses.py](numba/tests/test_jitclasses.py)

</details>



The `@jitclass` decorator allows for the compilation of entire Python classes into efficient, Numba-optimized entities. All methods within a jitclass are compiled into nopython functions, and the instance data is stored in a C-compatible heap-allocated structure. This architecture enables compiled functions to access class data directly, bypassing the Python interpreter's overhead [docs/source/user/jitclass.rst:13-20]().

## System Architecture and Data Flow

Jitclasses bridge the gap between Python's dynamic object model and Numba's static typing. When a class is decorated, Numba generates a `ClassInstanceType` to represent instances in the compiler and a `JitClassType` (metaclass) to manage the class object in the interpreter [numba/experimental/jitclass/base.py:82-95]().

### Compilation and Registration Flow
The following diagram illustrates the transformation of a Python class into a jitted class entity.

**Diagram: Class Registration and Type Mapping**
```mermaid
graph TD
    subgraph "Python Space"
        UserClass["User Class (Python)"]
        Spec["Field Spec / Type Annotations"]
    end

    subgraph "Numba Experimental Layer"
        JitDecorator["@jitclass (decorators.py)"]
        RegClass["register_class_type (base.py)"]
        ClassBuilder["ClassBuilder (base.py)"]
    end

    subgraph "Type System"
        CIT["types.ClassInstanceType"]
        CDT["types.ClassDataType"]
        JCT["JitClassType (Metaclass)"]
    end

    UserClass --> JitDecorator
    Spec --> JitDecorator
    JitDecorator --> RegClass
    RegClass --> ClassBuilder
    ClassBuilder --> JCT
    ClassBuilder --> CIT
    CIT -->|references| CDT
```
Sources: [numba/experimental/jitclass/decorators.py:4-88](), [numba/experimental/jitclass/base.py:160-202]()

## Data Model and Memory Layout

Jitclass instances are managed via the Numba Runtime (NRT). An instance consists of two primary components:
1.  **MemInfo**: A pointer to the NRT memory management structure [numba/experimental/jitclass/base.py:31]().
2.  **Data Pointer**: A pointer to the actual C-struct containing the field data [numba/experimental/jitclass/base.py:32]().

The data itself is stored in a `ClassDataType` which mangles attribute names (e.g., `x` becomes `m_x`) to avoid conflicts [numba/experimental/jitclass/base.py:37-54]().

### Memory Layout
| Component | Type | Description |
| :--- | :--- | :--- |
| `meminfo` | `types.MemInfoPointer` | Manages reference counting and lifecycle [numba/experimental/jitclass/base.py:31](). |
| `data` | `types.CPointer` | Points to the `ClassDataType` struct [numba/experimental/jitclass/base.py:32](). |

Sources: [numba/experimental/jitclass/base.py:22-45]()

## Boxing and Unboxing

To allow interaction between the Python interpreter and compiled jitclass instances, Numba implements specialized boxing and unboxing logic.

*   **Boxing**: Converts a native C-struct representation into a Python-accessible `Box` object. This involves creating a specialized subclass of `_box.Box` that includes properties for every field and wrappers for every method [numba/experimental/jitclass/boxing.py:69-181]().
*   **Unboxing**: Extracts the native pointers (`meminfo` and `data`) from a Python `Box` object so they can be used in nopython functions [numba/experimental/jitclass/boxing.py:236-240]().

**Diagram: Boxing/Unboxing Data Flow**
```mermaid
graph LR
    subgraph "Python Interpreter"
        BoxObj["_box.Box Instance"]
        BoxProps["Field Properties (Get/Set)"]
    end

    subgraph "Boxing Logic (boxing.py)"
        BoxFunc["_box_class_instance"]
        SpecBox["_specialize_box"]
    end

    subgraph "Native Space"
        NativeData["Class Data Struct"]
        MemInfo["NRT MemInfo"]
    end

    BoxObj <--> BoxFunc
    BoxFunc <--> NativeData
    BoxFunc <--> MemInfo
    SpecBox -->|Generates| BoxProps
```
Sources: [numba/experimental/jitclass/boxing.py:69-233](), [numba/experimental/jitclass/base.py:114-117]()

## Field Specification and Type Inference

Jitclasses require a "spec" to define the types of their fields. This can be provided explicitly or inferred from Python type hints.

### Explicit Specification
A spec can be a list of 2-tuples or an `OrderedDict` mapping field names to Numba types [docs/source/user/jitclass.rst:34-37]().
```python
spec = [
    ('x', int32),
    ('arr', float64[:]),
]
```

### Inference via Type Annotations
If fields are not in the spec, Numba uses `as_numba_type` to infer them from class-level type annotations [docs/source/user/jitclass.rst:48-58]().
*   Standard types (int, float) map to their Numba equivalents [numba/core/typing/asnumbatype.py:25-35]().
*   Generics (e.g., `list[float]`) are mapped to `types.ListType` [numba/core/typing/asnumbatype.py:108-110]().
*   Nested jitclasses can be used as fields [numba/core/typing/asnumbatype.py:164-173]().

Note: NumPy arrays cannot be fully inferred from annotations (as rank/dtype are required) and should be included in the explicit spec [docs/source/user/jitclass.rst:87-90]().

Sources: [docs/source/user/jitclass.rst:48-90](), [numba/core/typing/asnumbatype.py:9-171]()

## Supported Operations and Limitations

### Supported Features
*   **Methods**: All methods (including static methods) are compiled [docs/source/user/jitclass.rst:180-187]().
*   **Dunder Methods**: Select operators like `__add__`, `__len__`, and `__getitem__` are supported via overloads [numba/experimental/jitclass/boxing.py:100-162]().
*   **Properties**: Getters and setters are supported and automatically compiled [docs/source/user/jitclass.rst:41-42]().
*   **Inheritance**: Jitclasses can inherit from non-jitclass Python classes (to consume type hints), but they cannot be subclassed by other jitclasses [numba/experimental/jitclass/base.py:87-91]().

### Built-in Overloads
Numba provides overloads for built-in functions when applied to jitclass instances via the `class_instance_overload` decorator [numba/experimental/jitclass/overloads.py:18-36]():
*   `bool(obj)`: Checks `__bool__`, then `__len__`, then defaults to `True` [numba/experimental/jitclass/overloads.py:107-119]().
*   `abs(obj)`, `len(obj)`, `hash(obj)`: Redirect to respective dunder methods [numba/experimental/jitclass/overloads.py:192-194]().
*   **Comparisons**: Implements reflected logic via `register_reflected_overload` (e.g., if `x < y` is not defined, it tries `y > x`) [numba/experimental/jitclass/overloads.py:177-190]().

### Limitations
*   **Class Members**: Static class variables are not yet supported [numba/experimental/jitclass/base.py:210-213]().
*   **Initialization**: Fields must be initialized in `__init__`; otherwise, they contain garbage data [docs/source/user/jitclass.rst:39-40]().
*   **Typed Containers**: `numba.typed.Dict` or `List` used as fields must be explicitly initialized before use to avoid memory access violations [docs/source/user/jitclass.rst:156-160]().

Sources: [docs/source/user/jitclass.rst:179-200](), [numba/experimental/jitclass/overloads.py:107-228](), [numba/experimental/jitclass/base.py:82-95]()

---

# Page: C Callbacks and AOT Compilation

# C Callbacks and AOT Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/first_rc_checklist.md](.github/ISSUE_TEMPLATE/first_rc_checklist.md)
- [.github/ISSUE_TEMPLATE/sub_rc_checklist.md](.github/ISSUE_TEMPLATE/sub_rc_checklist.md)
- [docs/source/developer/hashing.rst](docs/source/developer/hashing.rst)
- [docs/source/developer/release.rst](docs/source/developer/release.rst)
- [docs/source/reference/fpsemantics.rst](docs/source/reference/fpsemantics.rst)
- [docs/source/reference/index.rst](docs/source/reference/index.rst)
- [docs/source/reference/support_tiers.rst](docs/source/reference/support_tiers.rst)
- [docs/source/reference/utils.rst](docs/source/reference/utils.rst)
- [docs/source/user/cfunc.rst](docs/source/user/cfunc.rst)
- [numba/core/caching.py](numba/core/caching.py)
- [numba/pycc/__init__.py](numba/pycc/__init__.py)
- [numba/pycc/cc.py](numba/pycc/cc.py)
- [numba/pycc/compiler.py](numba/pycc/compiler.py)
- [numba/pycc/modulemixin.c](numba/pycc/modulemixin.c)
- [numba/pycc/platform.py](numba/pycc/platform.py)
- [numba/tests/cache_usecases.py](numba/tests/cache_usecases.py)
- [numba/tests/cfunc_cache_usecases.py](numba/tests/cfunc_cache_usecases.py)
- [numba/tests/compile_with_pycc.py](numba/tests/compile_with_pycc.py)
- [numba/tests/npyufunc/cache_usecases.py](numba/tests/npyufunc/cache_usecases.py)
- [numba/tests/npyufunc/test_caching.py](numba/tests/npyufunc/test_caching.py)
- [numba/tests/parfors_cache_usecases.py](numba/tests/parfors_cache_usecases.py)
- [numba/tests/test_boundscheck.py](numba/tests/test_boundscheck.py)
- [numba/tests/test_caching.py](numba/tests/test_caching.py)
- [numba/tests/test_cfunc.py](numba/tests/test_cfunc.py)
- [numba/tests/test_dispatcher.py](numba/tests/test_dispatcher.py)
- [numba/tests/test_parfors_caching.py](numba/tests/test_parfors_caching.py)
- [numba/tests/test_pycc.py](numba/tests/test_pycc.py)
- [numba/tests/test_vectorization.py](numba/tests/test_vectorization.py)

</details>



This page documents Numba's capabilities for generating code that can be called from non-Python environments. This includes the `@cfunc` decorator for creating C-compatible callbacks and the `pycc` toolset for Ahead-of-Time (AOT) compilation of Python functions into standalone shared libraries.

## 1. C Callbacks with `@cfunc`

The `@cfunc` decorator allows users to define Python functions that are compiled into machine code with a standard C calling convention. These functions can be passed as function pointers to external C libraries (e.g., `scipy.integrate.quad`) without the overhead of the Python interpreter during execution [numba/tests/test_cfunc.py:107-111]().

### 1.1 Implementation and Data Flow
When a function is decorated with `@cfunc`, Numba requires an explicit signature to determine the C-compatible types for arguments and return values [numba/tests/test_cfunc.py:33-37]().

*   **Memory Management**: To handle raw pointers passed from C, Numba provides `numba.carray` and `numba.farray`. These functions create a NumPy-like view over a raw memory address [numba/tests/test_cfunc.py:43-67]().
*   **DType Support**: `carray` and `farray` can take an explicit `dtype` to interpret the raw memory correctly [numba/tests/test_cfunc.py:70-92]().
*   **Error Handling**: If an exception occurs within a `@cfunc`, it is caught, and a traceback is printed to `stderr` because the C caller cannot handle Python exceptions [numba/tests/test_cfunc.py:145-160]().

### 1.2 Bridging Natural Language to Code: C Callbacks
The following diagram illustrates how a Python function is transformed into a C-callable address.

**C Callback Generation Flow**
```mermaid
graph TD
    subgraph "Python Space"
        A["@cfunc(sig)"] --> B["Python Function"]
    end

    subgraph "Numba Core"
        B --> C["Compiler.compile_extra()"]
        C --> D["LLVM IR Generation"]
    end

    subgraph "Native Space"
        D --> E["Executable Machine Code"]
        E --> F["CFunc.address"]
        E --> G["CFunc.ctypes callback"]
    end

    style F stroke-width:4px
    style G stroke-width:4px
```
Sources: [numba/tests/test_cfunc.py:107-128](), [numba/pycc/compiler.py:160-165]()

---

## 2. Ahead-of-Time (AOT) Compilation

The `pycc` module provides the `CC` class to compile Numba-decorated functions into a standalone shared library (DLL or .so) that does not depend on the Numba package at runtime [numba/pycc/cc.py:22-26]().

### 2.1 The `CC` Class and ModuleCompiler
The `CC` class manages the lifecycle of AOT compilation, from exporting symbols to invoking the system toolchain.

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `CC` | High-level API for defining extension names and exporting functions. | [numba/pycc/cc.py:22-26]() |
| `ModuleCompiler` | Internal class that orchestrates LLVM IR generation for the module. | [numba/pycc/compiler.py:81-87]() |
| `ExportEntry` | A record storing the symbol name, signature, and function for export. | [numba/pycc/compiler.py:67-75]() |
| `Toolchain` | Wrapper around `setuptools` to handle platform-specific linking. | [numba/pycc/platform.py:80-98]() |

### 2.2 Compilation Pipeline
1.  **Exporting**: Functions are marked for export using `CC.export(name, sig)` [numba/pycc/cc.py:143-157]().
2.  **IR Generation**: `_ModuleCompiler` uses `compile_extra` with `flags.no_compile = True` to generate LLVM IR for all exported entries [numba/pycc/compiler.py:148-165]().
3.  **NRT Integration**: If `use_nrt=True`, Numba Runtime (NRT) helpers are compiled and linked into the module to manage memory for arrays [numba/pycc/compiler.py:154-158]().
4.  **Object Creation**: The LLVM module is written to a native object file via the toolchain [numba/pycc/cc.py:209-210]().
5.  **Linking**: The `Toolchain` invokes the system linker to combine the object file with `modulemixin.c` and Python libraries [numba/pycc/cc.py:194-206]().

### 2.3 Bridging Natural Language to Code: AOT System
The diagram below maps the `pycc` components to the physical files and processes involved in creating a shared library.

**AOT Compilation and Linking System**
```mermaid
graph LR
    subgraph "User Definition"
        CC["CC('my_module')"] -- "export()" --> EE["ExportEntry"]
    end

    subgraph "numba.pycc.compiler"
        EE --> MC["_ModuleCompiler"]
        MC --> LLVM["LLVM Module"]
    end

    subgraph "numba.pycc.platform"
        LLVM -- "compile_objects()" --> OBJ[".o / .obj File"]
        TC["Toolchain"] -- "link_shared()" --> DLL[".so / .pyd"]
    end

    subgraph "Support Files"
        MIX["modulemixin.c"] --> TC
        NRT["nrt.cpp"] --> TC
    end

    OBJ --> TC
```
Sources: [numba/pycc/cc.py:55-83](), [numba/pycc/compiler.py:113-126](), [numba/pycc/platform.py:132-167]()

---

## 3. Runtime Integration (`modulemixin.c`)

The generated AOT module includes a C shim (`modulemixin.c`) that handles Python module initialization and environment reconstruction [numba/pycc/modulemixin.c:1-5]().

### 3.1 Environment Reconstruction
AOT functions often require a "frozen" environment (e.g., global variables or constants). 
*   **`env_def_t`**: A C struct that holds pickled data, length, and hash information for a function's environment [numba/pycc/modulemixin.c:68-74]().
*   **`recreate_environment`**: A C function that unpickles the environment constants using `numba_unpickle` and associates them with the module's globals [numba/pycc/modulemixin.c:82-112]().

### 3.2 Initialization Flow
When the compiled extension is imported:
1.  `PYCC(pycc_init_)` is called by the Python loader [numba/pycc/modulemixin.c:119-122]().
2.  **NumPy** is initialized via `import_array()` to ensure array support [numba/pycc/modulemixin.c:39-49]().
3.  **NRT** (Numba Runtime) is initialized if `PYCC_USE_NRT` is set [numba/pycc/modulemixin.c:148-153]().
4.  **Environments** are recreated for each exported function and stored in global variables (`envgvs`) [numba/pycc/modulemixin.c:174-184]().
5.  **Closures** are created using `pycfunction_new` and attached to the module as attributes [numba/pycc/modulemixin.c:186-198]().

Sources: [numba/pycc/modulemixin.c:119-215](), [numba/pycc/compiler.py:97-111]()

## 4. Platform Considerations and Limitations
AOT compilation requires a functional system compiler that matches the one used to build NumPy/Python [numba/pycc/platform.py:54-73]().

*   **Compiler Validity**: `external_compiler_works()` checks if the system compiler can produce a valid executable [numba/pycc/platform.py:54-73]().
*   **Linking**: On Linux, the toolchain ensures linking against `pthread` [numba/pycc/cc.py:189-192](). On Windows, it links against `msvcrt` [numba/pycc/platform.py:173-178]().
*   **Debugging**: On macOS, `CC` uses `-Wl,-S` to strip debug maps and ensure reproducible builds [numba/pycc/cc.py:50-52]().

Sources: [numba/pycc/platform.py:54-130](), [numba/pycc/cc.py:37-53]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/Bug_report.md](.github/ISSUE_TEMPLATE/Bug_report.md)
- [.github/ISSUE_TEMPLATE/Feature_request.md](.github/ISSUE_TEMPLATE/Feature_request.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.readthedocs.yml](.readthedocs.yml)
- [CHANGE_LOG](CHANGE_LOG)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.rst](README.rst)
- [buildscripts/condarecipe.local/meta.yaml](buildscripts/condarecipe.local/meta.yaml)
- [buildscripts/incremental/setup_conda_environment.cmd](buildscripts/incremental/setup_conda_environment.cmd)
- [buildscripts/incremental/setup_conda_environment.sh](buildscripts/incremental/setup_conda_environment.sh)
- [docs/_static/numba-white-icon-rgb.svg](docs/_static/numba-white-icon-rgb.svg)
- [docs/environment.yml](docs/environment.yml)
- [docs/source/_ext/ghfiles.py](docs/source/_ext/ghfiles.py)
- [docs/source/cuda/cuda_array_interface.rst](docs/source/cuda/cuda_array_interface.rst)
- [docs/source/cuda/external-memory.rst](docs/source/cuda/external-memory.rst)
- [docs/source/cuda/fastmath.rst](docs/source/cuda/fastmath.rst)
- [docs/source/cuda/overview.rst](docs/source/cuda/overview.rst)
- [docs/source/developer/architecture.rst](docs/source/developer/architecture.rst)
- [docs/source/developer/generators.rst](docs/source/developer/generators.rst)
- [docs/source/developer/live_variable_analysis.rst](docs/source/developer/live_variable_analysis.rst)
- [docs/source/developer/numba-runtime.rst](docs/source/developer/numba-runtime.rst)
- [docs/source/developer/rewrites.rst](docs/source/developer/rewrites.rst)
- [docs/source/glossary.rst](docs/source/glossary.rst)
- [docs/source/reference/aot-compilation.rst](docs/source/reference/aot-compilation.rst)
- [docs/source/reference/deprecation.rst](docs/source/reference/deprecation.rst)
- [docs/source/release/0.59.0-notes.rst](docs/source/release/0.59.0-notes.rst)
- [docs/source/release/0.61.0-notes.rst](docs/source/release/0.61.0-notes.rst)
- [docs/source/user/5minguide.rst](docs/source/user/5minguide.rst)
- [docs/source/user/installing.rst](docs/source/user/installing.rst)
- [docs/source/user/jit.rst](docs/source/user/jit.rst)
- [docs/source/user/performance-tips.rst](docs/source/user/performance-tips.rst)
- [docs/source/user/pycc.rst](docs/source/user/pycc.rst)
- [docs/source/user/troubleshoot.rst](docs/source/user/troubleshoot.rst)
- [docs/upcoming_changes/10618.performance.rst](docs/upcoming_changes/10618.performance.rst)
- [numba/__init__.py](numba/__init__.py)
- [numba/core/boxing.py](numba/core/boxing.py)
- [numba/core/bytecode.py](numba/core/bytecode.py)
- [numba/core/byteflow.py](numba/core/byteflow.py)
- [numba/core/cgutils.py](numba/core/cgutils.py)
- [numba/core/controlflow.py](numba/core/controlflow.py)
- [numba/core/datamodel/models.py](numba/core/datamodel/models.py)
- [numba/core/debuginfo.py](numba/core/debuginfo.py)
- [numba/core/fastmathpass.py](numba/core/fastmathpass.py)
- [numba/core/interpreter.py](numba/core/interpreter.py)
- [numba/core/ir.py](numba/core/ir.py)
- [numba/core/lowering.py](numba/core/lowering.py)
- [numba/core/object_mode_passes.py](numba/core/object_mode_passes.py)
- [numba/core/sigutils.py](numba/core/sigutils.py)
- [numba/core/transforms.py](numba/core/transforms.py)
- [numba/core/typeinfer.py](numba/core/typeinfer.py)
- [numba/core/types/__init__.py](numba/core/types/__init__.py)
- [numba/core/types/abstract.py](numba/core/types/abstract.py)
- [numba/core/types/abstract.pyi](numba/core/types/abstract.pyi)
- [numba/core/types/function_type.py](numba/core/types/function_type.py)
- [numba/core/types/scalars.py](numba/core/types/scalars.py)
- [numba/core/typing/setdecl.py](numba/core/typing/setdecl.py)
- [numba/core/withcontexts.py](numba/core/withcontexts.py)
- [numba/cpython/setobj.py](numba/cpython/setobj.py)
- [numba/cuda/api.py](numba/cuda/api.py)
- [numba/cuda/codegen.py](numba/cuda/codegen.py)
- [numba/cuda/compiler.py](numba/cuda/compiler.py)
- [numba/cuda/cudadrv/devicearray.py](numba/cuda/cudadrv/devicearray.py)
- [numba/cuda/cudadrv/driver.py](numba/cuda/cudadrv/driver.py)
- [numba/cuda/decorators.py](numba/cuda/decorators.py)
- [numba/cuda/dispatcher.py](numba/cuda/dispatcher.py)
- [numba/cuda/target.py](numba/cuda/target.py)
- [numba/cuda/tests/cudadrv/test_linker.py](numba/cuda/tests/cudadrv/test_linker.py)
- [numba/cuda/tests/cudapy/test_cuda_array_interface.py](numba/cuda/tests/cudapy/test_cuda_array_interface.py)
- [numba/cuda/tests/cudapy/test_debuginfo.py](numba/cuda/tests/cudapy/test_debuginfo.py)
- [numba/cuda/tests/cudapy/test_dispatcher.py](numba/cuda/tests/cudapy/test_dispatcher.py)
- [numba/cuda/tests/cudapy/test_inspect.py](numba/cuda/tests/cudapy/test_inspect.py)
- [numba/cuda/tests/cudapy/test_ipc.py](numba/cuda/tests/cudapy/test_ipc.py)
- [numba/cuda/tests/cudapy/test_lineinfo.py](numba/cuda/tests/cudapy/test_lineinfo.py)
- [numba/cuda/tests/cudapy/test_optimization.py](numba/cuda/tests/cudapy/test_optimization.py)
- [numba/misc/help/inspector.py](numba/misc/help/inspector.py)
- [numba/np/ufunc/array_exprs.py](numba/np/ufunc/array_exprs.py)
- [numba/parfors/parfor.py](numba/parfors/parfor.py)
- [numba/tests/support.py](numba/tests/support.py)
- [numba/tests/test_controlflow.py](numba/tests/test_controlflow.py)
- [numba/tests/test_debuginfo.py](numba/tests/test_debuginfo.py)
- [numba/tests/test_deprecations.py](numba/tests/test_deprecations.py)
- [numba/tests/test_fastmath.py](numba/tests/test_fastmath.py)
- [numba/tests/test_flow_control.py](numba/tests/test_flow_control.py)
- [numba/tests/test_interpreter.py](numba/tests/test_interpreter.py)
- [numba/tests/test_mixed_tuple_unroller.py](numba/tests/test_mixed_tuple_unroller.py)
- [numba/tests/test_nrt.py](numba/tests/test_nrt.py)
- [numba/tests/test_parfors.py](numba/tests/test_parfors.py)
- [numba/tests/test_parfors_passes.py](numba/tests/test_parfors_passes.py)
- [numba/tests/test_sets.py](numba/tests/test_sets.py)
- [numba/tests/test_stencils.py](numba/tests/test_stencils.py)
- [numba/tests/test_try_except.py](numba/tests/test_try_except.py)
- [numba/tests/test_typenames.py](numba/tests/test_typenames.py)
- [numba/tests/test_withlifting.py](numba/tests/test_withlifting.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides definitions for codebase-specific terminology, architectural components, and domain concepts used throughout the Numba project.

## Purpose and Scope

The Numba codebase involves a complex interaction between Python's high-level semantics, an intermediate compiler representation (IR), and low-level machine code generation via LLVM. This glossary serves as a technical reference for onboarding engineers to navigate terms ranging from bytecode analysis to hardware-specific implementations like CUDA and SVML.

## Core Compilation Terms

### Bytecode Analysis
The process of transforming Python bytecode into Numba Intermediate Representation (IR). This involves simulating the Python stack to resolve data flow and control flow.
*   **Implementation**: `Flow` in [numba/core/byteflow.py:75-79]().
*   **Key Class**: `Interpreter` in [numba/core/interpreter.py:1-20]().

### IR (Intermediate Representation)
A collection of classes representing the state of a Python function in a format suitable for compiler optimizations. It consists of `Block` objects containing a sequence of `Stmt` (Statement) objects.
*   **Definition**: [numba/core/ir.py:1-20]().

### Nopython Mode
A compilation mode where Numba generates code that does not rely on the Python C-API. If any part of the function cannot be compiled to machine code without the Python runtime, compilation fails.
*   **Usage**: Triggered via `@njit` or `@jit(nopython=True)` [numba/__init__.py:87-88]().

### Object Mode
A fallback compilation mode where Numba handles values as Python objects and uses the Python C-API for operations. This mode is generally slower but supports more Python features.
*   **Reference**: [numba/core/withcontexts.py:1-15]().

### Dispatcher
The entry point for a JIT-compiled function. It manages multiple "overloads" (specialized versions of the function for different input types) and handles the selection of the best version for a given set of arguments.
*   **C-Extension**: `numba._dispatcher` [setup.py:162-168]().
*   **Python Interface**: `Dispatcher` and `Dispatcher.overloads` [numba/tests/test_parfors.py:159-159]().

---
**Sources**: [numba/core/byteflow.py:75-79](), [numba/core/interpreter.py:1-20](), [numba/__init__.py:87-88](), [setup.py:162-168](), [numba/tests/test_parfors.py:159-159]().

## Parallel Computing Concepts

### Parfor (Parallel For)
A high-level IR node representing a data-parallel loop. Parfors are generated from NumPy array expressions or explicit `prange` loops.
*   **Implementation**: [numba/parfors/parfor.py:1-14]().
*   **Key Function**: `init_prange` used as a sentinel for initialization blocks [numba/parfors/parfor.py:116-118]().

### Array Analysis
A compiler pass that reasons about array shapes and dimensions to ensure parallel safety and optimize memory allocations. It uses symbolic reasoning to track equalities between array dimensions.
*   **Implementation**: [numba/parfors/array_analysis.py:1-20]().

### Threading Layer
The backend library used to execute parallel code. Numba supports TBB, OpenMP, and a built-in Workqueue.
*   **Selection**: Controlled via `numba.np.ufunc.threading_layer()` [numba/__init__.py:91-94]().
*   **Conda Requirements**: [buildscripts/condarecipe.local/meta.yaml:40-48]().

### Natural Language to Code Entity: Parallel Pipeline
The following diagram maps the logical stages of parallelization to specific code entities.

```mermaid
graph TD
    subgraph "ParallelPipeline"
        A["Python_prange/NumPy_Call"] -- "Bytecode_Analysis" --> B["Interpreter.interpret()"]
        B -- "IR_Generation" --> C["numba.core.ir.FunctionIR"]
        C -- "ParforPass" --> D["numba.parfors.parfor.Parfor"]
        D -- "Array_Analysis" --> E["numba.parfors.array_analysis.ArrayAnalysis"]
        E -- "Lowering" --> F["numba.parfors.parfor.sequential_parfor_lowering"]
        F -- "LLVM" --> G["llvmlite.ir.Module"]
    end
```
**Sources**: [numba/parfors/parfor.py:1-118](), [numba/core/interpreter.py:1-20](), [numba/parfors/array_analysis.py:1-20](), [numba/__init__.py:91-94]().

## Memory Management

### NRT (Numba Runtime)
A small C library used by Numba to manage memory, specifically providing reference counting for arrays and other heap-allocated objects in `nopython` mode.
*   **C-Extension**: `numba._helperlib` [setup.py:170-186]().
*   **Testing**: `MemoryLeakMixin` and `numba.tests.test_nrt` [numba/tests/test_parfors.py:45-45]().

### Boxing / Unboxing
The process of converting between Python objects (boxed) and Numba's internal native representation (unboxed).
*   **API**: `unbox` and `NativeValue` [numba/tests/test_parfors.py:34-35]().

---
**Sources**: [setup.py:170-186](), [numba/tests/test_parfors.py:34-45]().

## CUDA Specifics

### DeviceNDArray
A GPU-resident array that mirrors the NumPy `ndarray` interface but stores data in CUDA device memory.
*   **Implementation**: `DeviceNDArrayBase` in [numba/cuda/cudadrv/devicearray.py:62-118]().

### CUDA Driver Bridge
The interface between Numba and the CUDA Driver API (`libcuda.so` or `nvcuda.dll`).
*   **Implementation**: `Driver` class in [numba/cuda/cudadrv/driver.py:212-232]().
*   **Loading Logic**: `find_driver()` in [numba/cuda/cudadrv/driver.py:168-171]().

### CUDA Array Interface
A standard protocol for sharing GPU memory between different libraries (e.g., Numba, PyTorch, CuPy) without copying.
*   **Implementation**: `__cuda_array_interface__` property in [numba/cuda/cudadrv/devicearray.py:120-139]().

### Natural Language to Code Entity: CUDA Execution
Mapping of CUDA concepts to their implementation files and classes.

```mermaid
graph LR
    subgraph "CUDARuntimeSpace"
        A["Device_Management"] --> B["numba/cuda/cudadrv/devices.py"]
        C["Memory_Allocation"] --> D["numba/cuda/cudadrv/driver.py:Driver.memalloc()"]
        E["Kernel_Compilation"] --> F["numba/cuda/compiler.py:CUDACompiler"]
    end
    
    subgraph "DataEntities"
        G["GPU_Array"] --> H["numba/cuda/cudadrv/devicearray.py:DeviceNDArray"]
        I["Context_Management"] --> J["numba/cuda/cudadrv/driver.py:Driver.get_context()"]
    end
```
**Sources**: [numba/cuda/cudadrv/devicearray.py:62-139](), [numba/cuda/cudadrv/driver.py:168-232](), [numba/cuda/compiler.py:119-150]().

## Build and Infrastructure

### llvmlite
A lightweight Python wrapper around LLVM. Numba uses `llvmlite` for all code generation and JIT execution.
*   **Version Requirements**: [setup.py:26-27](), [numba/__init__.py:147-148]().

### SVML (Short Vector Math Library)
An Intel library providing optimized vector implementations of math functions (e.g., `sin`, `exp`).
*   **Loading**: `_try_enable_svml` in [numba/__init__.py:185-214]().

### Conda Recipe
The configuration for building Numba packages, defining hard and optional dependencies.
*   **Location**: [buildscripts/condarecipe.local/meta.yaml:1-63]().

### Incremental Setup
Scripts used in CI to establish reproducible environments for testing different Python and NumPy version combinations.
*   **Location**: [buildscripts/incremental/setup_conda_environment.sh:1-110]().

---
**Sources**: [setup.py:26-27](), [numba/__init__.py:147-214](), [buildscripts/condarecipe.local/meta.yaml:1-63](), [buildscripts/incremental/setup_conda_environment.sh:1-110]().