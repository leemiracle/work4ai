<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [cmake/Findnvpl.cmake](cmake/Findnvpl.cmake)
- [docs/src/index.rst](docs/src/index.rst)
- [docs/src/install.rst](docs/src/install.rst)
- [docs/src/usage/compile.rst](docs/src/usage/compile.rst)
- [docs/src/usage/environment_variables.rst](docs/src/usage/environment_variables.rst)
- [docs/src/usage/function_transforms.rst](docs/src/usage/function_transforms.rst)
- [docs/src/usage/indexing.rst](docs/src/usage/indexing.rst)
- [docs/src/usage/kv_cache.rst](docs/src/usage/kv_cache.rst)
- [docs/src/usage/lazy_evaluation.rst](docs/src/usage/lazy_evaluation.rst)
- [docs/src/usage/numpy.rst](docs/src/usage/numpy.rst)
- [docs/src/usage/precision.rst](docs/src/usage/precision.rst)
- [docs/src/usage/quick_start.rst](docs/src/usage/quick_start.rst)
- [docs/src/usage/saving_and_loading.rst](docs/src/usage/saving_and_loading.rst)
- [docs/src/usage/unified_memory.rst](docs/src/usage/unified_memory.rst)
- [docs/src/usage/using_streams.rst](docs/src/usage/using_streams.rst)
- [examples/extensions/pyproject.toml](examples/extensions/pyproject.toml)
- [examples/extensions/requirements.txt](examples/extensions/requirements.txt)
- [mlx/CMakeLists.txt](mlx/CMakeLists.txt)
- [mlx/mlx.h](mlx/mlx.h)
- [pyproject.toml](pyproject.toml)
- [python/mlx/__array_api_info.py](python/mlx/__array_api_info.py)
- [python/mlx/_stub_patterns.txt](python/mlx/_stub_patterns.txt)
- [python/mlx/py.typed](python/mlx/py.typed)
- [python/src/CMakeLists.txt](python/src/CMakeLists.txt)
- [python/src/mlx.cpp](python/src/mlx.cpp)
- [setup.py](setup.py)

</details>



## Purpose and Scope

MLX is an array framework designed for efficient and flexible machine learning, primarily optimized for Apple silicon but supporting multiple backends [README.md:9-10](). It provides a NumPy-like experience while incorporating modern features like lazy evaluation, composable function transformations, and unified memory [README.md:14-38](), [docs/src/index.rst:4-26]().

For detailed information on specific subsystems, see:
- [Key Features and Capabilities](#1.1): Details on lazy evaluation, automatic differentiation, and compilation.
- [System Architecture](#1.2): Explanation of the Python/C++ boundary and the dispatch mechanism.
- [Contributing and Development Workflow](#1.3): Guidelines for building, testing, and contributing to MLX.

Sources: [README.md:9-49](), [docs/src/index.rst:4-26]()

## Design Philosophy

MLX is designed by machine learning researchers to be conceptually simple and user-friendly, allowing for quick exploration of new ideas while maintaining efficiency for training and deployment [README.md:40-44]().

| Principle | Description | Implementation |
|-----------|-------------|----------------|
| **Familiar APIs** | Python API closely follows NumPy; higher-level packages mirror PyTorch. | [python/src/mlx.cpp:28-57](), `mlx.nn`, `mlx.optimizers` [README.md:14-19]() |
| **Lazy Computation** | Arrays are only materialized when needed for output or side effects. | `mlx::core::array` [mlx/mlx.h](), [docs/src/usage/lazy_evaluation.rst:1-50]() |
| **Unified Memory** | Arrays live in shared memory accessible by CPU and GPU without transfers. | [README.md:35-38](), [docs/src/index.rst:22-26]() |
| **Composable Transforms** | Supports `grad`, `vmap`, and `compile` transformations. | `mlx::core::compile` [docs/src/usage/compile.rst:8-12](), [mlx/transforms.h]() |

Sources: [README.md:40-49](), [docs/src/index.rst:7-26]()

## High-Level Architecture

### System Layers

MLX is organized into a layered system that bridges high-level Python abstractions with low-level hardware-specific kernels through a C++ core.

Title: "MLX Layered System Architecture"
```mermaid
graph TB
    subgraph "User Interface Layer (Python)"
        PY_API["mlx.core (mx.array, mx.ops)"]
        NN_API["mlx.nn (Module, layers)"]
    end
    
    subgraph "Binding Layer (Nanobind)"
        NB_CORE["NB_MODULE(core, m) <br/> python/src/mlx.cpp:28"]
        NB_ARRAY["init_array <br/> python/src/array.cpp:11"]
    end
    
    subgraph "Core Framework (C++)"
        ARRAY_CLASS["class array <br/> mlx/array.h"]
        OPS_CPP["namespace mlx::core <br/> mlx/ops.cpp"]
        TRANSFORMS["Transforms <br/> mlx/transforms.cpp"]
        PRIMITIVES["class Primitive <br/> mlx/primitives.h"]
    end
    
    subgraph "Backend Layer"
        DISPATCH["Primitive Dispatch <br/> eval_cpu / eval_gpu"]
        METAL["Metal Backend <br/> mlx/backend/metal/"]
        CUDA["CUDA Backend <br/> mlx/backend/cuda/"]
        CPU["CPU Backend <br/> mlx/backend/cpu/"]
    end
    
    PY_API --> NB_CORE
    NN_API --> PY_API
    NB_CORE --> NB_ARRAY
    NB_ARRAY --> ARRAY_CLASS
    NB_CORE --> OPS_CPP
    
    OPS_CPP --> PRIMITIVES
    TRANSFORMS --> ARRAY_CLASS
    PRIMITIVES --> DISPATCH
    
    DISPATCH --> METAL
    DISPATCH --> CUDA
    DISPATCH --> CPU
```

**Architecture Components**
1. **Python API**: Provides the user interface. `mlx.core` contains the fundamental array and ops, while `mlx.nn` provides higher-level abstractions [README.md:14-19]().
2. **Nanobind Bindings**: Efficiently maps C++ classes and functions to Python. The entry point is `NB_MODULE(core, m)` in [python/src/mlx.cpp:28-57]().
3. **C++ Core**: Implements the `array` class [mlx/array.h](), the lazy evaluation graph, and functional transformations [README.md:21-30]().
4. **Backend Dispatch**: Primitives implement virtual dispatch methods like `eval_cpu` and `eval_gpu` which are dispatched based on the `Stream` and `Device` [mlx/CMakeLists.txt:89-116]().

Sources: [python/src/mlx.cpp:1-57](), [mlx/CMakeLists.txt:1-22](), [python/src/CMakeLists.txt:1-32]()

### Core Data Structures: Array as a Graph Node

In MLX, an `array` is not just a buffer of data; it is a node in a dynamic computation graph.

Title: "MLX Array Graph Node Structure"
```mermaid
graph LR
    subgraph "array Entity (mlx/array.h)"
        ARR["class array"]
        DESC["ArrayDesc (Internal)"]
        PRIM["Primitive* primitive_"]
        INPUTS["vector&lt;array&gt; inputs_"]
        DATA["allocator::Buffer data_"]
    end

    ARR --> DESC
    DESC --> PRIM
    DESC --> INPUTS
    DESC --> DATA

    subgraph "Code Associations"
        PRIM_CODE["mlx/primitives.h"]
        ALLOC_CODE["mlx/backend/common/allocator.h"]
    end

    PRIM -.-> PRIM_CODE
    DATA -.-> ALLOC_CODE
```

**Key Data Members**:
- `primitive_`: Points to the `Primitive` that produced this array (e.g., `Add`, `MatMul`). If null, the array is a leaf/constant.
- `inputs_`: A list of other `array` objects that serve as inputs to the producing primitive.
- `status_`: Tracks whether the array is `unscheduled`, `scheduled`, or `available` (evaluated).

Sources: [mlx/CMakeLists.txt:1-22](), [python/src/CMakeLists.txt:1-32]()

## Execution Model

### Lazy Evaluation
Computations in MLX are lazy. Calling an operation like `mx.add(a, b)` does not immediately execute code on the GPU. Instead, it creates a new `array` node that records the intent to perform an addition. Execution is deferred until `mx.eval()` is explicitly called or the data is required for a side effect (like printing) [docs/src/usage/lazy_evaluation.rst:1-50]().

For details, see [Key Features and Capabilities](#1.1).

Sources: [docs/src/usage/lazy_evaluation.rst:1-50](), [docs/src/usage/compile.rst:8-46]()

### Composable Transformations
MLX supports transformations that operate on functions [README.md:21-24](), [docs/src/index.rst:12-14]():
- **Automatic Differentiation**: `grad` and `value_and_grad` for computing gradients via Vector-Jacobian Products (VJP).
- **Vectorization**: `vmap` for automatic batching of operations.
- **Compilation**: `compile` for optimizing computation graphs and fusing kernels [docs/src/usage/compile.rst:8-12]().

Sources: [docs/src/usage/function_transforms.rst:1-45](), [docs/src/usage/compile.rst:8-46]()

## Backend System

MLX abstracts hardware through a unified `Device` and `Stream` interface [README.md:32-38](), [docs/src/index.rst:17-26]():
- **Metal**: Optimized for Apple Silicon GPUs. It uses command encoders to batch work and can JIT-compile kernels [docs/src/install.rst:236-242]().
- **CUDA**: Supports NVIDIA GPUs on Linux [docs/src/install.rst:28-42](). It integrates with cuBLAS and cuDNN for high-performance primitives [CMakeLists.txt:159-167]().
- **CPU**: Provides fallback implementations for all operations, utilizing optimized BLAS and LAPACK libraries [docs/src/install.rst:86](), [mlx/CMakeLists.txt:89-93]().

Sources: [mlx/CMakeLists.txt:89-116](), [docs/src/install.rst:28-61]()

## Build and Versioning

The project uses CMake for configuration [CMakeLists.txt:1-22](). Version information is defined in `mlx/version.h` and exposed to Python as `mlx.core.__version__` [python/src/mlx.cpp:56]().

- **Major Version**: Read from `mlx/version.h` [CMakeLists.txt:3-16]()
- **Minor Version**: Read from `mlx/version.h` [CMakeLists.txt:3-16]()
- **Patch Version**: Read from `mlx/version.h` [CMakeLists.txt:3-16]()

Sources: [CMakeLists.txt:1-22](), [python/src/mlx.cpp:28-57]()

---

