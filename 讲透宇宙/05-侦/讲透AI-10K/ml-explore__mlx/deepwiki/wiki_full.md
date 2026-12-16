# Page: Overview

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

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/index.rst](docs/src/index.rst)
- [docs/src/python/ops.rst](docs/src/python/ops.rst)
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
- [mlx/backend/metal/primitives.cpp](mlx/backend/metal/primitives.cpp)
- [mlx/ops.cpp](mlx/ops.cpp)
- [mlx/ops.h](mlx/ops.h)
- [mlx/primitives.cpp](mlx/primitives.cpp)
- [mlx/primitives.h](mlx/primitives.h)
- [python/src/ops.cpp](python/src/ops.cpp)
- [python/tests/test_autograd.py](python/tests/test_autograd.py)
- [python/tests/test_ops.py](python/tests/test_ops.py)
- [tests/ops_tests.cpp](tests/ops_tests.cpp)

</details>



**Purpose and Scope**: This document details the core technical capabilities provided by MLX, including its lazy evaluation architecture, automatic differentiation (`vjp` and `jvp`), JIT compilation with graph fusion, multi-backend stream execution, and NumPy/PyTorch-like API surfaces. For high-level architectural context, see [System Architecture](#1.2). For subsystem-specific details, refer to [Core Array System](#2), [Automatic Differentiation and Transforms](#3), and [Backend Architecture](#4).

## Overview

MLX is designed as a composable array framework where operations are decoupled from physical execution through intermediate representation primitives and lazy graph construction. This enables high-level optimizations such as operator fusion, kernel caching, and cross-backend dispatch without altering user code.

---

## Lazy Evaluation Model

MLX defers all tensor computations until values are explicitly required via `eval()` or data access. When array operations are invoked, MLX constructs a computation graph of `array` nodes connected by `Primitive` instances rather than immediately dispatching kernels to hardware.

### Evaluation Lifecycle

Arrays transition through three core lifecycle states within the computation graph:

| State | Description | Code Reference |
|-------|-------------|----------------|
| `unscheduled` | Array node created with an attached producer primitive but no allocated memory buffer or scheduled stream work. | [mlx/array.h:265-267]() |
| `scheduled` | The producer primitive has been dispatched to the backend execution stream, and memory buffers are assigned. | [mlx/array.h:268-270]() |
| `available` | Execution on the target device is complete, and array data is fully resident and accessible. | [mlx/array.h:271-273]() |

```mermaid
graph TD
    User["User Code: y = mx.sin(x)"]
    Create["Create Array Node [mlx/array.h:265-267]()"]
    Graph["Computation Graph [mlx/transforms.cpp:80-178]()"]
    Eval["mx.eval(y) [mlx/array.cpp:155-163]()"]
    Execute["Dispatch to Backend Stream [mlx/transforms.cpp:98-100]()"]
    Available["Data Available [mlx/array.h:271-273]()"]

    User --> Create
    Create --> Graph
    Graph -.-> |"Deferred execution"| Graph
    Eval --> Execute
    Execute --> Available
    Graph -.-> |"Explicit evaluation trigger"| Eval
```
**Figure 1**: Lazy evaluation flow bridging user operations to deferred execution graphs and explicit evaluation via `mx.eval()`.

**Sources**: [mlx/array.h:265-273](), [mlx/transforms.cpp:80-178](), [mlx/array.cpp:155-163]()

---

## Automatic Differentiation (VJP and JVP)

MLX provides composable automatic differentiation supporting both reverse-mode (`vjp`) and forward-mode (`jvp`). Every `Primitive` subclass can implement custom vector-Jacobian product (`vjp`) and Jacobian-vector product (`jvp`) methods.

```mermaid
graph LR
    subgraph "Python API Layer"
        grad["mx.grad() [python/src/transforms.cpp:69-74]()"]
        vjp["mx.vjp() [python/src/transforms.cpp:75-80]()"]
        jvp["mx.jvp() [python/src/transforms.cpp:81-85]()"]
    end

    subgraph "C++ Transform Layer"
        vjp_impl["vjp_impl() [mlx/transforms.cpp:32-45]()"]
        jvp_impl["jvp_impl() [mlx/transforms.cpp:46-59]()"]
    end

    subgraph "Code Entity Space: Primitive Layer"
        prim_vjp["Primitive::vjp() [mlx/primitives.h:88-92]()"]
        prim_jvp["Primitive::jvp() [mlx/primitives.h:80-83]()"]
    end

    grad --> vjp_impl
    vjp --> vjp_impl
    jvp --> jvp_impl
    vjp_impl --> prim_vjp
    jvp_impl --> prim_jvp
```
**Figure 2**: Mapping of Python differentiation entry points to C++ transform routines and primitive-level derivative overrides.

### Implementation Details
- **`InTracing`**: A RAII tracking structure (`mlx/transforms_impl.h`) that flags graph traversal during transformation tracing, preventing premature pruning of intermediate nodes.
- **Custom Primitives**: Users can define custom gradients by registering primitives or using functional transform hooks.

**Sources**: [mlx/primitives.h:80-92](), [mlx/transforms.cpp:32-59](), [python/src/transforms.cpp:69-85](), [mlx/transforms_impl.h:24-49]()

---

## JIT Compilation and Graph Optimization

The `mx.compile` transformation traces a Python function into an optimized computation graph, applies simplification and operator fusion passes, and caches the generated kernel library.

```mermaid
graph TB
    PythonFn["Python Function [docs/src/usage/compile.rst:23-25]()"]
    Decorator["@mx.compile [docs/src/usage/compile.rst:34-37]()"]
    Trace["Graph Tracing [mlx/compile.cpp:50-65]()"]
    Optimize["Optimization Passes [mlx/compile.cpp:69-79]()"]
    Fusion["Kernel Fusion [mlx/compile.cpp:77-79]()"]
    Compiled["Compiled Primitive [mlx/compile.cpp:81-150]()"]
    Cache["Kernel Cache [docs/src/usage/compile.rst:44-46]()"]

    PythonFn --> Decorator
    Decorator --> Trace
    Trace --> Optimize
    Optimize --> Fusion
    Fusion --> Compiled
    Compiled --> Cache
```
**Figure 3**: Compilation and optimization pipeline for `mx.compile`.

### Key Optimization Mechanics
- **`is_fusable()`**: Evaluates whether adjacent unary, binary, or broadcast operations can be merged into a single kernel launch to minimize memory round-trips [mlx/compile.cpp:77-79]().
- **Implicit Output Capture**: Supports capturing mutable state or module parameters via `outputs=` parameters during compilation [docs/src/usage/compile.rst:215-236]().

**Sources**: [mlx/compile.cpp:50-150](), [docs/src/usage/compile.rst:23-236]()

---

## Multi-Backend Execution and Stream Dispatch

MLX decouples high-level array operations from hardware through a backend abstraction layer. Primitives implement hardware-specific dispatch methods (`eval_cpu` and `eval_gpu`), allowing code to run seamlessly across Apple Silicon (Metal), NVIDIA GPUs (CUDA), and multi-core CPUs.

```mermaid
graph TB
    subgraph "Operation Layer"
        Op["array operations<br/>(arange, reshape, add) [mlx/ops.h:23-149]()"]
    end

    subgraph "Code Entity Space: Primitive Layer"
        Prim["Primitive [mlx/primitives.h:49-125]()"]
        eval_cpu["Primitive::eval_cpu() [mlx/primitives.h:70-72]()"]
        eval_gpu["Primitive::eval_gpu() [mlx/primitives.h:73-75]()"]
    end

    subgraph "Backend Implementations"
        Metal["Metal Backend [mlx/backend/metal/primitives.cpp:30-61]()"]
        CUDA["CUDA Backend"]
        CPU["CPU Backend"]
    end

    Op --> Prim
    Prim --> eval_cpu
    Prim --> eval_gpu
    eval_cpu --> CPU
    eval_gpu --> Metal
    eval_gpu --> CUDA
```
**Figure 4**: Dispatch architecture from high-level operations through primitive virtual functions to backend-specific implementations.

### Unified Memory Model
Unlike frameworks requiring explicit `.to('cuda')` or `.to('cpu')` transfers, MLX arrays reside in shared unified memory (on supported platforms), permitting zero-copy access across CPU and GPU execution contexts [docs/src/index.rst:20-26]().

**Sources**: [mlx/primitives.h:49-125](), [mlx/backend/metal/primitives.cpp:30-61](), [docs/src/index.rst:20-26]()

---

## Rich Operations API and NumPy Interoperability

MLX provides an extensive suite of mathematical, reduction, manipulation, and indexing operations that mirror NumPy conventions.

### Core Operation Categories
- **Creation & Initialization**: Functions like `arange`, `zeros`, `ones`, and `full` initialize lazy array nodes [mlx/ops.h:23-116]().
- **Shape Manipulation**: Zero-copy views are generated using `reshape`, `transpose`, `squeeze`, and `expand_dims` [mlx/ops.h:148-189]().
- **Indexing & Slicing**: Advanced slicing, `take`, `put_along_axis`, and the `array.at[]` syntactic sugar allow flexible tensor manipulation [docs/src/python/ops.rst:176-192]().

**Sources**: [mlx/ops.h:23-196](), [docs/src/python/ops.rst:1-212]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/CMakeLists.txt](mlx/CMakeLists.txt)
- [mlx/array.cpp](mlx/array.cpp)
- [mlx/array.h](mlx/array.h)
- [mlx/device.cpp](mlx/device.cpp)
- [mlx/device.h](mlx/device.h)
- [mlx/mlx.h](mlx/mlx.h)
- [mlx/transforms.cpp](mlx/transforms.cpp)
- [mlx/types/bf16.h](mlx/types/bf16.h)
- [mlx/types/fp16.h](mlx/types/fp16.h)
- [python/mlx/__array_api_info.py](python/mlx/__array_api_info.py)
- [python/src/CMakeLists.txt](python/src/CMakeLists.txt)
- [python/src/mlx.cpp](python/src/mlx.cpp)
- [tests/array_tests.cpp](tests/array_tests.cpp)
- [tests/autograd_tests.cpp](tests/autograd_tests.cpp)
- [tests/device_tests.cpp](tests/device_tests.cpp)

</details>



## Purpose and Scope

This document provides an architectural overview of MLX, describing how the system is organized into layers from the Python user interface down to hardware execution. It covers the core abstractions (`array`, `Primitive`), the execution model (lazy evaluation, graph construction), the primitive dispatch mechanism, and the multi-backend architecture that enables execution on Metal (Apple Silicon), CUDA (NVIDIA), and CPU devices.

For information about specific operations and their implementations, see [Operations API and Type System](#2.2). For details on automatic differentiation and graph transformations, see [Automatic Differentiation and Transforms](#3). For backend-specific implementation details, see [Backend Architecture](#4).

---

## System Layers

MLX is organized into distinct layers, each with specific responsibilities. The architecture enables hardware-agnostic array programming in Python while dispatching efficiently to device-specific implementations through a shared C++ core.

**MLX System Layers**

```mermaid
graph TB
    subgraph Layer1["Layer 1: Python API (mlx.core, mlx.nn)"]
        UserCode["User Code:<br/>x = mx.array([1,2,3])<br/>y = mx.sin(x)"]
        CoreAPI["mlx.core functions:<br/>add(), matmul(), reshape()"]
        NNModule["mlx.nn.Module<br/>mlx.nn.Linear, etc"]
        FastOps["mlx.core.fast:<br/>metal_kernel(), RMSNorm"]
    end
    
    subgraph Layer2["Layer 2: Python-C++ Bindings (python/src/)"]
        InitOps["init_ops() in ops.cpp"]
        InitArray["init_array() in array.cpp"]
        NBModule["NB_MODULE(core, m)<br/>mlx.cpp:28"]
    end
    
    subgraph Layer3["Layer 3: C++ Core (mlx/)"]
        ArrayClass["mlx::core::array<br/>array.h, array.cpp"]
        OpsFunctions["mlx::core::add()<br/>mlx::core::matmul()<br/>ops.h, ops.cpp"]
        PrimitiveClasses["Add, Matmul, etc<br/>primitives.h, primitives.cpp"]
        EvalImpl["eval_impl()<br/>transforms.cpp:80"]
    end
    
    subgraph Layer4["Layer 4: Primitive Virtual Methods"]
        EvalCPU["virtual void eval_cpu()"]
        EvalGPU["virtual void eval_gpu()"]
        VJP["virtual vector<array> vjp()"]
        JVP["virtual vector<array> jvp()"]
    end
    
    subgraph Layer5["Layer 5: Backend Implementations"]
        MetalPrim["Add::eval_gpu()<br/>backend/metal/primitives.cpp"]
        CUDAPrim["Add::eval_gpu()<br/>backend/cuda/primitives.cu"]
        CPUPrim["Add::eval_cpu()<br/>backend/common/binary.cpp"]
    end
    
    UserCode --> CoreAPI
    CoreAPI --> InitOps
    NNModule --> InitArray
    FastOps --> InitOps
    
    InitOps --> NBModule
    InitArray --> NBModule
    NBModule --> OpsFunctions
    
    OpsFunctions --> PrimitiveClasses
    ArrayClass --> EvalImpl
    EvalImpl --> PrimitiveClasses
    
    PrimitiveClasses --> EvalCPU
    PrimitiveClasses --> EvalGPU
    PrimitiveClasses --> VJP
    PrimitiveClasses --> JVP
    
    EvalGPU --> MetalPrim
    EvalGPU --> CUDAPrim
    EvalCPU --> CPUPrim
```

Sources: [mlx/array.h:27-235](), [mlx/transforms.cpp:80-210](), [python/src/mlx.cpp:28-57](), [mlx/device.h:14-33]()

### Layer Responsibilities

| Layer | Components | Responsibilities |
|-------|-----------|-----------------|
| **Python API** | `mlx.core`, `mlx.nn`, `mlx.core.fast` | User-facing operations, neural network primitives, optimized ops |
| **Python Bindings** | Nanobind (`python/src/mlx.cpp`) | Bridge Python and C++, handle array conversions, module initialization |
| **C++ Core** | `array`, operations, `Primitive`, transforms | Computational graph construction, operation definitions, transformations |
| **Backend Abstraction** | `eval_cpu`, `eval_gpu` methods | Device-agnostic primitive interface |
| **Hardware Backends** | Metal, CUDA, CPU implementations | Device-specific kernel execution, memory management |

Sources: [python/src/mlx.cpp:28-57](), [mlx/array.h:27-235](), [mlx/device.cpp:11-64]()

---

## Core Abstractions

### The `array` Class as Graph Node

The `array` class (`mlx::core::array`) is the fundamental data structure in MLX. Each array instance represents a node in a computational directed acyclic graph (DAG). Arrays do not immediately compute values upon creation; instead, they store metadata and graph connectivity via a shared `ArrayDesc` descriptor [mlx/array.h:27-30]().

**`array` Internal Structure and Code Entities**

```mermaid
graph TB
    ArrayInstance["array<br/>mlx::core::array"]
    ArrayDescPtr["array_desc_<br/>std::shared_ptr&lt;ArrayDesc&gt;"]
    
    subgraph ArrayDesc["ArrayDesc struct (mlx/array.h)"]
        ShapeField["shape: Shape"]
        DtypeField["dtype: Dtype"]
        StatusField["status: Status"]
        PrimField["primitive:<br/>std::shared_ptr&lt;Primitive&gt;"]
        InputsField["inputs: std::vector&lt;array&gt;"]
        SiblingsField["siblings: std::vector&lt;array&gt;"]
        BufferField["data: std::shared_ptr&lt;Data&gt;"]
    end
    
    ArrayInstance --> ArrayDescPtr
    ArrayDescPtr --> ShapeField
    ArrayDescPtr --> DtypeField
    ArrayDescPtr --> StatusField
    ArrayDescPtr --> PrimField
    ArrayDescPtr --> InputsField
    ArrayDescPtr --> SiblingsField
    ArrayDescPtr --> BufferField
```

Sources: [mlx/array.h:27-234](), [mlx/array.cpp:19-40]()

Key `array` member functions:

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `array(Shape, Dtype, shared_ptr<Primitive>, vector<array>)` | Construct graph node | [mlx/array.cpp:19-40]() |
| `shape()`, `dtype()`, `ndim()`, `size()` | Query metadata | [mlx/array.h:109-156]() |
| `status()` | Check evaluation state | [mlx/array.h:27-160]() |
| `primitive()`, `inputs()` | Graph connectivity | [mlx/array.h:27-234]() |
| `eval()` | Trigger lazy evaluation | [mlx/array.cpp:155-162]() |
| `id()` | Unique descriptor identifier | [mlx/array.h:231-234]() |

Sources: [mlx/array.h:109-234](), [mlx/array.cpp:19-162]()

#### Array Status States

Arrays progress through different states during their lifecycle:

| Status | Description | Data Available |
|--------|-------------|----------------|
| `unscheduled` | Computational node not yet evaluated | No |
| `evaluated` | Added to evaluation tape, execution pending/in-flight | Varies (managed via `event`) |
| `available` | Computation complete, data resident in memory | Yes [mlx/array.cpp:132-143]() |

Sources: [mlx/array.cpp:132-162]()

### The `Primitive` Class and Backend Dispatch

Each operation in MLX is backed by a `Primitive` subclass [mlx/transforms.cpp:51-59](). Primitives define how computations are executed across different hardware backends by overriding `eval_cpu()` and `eval_gpu()`.

```mermaid
graph TB
    PrimitiveBase["Primitive<br/>mlx/primitives.h"]
    
    EvalMethods["eval_cpu(const vector&lt;array&gt;&, vector&lt;array&gt;&)<br/>eval_gpu(const vector&lt;array&gt;&, vector&lt;array&gt;&)"]
    TransformMethods["vjp() / jvp() / vmap()"]
    Metadata["stream() / device() / name()"]
    
    PrimitiveBase --> EvalMethods
    PrimitiveBase --> TransformMethods
    PrimitiveBase --> Metadata
```

Sources: [mlx/transforms.cpp:51-59]()

---

## Operation Flow and Lazy Evaluation

MLX uses a lazy evaluation execution model. Operations construct a computational graph (DAG) of `array` nodes without executing them immediately [mlx/array.cpp:19-40](). Computation is triggered explicitly via `mx.eval()` or implicitly when array values are accessed (e.g., via `.item()`) [mlx/array.cpp:155-162]().

### Evaluation Pipeline: `eval_impl`

When evaluation is triggered, `eval_impl()` builds an execution tape using a depth-first search (DFS) traversal followed by a breadth-first topological sort [mlx/transforms.cpp:80-210]().

**Evaluation Flow and Code Execution Map**

```mermaid
graph TD
    UserEval["User Call: mx.eval(outputs)<br/>array.cpp:155"]
    EvalImpl["eval_impl(outputs, async)<br/>transforms.cpp:80"]
    
    subgraph GraphTraversal ["Graph Analysis & Traversal"]
        Synchronizer["Create Synchronizer Primitive<br/>transforms.cpp:95"]
        DFS["DFS Stack Traversal<br/>transforms.cpp:114"]
        DegreeCount["Count Input Degrees<br/>transforms.cpp:157"]
        FenceCheck["Check Cross-Stream Fences<br/>transforms.cpp:144"]
    end
    
    subgraph TapeExecution ["Tape Dispatch Loop"]
        BuildTape["Topological Tape Construction<br/>transforms.cpp:180"]
        Dispatch["Dispatch Primitive<br/>eval_cpu() / eval_gpu()"]
        SetData["Allocate & Assign Buffer<br/>array.cpp:169"]
        MarkAvailable["Set Status = available<br/>array.cpp:139"]
    end
    
    UserEval --> EvalImpl
    EvalImpl --> Synchronizer
    Synchronizer --> DFS
    DFS --> DegreeCount
    DegreeCount --> FenceCheck
    FenceCheck --> BuildTape
    BuildTape --> Dispatch
    Dispatch --> SetData
    SetData --> MarkAvailable
```

Sources: [mlx/transforms.cpp:80-210](), [mlx/array.cpp:132-177]()

---

## Device and Stream Abstraction

MLX decouples execution from hardware via `Device` and `Stream` abstractions [mlx/device.h:14-33]().

- **`Device`**: Represents a physical device type (`Device::cpu` or `Device::gpu`) and index [mlx/device.h:14-26]().
- **`Stream`**: Represents a sequence of execution tasks assigned to a specific device.

```mermaid
graph TB
    DeviceStruct["Device struct<br/>mlx/device.h"]
    CpuDevice["Device::cpu (index)"]
    GpuDevice["Device::gpu (index)"]
    
    DefaultDev["default_device()<br/>device.cpp:16"]
    SetDev["set_default_device()<br/>device.cpp:20"]
    DeviceInfo["device_info()<br/>device.cpp:50"]
    
    DeviceStruct --> CpuDevice
    DeviceStruct --> GpuDevice
    DefaultDev --> DeviceStruct
    SetDev --> DeviceStruct
    DeviceInfo --> DeviceStruct
```

Sources: [mlx/device.h:14-63](), [mlx/device.cpp:11-64]()

---

## Backend Selection

The backend is determined dynamically based on the device associated with a primitive's target `Stream` [mlx/array.cpp:30-39](). During `eval_impl()`, MLX invokes either `eval_cpu()` or `eval_gpu()` depending on whether the stream points to a CPU or GPU device [mlx/transforms.cpp:51-57]().

Sources: [mlx/array.cpp:30-40](), [mlx/transforms.cpp:51-59]()

---

# Page: Contributing and Development Workflow

# Contributing and Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/other.md](.github/ISSUE_TEMPLATE/other.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [benchmarks/cpp/time_utils.h](benchmarks/cpp/time_utils.h)
- [benchmarks/python/batch_matmul_bench.py](benchmarks/python/batch_matmul_bench.py)
- [benchmarks/python/conv3d_bench.py](benchmarks/python/conv3d_bench.py)
- [docs/src/dev/extensions.rst](docs/src/dev/extensions.rst)
- [docs/src/dev/mlx_in_cpp.rst](docs/src/dev/mlx_in_cpp.rst)
- [examples/cmake_project/CMakeLists.txt](examples/cmake_project/CMakeLists.txt)
- [examples/cmake_project/README.md](examples/cmake_project/README.md)
- [examples/cmake_project/example.cpp](examples/cmake_project/example.cpp)
- [examples/export/CMakeLists.txt](examples/export/CMakeLists.txt)
- [examples/export/eval_mlp.cpp](examples/export/eval_mlp.cpp)
- [examples/export/train_mlp.cpp](examples/export/train_mlp.cpp)
- [examples/extensions/CMakeLists.txt](examples/extensions/CMakeLists.txt)
- [examples/extensions/README.md](examples/extensions/README.md)
- [examples/extensions/axpby/axpby.cpp](examples/extensions/axpby/axpby.cpp)
- [examples/extensions/axpby/axpby.h](examples/extensions/axpby/axpby.h)
- [examples/extensions/bindings.cpp](examples/extensions/bindings.cpp)
- [examples/extensions/mlx_sample_extensions/__init__.py](examples/extensions/mlx_sample_extensions/__init__.py)
- [examples/extensions/setup.py](examples/extensions/setup.py)
- [examples/extensions/test.py](examples/extensions/test.py)
- [mlx.pc.in](mlx.pc.in)
- [mlx/backend/metal/kernels/steel/conv/kernels/steel_conv_3d.metal](mlx/backend/metal/kernels/steel/conv/kernels/steel_conv_3d.metal)
- [mlx/backend/metal/kernels/steel/conv/loaders/loader_channel_l.h](mlx/backend/metal/kernels/steel/conv/loaders/loader_channel_l.h)
- [mlx/backend/metal/kernels/steel/conv/loaders/loader_channel_n.h](mlx/backend/metal/kernels/steel/conv/loaders/loader_channel_n.h)
- [mlx/backend/metal/kernels/steel/conv/loaders/loader_general.h](mlx/backend/metal/kernels/steel/conv/loaders/loader_general.h)
- [mlx/backend/metal/kernels/steel/conv/params.h](mlx/backend/metal/kernels/steel/conv/params.h)
- [python/src/convert.h](python/src/convert.h)
- [python/src/small_vector.h](python/src/small_vector.h)
- [tests/custom_vjp_tests.cpp](tests/custom_vjp_tests.cpp)
- [tests/einsum_tests.cpp](tests/einsum_tests.cpp)

</details>



## Purpose and Scope
This document specifies the contribution standards, automated quality controls, developer tooling, and the technical architecture for authoring custom C++ and Metal extensions in MLX. It serves as an onboarding guide for core contributors and third-party extension developers looking to integrate natively compiled primitives, operations, and Python bindings against the MLX core runtime.

---

## 1. Contribution Guidelines and Community Standards

MLX maintains strict technical standards to ensure stability, performance portability across Apple Silicon and CPU backends, and long-term maintainability. Contributions must adhere to the architectural patterns established in the repository.

### Contribution Expectations
* **Technical Quality and Correctness:** Submissions must be mathematically and computationally sound, handling edge cases such as empty arrays, broadcasting rules, and dtype promotion.
* **Testing:** All pull requests require comprehensive automated tests. Existing Python test suites are executed via `python3 python/tests/run.py` [CONTRIBUTING.md:86-86](). New features require corresponding C++ or Python unit tests.
* **Performance:** Performance-sensitive changes require comparative benchmarking against the `main` branch, including reproduction scripts [CONTRIBUTING.md:63-64]().
* **AI Usage Disclosure:** Contributions utilizing AI-assisted coding tools must explicitly disclose AI usage in the pull request template [-.github/pull_request_template.md:1-3]() and maintain human accountability for code correctness [CONTRIBUTING.md:31-36]().

Sources: [CONTRIBUTING.md:1-97](), [-.github/pull_request_template.md:1-3]()

---

## 2. Code Formatting and Pre-commit Hooks

To enforce uniform coding style across C++, Python, and CMake files, MLX uses `pre-commit` hooks. Developers must run formatting checks before submitting pull requests [CONTRIBUTING.md:72-72]().

### Pre-commit Configuration Overview
The hook definitions in [.pre-commit-config.yaml]() dictate automated static checks and formatters:

| Hook ID | Repository | Target Files | Purpose |
| :--- | :--- | :--- | :--- |
| `check-yaml` | `pre-commit/pre-commit-hooks` | `*.yaml` | Validates YAML syntax integrity [.pre-commit-config.yaml:5-5]() |
| `clang-format` | `pre-commit/mirrors-clang-format` | `\.(h\|cpp)$` | Enforces C++ formatting guidelines [.pre-commit-config.yaml:8-12]() |
| `black` | `psf/black-pre-commit-mirror` | Python files | Formats Python source code using mypyc-compiled black [.pre-commit-config.yaml:13-17]() |
| `isort` | `pycqa/isort` | Python files | Sorts Python imports following the black profile [.pre-commit-config.yaml:19-24]() |
| `cmake-format` | `cheshirekow/cmake-format-precommit` | CMake files | Standardizes CMake script formatting [.pre-commit-config.yaml:25-28]() |

To install and run hooks locally:
```shell
pip install pre-commit
pre-commit install
pre-commit run --all
```

Sources: [.pre-commit-config.yaml:1-28](), [CONTRIBUTING.md:72-77]()

---

## 3. Developer Tooling and Agent Instructions

The repository includes explicit instruction files (`AGENTS.md` and `CLAUDE.md`) at the root level to guide automated coding agents and LLM-assisted workflows. These files codify repository-specific knowledge, such as build commands, test invocation protocols, compiler flags, and memory management conventions, ensuring that automated tooling operates within MLX's safety and architectural constraints.

Sources: [AGENTS.md:1-1](), [CLAUde.md:1-1]()

---

## 4. Building C++ and Metal Extensions against MLX

MLX permits developers to extend the framework with custom operations implemented in C++ (for CPU execution) and Metal (for Apple Silicon GPU execution), binding them to Python via `nanobind`.

### Architecture of a Custom Extension
Extending MLX requires implementing three main layers:
1. **Frontend Operation:** A C++ function taking `mx::array` arguments that performs shape broadcasting, type promotion, and constructs an instance of a custom `mx::Primitive` [docs/src/dev/extensions.rst:45-86]().
2. **Primitive Class (`mx::Primitive`):** A subclass defining evaluation rules (`eval_cpu`, `eval_gpu`), automatic differentiation (`jvp`, `vjp`), and vectorization (`vmap`) [docs/src/dev/extensions.rst:103-156]().
3. **Backend Kernels:** Native CPU lambdas or Metal compute shaders (`.metal`) compiled into a `.metallib` archive [examples/extensions/CMakeLists.txt:54-70]().

```mermaid
graph TD
    subgraph "Python Frontend"
        PyCall["Python API Call"] --> Nanobind["nanobind Module Binding (_ext)"]
    end

    subgraph "C++ Extension Layer"
        Nanobind --> OpFunc["mx::array axpby()"]
        OpFunc --> Prim["class Axpby : public mx::Primitive"]
    end

    subgraph "Backend Dispatch"
        Prim -->|CPU Execution| EvalCPU["Axpby::eval_cpu()"]
        Prim -->|GPU Execution| EvalGPU["Axpby::eval_gpu()"]
        EvalCPU --> CPUEncoder["mx::cpu::get_command_encoder()"]
        EvalGPU --> MetalDev["mx::metal::device"]
    end

    subgraph "Hardware Kernels"
        CPUEncoder --> CPULambda["CPU Lambda Dispatch"]
        MetalDev --> MetalLib["mlx_ext.metallib (axpby.metal)"]
    end

    Sources: [docs/src/dev/extensions.rst:1-187](), [examples/extensions/CMakeLists.txt:1-86](), [examples/extensions/axpby/axpby.cpp:1-194]()
```

### Implementing the Primitive and Operation
The custom primitive `Axpby` inherits from `mx::Primitive` and implements evaluation across devices [examples/extensions/axpby/axpby.h:35-88]():

```cpp
class Axpby : public mx::Primitive {
 public:
  explicit Axpby(mx::Stream stream, float alpha, float beta)
      : mx::Primitive(stream), alpha_(alpha), beta_(beta) {};

  void eval_cpu(const std::vector<mx::array>& inputs, std::vector<mx::array>& outputs) override;
  void eval_gpu(const std::vector<mx::array>& inputs, std::vector<mx::array>& outputs) override;
  
  std::vector<mx::array> jvp(...) override;
  std::vector<mx::array> vjp(...) override;
  std::pair<std::vector<mx::array>, std::vector<int>> vmap(...) override;
  
  const char* name() const override { return "Axpby"; }
  bool is_equivalent(const mx::Primitive& other) const override;
 private:
  float alpha_;
  float beta_;
};
``` [examples/extensions/axpby/axpby.h:35-88]()

### CMake Build Configuration
Extensions discover the MLX installation using CMake package configuration [examples/extensions/CMakeLists.txt:31-36]() and compile Metal shading libraries via helper macros [examples/extensions/CMakeLists.txt:54-70]():

```cmake
execute_process(
  COMMAND "${Python_EXECUTABLE}" -m mlx --cmake-dir
  OUTPUT_STRIP_TRAILING_WHITESPACE
  OUTPUT_VARIABLE MLX_ROOT)
find_package(MLX CONFIG REQUIRED)

if(MLX_BUILD_METAL)
  mlx_build_metallib(
    TARGET mlx_ext_metallib
    TITLE mlx_ext
    SOURCES ${CMAKE_CURRENT_LIST_DIR}/axpby/axpby.metal
    OUTPUT_DIRECTORY ${CMAKE_LIBRARY_OUTPUT_DIRECTORY})
endif()
``` [examples/extensions/CMakeLists.txt:31-70]()

Python bindings are packaged using `setuptools` and `mlx.extension` [examples/extensions/setup.py:8-18]() via nanobind [examples/extensions/CMakeLists.txt:73-82]().

Sources: [docs/src/dev/extensions.rst:1-187](), [examples/extensions/CMakeLists.txt:1-86](), [examples/extensions/axpby/axpby.cpp:1-194](), [examples/extensions/axpby/axpby.h:1-90](), [examples/extensions/setup.py:1-18]()

---

# Page: Core Array System

# Core Array System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/ops.rst](docs/src/python/ops.rst)
- [mlx/array.cpp](mlx/array.cpp)
- [mlx/array.h](mlx/array.h)
- [mlx/backend/metal/primitives.cpp](mlx/backend/metal/primitives.cpp)
- [mlx/ops.cpp](mlx/ops.cpp)
- [mlx/ops.h](mlx/ops.h)
- [mlx/primitives.cpp](mlx/primitives.cpp)
- [mlx/primitives.h](mlx/primitives.h)
- [mlx/transforms.cpp](mlx/transforms.cpp)
- [mlx/types/bf16.h](mlx/types/bf16.h)
- [mlx/types/fp16.h](mlx/types/fp16.h)
- [python/src/ops.cpp](python/src/ops.cpp)
- [python/tests/test_autograd.py](python/tests/test_autograd.py)
- [python/tests/test_ops.py](python/tests/test_ops.py)
- [tests/array_tests.cpp](tests/array_tests.cpp)
- [tests/autograd_tests.cpp](tests/autograd_tests.cpp)
- [tests/ops_tests.cpp](tests/ops_tests.cpp)

</details>



## Purpose and Scope

This document provides a high-level overview of the core array system in MLX, which serves as the fundamental foundation for all data representation, operations, primitive dispatch, and execution graphs across hardware backends. 

For detailed technical explanations, implementation specifics, and deep dives, refer to the following child pages:
- [Array Data Structure and Memory Model](#2.1) — Detailed coverage of the `mlx::core::array` class, `ArrayDesc` structure, shared buffer system, lazy evaluation model, and array lifecycle states [mlx/array.h:27-235]().
- [Operations API and Type System](#2.2) — Documentation on core arithmetic, reshaping, slicing, broadcasting operations, type promotion rules, and `Dtype` definitions [mlx/ops.h:15-195]().
- [Primitives System and Backend Dispatch](#2.3) — Explanation of the `Primitive` base class, `eval_cpu` and `eval_gpu` dispatch mechanisms, primitive class hierarchies, and execution mapping [mlx/primitives.h:48-125]().
- [Python Bindings and Indexing](#2.4) — Details on Nanobind integration, the Python-C++ boundary, indexing systems, `array.at[]` APIs, pytree utilities, and NumPy interoperability [python/src/ops.cpp:60-155]().

---

## High-Level Architecture

The core array system bridges high-level mathematical expressions with efficient hardware execution through a layered architecture. User operations construct a lazy computation graph of `array` nodes [mlx/array.h:27-235]() backed by `Primitive` instances [mlx/primitives.h:49-125](), which are subsequently evaluated and dispatched to target hardware backends [mlx/transforms.cpp:80-294]().

Title: Core Architecture and Component Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        A["User Operation"] --> B["Lazy Computation Graph"]
        B --> C["Hardware Execution"]
    end
    
    subgraph "Code Entity Space"
        Array["mlx::core::array<br/>[mlx/array.h:27-235]()"]
        Desc["mlx::core::ArrayDesc<br/>[mlx/array.h]()"]
        Prim["mlx::core::Primitive<br/>[mlx/primitives.h:49-125]()"]
        CPU["Primitive::eval_cpu()<br/>[mlx/primitives.h:70-72]()"]
        GPU["Primitive::eval_gpu()<br/>[mlx/primitives.h:73-75]()"]
    end
    
    Array -->|"wraps"| Desc
    Desc -->|"has_primitive"| Prim
    Prim -->|"dispatches"| CPU
    Prim -->|"disponds"| GPU
```
Sources: [mlx/array.h:27-235](), [mlx/primitives.h:49-125](), [mlx/transforms.cpp:80-294]()

---

## 2.1 Array Data Structure and Memory Model

The fundamental building block in MLX is the `array` class [mlx/array.h:27-235](), which acts as a lightweight wrapper around a shared `ArrayDesc` descriptor. This design enables efficient copying, view creation, and reference sharing. Arrays participate in a lazy evaluation framework where memory allocation and computation are deferred until explicitly triggered via `eval()` [mlx/array.h:157-158]() or when data is accessed.

Arrays transition through three primary states during their lifecycle: `unscheduled`, `evaluated`, and `available` [mlx/array.h:387-401](). Shared buffer management is handled via `allocator::Buffer` objects coupled with custom deleters [mlx/array.h:11-22](), supporting zero-copy views, slicing, and transposition.

For details, see [Array Data Structure and Memory Model](#2.1).

Sources: [mlx/array.h:27-235](), [mlx/array.cpp:19-206]()

---

## 2.2 Operations API and Type System

MLX provides a comprehensive suite of core operations spanning arithmetic, reshaping, transposition, reduction, and linear algebra [mlx/ops.h:15-195](). Operations do not immediately execute calculations; instead, they construct graph nodes that bind inputs to appropriate `Primitive` operations.

The type system defines strict promotion rules and data types (`Dtype`), ensuring numerical consistency across mixed-precision calculations and interactions with external libraries like NumPy [python/src/ops.cpp:30-41]().

Title: Subsystem Interaction and Lifecycle Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        L1["Operation Creation"] --> L2["Lazy Evaluation"] --> L3["Hardware Dispatch"]
    end
    
    subgraph "Code Entity Space"
        E1["mlx::core::array<br/>[mlx/array.h:27]()"] --> E2["mlx::core::eval_impl()<br/>[mlx/transforms.cpp:80]()"]
        E2 --> E3["mlx::core::Primitive::eval_gpu()<br/>[mlx/primitives.h:73]()"]
    end
    
    L1 -.-> E1
    L2 -.-> E2
    L3 -.-> E3
```
Sources: [mlx/ops.h:15-195](), [mlx/array.h:27](), [mlx/transforms.cpp:80](), [mlx/primitives.h:73]()

For details, see [Operations API and Type System](#2.2).

Sources: [mlx/ops.h:15-195](), [python/src/ops.cpp:30-58]()

---

## 2.3 Primitives System and Backend Dispatch

At the heart of execution is the `Primitive` base class [mlx/primitives.h:48-125](), which represents a distinct computational operation (e.g., `Abs`, `Add`, `AddMM`). Each primitive defines backend-specific evaluation methods: `eval_cpu` for CPU execution and `eval_gpu` for accelerator execution (such as Metal on Apple Silicon or CUDA on NVIDIA GPUs) [mlx/primitives.h:70-75]().

Specialized subclasses inherit from `Primitive` or `UnaryPrimitive` [mlx/primitives.h:127-153]() to implement automatic differentiation (`jvp`, `vjp`) [mlx/primitives.h:78-93]() and vectorization (`vmap`) [mlx/primitives.h:100-102]().

For details, see [Primitives System and Backend Dispatch](#2.3).

Sources: [mlx/primitives.h:48-125]()

---

## 2.4 Python Bindings and Indexing

The Python frontend interacts with the C++ core via Nanobind bindings [python/src/ops.cpp:8-25](), bridging Python objects to native `array` and `Primitive` instances. This layer provides seamless support for advanced indexing (slices, integer arrays, boolean masks), the `array.at[]` update API, tree traversal utilities (`pytrees`), and zero-copy NumPy interoperability via data buffer protocols.

For details, see [Python Bindings and Indexing](#2.4).

Sources: [python/src/ops.cpp:8-155]()

---

# Page: Array Data Structure and Memory Model

# Array Data Structure and Memory Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/memory_management.rst](docs/src/python/memory_management.rst)
- [mlx/array.cpp](mlx/array.cpp)
- [mlx/array.h](mlx/array.h)
- [mlx/backend/no_gpu/allocator.cpp](mlx/backend/no_gpu/allocator.cpp)
- [mlx/memory.cpp](mlx/memory.cpp)
- [mlx/transforms.cpp](mlx/transforms.cpp)
- [mlx/types/bf16.h](mlx/types/bf16.h)
- [mlx/types/fp16.h](mlx/types/fp16.h)
- [tests/allocator_tests.cpp](tests/allocator_tests.cpp)
- [tests/array_tests.cpp](tests/array_tests.cpp)
- [tests/autograd_tests.cpp](tests/autograd_tests.cpp)

</details>



This page documents the `array` class, the core data structure in MLX. It explains the internal architecture, memory management through shared buffers, lazy evaluation mechanics, and array lifecycle from construction to execution.

**Related Pages:**
- Array operations and type system: see page 2.2 (Operations API and Type System)
- Primitive execution and backend dispatch: see page 2.3 (Primitives System and Backend Dispatch)
- Python bindings and indexing: see page 2.4 (Python Bindings and Indexing)

## Array Class Overview

The `array` class at [mlx/array.h:27]() is a node in a lazy computation graph. Arrays defer data materialization until evaluation, recording only the operation (via a `Primitive` pointer) and input arrays. This lazy evaluation model enables automatic differentiation, graph optimization, and multi-backend execution.

**Core Responsibilities:**
- Store array metadata: `shape`, `dtype`, `strides`
- Reference the `Primitive` that computes this array
- Hold input array pointers (edges in computation graph)
- Manage shared buffer ownership through reference counting
- Track evaluation status: `unscheduled` → `evaluated` → `available`
- Synchronize cross-stream execution via `Event` objects

Sources: [mlx/array.h:27-156](), [mlx/array.cpp:19-40]()

```mermaid
graph TB
    subgraph "array class"
        array_obj["array<br/>(mlx/array.h:27)"]
        array_desc_member["array_desc_<br/>std::shared_ptr&lt;ArrayDesc&gt;"]
    end
    
    subgraph "ArrayDesc struct"
        ArrayDesc["ArrayDesc"]
        shape["shape: Shape"]
        strides["strides: Strides"]
        size["size: size_t"]
        dtype["dtype: Dtype"]
        primitive["primitive: shared_ptr&lt;Primitive&gt;"]
        status["status: Status"]
        event["event: Event"]
        is_tracer["is_tracer: bool"]
        data_ptr["data: shared_ptr&lt;Data&gt;"]
        offset["offset: int64_t"]
        data_size["data_size: size_t"]
        flags["flags: Flags"]
        inputs["inputs: vector&lt;array&gt;"]
        siblings["siblings: vector&lt;array&gt;"]
        position["position: uint32_t"]
    end
    
    subgraph "Data struct"
        Data["Data"]
        buffer["buffer: allocator::Buffer"]
        deleter["d: Deleter"]
    end
    
    array_obj --> array_desc_member
    array_desc_member --> ArrayDesc
    ArrayDesc --> shape
    ArrayDesc --> strides
    ArrayDesc --> size
    ArrayDesc --> dtype
    ArrayDesc --> primitive
    ArrayDesc --> status
    ArrayDesc --> event
    ArrayDesc --> is_tracer
    ArrayDesc --> data_ptr
    ArrayDesc --> offset
    ArrayDesc --> data_size
    ArrayDesc --> flags
    ArrayDesc --> inputs
    ArrayDesc --> siblings
    ArrayDesc --> position
    
    data_ptr --> Data
    Data --> buffer
    Data --> deleter
    
    inputs -.references.-> array_obj
    siblings -.references.-> array_obj
```

**Diagram: Array Internal Structure Showing Code Entities**

The `array` class holds a single `std::shared_ptr<ArrayDesc>` member called `array_desc_`. The `ArrayDesc` struct contains all metadata and graph connectivity. The `data` member points to a `Data` struct, which wraps the `allocator::Buffer` containing actual memory.

Sources: [mlx/array.h:27-156](), [mlx/array.cpp:19-40]()

## Data and Memory Management

### Data Structure

The `array::Data` struct wraps the actual memory buffer and manages its lifetime through RAII:

- **Not copyable**: Copy constructor and assignment operator are deleted.
- **Movable**: Move constructor transfers ownership.
- **RAII-based**: Destructor automatically invokes the associated deleter.
- **Custom deleters**: Supports external memory via custom `Deleter` functions.
- **Shared ownership**: Multiple arrays can reference the same `Data` object via `std::shared_ptr`.

The `Deleter` type is defined as `std::function<void(allocator::Buffer)>` at [mlx/array.h:22]().

Sources: [mlx/array.h:22](), [mlx/array.h:112-117]()

### Allocator Interface

Memory allocation is abstracted through the `allocator::Allocator` pure virtual class defined at [mlx/backend/no_gpu/allocator.cpp:37-79]():

**Core Virtual Methods:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `malloc` | `virtual Buffer malloc(size_t size)` | Allocate `size` bytes, return Buffer handle |
| `free` | `virtual void free(Buffer buffer)` | Free buffer allocated by this allocator |
| `size` | `virtual size_t size(Buffer buffer) const` | Return size of allocated buffer in bytes |

The `allocator::Buffer` class is a wrapper around `void*` [mlx/backend/no_gpu/allocator.cpp:174-179]().

```mermaid
graph LR
    Buffer["allocator::Buffer<br/>(mlx/backend/no_gpu/allocator.cpp:174)"]
    PtrMember["ptr_: void*"]
    RawPtrMethod["raw_ptr(): void*<br/>(line 174)"]
    
    Buffer --> PtrMember
    Buffer --> RawPtrMethod
```

**Backend Implementations:**

| Backend | File | Allocator Class | Memory Model |
|---------|------|----------------|--------------|
| **CPU** | `mlx/backend/no_gpu/allocator.cpp` | `CommonAllocator` | Standard malloc with buffer caching and tracking [mlx/backend/no_gpu/allocator.cpp:37-79]() |

The global allocator instance is accessed via `allocator::allocator()` [mlx/backend/no_gpu/allocator.cpp:170-172]().

Sources: [mlx/backend/no_gpu/allocator.cpp:37-179]()

### Setting Array Data

Arrays acquire data through primary methods:

1. **Fresh allocation**: `set_data(allocator::Buffer buffer, Deleter d)` at [mlx/array.cpp:169-177]()
2. **Shared buffer**: `copy_shared_buffer(const array& other, ...)` at [mlx/array.cpp:193-205]()
3. **External memory**: Constructor at [mlx/array.cpp:89-109]() with raw pointer and custom deleter

**The `set_data` Method ([mlx/array.cpp:169-177]()):**

```cpp
void array::set_data(allocator::Buffer buffer, Deleter d) {
  array_desc_->data = std::make_shared<Data>(buffer, d);
  array_desc_->offset = 0;
  array_desc_->data_size = size();
  array_desc_->flags.contiguous = true;
  array_desc_->flags.row_contiguous = true;
  auto max_dim = std::max_element(shape().begin(), shape().end());
  array_desc_->flags.col_contiguous = size() <= 1 || size() == *max_dim;
}
```

Sources: [mlx/array.cpp:169-177]()

### Shared Buffers

Multiple arrays can share the same underlying buffer with different views (shapes, strides, offsets). This is used by operations like slicing, transposition, and broadcasting via `copy_shared_buffer` at [mlx/array.cpp:193-205]().

```mermaid
graph TB
    subgraph Views["Multiple Array Views"]
        A1["array a<br/>shape: (10, 20)<br/>strides: (20, 1)<br/>offset: 0"]
        A2["array b = transpose(a)<br/>shape: (20, 10)<br/>strides: (1, 20)<br/>offset: 0"]
    end
    
    subgraph SharedData["Shared Data Object"]
        DataPtr["std::shared_ptr&lt;Data&gt;<br/>use_count = 2"]
        DataStruct["Data struct<br/>buffer + deleter"]
    end
    
    A1 --> DataPtr
    A2 --> DataPtr
    DataPtr --> DataStruct
```

**Diagram: Multiple Array Views Sharing a Single Underlying Buffer**

Sources: [mlx/array.cpp:193-205]()

## Lazy Evaluation Model

### Evaluation Pipeline

The `eval_impl()` function at [mlx/transforms.cpp:80-320]() orchestrates evaluation:

1. **Dependency Analysis (DFS)**: Traverse graph to build dependency counts and detect cross-stream dependencies [mlx/transforms.cpp:110-178]().
2. **Execution Tape Construction (BFS)**: Build a topologically-sorted tape with a width limit from `env::bfs_max_width()` [mlx/transforms.cpp:180-225]().
3. **Backend Dispatch**: Process tape and call execution methods for each primitive [mlx/transforms.cpp:227-306]().
4. **Status Updates**: Mark arrays as `evaluated` and detach non-tracer arrays [mlx/transforms.cpp:294-306]().

Sources: [mlx/transforms.cpp:80-306]()

```mermaid
graph TD
    Construct["array c = add(a, b)<br/>Status::unscheduled"]
    EvalCall["c.eval()<br/>(mlx/array.cpp:155)"]
    EvalImpl["eval_impl(outputs)<br/>(mlx/transforms.cpp:80)"]
    DFS["Phase 1: DFS Dependency Trace<br/>(lines 110-178)"]
    BFS["Phase 2: BFS Tape Build<br/>(lines 180-225)"]
    Dispatch["Phase 3: Backend Dispatch<br/>(lines 227-306)"]
    StatusAvail["Status::available"]
    
    Construct --> EvalCall
    EvalCall --> EvalImpl
    EvalImpl --> DFS
    DFS --> BFS
    BFS --> Dispatch
    Dispatch --> StatusAvail
```

**Diagram: Lazy Evaluation Pipeline with Code Entity References**

Sources: [mlx/transforms.cpp:80-306](), [mlx/array.cpp:155-162]()

## Array Lifecycle and Reference Counting

### Graph Detachment

The `array::detach()` method at [mlx/array.cpp:117-130]() breaks connections in the computation graph by clearing `primitive`, `inputs`, and `siblings`. Automatic detachment occurs in `eval_impl` at [mlx/transforms.cpp:172-176]() and [mlx/transforms.cpp:303-305]() for non-tracer arrays.

Sources: [mlx/array.cpp:117-130](), [mlx/transforms.cpp:172-176](), [mlx/transforms.cpp:303-305]()

### Sibling Management

Multi-output operations create siblings via `array::make_arrays()` at [mlx/array.cpp:42-58](). Siblings store references to each other in a `siblings` vector, creating circular references.

Sources: [mlx/array.cpp:42-58]()

## Array Status and Synchronization

### Status Transitions

```mermaid
stateDiagram-v2
    [*] --> unscheduled: "array(...) constructor"
    unscheduled --> evaluated: "eval_impl dispatches"
    evaluated --> available: "event.wait() or is_signaled()"
```

**Diagram: Array Status Lifecycle State Machine**

Sources: [mlx/array.cpp:132-153]()

### Event-Based Synchronization

The `wait()` method at [mlx/array.cpp:145-153]() blocks until the event is signaled, then sets status to `available`.

Sources: [mlx/array.cpp:145-153]()

Sources: [mlx/array.cpp:19-177](), [mlx/array.h:22-156](), [mlx/transforms.cpp:80-306](), [mlx/backend/no_gpu/allocator.cpp:37-179]()

---

# Page: Operations API and Type System

# Operations API and Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/ops.rst](docs/src/python/ops.rst)
- [mlx/backend/cuda/cuda.h](mlx/backend/cuda/cuda.h)
- [mlx/backend/metal/primitives.cpp](mlx/backend/metal/primitives.cpp)
- [mlx/dtype.cpp](mlx/dtype.cpp)
- [mlx/dtype.h](mlx/dtype.h)
- [mlx/graph_utils.cpp](mlx/graph_utils.cpp)
- [mlx/graph_utils.h](mlx/graph_utils.h)
- [mlx/io.h](mlx/io.h)
- [mlx/io/CMakeLists.txt](mlx/io/CMakeLists.txt)
- [mlx/io/gguf.cpp](mlx/io/gguf.cpp)
- [mlx/io/gguf_quants.cpp](mlx/io/gguf_quants.cpp)
- [mlx/ops.cpp](mlx/ops.cpp)
- [mlx/ops.h](mlx/ops.h)
- [mlx/primitives.cpp](mlx/primitives.cpp)
- [mlx/primitives.h](mlx/primitives.h)
- [mlx/utils.cpp](mlx/utils.cpp)
- [mlx/utils.h](mlx/utils.h)
- [python/src/device.cpp](python/src/device.cpp)
- [python/src/ops.cpp](python/src/ops.cpp)
- [python/src/stream.cpp](python/src/stream.cpp)
- [python/tests/test_autograd.py](python/tests/test_autograd.py)
- [python/tests/test_device.py](python/tests/test_device.py)
- [python/tests/test_ops.py](python/tests/test_ops.py)
- [tests/load_tests.cpp](tests/load_tests.cpp)
- [tests/ops_tests.cpp](tests/ops_tests.cpp)

</details>



This page documents MLX's operations API and type system, which form the foundation for array computations. Operations are user-facing functions that create computation graphs by instantiating primitives. The type system defines data types, type categories, and automatic type promotion rules that govern how operations interact with arrays of different types.

For information about how primitives dispatch to backend implementations, see [Primitives System and Backend Dispatch](#2.3). For details on the Python bindings and indexing operations, see [Python Bindings and Indexing](#2.4).

Sources: `[mlx/ops.h:1-200]()`, `[mlx/primitives.h:45-125]()`

---

## Type System

### Data Types (Dtypes)

MLX provides a comprehensive set of data types represented by the `Dtype` class. Each dtype has a size in bytes and belongs to a category hierarchy.

**Supported Dtypes:**

| Type | Size (bytes) | Category | Description |
|------|--------------|----------|-------------|
| `bool_` | 1 | generic | Boolean type |
| `uint8` | 1 | unsignedinteger | 8-bit unsigned integer |
| `uint16` | 2 | unsignedinteger | 16-bit unsigned integer |
| `uint32` | 4 | unsignedinteger | 32-bit unsigned integer |
| `uint64` | 8 | unsignedinteger | 64-bit unsigned integer |
| `int8` | 1 | signedinteger | 8-bit signed integer |
| `int16` | 2 | signedinteger | 16-bit signed integer |
| `int32` | 4 | signedinteger | 32-bit signed integer |
| `int64` | 8 | signedinteger | 64-bit signed integer |
| `float16` | 2 | floating | 16-bit floating point |
| `float32` | 4 | floating | 32-bit floating point |
| `float64` | 8 | floating | 64-bit floating point |
| `bfloat16` | 2 | floating | Brain float 16 |
| `complex64` | 8 | complexfloating | Complex 64-bit |

Sources: `[mlx/dtype.h:1-50]`, `[mlx/dtype.cpp:1-100]()`

### Type Category Hierarchy

The hierarchy enables type queries using `issubdtype(dtype, category)`. For example, checking if a dtype is floating point: `issubdtype(float32, floating)` returns `True`.

Title: MLX Type Category Hierarchy
```mermaid
graph TD
    generic["generic"]
    number["number"]
    integer["integer"]
    signedinteger["signedinteger"]
    unsignedinteger["unsignedinteger"]
    inexact["inexact"]
    floating["floating"]
    complexfloating["complexfloating"]
    
    bool_type["bool_"]
    int8_type["int8"]
    int16_type["int16"]
    int32_type["int32"]
    int64_type["int64"]
    uint8_type["uint8"]
    uint16_type["uint16"]
    uint32_type["uint32"]
    uint64_type["uint64"]
    float16_type["float16"]
    bfloat16_type["bfloat16"]
    float32_type["float32"]
    float64_type["float64"]
    complex64_type["complex64"]
    
    generic --> bool_type
    generic --> number
    number --> integer
    number --> inexact
    integer --> signedinteger
    integer --> unsignedinteger
    signedinteger --> int8_type
    signedinteger --> int16_type
    signedinteger --> int32_type
    signedinteger --> int64_type
    unsignedinteger --> uint8_type
    unsignedinteger --> uint16_type
    unsignedinteger --> uint32_type
    unsignedinteger --> uint64_type
    inexact --> floating
    inexact --> complexfloating
    floating --> float16_type
    floating --> bfloat16_type
    floating --> float32_type
    floating --> float64_type
    complexfloating --> complex64_type
```
Sources: `[mlx/dtype.h:1-50]`, `[mlx/dtype.cpp:1-100]()`

### Type Promotion Rules

Type promotion follows these principles:
1. **Boolean to numeric**: `bool_` promotes to any numeric type.
2. **Integer width**: Smaller integers promote to larger integers.
3. **Signed/unsigned**: Mixed operations promote to signed integers.
4. **Integer to float**: Any integer promotes to floating point.
5. **Float precision**: Lower precision floats promote to higher precision.
6. **To complex**: Any real type promotes to `complex64`.

The `result_type()` function computes the promoted type for multiple arrays `[mlx/utils.h:110-116]()`. `at_least_float` is used internally to ensure operations like `log` return floating point types `[mlx/ops.cpp:75-77]()`.

Sources: `[mlx/ops.cpp:75-77]`, `[mlx/utils.h:110-116]()`

---

## Operations Overview

### Operation to Primitive Flow

Operations are factory functions that validate inputs, perform type promotion, check shapes via `safe_cast` (ensuring shape dimensions fit within 32-bit limits), and instantiate primitives `[mlx/utils.h:120-136]()`.

Title: Operation to Primitive Data Flow
```mermaid
graph LR
    subgraph "User Code Space"
        user_call["mx.add(a, b)"]
    end
    
    subgraph "Operations Layer C++"
        add_func["mx::add()<br/>mlx/ops.cpp"]
        type_promote["result_type()"]
        broadcast_check["broadcast_arrays()"]
    end
    
    subgraph "Primitive Space"
        add_prim["Add primitive<br/>std::make_shared&lt;Add&gt;()"]
        array_ctor["array() constructor"]
    end
    
    subgraph "Computation Graph Node"
        array_node["array object<br/>shape, dtype,<br/>primitive ptr,<br/>inputs"]
    end
    
    user_call --> add_func
    add_func --> type_promote
    type_promote --> broadcast_check
    broadcast_check --> array_ctor
    array_ctor --> add_prim
    add_prim --> array_node
```
Sources: `[mlx/ops.h:176-188]`, `[mlx/utils.h:120-136]()`

### Broadcasting Semantics

MLX follows NumPy-style broadcasting rules. Arrays are aligned from the rightmost dimension. Dimensions are compatible if they are equal or one is 1. Size-1 dimensions are implicitly expanded to match.

Sources: `[mlx/ops.cpp:714-731]`, `[mlx/primitives.cpp:36-57]()`

---

## Operation Categories

### Element-wise Operations

Element-wise operations apply a function independently to each element. They support broadcasting and return arrays with the broadcasted shape.

**Arithmetic Operations:**

| Operation | Function | Primitive | Description |
|-----------|----------|-----------|-------------|
| Addition | `add(a, b)` | `Add` | Element-wise sum |
| Subtraction | `subtract(a, b)` | `Subtract` | Element-wise difference |
| Multiplication | `multiply(a, b)` | `Multiply` | Element-wise product |
| Division | `divide(a, b)` | `Divide` | Element-wise quotient |
| Floor Division | `floor_divide(a, b)` | `FloorDivide` | Integer division |
| Remainder | `remainder(a, b)` | `Remainder` | Modulo operation |
| Power | `power(a, b)` | `Power` | Element-wise exponentiation |

Sources: `[mlx/ops.h:1-200]`, `[mlx/primitives.h:176-188]()`

### Reduction Operations

Reduction operations aggregate values along one or more axes. The `compute_reduce_shape` helper validates axes and computes the output shape `[mlx/ops.cpp:30-73]()`.

Title: Reduction Operation Pipeline
```mermaid
graph TB
    subgraph "Input Processing"
        input["Input array<br/>shape=(M,N,K)"]
        axes["Reduction axes<br/>[1, 2]"]
        keepdims["keepdims=True"]
    end
    
    subgraph "Shape Logic"
        compute["compute_reduce_shape()<br/>mlx/ops.cpp"]
        normalized["Sorted axes<br/>no duplicates"]
        out_shape["Output shape<br/>(M, 1, 1)"]
    end
    
    subgraph "Graph Entity"
        reduce_prim["Reduce primitive<br/>(Sum/Prod/Min/Max)"]
        result["Result array"]
    end
    
    input --> compute
    axes --> compute
    keepdims --> compute
    compute --> normalized
    compute --> out_shape
    normalized --> reduce_prim
    out_shape --> reduce_prim
    reduce_prim --> result
```
Sources: `[mlx/ops.cpp:30-73]`, `[mlx/primitives.h:680-705]()`

### Reshaping Operations

Reshaping operations manipulate array shape and dimension order without copying underlying data when possible.

| Operation | Function | Primitive | Description |
|-----------|----------|-----------|-------------|
| Reshape | `reshape(a, shape)` | `Reshape` | Change shape preserving size |
| Flatten | `flatten(a, start, end)` | `Reshape` | Collapse dimensions |
| Unflatten | `unflatten(a, axis, shape)` | `Reshape` | Expand dimension |
| Squeeze | `squeeze(a, axes)` | `Reshape` | Remove size-1 dimensions |
| Expand Dims | `expand_dims(a, axes)` | `Reshape` | Add size-1 dimensions |
| Transpose | `transpose(a, axes)` | `Transpose` | Permute dimensions |

Sources: `[mlx/ops.h:148-196]`, `[tests/ops_tests.cpp:30-137]()`

### Slicing Operations

Slicing extracts subarrays using index ranges. MLX supports both static and dynamic slicing. `normalize_slice` handles boundary clamping and negative indices.

Sources: `[mlx/ops.cpp:645-699]`, `[mlx/ops.cpp:751-819]()`

### Creation Operations

Creation operations generate new arrays with specific patterns, such as `arange`, `linspace`, `full`, `zeros`, and `ones`. Shape arguments are guarded via `safe_cast` to catch overflow beyond 32-bit integer limits `[mlx/utils.h:120-136]()`.

Sources: `[mlx/ops.h:23-147]`, `[python/tests/test_ops.py:95-155]()`

---

## Quantization Support

MLX supports specialized quantized operations like `quantized_matmul` and `dequantize`. These interact with `QuantizationMode` (`Affine`, `Mxfp4`, `Mxfp8`, `Nvfp4`) `[mlx/primitives.h:155-161]()`.

**Validation Flow:**
The `validate_quantized_input` and `extract_quantized_matmul_dims` functions ensure that weight matrices (typically `uint32`), scales, and biases have compatible shapes based on the `group_size` and `bits` parameters `[mlx/ops.cpp:110-181]()`.

Sources: `[mlx/ops.cpp:110-181]`, `[mlx/primitives.h:155-161]()`

---

## Python Bindings for Operations

Python bindings expose operations through Nanobind (`python/src/ops.cpp`) `[python/src/ops.cpp:1-80]()`. The `Scalar` variant in the bindings allows passing Python primitives directly to MLX operations.

Title: Python to C++ Operation Bridge
```mermaid
graph LR
    subgraph "Python Layer"
        py_op["mx.reshape(a, (2, 2))"]
        py_scalar["Scalar = bool | int | double"]
    end
    
    subgraph "Nanobind Bridge"
        init_ops["init_ops()<br/>python/src/ops.cpp"]
        scalar_to_dtype["scalar_to_dtype()"]
        to_shape["to_shape()"]
    end
    
    subgraph "C++ Core API"
        cpp_op["mx::reshape()<br/>mlx/ops.cpp"]
    end
    
    py_op --> init_ops
    py_scalar --> scalar_to_dtype
    init_ops --> to_shape
    to_shape --> cpp_op
    scalar_to_dtype --> cpp_op
```
Sources: `[python/src/ops.cpp:27-58]`, `[python/src/ops.cpp:60-82]()`

---

# Page: Primitives System and Backend Dispatch

# Primitives System and Backend Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/ops.rst](docs/src/python/ops.rst)
- [mlx/backend/common/slicing.cpp](mlx/backend/common/slicing.cpp)
- [mlx/backend/common/slicing.h](mlx/backend/common/slicing.h)
- [mlx/backend/common/utils.cpp](mlx/backend/common/utils.cpp)
- [mlx/backend/common/utils.h](mlx/backend/common/utils.h)
- [mlx/backend/cuda/fft.cu](mlx/backend/cuda/fft.cu)
- [mlx/backend/gpu/copy.cpp](mlx/backend/gpu/copy.cpp)
- [mlx/backend/gpu/copy.h](mlx/backend/gpu/copy.h)
- [mlx/backend/gpu/primitives.cpp](mlx/backend/gpu/primitives.cpp)
- [mlx/backend/gpu/slicing.h](mlx/backend/gpu/slicing.h)
- [mlx/backend/metal/kernels/atomic.h](mlx/backend/metal/kernels/atomic.h)
- [mlx/backend/metal/kernels/defines.h](mlx/backend/metal/kernels/defines.h)
- [mlx/backend/metal/primitives.cpp](mlx/backend/metal/primitives.cpp)
- [mlx/backend/metal/slicing.cpp](mlx/backend/metal/slicing.cpp)
- [mlx/ops.cpp](mlx/ops.cpp)
- [mlx/ops.h](mlx/ops.h)
- [mlx/primitives.cpp](mlx/primitives.cpp)
- [mlx/primitives.h](mlx/primitives.h)
- [python/src/ops.cpp](python/src/ops.cpp)
- [python/tests/test_autograd.py](python/tests/test_autograd.py)
- [python/tests/test_ops.py](python/tests/test_ops.py)
- [tests/gpu_tests.cpp](tests/gpu_tests.cpp)
- [tests/ops_tests.cpp](tests/ops_tests.cpp)

</details>



This page documents the primitive system in MLX, which serves as the abstraction layer between high-level array operations and backend-specific implementations. Primitives are the fundamental computation units that define how operations execute on different hardware backends (CPU, Metal GPU, CUDA GPU).

For information about the array data structure and lazy evaluation, see [Array Data Structure and Memory Model](2.1). For details about automatic differentiation through primitives, see [Automatic Differentiation (VJP and JVP)](3.2). For neural network fast operations built on top of primitives, see [Fast Operations and Custom Kernels](5.1).

## Overview of the Primitives System

The primitives system provides a multi-backend abstraction where:

1. **Operations** (e.g., `add`, `matmul`, `reshape`) create arrays with attached `Primitive` instances [mlx/ops.cpp:195-200]().
2. **Primitives** define the computation to perform and how to evaluate it on different backends [mlx/primitives.h:70-75]().
3. **Backend dispatch** routes primitive evaluation to CPU, Metal, or CUDA implementations based on the array's device/stream [mlx/primitives.h:53-61]().
4. **Gradient methods** on primitives enable automatic differentiation [mlx/primitives.h:78-92]().
5. **Vectorization methods** enable `vmap` transformations [mlx/primitives.h:100-102]().

Title: Primitive Lifecycle and Backend Dispatch
```mermaid
graph TB
    subgraph "User Code"
        OP["mx.add(a, b)"]
    end
    
    subgraph "Operations Layer (mlx/ops.cpp)"
        ADD_OP["add() function"]
        ARRAY["array(shape, dtype, primitive, inputs)"]
    end
    
    subgraph "Primitive Instance"
        ADD_PRIM["std::shared_ptr<Add>"]
        STREAM["Stream (Device)"]
    end
    
    subgraph "Primitive Base Class (mlx/primitives.h)"
        BASE["Primitive"]
        EVAL_CPU["eval_cpu(inputs, outputs)"]
        EVAL_GPU["eval_gpu(inputs, outputs)"]
        VJP["vjp(primals, cotangents)"]
        JVP["jvp(primals, tangents)"]
        VMAP["vmap(inputs, axes)"]
    end
    
    subgraph "Backend Implementations"
        CPU_IMPL["Add::eval_cpu()<br/>mlx/backend/common/ / cpu"]
        METAL_IMPL["Add::eval_gpu()<br/>mlx/backend/metal/primitives.cpp"]
        CUDA_IMPL["Add::eval_gpu()<br/>mlx/backend/cuda/"]
    end
    
    OP --> ADD_OP
    ADD_OP --> ARRAY
    ARRAY --> ADD_PRIM
    ADD_PRIM --> STREAM
    ADD_PRIM --> BASE
    
    BASE --> EVAL_CPU
    BASE --> EVAL_GPU
    BASE --> VJP
    BASE --> JVP
    BASE --> VMAP
    
    EVAL_CPU --> CPU_IMPL
    EVAL_GPU --> METAL_IMPL
    EVAL_GPU --> CUDA_IMPL
```
Sources: [mlx/ops.cpp:195-200](), [mlx/primitives.h:48-125](), [mlx/primitives.h:137-146]()

## Primitive Base Class and Hierarchy

The `Primitive` base class defines the interface that all primitives must implement. It is an abstract base class defined in [mlx/primitives.h:49-125](). Derived classes such as `UnaryPrimitive` [mlx/primitives.h:127-153](), `Abs` [mlx/primitives.h:162-174](), `Add` [mlx/primitives.h:176-188](), and `AddMM` [mlx/primitives.h:190-205]() specialize these behaviors for specific mathematical operations.

### Core Interface Methods

| Method | Purpose | Default Behavior |
| :--- | :--- | :--- |
| `eval_cpu(inputs, outputs)` | Execute computation on CPU | Pure virtual [mlx/primitives.h:70-72]() |
| `eval_gpu(inputs, outputs)` | Execute computation on GPU | Pure virtual [mlx/primitives.h:73-75]() |
| `vjp(primals, cotangents, argnums, outputs)` | Vector-Jacobian product (reverse-mode gradient) | Throws exception [mlx/primitives.cpp:189-199]() |
| `jvp(primals, tangents, argnums)` | Jacobian-vector product (forward-mode gradient) | Throws exception [mlx/primitives.cpp:178-187]() |
| `vmap(inputs, axes)` | Vectorize over batch dimensions | Throws exception [mlx/primitives.cpp:201-209]() |
| `is_equivalent(other)` | Check equivalence with another primitive | Returns false [mlx/primitives.h:108-110]() |
| `output_shapes(inputs)` | Infer output shapes without evaluation | Throws exception [mlx/primitives.cpp:211-217]() |

Title: Primitive Class Hierarchy
```mermaid
classDiagram
    class Primitive {
        <<abstract>>
        -Stream stream_
        +device() Device
        +stream() Stream
        +eval_cpu(inputs, outputs)* void
        +eval_gpu(inputs, outputs)* void
        +vjp(primals, cotangents, argnums, outputs) vector~array~
        +jvp(primals, tangents, argnums) vector~array~
        +vmap(inputs, axes) pair
        +name() const char*
        +is_equivalent(other) bool
        +output_shapes(inputs) vector~Shape~
    }
    
    class UnaryPrimitive {
        <<abstract>>
        +eval_cpu(inputs, output)* void
        +eval_gpu(inputs, output)* void
    }
    
    class Add {
        +eval_cpu(inputs, output) void
        +eval_gpu(inputs, output) void
        +jvp() vector~array~
        +vjp() vector~array~
        +vmap() pair
        +name() const char*
    }
    
    class Arange {
        -double start_
        -double stop_
        -double step_
        +eval_cpu(inputs, output) void
        +eval_gpu(inputs, output) void
        +output_shapes(inputs) vector~Shape~
        +is_equivalent(other) bool
    }
    
    Primitive <|-- UnaryPrimitive
    UnaryPrimitive <|-- Add
    UnaryPrimitive <|-- Arange
```
Sources: [mlx/primitives.h:49-125](), [mlx/primitives.h:127-153](), [mlx/primitives.cpp:178-217]()

Sources: [mlx/primitives.h:49-205](), [mlx/primitives.cpp:178-217]()

## Operation to Primitive Mapping

High-level operations implemented in [mlx/ops.cpp]() construct `array` objects backed by specific `Primitive` instances [mlx/ops.cpp:195-200](). These functions encapsulate input validation, type promotion [mlx/ops.cpp:75-77](), shape computation, and primitive instantiation.

### Array Construction with Primitives

When an operation is invoked, it instantiates a primitive subclass and wraps it inside an unevaluated `array`:

```cpp
// Example: arange implementation in mlx/ops.cpp
return array(
    {size},
    dtype,
    std::make_shared<Arange>(to_stream(s), start, stop, step),
    {});
```

Title: Operation to Primitive Mapping Flow
```mermaid
graph LR
    subgraph "mlx/ops.cpp Operations"
        ARANGE["arange(start, stop, step)"]
    end
    
    subgraph "Primitive Instantiation"
        ARANGE_P["std::make_shared<Arange>(stream, start, stop, step)"]
    end
    
    subgraph "Array with Primitive"
        ARR["array(shape, dtype, primitive, inputs)"]
    end
    
    ARANGE --> ARANGE_P
    ARANGE_P --> ARR
```
Sources: [mlx/ops.cpp:185-202](), [mlx/primitives.h:49-125]()

Sources: [mlx/ops.cpp:185-202](), [mlx/primitives.h:49-125]()

## Backend Dispatch Mechanism

Backend dispatch occurs during array evaluation when the evaluation engine examines an array's device specification and invokes either `primitive->eval_cpu()` or `primitive->eval_gpu()` [mlx/primitives.h:70-75]().

### Dispatch Decision Logic

1. The evaluation engine inspects `primitive->stream().device` [mlx/primitives.h:54-61]().
2. If the device type is `Device::cpu`, `primitive->eval_cpu(inputs, outputs)` is executed.
3. If the device type is `Device::gpu`, `primitive->eval_gpu(inputs, outputs)` is executed, which further routes to Metal or CUDA code depending on the build configuration.

Title: Backend Dispatch Flow
```mermaid
graph TD
    subgraph "Device Check"
        DEVICE{"device().type"}
    end
    
    subgraph "CPU Backend"
        CPU_EVAL["primitive->eval_cpu()"]
        CPU_CODE["C++ CPU implementation"]
    end
    
    subgraph "GPU Backend"
        GPU_EVAL["primitive->eval_gpu()"]
        BACKEND_CHECK{"Backend Type"}
    end
    
    subgraph "Metal Backend"
        METAL_KERNEL["Metal kernel dispatch"]
        METAL_CMD["CommandEncoder"]
    end
    
    subgraph "CUDA Backend"
        CUDA_KERNEL["CUDA kernel launch"]
    end
    
    DEVICE -->|"CPU"| CPU_EVAL
    DEVICE -->|"GPU"| GPU_EVAL
    
    CPU_EVAL --> CPU_CODE
    
    GPU_EVAL --> BACKEND_CHECK
    BACKEND_CHECK -->|"Metal"| METAL_KERNEL
    BACKEND_CHECK -->|"CUDA"| CUDA_KERNEL
    
    METAL_KERNEL --> METAL_CMD
```
Sources: [mlx/primitives.h:53-61](), [mlx/backend/metal/primitives.cpp:30-61]()

Sources: [mlx/primitives.h:53-61](), [mlx/backend/metal/primitives.cpp:30-61]()

## Backend Implementation Examples

### Metal Backend: Arange Primitive

The Metal backend implementation for `Arange` located in [mlx/backend/metal/primitives.cpp:30-61]() allocates device memory and dispatches parallel compute kernels via a Metal `CommandEncoder`:

Title: Metal Backend Execution Flow for Arange
```mermaid
graph LR
    subgraph "Arange::eval_gpu()"
        ALLOC["allocator::malloc(out.nbytes())"]
        DEVICE["metal::device(stream.device)"]
        KERNEL["get_arange_kernel()"]
        ENCODER["metal::get_command_encoder(s)"]
    end
    
    subgraph "Kernel Setup"
        PIPELINE["set_compute_pipeline_state()"]
        SCALARS["arange_set_scalars()"]
        OUTPUT["set_output_array(out, 2)"]
    end
    
    ALLOC --> DEVICE
    DEVICE --> KERNEL
    KERNEL --> ENCODER
    
    ENCODER --> PIPELINE
    PIPELINE --> SCALARS
    SCALARS --> OUTPUT
```
Sources: [mlx/backend/metal/primitives.cpp:30-61]()

### ArgReduce Primitive

The `ArgReduce` primitive implementation in [mlx/backend/metal/primitives.cpp:63-129]() handles reduction operations such as `ArgMin` and `ArgMax`. It computes threadgroup sizes, configures 2D grid dimensions, and dispatches specialized GPU kernels [mlx/backend/metal/primitives.cpp:92-128]().

Sources: [mlx/backend/metal/primitives.cpp:30-129]()

## Gradient and Vectorization Support

### Gradient Methods: vjp and jvp

Differentiable primitives override gradient methods to support automatic differentiation:
* **`vjp` (Vector-Jacobian Product)** [mlx/primitives.cpp:189-199](): Computes reverse-mode gradients given cotangents.
* **`jvp` (Jacobian-Vector Product)** [mlx/primitives.cpp:178-187](): Computes forward-mode tangents given input tangents.

Title: Gradient Computation Flow
```mermaid
graph LR
    subgraph "Forward Pass"
        INPUTS["inputs"]
        PRIM_FWD["primitive.eval()"]
        OUTPUTS["outputs"]
    end
    
    subgraph "JVP: Forward-Mode AD"
        TANGENTS_IN["tangents (dx)"]
        JVP["primitive.jvp()"]
        TANGENTS_OUT["output tangents (dy)"]
    end
    
    subgraph "VJP: Reverse-Mode AD"
        COTANGENTS_OUT["cotangents (d̄y)"]
        VJP["primitive.vjp()"]
        COTANGENTS_IN["input gradients (d̄x)"]
    end
    
    INPUTS --> PRIM_FWD
    PRIM_FWD --> OUTPUTS
    
    TANGENTS_IN --> JVP
    JVP --> TANGENTS_OUT
    
    COTANGENTS_OUT --> VJP
    VJP --> COTANGENTS_IN
```
Sources: [mlx/primitives.cpp:178-199](), [mlx/primitives.cpp:219-225]()

### Vectorization: vmap

The `vmap()` method [mlx/primitives.cpp:201-209]() enables batch-dimension vectorization. Helpers like `vmap_binary_op` [mlx/primitives.cpp:24-58]() and `vmap_ternary_op` [mlx/primitives.cpp:60-110]() align and transpose batched tensor inputs before invoking the underlying primitive.

Sources: [mlx/primitives.cpp:24-110](), [mlx/primitives.cpp:201-209]()

## Convenience Macros for Primitives

To reduce boilerplate when defining primitive classes, [mlx/primitives.h:13-44]() provides several preprocessor macros:

* `DEFINE_VMAP()`: Declares `vmap()` override [mlx/primitives.h:13-16]().
* `DEFINE_GRADS()`: Declares `jvp()` and `vjp()` overrides [mlx/primitives.h:18-28]().
* `DEFINE_NAME(PRIMITIVE)`: Implements `name()` returning the class identifier as a string literal [mlx/primitives.h:30-33]().
* `DEFINE_DEFAULT_IS_EQUIVALENT()`: Implements `is_equivalent()` returning `true` [mlx/primitives.h:35-38]().
* `DEFINE_INPUT_OUTPUT_SHAPE()`: Implements `output_shapes()` returning standard input shapes [mlx/primitives.h:40-44]().

Sources: [mlx/primitives.h:13-44]()

---

# Page: Python Bindings and Indexing

# Python Bindings and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/src/array.cpp](python/src/array.cpp)
- [python/src/convert.cpp](python/src/convert.cpp)
- [python/src/indexing.cpp](python/src/indexing.cpp)
- [python/src/mlx_func.cpp](python/src/mlx_func.cpp)
- [python/src/mlx_func.h](python/src/mlx_func.h)
- [python/src/random.h](python/src/random.h)
- [python/src/trees.cpp](python/src/trees.cpp)
- [python/src/trees.h](python/src/trees.h)
- [python/src/utils.cpp](python/src/utils.cpp)
- [python/src/utils.h](python/src/utils.h)
- [python/tests/test_array.py](python/tests/test_array.py)
- [python/tests/test_double.py](python/tests/test_double.py)

</details>



This page details how MLX's C++ core array structure is exposed to Python using Nanobind, the Python-C++ boundary, the indexing system (slices, arrays, tuples), the `ArrayAt` accumulation API, pytree utilities, and interoperability mechanisms with NumPy and DLPack.

For information on array creation and basic operations, see page 2.2. For details on the underlying C++ array data structure, see page 2.1.

## Nanobind Bindings Architecture

MLX uses [nanobind](https://github.com/wjakob/nanobind) to create lightweight and high-performance Python bindings for the C++ `mlx::core::array` class.

### Binding Layer Structure

```mermaid
graph TB
    subgraph "Python Layer"
        PyArray["PyArray: mx.array instance"]
        PyOps["PyOps: __add__, __getitem__"]
        PyProps["PyProps: shape, dtype, size"]
    end
    
    subgraph "Nanobind Binding Layer"
        NBClass["nb::class_<mx::array>"]
        NBMethods["NBMethods: .def() bindings"]
        NBProps["NBProps: .def_prop_ro()"]
        NBOperators["NBOperators: __add__, __mul__"]
        NBBuffer["NBBuffer: Py_bf_getbuffer"]
        NBPickle["NBPickle: __getstate__"]
    end
    
    subgraph "C++ Core"
        CppArray["mx::array"]
        CppOps["mlx::core::add()"]
        CppData["Array data & metadata"]
    end
    
    PyArray --> NBClass
    PyOps --> NBMethods
    PyOps --> NBOperators
    PyProps --> NBProps
    
    NBClass --> CppArray
    NBMethods --> CppOps
    NBProps --> CppData
    NBBuffer --> CppData
    NBPickle --> CppData
```

**Sources:** [python/src/array.cpp:102-1525](), [python/src/mlx.cpp:28-53]()

### Key Binding Components

The array class bindings defined in `python/src/array.cpp` map C++ properties, methods, and operators to Python equivalents.

| Binding Type | Purpose | Examples |
|--------------|---------|----------|
| Properties | Read-only attributes | `shape`, `dtype`, `size`, `ndim`, `itemsize` [python/src/array.cpp:107-135]() |
| Methods | Array operations | `reshape()`, `astype()`, `flatten()`, `squeeze()` [python/src/array.cpp:102-1525]() |
| Operators | Python operator overloads | `__add__`, `__mul__`, `__getitem__`, `__setitem__` [python/src/array.cpp:522-541]() |
| Special Methods | Python protocols | `__repr__`, `__iter__`, `__len__`, `__bool__` [python/src/array.cpp:102-1525]() |

**Sources:** [python/src/array.cpp:102-1525]()

### Type Conversion System

Type translation between Python and C++ happens via utilities in `python/src/convert.h` and `python/src/convert.cpp`. 

| Python Type | C++ Target | Conversion Function |
|-------------|------------|---------------------|
| Scalar (`int`, `float`, `bool`) | `ScalarOrArray` | `to_array()` [python/src/utils.cpp:8-52]() |
| List / Tuple | `mx::array` | `array_from_list()` [python/src/convert.cpp:1-200]() |
| NumPy / DLPack ndarray | `mx::array` | `nd_array_to_mlx()` [python/src/convert.cpp:1-200]() |

**Sources:** [python/src/convert.h:1-71](), [python/src/convert.cpp:1-200](), [python/src/utils.cpp:8-52]()

## Indexing Operations

MLX implements Python's indexing protocol via `__getitem__` and `__setitem__`, routing calls through `mlx_get_item` and `mlx_set_item` to underlying operators like `slice`, `take`, `gather`, and `scatter`.

### Indexing System Architecture

```mermaid
graph TB
    subgraph "Python Interface"
        GetItem["array.__getitem__"]
        SetItem["array.__setitem__"]
    end
    
    subgraph "Index Dispatch Layer"
        MLXGetItem["mlx_get_item"]
        MLXSetItem["mlx_set_item"]
    end
    
    subgraph "Type-Specific Handlers [python/src/indexing.cpp]"
        IntHandler["mlx_get_item_int"]
        SliceHandler["mlx_get_item_slice"]
        ArrayHandler["mlx_get_item_array"]
        TupleHandler["mlx_gather_nd"]
    end
    
    subgraph "MLX C++ Ops [mlx/ops.h]"
        TakeOp["mlx::core::take"]
        SliceOp["mlx::core::slice"]
        GatherOp["mlx::core::gather"]
        ScatterOp["mlx::core::scatter"]
    end
    
    GetItem --> MLXGetItem
    SetItem --> MLXSetItem
    
    MLXGetItem --> IntHandler
    MLXGetItem --> SliceHandler
    MLXGetItem --> ArrayHandler
    MLXGetItem --> TupleHandler
    
    IntHandler --> TakeOp
    SliceHandler --> SliceOp
    ArrayHandler --> TakeOp
    TupleHandler --> GatherOp
    
    MLXSetItem --> ScatterOp
```

**Sources:** [python/src/indexing.cpp:87-138](), [python/src/indexing.cpp:140-208]()

## Basic Indexing Types

### Integer and Slice Indexing

- **Integer Normalization**: Negative indices are wrapped relative to axis size [python/src/indexing.cpp:78-83]().
- **Slice Parameters**: Computed via `get_slice_params`, adhering to NumPy rules for default `start`, `stop`, and `step` [python/src/indexing.cpp:59-76]().
- **Zero-Dimensional Guard**: Raises an exception if indexing a 0-dimensional array [python/src/indexing.cpp:91-96]().

**Sources:** [python/src/indexing.cpp:36-110]()

### Multi-Dimensional Indexing & Gather Strategy

Multi-dimensional indexing uses `mlx_gather_nd` [python/src/indexing.cpp:140-208]() to gather entries:
1. Slices, integer scalars, and arrays are extracted into `gather_indices` [python/src/indexing.cpp:150-172]().
2. Indices are reshaped according to whether `gather_first` is set [python/src/indexing.cpp:175-198]().
3. A core `gather` operator is invoked [python/src/indexing.cpp:205]().

**Sources:** [python/src/indexing.cpp:140-208]()

## ArrayAt System for Accumulating Updates

The `ArrayAt` class enables in-place-like scatter accumulations (e.g., `x.at[idx].add(v)`).

```mermaid
graph LR
    subgraph "ArrayAt Pipeline"
        Property["array.at"]
        Init["ArrayAt::ArrayAt"]
        Index["at[indices]"]
        SetIdx["ArrayAt::set_indices"]
        Method["ArrayAt::add / subtract"]
        Execute["mlx_add_item"]
    end
    
    Property --> Init
    Init --> Index
    Index --> SetIdx
    SetIdx --> Method
    Method --> Execute
```

**Implementation Details**:
- `ArrayAt` is defined in `python/src/array.cpp` [python/src/array.cpp:30-74]().
- Operations like `add`, `subtract`, `maximum`, and `minimum` invoke underlying item-mutation routines [python/src/array.cpp:45-68]().

**Sources:** [python/src/array.cpp:30-74]()

## Pytree Utilities

MLX provides comprehensive pytree manipulation utilities in `python/src/trees.cpp` and `python/src/trees.h` to support nested structures of dictionaries, tuples, and lists (frequently used in `mlx.nn.Module`).

- `tree_map`: Recursively applies a transformation function across one or more pytrees [python/src/trees.cpp:18-93]().
- `tree_flatten` / `tree_unflatten`: Flattens nested structures into a flat vector of `mx::array` leaves and reconstructs them [python/src/trees.h:45-53]().
- `tree_visit`: Iterates over nodes or leaves in a pytree [python/src/trees.cpp:95-176]().

**Sources:** [python/src/trees.cpp:1-187](), [python/src/trees.h:1-62]()

## NumPy and DLPack Interoperability

### Buffer Protocol
MLX arrays expose the Python Buffer Protocol (`Py_bf_getbuffer`), allowing zero-copy sharing with NumPy and other buffer-consuming libraries [python/src/buffer.h]().

### DLPack Integration
Cross-framework zero-copy tensor exchange is supported via DLPack:
- `nd_array_to_mlx` converts external DLPack/NumPy arrays [python/src/convert.cpp:155-178]().
- Supports zero-copy wrapping on unified memory platforms when possible [python/src/convert.cpp:190-199]().

**Sources:** [python/src/convert.cpp:155-199](), [python/src/array.cpp:15-22]()

## Key Files and Their Roles

| File | Role | Key Symbols |
|------|------|-------------|
| `python/src/array.cpp` | Nanobind class definitions and `ArrayAt` | `init_array`, `ArrayAt`, `ArrayPythonIterator` [python/src/array.cpp:30-105]() |
| `python/src/indexing.cpp` | Slicing, indexing, and gather/scatter logic | `mlx_get_item_slice`, `mlx_gather_nd` [python/src/indexing.cpp:1-140]() |
| `python/src/convert.cpp` | Type conversions, DLPack, and NumPy binding | `nd_array_to_mlx`, `mlx_dtype_from_dlpack` [python/src/convert.cpp:1-145]() |
| `python/src/trees.cpp` | Pytree traversal, mapping, and flattening | `tree_map`, `tree_flatten`, `tree_unflatten` [python/src/trees.cpp:1-85]() |

**Sources:** [python/src/array.cpp:30-105](), [python/src/indexing.cpp:1-140](), [python/src/convert.cpp:1-145](), [python/src/trees.cpp:1-85]()

---

# Page: Automatic Differentiation and Transforms

# Automatic Differentiation and Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/array.cpp](mlx/array.cpp)
- [mlx/array.h](mlx/array.h)
- [mlx/backend/common/compiled.cpp](mlx/backend/common/compiled.cpp)
- [mlx/backend/common/compiled.h](mlx/backend/common/compiled.h)
- [mlx/compile.cpp](mlx/compile.cpp)
- [mlx/compile.h](mlx/compile.h)
- [mlx/compile_impl.h](mlx/compile_impl.h)
- [mlx/transforms.cpp](mlx/transforms.cpp)
- [mlx/transforms.h](mlx/transforms.h)
- [mlx/transforms_impl.h](mlx/transforms_impl.h)
- [mlx/types/bf16.h](mlx/types/bf16.h)
- [mlx/types/fp16.h](mlx/types/fp16.h)
- [python/src/transforms.cpp](python/src/transforms.cpp)
- [python/tests/test_compile.py](python/tests/test_compile.py)
- [python/tests/test_threads.py](python/tests/test_threads.py)
- [tests/array_tests.cpp](tests/array_tests.cpp)
- [tests/autograd_tests.cpp](tests/autograd_tests.cpp)
- [tests/compile_tests.cpp](tests/compile_tests.cpp)

</details>



## Purpose and Scope

This page introduces MLX's transform system, which provides composable function transformations for automatic differentiation, vectorization, and graph optimization. Transforms are higher-order functions that take a computation and return a modified version of that computation with new capabilities.

The transform system consists of three main categories:
- **Automatic Differentiation**: Computing gradients via `grad`, `vjp`, and `jvp` (detailed in child page [Automatic Differentiation (VJP and JVP)](#3.2))
- **Vectorization**: Automatic batching via `vmap` (detailed in child page [Vectorization (vmap)](#3.3))  
- **Compilation**: Graph optimization and fusion via `compile` (detailed in child page [Compilation and Graph Optimization](#3.4))

For information about the underlying computational graph structure and lazy evaluation, see child page [Computation Graph and Evaluation](#3.1). For details about the array data structure itself, see [Core Array System](#2).

Sources: `mlx/transforms.h`, `mlx/compile.h`

## Transform System Architecture

The transform system operates by tracing computational graphs and applying transformations at the primitive level. All transforms work by marking arrays as tracers, executing the function to capture the graph structure, then applying primitive-level transformations.

**Transform System Components**

```mermaid
graph TB
    subgraph "UserAPI"
        GRAD["mx.grad"]
        VJP["mx.vjp"]
        VMAP["mx.vmap"]
        COMPILE["mx.compile"]
    end
    
    subgraph "TransformImplementation"
        VJP_IMPL["vjp() mlx/transforms.cpp:327-504"]
        JVP_IMPL["jvp() mlx/transforms.cpp:526-639"]
        VMAP_TRACE["vmap_trace() mlx/transforms_impl.h:9-12"]
        VMAP_REPLACE["vmap_replace() mlx/transforms_impl.h:14-19"]
        COMPILE_TRACE["compile_trace() mlx/compile_impl.h:46-50"]
        COMPILE_DFS["compile_dfs() mlx/compile_impl.h:56-59"]
        COMPILE_SIMPLIFY["compile_simplify() mlx/compile_impl.h:61-66"]
    end
    
    subgraph "TracingInfrastructure"
        INTRACING["InTracing mlx/transforms_impl.h:24-49"]
        RETAINGRAPH["RetainGraph mlx/transforms_impl.h:67-81"]
        TRACER_FLAG["array::is_tracer mlx/array.cpp:164-167"]
    end
    
    subgraph "PrimitiveInterface"
        PRIM_VJP["Primitive::vjp"]
        PRIM_JVP["Primitive::jvp"]
        PRIM_VMAP["Primitive::vmap"]
    end
    
    GRAD --> VJP_IMPL
    VJP --> VJP_IMPL
    VMAP --> VMAP_TRACE
    VMAP --> VMAP_REPLACE
    COMPILE --> COMPILE_TRACE
    COMPILE --> COMPILE_DFS
    COMPILE --> COMPILE_SIMPLIFY
    
    VJP_IMPL --> INTRACING
    VJP_IMPL --> RETAINGRAPH
    VJP_IMPL --> PRIM_VJP
    
    JVP_IMPL --> INTRACING
    JVP_IMPL --> PRIM_JVP
    
    VMAP_TRACE --> INTRACING
    VMAP_REPLACE --> PRIM_VMAP
    
    COMPILE_TRACE --> INTRACING
    
    TRACER_FLAG --> INTRACING
```

Sources: [mlx/transforms.cpp:1-1066](), [mlx/compile.cpp:1-1286](), [mlx/transforms_impl.h:1-109](), [mlx/transforms.h:1-231](), [mlx/array.cpp:164-167]()

## Transform Composition

A key feature of MLX's transform system is that transforms compose naturally. You can apply transforms in any order to build complex functionality from simple building blocks.

**Transform Composition Patterns**

```mermaid
graph LR
    subgraph "CommonCompositions"
        F1["fun(x)"]
        
        GRAD_COMP["mx.compile(mx.grad(fun))"]
        VMAP_GRAD["mx.vmap(mx.grad(fun))"]
        GRAD_VMAP["mx.grad(mx.vmap(fun))"]
        COMPILE_VMAP["mx.compile(mx.vmap(fun))"]
        
        F1 --> GRAD_COMP
        F1 --> VMAP_GRAD
        F1 --> GRAD_VMAP
        F1 --> COMPILE_VMAP
    end
    
    subgraph "ExecutionOrder"
        OUTER["OuterTransformTraces"]
        INNER["InnerFunctionExecutes"]
        PRIM["PrimitivesTransformed"]
        
        OUTER --> INNER --> PRIM
    end
```

Common composition examples:

| Composition | Use Case | Example |
|------------|----------|---------|
| `compile(grad(f))` | Fast gradient computation | Optimize gradient tape |
| `vmap(grad(f))` | Batched gradients | Jacobian computation |
| `grad(vmap(f))` | Gradient of batched function | Gradient through batch operations |
| `compile(vmap(f))` | Optimized batching | Fast batch processing |
| `grad(grad(f))` | Second derivatives | Hessian computation |

Sources: [python/tests/test_compile.py:101-133](), [tests/compile_tests.cpp:43-55]()

## Tracing Mechanism

All transforms rely on a tracing mechanism to capture the computational graph. During tracing, arrays are marked as tracers using the `is_tracer` flag, which prevents graph detachment during evaluation.

**Tracing State Management**

The `InTracing` class manages tracing state using a stack-based approach [mlx/transforms_impl.h:24-49](). This ensures nested transforms work correctly and that evaluation doesn't destroy graphs during transformation.

```mermaid
graph TB
    subgraph "TracingState"
        STACK["trace_stack() mlx/transforms.cpp:69-72"]
        GRAD_COUNTER["grad_counter mlx/transforms.cpp:73"]
        IN_TRACING["in_tracing() mlx/transforms_impl.h:34-36"]
        IN_DYNAMIC["in_dynamic_tracing() mlx/transforms_impl.h:37-40"]
        IN_GRAD["in_grad_tracing() mlx/transforms_impl.h:42-44"]
    end
    
    subgraph "ArrayTracerFlags"
        IS_TRACER["array::is_tracer mlx/array.cpp:164-167"]
    end
    
    subgraph "EvalBehavior"
        EVAL["eval()"]
        CHECK["is_tracer() check"]
        DETACH["detach() or keep graph"]
        
        EVAL --> CHECK
        CHECK -->|"tracer"| DETACH
        CHECK -->|"not tracer"| DETACH
    end
    
    STACK --> IN_TRACING
    STACK --> IN_DYNAMIC
    GRAD_COUNTER --> IN_GRAD
    
    IN_TRACING --> IS_TRACER
    IS_TRACER --> CHECK
```

Sources: [mlx/transforms_impl.h:24-109](), [mlx/array.cpp:164-167](), [mlx/transforms.cpp:27-47]()

Key tracing mechanisms:
- **`InTracing` Scope Guard** [mlx/transforms_impl.h:24-49](): Creates a scope marking the context as being inside a transform, maintaining nested `(dynamic, grad)` flags and incrementing `grad_counter`.
- **`RetainGraph` Scope Guard** [mlx/transforms_impl.h:67-81](): Prevents graph detachment during evaluation.
- **Array Tracer Flag** [mlx/array.cpp:164-167](): `is_tracer()` returns true if the array was marked as a tracer during graph construction and a tracing context is active.

## Transform Function Overview

### Automatic Differentiation

MLX provides reverse-mode and forward-mode automatic differentiation. For details, see [Automatic Differentiation (VJP and JVP)](#3.2).
- `grad`: Reverse-mode gradient wrapper around `value_and_grad`.
- `value_and_grad`: Computes function value and gradient via `vjp`.
- `vjp`: Vector-Jacobian product (reverse-mode).
- `jvp`: Jacobian-vector product (forward-mode).

Sources: [mlx/transforms.cpp:327-650](), [mlx/transforms.h:26-127]()

### Vectorization (`vmap`)

The `vmap` transform automatically vectorizes functions over batch dimensions. For details, see [Vectorization (vmap)](#3.3).
- **Trace Phase** (`vmap_trace`): Execute function on reduced-dimension placeholder arrays [mlx/transforms_impl.h:9-12]().
- **Replace Phase** (`vmap_replace`): Transform each primitive using `Primitive::vmap` [mlx/transforms_impl.h:14-19]().

Sources: [mlx/transforms_impl.h:9-19](), [mlx/transforms.h:129-185]()

### Compilation (`compile`)

The `compile` transform optimizes computational graphs through tracing, simplification, and fusion. For details, see [Compilation and Graph Optimization](#3.4).
- **Trace** (`compile_trace`): Capture graph [mlx/compile_impl.h:46-50]().
- **Build Tape** (`compile_dfs`) [mlx/compile_impl.h:56-59]().
- **Simplify** (`compile_simplify`) [mlx/compile_impl.h:61-66]().
- **Fuse**: Combine fusable primitives into `Compiled` primitives.

Sources: [mlx/compile.cpp:1-1286](), [mlx/compile_impl.h:1-77]()

## Python Bindings

The Python API provides an ergonomic interface to the C++ transform system:
- Argument selection via `argnums` and `argnames` [python/src/transforms.cpp:40-67]().
- PyTree flattening and unflattening for nested structures [python/src/transforms.cpp:126-176]().

**Python Transform Wrapping Pattern**

```mermaid
graph TB
    subgraph "PythonUserCode"
        PY_FUN["fun(x, y)"]
        PY_GRAD["mx.grad()"]
    end
    
    subgraph "PythonBindingLayer"
        VALIDATE["validate_argnums_argnames python/src/transforms.cpp:40-67"]
        WRAPPER["py_value_and_grad python/src/transforms.cpp:69-100"]
        FLATTEN["tree_flatten"]
    end
    
    subgraph "CppTransformLayer"
        CPP_VJP["vjp() mlx/transforms.cpp:327"]
    end
    
    PY_GRAD --> VALIDATE
    VALIDATE --> WRAPPER
    WRAPPER --> FLATTEN
    FLATTEN --> CPP_VJP
```

Sources: [python/src/transforms.cpp:1-199]()

## Transform Guarantees and Limitations

- **Purity Requirements**: Functions passed to transforms must be pure. Captured closures are frozen at compilation time [python/tests/test_compile.py:159-213]().
- **Eval Restrictions**: Calling `eval()` on arrays during function transformations like `compile` or `vmap` is forbidden [mlx/transforms.cpp:129-142]().
- **Async Eval Restrictions**: `async_eval` is prohibited inside graph transformations [mlx/transforms.cpp:125-128]().

Sources: [mlx/transforms.cpp:120-143](), [python/tests/test_compile.py:159-213]()

---

# Page: Computation Graph and Evaluation

# Computation Graph and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/array.cpp](mlx/array.cpp)
- [mlx/array.h](mlx/array.h)
- [mlx/backend/gpu/eval.h](mlx/backend/gpu/eval.h)
- [mlx/backend/metal/eval.cpp](mlx/backend/metal/eval.cpp)
- [mlx/backend/no_gpu/eval.cpp](mlx/backend/no_gpu/eval.cpp)
- [mlx/scheduler.cpp](mlx/scheduler.cpp)
- [mlx/scheduler.h](mlx/scheduler.h)
- [mlx/stream.h](mlx/stream.h)
- [mlx/transforms.cpp](mlx/transforms.cpp)
- [mlx/types/bf16.h](mlx/types/bf16.h)
- [mlx/types/fp16.h](mlx/types/fp16.h)
- [python/tests/test_eval.py](python/tests/test_eval.py)
- [tests/array_tests.cpp](tests/array_tests.cpp)
- [tests/autograd_tests.cpp](tests/autograd_tests.cpp)
- [tests/scheduler_tests.cpp](tests/scheduler_tests.cpp)

</details>



## Purpose and Scope

This document details MLX's lazy evaluation model, computation graph representation, and evaluation pipeline (`eval_impl`) [mlx/transforms.cpp:80-294](). It explains how arrays maintain dependencies within a directed acyclic graph (DAG), the three-phase evaluation process (DFS traversal, tape building, execution/dispatch), multi-stream dependency tracking, and stream synchronization via `scheduler::Scheduler` [mlx/scheduler.h:20-76]() and `gpu::eval` [mlx/backend/metal/eval.cpp:29-69]().

For automatic differentiation built on this system, see [3.2](). For compilation and graph optimization, see [3.4](). For primitive backend dispatch details, see [2.3]().

---

## Lazy Evaluation and Array Status Lifecycle

MLX employs lazy evaluation where operations construct nodes in a computation graph without executing immediately. Each `array` instance [mlx/array.h:27]() tracks its execution state using the `Status` enum:

| Status | Description | Code Transition Trigger |
|--------|-------------|-------------------------|
| `unscheduled` | Array is a node in the graph but has not been scheduled for execution. | Initial state created by operations. |
| `evaluated` | The backend `eval_*` function has executed; memory is allocated, but hardware execution may be in-flight. | Set after `cpu::eval` or `gpu::eval` dispatch. |
| `available` | Computation has fully completed and data is safe to read/access. | Verified when associated `Event` is signaled [mlx/array.cpp:132-143](). |

Constant and immediate arrays are instantiated directly in the `available` state. Arrays produced via operations start as `unscheduled`, transition to `evaluated` via `eval_impl` [mlx/transforms.cpp:80](), and become `available` once synchronization confirms completion [mlx/array.cpp:131-153]().

### Status Verification Flow

```mermaid
graph TB
    subgraph "Code Entity Space"
        A["array::is_available()"] --> B{"status() == Status::evaluated?"}
        B -->|"Yes"| C["event.is_signaled()"]
        C -->|"True"| D["array::detach_event()<br/>set_status(Status::available)<br/>return true"]
        C -->|"False"| E["return false"]
        B -->|"Status::available"| F["return true"]
        B -->|"Status::unscheduled"| G["return false"]
    end
```
*(Sources: [mlx/array.h:387-416](), [mlx/array.cpp:131-143]())*

---

## Computation Graph Structure

Arrays act as handles to nodes in a directed acyclic graph (DAG). The underlying metadata and graph topology are stored in a shared `ArrayDesc` structure managed by `std::shared_ptr<ArrayDesc>` inside `array` [mlx/array.h:28]().

### ArrayDesc Structure and Graph Node Mapping

```mermaid
graph TB
    subgraph "Code Entity Space"
        Array["mlx::core::array"] --> Desc["std::shared_ptr&lt;ArrayDesc&gt;<br/>array_desc_"]
        Desc --> Shape["Shape shape<br/>Strides strides<br/>Dtype dtype"]
        Desc --> Prim["std::shared_ptr&lt;Primitive&gt;<br/>primitive"]
        Desc --> Inputs["std::vector&lt;array&gt;<br/>inputs"]
        Desc --> Siblings["std::vector&lt;array&gt;<br/>siblings"]
        Desc --> Stat["Status status"]
        Desc --> Ev["Event event"]
        Prim --> Dispatch["eval_cpu() / eval_gpu()"]
    end
```
*(Sources: [mlx/array.h:468-517](), [mlx/array.cpp:244-273]())*

Each `ArrayDesc` holds:
- **Dimensions and Type**: `shape`, `strides`, and `dtype` [mlx/array.h:468-477]().
- **Primitive**: A shared pointer to a `Primitive` subclass that implements `eval_cpu` and `eval_gpu` [mlx/array.h:478]().
- **Inputs**: A `std::vector<array>` containing parent nodes in the computation graph [mlx/array.h:479]().
- **Siblings**: Additional outputs generated by multi-output primitives (e.g., `split`), linked via `array::make_arrays` [mlx/array.cpp:42-58]().

---

## Evaluation Pipeline: eval_impl

Evaluation is orchestrated by `eval_impl(std::vector<array> outputs, bool async)` [mlx/transforms.cpp:80-294](). It executes in three distinct phases:

```mermaid
graph TB
    subgraph "Code Entity Space"
        Entry["mlx::core::eval_impl()"] --> P1["Phase 1: Dependency Discovery<br/>std::stack dfs & in-degree cache"]
        P1 --> P2["Phase 2: Tape Building<br/>BFS / env::bfs_max_width()"]
        P2 --> P3["Phase 3: Execution Loop<br/>Reverse Iteration over Tape"]
        P3 --> DispatchCPU["cpu::eval(arr)<br/>mlx/backend/cpu/eval.h"]
        P3 --> DispatchGPU["gpu::eval(arr)<br/>mlx/backend/gpu/eval.h"]
    end
```
*(Sources: [mlx/transforms.cpp:80-294](), [mlx/transforms.cpp:112-215]())*

### Phase 1: Dependency Discovery (DFS Traversal)
A depth-first search traverses from the target outputs backwards through `array::inputs()`. It records node in-degrees in a hash cache (`std::unordered_map<std::uintptr_t, int> cache`) and identifies stream boundaries requiring synchronization fences (`needs_fence`) [mlx/transforms.cpp:112-178]().

### Phase 2: Tape Building (BFS with Width Limit)
Using the in-degree counts, a breadth-first search constructs an execution tape (`std::deque<array> tape`) in topological order. If tape width exceeds `env::bfs_max_width()`, it falls back to depth-first processing to bound peak memory usage [mlx/transforms.cpp:180-215]().

### Phase 3: Execution and Dispatch
The evaluation engine iterates through the tape, validating readiness, inserting cross-stream fences, and invoking backend-specific evaluation (`cpu::eval` or `gpu::eval`) [mlx/transforms.cpp:217-280]().

Sources: [mlx/transforms.cpp:80-294]()

---

## Stream Management and Scheduler

Multi-stream execution is managed via `Stream` structs [mlx/stream.h:12-23]() and the `scheduler::Scheduler` singleton [mlx/scheduler.h:20-78]().

### Stream Execution Flow and Scheduler Threads

```mermaid
sequenceDiagram
    autonumber
    participant Main as "Main Thread / eval_impl"
    participant Sched as "mlx::core::scheduler::Scheduler"
    participant Thread as "scheduler::StreamThread"
    participant Device as "Device Backend (CPU/GPU)"

    Main->>Sched: enqueue(Stream s, Task task)
    Sched->>Thread: get_thread(s).enqueue(task)
    Note over Thread: Mutex lock & queue push
    Thread->>Thread: thread_fn() pops task
    Thread->>Device: Execute primitive eval_cpu / eval_gpu
    Device-->>Thread: Task completion
    Thread->>Sched: notify_task_completion(s)
```
*(Sources: [mlx/scheduler.cpp:42-114](), [mlx/scheduler.h:20-76]())*

### Synchronization Primitives
- **`Fence`**: Synchronizes execution between distinct streams within an evaluation batch [mlx/transforms.cpp:92-102]().
- **`Event`**: Tracks asynchronous completion of arrays across evaluation calls and binds to backend command buffers [mlx/array.h:488](), [mlx/backend/metal/eval.cpp:59-69]().

Sources: [mlx/scheduler.cpp:40-146](), [mlx/transforms.cpp:92-153]()

---

## Memory Management and Task Scheduler

To avoid resource exhaustion and deadlocks:
- **`MAX_ACTIVE_TASKS`**: The scheduler limits concurrent active tasks (`MAX_ACTIVE_TASKS = 10`), waiting via condition variables if limits are reached [mlx/transforms.cpp:25](), [mlx/scheduler.h:36-64]().
- **Graph Detachment**: Once an array is evaluated and is not an active gradient tracer (`is_tracer() == false`), `array::detach()` is invoked to release graph inputs and primitives, freeing memory [mlx/array.cpp:117-130]().

Sources: [mlx/transforms.cpp:25](), [mlx/array.cpp:117-130](), [mlx/scheduler.h:36-64]()

---

## Summary of Key Classes

| Class / Function | Role | File Location |
|------------------|------|---------------|
| `array` | Public handle representing a node in the graph. | [mlx/array.h:27]() |
| `ArrayDesc` | Internal structure holding shape, dtype, primitive, inputs, and status. | [mlx/array.h:468]() |
| `eval_impl` | Three-phase evaluation pipeline (DFS discovery, tape build, dispatch). | [mlx/transforms.cpp:80]() |
| `Scheduler` | Manages stream worker threads and execution queues. | [mlx/scheduler.h:20]() |
| `Stream` | Identifies an execution queue on a specific device. | [mlx/stream.h:12]() |

Sources: [mlx/array.h](), [mlx/transforms.cpp](), [mlx/scheduler.h](), [mlx/stream.h]()

---

# Page: Automatic Differentiation (VJP and JVP)

# Automatic Differentiation (VJP and JVP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/ops.rst](docs/src/python/ops.rst)
- [docs/src/python/transforms.rst](docs/src/python/transforms.rst)
- [mlx/array.cpp](mlx/array.cpp)
- [mlx/array.h](mlx/array.h)
- [mlx/backend/metal/primitives.cpp](mlx/backend/metal/primitives.cpp)
- [mlx/ops.cpp](mlx/ops.cpp)
- [mlx/ops.h](mlx/ops.h)
- [mlx/primitives.cpp](mlx/primitives.cpp)
- [mlx/primitives.h](mlx/primitives.h)
- [mlx/transforms.cpp](mlx/transforms.cpp)
- [mlx/types/bf16.h](mlx/types/bf16.h)
- [mlx/types/fp16.h](mlx/types/fp16.h)
- [python/src/ops.cpp](python/src/ops.cpp)
- [python/tests/test_autograd.py](python/tests/test_autograd.py)
- [python/tests/test_ops.py](python/tests/test_ops.py)
- [tests/array_tests.cpp](tests/array_tests.cpp)
- [tests/autograd_tests.cpp](tests/autograd_tests.cpp)
- [tests/ops_tests.cpp](tests/ops_tests.cpp)

</details>



## Purpose and Scope

This document describes MLX's automatic differentiation system, which enables computation of derivatives for arbitrary array functions. MLX implements both reverse-mode differentiation (Vector-Jacobian Products, VJP) and forward-mode differentiation (Jacobian-Vector Products, JVP). These transformations operate on MLX's lazy computation graph to efficiently compute gradients without requiring explicit derivative definitions in user code.

For information about the computation graph construction and evaluation, see [3.1 Computation Graph and Evaluation](). For information about graph compilation and optimization, see [3.4 Compilation and Graph Optimization]().

Sources: [mlx/transforms.cpp:327-690](), [mlx/primitives.h:78-92]()

## System Architecture

MLX's automatic differentiation system consists of three main components:

| Component | Location | Description |
|-----------|----------|-------------|
| **Tracing Mechanism** | [mlx/transforms.cpp:69-78]() | Uses `detail::InTracing` and `detail::InExportTracing` to mark arrays during graph transformation |
| **Graph Construction** | [mlx/transforms.cpp:395-429]() | DFS traversal builds topologically sorted tape of operations for VJP |
| **Primitive Differentiation** | [mlx/primitives.h:78-92]() | Each `Primitive` subclass implements `vjp()` and `jvp()` methods |

### High-Level Data Flow

**Diagram: Automatic Differentiation System Overview**

```mermaid
graph TB
    subgraph "Python API Layer"
        PyGrad["mx.grad(fun)<br/>python/src/transforms.cpp"]
        PyVJP["mx.vjp(fun, primals, cotans)<br/>python/src/transforms.cpp"]
        PyJVP["mx.jvp(fun, primals, tangents)<br/>python/src/transforms.cpp"]
    end
    
    subgraph "C++ Transform API"
        VJP["vjp(fun, primals, cotans, argnums)<br/>mlx/transforms.cpp:327"]
        JVP["jvp(fun, primals, tangents)<br/>mlx/transforms.cpp:526"]
        ValAndGrad["value_and_grad(fun, argnums)<br/>mlx/transforms.cpp:652"]
    end
    
    subgraph "Tracing System"
        InTracing["detail::InTracing<br/>mlx/transforms.cpp:69<br/>RAII tracing guard"]
        SetTracers["array::set_tracer(true)<br/>mlx/array.h:433"]
        RunFn["Execute fun(tracers)<br/>Builds computation graph"]
    end
    
    subgraph "Tape Construction"
        DFS["DFS Traversal<br/>std::function recurse<br/>mlx/transforms.cpp:395"]
        Tape["std::deque&lt;array&gt; tape<br/>Topologically sorted"]
        CalcGrad["std::unordered_set calc_grad<br/>Tracks which arrays need grads"]
    end
    
    subgraph "Gradient Computation"
        CotanMap["std::unordered_map cotan_map<br/>mlx/transforms.cpp:437"]
        TanMap["std::unordered_map tan_map<br/>mlx/transforms.cpp:605"]
        PrimVJP["primitive.vjp(primals, cotans, argnums, outputs)<br/>mlx/primitives.h:88"]
        PrimJVP["primitive.jvp(primals, tangents, argnums)<br/>mlx/primitives.h:80"]
    end
    
    PyGrad --> ValAndGrad
    PyVJP --> VJP
    PyJVP --> JVP
    
    ValAndGrad --> VJP
    
    VJP --> InTracing
    JVP --> InTracing
    
    InTracing --> SetTracers
    SetTracers --> RunFn
    
    RunFn --> DFS
    DFS --> Tape
    DFS --> CalcGrad
    
    Tape --> CotanMap
    Tape --> TanMap
    
    CotanMap --> PrimVJP
    TanMap --> PrimJVP
```

Sources: [mlx/transforms.cpp:327-690](), [mlx/primitives.h:78-92](), [mlx/array.h:433]()

## Core Concepts

### Tracer Arrays

Tracer arrays prevent premature graph detachment during transformations. The `array` class maintains a `bool is_tracer` flag in its `ArrayDesc` structure.

**Diagram: Tracer Array Lifecycle and State Management**

```mermaid
graph TB
    subgraph "Array State Flags"
        IsTracer["ArrayDesc::is_tracer<br/>mlx/array.h:482<br/>bool flag"]
    end
    
    subgraph "Global Tracing State"
        TraceStack["InTracing::trace_stack()<br/>mlx/transforms.cpp:69<br/>std::vector&lt;std::pair&lt;char,char&gt;&gt;"]
        GradCounter["InTracing::grad_counter<br/>mlx/transforms.cpp:73<br/>thread_local int"]
        RetainCounter["RetainGraph::tracing_counter<br/>mlx/transforms.cpp:78<br/>thread_local int"]
    end
    
    subgraph "Tracer Management API"
        SetTracer["array::set_tracer(bool is_tracer)<br/>mlx/array.h:433"]
        IsTracerMethod["array::is_tracer() const<br/>mlx/array.cpp:164-167"]
        InTracingFn["detail::in_tracing()<br/>mlx/transforms_impl.h:69-71"]
        RetainGraphFn["detail::retain_graph()<br/>mlx/transforms_impl.h:84-86"]
    end
    
    subgraph "Lifecycle Control"
        MarkTracer["set_tracer(true)<br/>mlx/transforms.cpp:341"]
        Evaluate["eval_impl() called<br/>mlx/transforms.cpp:80"]
        CheckDetach["is_tracer() check<br/>mlx/transforms.cpp:125-134"]
        Detach["detach() or keep graph<br/>mlx/array.cpp:117-130"]
    end
    
    SetTracer --> IsTracer
    IsTracerMethod --> IsTracer
    IsTracerMethod --> InTracingFn
    IsTracerMethod --> RetainGraphFn
    
    InTracingFn --> TraceStack
    RetainGraphFn --> RetainCounter
    
    MarkTracer --> Evaluate
    Evaluate --> CheckDetach
    CheckDetach -->|"is_tracer()=false"| Detach
```

**Array Tracer Management Methods**:

| Method | Location | Behavior |
|--------|----------|----------|
| `set_tracer(bool)` | [mlx/array.h:433]() | Sets `array_desc_->is_tracer` flag directly |
| `is_tracer() const` | [mlx/array.cpp:164-167]() | Returns `(is_tracer && in_tracing()) || retain_graph()` |
| `detach()` | [mlx/array.cpp:117-130]() | Clears primitive, inputs, and siblings to free memory |

Sources: [mlx/array.h:433](), [mlx/array.cpp:117-130](), [mlx/array.cpp:164-167](), [mlx/transforms.cpp:69-78]()

### Graph Construction and Topological Sorting

During differentiation, MLX builds a tape (topologically sorted list) of operations that need gradients computed. The algorithm performs a depth-first search to determine dependencies.

**VJP Topological Sort Algorithm**:

```mermaid
graph TB
    Start["Start: Output Arrays"]
    
    InitCache["Initialize cache<br/>transforms.cpp:381"]
    
    DFS["DFS Recursion<br/>recurse() function<br/>transforms.cpp:395"]
    
    CheckCache["Check if array<br/>in cache"]
    
    MarkTracer["Mark array and siblings<br/>set_tracer(false)<br/>transforms.cpp:401"]
    
    RecurseInputs["Recurse on<br/>input arrays<br/>transforms.cpp:407"]
    
    CheckStopGrad["Check for<br/>StopGradient<br/>transforms.cpp:412"]
    
    CheckNeedGrad["Any input needs<br/>gradient?<br/>transforms.cpp:419"]
    
    AddToTape["Add to tape<br/>transforms.cpp:421"]
    
    Done["Tape Complete:<br/>Reverse Topological Order"]
    
    Start --> InitCache
    InitCache --> DFS
    DFS --> CheckCache
    CheckCache -->|"Not in cache"| MarkTracer
    MarkTracer --> RecurseInputs
    RecurseInputs --> CheckStopGrad
    CheckStopGrad -->|"Not StopGrad"| CheckNeedGrad
    CheckNeedGrad -->|"Yes"| AddToTape
```

Sources: [mlx/transforms.cpp:381-433]()

## Reverse-Mode Differentiation (VJP)

Vector-Jacobian Products (VJP) compute gradients by propagating derivatives backward through the computation graph. This is the fundamental operation underlying `mx.grad()`.

### VJP Implementation

The `vjp()` function signature and overloads:

| Function | Location | Purpose |
|----------|----------|---------|
| `vjp(fun, primals, cotans, argnums)` | [mlx/transforms.cpp:327]() | Core VJP with argument selection |
| `vjp(fun, primals, cotans)` | [mlx/transforms.cpp:506]() | VJP for all arguments |

**VJP Algorithm Flow**:

```mermaid
graph TB
    subgraph "Phase 1: Forward Pass"
        SetTracing["Set InTracing flag<br/>transforms.cpp:333"]
        CreateTracers["Create tracer arrays<br/>transforms.cpp:336"]
        RunFunction["Execute function<br/>transforms.cpp:346"]
    end
    
    subgraph "Phase 2: Build Tape"
        TopoSort["Topological sort<br/>DFS from outputs<br/>transforms.cpp:381"]
        BuildTape["Build tape of arrays"]
    end
    
    subgraph "Phase 3: Backward Pass"
        InitCotan["Initialize cotan_map<br/>transforms.cpp:437"]
        ReverseTape["Iterate tape backwards<br/>transforms.cpp:444"]
        CallVJP["Call primitive.vjp()<br/>transforms.cpp:479"]
        Accumulate["Accumulate gradients<br/>transforms.cpp:482"]
    end
    
    SetTracing --> CreateTracers
    CreateTracers --> RunFunction
    RunFunction --> TopoSort
    TopoSort --> BuildTape
    BuildTape --> InitCotan
    InitCotan --> ReverseTape
    ReverseTape --> CallVJP
    CallVJP --> Accumulate
```

Sources: [mlx/transforms.cpp:327-504]()

### Primitive VJP Interface

Each `Primitive` subclass implements `vjp()` to define gradient backpropagation rules.

**Diagram: Primitive::vjp Method Signature and Flow**

```mermaid
graph TB
    subgraph "Base Class Definition"
        PrimitiveBase["class Primitive<br/>mlx/primitives.h:49"]
        VJPSignature["virtual std::vector&lt;array&gt; vjp(...)<br/>mlx/primitives.h:88"]
    end
    
    subgraph "Example Implementations"
        AbsVJP["Abs::vjp<br/>mlx/primitives.cpp:219"]
        AddVJP["Add::vjp<br/>mlx/primitives.cpp:254"]
        MatmulVJP["Matmul::vjp<br/>mlx/primitives.cpp:846"]
    end
    
    PrimitiveBase --> VJPSignature
    VJPSignature -.->|"Dispatches to"| AbsVJP
    VJPSignature -.->|"Dispatches to"| AddVJP
    VJPSignature -.->|"Dispatches to"| MatmulVJP
```

**VJP Method Arguments**:

| Parameter | Type | Description |
|-----------|------|-------------|
| `primals` | `const std::vector<array>&` | Original inputs to the forward operation |
| `cotangents` | `const std::vector<array>&` | Gradients w.r.t. outputs |
| `argnums` | `const std::vector<int>&` | Indices of inputs that need gradients |
| `outputs` | `const std::vector<array>&` | Forward pass results |

**Common VJP Patterns**:

```cpp
// Abs VJP implementation [mlx/primitives.cpp:219-227]
std::vector<array> Abs::vjp(...) {
  return {multiply(cotangents[0], sign(primals[0], stream()), stream())};
}
```

Sources: [mlx/primitives.h:88-92](), [mlx/primitives.cpp:219-227]()

## Forward-Mode Differentiation (JVP)

Jacobian-Vector Products (JVP) compute directional derivatives by propagating tangent vectors forward through the computation graph.

### JVP Implementation

The `jvp()` function signature and overloads:

| Function | Location | Purpose |
|----------|----------|---------|
| `jvp(fun, primals, tangents)` | [mlx/transforms.cpp:526]() | Core JVP implementation |

**JVP Algorithm Flow**:

```mermaid
graph TB
    subgraph "Phase 1: Setup"
        SetTracing["Set InTracing flag<br/>transforms.cpp:531"]
        RunFunction["Execute function<br/>transforms.cpp:551"]
    end
    
    subgraph "Phase 2: Build Tape"
        TopoSort["Topological sort<br/>Forward DFS<br/>transforms.cpp:565"]
    end
    
    subgraph "Phase 3: Forward Pass"
        InitTanMap["Initialize tan_map<br/>transforms.cpp:605"]
        ForwardTape["Iterate tape forward<br/>transforms.cpp:610"]
        CallJVP["Call primitive.jvp()<br/>transforms.cpp:621"]
    end
    
    SetTracing --> RunFunction
    RunFunction --> TopoSort
    TopoSort --> InitTanMap
    InitTanMap --> ForwardTape
    ForwardTape --> CallJVP
```

Sources: [mlx/transforms.cpp:526-639]()

### Primitive JVP Interface

Each `Primitive` subclass implements `jvp()` for forward-mode differentiation.

**Diagram: Primitive::jvp Method Signature and Flow**

```mermaid
graph TB
    subgraph "Base Class Definition"
        PrimitiveBase["class Primitive<br/>mlx/primitives.h:49"]
        JVPSignature["virtual std::vector&lt;array&gt; jvp(...)<br/>mlx/primitives.h:80"]
    end
    
    subgraph "Example Implementations"
        AbsJVP["Abs::jvp<br/>mlx/primitives.cpp:229"]
        AddJVP["Add::jvp<br/>mlx/primitives.cpp:244"]
    end
    
    PrimitiveBase --> JVPSignature
    JVPSignature -.->|"Dispatches to"| AbsJVP
    JVPSignature -.->|"Dispatches to"| AddJVP
```

**Common JVP Patterns**:

```cpp
// Add JVP implementation [mlx/primitives.cpp:244-252]
std::vector<array> Add::jvp(...) {
  return {add(tangents[0], tangents[1], stream())};
}
```

Sources: [mlx/primitives.h:80-83](), [mlx/primitives.cpp:244-252]()

## Gradient API

### value_and_grad

The `value_and_grad()` function combines forward evaluation with gradient computation.

**Key Implementation Details**:

1. **Stop Gradient on Auxiliary Outputs**: Automatically applies `stop_gradient()` to all outputs except the first [mlx/transforms.cpp:677-683]().
2. **Scalar Loss Requirement**: Initializes cotangent as `array(1.0f)`, requiring the first output to be scalar [mlx/transforms.cpp:687]().

Sources: [mlx/transforms.cpp:652-690]()

## Stop Gradient

The `StopGradient` primitive blocks gradient flow during differentiation.

**Implementation Details**:

| Aspect | VJP Behavior | JVP Behavior |
|--------|--------------|--------------|
| **Detection** | [mlx/transforms.cpp:412-416]() | [mlx/transforms.cpp:581-586]() |
| **Action** | Skip adding to tape, preventing backward pass | Skip adding to tape, blocking tangent propagation |

Sources: [mlx/transforms.cpp:412-416](), [mlx/transforms.cpp:581-586]()

## Custom Transformations

MLX provides APIs for defining custom differentiation rules via `custom_function`, `custom_vjp`, and `checkpoint`.

### custom_function

The `custom_function` API allows users to override the VJP, JVP, and Vmap behavior for a specific function [mlx/transforms.cpp:946-1041]().

### checkpoint

The `checkpoint` transformation is used for memory-efficient gradient computation by recomputing the forward pass during backpropagation [mlx/transforms.cpp:1052-1063](). It uses `depends()` to force recomputation [mlx/transforms.cpp:1054-1060]().

Sources: [mlx/transforms.cpp:946-1063]()

## Graph Retention During Evaluation

MLX provides mechanisms to retain computation graphs during evaluation within transformations.

### RetainGraph Mechanism

The `detail::RetainGraph` class is an RAII guard that increments a `tracing_counter` [mlx/transforms.cpp:78](). When this counter is non-zero, the system avoids detaching arrays from the computation graph during evaluation [mlx/array.cpp:164-167](). This is critical for computing higher-order gradients where the gradient computation itself needs to be traced.

Sources: [mlx/transforms.cpp:78](), [mlx/array.cpp:164-167]()

---

# Page: Vectorization (vmap)

# Vectorization (vmap)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/array.cpp](mlx/array.cpp)
- [mlx/array.h](mlx/array.h)
- [mlx/backend/metal/indexing.cpp](mlx/backend/metal/indexing.cpp)
- [mlx/backend/metal/jit/indexing.h](mlx/backend/metal/jit/indexing.h)
- [mlx/transforms.cpp](mlx/transforms.cpp)
- [mlx/types/bf16.h](mlx/types/bf16.h)
- [mlx/types/fp16.h](mlx/types/fp16.h)
- [python/tests/test_vmap.py](python/tests/test_vmap.py)
- [tests/array_tests.cpp](tests/array_tests.cpp)
- [tests/autograd_tests.cpp](tests/autograd_tests.cpp)
- [tests/vmap_tests.cpp](tests/vmap_tests.cpp)

</details>



## Purpose and Scope

This page documents the `vmap` transformation in MLX, which automatically vectorizes functions to operate over batch dimensions. The `vmap` system allows users to write functions that operate on single examples and automatically transform them to efficiently process batches of data by manipulating array axes and dispatching to primitive-specific batching implementations.

For automatic differentiation (gradient computation), see [Automatic Differentiation (VJP and JVP)](3.2). For JIT compilation and graph optimization, see [Compilation and Graph Optimization](3.4).

Sources: [python/tests/test_vmap.py:11-32](), [mlx/transforms.h:1-25]()

## Overview

The `vmap` transformation takes a function and a specification of which input axes to vectorize over, then returns a new function that applies the original function to each slice along those axes. Unlike manual batching with loops or explicit dimension manipulation, `vmap` maintains a computation graph and delegates to primitive-specific batching implementations for efficiency.

**Key capabilities:**
- Vectorize functions over specified input axes.
- Map outputs to specified axes.
- Handle mixed batched/unbatched inputs (via `in_axes=-1` for unbatched).
- Support nested `vmap` calls for multi-dimensional batching.
- Work with pytree structures (dicts, lists, tuples of arrays).

**Example usage:**
```python
# Vectorize a unary function
out = mx.vmap(mx.exp)(mx.array([[1, 2], [3, 4]]))  # Apply exp to each row

# Vectorize with different input/output axes
out = mx.vmap(fn, in_axes=(0, 1), out_axes=2)(x, y)

# Mix batched and unbatched inputs
out = mx.vmap(fn, in_axes=(0, None))(batched_x, scalar_y)
```

Sources: [python/tests/test_vmap.py:11-32](), [tests/vmap_tests.cpp:9-28]()

## System Architecture

The `vmap` transformation operates through a two-phase trace-and-replace mechanism coordinated between Python bindings and C++ core implementation.

### Mapping Natural Language to Code Entities

| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Vectorization Entry Point** | `vmap` (Python) | `python/src/transforms.cpp` |
| **Tracing Phase** | `vmap_trace` | `mlx/transforms_impl.h` |
| **Replacement Phase** | `vmap_replace` | `mlx/transforms_impl.h` |
| **Vectorization Flag** | `InTracing` | `mlx/transforms_impl.h` |
| **Primitive Dispatch** | `Primitive::vmap` | `mlx/primitives.h` |

```mermaid
graph TB
    subgraph "Python Layer"
        PY_VMAP["vmap (python/src/transforms.cpp)"]
        TREE_FLATTEN["tree_flatten"]
        AXES_CONVERT["axes_to_flat_tree"]
        TREE_UNFLATTEN["tree_unflatten"]
    end
    
    subgraph "C++ Core"
        VMAP_TRACE["vmap_trace (mlx/transforms_impl.h)"]
        VMAP_REPLACE["vmap_replace (mlx/transforms_impl.h)"]
        TRACER_INPUTS["Tracer Arrays (array::set_tracer)"]
        TRACED_GRAPH["Traced Computation Graph"]
    end
    
    subgraph "Primitive Dispatch"
        PRIM_VMAP["Primitive::vmap()"]
        ADD_VMAP["Add::vmap"]
        MATMUL_VMAP["Matmul::vmap"]
        REDUCE_VMAP["Reduce::vmap"]
    end
    
    PY_VMAP --> TREE_FLATTEN
    PY_VMAP --> AXES_CONVERT
    TREE_FLATTEN --> VMAP_TRACE
    AXES_CONVERT --> VMAP_TRACE
    
    VMAP_TRACE --> TRACER_INPUTS
    TRACER_INPUTS --> TRACED_GRAPH
    TRACED_GRAPH --> VMAP_REPLACE
    
    VMAP_REPLACE --> PRIM_VMAP
    PRIM_VMAP --> ADD_VMAP
    PRIM_VMAP --> MATMUL_VMAP
    PRIM_VMAP --> REDUCE_VMAP
    
    VMAP_REPLACE --> TREE_UNFLATTEN
    TREE_UNFLATTEN --> PY_VMAP
```

Sources: [mlx/array.cpp:164-167]()

## Trace and Replace Pipeline

The `vmap` transformation follows a two-stage pipeline: first tracing the computation with symbolic inputs, then replacing those with real arrays while applying axis transformations.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PyVmap as "vmap (Python)"
    participant Trace as "vmap_trace"
    participant UserFn as "User Function"
    participant Replace as "vmap_replace"
    participant Primitives as "Primitive::vmap"
    
    User->>PyVmap: vmap(fn, in_axes, out_axes)(inputs)
    PyVmap->>PyVmap: Flatten pytree inputs
    
    PyVmap->>Trace: vmap_trace(fn, inputs, in_axes)
    Note over Trace: Create tracer inputs (array::set_tracer)
    Trace->>UserFn: Call fn(tracer_inputs)
    UserFn->>UserFn: Build computation graph
    UserFn-->>Trace: Return traced outputs
    Note over Trace: Capture computation graph
    Trace-->>PyVmap: (trace_inputs, trace_outputs)
    
    PyVmap->>Replace: vmap_replace(inputs, trace_inputs, trace_outputs, in_axes, out_axes)
    
    loop For each primitive in graph
        Replace->>Primitives: primitive.vmap(inputs, in_axes)
        Primitives-->>Replace: (batched_outputs, out_axes)
    end
    
    Replace-->>PyVmap: Batched outputs
    PyVmap->>PyVmap: Unflatten pytree outputs
    PyVmap-->>User: Return vmapped results
```

**Phase 1: Tracing** (`mlx/transforms_impl.h`)
- Creates "tracer" arrays using `make_tracer` [mlx/transforms.cpp:32-45]().
- Tracer arrays return `true` for `is_tracer()` [mlx/array.cpp:164-167]().
- Calls the user function with these tracers to build a computation graph.
- Returns both the tracer inputs and traced outputs.

**Phase 2: Replacement** (`mlx/transforms_impl.h`)
- Traverses the traced computation graph.
- For each primitive, calls its `vmap` method with appropriate axis information.
- Applies axis transformations (moving batch dimension, broadcasting, etc.).
- Returns vectorized outputs with correct axis placement.

Sources: [mlx/transforms.cpp:32-45](), [mlx/array.cpp:164-167]()

## Axis Specification and Transformation

The `vmap` system uses integer axis indices to specify which dimensions to vectorize over, with special handling for unbatched inputs and output placement.

### Input Axis Specification

| Axis Value | Meaning | Example |
| :--- | :--- | :--- |
| `0, 1, 2, ...` | Vectorize over specified axis | `in_axes=0` vectorizes over first dimension |
| `-1` | Unbatched input (broadcast to all slices) | `in_axes=(0, -1)` for batched + scalar |
| Tuple/Dict | Per-input axis specs for multiple arguments | `in_axes=(0, 1, None)` |

### Output Axis Specification  

| Axis Value | Meaning | Example |
| :--- | :--- | :--- |
| `0, 1, 2, ...` | Place batch dimension at specified axis | `out_axes=1` puts batch as second dim |
| Tuple/Dict | Per-output axis specs for multiple returns | `out_axes={'a': 0, 'b': 1}` |

Sources: [python/tests/test_vmap.py:20-32](), [python/tests/test_vmap.py:111-165]()

## Primitive vmap Interface

Each primitive must implement a `vmap` method that defines how to batch that operation. The method signature returns both the batched outputs and their corresponding output axes.

```mermaid
classDiagram
    class Primitive {
        +vmap(inputs, axes) pair~vector~array~, vector~int~~
    }
    
    class UnaryOp {
        +vmap(inputs, axes)
    }
    
    class BinaryOp {
        +vmap(inputs, axes)
    }
    
    class Matmul {
        +vmap(inputs, axes)
    }
    
    Primitive <|-- UnaryOp
    Primitive <|-- BinaryOp
    Primitive <|-- Matmul
```

### Common vmap Patterns

**Pattern 1: Unary operations** (element-wise ops like `exp`, `sin`, `abs`)
- Simply pass the batch axis through unchanged.
- Example: `vmap(exp)` on shape `[B, N]` → output shape `[B, N]`.

**Pattern 2: Binary operations** (ops like `add`, `multiply`)
- Align batch axes to the same position.
- Handle broadcasting for unbatched inputs (`axis=-1`).
- Example: `vmap(add, in_axes=(0, -1))` broadcasts the second input [python/tests/test_vmap.py:104-109]().

**Pattern 3: Reductions** (`sum`, `mean`, `argmax`)
- Adjust reduction axes to account for batch dimension.
- If reducing over batch axis, it's treated as a regular reduction.

Sources: [python/tests/test_vmap.py:33-110](), [tests/vmap_tests.cpp:9-207]()

## Evaluation and Graph Retention

During `vmap` tracing, the system must not evaluate intermediate arrays, as this would destroy the computation graph needed for replacement. The `InTracing` mechanism prevents premature evaluation.

**Key invariant:** Tracer arrays maintain their computation graph and are never evaluated during tracing.

**Error case:**
If `eval` is called on a tracer array during a transformation, it throws an `invalid_argument` [mlx/transforms.cpp:130-134]().

```cpp
if (in.is_tracer()) {
  throw std::invalid_argument(
      "[eval] Attempting to eval an array during function"
      " transformations like compile or vmap is not allowed.");
}
```

Sources: [mlx/transforms.cpp:124-143](), [python/tests/test_vmap.py:209-238]()

## Implementation Details

### Tracing Mechanism

The `InTracing` guard (`mlx/transforms_impl.h`) signals to the evaluation system that computation graphs must be retained. It uses a thread-local `trace_stack_` to manage nested transformations [mlx/transforms.cpp:69-72]().

```cpp
struct InTracing {
  static bool in_tracing() {
    return !trace_stack().empty();
  }
};
```

An array is considered a tracer if `array_desc_->is_tracer` is true and `detail::in_tracing()` returns true [mlx/array.cpp:164-167]().

### Synchronizer Primitive

During evaluation, MLX uses a special `Synchronizer` primitive to synchronize with the main thread [mlx/transforms.cpp:51-59](). It is an empty primitive used to build the evaluation tape.

Sources: [mlx/transforms.cpp:51-59](), [mlx/transforms.cpp:69-72](), [mlx/array.cpp:164-167]()

---

# Page: Compilation and Graph Optimization

# Compilation and Graph Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/common/compiled.cpp](mlx/backend/common/compiled.cpp)
- [mlx/backend/common/compiled.h](mlx/backend/common/compiled.h)
- [mlx/backend/cpu/compiled.cpp](mlx/backend/cpu/compiled.cpp)
- [mlx/backend/cpu/compiled_preamble.h](mlx/backend/cpu/compiled_preamble.h)
- [mlx/backend/cpu/jit_compiler.cpp](mlx/backend/cpu/jit_compiler.cpp)
- [mlx/backend/cpu/jit_compiler.h](mlx/backend/cpu/jit_compiler.h)
- [mlx/backend/cpu/make_compiled_preamble.ps1](mlx/backend/cpu/make_compiled_preamble.ps1)
- [mlx/backend/cpu/make_compiled_preamble.sh](mlx/backend/cpu/make_compiled_preamble.sh)
- [mlx/backend/cuda/compiled.cpp](mlx/backend/cuda/compiled.cpp)
- [mlx/backend/cuda/custom_kernel.cpp](mlx/backend/cuda/custom_kernel.cpp)
- [mlx/backend/cuda/indexing.cpp](mlx/backend/cuda/indexing.cpp)
- [mlx/backend/cuda/jit_module.cpp](mlx/backend/cuda/jit_module.cpp)
- [mlx/backend/cuda/jit_module.h](mlx/backend/cuda/jit_module.h)
- [mlx/backend/no_cpu/compiled.cpp](mlx/backend/no_cpu/compiled.cpp)
- [mlx/compile.cpp](mlx/compile.cpp)
- [mlx/compile.h](mlx/compile.h)
- [mlx/compile_impl.h](mlx/compile_impl.h)
- [mlx/small_vector.h](mlx/small_vector.h)
- [mlx/transforms.h](mlx/transforms.h)
- [mlx/transforms_impl.h](mlx/transforms_impl.h)
- [python/src/transforms.cpp](python/src/transforms.cpp)
- [python/tests/test_compile.py](python/tests/test_compile.py)
- [python/tests/test_threads.py](python/tests/test_threads.py)
- [tests/compile_tests.cpp](tests/compile_tests.cpp)

</details>



This document details MLX's Just-In-Time (JIT) compilation system. The system optimizes computation graphs by performing simplification passes, fusing compatible operations, and generating optimized kernels for specific hardware backends.

## Compilation Pipeline Overview

The compilation system transforms user functions into optimized computation graphs through a multi-stage pipeline. This process reduces memory bandwidth overhead and improves execution performance by combining multiple operations into a single kernel execution.

**Compilation Pipeline Architecture**

```mermaid
graph TB
    UserFunction["User Function<br/>(Python/C++)"] --> CompileCall["mx.compile()"]
    
    CompileCall --> TracePhase["compile_trace()<br/>Build computation graph"]
    TracePhase --> TracerInputs["Tracer Arrays<br/>(Placeholder inputs)"]
    TracerInputs --> ComputeGraph["Computation Graph<br/>(Lazy evaluation)"]
    
    ComputeGraph --> DFSPhase["compile_dfs()<br/>Graph traversal"]
    DFSPhase --> Tape["Operation Tape<br/>(Execution order)"]
    DFSPhase --> ParentsMap["ParentsMap<br/>(Dependency tracking)"]
    
    Tape --> SimplifyPhase["compile_simplify()<br/>Graph optimization"]
    SimplifyPhase --> ScalarMerge["Scalar Merging"]
    SimplifyPhase --> NoOpRemoval["No-op Removal"]
    SimplifyPhase --> CommonSubexpression["Common Subexpression<br/>Elimination"]
    
    ParentsMap --> FusePhase["compile_fuse()<br/>Operation fusion"]
    FusePhase --> FusablePrimitives["Identify Fusable<br/>Primitives"]
    FusablePrimitives --> CompiledPrimitive["Compiled Primitive<br/>(Fused operations)"]
    
    CompiledPrimitive --> ReplacePhase["compile_replace()<br/>Graph reconstruction"]
    ReplacePhase --> OptimizedGraph["Optimized Graph<br/>(Ready for execution)"]
    
    OptimizedGraph --> CacheEntry["CompileCache<br/>(Function caching)"]
```

Sources: [mlx/compile.cpp:1090-1154](), [mlx/compile.cpp:391-410](), [mlx/compile.cpp:413-540](), [mlx/compile.cpp:562-773](), [mlx/compile.cpp:777-1016](), [mlx/compile.cpp:1018-1083]()

## Graph Tracing and Construction

The process begins with **function tracing**, where the user function is executed with placeholder arrays to capture the computation graph structure.

### Tracer Arrays and Graph Capture

The `compile_trace()` function creates tracer arrays that record operations without performing actual computations:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `tracer_inputs` | Placeholder arrays with target shapes/dtypes | [mlx/compile.cpp:401-406]() |
| `InTracing` flag | Global state preventing graph disposal during evaluation | [mlx/transforms_impl.h:24-32]() |
| Computation graph | Lazy evaluation structure built during function execution | [mlx/compile.cpp:408]() |

The `InTracing` flag is critical because it prevents the graph from being discarded when arrays are evaluated during tracing. This allows the full computation graph to be captured for optimization.

Sources: [mlx/compile.cpp:391-410](), [mlx/transforms_impl.h:24-49]()

### Dependency Tracking with DFS

The `compile_dfs()` function traverses the computation graph to build an execution tape and dependency map:

**Graph Traversal Components**

```mermaid
graph LR
    Inputs["Function Inputs<br/>(Real arrays)"] --> DFSTraversal["compile_dfs()"]
    Outputs["Function Outputs<br/>(Traced arrays)"] --> DFSTraversal
    
    DFSTraversal --> Tape["Execution Tape<br/>(vector&lt;array&gt;)"]
    DFSTraversal --> ParentsMap["ParentsMap<br/>(dependency tracking)"]
    
    ParentsMap --> ParentPairs["Parent-Child Pairs<br/>(array, input_index)"]
    Tape --> TopoOrder["Topological Order<br/>(execution sequence)"]
    
    TopoOrder --> Optimization["Graph Optimization<br/>(simplify/fuse)"]
    ParentPairs --> Optimization
```

Sources: [mlx/compile.cpp:413-540](), [mlx/compile_impl.h:52-55]()

## Graph Simplification

The `compile_simplify()` function performs multiple optimization passes to reduce graph complexity and eliminate redundant computations.

### Optimization Passes

The simplification process identifies and merges identical values and equivalent operations:

| Optimization Type | Detection Method | Implementation |
|------------------|------------------|----------------|
| Scalar merging | Value and dtype comparison | [mlx/compile.cpp:568-596]() |
| No-op removal | `Copy` and `StopGradient` primitives | [mlx/compile.cpp:641-661]() |
| Array equivalence | Primitive type and input comparison | [mlx/compile.cpp:598-623]() |
| Multi-pass optimization | Iterative parent merging and orphan removal | [mlx/compile.cpp:674-772]() |

Sources: [mlx/compile.cpp:562-773]()

## Operation Fusion

The `compile_fuse()` function identifies sequences of compatible operations and combines them into single `Compiled` primitives.

### Fusable Operation Classification

Operations are classified based on their fusion compatibility:

| Category | Primitives | Check Function |
|----------|------------|----------------|
| **Unary** | `Abs`, `Cos`, `Exp`, `Log`, `Sigmoid`, `Sqrt`, etc. | [mlx/compile.cpp:27-46]() |
| **Binary** | `Add`, `Divide`, `Multiply`, `Maximum`, `Subtract`, etc. | [mlx/compile.cpp:48-60]() |
| **Ternary** | `Select` | [mlx/compile.cpp:62-64]() |
| **Broadcast**| `Broadcast` | [mlx/compile.cpp:66-68]() |

An operation is considered `is_fusable()` if it belongs to any of the above categories [mlx/compile.cpp:78-80]().

### Fusion Algorithm and Constraints

The fusion algorithm uses a two-pass recursion strategy to identify subgraphs:

1. **Pass 1: Candidate Collection** [mlx/compile.cpp:816-883](): Collects fusable primitives while respecting depth and input limits.
2. **Pass 2: Tape Construction** [mlx/compile.cpp:900-924](): Builds the internal tape for the `Compiled` primitive in topological order.

**Fusion Constraints:**
- `max_compile_depth`: Limited to 11 to prevent excessive kernel complexity [mlx/compile.cpp:24]().
- `max_compile_arrays`: Limited to 24 inputs to avoid register pressure [mlx/compile.cpp:25]().
- **Stream Matching**: All fused operations must share the same stream [mlx/compile.cpp:834]().
- **Broadcast Handling**: Special logic `split_one()` duplicates broadcasts to avoid blocking fusion [mlx/compile.cpp:859-861]().

Sources: [mlx/compile.cpp:21-80](), [mlx/compile.cpp:777-1016]()

## The Compiled Primitive

The `Compiled` class is a specialized `Primitive` that encapsulates a fused subgraph.

### Kernel Name Generation

The `Compiled` constructor generates a unique `kernel_lib_` string based on the tape [mlx/compile.cpp:96-151](). This string acts as a cache key for backend kernel libraries.

**Kernel Name Encoding:**
- **Operations**: Encodes output name, dtype, itemsize, O/I (Output/Intermediate) flag, and primitive name [mlx/compile.cpp:114-129]().
- **Inputs**: Encodes whether inputs are Constants (`C`), Scalars (`S`), or Vectors (`V`) [mlx/compile.cpp:132-139]().
- **Constants**: Non-finite values like `NaN` or `inf` are handled by emitting `NAN`/`INFINITY` macros [mlx/backend/common/compiled.h:29-36]().

Sources: [mlx/compile.cpp:82-151](), [mlx/backend/common/compiled.h:19-45]()

## Caching Strategy

MLX implements a `CompileCache` to avoid recompilation of identical function graphs.

### Cache Entry Structure

Each cache entry tracks the context required to reuse a compiled function:
- **Inputs/Outputs**: Traced placeholder arrays [mlx/compile_impl.h:46-51]().
- **Tape**: The optimized sequence of operations [mlx/compile_impl.h:56-60]().
- **Constants**: Hashes of constant values baked into the graph [mlx/compile_impl.h:18-22]().

### Shapeless Compilation

When `shapeless=true`, the compiler generates kernels that can handle varying input shapes without recompilation, provided the number of dimensions (`ndim`) and data types remain constant [mlx/compile_impl.h:18-22]().

Sources: [mlx/compile_impl.h:30-43](), [mlx/compile_impl.h:46-51]()

## Backend Implementation

The `Compiled` primitive is evaluated differently depending on the backend.

### CPU JIT Compilation

On CPU, the system generates C++ source code and compiles it into a shared library at runtime.

**CPU Compilation Flow**
```mermaid
graph TD
    CompiledEval["Compiled::eval_cpu()"] --> SourceBuild["build_kernel()<br/>Generate C++ source"]
    SourceBuild --> JitCompiler["JitCompiler::exec()<br/>Invoke cl.exe / g++"]
    JitCompiler --> CacheDLib["CompilerCache::DLib<br/>dlopen() / LoadLibrary()"]
    CacheDLib --> KernelExec["Execute function via dlsym()"]
```

- **Preamble**: A pre-compiled header containing MLX types and SIMD abstractions is embedded in the binary [mlx/backend/cpu/compiled.cpp:61-154]().
- **Compiler Selection**: On Windows, it prefers `cl.exe` from Visual Studio [mlx/backend/cpu/compiled.cpp:106-110](). On other platforms, it uses `g++` [mlx/backend/cpu/compiled.cpp:108-111]().

Sources: [mlx/backend/cpu/compiled.cpp:61-154](), [mlx/backend/cpu/compiled.cpp:156-233]()

### Common Compiled Utilities

The `mlx/backend/common/compiled.cpp` file provides utilities shared across backends:
- `compiled_check_contiguity`: Determines if inputs allow for contiguous memory access [mlx/backend/common/compiled.cpp:78-106]().
- `compiled_allocate_outputs`: Handles output buffer allocation, including input donation for in-place-like optimizations [mlx/backend/common/compiled.cpp:108-166]().
- `compiled_collapse_contiguous_dims`: Simplifies multi-dimensional iteration by collapsing adjacent dimensions [mlx/backend/common/compiled.cpp:168-223]().

Sources: [mlx/backend/common/compiled.cpp:78-244]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/metal.rst](docs/src/python/metal.rst)
- [mlx/allocator.h](mlx/allocator.h)
- [mlx/backend/common/CMakeLists.txt](mlx/backend/common/CMakeLists.txt)
- [mlx/backend/common/reduce.cpp](mlx/backend/common/reduce.cpp)
- [mlx/backend/common/reduce.h](mlx/backend/common/reduce.h)
- [mlx/backend/cuda/allocator.cpp](mlx/backend/cuda/allocator.cpp)
- [mlx/backend/cuda/allocator.h](mlx/backend/cuda/allocator.h)
- [mlx/backend/cuda/cuda_utils.h](mlx/backend/cuda/cuda_utils.h)
- [mlx/backend/cuda/device.cpp](mlx/backend/cuda/device.cpp)
- [mlx/backend/cuda/device.h](mlx/backend/cuda/device.h)
- [mlx/backend/cuda/eval.cpp](mlx/backend/cuda/eval.cpp)
- [mlx/backend/cuda/event.cu](mlx/backend/cuda/event.cu)
- [mlx/backend/cuda/event.h](mlx/backend/cuda/event.h)
- [mlx/backend/cuda/fence.cpp](mlx/backend/cuda/fence.cpp)
- [mlx/backend/cuda/worker.cpp](mlx/backend/cuda/worker.cpp)
- [mlx/backend/cuda/worker.h](mlx/backend/cuda/worker.h)
- [mlx/backend/metal/allocator.cpp](mlx/backend/metal/allocator.cpp)
- [mlx/backend/metal/allocator.h](mlx/backend/metal/allocator.h)
- [mlx/backend/metal/device.cpp](mlx/backend/metal/device.cpp)
- [mlx/backend/metal/device.h](mlx/backend/metal/device.h)
- [mlx/backend/metal/metal.cpp](mlx/backend/metal/metal.cpp)
- [mlx/backend/metal/metal.h](mlx/backend/metal/metal.h)
- [mlx/backend/metal/resident.cpp](mlx/backend/metal/resident.cpp)
- [mlx/backend/metal/resident.h](mlx/backend/metal/resident.h)
- [mlx/backend/no_cpu/CMakeLists.txt](mlx/backend/no_cpu/CMakeLists.txt)
- [python/src/metal.cpp](python/src/metal.cpp)
- [tests/residency_tests.cpp](tests/residency_tests.cpp)

</details>



## Purpose and Scope

This page documents the backend architecture of MLX, which provides the abstraction and dispatch mechanisms required to execute operations across multiple hardware platforms including CPU, Metal (Apple Silicon GPUs), and CUDA (NVIDIA GPUs). The backend layer bridges high-level mathematical operations with hardware-specific runtime APIs.

For detailed technical specifications, implementation internals, and sub-components, refer to the child pages:
- [Device and Stream Abstraction](#4.1)
- [Metal Backend](#4.2)
- [CUDA Backend](#4.3)
- [CPU Backend and Common Utilities](#4.4)

For the core array and primitive dispatch mechanisms that invoke these backends, see [Primitives System and Backend Dispatch](#2.3).

Sources: [mlx/backend/metal/device.h:1-226](), [mlx/backend/cuda/device.h:1-220](), [mlx/backend/cuda/eval.cpp:1-98]()

---

## Device and Stream Abstraction

MLX abstracts hardware execution targets using `Device` and `Stream` structures. A `Device` specifies the hardware category (`Device::Type::cpu` or `Device::Type::gpu`), while a `Stream` couples a device with a specific execution stream index to support multi-stream concurrent execution and synchronization.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Stream["Stream struct<br/>(mlx/stream.h)"]
        CPUDev["Device::cpu<br/>(mlx/device.h)"]
        GPUDev["Device::gpu<br/>(mlx/device.h)"]
        MetalDev["metal::Device<br/>(mlx/backend/metal/device.h)"]
        CudaDev["cu::Device<br/>(mlx/backend/cuda/device.h)"]
    end
    
    Stream --> CPUDev
    Stream --> GPUDev
    GPUDev -->|"Metal Backend"| MetalDev
    GPUDev -->|"CUDA Backend"| CudaDev
```

For details on stream management, event/fence synchronization, and cross-backend interfaces, see [Device and Stream Abstraction](#4.1).

Sources: [mlx/backend/metal/device.h:147-215](), [mlx/backend/cuda/device.h:168-212]()

---

## Metal Backend

The Metal backend provides high-performance GPU execution on Apple Silicon hardware. It centers around a singleton device management model via `metal::Device` [mlx/backend/metal/device.h:147-215]() and resource allocation through `MetalAllocator` [mlx/backend/metal/allocator.h:17-76]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        EvalGPU["gpu::eval()<br/>(mlx/backend/cuda/eval.cpp)"]
        MetalDev["metal::Device<br/>(mlx/backend/metal/device.h)"]
        CommandEnc["metal::CommandEncoder<br/>(mlx/backend/metal/device.h)"]
        Allocator["metal::MetalAllocator<br/>(mlx/backend/metal/allocator.h)"]
    end

    EvalGPU -->|"Dispatches"| MetalDev
    MetalDev -->|"Manages"| CommandEnc
    Allocator -->|"Caches Buffers"| MetalDev
```

For details on Metal device management, command encoding, kernel JIT compilation, and the Steel GEMM/attention library, see [Metal Backend](#4.2).

Sources: [mlx/backend/metal/device.h:24-145](), [mlx/backend/metal/device.h:147-215](), [mlx/backend/metal/allocator.h:17-76]()

---

## CUDA Backend

The CUDA backend targets NVIDIA GPUs, implementing device execution, memory pooling, and CUDA Graph capture. The `cu::Device` class [mlx/backend/cuda/device.h:168-212]() maintains device attributes and compute capabilities, while `CommandEncoder` [mlx/backend/cuda/device.h:21-166]() records kernel launches and captures them into executable CUDA graphs.

```mermaid
graph TD
    subgraph "Code Entity Space"
        EvalGPU["gpu::eval()<br/>(mlx/backend/cuda/eval.cpp)"]
        CudaDev["cu::Device<br/>(mlx/backend/cuda/device.h)"]
        CudaEncoder["cu::CommandEncoder<br/>(mlx/backend/cuda/device.h)"]
        CudaAllocator["cu::CudaAllocator<br/>(mlx/backend/cuda/allocator.h)"]
    end

    EvalGPU -->|"Calls Device::make_current()"| CudaDev
    CudaDev -->|"Uses Stream"| CudaEncoder
    CudaEncoder -->|"Allocates via"| CudaAllocator
```

For details on CUDA graph recording, asynchronous workers, unified memory allocators, and hardware-optimized kernels, see [CUDA Backend](#4.3).

Sources: [mlx/backend/cuda/eval.cpp:43-79](), [mlx/backend/cuda/device.h:21-166](), [mlx/backend/cuda/device.h:168-212]()

---

## CPU Backend and Common Utilities

The CPU backend executes operations directly on host threads without intermediate command queue encoding. It shares a common utility layer located under `mlx/backend/common/` [mlx/backend/common/CMakeLists.txt:1-10]() that handles array broadcasting [mlx/backend/common/CMakeLists.txt:3](), buffer caching [mlx/backend/common/buffer_cache.h](), slicing [mlx/backend/common/CMakeLists.txt:9](), and reduction planning [mlx/backend/common/CMakeLists.txt:8]().

For a full description of CPU implementations, SIMD abstractions, LAPACK-based linear algebra, and shared utilities, see [CPU Backend and Common Utilities](#4.4).

Sources: [mlx/backend/common/CMakeLists.txt:1-10]()

---

# Page: Device and Stream Abstraction

# Device and Stream Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/gpu/eval.h](mlx/backend/gpu/eval.h)
- [mlx/backend/metal/eval.cpp](mlx/backend/metal/eval.cpp)
- [mlx/backend/metal/event.cpp](mlx/backend/metal/event.cpp)
- [mlx/backend/metal/event.h](mlx/backend/metal/event.h)
- [mlx/backend/metal/fence.cpp](mlx/backend/metal/fence.cpp)
- [mlx/backend/no_gpu/eval.cpp](mlx/backend/no_gpu/eval.cpp)
- [mlx/backend/no_gpu/event.cpp](mlx/backend/no_gpu/event.cpp)
- [mlx/backend/no_gpu/fence.cpp](mlx/backend/no_gpu/fence.cpp)
- [mlx/device.cpp](mlx/device.cpp)
- [mlx/device.h](mlx/device.h)
- [mlx/event.h](mlx/event.h)
- [mlx/fence.h](mlx/fence.h)
- [mlx/scheduler.cpp](mlx/scheduler.cpp)
- [mlx/scheduler.h](mlx/scheduler.h)
- [mlx/stream.h](mlx/stream.h)
- [python/tests/test_eval.py](python/tests/test_eval.py)
- [tests/device_tests.cpp](tests/device_tests.cpp)
- [tests/scheduler_tests.cpp](tests/scheduler_tests.cpp)

</details>



## Purpose and Scope

This page documents the common device and stream abstraction layer that all MLX backends (`Metal`, `CUDA`, `CPU`) implement. These abstractions provide a unified interface for managing hardware resources (`Device` [mlx/device.h:14-33]()), queueing operations (`Stream` [mlx/stream.h:13-23]()), synchronizing execution via events and fences (`Event` [mlx/event.h:13-88](), `Fence` [mlx/backend/metal/fence.cpp:43-45]()), and handling cross-backend interfaces. 

The abstraction layer ensures that high-level array operations can be dispatched to hardware-specific implementations without requiring the core engine to manage backend-specific command queues or memory barriers directly.

Sources: [mlx/device.h:14-33](), [mlx/stream.h:13-23](), [mlx/event.h:13-88](), [mlx/backend/metal/fence.cpp:43-45]()

---

## Overview of Abstraction Layers

The device and stream abstraction provides a hardware-agnostic interface that primitives use to execute operations. Each backend implements these abstractions using platform-specific mechanisms while maintaining consistent semantics. The core interface consists of three primary concepts: `Device` for hardware management, `Stream` for execution queue identification, and task scheduling/command encoding.

Title: Backend Abstraction Hierarchy

```mermaid
graph TB
    subgraph "PrimitiveDispatch"
        EVAL_GPU["gpu::eval(array& arr)"]
        SYNCHRONIZE["mlx::core::synchronize(Stream s)"]
    end
    
    subgraph "CoreAbstractions"
        DEVICE_STRUCT["mlx::core::Device"]
        STREAM_STRUCT["mlx::core::Stream"]
        EVENT_CLASS["mlx::core::Event"]
    end
    
    subgraph "BackendMetal"
        M_DEVICE["metal::device(Device d)"]
        M_ENCODER["metal::get_command_encoder(Stream s)"]
        M_EVENT_IMPL["metal::EventImpl"]
    end
    
    subgraph "BackendCPU"
        C_SCHED["scheduler::Scheduler"]
        C_THREAD["scheduler::StreamThread"]
    end
    
    EVAL_GPU --> M_ENCODER
    SYNCHRONIZE --> M_DEVICE
    DEVICE_STRUCT -.-> M_DEVICE
    STREAM_STRUCT -.-> M_ENCODER
    EVENT_CLASS -.-> M_EVENT_IMPL
    M_ENCODER --> C_THREAD
    C_SCHED --> C_THREAD
```

Sources: [mlx/stream.h:13-23](), [mlx/backend/metal/eval.cpp:15-81](), [mlx/scheduler.cpp:14-24]()

---

## Device Abstraction

The `Device` class represents a single hardware execution unit (`cpu` or `gpu`) [mlx/device.h:14-33]().

### Device Structure
The `Device` struct contains a `DeviceType` (`cpu` or `gpu`) and an integer `index` for multi-device configurations [mlx/device.h:14-33]().

```cpp
struct MLX_API Device {
  enum class DeviceType {
    cpu,
    gpu,
  };
  DeviceType type;
  int index;
};
```

Sources: [mlx/device.h:14-33]()

### Device Management and Selection
MLX provides global functions to manage the active device context across threads.

| Function | Description | Source |
|----------|-------------|--------|
| `default_device()` | Returns the current thread's default device. | [mlx/device.h:39-39]() |
| `set_default_device(const Device& d)` | Sets the default device for the current thread. | [mlx/device.h:41-41]() |
| `is_available(const Device& d)` | Checks whether the specified device is available. | [mlx/device.h:43-43]() |
| `device_info(const Device& d)` | Returns a map of device properties and capabilities. | [mlx/device.h:60-62]() |

Sources: [mlx/device.h:39-62]()

---

## Stream Abstraction

Streams represent independent execution queues that can run concurrently. The `Stream` type is a lightweight identifier containing a device reference and an integer index [mlx/stream.h:13-23]().

### Stream Structure
[mlx/stream.h:13-23]() - `Stream` fields:
- `int index`: Unique identifier for the stream within its device context.
- `Device device`: The device (`cpu` or `gpu`) associated with this stream.

### Stream Lifecycle
MLX supports multiple stream variants to accommodate different concurrency and threading requirements:

| Stream Type | Function | Description |
|-------------|----------|-------------|
| **Default** | `default_stream(Device d)` | Returns the default stream for a device on the current thread [mlx/stream.h:30-30](). |
| **New Stream** | `new_stream(Device d)` | Creates a new unique stream [mlx/stream.h:36-36](). Initializes backend command encoders [mlx/backend/metal/eval.cpp:15-20](). |
| **Thread Unsafe** | `new_thread_unsafe_stream(Device d)` | Creates a new stream usable across threads without internal locking [mlx/stream.h:39-39](). |
| **Thread Local** | `new_thread_local_stream(Device d)` | Creates a thread-local stream identifier mapping uniquely per thread [mlx/stream.h:42-45](). |

Title: Stream and Backend Mapping

```mermaid
graph LR
    subgraph "APIEntry"
        NEW_STREAM["mlx::core::new_stream(Device d)"]
    end
    
    subgraph "BackendDispatch"
        GPU_NEW["mlx::core::gpu::new_stream(Stream s)"]
        SCHED_THREAD["mlx::core::scheduler::Scheduler::get_thread(Stream s)"]
    end
    
    subgraph "MetalAndCPU"
        MTL_ENCODERS["metal::get_command_encoders()"]
        STREAM_THREAD["scheduler::StreamThread"]
    end
    
    NEW_STREAM --> GPU_NEW
    NEW_STREAM --> SCHED_THREAD
    GPU_NEW --> MTL_ENCODERS
    SCHED_THREAD --> STREAM_THREAD
```

Sources: [mlx/stream.h:30-48](), [mlx/backend/metal/eval.cpp:15-20](), [mlx/scheduler.cpp:148-162]()

---

## Scheduler and Execution

The `Scheduler` (`mlx::core::scheduler::Scheduler`) manages asynchronous task dispatching for CPU streams and coordinates multi-stream execution [mlx/scheduler.h:20-76]().

### Stream Threads
For CPU execution and general asynchronous coordination, the scheduler maintains a map of `StreamThread` instances (`threads_`) keyed by stream index [mlx/scheduler.h:71-72](). Each `StreamThread` manages its own `std::thread` and task queue (`q`) [mlx/scheduler.cpp:42-48]().

```cpp
struct StreamThread {
  std::mutex mtx;
  std::queue<std::function<void()>> q;
  std::condition_variable cond;
  bool stop;
  std::thread thread;
  Error error;
  // ...
};
```

Sources: [mlx/scheduler.cpp:42-92]()

### Task Dispatching and Error Handling
When tasks are enqueued via `scheduler::enqueue(Stream s, std::function<void()> task)`, the scheduler routes the task to the appropriate `StreamThread` [mlx/scheduler.cpp:101-114](). Exceptions thrown during task execution are caught and stored in the stream's `Error` object to preserve the earliest error state [mlx/scheduler.cpp:104-113]().

Sources: [mlx/scheduler.h:31-34](), [mlx/scheduler.cpp:101-114]()

---

## Synchronization Mechanisms

MLX provides stream synchronization, event-based synchronization, and hardware fences to sequence operations across streams and devices.

### Stream Synchronization
The `synchronize(Stream s)` function waits for all previously submitted work on stream `s` to complete [mlx/stream.h:54-54]().
- **CPU**: Uses a `std::promise` and `std::future` enqueued into the stream thread to block until execution reaches that point [mlx/scheduler.cpp:14-20]().
- **GPU (Metal)**: Delegates to `gpu::synchronize(s)` which calls synchronization routines on the underlying Metal command encoders [mlx/scheduler.cpp:21-23](), [mlx/backend/metal/eval.cpp:79-81]().

Sources: [mlx/scheduler.cpp:14-24](), [mlx/backend/metal/eval.cpp:79-81]()

### Event-Based Synchronization
The `Event` class wraps platform-specific synchronization primitives (such as Metal `MTL::SharedEvent`) [mlx/backend/metal/event.h:8-29]().
- `signal(Stream s)`: Enqueues an event signal operation onto stream `s` [mlx/event.h:24-25](), [mlx/backend/metal/event.cpp:63-72]().
- `wait(Stream s)`: Enqueues a wait condition on stream `s`, blocking execution until the event reaches its target value [mlx/event.h:21-22](), [mlx/backend/metal/event.cpp:52-61]().

Sources: [mlx/event.h:13-88](), [mlx/backend/metal/event.cpp:14-82](), [mlx/backend/metal/event.h:8-29]()

### Fences
The `Fence` class coordinates inter-stream or cross-device dependencies using either fast GPU-side atomic buffers or shared events [mlx/backend/metal/fence.cpp:9-41](). `Fence::wait` and `Fence::update` manage barrier insertion and kernel synchronization on Metal [mlx/backend/metal/fence.cpp:47-133]().

Sources: [mlx/backend/metal/fence.cpp:9-133]()

---

## Backend Interfaces

### Metal Command Encoding and Execution
In the Metal backend, evaluation (`gpu::eval`) retrieves the command encoder associated with an array's stream, invokes `eval_gpu` on the primitive, and manages command buffer commit policies [mlx/backend/metal/eval.cpp:29-69]().

```cpp
void eval(array& arr) {
  auto pool = metal::new_scoped_memory_pool();
  auto s = arr.primitive().stream();
  auto& encoder = metal::get_command_encoder(s);
  auto* command_buffer = encoder.get_command_buffer();
  
  arr.primitive().eval_gpu(arr.inputs(), outputs);
  
  if (encoder.needs_commit()) {
    encoder.end_encoding();
    encoder.commit([...]);
  }
}
```

Sources: [mlx/backend/metal/eval.cpp:29-69]()

### Stub / No-GPU Fallbacks
When MLX is compiled without GPU support (`no_gpu`), backend stubs throw appropriate runtime exceptions (e.g., `[gpu::eval] GPU backend is not available`) [mlx/backend/no_gpu/eval.cpp:8-36]().

Sources: [mlx/backend/no_gpu/eval.cpp:8-36]()

---

Sources: [mlx/scheduler.cpp:1-175](), [mlx/scheduler.h:1-117](), [mlx/stream.h:1-62](), [mlx/backend/metal/eval.cpp:1-90](), [mlx/device.h:1-64](), [mlx/backend/metal/fence.cpp:1-135](), [mlx/event.h:1-90](), [mlx/backend/metal/event.cpp:1-83]()

---

# Page: Metal Backend

# Metal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/metal.rst](docs/src/python/metal.rst)
- [mlx/allocator.h](mlx/allocator.h)
- [mlx/backend/metal/allocator.cpp](mlx/backend/metal/allocator.cpp)
- [mlx/backend/metal/allocator.h](mlx/backend/metal/allocator.h)
- [mlx/backend/metal/device.cpp](mlx/backend/metal/device.cpp)
- [mlx/backend/metal/device.h](mlx/backend/metal/device.h)
- [mlx/backend/metal/metal.cpp](mlx/backend/metal/metal.cpp)
- [mlx/backend/metal/metal.h](mlx/backend/metal/metal.h)
- [mlx/backend/metal/resident.cpp](mlx/backend/metal/resident.cpp)
- [mlx/backend/metal/resident.h](mlx/backend/metal/resident.h)
- [python/src/metal.cpp](python/src/metal.cpp)
- [tests/residency_tests.cpp](tests/residency_tests.cpp)

</details>



The Metal backend provides GPU acceleration for MLX on Apple Silicon devices using Apple's Metal framework. It implements the `eval_gpu` method for primitives, manages GPU command execution, and handles kernel compilation, memory allocation, and scheduling.

This page provides a high-level overview of the Metal backend architecture. For detailed information on specific subsystems, see the child pages:
- [Device Management and Command Encoding](#4.2.1) — Detail Metal device singleton, `CommandEncoder` lifecycle, command buffer management, residency sets, allocator, and buffer commit policies
- [Kernel Management and JIT Compilation](#4.2.2) — Explain Metal kernel compilation (pre-compiled `mlx.metallib` vs JIT mode), library loading strategies, kernel caching, and `get_kernel` interfaces
- [Metal Compute Kernels](#4.2.3) — Survey the Metal kernel library: elementwise operations, reductions, scan, sort, softmax, indexing, and the Steel template library including NAX tile acceleration

For other backends, see [CUDA Backend](#4.3) and [CPU Backend and Common Utilities](#4.4). For the device abstraction layer, see [Device and Stream Abstraction](#4.1).

Sources: [mlx/backend/metal/device.cpp:1-17](), [mlx/backend/metal/device.h:1-17]()

## Core Components and Architecture

The Metal backend revolves around several core C++ classes defined in the `mlx::core::metal` namespace. These components work together to manage hardware resources, track dependencies, compile shaders, and dispatch compute pipelines to Apple Silicon GPUs.

Diagram: Metal Backend Architectural Overview
```mermaid
graph TB
    subgraph "Code Entity Space"
        DeviceClass["mlx::core::metal::Device<br/>device.h"]
        AllocatorClass["mlx::core::metal::MetalAllocator<br/>allocator.h"]
        EncoderClass["mlx::core::metal::CommandEncoder<br/>device.h"]
        ResidencyClass["mlx::core::metal::ResidencySets<br/>resident.h"]
    end
    
    subgraph "Hardware & Framework Interface"
        MTLDevice["MTL::Device*"]
        MTLHeap["MTL::Heap*"]
        MTLQueue["MTL::CommandQueue*"]
        MTLBuffer["MTL::Buffer*"]
        ResidencySet["MTL::ResidencySet*"]
    end

    DeviceClass --> MTLDevice
    DeviceClass --> ResidencyClass
    AllocatorClass --> MTLHeap
    AllocatorClass --> MTLBuffer
    AllocatorClass --> ResidencyClass
    EncoderClass --> MTLQueue
    ResidencyClass --> ResidencySet
```

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| Device Singleton | `mlx::core::metal::Device` [mlx/backend/metal/device.h:147]() | Manages `MTL::Device`, command queues, kernel/library caches, and residency sets. |
| Command Encoder | `mlx::core::metal::CommandEncoder` [mlx/backend/metal/device.h:24]() | Wraps `MTL::ComputeCommandEncoder` to manage command buffer lifecycle, memory hazards, and barrier insertion. |
| Allocator | `mlx::core::metal::MetalAllocator` [mlx/backend/metal/allocator.h:17]() | Caching allocator for `MTL::Buffer` objects, supporting unified memory and heap pooling. |
| Residency Sets | `mlx::core::metal::ResidencySets` [mlx/backend/metal/resident.h:27]() | Manages memory residency for buffers and heaps on Metal 3-compatible hardware. |

Sources: [mlx/backend/metal/device.h:24-146](), [mlx/backend/metal/device.h:147-215](), [mlx/backend/metal/allocator.h:17-76](), [mlx/backend/metal/resident.h:27-122]()

---

## 4.2.1 Device Management and Command Encoding

The Metal device singleton coordinates GPU interactions, initialization routines, memory limits, and command encoding. Command encoding translates high-level MLX operations into Metal compute dispatches while automatically inserting memory barriers and tracking input/output resource hazards.

For detailed information on device initialization, singleton access patterns, the `CommandEncoder` lifecycle, dependency tracking via fences, residency set budgeting, and buffer commit policies, see [Device Management and Command Encoding](#4.2.1).

Sources: [mlx/backend/metal/device.cpp:82-102](), [mlx/backend/metal/device.h:24-145](), [mlx/backend/metal/resident.h:27-50]()

---

## 4.2.2 Kernel Management and JIT Compilation

Kernel management in MLX handles loading pre-compiled Metal shading language libraries (`mlx.metallib`) as well as runtime JIT compilation of custom or specialized kernels. Libraries and pipeline states are cached to eliminate redundant compilation overhead during execution.

For detailed documentation on library search paths, JIT fallback mechanisms, function constants (`MTLFCList`), kernel caching strategies, and `get_kernel` interfaces, see [Kernel Management and JIT Compilation](#4.2.2).

Sources: [mlx/backend/metal/device.cpp:104-202](), [mlx/backend/metal/device.h:168-200]()

---

## 4.2.3 Metal Compute Kernels

The Metal compute kernel library implements primitive operations optimized for Apple Silicon GPU architectures. It includes elementwise unary, binary, and ternary operators, copy routines, reductions, scan, sort, softmax, indexing utilities, and the high-performance Steel template library for GEMM, convolution, and attention operations (including NAX tile acceleration).

For a comprehensive survey of the available compute kernels, specialized templates, and dispatch mechanisms, see [Metal Compute Kernels](#4.2.3).

Sources: [mlx/backend/metal/device.h:185-196]()

---

# Page: Device Management and Command Encoding

# Device Management and Command Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/memory_management.rst](docs/src/python/memory_management.rst)
- [docs/src/python/metal.rst](docs/src/python/metal.rst)
- [mlx/allocator.h](mlx/allocator.h)
- [mlx/backend/metal/allocator.cpp](mlx/backend/metal/allocator.cpp)
- [mlx/backend/metal/allocator.h](mlx/backend/metal/allocator.h)
- [mlx/backend/metal/device.cpp](mlx/backend/metal/device.cpp)
- [mlx/backend/metal/device.h](mlx/backend/metal/device.h)
- [mlx/backend/metal/metal.cpp](mlx/backend/metal/metal.cpp)
- [mlx/backend/metal/metal.h](mlx/backend/metal/metal.h)
- [mlx/backend/metal/resident.cpp](mlx/backend/metal/resident.cpp)
- [mlx/backend/metal/resident.h](mlx/backend/metal/resident.h)
- [mlx/backend/no_gpu/allocator.cpp](mlx/backend/no_gpu/allocator.cpp)
- [mlx/memory.cpp](mlx/memory.cpp)
- [python/src/metal.cpp](python/src/metal.cpp)
- [tests/allocator_tests.cpp](tests/allocator_tests.cpp)
- [tests/residency_tests.cpp](tests/residency_tests.cpp)

</details>



## Purpose and Scope

This document details the Metal backend's device management and command encoding systems. These components manage the Metal GPU device singleton, organize work into streams with command queues, encode GPU operations into command buffers, and ensure correct execution ordering through dependency tracking and fence-based synchronization.

For information about kernel compilation and caching, see [Kernel Management and JIT Compilation](4.2.2). For the abstract device and stream interfaces that all backends implement, see [Device and Stream Abstraction](4.1).

---

## Device Singleton Architecture

The Metal backend uses a singleton `Device` class that manages all Metal resources for the application. The device is initialized once and accessed through the `metal::device(mlx::core::Device)` function.

```mermaid
graph TB
    subgraph SingletonAccess["Singleton Access"]
        DeviceFunc["device(mlx::core::Device)"]
        StaticDevice["static Device metal_device"]
    end
    
    subgraph DeviceState["Device Class State"]
        MTLDevice["MTL::Device* device_"]
        ResidencySet["ResidencySets residency_sets_"]
        StreamMap["stream_map_<br/>unordered_map<int32_t, DeviceStream>"]
        LibraryMap["library_map_<br/>unordered_map<string, MTL::Library*>"]
        KernelCache["library_kernels_<br/>MTL::Library* to kernel cache"]
        ArchInfo["arch_, arch_gen_<br/>max_ops_per_buffer_<br/>max_mb_per_buffer_"]
    end
    
    subgraph PerStream["Per-Stream State"]
        Stream1["DeviceStream index=0"]
        Stream2["DeviceStream index=1"]
        StreamN["DeviceStream index=N"]
    end
    
    DeviceFunc --> StaticDevice
    StaticDevice --> MTLDevice
    StaticDevice --> ResidencySet
    StaticDevice --> StreamMap
    StaticDevice --> LibraryMap
    StaticDevice --> KernelCache
    StaticDevice --> ArchInfo
    
    StreamMap --> Stream1
    StreamMap --> Stream2
    StreamMap --> StreamN
```

**Device Singleton and Resource Management**

Sources: [mlx/backend/metal/device.h:147-215](), [mlx/backend/metal/device.cpp:31-102]()

### Initialization and Architecture Detection

The `Device` constructor performs several initialization tasks:

1.  **Device Loading**: Attempts to load the first Metal device or system default device using `load_device()` [mlx/backend/metal/device.cpp:82-102]().
2.  **Architecture Detection**: Extracts generation and variant information from the device architecture [mlx/backend/metal/device.h:158-163]().
3.  **Residency Management**: Initializes a `ResidencySets` container to optimize memory management for Metal 3 compatible GPUs [mlx/backend/metal/resident.cpp:15-46]().

Sources: [mlx/backend/metal/device.cpp:82-102](), [mlx/backend/metal/resident.cpp:15-46]()

---

## Stream and Queue Management

The Metal backend organizes work into multiple streams, each backed by an `MTL::CommandQueue`.

### DeviceStream Structure

Each stream contains the state required for command encoding, synchronization, and buffer tracking [mlx/backend/metal/device.h:24-145]():

*   **`MTL::CommandQueue* queue`**: The underlying Metal command queue.
*   **`MTL::CommandBuffer* buffer`**: Current active command buffer.
*   **`std::unique_ptr<CommandEncoder> encoder`**: Current encoder wrapping the buffer.
*   **`std::shared_ptr<MTL::Fence>`**: Fence for the current encoder to signal completion.
*   **`std::unordered_map<const void*, std::shared_ptr<MTL::Fence>> prev_ce_outputs_`**: Maps buffer pointers to fences signaling when buffers are written.
*   **`std::vector<array> temporaries_`**: Temporary arrays tied to current encoder lifetime.

Sources: [mlx/backend/metal/device.h:24-145]()

---

## Command Encoder

The `CommandEncoder` class wraps `MTL::ComputeCommandEncoder` and provides automatic barrier insertion, temporary resource management, and hazard tracking.

```mermaid
graph TB
    subgraph EncoderCreation["CommandEncoder Creation"]
        GetEncoder["Device::get_command_encoder(index)"]
        CreateEncoder["new CommandEncoder(...)"]
        MTLEnc["buffer->computeCommandEncoder()"]
    end
    
    subgraph EncoderState["CommandEncoder State"]
        InputSet["all_inputs_<br/>unordered_set<const void*>"]
        OutputSet["all_outputs_<br/>unordered_set<const void*>"]
        PrevInputs["prev_inputs_<br/>unordered_set<MTL::Resource*>"]
        PrevOutputs["prev_outputs_<br/>unordered_set<MTL::Resource*>"]
        NeedsBarrier["bool needs_barrier_"]
    end
    
    subgraph EncodingOps["Encoding Operations"]
        SetInput["set_input_array(array, idx)"]
        SetOutput["set_output_array(array, idx)"]
        DispatchThreadgroups["dispatch_threadgroups()"]
        MaybeBarrier["maybeInsertBarrier()"]
    end
    
    GetEncoder --> CreateEncoder
    CreateEncoder --> MTLEnc
    
    SetInput --> InputSet
    SetOutput --> OutputSet
    DispatchThreadgroups --> MaybeBarrier
```

**CommandEncoder Architecture and State Tracking**

Sources: [mlx/backend/metal/device.h:24-145](), [mlx/backend/metal/device.cpp:236-316]()

### Input/Output Tracking and Barriers

The encoder maintains sets to track memory dependencies and handle hazards [mlx/backend/metal/device.h:130-141](). 

*   **`set_input_array` / `set_output_array`**: Records resource usage and populates input/output sets to check for Read-After-Write hazards [mlx/backend/metal/device.h:48-50]().
*   **`maybeInsertBarrier`**: Inserts memory barriers when resource transitions require explicit synchronization scopes [mlx/backend/metal/device.h:57]().

Sources: [mlx/backend/metal/device.h:24-145](), [mlx/backend/metal/device.cpp:236-316]()

---

## Memory Residency Management

The `ResidencySets` class manages collections of allocations (`MTL::Allocation`) that remain resident in GPU memory to reduce overhead on Metal 3 compatible hardware [mlx/backend/metal/resident.cpp:15-46]().

*   **`insert`**: Adds an allocation to the residency set, tracking wired capacity limits [mlx/backend/metal/resident.cpp:136-155]().
*   **`resize`**: Adjusts working set capacity, moving allocations between active residency sets and unwired tracking maps [mlx/backend/metal/resident.cpp:175-215]().

The `MetalAllocator` uses `ResidencySets` to automatically register newly allocated `MTL::Buffer` instances and release them upon deallocation [mlx/backend/metal/allocator.cpp:45-77]().

Sources: [mlx/backend/metal/resident.cpp:15-215](), [mlx/backend/metal/allocator.cpp:45-77]()

---

## Allocator and Buffer Commit Policies

The `MetalAllocator` manages device memory with buffer caching and heap integration [mlx/backend/metal/allocator.h:17-76]().

*   **Caching Allocator**: Utilizes `BufferCache<MTL::Buffer>` to recycle buffers and avoid frequent kernel-space allocation overhead [mlx/backend/metal/allocator.cpp:130-176]().
*   **Heaps**: Small allocations are placed into an `MTL::Heap` (`heap_`) to maximize memory utilization and stay within resource limits [mlx/backend/metal/allocator.cpp:148-150]().
*   **Memory Limits**: Enforces block limits, garbage collection thresholds (`gc_limit_`), and cache size caps [mlx/backend/metal/allocator.cpp:58-77]().

Sources: [mlx/backend/metal/allocator.h:17-76](), [mlx/backend/metal/allocator.cpp:45-225]()

---

# Page: Kernel Management and JIT Compilation

# Kernel Management and JIT Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/metal/CMakeLists.txt](mlx/backend/metal/CMakeLists.txt)
- [mlx/backend/metal/jit/includes.h](mlx/backend/metal/jit/includes.h)
- [mlx/backend/metal/jit_kernels.cpp](mlx/backend/metal/jit_kernels.cpp)
- [mlx/backend/metal/kernels.h](mlx/backend/metal/kernels.h)
- [mlx/backend/metal/kernels/CMakeLists.txt](mlx/backend/metal/kernels/CMakeLists.txt)
- [mlx/backend/metal/make_compiled_preamble.sh](mlx/backend/metal/make_compiled_preamble.sh)
- [mlx/backend/metal/nojit_kernels.cpp](mlx/backend/metal/nojit_kernels.cpp)

</details>



This document describes the Metal backend's kernel management system and its dual compilation strategy: pre-compiled `mlx.metallib` versus runtime JIT compilation. For information about device management and command encoding, see [4.2.1](). For custom user-defined kernel support, see [5.5]().

## Purpose and Scope

The Metal backend provides two distinct modes for compiling and managing GPU kernels:

1. **Pre-compiled mode** (default): Kernels are compiled during the build process into a single `mlx.metallib` binary library that ships with MLX [mlx/backend/metal/CMakeLists.txt:115-117](), [mlx/backend/metal/kernels/CMakeLists.txt:194-200]().
2. **JIT mode**: Kernels are compiled at runtime from embedded source strings, enabling dynamic template instantiation and flexibility [mlx/backend/metal/CMakeLists.txt:38-39](), [mlx/backend/metal/jit_kernels.cpp:45-86]().

This system balances compilation time, binary size, and runtime flexibility through the `MLX_METAL_JIT` CMake flag [mlx/backend/metal/CMakeLists.txt:38-38](). The kernel management layer abstracts these modes behind a unified interface (`kernels.h`), allowing the same primitive implementations to work in either mode [mlx/backend/metal/kernels.h:1-270]().

Sources:
- [mlx/backend/metal/CMakeLists.txt:38-117]()
- [mlx/backend/metal/kernels/CMakeLists.txt:194-200]()
- [mlx/backend/metal/kernels.h:1-270]()

---

## Compilation Modes Overview

The Metal backend supports two mutually exclusive compilation strategies controlled by the `MLX_METAL_JIT` CMake option [mlx/backend/metal/CMakeLists.txt:38-38]().

### Compilation Mode Architecture

```mermaid
graph TB
    title "Compilation Mode Architecture"
    CMakeConfig["CMake Configuration<br/>MLX_METAL_JIT flag"]
    
    subgraph PrecompiledMode ["Pre-compiled Mode (Default)"]
        MetalSrc["Metal Kernel Sources<br/>*.metal files"]
        MetalCompile["xcrun metal compiler<br/>Compile to .air"]
        AirFiles["Intermediate .air files"]
        Metallib["xcrun metallib<br/>Link to mlx.metallib"]
        FinalLib["mlx.metallib<br/>Binary kernel library"]
        NoJitImpl["nojit_kernels.cpp<br/>Simple kernel lookup"]
    end
    
    subgraph JITMode ["JIT Mode (MLX_METAL_JIT=ON)"]
        Headers["Metal Header Files<br/>*.h files"]
        Preprocess["make_compiled_preamble.sh<br/>C preprocessor"]
        Embed["Embedded Source Strings<br/>jit/*.cpp files"]
        JitSrc["jit_kernels.cpp<br/>Runtime compilation"]
        Runtime["Runtime Metal Compiler<br/>newLibraryWithSource"]
    end
    
    CMakeConfig -->|"OFF"| MetalSrc
    CMakeConfig -->|"ON"| Headers
    
    MetalSrc --> MetalCompile
    MetalCompile --> AirFiles
    AirFiles --> Metallib
    Metallib --> FinalLib
    FinalLib --> NoJitImpl
    
    Headers --> Preprocess
    Preprocess --> Embed
    Embed --> JitSrc
    JitSrc --> Runtime
    
    style CMakeConfig stroke-dasharray: 5 5
```

### Mode Comparison

| Aspect | Pre-compiled Mode (`MLX_METAL_JIT=OFF`) | JIT Mode (`MLX_METAL_JIT=ON`) |
| :--- | :--- | :--- |
| **Build Time** | Slower (compiles all kernels via `build_kernel`) [mlx/backend/metal/kernels/CMakeLists.txt:41-48]() | Faster (only preprocesses headers via `make_jit_source`) [mlx/backend/metal/CMakeLists.txt:1-22]() |
| **Binary Size** | Larger (`mlx.metallib` binary library) [mlx/backend/metal/kernels/CMakeLists.txt:194-200]() | Smaller (embedded source strings) [mlx/backend/metal/CMakeLists.txt:1-22]() |
| **Startup** | Fast (pre-compiled pipelines ready to load) | Slower (first-use JIT latency via `jit_kernels.cpp`) [mlx/backend/metal/jit_kernels.cpp:45-86]() |
| **Flexibility** | Fixed at build time | Dynamic template instantiation for custom types [mlx/backend/metal/jit_kernels.cpp:45-86]() |

Sources:
- [mlx/backend/metal/CMakeLists.txt:38-117]()
- [mlx/backend/metal/kernels/CMakeLists.txt:41-48]()
- [mlx/backend/metal/kernels/CMakeLists.txt:194-200]()
- [mlx/backend/metal/jit_kernels.cpp:45-86]()

---

## Build System Configuration

### Pre-compiled Kernel Build Process

The pre-compiled mode uses CMake to orchestrate kernel compilation through Apple's Metal toolchain via the `build_kernel_base` and `build_kernel` functions [mlx/backend/metal/kernels/CMakeLists.txt:12-48]().

```mermaid
graph LR
    title "Pre-compiled Kernel Build Pipeline"
    subgraph build_kernel ["build_kernel Function"]
        FuncInput["Kernel source file<br/>e.g. gemv.metal"]
        XcrunMetal["xcrun -sdk macosx metal<br/>Metal compiler flags"]
        AirOutput[".air intermediate<br/>Apple IR format"]
    end
    
    subgraph KernelTargets ["Kernel Targets"]
        Basic["Basic Kernels<br/>arg_reduce, conv, rms_norm"]
        Optional["Optional Kernels<br/>binary, copy, reduce"]
        Steel["Steel GEMM/Conv<br/>steel_gemm_fused"]
    end
    
    MetallibCmd["xcrun metallib<br/>Link all .air files"]
    FinalLib["mlx.metallib<br/>Installed binary library"]
    
    FuncInput --> XcrunMetal
    XcrunMetal --> AirOutput
    Basic --> MetallibCmd
    Optional --> MetallibCmd
    Steel --> MetallibCmd
    AirOutput --> MetallibCmd
    MetallibCmd --> FinalLib
```

The `build_kernel_base` function applies compile flags such as `-x metal`, `-Wall`, `-Wextra`, and `-fno-fast-math`, and conditionally adds `-gline-tables-only` or `-fmetal-enable-logging` if debug flags are enabled [mlx/backend/metal/kernels/CMakeLists.txt:12-27]().

### JIT Source Preparation

In JIT mode, the `make_jit_source` function executes `make_compiled_preamble.sh` to preprocess Metal headers and embed them as C++ string functions within `mlx::core::metal` [mlx/backend/metal/CMakeLists.txt:1-22](), [mlx/backend/metal/make_compiled_preamble.sh:131-141]().

```mermaid
graph TB
    title "JIT Source Preparation Pipeline"
    Header["Metal Header File<br/>kernels/indexing/indexing.h"]
    Script["make_compiled_preamble.sh<br/>Bash script"]
    CppCompiler["C Preprocessor<br/>metal -E -P -CC"]
    Output["jit/indexing/gather.cpp<br/>Generated C++ source"]
    
    Header --> Script
    Script --> CppCompiler
    CppCompiler --> Output
```

Sources:
- [mlx/backend/metal/kernels/CMakeLists.txt:12-48]()
- [mlx/backend/metal/CMakeLists.txt:161]()
- [mlx/backend/metal/CMakeLists.txt:1-22]()
- [mlx/backend/metal/make_compiled_preamble.sh:1-141]()

---

## Kernel Library Management and Retrieval

The `metal::Device` class manages Metal libraries and compute pipeline states. Depending on whether `MLX_METAL_JIT` is enabled, kernel resolution delegates to either `jit_kernels.cpp` or `nojit_kernels.cpp` [mlx/backend/metal/jit_kernels.cpp:45-86](), [mlx/backend/metal/nojit_kernels.cpp:9-24]().

### Kernel Retrieval Architecture

```mermaid
graph LR
    title "Kernel Retrieval Architecture"
    subgraph CodeEntitySpace ["Code Entity Space"]
        DeviceClass["metal::Device"]
        JitImpl["jit_kernels.cpp"]
        NoJitImpl["nojit_kernels.cpp"]
        GetUnary["get_unary_kernel()"]
        GetLib["Device::get_library()"]
        GetKernel["Device::get_kernel()"]
    end

    GetUnary -->|"JIT Mode"| JitImpl
    GetUnary -->|"No JIT Mode"| NoJitImpl
    
    JitImpl -->|"Calls"| GetLib
    NoJitImpl -->|"Calls"| GetKernel
    GetLib -->|"Compiles/Caches"| DeviceClass
    GetKernel -->|"Retrieves from metallib"| DeviceClass
```

Sources:
- [mlx/backend/metal/jit_kernels.cpp:45-86]()
- [mlx/backend/metal/nojit_kernels.cpp:9-24]()
- [mlx/backend/metal/kernels.h:12-29]()

---

## JIT Kernel Compilation Pipeline

When JIT mode is active, individual getter functions dynamically assemble source code before compilation via `Device::get_library()` and `Device::get_kernel()` [mlx/backend/metal/jit_kernels.cpp:45-86]().

1. **Utility Preamble**: Common helper functions and type definitions are fetched via `metal::utils()` [mlx/backend/metal/jit_kernels.cpp:49-50](), [mlx/backend/metal/jit/includes.h:5-7]().
2. **Operation Definitions**: Specific header contents like `metal::unary_ops()` or `metal::binary_ops()` are concatenated [mlx/backend/metal/jit_kernels.cpp:69-70]().
3. **Template Instantiation**: The function `get_template_definition` generates explicit kernel instantiations parameterized by input/output types and specific scalar or vector operations [mlx/backend/metal/jit_kernels.cpp:52-54](), [mlx/backend/metal/jit_kernels.cpp:71-82]().

Sources:
- [mlx/backend/metal/jit_kernels.cpp:45-86]()
- [mlx/backend/metal/jit/includes.h:1-62]()

---

## Kernel Categories and Specialization

The Metal backend organizes kernels into specialized families defined in `kernels.h` and implemented across both pre-compiled and JIT compilation paths:

| Kernel Category | Getter Function Signature Example | Key Operations / Variants |
| :--- | :--- | :--- |
| **Unary** | `get_unary_kernel()` [mlx/backend/metal/kernels.h:17-22]() | Elementwise math (`v_`, `vn_`, `v2_`, `gn1_`, `gn4large_`) [mlx/backend/metal/jit_kernels.cpp:59-86]() |
| **Binary** | `get_binary_kernel()` [mlx/backend/metal/kernels.h:24-29]() | Elementwise binary ops (`ss_`, `vs_`, `sv_`, `vv_`, `g1_` etc.) [mlx/backend/metal/jit_kernels.cpp:138-153]() |
| **Ternary** | `get_ternaly_kernel()` [mlx/backend/metal/kernels.h:38-42]() | Where/select operations (`v2_`, `sv2_`, `vs2_`) [mlx/backend/metal/jit_kernels.cpp:171-193]() |
| **Reduction** | `get_reduce_kernel()` [mlx/backend/metal/kernels.h:105-115]() | Row/column/all reductions with atomic updates [mlx/backend/metal/kernels/CMakeLists.txt:131-138]() |
| **Steel GEMM** | `get_steel_gemm_fused_kernel()` [mlx/backend/metal/kernels.h:117-129]() | Tiled block matrix multiplication (`bm`, `bn`, `bk`, `wm`, `wn`) |
| **Convolution** | `get_steel_conv_kernel()` [mlx/backend/metal/kernels.h:198-208]() | 2D and 3D accelerated convolutions [mlx/backend/metal/kernels/CMakeLists.txt:149-151]() |

Sources:
- [mlx/backend/metal/kernels.h:12-270]()
- [mlx/backend/metal/jit_kernels.cpp:45-305]()
- [mlx/backend/metal/kernels/CMakeLists.txt:50-187]()

---

## Library Loading Strategies

When running in pre-compiled mode, the Metal backend locates `mlx.metallib` using a prioritized search sequence implemented in device initialization [mlx/backend/metal/device.cpp:164-218]().

1. **Override Path**: Checks if an explicit library path was set via `set_metallib_path`.
2. **Colocated Directory**: Searches adjacent to the current loaded library or binary executable.
3. **Resources Directory**: Looks inside application bundle `Resources`.
4. **SwiftPM Bundle**: Resolves within Apple Swift Package Manager asset directories.
5. **Compile-Time Default**: Falls back to the absolute `METAL_PATH` defined during CMake configuration [mlx/backend/metal/CMakeLists.txt:160-161]().

Sources:
- [mlx/backend/metal/CMakeLists.txt:160-161]()
- [mlx/backend/metal/device.cpp:164-218]()

---

# Page: Metal Compute Kernels

# Metal Compute Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/cpu/reduce.cpp](mlx/backend/cpu/reduce.cpp)
- [mlx/backend/metal/binary.cpp](mlx/backend/metal/binary.cpp)
- [mlx/backend/metal/compiled.cpp](mlx/backend/metal/compiled.cpp)
- [mlx/backend/metal/copy.cpp](mlx/backend/metal/copy.cpp)
- [mlx/backend/metal/kernels/arange.metal](mlx/backend/metal/kernels/arange.metal)
- [mlx/backend/metal/kernels/binary.h](mlx/backend/metal/kernels/binary.h)
- [mlx/backend/metal/kernels/binary.metal](mlx/backend/metal/kernels/binary.metal)
- [mlx/backend/metal/kernels/binary_two.h](mlx/backend/metal/kernels/binary_two.h)
- [mlx/backend/metal/kernels/binary_two.metal](mlx/backend/metal/kernels/binary_two.metal)
- [mlx/backend/metal/kernels/copy.h](mlx/backend/metal/kernels/copy.h)
- [mlx/backend/metal/kernels/copy.metal](mlx/backend/metal/kernels/copy.metal)
- [mlx/backend/metal/kernels/gemv.h](mlx/backend/metal/kernels/gemv.h)
- [mlx/backend/metal/kernels/gemv.metal](mlx/backend/metal/kernels/gemv.metal)
- [mlx/backend/metal/kernels/gemv_masked.h](mlx/backend/metal/kernels/gemv_masked.h)
- [mlx/backend/metal/kernels/reduce.metal](mlx/backend/metal/kernels/reduce.metal)
- [mlx/backend/metal/kernels/reduction/reduce_all.h](mlx/backend/metal/kernels/reduction/reduce_all.h)
- [mlx/backend/metal/kernels/reduction/reduce_col.h](mlx/backend/metal/kernels/reduction/reduce_col.h)
- [mlx/backend/metal/kernels/reduction/reduce_row.h](mlx/backend/metal/kernels/reduction/reduce_row.h)
- [mlx/backend/metal/kernels/scan.h](mlx/backend/metal/kernels/scan.h)
- [mlx/backend/metal/kernels/scan.metal](mlx/backend/metal/kernels/scan.metal)
- [mlx/backend/metal/kernels/sort.h](mlx/backend/metal/kernels/sort.h)
- [mlx/backend/metal/kernels/sort.metal](mlx/backend/metal/kernels/sort.metal)
- [mlx/backend/metal/kernels/steel/attn/nax.h](mlx/backend/metal/kernels/steel/attn/nax.h)
- [mlx/backend/metal/kernels/steel/gemm/gemm_nax.h](mlx/backend/metal/kernels/steel/gemm/gemm_nax.h)
- [mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_fused.metal](mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_fused.metal)
- [mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_fused_nax.h](mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_fused_nax.h)
- [mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_gather_nax.h](mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_gather_nax.h)
- [mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_masked.h](mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_masked.h)
- [mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_splitk_nax.h](mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_splitk_nax.h)
- [mlx/backend/metal/kernels/steel/gemm/mma.h](mlx/backend/metal/kernels/steel/gemm/mma.h)
- [mlx/backend/metal/kernels/steel/gemm/nax.h](mlx/backend/metal/kernels/steel/gemm/nax.h)
- [mlx/backend/metal/kernels/steel/gemm/transforms.h](mlx/backend/metal/kernels/steel/gemm/transforms.h)
- [mlx/backend/metal/kernels/steel/utils/integral_constant.h](mlx/backend/metal/kernels/steel/utils/integral_constant.h)
- [mlx/backend/metal/kernels/steel/utils/type_traits.h](mlx/backend/metal/kernels/steel/utils/type_traits.h)
- [mlx/backend/metal/kernels/ternary.h](mlx/backend/metal/kernels/ternary.h)
- [mlx/backend/metal/kernels/ternary.metal](mlx/backend/metal/kernels/ternary.metal)
- [mlx/backend/metal/kernels/unary.h](mlx/backend/metal/kernels/unary.h)
- [mlx/backend/metal/kernels/unary.metal](mlx/backend/metal/kernels/unary.metal)
- [mlx/backend/metal/kernels/utils.h](mlx/backend/metal/kernels/utils.h)
- [mlx/backend/metal/matmul.cpp](mlx/backend/metal/matmul.cpp)
- [mlx/backend/metal/normalization.cpp](mlx/backend/metal/normalization.cpp)
- [mlx/backend/metal/reduce.cpp](mlx/backend/metal/reduce.cpp)
- [mlx/backend/metal/scan.cpp](mlx/backend/metal/scan.cpp)
- [mlx/backend/metal/softmax.cpp](mlx/backend/metal/softmax.cpp)
- [mlx/backend/metal/sort.cpp](mlx/backend/metal/sort.cpp)
- [mlx/backend/metal/ternary.cpp](mlx/backend/metal/ternary.cpp)
- [mlx/backend/metal/unary.cpp](mlx/backend/metal/unary.cpp)
- [mlx/backend/metal/utils.cpp](mlx/backend/metal/utils.cpp)
- [mlx/backend/metal/utils.h](mlx/backend/metal/utils.h)
- [python/tests/test_bf16.py](python/tests/test_bf16.py)
- [python/tests/test_blas.py](python/tests/test_blas.py)
- [python/tests/test_reduce.py](python/tests/test_reduce.py)

</details>



The purpose and scope of this document is to survey the Metal kernel library implemented in `mlx/backend/metal/kernels/` and its C++ dispatch bindings under `mlx/backend/metal/`. This library provides highly optimized compute kernels for Apple Silicon GPUs, supporting elementwise operations, reductions, scans, sorting, indexing, normalization, and the high-performance Steel template library (including NAX tile acceleration for GEMM, convolution, and attention).

---

## 1. Elementwise, Binary, Ternary, and Copy Kernels

Elementwise operations in MLX handle array transformations across varying layouts using specialized Metal kernels. They are instantiated via template macros in Metal shading language files and dispatched from C++ backend translation units.

### Unary, Binary, and Ternary Operations
Unary operations (`mlx/backend/metal/kernels/unary.metal` [mlx/backend/metal/kernels/unary.metal:1-22]()) apply functions element-by-element (e.g., `Abs`, `Exp`, `Log`, `Sin`, `Square`) using either vector work-per-thread optimizations (`unary_v`, `unary_v2`) or general indexed kernels (`unary_g`). Binary operations (`mlx/backend/metal/kernels/binary.metal`()) handle pairwise array broadcasting and elementwise arithmetic (`Add`, `Sub`, `Mul`, `Div`). Ternary operations (`mlx/backend/metal/kernels/ternary.metal`()) handle conditional selections and multi-array operations like `where`.

```mermaid
graph TD
  A["UnaryOp / BinaryOp / TernaryOp"] --> B["mlx/backend/metal/unary.cpp"]
  A --> C["mlx/backend/metal/binary.cpp"]
  A --> D["mlx/backend/metal/ternary.cpp"]
  B --> E["mlx/backend/metal/kernels/unary.metal"]
  C --> F["mlx/backend/metal/kernels/binary.metal"]
  D --> G["mlx/backend/metal/kernels/ternary.metal"]
  E --> H["get_copy_kernel / get_kernel"]
  F --> H
  G --> H

  subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    G
  end

  Sources: mlx/backend/metal/kernels/unary.metal:1-22
```

### Copy Operations and In-Place Buffers
Data movement and layout remapping are handled by `copy_gpu` and `copy_gpu_inplace` in `mlx/backend/metal/copy.cpp` [mlx/backend/metal/copy.cpp:13-24](). Depending on stride characteristics, copy operations are categorized into `CopyType::Scalar`, `CopyType::Vector`, `CopyType::General`, and `CopyType::GeneralGeneral` [mlx/backend/metal/copy.cpp:70-82](). Specialized kernels (`s`, `v`, `g`, `gg`) optimize contiguous block transfers or arbitrary strided accesses.

```
Sources: mlx/backend/metal/copy.cpp:1-24, mlx/backend/metal/kernels/unary.metal:1-22
```

---

## 2. Reductions, Scan, and Sort

### Reductions
Reductions aggregate array dimensions (e.g., `sum`, `prod`, `max`, `min`) using specialized row and column reduction strategies implemented in `mlx/backend/metal/reduce.cpp` [mlx/backend/metal/reduce.cpp:1-87]() and `mlx/backend/metal/kernels/reduce.metal`(). `RowReduceArgs` and `ColReduceArgs` compute grid partitions and threadgroup topologies based on row sizes and reduction dimensions [mlx/backend/metal/reduce.cpp:19-184]().

### Scan Operations
Inclusive and exclusive scan operations (prefix sums/products/min/max/logaddexp) are managed by `scan_gpu_inplace` in `mlx/backend/metal/scan.cpp` [mlx/backend/metal/scan.cpp:15-114](). Depending on axis contiguity, kernels like `contig_scan_*` or `strided_scan_*` are loaded dynamically via `get_scan_kernel` [mlx/backend/metal/scan.cpp:46-60]().

### Sorting and Argsort
Sorting routines (`single_block_sort` and `multi_block_sort`) are implemented in `mlx/backend/metal/sort.cpp` [mlx/backend/metal/sort.cpp:15-206]() and `mlx/backend/metal/kernels/sort.metal`(). For axes fitting within a single threadgroup, `single_block_sort` uses shared memory block sorts. For larger axes, `multi_block_sort` divides the work across multiple threadgroups and performs parallel bitonic or merge sorts with partition buffers [mlx/backend/metal/sort.cpp:114-161]().

```mermaid
graph TD
  A["mx.sum / mx.min / mx.max"] --> B["mlx/backend/metal/reduce.cpp"]
  C["mx.cumsum / mx.cumprod"] --> D["mlx/backend/metal/scan.cpp"]
  E["mx.sort / mx.argsort"] --> F["mlx/backend/metal/sort.cpp"]
  B --> G["mlx/backend/metal/kernels/reduce.metal"]
  D --> H["mlx/backend/metal/kernels/scan.metal"]
  F --> I["mlx/backend/metal/kernels/sort.metal"]

  subgraph "Code Entity Space"
    B
    D
    F
    G
    H
    I
  end

  Sources: mlx/backend/metal/reduce.cpp:1-87, mlx/backend/metal/scan.cpp:15-60, mlx/backend/metal/sort.cpp:15-64
```

```
Sources: mlx/backend/metal/reduce.cpp:1-184, mlx/backend/metal/scan.cpp:15-114, mlx/backend/metal/sort.cpp:15-206
```

---

## 3. Normalization and Softmax

Normalization primitives such as LayerNorm, RMSNorm, and Softmax leverage simdgroup reduction instructions (`simd_sum`, `simd_max`) to minimize threadgroup memory roundtrips.

* **RMSNorm and VJP**: Implemented in `mlx/backend/metal/normalization.cpp` [mlx/backend/metal/normalization.cpp:17-93](), RMSNorm checks row contiguity and selects specialized kernels depending on whether the axis size exceeds `RMS_LOOPED_LIMIT` [mlx/backend/metal/normalization.cpp:52-62](). Gradient computations (`RMSNormVJP`) allocate temporary reduction accumulators (`gw_temp`) and compile specialized variants using function constants (`MTLFCList`) for optional weights [mlx/backend/metal/normalization.cpp:95-172]().
* **Softmax**: Softmax kernels in `mlx/backend/metal/softmax.cpp` compute maximum subtraction for numerical stability followed by exponential summation and normalization over the target axis.

```
Sources: mlx/backend/metal/normalization.cpp:17-197, mlx/backend/metal/softmax.cpp:1-100
```

---

## 4. Steel GEMM, Convolution, and Attention Template Library (NAX)

The Steel library (`mlx/backend/metal/kernels/steel/`) provides high-performance templated implementations for matrix multiplication (GEMM), convolutions, and attention mechanisms on Apple Silicon.

### Matrix Multiplication and Steel GEMM
Matrix multiplication (`matmul.cpp`) relies on fallback block-tiled parameters (`GEMM_TPARAM_MACRO`) configured by device classification (`'g'`, `'p'` for small devices, `'d'` for large devices) and data types (`float32`, `float16`, `bfloat16`, `complex64`) [mlx/backend/metal/matmul.cpp:90-146](). It validates row and batch contiguity using `ensure_row_contiguous` and `ensure_batch_contiguous` [mlx/backend/metal/matmul.cpp:46-82]().

### NAX Tile Acceleration
Modern Apple Silicon GPUs feature matrix co-processor instructions (Neural Accelerator / NAX tiles). Steel exposes NAX tile acceleration headers (`nax.h` under GEMM and attention directories):
* `mlx/backend/metal/kernels/steel/gemm/nax.h` [mlx/backend/metal/kernels/steel/gemm/nax.h:1-1](): Defines low-level MMA (Matrix Multiply-Accumulate) operations using Apple hardware matrix instructions.
* `mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_fused_nax.h` [mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_fused_nax.h:1-1](): Provides fused activation and scaling primitives backed by NAX tiles.
* `mlx/backend/metal/kernels/steel/attn/nax.h` [mlx/backend/metal/kernels/steel/attn/nax.h:1-1](): Accelerates scaled dot-product attention queries, keys, and values using tile-based register blocking.

```mermaid
graph TD
  A["mx.matmul / mx.addmm"] --> B["mlx/backend/metal/matmul.cpp"]
  B --> C["ensure_row_contiguous / ensure_batch_contiguous"]
  B --> D["Steel GEMM Pipeline"]
  D --> E["mlx/backend/metal/kernels/steel/gemm/nax.h"]
  D --> F["mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_fused_nax.h"]
  D --> G["mlx/backend/metal/kernels/steel/attn/nax.h"]

  subgraph "Code Entity Space"
    B
    C
    E
    F
    G
  end

  Sources: mlx/backend/metal/matmul.cpp:27-84, mlx/backend/metal/kernels/steel/gemm/nax.h:1-1
```

```
Sources: mlx/backend/metal/matmul.cpp:1-3102, mlx/backend/metal/kernels/steel/gemm/nax.h:1-1, mlx/backend/metal/kernels/steel/attn/nax.h:1-1
```

---

# Page: CUDA Backend

# CUDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/cuda/allocator.cpp](mlx/backend/cuda/allocator.cpp)
- [mlx/backend/cuda/allocator.h](mlx/backend/cuda/allocator.h)
- [mlx/backend/cuda/cuda_utils.h](mlx/backend/cuda/cuda_utils.h)
- [mlx/backend/cuda/device.cpp](mlx/backend/cuda/device.cpp)
- [mlx/backend/cuda/device.h](mlx/backend/cuda/device.h)
- [mlx/backend/cuda/eval.cpp](mlx/backend/cuda/eval.cpp)
- [mlx/backend/cuda/event.cu](mlx/backend/cuda/event.cu)
- [mlx/backend/cuda/event.h](mlx/backend/cuda/event.h)
- [mlx/backend/cuda/fence.cpp](mlx/backend/cuda/fence.cpp)
- [mlx/backend/cuda/worker.cpp](mlx/backend/cuda/worker.cpp)
- [mlx/backend/cuda/worker.h](mlx/backend/cuda/worker.h)

</details>



## Purpose and Scope

This page provides a high-level overview of the CUDA backend architecture for MLX, which enables high-performance execution on NVIDIA GPUs. The CUDA backend is designed around asynchronous stream execution, CUDA graph capture for kernel launch overhead reduction, advanced memory pooling, and deep integration with NVIDIA accelerated libraries (cuDNN, cuBLAS, and CUTLASS). 

As a parent page, this document outlines the overarching structure of the CUDA backend and delegates deep technical specifics to dedicated child pages:
- For CUDA device management, stream execution, and `CommandEncoder` graph capture and caching, see [Device and CUDA Graph System](#4.3.1).
- For memory management via `CudaAllocator`, unified memory support, and synchronization primitives (`CudaEvent`, `AtomicEvent`, and `Worker`), see [Memory Management and Synchronization](#4.3.2).
- For build system configuration, toolkit version handling, and dynamic library loading, see [Build Configuration and Dependencies](#4.3.3).
- For the survey of CUDA kernels, reduction algorithms, random utilities, and GEMM implementations (cuBLAS/CUTLASS), see [CUDA Kernels and GEMMs](#4.3.4).

Sources: [mlx/backend/cuda/device.h:1-218](), [mlx/backend/cuda/allocator.h:1-94]()

---

## Architecture Overview

The CUDA backend integrates tightly with MLX's core dispatcher (`mlx::core::gpu::eval`), routing primitive evaluation requests to CUDA-specific compute routines [mlx/backend/cuda/eval.cpp:43-58](). Execution flow is managed per-stream using `CommandEncoder` instances that record device operations, manage temporaries, and commit work to underlying `CudaStream` objects [mlx/backend/cuda/device.h:21-166](), [mlx/backend/cuda/eval.cpp:60-78]().

**CUDA Backend High-Level Architecture**

```mermaid
graph TB
    subgraph "Core Dispatch & Evaluation"
        Eval["gpu::eval<br/>mlx/backend/cuda/eval.cpp:43-79"]
        Encoder["CommandEncoder<br/>mlx/backend/cuda/device.h:21-166"]
        Stream["CudaStream<br/>mlx/backend/cuda/cuda_utils.h:84-88"]
    end
    
    subgraph "Resource & Memory Management"
        Allocator["CudaAllocator<br/>mlx/backend/cuda/allocator.h:50-88"]
        Buffer["CudaBuffer<br/>mlx/backend/cuda/allocator.h:21-25"]
    end
    
    subgraph "Synchronization & Async Tasks"
        Event["CudaEvent / AtomicEvent<br/>mlx/backend/cuda/event.h:28-76"]
        Worker["Worker<br/>mlx/backend/cuda/worker.h:17-57"]
    end
    
    Eval --> Encoder
    Encoder --> Stream
    Encoder --> Allocator
    Allocator --> Buffer
    Encoder --> Worker
    Worker --> Event
```

Sources: [mlx/backend/cuda/device.h:21-166](), [mlx/backend/cuda/allocator.h:21-88](), [mlx/backend/cuda/eval.cpp:43-79](), [mlx/backend/cuda/event.h:28-76](), [mlx/backend/cuda/worker.h:17-57]()

---

## Core Subsystems and Child Pages

### 1. Device and CUDA Graph System
The device abstraction layer wraps NVIDIA device properties, architecture compute capabilities (e.g., Ampere, Hopper, Blackwell), and context initialization [mlx/backend/cuda/device.cpp:40-55](). The `CommandEncoder` handles graph capture modes (`cudaStreamBeginCapture`), graph node dependency tracking, and execution caching via `CudaGraphExec` LRU caching [mlx/backend/cuda/device.cpp:71-158](). For details, see [Device and CUDA Graph System](#4.3.1).

Sources: [mlx/backend/cuda/device.h:21-211](), [mlx/backend/cuda/device.cpp:40-218]()

### 2. Memory Management and Synchronization
`CudaAllocator` provides page-aligned buffer caching, native CUDA memory pool integration (`cudaMallocAsync`), and managed unified memory fallback paths (`cudaMallocManaged`) for devices lacking full hardware coherency [mlx/backend/cuda/allocator.cpp:36-168](). Synchronization is handled via low-overhead `CudaEvent` instances or cross-device `AtomicEvent` primitives [mlx/backend/cuda/event.h:28-77](). Background completion handlers are managed asynchronously through the `Worker` class [mlx/backend/cuda/worker.h:17-57](). For details, see [Memory Management and Synchronization](#4.3.2).

Sources: [mlx/backend/cuda/allocator.h:50-88](), [mlx/backend/cuda/event.h:28-77](), [mlx/backend/cuda/worker.h:17-57]()

### 3. Build Configuration and Dependencies
The CUDA extension build system coordinates compilation flags against specific NVIDIA CUDA Toolkit versions, handling dynamic loading of external libraries such as cuDNN, cuBLAS, cuSOLVER, and NCCL. For details, see [Build Configuration and Dependencies](#4.3.3).

Sources: [mlx/backend/cuda/eval.cpp:17-27]()

### 4. CUDA Kernels and GEMMs
MLX's CUDA backend implements a broad suite of custom kernels covering elementwise transformations, slicing, reductions, sorting, scanning, and random number generation, alongside high-performance matrix multiplications via cuBLAS and CUTLASS. For details, see [CUDA Kernels and GEMMs](#4.3.4).

Sources: [mlx/backend/cuda/eval.cpp:41-79]()

---

# Page: Device and CUDA Graph System

# Device and CUDA Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/cuda/allocator.cpp](mlx/backend/cuda/allocator.cpp)
- [mlx/backend/cuda/allocator.h](mlx/backend/cuda/allocator.h)
- [mlx/backend/cuda/conv.cpp](mlx/backend/cuda/conv.cpp)
- [mlx/backend/cuda/cuda_utils.h](mlx/backend/cuda/cuda_utils.h)
- [mlx/backend/cuda/cudnn_utils.cpp](mlx/backend/cuda/cudnn_utils.cpp)
- [mlx/backend/cuda/cudnn_utils.h](mlx/backend/cuda/cudnn_utils.h)
- [mlx/backend/cuda/device.cpp](mlx/backend/cuda/device.cpp)
- [mlx/backend/cuda/device.h](mlx/backend/cuda/device.h)
- [mlx/backend/cuda/eval.cpp](mlx/backend/cuda/eval.cpp)
- [mlx/backend/cuda/event.cu](mlx/backend/cuda/event.cu)
- [mlx/backend/cuda/event.h](mlx/backend/cuda/event.h)
- [mlx/backend/cuda/fence.cpp](mlx/backend/cuda/fence.cpp)
- [mlx/backend/cuda/lru_cache.h](mlx/backend/cuda/lru_cache.h)
- [mlx/backend/cuda/scaled_dot_product_attention.cpp](mlx/backend/cuda/scaled_dot_product_attention.cpp)
- [mlx/backend/cuda/utils.cpp](mlx/backend/cuda/utils.cpp)
- [mlx/backend/cuda/utils.h](mlx/backend/cuda/utils.h)
- [mlx/backend/cuda/worker.cpp](mlx/backend/cuda/worker.cpp)
- [mlx/backend/cuda/worker.h](mlx/backend/cuda/worker.h)

</details>



This document describes the CUDA device management infrastructure and the CUDA graph system used to batch and optimize GPU operations in the MLX CUDA backend. It covers the `Device` and `CommandEncoder` classes, CUDA graph capture and replay, graph caching and updates, and integration with external libraries like cuDNN and cuBLAS.

For information about memory allocation and synchronization primitives, see [4.3.2](). For build configuration and dynamic library loading, see [4.3.3]().

## Overview

The CUDA backend uses a two-level architecture for device management and command execution:
- **`Device`**: Singleton per physical CUDA device, managing device properties, capabilities, and active context binding [mlx/backend/cuda/device.cpp:40-70]().
- **`CommandEncoder`**: Per-stream command builder that constructs, captures, and executes CUDA graphs or raw kernel nodes [mlx/backend/cuda/device.h:21-166]().

CUDA graphs allow sequences of GPU operations to be captured once and replayed multiple times with minimal driver overhead.

Sources: [mlx/backend/cuda/device.h:13-218](), [mlx/backend/cuda/device.cpp:40-70]()

---

## Device Management

### The `Device` Class

The `Device` class (`mlx::core::cu::Device`) represents a single physical CUDA device. It queries and stores hardware attributes during construction [mlx/backend/cuda/device.cpp:40-55]():

```mermaid
graph TB
    subgraph "Code Entity Space: mlx::core::cu"
        D["Device(int device)<br/>mlx/backend/cuda/device.h"]
        CC["compute_capability_major_<br/>compute_capability_minor_"]
        CM["concurrent_managed_access_"]
        HM["managed_memory_"]
        MP["memory_pools_"]
        MC["make_current()<br/>Thread-local cache"]
    end
    
    D --> CC
    D --> CM
    D --> HM
    D --> MP
    D --> MC
```

**Diagram: Device Class Entity Structure**

Sources: [mlx/backend/cuda/device.h:168-210](), [mlx/backend/cuda/device.cpp:40-69]()

### Device Capabilities and Context Switching

During construction, `Device` queries CUDA attributes via `cudaDeviceGetAttribute` [mlx/backend/cuda/device.cpp:41-54]():

| Capability Attribute | CUDA Attribute Flag | Purpose |
|----------------------|---------------------|---------|
| `compute_capability_major_` | `cudaDevAttrComputeCapabilityMajor` | Determines graph limits and architecture features [mlx/backend/cuda/device.cpp:41-42]() |
| `compute_capability_minor_` | `cudaDevAttrComputeCapabilityMinor` | Fine-grained capability checks [mlx/backend/cuda/device.cpp:43-44]() |
| `concurrent_managed_access_` | `cudaDevAttrConcurrentManagedAccess` | Determines unified memory concurrency support [mlx/backend/cuda/device.cpp:45-48]() |
| `host_native_atomic_` | `cudaDevAttrHostNativeAtomicSupported` | Indicates native host atomic support [mlx/backend/cuda/device.cpp:49-50]() |
| `managed_memory_` | `cudaDevAttrManagedMemory` | Indicates managed memory availability [mlx/backend/cuda/device.cpp:51-52]() |
| `memory_pools_` | `cudaDevAttrMemoryPoolsSupported` | Indicates stream-ordered memory pool support [mlx/backend/cuda/device.cpp:53-54]() |

The `make_current()` method caches the active device using a `thread_local` variable (`current`) to avoid redundant `cudaSetDevice` calls across threads [mlx/backend/cuda/device.cpp:59-69]().

Sources: [mlx/backend/cuda/device.cpp:40-69](), [mlx/backend/cuda/device.h:168-210]()

---

## CommandEncoder Architecture

### Core Design and State

The `CommandEncoder` (`mlx::core::cu::CommandEncoder`) manages graph construction, stream execution, and task scheduling for a specific CUDA stream [mlx/backend/cuda/device.h:21-166]().

```mermaid
graph TB
    subgraph "Code Entity Space: mlx::core::cu::CommandEncoder"
        CE["CommandEncoder(Device& d)"]
        GR["graph_<br/>CudaGraph"]
        ST["stream_<br/>CudaStream"]
        WK["worker_<br/>std::shared_ptr<Worker>"]
        GC["graph_cache_<br/>LRUCache<string, CudaGraphExec>"]
        NM["node_map_<br/>std::unordered_map<uintptr_t, GraphNode>"]
    end
    
    CE --> GR
    CE --> ST
    CE --> WK
    CE --> GC
    CE --> NM
```

**Diagram: CommandEncoder Internal State Layout**

Sources: [mlx/backend/cuda/device.h:21-166](), [mlx/backend/cuda/device.cpp:205-213]()

### Dependency Tracking and Edge Construction

The encoder builds dependency edges between nodes by tracking active inputs and outputs:
1. `set_input_array(const array& arr)` registers buffer usage and sizes [mlx/backend/cuda/device.cpp:224-231]().
2. `insert_graph_dependencies` resolves previous buffer locations using `node_map_` and adds dependency edges (`from_nodes_`, `to_nodes_`) to maintain a deterministic topology [mlx/backend/cuda/device.cpp:129-178]().
3. `CaptureContext` and `ConcurrentContext` handle scoping for external library captures and independent graph branches [mlx/backend/cuda/device.cpp:71-127]().

Sources: [mlx/backend/cuda/device.cpp:71-178](), [mlx/backend/cuda/device.cpp:224-241]()

### Graph Commit Limits

The encoder decides when to commit and execute a graph based on compute-capability-specific limits retrieved via `get_graph_limits()` [mlx/backend/cuda/device.cpp:181-203]():

| Architecture / Compute Capability | Default Operations (`ops`) | Default Memory (`mb`) |
|-----------------------------------|---------------------------|-----------------------|
| A100 (800) | 20 | 400 |
| H100 (900) / B200 (1000) / Blackwell (1200) | 100 | 1000 |
| DGX Spark (1210) | 20 | 25 |

These limits can be overridden via environment variables `MLX_MAX_OPS_PER_BUFFER` and `MLX_MAX_MB_PER_BUFFER` [mlx/backend/cuda/device.cpp:180-202]().

Sources: [mlx/backend/cuda/device.cpp:180-203]()

---

## CUDA Graph Capture, Caching, and Updates

### Capture Contexts

The `CaptureContext` RAII helper initiates CUDA stream capture using `cudaStreamBeginCapture` if `MLX_USE_CUDA_GRAPHS` is enabled [mlx/backend/cuda/device.cpp:17-20], [mlx/backend/cuda/device.cpp:71-78](). Upon destruction, it finalizes the capture via `CudaGraph::end_capture` and inserts the captured child graph into the encoder [mlx/backend/cuda/device.cpp:80-91]().

```mermaid
sequenceDiagram
    participant Caller
    participant CC as "CaptureContext"
    participant Stream as "cudaStream_t"
    participant Graph as "CudaGraph"
    participant Enc as "CommandEncoder"

    Caller->>CC: create CaptureContext(enc)
    CC->>Stream: cudaStreamBeginCapture(stream, ...)
    Note over Caller,Stream: External library calls (e.g., cuDNN, cuBLAS)
    Caller->>CC: destroy CaptureContext
    CC->>Graph: end_capture(stream)
    CC->>Enc: add_graph_node(graph)
```

**Diagram: CaptureContext Flow**

Sources: [mlx/backend/cuda/device.cpp:71-91](), [mlx/backend/cuda/cuda_utils.h:72-77]()

### Graph Caching and LRU Eviction

Compiled graph executions (`CudaGraphExec`) are stored in an `LRUCache` (`graph_cache_`) keyed by a signature string generated from node types (`graph_nodes_key_`) and dependency edges (`graph_deps_key_`) [mlx/backend/cuda/device.h:154-158](). When a graph is committed:
1. The encoder looks up the cache using the generated key.
2. If found, it attempts an in-place update (`cudaGraphExecUpdate`).
3. If not found or update fails, it instantiates a new `CudaGraphExec` using `cudaGraphInstantiate` [mlx/backend/cuda/utils.cpp:72-75]().

Sources: [mlx/backend/cuda/device.h:152-158](), [mlx/backend/cuda/utils.cpp:72-75]()

---

## Integration with External Libraries

### cuDNN and cuBLAS Integration

External library calls (such as cuDNN convolutions, Scaled Dot-Product Attention, and cuBLAS matrix multiplications) are integrated into the command encoding and graph system:
- **Workspaces**: Temporary workspace allocations required by cuDNN/cuBLAS are allocated via `allocate_workspace`, which registers a temporary MLX array with the encoder to guarantee correct buffer lifetimes [mlx/backend/cuda/utils.cpp:82-99]().
- **Caching**: Specialized LRU caches (`sdpa_cache`, `conv_cache`) store compiled `DnnGraph` structures to avoid expensive graph generation overhead during forward and backward passes [mlx/backend/cuda/scaled_dot_product_attention.cpp:178-188](), [mlx/backend/cuda/conv.cpp:41-47]().

Sources: [mlx/backend/cuda/utils.cpp:82-99](), [mlx/backend/cuda/scaled_dot_product_attention.cpp:178-188](), [mlx/backend/cuda/conv.cpp:41-47]()

---

## Summary of Key Classes and Functions

| Entity Name | File Path | Role |
|-------------|-----------|------|
| `mlx::core::cu::Device` | `[mlx/backend/cuda/device.h:168-210]()` | Singleton managing CUDA device capabilities and context. |
| `mlx::core::cu::CommandEncoder` | `[mlx/backend/cuda/device.h:21-166]()` | Encapsulates stream execution, graph capture, and dependency tracking. |
| `mlx::core::CudaGraph` | `[mlx/backend/cuda/cuda_utils.h:72-77]()` | RAII wrapper for `cudaGraph_t`. |
| `mlx::core::CudaGraphExec` | `[mlx/backend/cuda/cuda_utils.h:79-82]()` | RAII wrapper for executable graph instances (`cudaGraphExec_t`). |
| `allocate_workspace` | `[mlx/backend/cuda/utils.cpp:82-99]()` | Helper for allocating temporary aligned workspaces for library routines. |

Sources: [mlx/backend/cuda/device.h:13-218](), [mlx/backend/cuda/cuda_utils.h:71-90](), [mlx/backend/cuda/utils.cpp:82-99]()

---

# Page: Memory Management and Synchronization

# Memory Management and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/cuda/allocator.cpp](mlx/backend/cuda/allocator.cpp)
- [mlx/backend/cuda/allocator.h](mlx/backend/cuda/allocator.h)
- [mlx/backend/cuda/cuda_utils.h](mlx/backend/cuda/cuda_utils.h)
- [mlx/backend/cuda/device.cpp](mlx/backend/cuda/device.cpp)
- [mlx/backend/cuda/device.h](mlx/backend/cuda/device.h)
- [mlx/backend/cuda/eval.cpp](mlx/backend/cuda/eval.cpp)
- [mlx/backend/cuda/event.cu](mlx/backend/cuda/event.cu)
- [mlx/backend/cuda/event.h](mlx/backend/cuda/event.h)
- [mlx/backend/cuda/fence.cpp](mlx/backend/cuda/fence.cpp)
- [mlx/backend/cuda/wddm.cpp](mlx/backend/cuda/wddm.cpp)
- [mlx/backend/cuda/wddm.h](mlx/backend/cuda/wddm.h)
- [mlx/backend/cuda/worker.cpp](mlx/backend/cuda/worker.cpp)
- [mlx/backend/cuda/worker.h](mlx/backend/cuda/worker.h)
- [mlx/memory.h](mlx/memory.h)
- [python/src/memory.cpp](python/src/memory.cpp)
- [python/tests/test_memory.py](python/tests/test_memory.py)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/cuda_tests.cpp](tests/cuda_tests.cpp)

</details>



This document describes the CUDA backend's memory management and synchronization systems. It covers the `CudaAllocator` with its pooling and caching strategies, unified memory support, the synchronization primitives (`CudaEvent` and `AtomicEvent`), and the `Worker` class for asynchronous task execution.

For CUDA device management and graph capture, see [Device and CUDA Graph System](#4.3.1). For the Metal backend's approach to memory and synchronization, see [Device Management and Command Encoding](#4.2.1).

---

## Memory Allocator Architecture

The CUDA backend uses `CudaAllocator` to manage GPU and unified memory allocations. It implements a multi-tier allocation strategy with caching, pooling, and automatic fallback to unified memory when needed.

### Memory Allocation Strategy

```mermaid
graph TB
    subgraph "AllocationRequest"
        REQ["malloc_async(size,device,stream)"]
    end
    
    subgraph "SizeClassification"
        TINY["size<=8bytes"]
        SMALL["8<size<16384bytes"]
        LARGE["size>=16384bytes"]
    end
    
    subgraph "MemoryTiers"
        SCALAR["SmallSizePool"]
        CACHE["BufferCache<CudaBuffer>"]
        UNIFIED["UnifiedMemory"]
        DEVICE["DeviceMemory"]
    end
    
    subgraph "MemoryTypes"
        MANAGED["ManagedMemory"]
        PINNED["PinnedHostMemory"]
        GPU["DeviceOnlyMemory"]
    end
    
    REQ --> TINY
    REQ --> SMALL
    REQ --> LARGE
    
    TINY --> SCALAR
    TINY -.->|"cache miss"| UNIFIED
    
    SMALL --> CACHE
    CACHE -.->|"cache miss,device=-1"| UNIFIED
    CACHE -.->|"cache miss,device>=0"| DEVICE
    
    LARGE --> CACHE
    
    SCALAR --> MANAGED
    SCALAR --> PINNED
    
    UNIFIED --> MANAGED
    UNIFIED -.->|"fallback"| PINNED
    
    DEVICE --> GPU
```

**Allocation Flow**

The allocator implements a three-tier strategy based on allocation size:
1. **Tiny allocations ($\le 8$ bytes)**: Use `SmallSizePool` for fast allocation without individual `cudaMalloc` calls [mlx/backend/cuda/allocator.cpp:176-182]().
2. **Small allocations ($8 < \text{size} < 16384$)**: Round to the next power of 2, use cache [mlx/backend/cuda/allocator.cpp:178-179]().
3. **Large allocations ($\ge 16384$)**: Round to page multiples (16,384 bytes), use cache [mlx/backend/cuda/allocator.cpp:180-182]().

Sources: [mlx/backend/cuda/allocator.cpp:147-225](), [mlx/backend/cuda/allocator.h:50-88]()

---

### CudaBuffer and Buffer Structure

```mermaid
classDiagram
    class CudaBuffer {
        +void* data
        +size_t size
        +int device
    }
    
    class Buffer {
        +void* ptr()
        +void* raw_ptr()
    }
    
    class SmallSizePool {
        -Block* buffer_
        -void* data_
        -Block* next_free_
        +CudaBuffer* malloc()
        +void free(CudaBuffer* buf)
        +bool in_pool(CudaBuffer* buf)
    }
    
    class CudaAllocator {
        -BufferCache~CudaBuffer~ buffer_cache_
        -SmallSizePool scalar_pool_
        -vector~CudaStream~ free_streams_
        -vector~cudaMemPool_t~ mem_pools_
        +Buffer malloc_async(size, device, stream)
        +void free(Buffer)
        +void move_to_unified_memory(CudaBuffer&)
    }
    
    Buffer --> CudaBuffer : "wraps"
    CudaAllocator --> SmallSizePool : "owns"
    CudaAllocator --> CudaBuffer : "manages"
    SmallSizePool --> CudaBuffer : "allocates"
```

**CudaBuffer Structure**

The `CudaBuffer` structure tracks memory allocations:
- `data`: Pointer to allocated memory [mlx/backend/cuda/allocator.h:22]()
- `size`: Size in bytes [mlx/backend/cuda/allocator.h:23]()
- `device`: Device index (-1 indicates unified memory: managed or pinned host memory) [mlx/backend/cuda/allocator.h:24]()

Sources: [mlx/backend/cuda/allocator.h:21-25](), [mlx/backend/cuda/allocator.h:50-88]()

---

### SmallSizePool Implementation

The `SmallSizePool` optimizes allocations of 8 bytes or smaller by pre-allocating a unified memory pool [mlx/backend/cuda/allocator.cpp:30-34]().

| Property | Value |
|----------|-------|
| Block size | 8 bytes (`small_block_size`) [mlx/backend/cuda/allocator.cpp:30]() |
| Pool size | 65,536 bytes (`small_pool_size`) [mlx/backend/cuda/allocator.cpp:34]() |
| Number of blocks | 4,096 [mlx/backend/cuda/allocator.cpp:92]() |
| Memory type | Unified (managed or pinned) [mlx/backend/cuda/allocator.cpp:96]() |
| Data structure | Free list (singly-linked) [mlx/backend/cuda/allocator.cpp:108-113]() |

**Pool Initialization**

```mermaid
sequenceDiagram
    participant SP as SmallSizePool
    participant UM as UnifiedMemory
    participant GPU as Device
    
    SP->>UM: unified_malloc(65536)
    alt Managed memory supported
        loop For each device
            SP->>GPU: cudaMemAdvise(setAccessedBy)
        end
    end
    SP->>SP: Initialize free list chain
```

Sources: [mlx/backend/cuda/allocator.cpp:91-139](), [mlx/backend/cuda/allocator.h:27-48]()

---

### Unified Memory Support

The allocator supports unified memory configurations based on device capabilities:

```mermaid
graph TD
    CHECK["supports_managed_memory()"] --> CAP{"All devices support concurrentManagedAccess?"}
    CAP -->|Yes| WIN{"Windows/WSL/Tegra?"}
    WIN -->|Yes| LIM["Limited unified memory mode"]
    WIN -->|No| MGR["cudaMallocManaged"]
    CAP -->|No| PNN["cudaMallocHost (Pinned)"]
```

**Detection Logic**

The `supports_managed_memory()` function checks whether all devices report `concurrentManagedAccess` capability [mlx/backend/cuda/allocator.cpp:36-57](). If unsupported (e.g., on certain Windows/WSL configurations or Tegra boards), it falls back to pinned host memory (`cudaMallocHost`) [mlx/backend/cuda/allocator.cpp:64-66]().

Sources: [mlx/backend/cuda/allocator.cpp:36-76](), [mlx/backend/cuda/allocator.h:59]()

---

### Buffer Cache and Memory Pressure

`CudaAllocator` maintains an `LRUCache`-backed `BufferCache<CudaBuffer>` to reuse allocations [mlx/backend/cuda/allocator.cpp:147-151](). Under memory pressure, when active memory plus cache plus requested allocation exceeds the memory limit, cached buffers are released [mlx/backend/cuda/allocator.cpp:192-197]().

Sources: [mlx/backend/cuda/allocator.cpp:147-168](), [mlx/backend/cuda/allocator.cpp:188-198]()

---

## Synchronization Primitives

The CUDA backend provides multiple synchronization primitives tailored for GPU-GPU and CPU-GPU workflows.

### Event Types Overview

```mermaid
graph TB
    subgraph "EventAPI"
        EVT["Event"]
        FNC["Fence"]
    end
    
    subgraph "Primitives"
        CE["CudaEvent<br/>Native cudaEvent_t"]
        AE["AtomicEvent<br/>Atomic unified memory ref"]
    end
    
    EVT --> CE
    EVT --> AE
    FNC --> AE
```

Sources: [mlx/backend/cuda/event.h:28-76](), [mlx/backend/cuda/fence.cpp:10-25]()

---

### CudaEvent: Native CUDA Events

`CudaEvent` wraps `cudaEvent_t` using a per-device `CudaEventPool` to cache and reuse event handles without thread contention overhead [mlx/backend/cuda/event.cu:26-88]().

| Operation | Method | Description |
|-----------|--------|-------------|
| Record | `record(cudaStream_t)` | Records event in stream [mlx/backend/cuda/event.cu:101-104]() |
| Wait (CPU) | `wait()` | Blocks CPU until event completes [mlx/backend/cuda/event.cu:90-94]() |
| Wait (GPU) | `wait(cudaStream_t)` | Makes stream wait for event [mlx/backend/cuda/event.cu:96-99]() |
| Query | `completed()` | Non-blocking status check [mlx/backend/cuda/event.cu:106-109]() |

Sources: [mlx/backend/cuda/event.cu:26-114](), [mlx/backend/cuda/event.h:28-52]()

---

### AtomicEvent: CPU-GPU Synchronization

`AtomicEvent` provides synchronization across CPU and GPU contexts using `cuda::atomic_ref` on unified or pinned host memory [mlx/backend/cuda/event.cu:210-240](). It handles hardware configurations where native hardware coherency is absent [mlx/backend/cuda/event.cu:210-235]().

Sources: [mlx/backend/cuda/event.cu:166-326](), [mlx/backend/cuda/event.h:56-76]()

---

### Fence Class

`Fence` manages cross-device and CPU-GPU ordering by tracking updates and utilizing `AtomicEvent` or native CUDA events [mlx/backend/cuda/fence.cpp:10-66]().

Sources: [mlx/backend/cuda/fence.cpp:10-66]()

---

## Worker Thread System

The `Worker` class runs an dedicated background thread per encoder to execute completion tasks asynchronously [mlx/backend/cuda/worker.cpp:8-89]().

```mermaid
sequenceDiagram
    participant App as Main/Evaluation Thread
    participant W as Worker
    participant S as CudaStream
    
    App->>W: add_task(task)
    App->>W: commit(stream)
    Note over W: Records signal event on stream
    S->>W: cudaLaunchHostFunc callback triggers signal
    W->>W: Wake up thread & execute pending tasks
```

Sources: [mlx/backend/cuda/worker.cpp:8-89](), [mlx/backend/cuda/worker.h]()

---

## Integration with Command Encoder

The `CommandEncoder` orchestrates execution state:
- `add_temporary(arr)`: Preserves array buffer references until stream synchronization [mlx/backend/cuda/device.h:108-110]()
- `add_completed_handler(task)`: Queues completion callbacks on the `Worker` [mlx/backend/cuda/device.cpp:220-222]()
- `commit()`: Flushes graph execution and schedules completion notifications [mlx/backend/cuda/eval.cpp:73-78]()

Sources: [mlx/backend/cuda/device.cpp:220-222](), [mlx/backend/cuda/device.h:108-110](), [mlx/backend/cuda/eval.cpp:43-79]()

---

## Memory Statistics and Control

`CudaAllocator` exposes metrics and cache controls:
- `get_active_memory()`: Returns currently allocated bytes [mlx/backend/cuda/allocator.h:61]()
- `get_peak_memory()`: Returns peak usage [mlx/backend/cuda/allocator.h:62]()
- `set_memory_limit(limit)`: Sets memory ceiling [mlx/backend/cuda/allocator.h:65]()
- `clear_cache()`: Reclaims cached buffers [mlx/backend/cuda/allocator.h:68]()

Sources: [mlx/backend/cuda/allocator.cpp:345-390](), [mlx/backend/cuda/allocator.h:61-68]()

---

# Page: Build Configuration and Dependencies

# Build Configuration and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-wheel/action.yml](.github/actions/build-wheel/action.yml)
- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [mlx/backend/cuda/CMakeLists.txt](mlx/backend/cuda/CMakeLists.txt)
- [mlx/backend/cuda/cholesky.cu](mlx/backend/cuda/cholesky.cu)
- [mlx/backend/cuda/compiled.cpp](mlx/backend/cuda/compiled.cpp)
- [mlx/backend/cuda/cusolver_utils.cpp](mlx/backend/cuda/cusolver_utils.cpp)
- [mlx/backend/cuda/cusolver_utils.h](mlx/backend/cuda/cusolver_utils.h)
- [mlx/backend/cuda/custom_kernel.cpp](mlx/backend/cuda/custom_kernel.cpp)
- [mlx/backend/cuda/delayload.cpp](mlx/backend/cuda/delayload.cpp)
- [mlx/backend/cuda/dirs.cpp](mlx/backend/cuda/dirs.cpp)
- [mlx/backend/cuda/indexing.cpp](mlx/backend/cuda/indexing.cpp)
- [mlx/backend/cuda/jit_module.cpp](mlx/backend/cuda/jit_module.cpp)
- [mlx/backend/cuda/jit_module.h](mlx/backend/cuda/jit_module.h)
- [mlx/backend/cuda/primitives.cpp](mlx/backend/cuda/primitives.cpp)

</details>



This document describes the CUDA backend's build system configuration, external library dependencies, dynamic library loading mechanisms, compiler settings, and JIT compilation infrastructure. For information about runtime memory management, see [4.3.2](). For details on device execution and command encoding, see [4.3.1]().

## Purpose and Scope

The CUDA backend build system and runtime initialization manage:
- Source file compilation with `.cu` (device code) and `.cpp` (host-only code) separation [mlx/backend/cuda/CMakeLists.txt:1-5]().
- Integration and dynamic loading of external libraries: CCCL, cuBLAS, cuDNN, cuSOLVER, NVRTC, and NCCL [mlx/backend/cuda/CMakeLists.txt:1-76](), [mlx/backend/cuda/delayload.cpp:29-78]().
- CUDA compiler configuration including architecture detection, optimization flags, and extended features [mlx/backend/cuda/CMakeLists.txt:129-154]().
- JIT compilation infrastructure for runtime kernel generation from embedded sources and NVRTC [mlx/backend/cuda/CMakeLists.txt:110-125](), [mlx/backend/cuda/jit_module.cpp:66-109]().
- Toolkit version-specific feature enablement based on the detected CUDA compiler version [mlx/backend/cuda/CMakeLists.txt:90-107]().

Sources: [mlx/backend/cuda/CMakeLists.txt:1-154](), [mlx/backend/cuda/jit_module.cpp:1-109](), [mlx/backend/cuda/delayload.cpp:1-106]()

## CMake Build Configuration

### Source File Organization

The build system enforces strict file organization rules for CUDA compilation to optimize build times and maintain clear boundaries between host and device code.

```mermaid
graph TB
    subgraph "File Organization Rules"
        DeviceCode["Device Code<br/>.cu / .cuh files"]
        HostCode["Host Code<br/>.cpp / .h files"]
        DeviceSubdir["device/ subdirectory<br/>device-only code"]
    end
    
    subgraph "Compilation Units"
        CudaCompiler["CUDA Compiler<br/>nvcc"]
        CppCompiler["C++ Compiler"]
    end
    
    subgraph "Target Sources"
        Arange["arange.cu"]
        ArgReduce["arg_reduce.cu"]
        BinaryTwo["binary_two.cu"]
        Allocator["allocator.cpp"]
        Compiled["compiled.cpp"]
        DeviceUtils["device/utils.cuh<br/>device/*.h"]
    end
    
    DeviceCode --> CudaCompiler
    HostCode --> CppCompiler
    DeviceSubdir --> DeviceCode
    
    Arange --> CudaCompiler
    ArgReduce --> CudaCompiler
    BinaryTwo --> CudaCompiler
    Allocator --> CppCompiler
    Compiled --> CppCompiler
    DeviceUtils --> DeviceSubdir
```

Sources: [mlx/backend/cuda/CMakeLists.txt:1-5]()

| Rule | Description |
|------|-------------|
| `.cu/.cuh` files | Contain device code, compiled with `nvcc` [mlx/backend/cuda/CMakeLists.txt:3](). |
| `.cpp/.h` files | Host-only code, compiled with standard C++ compiler [mlx/backend/cuda/CMakeLists.txt:3](). |
| `device/` subdirectory | Device-only code; files here cannot include files outside this directory [mlx/backend/cuda/CMakeLists.txt:4-5](). |

### Target Source Listing

The CUDA backend adds approximately 70 source files to the `mlx` target, ranging from core memory management and device orchestration to specialized linear algebra, convolutions, quantization, and JIT compilation.

Sources: [mlx/backend/cuda/CMakeLists.txt:6-76]()

| Category | Key Files |
|----------|-----------|
| **Core & Device** | `allocator.cpp`, `device.cpp`, `device_info.cpp`, `eval.cpp`, `fence.cpp`, `worker.cpp` |
| **Primitives & Compute** | `arange.cu`, `arg_reduce.cu`, `binary_two.cu`, `copy.cu`, `reduce.cu`, `random.cu`, `softmax.cu`, `layer_norm.cu`, `rms_norm.cu`, `rope.cu` |
| **Linear Algebra & Conv** | `matmul.cpp`, `cublas_gemm.cpp`, `conv.cpp`, `fft.cu`, `cholesky.cu`, `cusolver_utils.cpp` |
| **Quantization** | `quantized/qmm/qmm.cu`, `quantized/qmm/qmm_sm80.cu`, `quantized/qmm/qmm_sm90.cu`, `quantized/affine_quantize.cu` |
| **JIT System** | `jit_module.cpp`, `custom_kernel.cpp`, `compiled.cpp`, `dirs.cpp` |

### Version-Specific Conditional Compilation

The build system adapts to CUDA toolkit versions to enable or disable features like FP4 quantization or specific cuBLAS batched GEMM implementations.

```mermaid
graph TB
    subgraph "CUDA Version Checks"
        V1280["CMAKE_CUDA_COMPILER_VERSION < 12.8.0"]
        V1290["CMAKE_CUDA_COMPILER_VERSION >= 12.9.0"]
    end
    
    subgraph "Features Enabled"
        QQMM["qqmm_impl.cpp<br/>cublas_qqmm.cpp"]
        NoQQMM["no_qqmm_impl.cpp<br/>(FP4 Disabled)"]
        BatchedGEMM129["cublas_gemm_batched_12_9.cu"]
        BatchedGEMM120["cublas_gemm_batched_12_0.cpp"]
    end
    
    V1280 -->|True| NoQQMM
    V1280 -->|False| QQMM
    
    V1290 -->|True| BatchedGEMM129
    V1290 -->|False| BatchedGEMM120
```

Sources: [mlx/backend/cuda/CMakeLists.txt:90-107]()

| Version Condition | Action / Implementation | Reference |
|-------------------|-------------------------|-----------|
| `< 12.8.0` | FP4 / QQMM unavailable; includes `no_qqmm_impl.cpp` | [mlx/backend/cuda/CMakeLists.txt:90-94]() |
| `>= 12.8.0` | FP4 / QQMM supported; includes `qqmm_impl.cpp` and `cublas_qqmm.cpp` | [mlx/backend/cuda/CMakeLists.txt:95-99]() |
| `>= 12.9.0` | Uses `cublas_gemm_batched_12_9.cu` for batched GEMMs | [mlx/backend/cuda/CMakeLists.txt:101-103]() |
| `< 12.9.0` | Fallback to `cublas_gemm_batched_12_0.cpp` | [mlx/backend/cuda/CMakeLists.txt:104-107]() |

---

## External Library Dependencies and Dynamic Library Loading

### Toolkit and Library Discovery

The CUDA backend relies on several NVIDIA libraries: CCCL, NVRTC, cuBLAS, cuDNN, cuSOLVER, and NCCL. On Linux and Windows, these can be linked statically/dynamically via standard toolkit paths or located inside Python wheel environments (`site-packages/nvidia/`).

- **CCCL**: Provided via `MLX_CCCL_DIR` or bundled fallback headers [mlx/backend/cuda/jit_module.cpp:80-83](), [mlx/backend/cuda/dirs.cpp:23-29]().
- **Toolkit Paths**: Discovered via environment variables `CUDA_HOME` or `CUDA_PATH`, falling back to platform defaults (e.g. `/usr/local/cuda` on Unix or `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA` on Windows) [mlx/backend/cuda/jit_module.cpp:34-50](), [mlx/backend/cuda/jit_module.cpp:91-95]().

### Dynamic Library Loading on Windows (`delayload.cpp`)

On Windows, external NVIDIA runtime and library DLLs (such as cuDNN, cuBLAS, cuSOLVER, and NVRTC) are loaded lazily or via custom delay-load hooks to ensure robustness when packaged inside Python wheels or standard environments.

```mermaid
graph TB
    subgraph "Windows Delay-Load Mechanism"
        LoadAttempt["DLL Load Request"]
        NotifyHook["__pfnDliNotifyHook2<br/>delayload_helper"]
        CheckDLL["Check DLL Name Prefix"]
        LoadCudnn["load_cudnn()<br/>Loads cudnn_graph*.dll first"]
        LoadCublas["load_cublas()<br/>Adds cublas bin dir"]
        LoadCusolver["load_cusolver()<br/>Adds cusolver/cusparse/nvjitlink"]
        LoadNvrtc["load_nvrtc()<br/>Adds nvrtc bin dir"]
    end
    
    LoadAttempt --> NotifyHook
    NotifyHook --> CheckDLL
    CheckDLL -->|cudnn| LoadCudnn
    CheckDLL -->|cublas| LoadCublas
    CheckDLL -->|cusolver| LoadCusolver
    CheckDLL -->|nvrtc| LoadNvrtc
```

Sources: [mlx/backend/cuda/delayload.cpp:80-106]()

- **Delay-Load Hook**: `delayload_helper` intercepts `dliNotePreLoadLibrary` notifications and resolves DLL paths dynamically using `cuda_bin_dir()`, `cudnn_bin_dir()`, or Python package fallback paths (`../nvidia/*/bin`) [mlx/backend/cuda/delayload.cpp:12-28](), [mlx/backend/cuda/delayload.cpp:80-101]().
- **cuDNN Dependency Ordering**: `load_cudnn()` explicitly loads graph runtime DLLs (`cudnn_graph*.dll`) prior to resolving general entry points to avoid symbol resolution failures [mlx/backend/cuda/delayload.cpp:41-56]().

---

## Compiler Configuration

### CUDA Compiler Flags

MLX configures `nvcc` with specific target flags to enable advanced features, relaxed constraints, and compatibility with template libraries like CUTLASS.

Sources: [mlx/backend/cuda/CMakeLists.txt:129-154]()

| Flag | Purpose | Reference |
|------|---------|-----------|
| `--extended-lambda` | Allows defining device-side lambda functions inside kernel code. | [mlx/backend/cuda/CMakeLists.txt:132-133]() |
| `--expt-relaxed-constexpr` | Enables calling host `constexpr` functions (such as `isnan`) from device code. | [mlx/backend/cuda/CMakeLists.txt:137-138]() |
| `-Xcudafe` | Suppresses specific harmless warnings (`--diag_suppress=186,2908,2361`) from third-party headers like CUTLASS. | [mlx/backend/cuda/CMakeLists.txt:141-143]() |
| `-fno-strict-aliasing` | Disables strict aliasing optimizations in the host compiler for CUTLASS compatibility. | [mlx/backend/cuda/CMakeLists.txt:145-149]() |

---

## JIT Compilation Infrastructure

### Kernel Source Embedding

To support runtime JIT compilation without requiring raw source files on the user's filesystem at runtime, MLX embeds all device headers (`.h` and `.cuh` files under `mlx/backend/cuda/device/`) into a generated C++ header file (`cuda_jit_sources.h`) during the CMake build process.

```mermaid
graph LR
    subgraph "Source Files"
        DeviceHeaders["device/*.h<br/>device/*.cuh"]
    end
    
    subgraph "Build Process"
        Glob["file(GLOB MLX_JIT_SOURCES)"]
        Bin2H["bin2h.cmake"]
        GenHeader["gen/cuda_jit_sources.h"]
    end
    
    subgraph "MLX Library"
        JitModule["jit_module.cpp"]
        KernelUtils["kernel_utils.cu"]
    end
    
    DeviceHeaders --> Glob
    Glob --> Bin2H
    Bin2H --> GenHeader
    GenHeader --> JitModule
    GenHeader --> KernelUtils
```

Sources: [mlx/backend/cuda/CMakeLists.txt:110-125]()

- **`bin2h.cmake`**: A custom CMake script that reads source files and embeds them as byte arrays or string literals into `cuda_jit_sources.h` [mlx/backend/cuda/CMakeLists.txt:116-122]().
- **Include Directories**: The binary generation directory (`gen/`) is added to private include directories for target compilation [mlx/backend/cuda/CMakeLists.txt:125]().

### JitModule and Caching System

The `JitModule` class (`jit_module.h`, `jit_module.cpp`) manages runtime compilation using NVRTC.

- **PTX Cache Directory**: Compiled PTX modules are cached on disk to avoid redundant compilation overhead. The cache path defaults to `MLX_PTX_CACHE_DIR` environment variable or `temp_directory_path() / "mlx" / version() / "ptx"` [mlx/backend/cuda/jit_module.cpp:112-142]().
- **NVRTC Include Paths**: `include_path_args()` dynamically resolves header locations including bundled headers, CCCL paths, and CUDA runtime include paths [mlx/backend/cuda/jit_module.cpp:67-109]().
- **Kernel Retrieval**: `JitModule::get_kernel()` compiles or loads cached PTX, returning a `CUfunction` handle ready for graph node creation or direct stream launch [mlx/backend/cuda/jit_module.h:88-106]().

Sources: [mlx/backend/cuda/jit_module.h:28-117](), [mlx/backend/cuda/jit_module.cpp:33-142]()

---

## Sources
- [mlx/backend/cuda/CMakeLists.txt]()
- [mlx/backend/cuda/jit_module.cpp]()
- [mlx/backend/cuda/jit_module.h]()
- [mlx/backend/cuda/delayload.cpp]()
- [mlx/backend/cuda/dirs.cpp]()
- [mlx/backend/cuda/compiled.cpp]()

---

# Page: CUDA Kernels and GEMMs

# CUDA Kernels and GEMMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/python/segmented_mm_bench.py](benchmarks/python/segmented_mm_bench.py)
- [mlx/backend/cuda/arange.cu](mlx/backend/cuda/arange.cu)
- [mlx/backend/cuda/bin2h.cmake](mlx/backend/cuda/bin2h.cmake)
- [mlx/backend/cuda/binary_two.cu](mlx/backend/cuda/binary_two.cu)
- [mlx/backend/cuda/conv/conv.h](mlx/backend/cuda/conv/conv.h)
- [mlx/backend/cuda/conv/gemm_conv.cu](mlx/backend/cuda/conv/gemm_conv.cu)
- [mlx/backend/cuda/conv/gemm_grouped_conv.cu](mlx/backend/cuda/conv/gemm_grouped_conv.cu)
- [mlx/backend/cuda/copy.cu](mlx/backend/cuda/copy.cu)
- [mlx/backend/cuda/copy/copy.cuh](mlx/backend/cuda/copy/copy.cuh)
- [mlx/backend/cuda/copy/copy_contiguous.cu](mlx/backend/cuda/copy/copy_contiguous.cu)
- [mlx/backend/cuda/copy/copy_general.cu](mlx/backend/cuda/copy/copy_general.cu)
- [mlx/backend/cuda/copy/copy_general_dynamic.cu](mlx/backend/cuda/copy/copy_general_dynamic.cu)
- [mlx/backend/cuda/copy/copy_general_input.cu](mlx/backend/cuda/copy/copy_general_input.cu)
- [mlx/backend/cuda/cutlass_utils.cuh](mlx/backend/cuda/cutlass_utils.cuh)
- [mlx/backend/cuda/device/atomic_ops.cuh](mlx/backend/cuda/device/atomic_ops.cuh)
- [mlx/backend/cuda/device/binary_ops.cuh](mlx/backend/cuda/device/binary_ops.cuh)
- [mlx/backend/cuda/device/cast_op.cuh](mlx/backend/cuda/device/cast_op.cuh)
- [mlx/backend/cuda/device/complex.cuh](mlx/backend/cuda/device/complex.cuh)
- [mlx/backend/cuda/device/config.h](mlx/backend/cuda/device/config.h)
- [mlx/backend/cuda/device/fp16_math.cuh](mlx/backend/cuda/device/fp16_math.cuh)
- [mlx/backend/cuda/device/gemm_sm70.cuh](mlx/backend/cuda/device/gemm_sm70.cuh)
- [mlx/backend/cuda/device/qmm_sm80.cuh](mlx/backend/cuda/device/qmm_sm80.cuh)
- [mlx/backend/cuda/device/qmm_sm90.cuh](mlx/backend/cuda/device/qmm_sm90.cuh)
- [mlx/backend/cuda/device/unary_ops.cuh](mlx/backend/cuda/device/unary_ops.cuh)
- [mlx/backend/cuda/gemms/cublas_gemm.cpp](mlx/backend/cuda/gemms/cublas_gemm.cpp)
- [mlx/backend/cuda/gemms/cublas_gemm.h](mlx/backend/cuda/gemms/cublas_gemm.h)
- [mlx/backend/cuda/gemms/cublas_gemm_batched_12_0.cpp](mlx/backend/cuda/gemms/cublas_gemm_batched_12_0.cpp)
- [mlx/backend/cuda/gemms/cublas_gemm_batched_12_9.cu](mlx/backend/cuda/gemms/cublas_gemm_batched_12_9.cu)
- [mlx/backend/cuda/gemms/gemv.cu](mlx/backend/cuda/gemms/gemv.cu)
- [mlx/backend/cuda/gemms/gemv.h](mlx/backend/cuda/gemms/gemv.h)
- [mlx/backend/cuda/gemms/grouped_gemm.h](mlx/backend/cuda/gemms/grouped_gemm.h)
- [mlx/backend/cuda/gemms/grouped_gemm_unaligned.cu](mlx/backend/cuda/gemms/grouped_gemm_unaligned.cu)
- [mlx/backend/cuda/kernel_utils.cu](mlx/backend/cuda/kernel_utils.cu)
- [mlx/backend/cuda/kernel_utils.cuh](mlx/backend/cuda/kernel_utils.cuh)
- [mlx/backend/cuda/layer_norm.cu](mlx/backend/cuda/layer_norm.cu)
- [mlx/backend/cuda/logsumexp.cu](mlx/backend/cuda/logsumexp.cu)
- [mlx/backend/cuda/matmul.cpp](mlx/backend/cuda/matmul.cpp)
- [mlx/backend/cuda/random.cu](mlx/backend/cuda/random.cu)
- [mlx/backend/cuda/reduce.cu](mlx/backend/cuda/reduce.cu)
- [mlx/backend/cuda/reduce/all_reduce.cu](mlx/backend/cuda/reduce/all_reduce.cu)
- [mlx/backend/cuda/reduce/col_reduce.cu](mlx/backend/cuda/reduce/col_reduce.cu)
- [mlx/backend/cuda/reduce/init_reduce.cu](mlx/backend/cuda/reduce/init_reduce.cu)
- [mlx/backend/cuda/reduce/reduce.cuh](mlx/backend/cuda/reduce/reduce.cuh)
- [mlx/backend/cuda/reduce/reduce_ops.cuh](mlx/backend/cuda/reduce/reduce_ops.cuh)
- [mlx/backend/cuda/reduce/reduce_utils.cuh](mlx/backend/cuda/reduce/reduce_utils.cuh)
- [mlx/backend/cuda/reduce/row_reduce.cu](mlx/backend/cuda/reduce/row_reduce.cu)
- [mlx/backend/cuda/rms_norm.cu](mlx/backend/cuda/rms_norm.cu)
- [mlx/backend/cuda/rope.cu](mlx/backend/cuda/rope.cu)
- [mlx/backend/cuda/slicing.cpp](mlx/backend/cuda/slicing.cpp)
- [mlx/backend/cuda/softmax.cu](mlx/backend/cuda/softmax.cu)
- [mlx/backend/cuda/ternary.cu](mlx/backend/cuda/ternary.cu)
- [mlx/backend/metal/kernels/binary_ops.h](mlx/backend/metal/kernels/binary_ops.h)
- [mlx/backend/metal/kernels/random.metal](mlx/backend/metal/kernels/random.metal)
- [mlx/backend/metal/kernels/steel/conv/kernels/steel_conv.h](mlx/backend/metal/kernels/steel/conv/kernels/steel_conv.h)
- [mlx/backend/metal/kernels/steel/conv/kernels/steel_conv_3d.h](mlx/backend/metal/kernels/steel/conv/kernels/steel_conv_3d.h)
- [mlx/backend/metal/kernels/steel/conv/kernels/steel_conv_general.h](mlx/backend/metal/kernels/steel/conv/kernels/steel_conv_general.h)

</details>



This page surveys the CUDA kernel implementation layer in MLX (`mlx/backend/cuda/`), detailing elementwise operations, copy/slicing utilities, row/column reductions, normalization layers, random generation, cuBLAS/CUTLASS matrix multiplications, grouped/gather GEMMs, and convolutions.

---

## 1. Elementwise, Copy, and Slicing Utilities

The CUDA backend implements elementwise (unary, binary, ternary), copy, and slicing operations using high-performance kernels with cooperative groups and vectorized loads/stores (`AlignedVector`).

### Binary and Ternary Operations
Binary operations are defined via functor structs inside `mlx/backend/cuda/device/binary_ops.cuh` (e.g., `Add`, `FloorDivide`, `Divide`, `Remainder`, `LogAddExp`, `Maximum`, `Minimum`) [mlx/backend/cuda/device/binary_ops.cuh:9-244](). Ternary operations (such as `Where`) are dispatched using `ternary_op_gpu_inplace` in `mlx/backend/cuda/ternary.cu`, which selects between contiguous vector kernels (`ternary_v`) and general strided kernels (`ternary_g_nd` / `ternary_g`) [mlx/backend/cuda/ternary.cu:19-176]().

```cpp
template <typename Op, typename T, typename IdxT, int N_READS>
__global__ void
ternary_v(const bool* a, const T* b, const T* c, T* out, IdxT size) {
  IdxT index = cg::this_grid().thread_rank();
  // Vectorized loads and operation application
  ...
}
```
*Sources: [mlx/backend/cuda/device/binary_ops.cuh:1-244](), [mlx/backend/cuda/ternary.cu:18-136]()*

### Copy and Slicing Utilities
General array copying and slicing are handled in `mlx/backend/cuda/copy/copy_general_input.cu`. The kernel dispatch logic inspects strides and dimensions:
- **Column-to-Row Contiguous Specialization**: Uses `copy_col_row` with shared memory tiling (`TILE_SIZE = 16`) to efficiently transpose and copy matrices [mlx/backend/cuda/copy/copy_general_input.cu:81-126]().
- **General ND Copy**: Uses `copy_g_nd` and `copy_g` with configurable work-per-thread factors (`N_READS = 1`, `4`, or `8`) [mlx/backend/cuda/copy/copy_general_input.cu:14-79]().

```
+-------------------------------------------------------------+
|               copy_general_input(...)                       |
+-------------------------------------------------------------+
       |                                   |
       v (ndim == 2, col->row)             v (general ND strides)
+---------------------------+     +---------------------------+
| cu::copy_col_row          |     | cu::copy_g_nd             |
| (Shared memory tiling)    |     | (Vectorized element loads)|
+---------------------------+     +---------------------------+
```
*Diagram: Natural Language Space to Code Entity Space mapping for Copy Operations.*
*Sources: [mlx/backend/cuda/copy/copy_general_input.cu:1-165]()*

---

## 2. Reductions, Normalization, Sort and Scan

### Reductions
Reductions are split into row reductions [mlx/backend/cuda/reduce/row_reduce.cu:1-366]() and column reductions [mlx/backend/cuda/reduce/col_reduce.cu:1-502]().
- **Column Reductions**: `ColReduceArgs` computes stride patterns and non-column reductions [mlx/backend/cuda/reduce/col_reduce.cu:19-84](). `col_reduce_looped` iterates through blocks utilizing `cub::LoadDirectBlockedVectorized` and warp-level cooperative group reductions [mlx/backend/cuda/reduce/col_reduce.cu:86-203]().
- **Row Reductions**: `RowReduceArgs` prepares access strides across non-row dimensions [mlx/backend/cuda/reduce/row_reduce.cu:17-81](). `row_reduce_simple` and `row_reduce_looped` accumulate contiguous row vectors into shared memory arrays [mlx/backend/cuda/reduce/row_reduce.cu:83-219]().

### Normalization Kernels
Normalization primitives (RMSNorm and LayerNorm) are optimized for neural network training and inference:
- **RMSNorm**: Implemented in `mlx/backend/cuda/rms_norm.cu`. Uses `BlockBroadcastReduce` for warp/block-wide sum reductions [mlx/backend/cuda/rms_norm.cu:27-53]() and provides `rms_norm_small`, `rms_norm`, and backward `rms_norm_vjp_small_fallback` kernels [mlx/backend/cuda/rms_norm.cu:61-193]().
- **LayerNorm**: Implemented in `mlx/backend/cuda/layer_norm.cu`. Computes mean and variance in two passes over shared memory, utilizing `BlockBroadcastReduce` with `float3` accumulators for vector-Jacobian products in `layer_norm_vjp` [mlx/backend/cuda/layer_norm.cu:25-205]().

```
+-----------------------------------------------------------------+
|                    Normalization Kernels                        |
+-----------------------------------------------------------------+
       |                                   |
       v                                   v
+---------------------------+     +-------------------------------+
| cu::rms_norm              |     | cu::layer_norm                |
| (rms_norm_small,          |     | (layer_norm,                  |
|  rms_norm_vjp_fallback)   |     |  layer_norm_vjp)              |
+---------------------------+     +-------------------------------+
```
*Diagram: Normalization Code Entities.*
*Sources: [mlx/backend/cuda/reduce/col_reduce.cu:1-203](), [mlx/backend/cuda/reduce/row_reduce.cu:1-219](), [mlx/backend/cuda/rms_norm.cu:1-193](), [mlx/backend/cuda/layer_norm.cu:1-205]()*

---

## 3. cuBLAS and CUTLASS GEMMs

Matrix multiplication is the primary compute-intensive workload in MLX. The backend dispatches GEMMs using `Matmul::eval_gpu` [mlx/backend/cuda/matmul.cpp:143-172]() and `BlockMaskedMM::eval_gpu` [mlx/backend/cuda/matmul.cpp:174-240]().

### GEMM Dispatch and `CublasGemm`
The helper function `gemm_and_bias` collapses batch dimensions, checks for transpose flags using `check_transpose`, and decides whether to invoke specialized matrix-vector products (`gemv`) or general matrix multiplications (`CublasGemm`) [mlx/backend/cuda/matmul.cpp:67-139]().

```cpp
// mlx/backend/cuda/matmul.cpp
CublasGemm gemm(
    encoder.device(),
    a.dtype(),
    a_transposed,
    M,
    K,
    lda,
    b_transposed,
    K,
    N,
    ldb,
    batch_shape.back(),
    a_batch_strides.back(),
    b_batch_strides.back());
```

`CublasGemm` wraps `cublasLt` execution descriptors, managing layout creation, compute type selection (`dtype_to_compute_type`), pointer modes (`CUBLASLT_POINTER_MODE_HOST`), and bias epilogue injection [mlx/backend/cuda/gemms/cublas_gemm.cpp:15-236]().

### GEMV Operations
When reduction dimensions fit vector-matrix constraints (`can_use_gemv`), MLX bypasses cuBLAS and dispatches custom batched or gathered GEMV kernels in `mlx/backend/cuda/gemms/gemv.cu`:
- `gemv_single`: Single matrix-vector product [mlx/backend/cuda/gemms/gemv.cu:86-90]().
- `gemv_batched`: Batched matrix-vector multiplication with grid indexing across `y` and `z` dimensions [mlx/backend/cuda/gemms/gemv.cu:93-118]().
- `gemv_gather`: Gathers row/vector indices dynamically during batched evaluation [mlx/backend/cuda/gemms/gemv.cu:120-185]().

```
+-------------------------------------------------------------+
|                      Matmul::eval_gpu                       |
+-------------------------------------------------------------+
                             |
                             v
+-------------------------------------------------------------+
|                    gemm_and_bias(...)                       |
+-------------------------------------------------------------+
           |                                     |
           v (can_use_gemv == true)              v (General GEMM)
+-----------------------+               +---------------------+
| cu::gemv              |               | CublasGemm          |
| (gemv_single,         |               | (cublasLtMatmul)    |
|  gemv_batched,        |               +---------------------+
|  gemv_gather)         |
+-----------------------+
```
*Diagram: GEMM Dispatch Architecture in Code Space.*
*Sources: [mlx/backend/cuda/matmul.cpp:67-172](), [mlx/backend/cuda/gemms/cublas_gemm.cpp:35-236](), [mlx/backend/cuda/gemms/gemv.cu:55-189]()*

---

## 4. Grouped, Gather GEMMs, and Convolutions

### Grouped and Gather GEMMs
- **Grouped GEMM**: Supports independent matrix multiplications executed concurrently across grouped problem sizes (`grouped_gemm.h`, `grouped_gemm_unaligned.cu`).
- **Gather GEMM**: Optimizes sparse/batched embedding or mixture-of-experts (MoE) operations by gathering slices directly into GEMM inputs (`gather_gemm.h`).

### Convolutions
Convolutions are implemented via GEMM-based transformations (`gemm_conv.cu` and `gemm_grouped_conv.cu`), converting multi-channel sliding window image patches into explicit matrix columns (im2col formulation) before dispatching to `CublasGemm`.

| Kernel Category | Primary Code Files | Key Functions / Classes |
| :--- | :--- | :--- |
| **Elementwise / Ternary** | `mlx/backend/cuda/ternary.cu` | `ternary_v`, `ternary_g_nd`, `ternary_op_gpu_inplace` |
| **Copy & Slicing** | `mlx/backend/cuda/copy/copy_general_input.cu` | `copy_general_input`, `copy_col_row`, `copy_g_nd` |
| **Reductions** | `mlx/backend/cuda/reduce/col_reduce.cu`, `row_reduce.cu` | `ColReduceArgs`, `col_reduce_looped`, `RowReduceArgs`, `row_reduce_simple` |
| **Normalization** | `mlx/backend/cuda/rms_norm.cu`, `layer_norm.cu` | `BlockBroadcastReduce`, `rms_norm`, `layer_norm_vjp` |
| **GEMM / GEMV** | `mlx/backend/cuda/matmul.cpp`, `gemms/cublas_gemm.cpp`, `gemms/gemv.cu` | `Matmul::eval_gpu`, `CublasGemm`, `gemv`, `gemv_batched` |

*Sources: [mlx/backend/cuda/matmul.cpp:1-240](), [mlx/backend/cuda/ternary.cu:1-200](), [mlx/backend/cuda/copy/copy_general_input.cu:1-165](), [mlx/backend/cuda/reduce/col_reduce.cu:1-110](), [mlx/backend/cuda/reduce/row_reduce.cu:1-100](), [mlx/backend/cuda/rms_norm.cu:1-130](), [mlx/backend/cuda/layer_norm.cu:1-120](), [mlx/backend/cuda/gemms/cublas_gemm.cpp:35-139](), [mlx/backend/cuda/gemms/gemv.cu:55-189]()*

---

# Page: CPU Backend and Common Utilities

# CPU Backend and Network Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/common/binary.h](mlx/backend/common/binary.h)
- [mlx/backend/common/common.cpp](mlx/backend/common/common.cpp)
- [mlx/backend/common/copy.h](mlx/backend/common/copy.h)
- [mlx/backend/common/load.cpp](mlx/backend/common/load.cpp)
- [mlx/backend/common/ternary.h](mlx/backend/common/ternary.h)
- [mlx/backend/common/unary.h](mlx/backend/common/unary.h)
- [mlx/backend/cpu/arg_reduce.cpp](mlx/backend/cpu/arg_reduce.cpp)
- [mlx/backend/cpu/binary.cpp](mlx/backend/cpu/binary.cpp)
- [mlx/backend/cpu/binary.h](mlx/backend/cpu/binary.h)
- [mlx/backend/cpu/binary_ops.h](mlx/backend/cpu/binary_ops.h)
- [mlx/backend/cpu/binary_two.h](mlx/backend/cpu/binary_two.h)
- [mlx/backend/cpu/cholesky.cpp](mlx/backend/cpu/cholesky.cpp)
- [mlx/backend/cpu/conv.cpp](mlx/backend/cpu/conv.cpp)
- [mlx/backend/cpu/copy.cpp](mlx/backend/cpu/copy.cpp)
- [mlx/backend/cpu/copy.h](mlx/backend/cpu/copy.h)
- [mlx/backend/cpu/eig.cpp](mlx/backend/cpu/eig.cpp)
- [mlx/backend/cpu/eigh.cpp](mlx/backend/cpu/eigh.cpp)
- [mlx/backend/cpu/encoder.cpp](mlx/backend/cpu/encoder.cpp)
- [mlx/backend/cpu/encoder.h](mlx/backend/cpu/encoder.h)
- [mlx/backend/cpu/eval.cpp](mlx/backend/cpu/eval.cpp)
- [mlx/backend/cpu/eval.h](mlx/backend/cpu/eval.h)
- [mlx/backend/cpu/indexing.cpp](mlx/backend/cpu/indexing.cpp)
- [mlx/backend/cpu/inverse.cpp](mlx/backend/cpu/inverse.cpp)
- [mlx/backend/cpu/lapack.h](mlx/backend/cpu/lapack.h)
- [mlx/backend/cpu/logsumexp.cpp](mlx/backend/cpu/logsumexp.cpp)
- [mlx/backend/cpu/luf.cpp](mlx/backend/cpu/luf.cpp)
- [mlx/backend/cpu/masked_mm.cpp](mlx/backend/cpu/masked_mm.cpp)
- [mlx/backend/cpu/matmul.cpp](mlx/backend/cpu/matmul.cpp)
- [mlx/backend/cpu/primitives.cpp](mlx/backend/cpu/primitives.cpp)
- [mlx/backend/cpu/qrf.cpp](mlx/backend/cpu/qrf.cpp)
- [mlx/backend/cpu/scan.cpp](mlx/backend/cpu/scan.cpp)
- [mlx/backend/cpu/select.cpp](mlx/backend/cpu/select.cpp)
- [mlx/backend/cpu/simd/accelerate_fp16_simd.h](mlx/backend/cpu/simd/accelerate_fp16_simd.h)
- [mlx/backend/cpu/simd/accelerate_simd.h](mlx/backend/cpu/simd/accelerate_simd.h)
- [mlx/backend/cpu/simd/base_simd.h](mlx/backend/cpu/simd/base_simd.h)
- [mlx/backend/cpu/softmax.cpp](mlx/backend/cpu/softmax.cpp)
- [mlx/backend/cpu/sort.cpp](mlx/backend/cpu/sort.cpp)
- [mlx/backend/cpu/svd.cpp](mlx/backend/cpu/svd.cpp)
- [mlx/backend/cpu/unary.cpp](mlx/backend/cpu/unary.cpp)
- [mlx/backend/cpu/unary.h](mlx/backend/cpu/unary.h)
- [mlx/backend/cuda/arg_reduce.cu](mlx/backend/cuda/arg_reduce.cu)
- [mlx/backend/cuda/device/utils.cuh](mlx/backend/cuda/device/utils.cuh)
- [mlx/backend/cuda/scan.cu](mlx/backend/cuda/scan.cu)
- [mlx/backend/cuda/sort.cu](mlx/backend/cuda/sort.cu)
- [mlx/backend/metal/kernels/arg_reduce.metal](mlx/backend/metal/kernels/arg_reduce.metal)
- [mlx/stream.cpp](mlx/stream.cpp)
- [mlx/types/complex.h](mlx/types/complex.h)
- [mlx/types/half_types.h](mlx/types/half_types.h)
- [python/src/buffer.h](python/src/buffer.h)
- [tests/arg_reduce_tests.cpp](tests/arg_reduce_tests.cpp)

</details>



The CPU backend provides execution of MLX primitives on CPU hardware across different platforms, leveraging vectorized operations, hardware SIMD instructions (via ARM NEON / Apple Accelerate or standard C++), and optimized BLAS/LAPACK libraries. Beyond CPU-specific implementations, MLX maintains a collection of common backend utilities shared across all backends (`mlx/backend/common/`) that handle shape manipulation, stride calculations, grid dimension computations, and memory operations foundational to the framework.

---

## 1. Overview and Backend Architecture

The CPU backend integrates into MLX's execution engine via the `Primitive::eval_cpu` virtual method override. When expressions are evaluated on a CPU stream, operations are dispatched through command encoders to worker routines or threaded execution contexts.

### Backend Relationship Diagram

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        CPUBackend["mlx/backend/cpu/"]
        CommonUtils["mlx/backend/common/"]
        SimdLayer["mlx/backend/cpu/simd/"]
        BufferInterop["python/src/buffer.h"]
    end
    
    subgraph "Execution Pipeline"
        EvalCPU["Primitive::eval_cpu"]
        Encoder["cpu::get_command_encoder"]
        Dispatch["encoder.dispatch"]
    end
    
    CPUBackend --> SimdLayer
    CPUBackend --> CommonUtils
    CPUBackend --> EvalCPU
    EvalCPU --> Encoder
    Encoder --> Dispatch
    CommonUtils --> CPUBackend
    
    style CPUBackend fill:none
    style CommonUtils fill:none
```

Sources: [mlx/backend/cpu/binary.cpp:19-24](), [mlx/backend/cpu/indexing.cpp:137-145](), [mlx/backend/common/common.cpp:11-46]()

---

## 2. CPU SIMD Abstraction Layer

To maximize throughput on CPU hardware, MLX implements a lightweight SIMD abstraction layer under `mlx/backend/cpu/simd/`. This layer abstracts compiler intrinsics and vector register widths across platforms.

### SIMD Base and Accelerate Implementations

- **`Simd<T, N>` Struct**: Defines a vector type of width `N` for type `T` [mlx/backend/cpu/simd/base_simd.h:20-21](). For scalar fallback ($N=1$), it wraps a single value [mlx/backend/cpu/simd/base_simd.h:27-43]().
- **Accelerate Integration**: On Apple Silicon, `mlx/backend/cpu/simd/accelerate_simd.h` maps `Simd` directly to Apple's vector math types (`asd::Vector`) and ARM NEON intrinsics [mlx/backend/cpu/simd/accelerate_simd.h:30-82]().
- **Memory Operations**: `simd::load` and `simd::store` handle loading vectors from memory and writing them back with invariant enforcement (such as clamping boolean values to `0` or `1`) [mlx/backend/cpu/simd/base_simd.h:46-58]().

### SIMD Structure Diagram

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        BaseSimd["mlx/backend/cpu/simd/base_simd.h"]
        AccelSimd["mlx/backend/cpu/simd/accelerate_simd.h"]
        SimdStruct["Simd<T, N>"]
        SimdLoad["simd::load<T, N>"]
        SimdStore["simd::store"]
    end
    
    BaseSimd --> SimdStruct
    AccelSimd --> SimdStruct
    SimdStruct --> SimdLoad
    SimdStruct --> SimdStore
    
    style SimdStruct fill:none
    style SimdLoad fill:none
```

Sources: [mlx/backend/cpu/simd/base_simd.h:19-58](), [mlx/backend/cpu/simd/accelerate_simd.h:55-82]()

---

## 3. Binary Operations and CPU Execution Pipeline

Binary operations in the CPU backend utilize specialized dispatch functors depending on whether operands are scalar or vector structures.

### Vector-Scalar and Vector-Vector Kernels

The file `mlx/backend/cpu/binary.h` defines high-performance templates for applying binary operations over memory buffers:
- **`VectorScalar<Op>`**: Applies an operation where the left operand is a vector buffer and the right operand is a broadcasted scalar [mlx/backend/cpu/binary.h:17-34]().
- **`ScalarVector<Op>`**: Applies an operation where the left operand is a scalar and the right operand is a vector buffer [mlx/backend/cpu/binary.h:36-54]().
- **`VectorVector<Op>`**: Applies an elementwise operation across two vector buffers using SIMD loads and stores [mlx/backend/cpu/binary.h:56-75]().
- **`binary_op`**: Coordinates collapsing contiguous dimensions and routing to appropriate contiguous or strided execution routines [mlx/backend/cpu/binary.h:154-229]().

Sources: [mlx/backend/cpu/binary.h:17-75](), [mlx/backend/cpu/binary.h:154-229](), [mlx/backend/cpu/binary.cpp:19-24]()

---

## 4. Sorting, Scanning, and Indexing Operations

Complex array transformations are implemented in dedicated translation units under `mlx/backend/cpu/`.

### Sorting and Argsort
- **`StridedIterator<T>`**: Implements a random-access iterator supporting arbitrary memory strides along a given axis [mlx/backend/cpu/sort.cpp:31-117]().
- **`sort<T>`**: Employs `std::stable_sort` over `StridedIterator` ranges with NaN-aware comparisons (placing NaNs at the end) [mlx/backend/cpu/sort.cpp:119-152]().
- **`argsort<T>`**: Initializes index vectors via `std::iota` and sorts index references based on underlying element values [mlx/backend/cpu/sort.cpp:154-219]().

### Gather and Scatter Indexing
- **`gather<T, IdxT>`**: Extracts slices or indexed elements from a source array into an output buffer, checking whether slices are contiguous to optimize with `std::copy` [mlx/backend/cpu/indexing.cpp:63-122]().
- **`Gather::eval_cpu`**: Allocates output memory, registers input/output arrays with the command encoder, and dispatches the appropriate type-dispatched gather kernel [mlx/backend/cpu/indexing.cpp:137-191]().

### Scan Operations
- **`contiguous_scan` / `strided_scan`**: Perform inclusive or exclusive prefix scans (such as cumulative sum or product) along an axis for contiguous and strided memory layouts [mlx/backend/cpu/scan.cpp:17-154]().

Sources: [mlx/backend/cpu/sort.cpp:31-219](), [mlx/backend/cpu/indexing.cpp:63-191](), [mlx/backend/cpu/scan.cpp:17-192]()

---

## 5. Matrix Multiplication and LAPACK Linear Algebra

### Matrix Multiplication
Matrix multiplication on the CPU is handled through `matmul_general`, which checks transposition flags, handles type promotion, and dispatches optimized routines (such as BLAS `gemm` wrappers or vectorized fallback loops).

### LAPACK-Based Linear Algebra
For factorizations and decompositions (like SVD, LU, QR, and Cholesky), MLX invokes LAPACK routines.
- **`SVDWork<T>`**: Manages workspace allocation and queries optimal workspace sizes via `gesdd<T>` [mlx/backend/cpu/svd.cpp:17-98]().
- **Complex SVD Support**: Handles complex data types (`std::complex<float>`) by configuring real-work buffers (`lrwork`) and calling LAPACK's divide-and-conquer SVD driver [mlx/backend/cpu/svd.cpp:100-188]().

Sources: [mlx/backend/cpu/svd.cpp:17-188](), [mlx/backend/cpu/matmul.cpp:69-132]()

---

## 6. Shared Common Backend Utilities

Utilities in `mlx/backend/common/` provide layout analysis, shape transformation, and buffer management shared across all backend engines.

- **`AsStrided::eval`**: Validates contiguity flags, computes boundary offsets for negative strides, and updates output shared buffers [mlx/backend/common/common.cpp:11-46]().
- **`prepare_reshape`**: Determines whether a reshape operation can be performed via a zero-copy shared buffer or requires an explicit data copy [mlx/backend/common/common.cpp:109-144]().
- **`Split::eval`**: Computes slice offsets and updates contiguity flags when splitting arrays along an axis [mlx/backend/common/common.cpp:162-212]().

Sources: [mlx/backend/common/common.cpp:11-46](), [mlx/backend/common/common.cpp:109-144](), [mlx/backend/common/common.cpp:162-212]()

---

## 7. Python Buffer Interoperability

MLX arrays expose standard Python buffer protocols to enable zero-copy data exchange with external libraries like NumPy and PyTorch.

- **Format Mapping**: `python/src/buffer.h` maps MLX data types to Python struct format strings (e.g., `bool_` maps to `?`, `float32` maps to `f`, `complex64` maps to `Zf`) [python/src/buffer.h:20-57]().
- **Buffer Export**: The `getbuffer` handler ensures underlying lazy arrays are evaluated (`a.eval()`) before exporting memory pointers to Python consumers [python/src/buffer.h:87-120]().

Sources: [python/src/buffer.h:20-57](), [python/src/buffer.h:87-120]()

---

# Page: Fast Operations and Custom Kernels

# Fast Operations and Custom Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/python/rope_bench.py](benchmarks/python/rope_bench.py)
- [docs/src/python/fast.rst](docs/src/python/fast.rst)
- [mlx/backend/cuda/cross_entropy.cu](mlx/backend/cuda/cross_entropy.cu)
- [mlx/backend/metal/kernels/rope.metal](mlx/backend/metal/kernels/rope.metal)
- [mlx/backend/metal/rope.cpp](mlx/backend/metal/rope.cpp)
- [mlx/backend/no_cpu/primitives.cpp](mlx/backend/no_cpu/primitives.cpp)
- [mlx/backend/no_gpu/primitives.cpp](mlx/backend/no_gpu/primitives.cpp)
- [mlx/fast.cpp](mlx/fast.cpp)
- [mlx/fast.h](mlx/fast.h)
- [mlx/fast_primitives.h](mlx/fast_primitives.h)
- [python/src/fast.cpp](python/src/fast.cpp)
- [python/tests/test_fast.py](python/tests/test_fast.py)

</details>



This page documents the `mlx.fast` namespace (`mlx::core::fast`), which provides highly optimized implementations of performance-critical neural network operations—such as normalization, attention, and positional encodings—alongside APIs for defining custom Metal and CUDA kernels. 

For foundational information on the primitive system and backend dispatch, see [Primitives System and Backend Dispatch](#2.3). For backend-specific kernel implementations, see [Metal Backend](#4.2) and [CUDA Backend](#4.3).

---

## 5.1 Overview and Custom Primitive System

The `mlx.fast` namespace provides specialized implementations of common operations that benefit from fused GPU kernels and custom gradient rules. These operations are built on top of the `Custom` primitive base class (`[mlx/fast_primitives.h:14-38]()`), which manages fallback execution and automatic differentiation transforms.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Custom["Custom<br/>([mlx/fast_primitives.h:14-38]())"]
        RMSNorm["RMSNorm<br/>([mlx/fast_primitives.h:40-73]())"]
        LayerNorm["LayerNorm<br/>([mlx/fast_primitives.h:161-193]())"]
        RoPE["RoPE<br/>([mlx/fast_primitives.h:220-234]())"]
        SDPA["ScaledDotProductAttention<br/>([mlx/fast_primitives.h]())"]
        CustomKernel["CustomKernel<br/>([mlx/fast_primitives.h]())"]
    end

    subgraph "Mechanism"
        Fallback["fallback_<br/>std::function"]
        UseFallback["use_fallback()<br/>static method"]
        VJP["vjp()<br/>custom gradient"]
    end

    Custom --> RMSNorm
    Custom --> LayerNorm
    Custom --> RoPE
    Custom --> SDPA
    Custom --> CustomKernel
    Custom --> Fallback
    Custom --> UseFallback
    Custom --> VJP

    style Custom fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Figure 5.1:** Custom Primitive Architecture bridging base class definitions to derived fast operations.

When an operation is invoked via `mlx.fast`, it checks whether a specialized hardware implementation is available using static methods like `use_fallback()` (`[mlx/fast_primitives.h:48]()). If hardware support is absent or conditions are met, it executes a pure-MLX `fallback_` function (`[mlx/fast_primitives.h:37]()); otherwise, it dispatches directly to optimized GPU routines.

For details, see [Overview and Custom Primitive System](#5.1).

**Sources:** `[mlx/fast.cpp:11-51]()`, `[mlx/fast_primitives.h:13-38]()`, `[python/src/fast.cpp:117-120]()`

---

## 5.2 Normalization Operations

Normalization routines such as Root Mean Square Normalization (`rms_norm`), Layer Normalization (`layer_norm`), and fused `cross_entropy` are implemented in `mlx.fast` to avoid multiple memory round-trips by fusing statistical reductions and scaling steps into single kernels.

```mermaid
graph LR
    subgraph "Code Entity Space"
        RMS["mlx::core::fast::rms_norm<br/>([mlx/fast.cpp:53-121]())"]
        LN["mlx::core::fast::layer_norm<br/>([mlx/fast.cpp]()"]
        CE["mlx::core::fast::cross_entropy<br/>([mlx/fast.cpp:190]())"]
        RMSVJP["mlx::core::fast::RMSNormVJP<br/>([mlx/fast_primitives.h:75-98]())"]
    end

    subgraph "GPU Kernels"
        MetalRMS["RMSNorm::eval_gpu<br/>([mlx/fast_primitives.h:54]())"]
        CudaCE["CrossEntropy::eval_gpu<br/>([mlx/backend/cuda/cross_entropy.cu:133]())"]
    end

    RMS --> RMSVJP
    RMS --> MetalRMS
    CE --> CudaCE

    style RMS fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Figure 5.2:** Normalization operations and their associated VJP primitives and GPU evaluation routines.

These layers provide custom vector-Jacobian product primitives (`RMSNormVJP`, `LayerNormVJP`, `CrossEntropyVJP`) that compute backward gradients analytically or via specialized kernel routines rather than tracing through decomposed primitive graphs.

For details, see [Normalization Operations](#5.2).

**Sources:** `[mlx/fast.cpp:53-365]`, `[mlx/fast_primitives.h:39-218]`, `[python/src/fast.cpp:121-175]`, `[mlx/backend/cuda/cross_entropy.cu:28-90]`

---

## 5.3 Scaled Dot-Product Attention

The `scaled_dot_product_attention` function (`[mlx/fast.h:52-61]()`) computes multi-head attention:
$$\text{O} = \text{softmax}\left(\frac{Q K^T}{\sqrt{d_k}} + \text{mask}\right)V$$

```mermaid
graph TB
    subgraph "Code Entity Space"
        SDPA["mlx::core::fast::scaled_dot_product_attention<br/>([mlx/fast.h:52-61]())"]
        SDPAClass["ScaledDotProductAttention<br/>([mlx/fast_primitives.h]()"]
        SDPAVJP["ScaledDotProductAttentionVJP<br/>([mlx/fast_primitives.h]()"]
    end

    subgraph "Dispatch Logic"
        CheckTrain["Training Mode / Masking<br/>-> Fallback Path"]
        VectorKernel["Vector Attention (T_q <= 8)<br/>sdpa_vector"]
        FullKernel["Full Self Attention<br/>sdpa_full_self_attention_metal"]
    end

    SDPA --> SDPAClass
    SDPAClass --> CheckTrain
    SDPAClass --> VectorKernel
    SDPAClass --> FullKernel
    SDPAClass --> SDPAVJP

    style SDPA fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Figure 5.3:** SDPA dispatch hierarchy selecting between vector, full, and fallback paths based on sequence dimensions and training state.

Kernel selection depends on query sequence length (`T_q`), grouped-query attention (GQA) factors, mask types, and whether gradient tracking is active.

For details, see [Scaled Dot-Product Attention](#5.3).

**Sources:** `[mlx/fast.h:52-61]`, `[mlx/backend/no_gpu/primitives.cpp:26-53]`, `[python/src/fast.cpp:192-230]`

---

## 5.4 Rotary Positional Encoding

Rotary Positional Encoding (`rope`, `[mlx/fast.h:31-49]()`) applies rotary transformations to query and key tensors for transformer models.

```mermaid
graph LR
    subgraph "Code Entity Space"
        RoPEAPI["mlx::core::fast::rope<br/>([mlx/fast.h:31-49]())"]
        RoPEClass["mlx::core::fast::RoPE<br/>([mlx/fast_primitives.h:220-234]())"]
        MetalRoPE["RoPE::eval_gpu<br/>([mlx/backend/metal/rope.cpp:14-164]())"]
    end

    subgraph "Kernel Variants"
        Single["rope_single / rope_single_freqs<br/>([mlx/backend/metal/kernels/rope.metal:55-82]())"]
        Batch["rope / rope_freqs<br/>([mlx/backend/metal/kernels/rope.metal:155-210]())"]
    end

    RoPEAPI --> RoPEClass
    RoPEClass --> MetalRoPE
    MetalRoPE --> Single
    MetalRoPE --> Batch

    style RoPEAPI fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Figure 5.4:** Rotary Positional Encoding execution flow from Python/C++ API to Metal kernel variants.

The implementation handles both traditional interleaved layouts (`traditional=true`) and contiguous half-split layouts (`traditional=false`), optimizing single-token inference (`T=1`) and full-sequence tensor shapes across Metal and CUDA backends.

For details, see [Rotary Positional Encoding](#5.4).

**Sources:** `[mlx/fast.h:31-49]`, `[mlx/backend/metal/rope.cpp:1-166]`, `[mlx/backend/metal/kernels/rope.metal:1-212]`, `[python/tests/test_fast.py:11-50]`

---

## 5.5 User-Defined Custom Kernels

MLX provides APIs to define and JIT-compile custom GPU kernels directly from Python or C++ via `metal_kernel` (`[mlx/fast.h:77-85]()`) and `cuda_kernel` (`[mlx/fast.h:87-94]()`).

```mermaid
graph TB
    subgraph "Code Entity Space"
        MKAPI["mlx::core::fast::metal_kernel<br/>([mlx/fast.h:77-85]())"]
        CKAPI["mlx::core::fast::cuda_kernel<br/>([mlx/fast.h:87-94]())"]
        PreCK["mlx::core::fast::precompiled_cuda_kernel<br/>([mlx/fast.h:96-108]())"]
        PyFunc["PyCustomKernelFunction<br/>([python/src/fast.cpp:22-76]())"]
    end

    subgraph "Execution Pipeline"
        ParseArgs["Template Argument Parsing<br/>(Dtype, int, bool)"]
        JIT["JIT Compilation & Caching"]
        Dispatch["Grid & Threadgroup Dispatch"]
    end

    MKAPI --> PyFunc
    CKAPI --> PyFunc
    PyFunc --> ParseArgs
    ParseArgs --> JIT
    JIT --> Dispatch

    style MKAPI fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Figure 5.5:** Custom kernel pipeline for runtime signature generation, template parsing, and compilation.

These functions automatically parse input/output buffer bindings, handle template arguments (`TemplateArg`, `[mlx/fast.h:63]()), and manage execution grids for custom compute shaders.

For details, see [User-Defined Custom Kernels](#5.5).

**Sources:** `[mlx/fast.h:63-109]`, `[python/src/fast.cpp:20-115]`, `[docs/src/python/fast.rst:1-19]`

---

# Page: Overview and Custom Primitive System

# Overview and Custom Primitive System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/python/rope_bench.py](benchmarks/python/rope_bench.py)
- [docs/src/python/fast.rst](docs/src/python/fast.rst)
- [mlx/backend/cuda/cross_entropy.cu](mlx/backend/cuda/cross_entropy.cu)
- [mlx/backend/metal/kernels/rope.metal](mlx/backend/metal/kernels/rope.metal)
- [mlx/backend/metal/rope.cpp](mlx/backend/metal/rope.cpp)
- [mlx/backend/no_cpu/primitives.cpp](mlx/backend/no_cpu/primitives.cpp)
- [mlx/backend/no_gpu/primitives.cpp](mlx/backend/no_gpu/primitives.cpp)
- [mlx/fast.cpp](mlx/fast.cpp)
- [mlx/fast.h](mlx/fast.h)
- [mlx/fast_primitives.h](mlx/fast_primitives.h)
- [python/src/fast.cpp](python/src/fast.cpp)
- [python/tests/test_fast.py](python/tests/test_fast.py)

</details>



This page documents the `mlx.fast` namespace and its custom primitive infrastructure, which provides highly optimized implementations of common machine learning operations with automatic fallback to reference implementations. For specific operations like normalization, attention, and RoPE, see pages [5.2](), [5.3](), and [5.4](). For user-defined custom kernels, see [5.5]().

## Purpose and Scope

The `mlx.fast` module implements performance-critical operations using backend-specific optimizations (Metal for Apple Silicon, CUDA for NVIDIA GPUs) while maintaining correct semantics through a fallback mechanism. All fast operations inherit from a `Custom` base class that provides default implementations for automatic differentiation and vectorization transforms using the fallback function.

Sources: [mlx/fast.h:1-110](), [mlx/fast_primitives.h:10-38]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Python API (mlx.fast)"
        PY_RMS["mx.fast.rms_norm()"]
        PY_LN["mx.fast.layer_norm()"]
        PY_ROPE["mx.fast.rope()"]
        PY_SDPA["mx.fast.scaled_dot_product_attention()"]
        PY_METAL["mx.fast.metal_kernel()"]
        PY_CUDA["mx.fast.cuda_kernel()"]
    end
    
    subgraph "C++ Fast Operations (mlx/fast.cpp)"
        CPP_RMS["rms_norm()"]
        CPP_LN["layer_norm()"]
        CPP_ROPE["rope()"]
        CPP_SDPA["scaled_dot_product_attention()"]
    end
    
    subgraph "Custom Primitive System (mlx/fast_primitives.h)"
        CUSTOM_BASE["Custom (base class)<br/>- fallback_<br/>- vjp/jvp/vmap"]
        RMSNORM["RMSNorm"]
        LAYERNORM["LayerNorm"]
        ROPE["RoPE"]
        SDPA["ScaledDotProductAttention"]
        CUSTOM_KERNEL["CustomKernel"]
    end
    
    subgraph "Backend Dispatch"
        USE_FALLBACK["use_fallback(stream)"]
        EVAL_GPU["eval_gpu()"]
        FALLBACK_EXEC["Execute fallback_()"]
    end
    
    subgraph "Backend Implementations"
        METAL_IMPL["Metal kernels<br/>mlx/backend/metal/"]
        CUDA_IMPL["CUDA kernels<br/>mlx/backend/cuda/"]
        NO_GPU["no_gpu/primitives.cpp<br/>returns true for use_fallback()"]
    end
    
    PY_RMS --> CPP_RMS
    PY_LN --> CPP_LN
    PY_ROPE --> CPP_ROPE
    PY_SDPA --> CPP_SDPA
    
    CPP_RMS --> RMSNORM
    CPP_LN --> LAYERNORM
    CPP_ROPE --> ROPE
    CPP_SDPA --> SDPA
    PY_METAL --> CUSTOM_KERNEL
    PY_CUDA --> CUSTOM_KERNEL
    
    RMSNORM --> CUSTOM_BASE
    LAYERNORM --> CUSTOM_BASE
    ROPE --> CUSTOM_BASE
    SDPA --> CUSTOM_BASE
    
    CUSTOM_BASE --> USE_FALLBACK
    USE_FALLBACK -->|"true"| FALL_EXEC["Execute fallback"]
    USE_FALLBACK -->|"false"| EVAL_GPU
    
    EVAL_GPU --> METAL_IMPL
    EVAL_GPU --> CUDA_IMPL
    NO_GPU -.-> USE_FALLBACK
```

**Diagram: mlx.fast architecture showing the flow from Python API through custom primitives to backend implementations**

Sources: [mlx/fast.h:1-110](), [mlx/fast.cpp:1-121](), [mlx/fast_primitives.h:1-234](), [python/src/fast.cpp:117-198]()

## Custom Base Class

The `Custom` class provides a reusable foundation for fast operations by accepting a fallback function that implements the operation using standard MLX operations. This fallback is used for automatic differentiation transforms and when optimized backend implementations are unavailable.

```mermaid
classDiagram
    class Primitive {
        <<abstract>>
        +eval_cpu()
        +eval_gpu()
        +Stream stream()
    }
    
    class Custom {
        +fallback_: function
        +Custom(stream, fallback)
        +vjp() vector~array~
        +jvp() vector~array~
        +vmap() pair
    }
    
    class RMSNorm {
        -eps_: float
        +use_fallback(stream) bool
        +eval_gpu() void
        +vjp() vector~array~
    }
    
    class LayerNorm {
        -eps_: float
        +use_fallback(stream) bool
        +eval_gpu() void
        +vjp() vector~array~
    }
    
    class RoPE {
        -dims_: int
        -traditional_: bool
        -base_: float
        -scale_: float
        -forward_: bool
        +use_fallback(stream) bool
        +eval_gpu() void
        +vjp() vector~array~
    }
    
    Primitive <|-- Custom
    Custom <|-- RMSNorm
    Custom <|-- LayerNorm
    Custom <|-- RoPE
```

**Diagram: Custom primitive class hierarchy**

The `Custom` base class implements default transform behavior by delegating to the fallback function:

| Transform | Implementation | Source |
|-----------|---------------|---------|
| **vjp** | Calls `mlx::core::vjp(fallback_, primals, cotangents)` and filters results by `argnums` | [mlx/fast.cpp:13-27]() |
| **jvp** | Constructs full tangent list (zeros for non-differentiated inputs) and calls `mlx::core::jvp(fallback_, primals, all_tangents)` | [mlx/fast.cpp:29-43]() |
| **vmap** | Calls `mlx::core::vmap(fallback_, axes)(inputs)` with output axes all set to 0 | [mlx/fast.cpp:45-51]() |

Sources: [mlx/fast_primitives.h:14-38](), [mlx/fast.cpp:13-51]()

## Operation Implementation Pattern

Each fast operation follows a consistent execution pattern across the API and backend boundaries.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "C++ API Function<br/>(e.g., rms_norm)"
    participant Primitive as "Primitive Class<br/>(e.g., RMSNorm)"
    participant Backend as "Backend<br/>(Metal/CUDA/CPU)"
    
    User->>API: Call mx.fast.rms_norm(x, weight, eps)
    API->>API: Validate inputs<br/>(shape, dtype checks)
    API->>API: Build fallback lambda<br/>using standard ops
    API->>Primitive: Check use_fallback(stream)
    
    alt use_fallback() returns false
        API->>Primitive: Create RMSNorm primitive<br/>with fallback
        Primitive->>Backend: Schedule eval_gpu()
        Backend-->>User: Return optimized result
    else use_fallback() returns true
        API->>API: Execute fallback lambda
        API-->>User: Return fallback result
    end
```

**Diagram: Typical execution flow for a fast operation**

### Implementation Components

**1. Public API Function** (in `mlx/fast.cpp`)
The public function validates inputs, constructs a fallback implementation, and creates the primitive if an optimized implementation is available.

Sources: [mlx/fast.cpp:53-121]()

**2. Primitive Class** (in `mlx/fast_primitives.h`)
Each primitive class inherits from `Custom`, stores operation-specific parameters, implements `use_fallback(stream)`, and implements `eval_gpu()`.

Sources: [mlx/fast_primitives.h:40-73]()

**3. Backend Implementation** (in `mlx/backend/metal/` or `mlx/backend/cuda/`)
Backend-specific code implements `eval_gpu()` by launching optimized kernels (e.g., via Metal command encoders or CUDA runtime graph nodes).

Sources: [mlx/backend/metal/rope.cpp:14-164](), [mlx/backend/cuda/cross_entropy.cu:133-175]()

Sources: [mlx/fast.cpp:53-121](), [mlx/fast_primitives.h:40-73](), [mlx/backend/metal/rope.cpp:14-164]()

## Fallback Mechanism

The `use_fallback()` static method determines whether to use the optimized implementation or fall back to standard operations:

| Backend | Behavior | Source |
|---------|----------|--------|
| **Metal** | Returns `false` (use optimized) if stream is GPU | [mlx/backend/metal/rope.cpp:10-12]() |
| **CPU** | Always returns `true` (use fallback) | [mlx/fast_primitives.h:50-53]() (Throws NYI in `eval_cpu`) |

The decision happens at operation creation time in the C++ API function:

```cpp
// From mlx/fast.cpp:113-120
if (!RMSNorm::use_fallback(s)) {
    return array(
        x.shape(),
        out_type,
        std::make_shared<RMSNorm>(s, fallback, eps),
        {astype(x, out_type, s), passed_weight});
}
return fallback({x, passed_weight})[0];
```

Sources: [mlx/fast.cpp:113-120](), [mlx/backend/metal/rope.cpp:10-12](), [mlx/fast_primitives.h:50-53]()

## Fallback Construction

The fallback function is constructed using standard MLX operations, ensuring correct semantics. For example, the `rms_norm` fallback:

```cpp
// From mlx/fast.cpp:90-108
auto fallback = [has_weight, eps, out_type, s](const std::vector<array>& inputs) {
    auto x = astype(inputs[0], float32, s);
    x = multiply(
        x,
        rsqrt(
            add(mean(square(x, s), -1, /* keepdims */ true, s),
                array(eps, float32),
                s),
            s),
        s);
    x = astype(x, out_type, s);
    
    if (has_weight) {
        x = multiply(x, inputs[1], s);
    }
    
    return std::vector<array>{x};
};
```

This fallback converts input to `float32`, calculates the variance and inverse square root using core primitives, casts back, and scales by weight if present.

Sources: [mlx/fast.cpp:90-108]()

## Custom VJP Implementations

Some operations override the default `vjp()` method to provide optimized gradient implementations. For example, `RMSNorm` creates a separate `RMSNormVJP` primitive.

```mermaid
graph LR
    Forward["RMSNorm Forward<br/>inputs: x, weight<br/>output: normalized"]
    VJP["RMSNorm.vjp()"]
    VJPPrim["RMSNormVJP primitive<br/>inputs: x, weight, cotangent<br/>outputs: grad_x, grad_weight"]
    
    Forward -->|"During gradient"| VJP
    VJP -->|"Creates"| VJPPrim
    VJPPrim -->|"Specialized<br/>backward kernel"| Backend["eval_gpu()"]
```

**Diagram: Custom VJP implementation using a dedicated backward primitive**

The VJP implementation constructs a fallback for gradient computation, instantiates the VJP primitive, and returns filtered gradients corresponding to `argnums`.

Sources: [mlx/fast.cpp:123-178]()

## Equivalence Checking and Caching

Custom primitives implement `is_equivalent()` to enable graph optimization, common subexpression elimination, and kernel caching. Two primitives are equivalent if they share the same parameters (such as `eps_` or flags).

```cpp
// From mlx/fast.cpp:180-183
bool RMSNorm::is_equivalent(const Primitive& other) const {
  const RMSNorm& a_other = static_cast<const RMSNorm&>(other);
  return eps_ == a_other.eps_;
}
```

Sources: [mlx/fast.cpp:180-188](), [mlx/fast_primitives.h:63-65]()

## Custom Kernel Infrastructure

The `mlx.fast` namespace provides infrastructure for user-defined Metal and CUDA kernels via `metal_kernel` and `cuda_kernel` functions, returning a `CustomKernelFunction`.

```cpp
// From mlx/fast.h:66-75
using CustomKernelFunction = std::function<std::vector<array>(
    const std::vector<array>&,
    const std::vector<Shape>&,
    const std::vector<Dtype>&,
    std::tuple<int, int, int>,
    std::tuple<int, int, int>,
    std::vector<std::pair<std::string, TemplateArg>>,
    std::optional<float>,
    bool,
    StreamOrDevice)>;
```

Key features:
- **JIT Compilation**: Compiles user-provided source strings at runtime into executable pipelines.
- **Template Arguments**: Supports `int`, `bool`, and `Dtype` as template parameters mapped via `TemplateArg`.
- **Python Integration**: Handled through `PyCustomKernelFunction` bindings in `python/src/fast.cpp`.

Sources: [mlx/fast.h:66-108](), [python/src/fast.cpp:22-76]()

---

# Page: Normalization Operations

# Normalization Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/python/layer_norm_bench.py](benchmarks/python/layer_norm_bench.py)
- [benchmarks/python/rms_norm_bench.py](benchmarks/python/rms_norm_bench.py)
- [mlx/backend/cuda/layer_norm.cu](mlx/backend/cuda/layer_norm.cu)
- [mlx/backend/cuda/logsumexp.cu](mlx/backend/cuda/logsumexp.cu)
- [mlx/backend/cuda/random.cu](mlx/backend/cuda/random.cu)
- [mlx/backend/cuda/reduce/all_reduce.cu](mlx/backend/cuda/reduce/all_reduce.cu)
- [mlx/backend/cuda/reduce/col_reduce.cu](mlx/backend/cuda/reduce/col_reduce.cu)
- [mlx/backend/cuda/reduce/reduce_utils.cuh](mlx/backend/cuda/reduce/reduce_utils.cuh)
- [mlx/backend/cuda/reduce/row_reduce.cu](mlx/backend/cuda/reduce/row_reduce.cu)
- [mlx/backend/cuda/rms_norm.cu](mlx/backend/cuda/rms_norm.cu)
- [mlx/backend/cuda/rope.cu](mlx/backend/cuda/rope.cu)
- [mlx/backend/cuda/softmax.cu](mlx/backend/cuda/softmax.cu)
- [mlx/backend/metal/kernels/layer_norm.metal](mlx/backend/metal/kernels/layer_norm.metal)
- [mlx/backend/metal/kernels/logsumexp.h](mlx/backend/metal/kernels/logsumexp.h)
- [mlx/backend/metal/kernels/random.metal](mlx/backend/metal/kernels/random.metal)
- [mlx/backend/metal/kernels/rms_norm.metal](mlx/backend/metal/kernels/rms_norm.metal)
- [mlx/backend/metal/kernels/softmax.h](mlx/backend/metal/kernels/softmax.h)

</details>



This page documents the normalization operations provided in the `mlx.fast` namespace, specifically RMS normalization (`rms_norm`), Layer normalization (`layer_norm`), and related numerically stable reduction kernels such as Softmax and Logsumexp. These operations are implemented as custom primitives with highly optimized GPU kernels across Metal and CUDA backends.

## Overview

MLX provides optimized normalization and activation functions designed for high-throughput deep learning workloads:

| Operation | Function | Purpose |
|-----------|----------|---------|
| RMS Normalization | `mx.fast.rms_norm()` | Normalizes with respect to root mean square |
| Layer Normalization | `mx.fast.layer_norm()` | Normalizes with respect to mean and variance |
| Softmax / Logsumexp | Internal / Fast ops | Stable exponential normalization along an axis |

All operations:
- Accept optional learnable affine parameters (`weight`, `bias`) [mlx/fast.cpp:54-55, 191-193]().
- Normalize along the last axis of the input [mlx/fast.cpp:96, 252]().
- Use a fallback mechanism that delegates to standard ops when no GPU is available [mlx/fast.cpp:113-120, 273-280]().
- Provide custom VJP (Vector-Jacobian Product) primitives for efficient gradient computation [mlx/fast.cpp:123-178, 283-355]().
- Support multiple floating-point types (float32, float16, bfloat16) [python/tests/test_fast.py:378, 437]().

Sources: [mlx/fast.cpp:53-355](), [mlx/fast.h:13-24]()

## Normalization Operation Architecture

The following diagram maps natural language concepts and user-facing APIs to code entities in the primitive system and backend dispatch.

**Entity Mapping: API to Primitive and Backends**
```mermaid
graph TB
    subgraph "Python API Space"
        USER["User Code<br/>mx.fast.rms_norm()<br/>mx.fast.layer_norm()"]
    end
    
    subgraph "C++ Fast Operations Space (mlx/fast.cpp)"
        RMSAPI["rms_norm()<br/>[mlx/fast.cpp:53-121]"]
        LNAPI["layer_norm()<br/>[mlx/fast.cpp:190-281]"]
    end
    
    subgraph "Primitive System Space (mlx/fast_primitives.h)"
        RMSPRIM["RMSNorm<br/>[mlx/fast_primitives.h:39-72]"]
        LNPRIM["LayerNorm<br/>[mlx/fast_primitives.h:99-131]"]
        RMSVJP["RMSNormVJP<br/>[mlx/fast_primitives.h:74-97]"]
        LNVJP["LayerNormVJP<br/>[mlx/fast_primitives.h:133-156]"]
    end
    
    subgraph "Backend Kernel Space"
        M_RMS["rms_single_row / rms_looped<br/>[mlx/backend/metal/kernels/rms_norm.metal:13,83]"]
        M_LN["layer_norm_single_row / looped<br/>[mlx/backend/metal/kernels/layer_norm.metal:48,125]"]
        C_RMS["rms_norm_small / rms_norm<br/>[mlx/backend/cuda/rms_norm.cu:67,134]"]
        C_LN["layer_norm<br/>[mlx/backend/cuda/layer_norm.cu:53]"]
    end
    
    USER --> RMSAPI
    USER --> LNAPI
    
    RMSAPI --> RMSPRIM
    LNAPI --> LNPRIM
    
    RMSPRIM --> M_RMS
    RMSPRIM --> C_RMS
    LNPRIM --> M_LN
    LNPRIM --> C_LN
    
    RMSPRIM -.-> RMSVJP
    LNPRIM -.-> LNVJP
```
Sources: [mlx/fast.cpp:53-355](), [mlx/fast_primitives.h:39-156](), [mlx/backend/metal/kernels/rms_norm.metal:13-83](), [mlx/backend/cuda/rms_norm.cu:67-134]()

## Custom Primitive Base Class

The `Custom` base class provides a unified interface for operations that have an optimized backend implementation but require a fallback for transformations or CPU execution [mlx/fast_primitives.h:13-37]().

### Fallback and Transformations
The `Custom` class stores a `fallback_` function which is a lambda containing standard MLX operations [mlx/fast_primitives.h:36](). Transformations like `vjp`, `jvp`, and `vmap` are implemented by calling the corresponding transformation on this fallback function:
- **vjp**: Calls `mlx::core::vjp` on the fallback [mlx/fast.cpp:13-27]().
- **jvp**: Calls `mlx::core::jvp` on the fallback [mlx/fast.cpp:29-43]().
- **vmap**: Calls `mlx::core::vmap` on the fallback [mlx/fast.cpp:45-51]().

Sources: [mlx/fast_primitives.h:13-37](), [mlx/fast.cpp:13-51]()

## RMS Normalization

### Mathematical Definition
RMS normalization computes the root mean square of the input over the last axis and scales the input accordingly:
`y = x * rsqrt(mean(x^2, axis=-1) + eps) * weight` [mlx/fast.cpp:93-105]().

### Implementation Details & Kernels
- **Input Validation**: Ensures input `x` has $\ge 1$ dimension and `weight` (if present) matches the last dimension [mlx/fast.cpp:60-80]().
- **Metal Implementation**: Utilizes threadgroup and simdgroup reductions inside `mlx/backend/metal/kernels/rms_norm.metal` (`rms_single_row` and `rms_looped`) [mlx/backend/metal/kernels/rms_norm.metal:13, 83]().
- **CUDA Implementation**: Dispatches `rms_norm_small` for small-axis workloads or `rms_norm` for larger row lengths, leveraging cooperative groups (`BlockBroadcastReduce`) [mlx/backend/cuda/rms_norm.cu:26, 67, 134]().
- **VJP Primitive**: `RMSNormVJP` computes input and weight gradients efficiently via specialized CUDA and Metal backward kernels [mlx/fast.cpp:140-151](), [mlx/backend/cuda/rms_norm.cu:184](), [mlx/backend/metal/kernels/rms_norm.metal:160]().

Sources: [mlx/fast.cpp:53-178](), [mlx/fast_primitives.h:39-72](), [mlx/backend/cuda/rms_norm.cu:26-176](), [mlx/backend/metal/kernels/rms_norm.metal:13-157]()

## Layer Normalization

### Mathematical Definition
Layer normalization centers the input by its mean and scales it by its standard deviation over the last axis:
`y = (x - mean(x)) * rsqrt(var(x) + eps) * weight + bias` [mlx/fast.cpp:252-265]().

### Implementation Details & Kernels
- **Validation**: Checks that `x` is $\ge 1$D and `weight`/`bias` match the last dimension [mlx/fast.cpp:199-234]().
- **Metal Implementation**: Uses `layer_norm_single_row` and `layer_norm_looped` with `threadgroup_sum` helpers in `mlx/backend/metal/kernels/layer_norm.metal` [mlx/backend/metal/kernels/layer_norm.metal:26, 48, 125]().
- **CUDA Implementation**: Dispatches `layer_norm` in `mlx/backend/cuda/layer_norm.cu` using block-level broadcast reductions to compute mean and variance in two passes [mlx/backend/cuda/layer_norm.cu:25, 53]().
- **VJP Primitive**: `LayerNormVJP` computes gradients for input `gx`, weight `gw`, and bias `gb` [mlx/fast.cpp:283-355](), [mlx/backend/cuda/layer_norm.cu:123]().

Sources: [mlx/fast.cpp:190-355](), [mlx/fast_primitives.h:99-131](), [mlx/backend/cuda/layer_norm.cu:25-120](), [mlx/backend/metal/kernels/layer_norm.metal:26-206]()

## Softmax and Logsumexp Kernels

Softmax and logsumexp operations rely on numerically stable online algorithms to prevent overflow during exponential reductions.

### Implementation and Code Structure
- **Online Softmax**: CUDA and Metal implementations use online max-finding and normalizer tracking [mlx/backend/cuda/softmax.cu:43-63](), [mlx/backend/metal/kernels/softmax.h:115-143]().
- **Kernels**:
  - CUDA: `cu::softmax` [mlx/backend/cuda/softmax.cu:31]() supports both single-precision and high-precision accumulation (`AccT`).
  - Metal: `softmax_single_row` and `softmax_looped` in `mlx/backend/metal/kernels/softmax.h` [mlx/backend/metal/kernels/softmax.h:11, 101]().

**Softmax Execution Flow Entity Mapping**
```mermaid
graph TB
    subgraph "Dispatch Space"
        DISP["Softmax::eval_gpu<br/>[mlx/backend/cuda/softmax.cu:108]"]
    end
    
    subgraph "Kernel Execution Space"
        KERNEL["cu::softmax<DataType, AccT, BLOCK_DIM, N_READS><br/>[mlx/backend/cuda/softmax.cu:31]"]
    end
    
    subgraph "Operation Steps"
        S1["Thread-local reduction (max & normalizer)<br/>[mlx/backend/cuda/softmax.cu:43-63]"]
        S2["Warp-level reduction (cooperative_groups)<br/>[mlx/backend/cuda/softmax.cu:65-94]"]
        S3["Vectorized store of normalized outputs<br/>[mlx/backend/cuda/softmax.cu:96-103]"]
    end
    
    DISP --> KERNEL
    KERNEL --> S1
    S1 --> S2
    S2 --> S3
```
Sources: [mlx/backend/cuda/softmax.cu:31-159](), [mlx/backend/metal/kernels/softmax.h:1-190]()

## Python Bindings

The operations are exposed under `mlx.core.fast` (imported as `mx.fast`) via Nanobind [python/src/fast.cpp:80-138]().

| Python Function | C++ Binding | Description |
|-----------------|-------------|-------------|
| `mx.fast.rms_norm` | `mx::fast::rms_norm` | RMS normalization [python/src/fast.cpp:85](). |
| `mx.fast.layer_norm` | `mx::fast::layer_norm` | Layer normalization [python/src/fast.cpp:111](). |

Sources: [python/src/fast.cpp:80-138]()

## Summary of Cited Files
- `mlx/fast.cpp`: High-level API and VJP definitions [mlx/fast.cpp:1-355]().
- `mlx/fast_primitives.h`: Primitive class declarations [mlx/fast_primitives.h:1-156]().
- `mlx/backend/cuda/rms_norm.cu`: CUDA RMSNorm and VJP kernels [mlx/backend/cuda/rms_norm.cu:1-220]().
- `mlx/backend/cuda/layer_norm.cu`: CUDA LayerNorm and VJP kernels [mlx/backend/cuda/layer_norm.cu:1-205]().
- `mlx/backend/cuda/softmax.cu`: CUDA Softmax implementation [mlx/backend/cuda/softmax.cu:1-161]().
- `mlx/backend/metal/kernels/rms_norm.metal`: Metal RMSNorm kernels [mlx/backend/metal/kernels/rms_norm.metal:1-217]().
- `mlx/backend/metal/kernels/layer_norm.metal`: Metal LayerNorm kernels [mlx/backend/metal/kernels/layer_norm.metal:1-221]().
- `mlx/backend/metal/kernels/softmax.h`: Metal Softmax kernels [mlx/backend/metal/kernels/softmax.h:1-190]().
- `python/src/fast.cpp`: Python Nanobind bindings [python/src/fast.cpp:1-138]().

---

# Page: Scaled Dot-Product Attention

# Scaled Dot-Product Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/python/sdpa_bench.py](benchmarks/python/sdpa_bench.py)
- [benchmarks/python/sdpa_vector_bench.py](benchmarks/python/sdpa_vector_bench.py)
- [cmake/extension.cmake](cmake/extension.cmake)
- [mlx/backend/cuda/conv.cpp](mlx/backend/cuda/conv.cpp)
- [mlx/backend/cuda/cudnn_utils.cpp](mlx/backend/cuda/cudnn_utils.cpp)
- [mlx/backend/cuda/cudnn_utils.h](mlx/backend/cuda/cudnn_utils.h)
- [mlx/backend/cuda/lru_cache.h](mlx/backend/cuda/lru_cache.h)
- [mlx/backend/cuda/scaled_dot_product_attention.cpp](mlx/backend/cuda/scaled_dot_product_attention.cpp)
- [mlx/backend/cuda/scaled_dot_product_attention.cu](mlx/backend/cuda/scaled_dot_product_attention.cu)
- [mlx/backend/cuda/utils.cpp](mlx/backend/cuda/utils.cpp)
- [mlx/backend/cuda/utils.h](mlx/backend/cuda/utils.h)
- [mlx/backend/metal/kernels/scaled_dot_product_attention.metal](mlx/backend/metal/kernels/scaled_dot_product_attention.metal)
- [mlx/backend/metal/kernels/sdpa_vector.h](mlx/backend/metal/kernels/sdpa_vector.h)
- [mlx/backend/metal/kernels/steel/attn/kernels/steel_attention.h](mlx/backend/metal/kernels/steel/attn/kernels/steel_attention.h)
- [mlx/backend/metal/kernels/steel/attn/kernels/steel_attention.metal](mlx/backend/metal/kernels/steel/attn/kernels/steel_attention.metal)
- [mlx/backend/metal/kernels/steel/attn/kernels/steel_attention_nax.h](mlx/backend/metal/kernels/steel/attn/kernels/steel_attention_nax.h)
- [mlx/backend/metal/kernels/steel/attn/kernels/steel_attention_nax.metal](mlx/backend/metal/kernels/steel/attn/kernels/steel_attention_nax.metal)
- [mlx/backend/metal/kernels/steel/attn/mma.h](mlx/backend/metal/kernels/steel/attn/mma.h)
- [mlx/backend/metal/kernels/steel/attn/params.h](mlx/backend/metal/kernels/steel/attn/params.h)
- [mlx/backend/metal/scaled_dot_product_attention.cpp](mlx/backend/metal/scaled_dot_product_attention.cpp)
- [python/tests/test_fast_sdpa.py](python/tests/test_fast_sdpa.py)

</details>



## Overview and Purpose

The Scaled Dot-Product Attention (SDPA) operation is a highly optimized implementation of the attention mechanism used in transformer models. It computes `O = softmax(Q @ K.T, dim=-1) @ V` where Q, K, and V are query, key, and value matrices respectively. This implementation is located in the `mlx.fast` module and provides significant performance improvements over naive implementations through backend-specific optimizations.

The SDPA implementation supports:
- Multi-Head Attention (MHA)
- Grouped Query Attention (GQA)
- Multi-Query Attention (MQA)
- Causal masking, boolean masking, and additive masking
- Attention sinks for streaming inference

For other fast operations like RMSNorm and LayerNorm, see [Normalization Operations](#5.2). For RoPE positional encoding, see [Rotary Positional Encoding](#5.4).

**Sources:** [mlx/fast.cpp:595-845](), [mlx/fast.h:45-54](), [python/src/fast.cpp:192-295]()

## Mathematical Operation

The scaled dot-product attention computes:

```
scores = (Q @ K.T) * scale
masked_scores = apply_mask(scores, mask)
attention_weights = softmax(masked_scores, axis=-1)
output = attention_weights @ V
```

Where:
- `Q` has shape `[B, N_q, T_q, D]` (batch, query heads, query tokens, head dimension)
- `K` has shape `[B, N_kv, T_kv, D]` (batch, key-value heads, key-value tokens, head dimension)
- `V` has shape `[B, N_kv, T_kv, D]` (batch, key-value heads, key-value tokens, head dimension)
- `scale` is typically `1.0 / sqrt(D)`

For GQA/MQA, the key and value heads are expanded internally: `N_q % N_kv == 0` must hold.

**Sources:** [mlx/fast.cpp:595-604](), [python/src/fast.cpp:236-294]()

## API and Function Signatures

### Python API

```python
mx.fast.scaled_dot_product_attention(
    q: array,           # Queries [B, N_q, T_q, D]
    k: array,           # Keys [B, N_kv, T_kv, D]
    v: array,           # Values [B, N_kv, T_kv, D]
    scale: float,       # Scale factor (typically 1/sqrt(D))
    mask: Union[None, str, array] = None,  # Optional mask
    sinks: Optional[array] = None,         # Optional attention sinks
    stream: Union[None, Stream, Device] = None
) -> array
```

**Mask Options:**
- `None`: No masking
- `"causal"`: Causal mask for autoregressive models
- `array`: Custom boolean or additive mask (max 4D, broadcast-compatible with `[B, N_q, T_q, T_kv]`)

### C++ API

```cpp
array scaled_dot_product_attention(
    const array& queries,
    const array& keys,
    const array& values,
    const float scale,
    const std::string& mask_mode = "",
    std::optional<array> mask_arr = {},
    const std::optional<array>& sinks = {},
    StreamOrDevice s = {}
);
```

**Sources:** [python/src/fast.cpp:192-295](), [mlx/fast.h:45-54](), [mlx/fast.cpp:595-605]()

## Primitive Architecture

```mermaid
graph TB
    API["scaled_dot_product_attention()"]
    InputValidation["Input Validation<br/>- Shape checks<br/>- Mask validation<br/>- Type promotion"]
    FallbackDecision{"use_fallback()?"}
    FallbackImpl["Fallback Implementation<br/>- Reference implementation<br/>- Uses standard ops"]
    PrimitiveCreation["Create Primitive"]
    SDPAPrim["ScaledDotProductAttention<br/>primitive"]
    SDPAVJPPrim["ScaledDotProductAttentionVJP<br/>primitive"]

    MetalBackend["eval_gpu()<br/>Metal Backend"]
    CUDABackend["eval_gpu()<br/>CUDA Backend"]
    CPUBackend["eval_cpu()<br/>Not Implemented"]

    VectorMode["Vector Mode<br/>T_q <= 8"]
    FullMode["Full Attention Mode<br/>T_q > 8"]

    API --> InputValidation
    InputValidation --> FallbackDecision
    FallbackDecision -->|Yes| FallbackImpl
    FallbackDecision -->|No| PrimitiveCreation
    PrimitiveCreation --> SDPAPrim

    SDPAPrim --> MetalBackend
    SDPAPrim --> CUDABackend
    SDPAPrim --> CPUBackend

    MetalBackend --> VectorMode
    MetalBackend --> FullMode

    SDPAPrim -->|"vjp()"| SDPAVJPPrim
```

**Primitive Classes:**

| Class | Purpose | File |
|-------|---------|------|
| `ScaledDotProductAttention` | Forward pass primitive | [mlx/fast_primitives.h:206-261]() |
| `ScaledDotProductAttentionVJP` | Backward pass primitive | [mlx/fast_primitives.h:263-296]() |
| `Custom` | Base class with fallback support | [mlx/fast_primitives.h:13-37]() |

**Sources:** [mlx/fast_primitives.h:206-296](), [mlx/fast.cpp:595-845]()

## Fallback Decision Logic

The `ScaledDotProductAttention::use_fallback()` method determines whether to use the optimized kernel or fall back to reference implementation:

```mermaid
graph TD
    Start["use_fallback()"]
    IsTraining{"is_training?"}
    OutputLogsumexp{"output_logsumexp?"}
    IsCPU{"device == CPU?"}

    CheckVectorSupport["Check Vector Mode Support:<br/>- T_q <= 8<br/>- D in {64, 96, 128, 256}<br/>- T_q <= T_kv"]

    CheckFullSupport["Check Full Mode Support:<br/>- T_q > 8<br/>- D in {64, 80, 128}<br/>- Valid mask config"]

    UseOptimized["Use Optimized<br/>return false"]
    UseFallback["Use Fallback<br/>return true"]

    Start --> IsTraining
    IsTraining -->|Yes| UseFallback
    IsTraining -->|No| OutputLogsumexp
    OutputLogsumexp -->|Yes| UseFallback
    OutputLogsumexp -->|No| IsCPU
    IsCPU -->|Yes| UseFallback
    IsCPU -->|No| CheckVectorSupport

    CheckVectorSupport -->|Supported| UseOptimized
    CheckVectorSupport -->|Not Supported| CheckFullSupport
    CheckFullSupport -->|Supported| UseOptimized
    CheckFullSupport -->|Not Supported| UseFallback
```

**Key Constraints:**
- Training mode always uses fallback (faster on Metal for combined forward+backward)
- CPU device not supported
- Specific head dimensions required: `{64, 80, 96, 128, 256}`
- Query sequence length determines vector vs full mode

**Sources:** [mlx/backend/metal/scaled_dot_product_attention.cpp:553-598]()

## Execution Modes

### Vector Mode (T_q ≤ 8)

Vector mode is optimized for short query sequences, typical in autoregressive inference:

**Selection Criteria:**
- Query sequence length `T_q ≤ 8`
- Query head dimension `D` must equal value head dimension
- Supported dimensions: `{64, 96, 128, 256}`

**Implementation:**
- Single-pass kernel for sequences fitting in shared memory
- Two-pass kernel for long key-value sequences (T_kv ≥ 1024 on large devices)
- Specialized handling for transposed inputs

**Metal Kernels:**
- `sdpa_vector` - Single pass implementation [mlx/backend/metal/kernels/sdpa_vector.h:14-176]()
- `sdpa_vector_2pass_1` - First pass for long sequences [mlx/backend/metal/kernels/sdpa_vector.h:178-344]()
- `sdpa_vector_2pass_2` - Second pass aggregation [mlx/backend/metal/kernels/sdpa_vector.h:346-418]()

**CUDA Kernels:**
- `kernel_sdpav_1pass` - Single pass implementation [mlx/backend/cuda/scaled_dot_product_attention.cu:41-192]()
- `kernel_sdpav_2pass_1` - First pass for long sequences [mlx/backend/cuda/scaled_dot_product_attention.cu:194-350]()
- `kernel_sdpav_2pass_2` - Second pass aggregation [mlx/backend/cuda/scaled_dot_product_attention.cu:352-418]()

### Full Attention Mode (T_q > 8)

Full attention mode handles longer query sequences:

**Selection Criteria:**
- Query sequence length `T_q > 8`
- Supported dimensions: `{64, 80, 128}`
- Mask must be causal or array mask

**Implementation:**
- Uses "Steel" attention kernels with blocking on Metal [mlx/backend/metal/kernels/steel/attn/kernels/steel_attention.h:70-204]().
- Block sizes: `bq=32` or `bq=64`, `bk=16` or `bk=32`
- Thread configuration: `wm=4`, `wn=1`
- NAX acceleration when available (except for D=80 or non-tf32 float32) [mlx/backend/metal/scaled_dot_product_attention.cpp:18-197]()
- Uses cuDNN on CUDA [mlx/backend/cuda/scaled_dot_product_attention.cpp:208-232]().

**Metal Kernels:**
- `steel_attention_*` - Tiled attention implementation [mlx/backend/metal/kernels/steel/attn/kernels/steel_attention.h:70-204]()
- Kernel variants compiled with function constants for alignment and masking [mlx/backend/metal/scaled_dot_product_attention.cpp:83-88]()

**CUDA Kernels:**
- Utilizes cuDNN's SDPA API [mlx/backend/cuda/scaled_dot_product_attention.cpp:208-232]().
- Caches cuDNN graphs for performance [mlx/backend/cuda/scaled_dot_product_attention.cpp:178-181]().
- Supports causal masking, array masking, and sinks [mlx/backend/cuda/scaled_dot_product_attention.cpp:142-176]().
- Handles input preparation for cuDNN requirements (contiguous, aligned) [mlx/backend/cuda/scaled_dot_product_attention.cpp:15-26]().
- Special logic for decoding with fixed-size KV cache slices [mlx/backend/cuda/scaled_dot_product_attention.cpp:77-108]().

**Sources:** [mlx/backend/metal/scaled_dot_product_attention.cpp:18-549](), [mlx/backend/cuda/scaled_dot_product_attention.cpp:11-181]()

## Metal Backend Implementation Flow

```mermaid
graph TB
    EvalGPU["eval_gpu()"]
    CheckMode{"T_q <= 8?"}
    VectorPath["Vector Mode Path"]
    FullPath["Full Attention Path"]

    CopyInputs["Copy non-contiguous inputs<br/>Ensure head_dim stride == 1"]
    AllocateOutput["Allocate output array"]

    VectorDecision{"Sequence length<br/>and device?"}
    Vector1Pass["sdpa_vector<br/>Single pass"]
    Vector2Pass["sdpa_vector_2pass<br/>Two passes with intermediates"]

    FullMetal["sdpa_full_self_attention_metal"]
    FullNAX["sdpa_full_self_attention_nax"]

    SetupParams["Setup AttnParams:<br/>- Dimensions (B,H,D)<br/>- Sequence lengths<br/>- GQA factor<br/>- Block counts"]

    EncodeKernel["Encode kernel with:<br/>- Function constants<br/>- Input/output buffers<br/>- Mask parameters"]

    Dispatch["dispatch_threadgroups()"]

    EvalGPU --> CopyInputs
    CopyInputs --> CheckMode
    CheckMode -->|Yes| VectorPath
    CheckMode -->|No| FullPath

    VectorPath --> VectorDecision
    VectorDecision -->|"Short seq or<br/>small device"| Vector1Pass
    VectorDecision -->|"Long seq and<br/>large device"| Vector2Pass

    FullPath -->|"NAX available<br/>and suitable"| FullNAX
    FullPath -->|Otherwise| FullMetal

    Vector1Pass --> AllocateOutput
    Vector2Pass --> AllocateOutput
    FullMetal --> SetupParams
    FullNAX --> SetupParams

    SetupParams --> EncodeKernel
    EncodeKernel --> Dispatch
    AllocateOutput --> EncodeKernel
```

**Key Implementation Details:**

| Aspect | Vector Mode | Full Mode |
|--------|-------------|-----------|
| Grid size | `(B*N_q, T_q, [blocks])` | `(NQ, N_q, B)` |
| Threadgroup size | `(1024, 1, 1)` or `(256, 1, 1)` | `(32, wm, wn)` |
| Shared memory | Partial sums, max scores | Block tiles |
| Input layout | Flexible, handles transposes | Requires head_dim contiguous |
| Mask handling | Per-thread checking | Block-level masking |

**Sources:** [mlx/backend/metal/scaled_dot_product_attention.cpp:18-232](), [mlx/backend/metal/kernels/sdpa_vector.h:39-42]()

## CUDA Backend Implementation Flow

```mermaid
graph TD
    EvalGPU["eval_gpu()"]
    PrepareInputs["prepare_sdpa_input()<br/>(contiguous, aligned)"]
    CheckDecoding{"use_cudnn_for_decoding()?"}
    UnsliceKV["unslice_kv()<br/>(for decoding)"]
    BuildCacheKey["build_sdpa_cache_key()"]
    GetGraph{"sdpa_cache().get()"}
    BuildGraph["build_sdpa_graph()"]
    EncodeGraph["encode_graph()"]
    AllocateOutput["malloc_with_same_layout()"]

    EvalGPU --> PrepareInputs
    PrepareInputs --> CheckDecoding
    CheckDecoding -->|Yes| UnsliceKV
    UnsliceKV --> BuildCacheKey
    CheckDecoding -->|No| BuildCacheKey
    BuildCacheKey --> GetGraph
    GetGraph -->|Cache Hit| EncodeGraph
    GetGraph -->|Cache Miss| BuildGraph
    BuildGraph --> EncodeGraph
    EncodeGraph --> AllocateOutput
```

**Key Implementation Details:**
- **Input Preparation**: `prepare_sdpa_input()` ensures inputs are contiguous and aligned as required by cuDNN [mlx/backend/cuda/scaled_dot_product_attention.cpp:15-26]().
- **Decoding Optimization**: `use_cudnn_for_decoding()` checks for single-token queries and specific KV cache slice patterns to enable cuDNN's optimized decoding path [mlx/backend/cuda/scaled_dot_product_attention.cpp:77-108](). `unslice_kv()` reconstructs the original KV cache array for cuDNN [mlx/backend/cuda/scaled_dot_product_attention.cpp:111-122]().
- **cuDNN Graph Caching**: `sdpa_cache()` stores `DnnGraph` objects to avoid repeated graph building overhead [mlx/backend/cuda/scaled_dot_product_attention.cpp:178-181]().
- **Graph Building**: `build_sdpa_graph()` constructs the cuDNN graph, setting attributes for scale, causal mask, array mask, sinks, and output logsumexp [mlx/backend/cuda/scaled_dot_product_attention.cpp:208-220]().
- **Graph Encoding**: `encode_graph()` adds the cuDNN graph to the CUDA command encoder, patching data pointers for execution.
- **Output Allocation**: `malloc_with_same_layout()` allocates output memory with a layout matching the query array for efficiency [mlx/backend/cuda/scaled_dot_product_attention.cpp:40-70]().

**Sources:** [mlx/backend/cuda/scaled_dot_product_attention.cpp:15-220](), [mlx/backend/cuda/utils.cpp:82-100]()

## Gradient Computation

The backward pass is implemented through the `ScaledDotProductAttentionVJP` primitive:

```mermaid
graph LR
    Forward["Forward Pass<br/>ScaledDotProductAttention"]
    OutputO["Output O"]
    OutputLSE["Output logsumexp<br/>(optional)"]

    VJPCall["vjp()<br/>cotangents"]
    CheckFallback{"use_fallback()?"}
    FallbackVJP["Use fallback:<br/>mlx::core::vjp()"]
    OptimizedVJP["ScaledDotProductAttentionVJP<br/>primitive"]

    GradQ["∂L/∂Q"]
    GradK["∂L/∂K"]
    GradV["∂L/∂V"]

    Forward --> OutputO
    Forward -->|"if training"| OutputLSE

    OutputO --> VJPCall
    OutputLSE --> VJPCall
    VJPCall --> CheckFallback

    CheckFallback -->|Yes| FallbackVJP
    CheckFallback -->|No| OptimizedVJP

    FallbackVJP --> GradQ
    FallbackVJP --> GradK
    FallbackVJP --> GradV

    OptimizedVJP --> GradQ
    OptimizedVJP --> GradK
    OptimizedVJP --> GradV
```

**VJP Implementation:**

The `ScaledDotProductAttention::vjp()` method:
1. Checks if optimized backward pass is available via `ScaledDotProductAttentionVJP::use_fallback()`
2. If unavailable, delegates to `Custom::vjp()` which uses the fallback implementation
3. If available, creates `ScaledDotProductAttentionVJP` primitive with:
   - All forward primals (Q, K, V, optional mask, optional sinks)
   - Forward outputs (O, logsumexp if computed)
   - Output cotangent (∂L/∂O)

**Current Status:**
- Metal backend: Currently uses fallback for training (`use_fallback` returns `true` when `is_training=true`)
- CUDA backend: The `eval_gpu` for `ScaledDotProductAttentionVJP` is implemented using cuDNN's SDPA backward API. It also uses a cache for cuDNN graphs [mlx/backend/cuda/scaled_dot_product_attention.cpp:183-188]().
- The forward pass can optionally output `logsumexp` to facilitate backward computation

**Sources:** [mlx/fast.cpp:847-891](), [mlx/fast_primitives.h:263-296](), [mlx/backend/cuda/scaled_dot_product_attention.cpp:183-188]()

## Input Processing and Validation

```mermaid
graph TB
    Inputs["Inputs: Q, K, V, scale, mask, sinks"]

    ShapeCheck["Shape Validation:<br/>- All rank 4<br/>- Batch dims match<br/>- Q.shape[-1] == K.shape[-1]<br/>- K.shape[-3] == V.shape[-3]<br/>- N_q % N_kv == 0"]

    TypeCheck["Type Validation:<br/>- result_type(Q,K,V) must be floating<br/>- Promote all to final_type"]

    MaskCheck{"mask_mode?"}
    CausalMask["Causal Mask:<br/>- No array mask allowed<br/>- Generated in fallback"]
    ArrayMask["Array Mask Validation:<br/>- Max 4 dimensions<br/>- Broadcast to [B,N_q,T_q,T_kv]<br/>- Boolean or additive"]
    NoMask["No Mask"]

    SinkCheck{"sinks present?"}
    ValidateSinks["Validate Sinks:<br/>- Shape [N_q]<br/>- Type promotes to final_type"]

    TrainingCheck["Check if in_grad_tracing()"]
    OutputLogsumexp{"Compute logsumexp?<br/>training && has_fast_vjp"}

    CreatePrimitive["Create ScaledDotProductAttention<br/>with validated inputs"]

    Inputs --> ShapeCheck
    ShapeCheck --> TypeCheck
    TypeCheck --> MaskCheck

    MaskCheck -->|"causal"| CausalMask
    MaskCheck -->|"array"| ArrayMask
    MaskCheck -->|None| NoMask

    CausalMask --> SinkCheck
    ArrayMask --> SinkCheck
    NoMask --> SinkCheck

    SinkCheck -->|Yes| ValidateSinks
    SinkCheck -->|No| TrainingCheck
    ValidateSinks --> TrainingCheck

    TrainingCheck --> OutputLogsumexp
    OutputLogsumexp --> CreatePrimitive
```

**Validation Checks:**

| Check | Condition | Error |
|-------|-----------|-------|
| Rank | All inputs rank 4 | "expected to be rank 4" |
| Batch | Q, K, V batch dims match | "mismatching batch dimension" |
| Head dimension | Q.D == K.D | "expected matching last dimension" |
| KV heads | K.n_heads == V.n_heads | "expected matching n_kv_heads" |
| GQA | N_q % N_kv == 0 | "n_heads must be multiple of n_kv_heads" |
| Type | floating point | "Received unsupported type" |
| Mask ndim | ≤ 4 | "expected at most rank 4" |
| Sinks shape | `[N_q]` | "Received invalid shape for sinks" |

**Sources:** [mlx/fast.cpp:605-806]()

## Usage Examples

### Basic Multi-Head Attention

```python
import mlx.core as mx

B, N_q, T_q, D = 2, 32, 1000, 128
N_kv = N_q  # MHA

q = mx.random.normal(shape=(B, N_q, T_q, D))
k = mx.random.normal(shape=(B, N_kv, T_q, D))
v = mx.random.normal(shape=(B, N_kv, T_q, D))
scale = D ** -0.5

out = mx.fast.scaled_dot_product_attention(q, k, v, scale=scale)
# out.shape: (2, 32, 1000, 128)
```

### Grouped Query Attention

```python
B, N_q, T_q, D = 2, 32, 1000, 128
N_kv = 8  # GQA with 4 groups

q = mx.random.normal(shape=(B, N_q, T_q, D))
k = mx.random.normal(shape=(B, N_kv, T_q, D))
v = mx.random.normal(shape=(B, N_kv, T_q, D))
scale = D ** -0.5

out = mx.fast.scaled_dot_product_attention(q, k, v, scale=scale)
# Internally expands K,V to match Q's head count
```

### Causal Masking for Autoregressive Models

```python
q = mx.random.normal(shape=(1, 32, 100, 64))
k = mx.random.normal(shape=(1, 32, 100, 64))
v = mx.random.normal(shape=(1, 32, 100, 64))

out = mx.fast.scaled_dot_product_attention(
    q, k, v,
    scale=1.0 / 8.0,
    mask="causal"
)
```

### Custom Boolean Mask

```python
# Create custom attention mask
mask = mx.random.uniform(shape=(B, N_q, T_q, T_q)) > 0.5

out = mx.fast.scaled_dot_product_attention(
    q, k, v,
    scale=scale,
    mask=mask
)
```

### Autoregressive Inference with Vector Mode

```python
# Single token generation (vector mode)
q = mx.random.normal(shape=(1, 32, 1, 64))  # T_q=1
k = mx.random.normal(shape=(1, 8, 4096, 64))  # Long KV cache
v = mx.random.normal(shape=(1, 8, 4096, 64))

out = mx.fast.scaled_dot_product_attention(q, k, v, scale=1.0/8.0)
# Uses optimized vector mode kernel
```

**Sources:** [python/tests/test_fast_sdpa.py:120-191](), [python/src/fast.cpp:192-295]()

## Integration with Fast Operations Module

The SDPA operation is part of the `mlx.fast` module design pattern:

```mermaid
graph TB
    FastModule["mlx.fast module"]

    CustomBase["Custom base class<br/>- fallback function<br/>- vjp/jvp/vmap support"]

    RMSNorm["RMSNorm"]
    LayerNorm["LayerNorm"]
    RoPE["RoPE"]
    SDPA["ScaledDotProductAttention"]

    FallbackFunc["Fallback Implementation<br/>- Pure MLX ops<br/>- Reference correctness"]
    OptimizedImpl["Optimized Implementation<br/>- Backend-specific kernels<br/>- Metal/CUDA optimized"]

    UseFallbackCheck{"use_fallback()<br/>static method"}

    FastModule --> CustomBase
    CustomBase --> RMSNorm
    CustomBase --> LayerNorm
    CustomBase --> RoPE
    CustomBase --> SDPA

    SDPA --> FallbackFunc
    SDPA --> OptimizedImpl
    SDPA --> UseFallbackCheck

    UseFallbackCheck -->|"device, dims,<br/>training mode"| FallbackFunc
    UseFallbackCheck --> OptimizedImpl
```

**Custom Base Class Features:**

The `Custom` primitive base class provides:
- `fallback_`: Function pointer to reference implementation using standard MLX ops
- Default `vjp()`: Calls `mlx::core::vjp(fallback_, ...)`
- Default `jvp()`: Calls `mlx::core::jvp(fallback_, ...)`
- Default `vmap()`: Calls `mlx::core::vmap(fallback_, ...)(inputs)`

Derived classes can override these for optimized implementations.

**SDPA Fallback Implementation:**

The fallback implements attention using:
1. Scale queries: `q = scale * q`
2. Handle GQA by reshaping and broadcasting
3. Compute scores: `matmul(q, swapaxes(k, -1, -2))`
4. Apply mask (causal generation or array mask)
5. Handle attention sinks if present
6. Softmax: `softmax(scores, axis=-1, precise=True)`
7. Final matmul: `matmul(scores, v)`

**Sources:** [python/tests/test_fast_sdpa.py:11-64](), [mlx/fast_primitives.h:13-37]()

## Performance Characteristics

### Vector Mode Performance

| Sequence Length | Device | Kernel | Notes |
|----------------|--------|--------|-------|
| ≤ 8 | Any | `sdpa_vector` | Single pass, shared memory [mlx/backend/metal/kernels/sdpa_vector.h:14-176]() |
| ≤ 8 | Large (`*_d`) | `sdpa_vector_2pass` | For T_kv ≥ 1024 [mlx/backend/metal/kernels/sdpa_vector.h:178-344]() |
| ≤ 8 | Any | `sdpa_vector_2pass` | For T_kv ≥ 4096 with GQA [mlx/backend/metal/kernels/sdpa_vector.h:346-418]() |

### Full Mode Performance

| Head Dimension | Block Sizes | NAX | Notes |
|---------------|-------------|-----|-------|
| 64 | bq=64, bk=32 | Yes | Optimal for most cases [mlx/backend/metal/scaled_dot_product_attention.cpp:18-38]() |
| 80 | bq=32, bk=32 | No | No NAX for D=80 |
| 128 | bq=64, bk=16 | Yes | Larger blocks for bigger heads |

### Mask Handling Cost

- **Causal mask**: Generated on-the-fly, minimal overhead
- **Boolean mask**: Converted to additive mask if backend doesn't support boolean
- **Additive mask**: Direct addition to scores

**Sources:** [mlx/backend/metal/scaled_dot_product_attention.cpp:18-197](), [python/tests/test_fast_sdpa.py:28-47]()

---

# Page: Rotary Positional Encoding

# Rotary Positional Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md)
- [benchmarks/python/rope_bench.py](benchmarks/python/rope_bench.py)
- [docs/src/python/fast.rst](docs/src/python/fast.rst)
- [docs/src/python/nn/functions.rst](docs/src/python/nn/functions.rst)
- [docs/src/python/nn/layers.rst](docs/src/python/nn/layers.rst)
- [mlx/backend/cuda/cross_entropy.cu](mlx/backend/cuda/cross_entropy.cu)
- [mlx/backend/metal/kernels/rope.metal](mlx/backend/metal/kernels/rope.metal)
- [mlx/backend/metal/rope.cpp](mlx/backend/metal/rope.cpp)
- [mlx/backend/no_cpu/primitives.cpp](mlx/backend/no_cpu/primitives.cpp)
- [mlx/backend/no_gpu/primitives.cpp](mlx/backend/no_gpu/primitives.cpp)
- [mlx/fast.cpp](mlx/fast.cpp)
- [mlx/fast.h](mlx/fast.h)
- [mlx/fast_primitives.h](mlx/fast_primitives.h)
- [python/mlx/nn/layers/__init__.py](python/mlx/nn/layers/__init__.py)
- [python/mlx/nn/layers/activations.py](python/mlx/nn/layers/activations.py)
- [python/mlx/nn/layers/base.py](python/mlx/nn/layers/base.py)
- [python/mlx/nn/layers/normalization.py](python/mlx/nn/layers/normalization.py)
- [python/mlx/nn/layers/positional_encoding.py](python/mlx/nn/layers/positional_encoding.py)
- [python/src/fast.cpp](python/src/fast.cpp)
- [python/tests/test_fast.py](python/tests/test_fast.py)
- [python/tests/test_nn.py](python/tests/test_nn.py)

</details>



This page documents MLX's implementation of Rotary Positional Encoding (RoPE), a positional encoding technique for transformers. RoPE encodes position information by rotating pairs of feature dimensions based on their position in the sequence, allowing for relative positional information to be captured in the dot product of queries and keys.

For general information about fast operations, see [5.1](). For attention mechanisms using RoPE, see [5.3](). For the high-level neural network layer wrapper, see [python/mlx/nn/layers/positional_encoding.py:10-54]().

## Overview

The RoPE implementation in MLX provides optimized kernels for both Apple Silicon (Metal) and NVIDIA GPUs (CUDA). It supports two rotation patterns (traditional and non-traditional), custom frequency bases, position scaling, and per-batch position offsets. The system provides both forward and backward (VJP) passes through a custom primitive system.

Sources: [mlx/fast.h:31-49](), [python/mlx/nn/layers/positional_encoding.py:10-54]()

## API Surface

### C++ API

The core C++ API provides two overloaded functions in the `mlx::core::fast` namespace (`mlx::core::fast::rope`):

```cpp
array rope(
    const array& x,
    int dims,
    bool traditional,
    std::optional<float> base,
    float scale,
    int offset,
    const std::optional<array>& freqs = std::nullopt,
    StreamOrDevice s = {});

array rope(
    const array& x,
    int dims,
    bool traditional,
    std::optional<float> base,
    float scale,
    const array& offset,
    const std::optional<array>& freqs = std::nullopt,
    StreamOrDevice s = {});
```

Sources: [mlx/fast.h:31-49]()

### Python API

The Python binding in `mx.fast.rope` provides a single function that handles both integer and array offsets:

```python
def rope(
    a: array,
    dims: int,
    *,
    traditional: bool,
    base: Optional[float],
    scale: float,
    offset: Union[int, array],
    freqs: Optional[array] = None,
    stream: Union[None, Stream, Device] = None
) -> array
```

Sources: [python/src/fast.cpp:117-120](), [python/mlx/nn/layers/positional_encoding.py:46-54]()

## Parameters and Modes

### Input Requirements

- **x**: Input array with shape `(B, *, T, D)` where `B` is batch size, `T` is sequence length, and `D` is feature dimension. Must have at least 3 dimensions.
- **dims**: Number of feature dimensions to rotate. If `dims < D`, remaining dimensions are left unchanged.

Sources: [python/tests/test_fast.py:11-49](), [python/mlx/nn/layers/positional_encoding.py:20-28]()

### Rotation Modes

Title: RoPE Rotation Patterns and Code Mapping

```mermaid
graph TB
    Input[InputArrayx] --> TradCheck{TraditionalMode}
    TradCheck -->|True| TradCode[TraditionalRotationPairLogic]
    TradCheck -->|False| NonTradCode[HalvesRotationPairLogic]
    
    TradCode --> TradRotate["Rotate consecutive pairs: x[..., 0::2] with x[..., 1::2]"]
    NonTradCode --> NonTradRotate["Rotate halves: x[..., :dims/2] with x[..., dims/2:dims]"]
    
    TradRotate --> OutputArray[OutputArray]
    NonTradRotate --> OutputArray
```

**Traditional mode** (`traditional=True`): Rotates consecutive pairs of elements (indices 0 with 1, 2 with 3, etc.) [python/tests/test_fast.py:30-39]().

**Non-traditional mode** (`traditional=False`): Rotates the first half of dimensions with the second half [python/tests/test_fast.py:40-49]().

Sources: [python/tests/test_fast.py:11-50](), [python/mlx/nn/layers/positional_encoding.py:23-24]()

### Frequency Computation

The rotation angle for each position is computed using frequencies. Two mutually exclusive methods are supported:

1. **Base parameter**: Frequencies are computed using `base` [python/tests/test_fast.py:23-25]().
2. **Custom frequencies**: An explicit `freqs` array of shape `(dims/2,)` can be provided [python/tests/test_fast.py:27]().

Sources: [python/tests/test_fast.py:11-28](), [mlx/fast.h:31-49]()

## Architecture and Implementation

### Primitive Class Hierarchy

The RoPE operation is implemented as a `Custom` primitive (`mlx::core::fast::Custom`), which allows it to define a fallback function for transformations like `vmap` and `jvp`.

Title: RoPE Primitive Class Hierarchy

```mermaid
graph TB
    PrimitiveClass[PrimitiveBaseClass] --> CustomClass[CustomPrimitiveClass]
    CustomClass --> RoPEClass[RoPEPrimitiveClass]
    
    RoPEClass --> EvalGpuMethod[eval_gpu]
    RoPEClass --> VjpMethod[vjp]
    RoPEClass --> IsEquivalentMethod[is_equivalent]
    RoPEClass --> StateMethod[state]
```

Sources: [mlx/fast_primitives.h:14-38](), [mlx/fast_primitives.h:220-234]()

### Execution Flow

Title: RoPE Execution Data Flow

```mermaid
sequenceDiagram
    participant User as UserPythonCode
    participant PyAPI as PythonFastBinding
    participant CPPAPI as mlx::core::fast::rope
    participant Primitive as RoPEPrimitive
    participant Metal as MetalBackendEvalGpu
    
    User->>PyAPI: rope(x, dims, ...)
    PyAPI->>CPPAPI: Validate & Convert
    CPPAPI->>Primitive: Instantiate RoPE Primitive
    CPPAPI-->>User: Return Lazy Array
    User->>User: mx.eval()
    Primitive->>Metal: eval_gpu()
    Metal->>Metal: Select Kernel Variant
    Metal-->>User: Result Tensor Available
```

Sources: [mlx/fast_primitives.h:220-234](), [python/src/fast.cpp:117-120]()

## Backend Implementations

### Metal Backend (Apple Silicon)

The Metal implementation optimizes for different memory layouts and sequence lengths through GPU compute kernels.

**Optimization Strategies:**
- **Buffer Donation**: Reuses the input buffer if it is row-contiguous and donatable.
- **Single Step Inference**: Uses specialized kernels when `T=1` and input is contiguous.
- **Stride Handling**: Directly handles non-contiguous 3D inputs and specific head-sequence transpose patterns to avoid explicit copies.

Sources: [mlx/backend/metal/rope.cpp]()

### CUDA Backend (NVIDIA)

The CUDA implementation provides parallel GPU execution via `eval_gpu`, handling different data types through dynamic dispatch and optimized memory access patterns.

Sources: [mlx/backend/cuda/rope.cu]()

## Gradient Computation (VJP)

The Vector-Jacobian Product (VJP) for RoPE is implemented by reversing the rotation direction. This is mathematically equivalent to rotating by the negative angle, managed by toggling the forward flag in the `RoPE` primitive.

Sources: [mlx/fast_primitives.h:220-234]()

## Performance Characteristics

### Memory Layout Handling

RoPE kernels analyze input tensors to determine the most efficient execution path:

| Layout Condition | Strategy |
| :--- | :--- |
| `dims < D` | Copy input to output first, then rotate in-place |
| `row_contiguous` | Attempt to donate buffer or allocate new and set strides |
| `ndim == 3` (non-contiguous) | Calculate custom strides for kernel |
| Head-Seq Transpose | Detect specific 4D stride pattern and use specialized transpose path |

Sources: [mlx/backend/metal/rope.cpp]()

### Kernel Variants

| Variant | Condition |
| :--- | :--- |
| `rope_single` | `T=1` and contiguous input |
| `rope_freqs` | `freqs` array provided instead of `base` |
| `rope_large` | Input size exceeds `INT32_MAX` |

Sources: [mlx/backend/metal/rope.cpp]()

---

# Page: User-Defined Custom Kernels

# User-Defined Custom Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/dev/custom_metal_kernels.rst](docs/src/dev/custom_metal_kernels.rst)
- [mlx/backend/common/metal_kernel.cpp](mlx/backend/common/metal_kernel.cpp)
- [mlx/backend/cuda/compiled.cpp](mlx/backend/cuda/compiled.cpp)
- [mlx/backend/cuda/custom_kernel.cpp](mlx/backend/cuda/custom_kernel.cpp)
- [mlx/backend/cuda/indexing.cpp](mlx/backend/cuda/indexing.cpp)
- [mlx/backend/cuda/jit_module.cpp](mlx/backend/cuda/jit_module.cpp)
- [mlx/backend/cuda/jit_module.h](mlx/backend/cuda/jit_module.h)
- [mlx/backend/metal/custom_kernel.cpp](mlx/backend/metal/custom_kernel.cpp)
- [mlx/backend/metal/hadamard.cpp](mlx/backend/metal/hadamard.cpp)

</details>



This document describes MLX's API for writing custom GPU kernels in Metal and CUDA. These APIs allow users to write performance-critical operations directly in GPU shader languages while integrating seamlessly with MLX's automatic differentiation and lazy evaluation systems.

For information about pre-built fast operations (RMSNorm, LayerNorm, RoPE, SDPA), see sections 5.1 through 5.4. For information about custom primitives that define gradient rules, see the `Custom` primitive base class in `[mlx/fast_primitives.h:13-37]()`.

Sources: `[mlx/fast.h:57-87]`, `[python/src/fast.cpp:298-412]`, `[docs/src/dev/custom_metal_kernels.rst:1-446]()`

---

## Overview and Design Philosophy

MLX provides `mx.fast.metal_kernel` and `mx.fast.cuda_kernel` functions that allow users to write GPU kernels as source strings. The system automatically generates complete function signatures, handles memory management, and performs JIT compilation. These custom kernels integrate with MLX transforms through the `CustomKernel` primitive.

**Key Design Principles:**
- **Automatic signature generation**: Users provide only the kernel body; MLX generates the complete function signature based on input shapes, dtypes, and template parameters.
- **JIT compilation**: Kernels are compiled on first use and cached for subsequent calls.
- **Zero-copy integration**: Kernels operate directly on MLX array memory.
- **Transform integration**: Custom kernels can be wrapped with `mx.custom_function` to define gradient rules.

Sources: `[mlx/fast.h:71-78]`, `[python/src/fast.cpp:22-77]`, `[python/src/fast.cpp:299-414]`, `[mlx/fast_primitives.h:365-425]`, `[mlx/backend/metal/custom_kernel.cpp:19-104]()`

---

## Metal Kernel API

### Basic Metal Kernel Creation

```mermaid
graph TB
    subgraph "Python_Space"
        USER["UserCode"] --> METAL_KERNEL["mx.fast.metal_kernel()"]
    end
    
    subgraph "Python_Binding_Space"
        METAL_KERNEL --> BINDING["python/src/fast.cpp:299-414"]
        BINDING --> PYCUSTOM["PyCustomKernelFunction<br/>python/src/fast.cpp:22-77"]
    end
    
    subgraph "C++_Core_Space"
        PYCUSTOM --> CPP_METAL["mlx::fast::metal_kernel()"]
        CPP_METAL --> KERNEL_FUNC["CustomKernelFunction<br/>mlx/fast.h:60-69"]
    end
    
    subgraph "Primitive_Dispatch_Space"
        KERNEL_FUNC --> INVOKE["PyCustomKernelFunction::operator()"]
        INVOKE --> CUSTOM_PRIM["CustomKernel<br/>mlx/fast_primitives.h:365-425"]
    end
    
    subgraph "Hardware_Backend_Space"
        CUSTOM_PRIM --> EVAL_GPU["CustomKernel::eval_gpu()<br/>mlx/backend/metal/custom_kernel.cpp:19-120"]
        EVAL_GPU --> DEVICE["metal::device()"]
        DEVICE --> COMPILE["JIT compile source"]
        COMPILE --> DISPATCH["dispatch_threads()"]
    end
```
**Diagram: Metal Kernel Creation and Execution Pipeline (Natural Language to Code Entity Space)**

Sources: `[mlx/fast.h:71-78]`, `[python/src/fast.cpp:22-77]`, `[python/src/fast.cpp:299-414]`, `[mlx/fast_primitives.h:365-425]`, `[mlx/backend/metal/custom_kernel.cpp:19-104]()`

### Function Signature and Parameters

```python
mx.fast.metal_kernel(
    name: str,
    input_names: List[str],
    output_names: List[str],
    source: str,
    header: str = "",
    ensure_row_contiguous: bool = True,
    atomic_outputs: bool = False
) -> Callable
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | str | Kernel name used in generated function and for caching |
| `input_names` | List[str] | Parameter names for inputs in function signature |
| `output_names` | List[str] | Parameter names for outputs in function signature |
| `source` | str | Kernel body (function content only, not signature) |
| `header` | str | Header code included before main function (helpers, includes) |
| `ensure_row_contiguous` | bool | If True, copy inputs to ensure row-contiguous layout |
| `atomic_outputs` | bool | If True, declare outputs as `device atomic<T>*` |

Sources: `[python/src/fast.cpp:298-412]()`

---

## CUDA Kernel API

### CUDA Kernel Creation

The CUDA kernel API mirrors the Metal API with additional support for shared memory:

```python
mx.fast.cuda_kernel(
    name: str,
    input_names: List[str],
    output_names: List[str],
    source: str,
    header: str = "",
    ensure_row_contiguous: bool = True,
    shared_memory: int = 0
) -> Callable
```

**Key Differences from Metal:**
- `shared_memory` parameter specifies dynamic shared memory allocation in bytes.
- Uses NVRTC for JIT compilation via `mlx/backend/cuda/jit_module.cpp` instead of the Metal compiler.
- Outputs cannot be atomic (no `atomic_outputs` parameter).

Sources: `[mlx/fast.h:80-87]`, `[python/src/fast.cpp:416-530]`, `[mlx/backend/cuda/custom_kernel.cpp:142-149]()`

### Precompiled CUDA Kernel API

For advanced use cases, MLX supports running precompiled CUDA kernels from PTX or cubin:

```python
mx.fast.precompiled_cuda_kernel(
    name: str,
    compiled_source: bytes,
    inputs: List[array],
    output_shapes: List[Sequence[int]],
    output_dtypes: List[Dtype],
    scalars: List[Union[bool, int, float]],
    grid: tuple[int, int, int],
    threadgroup: tuple[int, int, int],
    shared_memory: int = 0,
    init_value: Optional[float] = None,
    ensure_row_contiguous: bool = False,
    stream: Optional[StreamOrDevice] = None
) -> List[array]
```

Sources: `[mlx/fast.h:89-101]`, `[python/src/fast.cpp:532-627]()`

---

## Automatic Signature Generation

### Template Generation System

```mermaid
graph TB
    subgraph "Python_Input_Space"
        INPUTS["inputs: List[array]"] --> PARSE["PyCustomKernelFunction::operator()<br/>python/src/fast.cpp:26-72"]
        OUTPUTS["output_dtypes: List[Dtype]"] --> PARSE
        TEMPLATE["template: List[Tuple[str, TemplateArg]]"] --> PARSE
        SOURCE["source: str"] --> PARSE
    end

    subgraph "C++_Signature_Generation_Space"
        PARSE --> CONVERT["Convert to TemplateArg variant<br/>mlx/fast.h:57"]
        CONVERT --> WRITE_SIG["write_signature()<br/>mlx/backend/common/metal_kernel.cpp:52-177"]
        WRITE_SIG --> INPUT_PARAMS["Generate device/constant pointers"]
        WRITE_SIG --> OUTPUT_PARAMS["Generate output pointers/atomics"]
        WRITE_SIG --> SHAPE_PARAMS["Generate shape/strides/ndim"]
        WRITE_SIG --> TEMPLATE_DECL["Generate template <> parameters"]
    end

    subgraph "Compilation_Space"
        TEMPLATE_DECL --> FULL_SIG["Complete Function Signature"]
        FULL_SIG --> INSTANTIATION["Template Instantiation"]
        INSTANTIATION --> KERNEL_SOURCE["Compiled Metal Library / PTX Module"]
    end
```
**Diagram: Signature Generation Process and Code Entities**

Sources: `[python/src/fast.cpp:22-77]`, `[mlx/fast.h:57]`, `[mlx/backend/common/metal_kernel.cpp:52-177]()`

---

## CustomKernel Primitive Implementation

### Primitive Structure and Execution

```mermaid
graph TB
    subgraph "Primitive_Definition_Space"
        PRIM["CustomKernel<br/>mlx/fast_primitives.h:365-425"] --> STATE["State Members:<br/>name_, source_, grid_, threadgroup_,<br/>shape_infos_, ensure_row_contiguous_"]
        PRIM --> EVAL["eval_gpu()<br/>mlx/backend/metal/custom_kernel.cpp:19-120<br/>mlx/backend/cuda/custom_kernel.cpp:164-203"]
    end

    subgraph "Execution_Flow_Space"
        EVAL --> CHECK_CONTIG["check_input()<br/>Ensure row contiguous or copy<br/>mlx/backend/metal/custom_kernel.cpp:33-46"]
        CHECK_CONTIG --> INIT_OUT["fill_gpu() if init_value_<br/>mlx/backend/metal/custom_kernel.cpp:25-31"]
        INIT_OUT --> GET_LIB["d.get_library() / cu::get_jit_module()<br/>mlx/backend/metal/custom_kernel.cpp:50-54"]
        GET_LIB --> ENCODE["CommandEncoder pipeline setup<br/>mlx/backend/metal/custom_kernel.cpp:55-82"]
        ENCODE --> DISPATCH["dispatch_threads()<br/>mlx/backend/metal/custom_kernel.cpp:95-99"]
    end
```
**Diagram: CustomKernel Primitive Execution Structure**

Sources: `[mlx/fast_primitives.h:365-425]`, `[mlx/backend/metal/custom_kernel.cpp:19-120]`, `[mlx/backend/cuda/custom_kernel.cpp:164-203]()`

---

## Integration with Automatic Differentiation

Custom kernels do not automatically define gradient rules. To make a custom kernel differentiable, wrap it with `mx.custom_function` and define the VJP (Value and Jacobian Product):

```python
@mx.custom_function
def my_custom_op(x):
    outputs = forward_kernel(
        inputs=[x],
        output_shapes=[x.shape],
        output_dtypes=[x.dtype],
        grid=grid,
        threadgroup=threadgroup,
    )
    return outputs[0]

@my_custom_op.vjp
def my_custom_op_vjp(primals, cotangent, _):
    x, = primals
    grads = backward_kernel(
        inputs=[x, cotangent],
        output_shapes=[x.shape],
        output_dtypes=[x.dtype],
        grid=grid,
        threadgroup=threadgroup,
    )
    return grads[0]
```

Sources: `[docs/src/dev/custom_metal_kernels.rst:298-446]()`

---

# Page: Neural Network Module (mlx.nn)

# Neural Network Module (mlx.nn)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md)
- [docs/src/python/nn.rst](docs/src/python/nn.rst)
- [docs/src/python/nn/distributed.rst](docs/src/python/nn/distributed.rst)
- [docs/src/python/nn/functions.rst](docs/src/python/nn/functions.rst)
- [docs/src/python/nn/layers.rst](docs/src/python/nn/layers.rst)
- [mlx/backend/cuda/distributed.cu](mlx/backend/cuda/distributed.cu)
- [mlx/distributed/nccl/nccl.cpp](mlx/distributed/nccl/nccl.cpp)
- [python/mlx/nn/__init__.py](python/mlx/nn/__init__.py)
- [python/mlx/nn/layers/__init__.py](python/mlx/nn/layers/__init__.py)
- [python/mlx/nn/layers/activations.py](python/mlx/nn/layers/activations.py)
- [python/mlx/nn/layers/base.py](python/mlx/nn/layers/base.py)
- [python/mlx/nn/layers/distributed.py](python/mlx/nn/layers/distributed.py)
- [python/mlx/nn/layers/normalization.py](python/mlx/nn/layers/normalization.py)
- [python/mlx/nn/layers/positional_encoding.py](python/mlx/nn/layers/positional_encoding.py)
- [python/mlx/nn/utils.py](python/mlx/nn/utils.py)
- [python/tests/mlx_distributed_tests.py](python/tests/mlx_distributed_tests.py)
- [python/tests/nccl_test_distributed.py](python/tests/nccl_test_distributed.py)
- [python/tests/test_nn.py](python/tests/test_nn.py)

</details>



## Purpose and Scope

The `mlx.nn` module provides a PyTorch-like API for building, training, and evaluating neural networks in MLX. It implements a hierarchical module system where models are composed of reusable layers with automatic parameter tracking, gradient computation support, and weight serialization capabilities. 

As a parent page, this section provides a high-level overview of the neural network subsystem. For detailed technical information, refer to the child pages:
- [Module System and Parameter Management](#6.1) — Base `Module` class, parameter tracking, modes, tree operations, and weight serialization.
- [Layers and Activations](#6.2) — Standard neural network layers, transformers, distributed layers, and activation functions.
- [Losses and Training Loop Utilities](#6.3) — Loss functions, reduction semantics, `nn.utils` helpers (`value_and_grad`, `checkpoint`), and training loop patterns.

---

## Neural Network Subsystem Architecture

The following diagram illustrates the relationship between the high-level neural network components provided by `mlx.nn` and their integration with MLX core primitives:

```mermaid
graph TB
    subgraph "mlx.nn Subsystem"
        Module["nn.Module<br/>python/mlx/nn/layers/base.py"]
        Layers["Layers & Activations<br/>python/mlx/nn/layers/"]
        Utils["Training Utilities<br/>python/mlx/nn/utils.py"]
    end
    
    subgraph "mlx.core Subsystem"
        Arrays["mx.array<br/>Lazy Arrays"]
        Grad["mx.value_and_grad<br/>Automatic Differentiation"]
        Compile["mx.compile<br/>JIT Optimization"]
    end
    
    Module --> Layers
    Module --> Arrays
    Utils --> Module
    Utils --> Grad
    Layers --> Compile
```

**Sources:** [python/mlx/nn/layers/base.py:12-57](), [python/mlx/nn/utils.py:12-72](), [python/mlx/nn/layers/__init__.py:57-106]()

---

## 6.1. Module System and Parameter Management

The foundation of `mlx.nn` is the `Module` class [python/mlx/nn/layers/base.py:12](), which inherits from Python's built-in `dict`. Any `mx.array`, `list`, or `dict` assigned as an attribute to a `Module` is automatically tracked as part of its state [python/mlx/nn/layers/base.py:105-115]().

Key capabilities managed at the module level include:
- **Parameter Extraction**: Methods like `parameters()` and `trainable_parameters()` recursively traverse the module tree to collect arrays.
- **Mode Switching**: The `train()` and `eval()` methods toggle training state (affecting layers like dropout and batch normalization) [python/mlx/nn/layers/base.py:63-69]().
- **Freezing**: Parameters can be frozen or unfrozen via `freeze()` and `unfreeze()` to control which weights receive gradients during optimization [python/mlx/nn/layers/base.py:457-560]().
- **Serialization**: Weights can be easily saved and loaded using NumPy `.npz` or `safetensors` formats via `save_weights()` and `load_weights()` [python/mlx/nn/layers/base.py:123-207]().

For detailed information, see [Module System and Parameter Management](#6.1).

**Sources:** [python/mlx/nn/layers/base.py:12-207](), [python/mlx/nn/layers/base.py:457-560]()

---

## 6.2. Layers and Activations

The `mlx.nn` library provides a rich set of built-in building blocks:
- **Linear & Convolutional Layers**: `Linear`, `Bilinear`, `Conv1d/2d/3d`, and transposed convolutions [python/mlx/nn/layers/__init__.py:59-75]().
- **Normalization**: `LayerNorm`, `RMSNorm`, `BatchNorm`, `GroupNorm`, and `InstanceNorm` [python/mlx/nn/layers/__init__.py:76-82]().
- **Regularization & Embedding**: `Dropout`, `Embedding`, and quantized layer variants [python/mlx/nn/layers/__init__.py:73-74]().
- **Sequence & Attention**: Recurrent layers (`RNN`, `LSTM`, `GRU`), `MultiHeadAttention`, `Transformer`, and positional encodings (`RoPE`, `ALiBi`, `SinusoidalPositionalEncoding`) [python/mlx/nn/layers/__init__.py:91-106]().
- **Distributed Layers**: Sharded linear layers and fully sharded module wrappers for distributed training [python/mlx/nn/layers/__init__.py:65-72]().
- **Activation Functions**: Functional and module-based activations including `relu`, `gelu`, `silu`, `softmax`, and `log_softmax` [python/mlx/nn/layers/activations.py:20-170]().

For detailed documentation, see [Layers and Activations](#6.2).

**Sources:** [python/mlx/nn/layers/__init__.py:3-107](), [python/mlx/nn/layers/activations.py:20-170]()

---

## 6.3. Losses and Training Loop Utilities

To facilitate training models built with `mlx.nn`, the library provides high-level training utilities in `mlx.nn.utils`:
- **Loss Functions**: A collection of standard loss functions with customizable reduction semantics.
- **`nn.utils.value_and_grad`**: Automatically binds a model's trainable parameters to a loss function, wrapping `mx.value_and_grad` for seamless gradient computation [python/mlx/nn/utils.py:12-38]().
- **`nn.utils.checkpoint`**: Performs gradient checkpointing to trade compute for memory during backpropagation [python/mlx/nn/utils.py:41-71]().
- **Distributed Training Helpers**: Utilities such as `average_gradients` for synchronizing gradients across distributed ranks [python/mlx/nn/utils.py:99-138]().

For details on loss definitions, gradient checkpointing, and training loop structure, see [Losses and Training Loop Utilities](#6.3).

**Sources:** [python/mlx/nn/utils.py:12-138](), [python/tests/test_nccl_test_distributed.py:141-179]()

---

# Page: Module System and Parameter Management

# Module System and Parameter Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/src/python/nn/functions.rst](docs/src/python/nn/functions.rst)
- [docs/src/python/nn/layers.rst](docs/src/python/nn/layers.rst)
- [docs/src/python/optimizers.rst](docs/src/python/optimizers.rst)
- [docs/src/python/optimizers/common_optimizers.rst](docs/src/python/optimizers/common_optimizers.rst)
- [docs/src/python/optimizers/optimizer.rst](docs/src/python/optimizers/optimizer.rst)
- [docs/src/python/optimizers/schedulers.rst](docs/src/python/optimizers/schedulers.rst)
- [python/mlx/nn/init.py](python/mlx/nn/init.py)
- [python/mlx/nn/layers/__init__.py](python/mlx/nn/layers/__init__.py)
- [python/mlx/nn/layers/activations.py](python/mlx/nn/layers/activations.py)
- [python/mlx/nn/layers/base.py](python/mlx/nn/layers/base.py)
- [python/mlx/nn/layers/normalization.py](python/mlx/nn/layers/normalization.py)
- [python/mlx/nn/layers/pooling.py](python/mlx/nn/layers/pooling.py)
- [python/mlx/nn/layers/positional_encoding.py](python/mlx/nn/layers/positional_encoding.py)
- [python/mlx/optimizers/__init__.py](python/mlx/optimizers/__init__.py)
- [python/mlx/optimizers/optimizers.py](python/mlx/optimizers/optimizers.py)
- [python/mlx/optimizers/schedulers.py](python/mlx/optimizers/schedulers.py)
- [python/mlx/utils.py](python/mlx/utils.py)
- [python/tests/test_init.py](python/tests/test_init.py)
- [python/tests/test_nn.py](python/tests/test_nn.py)
- [python/tests/test_optimizers.py](python/tests/test_optimizers.py)
- [python/tests/test_tree.py](python/tests/test_tree.py)

</details>



The `nn.Module` class provides the foundation for building neural networks in MLX. It implements a hierarchical parameter management system that tracks arrays, handles gradient computation control through freezing/unfreezing, manages training state, provides tree operations, handles initializers, and enables serialization for model weights. All neural network layers and models in MLX inherit from this base class [python/mlx/nn/layers/base.py:12-16]().

## Module Base Class

The `Module` class serves as the foundation for all neural network layers and models in MLX. It inherits from Python's `dict` class, enabling modules to store parameters and sub-modules as key-value pairs while providing specialized functionality for neural network operations [python/mlx/nn/layers/base.py:12-57]().

### Class Hierarchy and Structure

```mermaid
classDiagram
    class Module {
        +dict _no_grad
        +bool _training
        +parameters() dict
        +trainable_parameters() dict
        +children() dict
        +leaf_modules() dict
        +freeze() Module
        +unfreeze() Module
        +train() Module
        +eval() Module
        +update() Module
        +load_weights() Module
        +save_weights() void
    }
    
    class dict {
        +__getitem__()
        +__setitem__()
        +items()
        +keys()
    }
    
    Module --|> dict : inherits
    
    class Linear {
        +mx.array weight
        +mx.array bias
        +__call__(x) mx.array
    }
    
    class Sequential {
        +list layers
        +__call__(x) mx.array
    }
    
    class Dropout {
        +float _p_1
        +bool _training
        +__call__(x) mx.array
    }
    
    Linear --|> Module : extends
    Sequential --|> Module : extends
    Dropout --|> Module : extends
```

Sources: [python/mlx/nn/layers/base.py:12-116](), [python/mlx/nn/layers/linear.py](), [python/mlx/nn/layers/containers.py]()

The `Module` class automatically handles the storage of arrays as parameters through its `__setattr__` method, which intercepts assignments of `mx.array`, `dict`, `list`, and `tuple` objects and stores them in the internal dictionary structure [python/mlx/nn/layers/base.py:105-115]().

## Parameter Management System

The parameter management system distinguishes between all parameters and trainable parameters, enabling fine-grained control over which parts of a model participate in gradient computation.

```mermaid
graph TD
    subgraph "Module Parameter Hierarchy"
        A["Model: Sequential"] --> B["Layer 1: Linear"]
        A --> C["Layer 2: ReLU"] 
        A --> D["Layer 3: Linear"]
        
        B --> E["weight: mx.array"]
        B --> F["bias: mx.array"]
        
        D --> G["weight: mx.array"]
        D --> H["bias: mx.array"]
    end
    
    subgraph "Parameter Access Methods"
        I["parameters()"] --> J["All arrays in hierarchy"]
        K["trainable_parameters()"] --> L["Non-frozen arrays only"]
        M["_no_grad set"] --> N["Frozen parameter names"]
    end
    
    J --> E
    J --> F
    J --> G
    J --> H
    
    L --> E
    L --> F
    L --> G
    N -.-> H
```

Sources: [python/mlx/nn/layers/base.py:63-64]()

### Parameter Filtering and Mapping

The parameter management relies on internal filtering helpers to traverse the module hierarchy and collect parameters or sub-modules [python/mlx/nn/layers/base.py]():

| Method | Purpose |
|--------|---------|
| `parameters()` | Returns all `mx.array` objects in the module hierarchy [python/mlx/nn/layers/base.py]() |
| `trainable_parameters()` | Returns non-frozen arrays only (excluding those in `_no_grad`) [python/mlx/nn/layers/base.py]() |
| `children()` | Returns direct sub-modules [python/mlx/nn/layers/base.py]() |

Sources: [python/mlx/nn/layers/base.py]()

## Freeze and Unfreeze Mechanism

The freeze/unfreeze system controls which parameters participate in gradient computation by maintaining a `_no_grad` set containing the names of frozen parameters [python/mlx/nn/layers/base.py:63]().

```mermaid
graph LR
    subgraph "Freeze Operations"
        A["freeze()"] --> B["Add keys to _no_grad"]
        C["unfreeze()"] --> D["Remove keys from _no_grad"]
    end
    
    subgraph "Parameter States"
        E["Trainable Parameter"] 
        F["Frozen Parameter"]
        G["_no_grad set"]
    end
    
    B --> G
    D --> G
    G -.-> F
    E --> H["Included in gradients"]
    F --> I["Excluded from gradients"]
```

Sources: [python/mlx/nn/layers/base.py:63]()

The freeze mechanism supports recursive operation across module hierarchies and selective freezing by parameter name, enabling flexible training scenarios like fine-tuning specific layer types [python/mlx/nn/layers/base.py]().

## Parameter Initializers (`mlx.nn.init`)

MLX provides a dedicated module `mlx.nn.init` containing standard weight and bias initialization strategies. Initializers are callables that accept an input array (or shape reference) and return a newly initialized `mx.array` [python/mlx/nn/init.py:9-34]().

Common initialization functions include:
- `mlx.nn.init.constant(value)`: Fills an array with a constant value [python/mlx/nn/init.py:9-34]()
- `mlx.nn.init.normal(mean, std)`: Samples from a normal distribution [python/mlx/nn/init.py:37-65]()
- `mlx.nn.init.uniform(low, high)`: Samples from a uniform distribution [python/mlx/nn/init.py:68-96]()
- `mlx.nn.init.glorot_normal()` / `glorot_uniform()`: Xavier/Glorot initializations based on fan-in and fan-out [python/mlx/nn/init.py:149-209]()

Sources: [python/mlx/nn/init.py:1-209]()

## Tree Operations and Module Composition

MLX modules integrate seamlessly with utility functions in `mlx.utils` (`tree_flatten`, `tree_map`, `tree_unflatten`) [python/mlx/utils.py:8-124]() to support arbitrary nesting through Python data structures (`dict`, `list`, `tuple`).

```mermaid
graph TD
    subgraph "Module Composition Example"
        A["Transformer"] --> B["layers: list"]
        B --> C["0: TransformerBlock"]
        B --> D["1: TransformerBlock"]
        B --> E["..."]
        
        C --> F["attention: MultiHeadAttention"]
        C --> G["feed_forward: dict"]
        
        F --> H["q_proj: Linear"]
        F --> I["k_proj: Linear"]
        F --> J["v_proj: Linear"]
        
        G --> K["'linear1': Linear"]
        G --> L["'linear2': Linear"]
    end
    
    subgraph "Traversal Methods"
        M["children()"] --> N["Direct descendants"]
        O["leaf_modules()"] --> P["Modules with no sub-modules"]
        Q["apply_to_modules()"] --> R["Apply function to all modules"]
    end
```

Sources: [python/mlx/nn/layers/base.py](), [python/mlx/utils.py:119-158]()

### Module Navigation and Transformation Methods

| Method | Returns | Use Case |
|--------|---------|----------|
| `children()` | Direct sub-modules only | Building model summaries [python/mlx/nn/layers/base.py]() |
| `leaf_modules()` | Modules with no children | Applying transformations to final layers [python/mlx/nn/layers/base.py]() |
| `modules()` | All modules in hierarchy | Complete model inspection [python/mlx/nn/layers/base.py]() |
| `named_modules()` | (name, module) pairs | Debugging and logging [python/mlx/nn/layers/base.py]() |
| `apply_to_modules()` | Self (chainable) | Apply function to all modules recursively [python/mlx/nn/layers/base.py:405-426]() |

Sources: [python/mlx/nn/layers/base.py:405-467]()

### Applying Functions to Modules

The `apply_to_modules()` method recursively applies a function to all modules in the hierarchy, including the root module [python/mlx/nn/layers/base.py:405-426]().

Sources: [python/mlx/nn/layers/base.py:405-426](), [python/tests/test_nn.py:43-55]()

## State Management and Training Modes

The module system tracks training state through the `_training` attribute, which affects the behavior of layers like `Dropout` and `BatchNorm` [python/mlx/nn/layers/base.py:64]().

### Training State Control

```mermaid
stateDiagram-v2
    [*] --> Training : train(True)
    Training --> Evaluation : eval() / train(False)
    Evaluation --> Training : train(True)
    
    Training : _training = True
    Training : Dropout applies random mask
    Training : BatchNorm updates running stats
    
    Evaluation : _training = False  
    Evaluation : Dropout is identity
    Evaluation : BatchNorm uses running stats
```

Sources: [python/mlx/nn/layers/base.py](), [python/tests/test_nn.py:43-55]()

### Module State Property

The `state` property returns a reference to the module itself (since `Module` inherits from `dict`), providing access to all attributes including parameters, sub-modules, and custom state [python/mlx/nn/layers/base.py:72-82]().

Sources: [python/mlx/nn/layers/base.py:72-82](), [python/tests/test_nn.py:197-201]()

## Weight Persistence System

MLX supports saving and loading model weights in multiple formats, including `.npz`, `.safetensors`, and `.gguf` [python/mlx/nn/layers/base.py:123-224]().

```mermaid
graph LR
    subgraph "Save Operations"
        A["save_weights()"] --> B{File Extension}
        B -->|".npz"| C["mx.savez()"]
        B -->|".safetensors"| D["mx.save_safetensors()"]
        B -->|".gguf"| E["mx.save_gguf()"]
    end
    
    subgraph "Load Operations"
        F["load_weights()"] --> G{Input Type}
        G -->|"File path"| H["mx.load()"]
        G -->|"List of tuples"| I["Direct weight list"]
        
        H --> J["Validation"]
        I --> J
        J --> K["update() with tree_unflatten"]
    end
```

Sources: [python/mlx/nn/layers/base.py:123-224]()

### Weight Loading Validation

The weight loading system performs comprehensive validation when `strict=True` [python/mlx/nn/layers/base.py:179-204]():

| Validation Check | Error Condition | Exception |
|------------------|----------------|-----------|
| Missing parameters | Model has parameters not in loaded weights | `ValueError` [python/mlx/nn/layers/base.py:]() |
| Extra parameters | Weights contain parameters not in model | `ValueError` [python/mlx/nn/layers/base.py:]() |
| Shape mismatch | Parameter shapes don't match | `ValueError` [python/mlx/nn/layers/base.py:]() |
| Type mismatch | Non-array objects in weight data | `ValueError` [python/mlx/nn/layers/base.py:]() |

Sources: [python/mlx/nn/layers/base.py:179-204]()

## Parameter Update System

The `update()` method enables efficient parameter replacement, working recursively throughknife-edge tree operations across the module hierarchy [python/mlx/nn/layers/base.py:304-357](). Optimizers rely on `update()` to apply computed gradients to model parameters [python/mlx/optimizers/optimizers.py:20-30]().

Sources: [python/mlx/nn/layers/base.py:304-357](), [python/mlx/optimizers/optimizers.py:20-30]()

---

# Page: Layers and Activations

# Layers and Activations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md)
- [benchmarks/python/scatter_bench.py](benchmarks/python/scatter_bench.py)
- [docs/src/python/data_types.rst](docs/src/python/data_types.rst)
- [docs/src/python/devices_and_streams.rst](docs/src/python/devices_and_streams.rst)
- [docs/src/python/nn.rst](docs/src/python/nn.rst)
- [docs/src/python/nn/distributed.rst](docs/src/python/nn/distributed.rst)
- [docs/src/python/nn/functions.rst](docs/src/python/nn/functions.rst)
- [docs/src/python/nn/layers.rst](docs/src/python/nn/layers.rst)
- [mlx/backend/cuda/distributed.cu](mlx/backend/cuda/distributed.cu)
- [mlx/backend/metal/conv.cpp](mlx/backend/metal/conv.cpp)
- [mlx/backend/metal/kernels/conv.metal](mlx/backend/metal/kernels/conv.metal)
- [mlx/backend/metal/matmul.h](mlx/backend/metal/matmul.h)
- [mlx/distributed/nccl/nccl.cpp](mlx/distributed/nccl/nccl.cpp)
- [mlx/types/limits.h](mlx/types/limits.h)
- [python/mlx/nn/__init__.py](python/mlx/nn/__init__.py)
- [python/mlx/nn/layers/__init__.py](python/mlx/nn/layers/__init__.py)
- [python/mlx/nn/layers/activations.py](python/mlx/nn/layers/activations.py)
- [python/mlx/nn/layers/base.py](python/mlx/nn/layers/base.py)
- [python/mlx/nn/layers/convolution.py](python/mlx/nn/layers/convolution.py)
- [python/mlx/nn/layers/convolution_transpose.py](python/mlx/nn/layers/convolution_transpose.py)
- [python/mlx/nn/layers/distributed.py](python/mlx/nn/layers/distributed.py)
- [python/mlx/nn/layers/embedding.py](python/mlx/nn/layers/embedding.py)
- [python/mlx/nn/layers/linear.py](python/mlx/nn/layers/linear.py)
- [python/mlx/nn/layers/normalization.py](python/mlx/nn/layers/normalization.py)
- [python/mlx/nn/layers/positional_encoding.py](python/mlx/nn/layers/positional_encoding.py)
- [python/mlx/nn/layers/quantized.py](python/mlx/nn/layers/quantized.py)
- [python/mlx/nn/layers/recurrent.py](python/mlx/nn/layers/recurrent.py)
- [python/mlx/nn/layers/transformer.py](python/mlx/nn/layers/transformer.py)
- [python/mlx/nn/layers/upsample.py](python/mlx/nn/layers/upsample.py)
- [python/mlx/nn/utils.py](python/mlx/nn/utils.py)
- [python/tests/mlx_distributed_tests.py](python/tests/mlx_distributed_tests.py)
- [python/tests/nccl_test_distributed.py](python/tests/nccl_test_distributed.py)
- [python/tests/test_conv.py](python/tests/test_conv.py)
- [python/tests/test_conv_transpose.py](python/tests/test_conv_transpose.py)
- [python/tests/test_nn.py](python/tests/test_nn.py)
- [python/tests/test_upsample.py](python/tests/test_upsample.py)
- [tests/utils_tests.cpp](tests/utils_tests.cpp)

</details>



This page documents the standard neural network layers and activation functions provided by the `mlx.nn` module. These are the building blocks for constructing neural networks in MLX, all inheriting from the `Module` base class.

For information about the Module system, parameter management, and training/evaluation modes, see [Module System and Parameter Management](6.1). For quantized versions of layers, see [Quantization](7). For optimized implementations of attention and normalization, see [Fast Operations and Custom Kernels](5).

## Layer Categories

MLX provides layers organized into several functional categories:

| Category | Layers | Purpose |
|----------|--------|---------|
| **Linear** | `Linear`, `Bilinear`, `Identity` | Affine transformations and matrix operations |
| **Convolutional** | `Conv1d`, `Conv2d`, `Conv3d`, `ConvTranspose1d/2d/3d` | Spatial feature extraction |
| **Normalization** | `LayerNorm`, `RMSNorm`, `BatchNorm`, `GroupNorm`, `InstanceNorm` | Feature normalization and stabilization |
| **Dropout** | `Dropout`, `Dropout2d`, `Dropout3d` | Regularization through random masking |
| **Embedding** | `Embedding`, `QuantizedEmbedding` | Token-to-vector mapping |
| **Pooling** | `MaxPool1d/2d/3d`, `AvgPool1d/2d/3d` | Spatial downsampling |
| **Recurrent** | `RNN`, `LSTM`, `GRU` | Sequential data processing |
| **Positional** | `RoPE`, `ALiBi`, `SinusoidalPositionalEncoding` | Position information encoding |
| **Transformer** | `MultiHeadAttention`, `Transformer`, `TransformerEncoder/Decoder` | Attention-based architectures |

Sources: [python/mlx/nn/layers/__init__.py:1-106](), [python/mlx/nn/layers/quantized.py:98-154]()

## Layer and Activation Architecture

```mermaid
graph TB
    subgraph "Base Module System"
        Module["Module (base.py)"]
    end
    
    subgraph "Core Layers"
        Linear["Linear (linear.py)"]
        Bilinear["Bilinear (linear.py)"]
        Identity["Identity (linear.py)"]
        Embedding["Embedding (embedding.py)"]
        QEmbedding["QuantizedEmbedding (quantized.py)"]
    end
    
    subgraph "Convolutional Layers"
        Conv1d["Conv1d/2d/3d (convolution.py)"]
        ConvTranspose["ConvTranspose1d/2d/3d (convolution_transpose.py)"]
    end
    
    subgraph "Normalization Layers"
        LayerNorm["LayerNorm"]
        BatchNorm["BatchNorm"]
        GroupNorm["GroupNorm"]
        InstanceNorm["InstanceNorm"]
        RMSNorm["RMSNorm"]
    end
    
    subgraph "Regularization Layers"
        Dropout["Dropout"]
        Dropout2d["Dropout2d"]
        Dropout3d["Dropout3d"]
    end
    
    subgraph "Activation Functions"
        FunctionalAct["Functional (activations.py)<br/>relu(), gelu(), etc."]
        ModuleAct["Module (activations.py)<br/>ReLU(), GELU(), etc."]
    end
    
    Module --> Linear
    Module --> Bilinear
    Module --> Identity
    Module --> Embedding
    Module --> QEmbedding
    Module --> Conv1d
    Module --> ConvTranspose
    Module --> LayerNorm
    Module --> BatchNorm
    Module --> GroupNorm
    Module --> InstanceNorm
    Module --> RMSNorm
    Module --> Dropout
    Module --> Dropout2d
    Module --> Dropout3d
    Module --> ModuleAct
    
    FunctionalAct -.decorated_by.-> ModuleAct
```

Sources: [python/mlx/nn/layers/base.py:12-62](), [python/mlx/nn/layers/__init__.py:1-106](), [python/mlx/nn/layers/activations.py:11-16]()

## Core Layers

### Linear Layer

The `Linear` layer applies an affine transformation to the input:

**Mathematical Definition:**
$$y = xW^\top + b$$

where $W$ has shape `[output_dims, input_dims]` and $b$ has shape `[output_dims]`.

Sources: [python/mlx/nn/layers/linear.py:1-100]()

### Bilinear Layer

The `Bilinear` layer applies a bilinear transformation combining two inputs:

**Mathematical Definition:**
$$y_i = x_1^\top W_i x_2 + b_i$$

where $W$ has shape `[output_dims, input2_dims, input1_dims]` and $i$ indexes the output dimension.

Sources: [python/mlx/nn/layers/linear.py:101-179]()

### Identity Layer

The `Identity` layer is a placeholder that returns its input unchanged. It is useful for architectural patterns where a layer is optional.

Sources: [python/mlx/nn/layers/linear.py:1-24]()

## Embedding Layer

The `Embedding` layer implements a lookup table mapping integer tokens to vectors:

**Mathematical Definition:**
$$\text{Embedding}(x) = W[x]$$

**Quantized Embedding:**
The `QuantizedEmbedding` class allows for a quantized weight matrix. It includes a `from_embedding` classmethod to convert standard embeddings to quantized ones [python/mlx/nn/layers/quantized.py:103-183](). It uses `mx.dequantize` during the forward pass [python/mlx/nn/layers/quantized.py:149-158]().

Sources: [python/mlx/nn/layers/embedding.py:1-53](), [python/mlx/nn/layers/quantized.py:103-183]()

## Normalization Layers

Normalization layers stabilize training by controlling the distribution of activations.

| Layer | Formula / Mechanism | Source |
|-------|---------------------|--------|
| **LayerNorm** | $\frac{x - E[x]}{\sqrt{\text{Var}[x] + \epsilon}} \cdot \gamma + \beta$ | [python/mlx/nn/layers/normalization.py:84-129]() |
| **BatchNorm** | Tracks running statistics using momentum | [python/mlx/nn/layers/normalization.py:1-200]() |
| **RMSNorm** | $\frac{x}{\sqrt{E[x^2] + \epsilon}} \cdot \gamma$ | [python/mlx/nn/layers/normalization.py:131-165]() |
| **GroupNorm** | Divides channels into groups across feature dimensions | [python/mlx/nn/layers/normalization.py:167-210]() |
| **InstanceNorm** | Normalizes across spatial dimensions per instance and channel | [python/mlx/nn/layers/normalization.py:9-82]() |

Sources: [python/mlx/nn/layers/normalization.py:1-413]()

## Convolutional Layers

Convolutional layers perform spatial feature extraction using sliding kernels.

**GPU Implementation (Metal):**
On Metal backends, convolutions are dispatched to explicit unfolding kernels (`naive_unfold_Nd`) [mlx/backend/metal/conv.cpp:113-179](), [mlx/backend/metal/kernels/conv.metal:18-79]() or Winograd-optimized routines depending on parameters and working set limits [mlx/backend/metal/conv.cpp:51-111]().

Sources: [mlx/backend/metal/conv.cpp:1-1806](), [mlx/backend/metal/kernels/conv.metal:1-712]()

## Activation Functions

Activation functions are defined as compiled functional forms and then wrapped into `Module` classes using the `_make_activation_module` decorator [python/mlx/nn/layers/activations.py:11-16]().

### Common Activations

```mermaid
graph LR
    subgraph "Activation Types"
        Simple["Simple Element-wise"]
        Approx["Approximations"]
        Gated["Gated Units"]
    end
    
    Simple --> ReLU["relu()<br/>mx.maximum(x, 0)"]
    Simple --> Sigmoid["sigmoid()<br/>mx.sigmoid(x)"]
    Simple --> Softplus["softplus()<br/>mx.logaddexp(x, 0)"]
    
    Approx --> GELU["gelu()<br/>Gaussian Error Linear Unit"]
    Approx --> GELU_A["gelu_approx()<br/>Tanh-based"]
    Approx --> GELU_F["gelu_fast_approx()<br/>Sigmoid-based"]
    
    Gated --> GLU["glu()<br/>a * sigmoid(b)"]
```

**GELU Variants:**
- `gelu`: Exact computation using `mx.erf` [python/mlx/nn/layers/activations.py:158-170]().
- `gelu_approx`: Tanh-based approximation with max error < 0.0005 [python/mlx/nn/layers/activations.py:173-187]().
- `gelu_fast_approx`: Sigmoid-based approximation [python/mlx/nn/layers/activations.py:190-208]().

**Other Notable Activations:**
- `softsign`: $x / (1 + |x|)$ [python/mlx/nn/layers/activations.py:106-112]().
- `celu`: Continuously Differentiable ELU [python/mlx/nn/layers/activations.py:129-136]().
- `step`: Binary step activation at a given `threshold` [python/mlx/nn/layers/activations.py:227-243]().

Sources: [python/mlx/nn/layers/activations.py:1-673]()

## Positional Encodings

MLX provides specialized layers for injecting position information into Transformer architectures.

- **RoPE (Rotary Positional Encoding):** Rotates pairs of elements. Supports "traditional" (consecutive pairs) and a more efficient strided implementation via `mx.fast.rope` [python/mlx/nn/layers/positional_encoding.py:10-54]().
- **SinusoidalPositionalEncoding:** Uses fixed sin/cos frequencies. Embedding dimension must be even [python/mlx/nn/layers/positional_encoding.py:57-127]().
- **ALiBi:** Implements "Attention with Linear Biases" by creating a distance-based mask for attention scores [python/mlx/nn/layers/positional_encoding.py:129-190]().

Sources: [python/mlx/nn/layers/positional_encoding.py:1-219]()

---

# Page: Losses and Training Loop Utilities

# Losses and Training Loop Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/examples/llama-inference.rst](docs/src/examples/llama-inference.rst)
- [docs/src/examples/mlp.rst](docs/src/examples/mlp.rst)
- [docs/src/python/nn.rst](docs/src/python/nn.rst)
- [docs/src/python/nn/distributed.rst](docs/src/python/nn/distributed.rst)
- [docs/src/python/nn/losses.rst](docs/src/python/nn/losses.rst)
- [mlx/backend/cuda/distributed.cu](mlx/backend/cuda/distributed.cu)
- [mlx/distributed/nccl/nccl.cpp](mlx/distributed/nccl/nccl.cpp)
- [python/mlx/nn/__init__.py](python/mlx/nn/__init__.py)
- [python/mlx/nn/layers/distributed.py](python/mlx/nn/layers/distributed.py)
- [python/mlx/nn/layers/dropout.py](python/mlx/nn/layers/dropout.py)
- [python/mlx/nn/losses.py](python/mlx/nn/losses.py)
- [python/mlx/nn/utils.py](python/mlx/nn/utils.py)
- [python/tests/mlx_distributed_tests.py](python/tests/mlx_distributed_tests.py)
- [python/tests/nccl_test_distributed.py](python/tests/nccl_test_distributed.py)
- [python/tests/test_losses.py](python/tests/test_losses.py)

</details>



This page documents the neural network loss functions provided in `mlx.nn.losses`, reduction semantics, regularization layers such as dropout, and training utilities in `mlx.nn.utils` (including `value_and_grad`, `checkpoint`, and gradient management). These modules bridge raw tensor manipulation with structured machine learning training pipelines.

---

## 1. Loss Functions and Reduction Semantics (`mlx.nn.losses`)

The `mlx.nn.losses` module supplies common loss functions for classification, regression, and distribution comparison [docs/src/python/nn/losses.rst:5-25](). All loss functions share a unified design, accepting predicted values/logits and ground truth targets, and supporting configurable reduction semantics.

### Reduction Semantics

Every loss function delegates its reduction step to an internal helper function `_reduce` defined in `python/mlx/nn/losses.py` [python/mlx/nn/losses.py:11-21](). The `Reduction` type accepts three literal values:

*   `"none"`: Returns the unreduced loss array with the same batch/element structure as the input.
*   `"mean"`: Computes the scalar average over all elements of the loss array via `mx.mean(loss)` [python/mlx/nn/losses.py:15-16]().
*   `"sum"`: Computes the scalar sum over all elements via `mx.sum(loss)` [python/mlx/nn/losses.py:17-18]().

```python
Reduction = Literal["none", "mean", "sum"]

def _reduce(loss: mx.array, reduction: Reduction = "none"):
    if reduction not in get_args(Reduction):
        raise ValueError(f"Invalid reduction. Must be one of {get_args(Reduction)}.")

    if reduction == "mean":
        return mx.mean(loss)
    elif reduction == "sum":
        return mx.sum(loss)
    elif reduction == "none":
        return loss
```
*[python/mlx/nn/losses.py:8-21]*

### Cross Entropy and Binary Cross Entropy

*   **`cross_entropy`**: Computes cross-entropy loss between unnormalized `logits` and `targets` [python/mlx/nn/losses.py:23-32](). Targets can be class indices (integers) or probability/one-hot distributions [python/mlx/nn/losses.py:36-41](). It supports `label_smoothing` and custom reduction modes [python/mlx/nn/losses.py:28-29](). On CUDA devices with integer targets and no label smoothing, it dispatches to an optimized fused kernel `mx.fast.cross_entropy` [python/mlx/nn/losses.py:98-110]().
*   **`binary_cross_entropy`**: Computes binary cross-entropy loss between `inputs` and binary `targets` in $\{0, 1\}$ [python/mlx/nn/losses.py:144-162](). By default (`with_logits=True`), it expects pre-sigmoid logits for superior numerical stability and performance [python/mlx/nn/losses.py:148-155]().

```mermaid
graph TD
    A["Input Logits & Targets"] --> B{{"Target Type?"}}
    B -->|Class Indices| C["Take Along Axis / LogSumExp"]
    B -->|Probabilities| D["Elementwise Sum & LogSumExp"]
    C --> E["Optional Label Smoothing"]
    D --> E
    E --> F{"Reduction Type?"}
    F -->|none| G["Return Loss Array"]
    F -->|mean| H["mx.mean(loss)"]
    F -->|sum| I["mx.sum(loss)"]

    subcode ["python/mlx/nn/losses.py"]
    style subcode fill:none
```
*Sources: [python/mlx/nn/losses.py:11-142]*, [python/tests/test_losses.py:12-94]*

---

## 2. Regularization and Dropout Layers

To prevent overfitting, `mlx.nn` implements standard dropout regularization classes in `python/mlx/nn/layers/dropout.py` [python/mlx/nn/layers/dropout.py:7-139]().

### Dropout Implementation

The `Dropout` layer zeroes out elements randomly with probability $p$ during training, scaling the surviving elements by $\frac{1}{1-p}$ to maintain the expected value ($\mathbb{E}[x]$) [python/mlx/nn/layers/dropout.py:7-12]():

```python
class Dropout(Module):
    def __init__(self, p: float = 0.5):
        super().__init__()
        if p < 0 or p >= 1:
            raise ValueError(f"The dropout probability {p} is not in [0, 1)")
        self._p_1 = 1 - p

    def __call__(self, x: mx.array) -> mx.array:
        if self._p_1 == 1 or not self.training:
            return x
        mask = mx.random.bernoulli(self._p_1, x.shape)
        return (mask * x) * (1 / self._p_1)
```
*[python/mlx/nn/layers/dropout.py:7-36]*

*   **`Dropout2d` & `Dropout3d`**: Apply channel-wise dropout for 2D (`NHWC`/`HWC`) and 3D (`NDHWC`/`DHWC`) inputs respectively [python/mlx/nn/layers/dropout.py:38-139](). Rather than dropping individual scalar elements, they broadcast zero-masks across entire feature channels, which is effective for correlated spatial/volumetric maps [python/mlx/nn/layers/dropout.py:48-52]().
*   **Evaluation Mode Behavior**: When `self.training` is `False`, all dropout layers act as identity mappings (`return x`) [python/mlx/nn/layers/dropout.py:30-31]().

Sources: [python/mlx/nn/layers/dropout.py:7-140]*

---

## 3. Training Utilities (`mlx.nn.utils`)

The `mlx.nn.utils` module simplifies training boilerplate by integrating MLX’s functional transformations with stateful `Module` instances [python/mlx/nn/utils.py:1-71]().

### Value and Gradient Transformation (`value_and_grad`)

High-order transforms like `mx.value_and_grad` expect pure functions where parameters are passed explicitly as arguments. `mlx.nn.utils.value_and_grad` automatically extracts a model's trainable parameters and injects them via `Module.update()` [python/mlx/nn/utils.py:12-38]().

```python
def value_and_grad(model: Module, fn: Callable):
    def inner_fn(params, *args, **kwargs):
        model.update(params)
        return fn(*args, **kwargs)

    value_grad_fn = mx.value_and_grad(inner_fn)

    @wraps(fn)
    def wrapped_value_grad_fn(*args, **kwargs):
        value, grad = value_grad_fn(model.trainable_parameters(), *args, **kwargs)
        return value, grad

    return wrapped_value_grad_fn
```
*[python/mlx/nn/utils.py:12-38]*

### Gradient Checkpointing (`checkpoint`)

To reduce memory consumption during deep model training, `checkpoint` wraps a module or callable to discard intermediate activations during the forward pass and recompute them on-the-fly during the backward pass [python/mlx/nn/utils.py:41-71]().

```python
def checkpoint(module: Module, fn: Optional[Callable] = None):
    if fn is None:
        fn = module

    def inner_fn(params, *args, **kwargs):
        module.update(params)
        return fn(*args, **kwargs)

    checkpointed_fn = mx.checkpoint(inner_fn)

    @wraps(fn)
    def wrapped_checkpointed_fn(*args, **kwargs):
        return checkpointed_fn(model.trainable_parameters(), *args, **kwargs)

    return wrapped_checkpointed_fn
```
*[python/mlx/nn/utils.py:41-71]*

Sources: [python/mlx/nn/utils.py:1-71]*, [docs/src/python/nn.rst:139-171]*

---

## 4. Typical Training Loop Pattern

A complete training iteration in MLX combines module instantiation, loss calculation via `mlx.nn.losses`, gradient computation via `mlx.nn.utils.value_and_grad`, and parameter updates.

```mermaid
graph TD
    A["Model Instance mlp = MLP()"] --> B["Define Loss Function l2_loss(x, y)"]
    B --> C["Create Value & Grad Transform loss_and_grad = nn.value_and_grad(mlp, l2_loss)"]
    C --> D["Forward & Backward Pass: loss, grads = loss_and_grad(x, y)"]
    D --> E["Optimizer Step: params = optimizer.apply(grads, mlp.parameters())"]
    E --> F["Update Model Weights: mlp.update(params)"]

    subcode ["Training Loop Flow"]
    style subcode fill:none
```
*Sources: [docs/src/python/nn.rst:20-66]*, [python/mlx/nn/utils.py:12-38]*

### Code Integration Example

```python
import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim

# 1. Initialize model and optimizer
model = nn.Linear(10, 2)
optimizer = optim.SGD(learning_rate=0.01)

# 2. Define loss function
def loss_fn(x, targets):
    logits = model(x)
    return nn.losses.cross_entropy(logits, targets, reduction="mean")

# 3. Wrap with nn.utils.value_and_grad
grad_fn = nn.value_and_grad(model, loss_fn)

# 4. Training step
x = mx.random.normal((32, 10))
targets = mx.randint(0, 2, (32,))

loss, grads = grad_fn(x, targets)
optimizer.update(model, grads)
mx.eval(model.parameters(), loss)
```

Sources: [docs/src/python/nn.rst:20-66]*, [python/mlx/nn/utils.py:12-38]*

---

# Page: Quantization

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/metal/kernels/fp_quantized.h](mlx/backend/metal/kernels/fp_quantized.h)
- [mlx/backend/metal/kernels/fp_quantized.metal](mlx/backend/metal/kernels/fp_quantized.metal)
- [mlx/backend/metal/kernels/fp_quantized_nax.h](mlx/backend/metal/kernels/fp_quantized_nax.h)
- [mlx/backend/metal/kernels/quantized.h](mlx/backend/metal/kernels/quantized.h)
- [mlx/backend/metal/kernels/quantized.metal](mlx/backend/metal/kernels/quantized.metal)
- [mlx/backend/metal/kernels/quantized_nax.h](mlx/backend/metal/kernels/quantized_nax.h)
- [mlx/backend/metal/quantized.cpp](mlx/backend/metal/quantized.cpp)
- [python/tests/test_quantized.py](python/tests/test_quantized.py)

</details>



Quantization reduces the precision of neural network weights to decrease memory usage and accelerate inference. MLX provides a flexible quantization system supporting multiple bit widths (2, 3, 4, 5, 6, 8 bits) and quantization modes (affine, MXFP4, MXFP8, NVFP4). The system is designed for efficient matrix multiplication with quantized weights while maintaining reasonable accuracy across different hardware backends.

For neural network layer integration, see [Neural Network Module (mlx.nn)](#6). For the underlying primitive system, see [Primitives System and Backend Dispatch](#2.3).

## Quantization API and Modes

The quantization system exposes three primary operations: `quantize()` converts full-precision weights to quantized format, `dequantize()` reconstructs approximate full-precision values, and `quantized_matmul()` performs efficient matrix multiplication using quantized weights.

```mermaid
graph TB
    subgraph "Quantization Modes"
        Affine["Affine Mode<br/>(default)"]
        MXFP4["MXFP4 Mode<br/>(microscaling FP4)"]
        MXFP8["MXFP8 Mode<br/>(microscaling FP8)"]
        NVFP4["NVFP4 Mode<br/>(NVIDIA FP4)"]
    end
    
    subgraph "Affine Parameters"
        AffineGS["Group Size: 32, 64, 128"]
        AffineBits["Bits: 2, 3, 4, 5, 6, 8"]
        AffineOutputs["Outputs: w_q, scales, biases"]
    end
    
    subgraph "MXFP4 Parameters"
        MXFP4GS["Group Size: 32 (fixed)"]
        MXFP4Bits["Bits: 4 (fixed)"]
        MXFP4Outputs["Outputs: w_q, scales"]
    end
    
    subgraph "MXFP8 Parameters"
        MXFP8GS["Group Size: 32 (fixed)"]
        MXFP8Bits["Bits: 8 (fixed)"]
        MXFP8Outputs["Outputs: w_q, scales"]
    end
    
    subgraph "NVFP4 Parameters"
        NVFP4GS["Group Size: 16 (fixed)"]
        NVFP4Bits["Bits: 4 (fixed)"]
        NVFP4Outputs["Outputs: w_q, scales"]
    end
    
    Affine --> AffineGS
    Affine --> AffineBits
    Affine --> AffineOutputs
    
    MXFP4 --> MXFP4GS
    MXFP4 --> MXFP4Bits
    MXFP4 --> MXFP4Outputs
    
    MXFP8 --> MXFP8GS
    MXFP8 --> MXFP8Bits
    MXFP8 --> MXFP8Outputs
    
    NVFP4 --> NVFP4GS
    NVFP4 --> NVFP4Bits
    NVFP4 --> NVFP4Outputs
```

For detailed API definitions, group size and bit configurations, and layer integration via `to_quantized()`, see [Quantization API and Modes](#7.1).

Sources: [python/tests/test_quantized.py:11-196]()

#### Affine Quantization

Affine quantization is the default mode, providing flexible configuration of group size and bit width. Each group of values shares a common scale and bias.

| Parameter | Valid Values | Default |
|-----------|--------------|---------|
| `group_size` | 32, 64, 128 | 64 |
| `bits` | 2, 3, 4, 5, 6, 8 | 4 |
| Outputs | `w_q`, `scales`, `biases` | - |

Sources: [python/tests/test_quantized.py:11-28](), [mlx/backend/metal/quantized.cpp:31-35]()

#### Microscaling Formats (MXFP4/MXFP8/NVFP4)

Microscaling floating point formats use a shared exponent per group with individual mantissas. NVFP4 (NVIDIA FP4) additionally supports a `global_scale` parameter on compatible backends.

| Mode | Group Size | Bits | Outputs |
|------|------------|------|---------|
| MXFP4 | 32 (fixed) | 4 (fixed) | `w_q`, `scales` |
| MXFP8 | 32 (fixed) | 8 (fixed) | `w_q`, `scales` |
| NVFP4 | 16 (fixed) | 4 (fixed) | `w_q`, `scales` |

Sources: [python/tests/test_quantized.py:54-175]()

## System Architecture

The quantization system consists of primitives that implement quantization, dequantization, and quantized matrix multiplication operations.

```mermaid
graph TB
    subgraph "Python API"
        PyQuantize["mx.quantize()"]
        PyDequantize["mx.dequantize()"]
        PyQMM["mx.quantized_matmul()"]
        PyGatherQMM["mx.gather_qmm()"]
        PyQQMM["mx.qqmm()"]
    end
    
    subgraph "Primitives Layer"
        QuantizePrim["fast::Quantize"]
        QuantizedMatmul["QuantizedMatmul"]
        GatherQMM["GatherQMM"]
        QQMatmul["QQMatmul"]
    end
    
    subgraph "Backend Eval Dispatch"
        MetalEval["Metal Backend Eval"]
        CUDAEval["CUDA Backend Eval"]
    end
    
    PyQuantize --> QuantizePrim
    PyDequantize --> QuantizePrim
    PyQMM --> QuantizedMatmul
    PyGatherQMM --> GatherQMM
    PyQQMM --> QQMatmul
    
    QuantizePrim --> MetalEval
    QuantizedMatmul --> MetalEval
    QQMatmul --> CUDAEval
```

Sources: [mlx/backend/metal/quantized.cpp:20-53]()

### Primitive Classes

The quantization system uses specialized primitive classes to track operations in the computation graph:

| Primitive | Purpose | Implementation (Metal) | Implementation (CUDA) |
|-----------|---------|------------------------|-----------------------|
| `fast::Quantize` | Quantize/dequantize | [mlx/backend/metal/quantized.cpp:20-35]() | [python/tests/test_quantized.py:10-40]() |
| `QuantizedMatmul` | Matmul with quantized weights | [mlx/backend/metal/quantized.cpp:38-52]() | [python/tests/test_quantized.py:43-52]() |
| `GatherQMM` | Indexed quantized matmul | [mlx/backend/metal/quantized.cpp:181-196]() | [python/tests/test_quantized.py:43-52]() |
| `QQMatmul` | Matmul with both inputs quantized | N/A | [python/tests/test_quantized.py:23-41]() |

Sources: [mlx/backend/metal/quantized.cpp:20-83]()

## Metal Backend Implementation

For details on Metal quantized kernels, dispatch logic, NAX optimizations, and template instantiation systems, see [Metal Backend Implementation](#7.2).

The Metal backend implements quantized operations using specialized kernels optimized for Apple Silicon GPUs. It uses a dispatch strategy that selects between matrix-vector (`qmv`), vector-matrix (`qvm`), and matrix-matrix (`qmm`) variants based on problem size and alignment.

### Metal Dispatch Strategy

```mermaid
graph TD
    Start["QuantizedMatmul::eval_gpu()"]
    CheckM["M >= vector_limit?"]
    CheckTranspose["transpose?"]
    CheckK["K == 64 or 128?"]
    
    QMM["qmm_t/n<br/>matrix-matrix"]
    QMV_Quad["qmv_quad<br/>small K optimization"]
    QMV["qmv<br/>standard vector"]
    QVM["qvm<br/>standard vector-matrix"]
    
    Start --> CheckM
    CheckM -->|Yes| QMM
    CheckM -->|No| CheckTranspose
    CheckTranspose -->|Yes| CheckK
    CheckK -->|Yes| QMV_Quad
    CheckK -->|No| QMV
    CheckTranspose -->|No| QVM
```

Sources: [mlx/backend/metal/quantized.cpp:85-143]()

## CUDA Backend Support

For details on CUDA quantization implementations, SM architectures, and cuBLAS integration, see [CUDA Backend Support](#7.3).

The CUDA backend supports quantized operations using a tiered implementation strategy. It leverages Tensor Cores on SM80 (Ampere) and SM90 (Hopper) architectures for high-performance matrix multiplication.

### CUDA Implementation Tiers

| Tier | Hardware | Implementation |
|------|----------|----------------|
| **SM90+** | Hopper | `qmm_sm90` (uses TMA and Hopper-specific instructions) |
| **SM80+** | Ampere | `qmm_sm80` (uses CUTLASS/CuTe Tensor Core abstractions) |
| **Generic** | All | `qmm_naive` and `qmv` (standard CUDA kernels) |

Sources: [python/tests/test_quantized.py:43-53]()

### QQMatmul (Quantized-Quantized Matmul)

On advanced CUDA architectures, MLX supports `QQMatmul` where both inputs are quantized. This requires repacking scales into a specialized tiled layout for Tensor Core consumption.

```mermaid
graph LR
    subgraph "QQMM Input Prep"
        X["x (fp)"] --> QX["quantize_input"]
        W["w (fp)"] --> QW["quantize_input"]
    end
    
    subgraph "Scale Swizzling"
        SX["scales_x"] --> SWZ_X["pad_and_swizzle_scales"]
        SW["scales_w"] --> SWZ_W["pad_and_swizzle_scales"]
    end
    
    subgraph "Kernel Execution"
        SWZ_X --> QQMM["qqmm_impl"]
        SWZ_W --> QQMM
        QX --> QQMM
        QW --> QQMM
    end
```

Sources: [python/tests/test_quantized.py:10-53]()

## Automatic Differentiation Support

Quantized operations support automatic differentiation through VJP (vector-Jacobian product) primitives. Gradients flow through the input and, in affine mode, through the quantization scales and biases.

| Operation | Gradient Support | Notes |
|-----------|------------------|-------|
| `quantized_matmul` | Input gradients (x) | Supported on all backends |
| `quantized_matmul` | Scale/bias gradients | Supported for Affine mode only |
| MXFP4/MXFP8/NVFP4 | Scale gradients | Not supported (raises ValueError) |

Sources: [python/tests/test_quantized.py:81-102]()

---

# Page: Quantization API and Modes

# Quantization API and Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/cpu/quantized.cpp](mlx/backend/cpu/quantized.cpp)
- [mlx/backend/cpu/unary_ops.h](mlx/backend/cpu/unary_ops.h)
- [mlx/backend/metal/kernels/complex.h](mlx/backend/metal/kernels/complex.h)
- [mlx/backend/metal/kernels/fp4.h](mlx/backend/metal/kernels/fp4.h)
- [mlx/backend/metal/kernels/fp8.h](mlx/backend/metal/kernels/fp8.h)
- [mlx/backend/metal/kernels/fp_quantized.h](mlx/backend/metal/kernels/fp_quantized.h)
- [mlx/backend/metal/kernels/fp_quantized.metal](mlx/backend/metal/kernels/fp_quantized.metal)
- [mlx/backend/metal/kernels/fp_quantized_nax.h](mlx/backend/metal/kernels/fp_quantized_nax.h)
- [mlx/backend/metal/kernels/quantized.h](mlx/backend/metal/kernels/quantized.h)
- [mlx/backend/metal/kernels/quantized.metal](mlx/backend/metal/kernels/quantized.metal)
- [mlx/backend/metal/kernels/quantized_nax.h](mlx/backend/metal/kernels/quantized_nax.h)
- [mlx/backend/metal/kernels/unary_ops.h](mlx/backend/metal/kernels/unary_ops.h)
- [mlx/backend/metal/quantized.cpp](mlx/backend/metal/quantized.cpp)
- [python/mlx/nn/layers/embedding.py](python/mlx/nn/layers/embedding.py)
- [python/mlx/nn/layers/linear.py](python/mlx/nn/layers/linear.py)
- [python/mlx/nn/layers/quantized.py](python/mlx/nn/layers/quantized.py)
- [python/mlx/nn/layers/recurrent.py](python/mlx/nn/layers/recurrent.py)
- [python/tests/test_quantized.py](python/tests/test_quantized.py)

</details>



This page documents MLX's quantization API, which enables efficient low-precision computation for model inference. Quantization reduces memory usage and accelerates computation by representing weights with fewer bits than standard floating-point formats. For implementation details of the quantized kernels and operations, see [Metal Backend Implementation](#7.2).

## Overview

MLX provides quantization operations that compress floating-point weights into low-bit representations with associated scaling factors. The quantization system supports multiple modes with different precision-memory tradeoffs and constraints, implemented across CPU and GPU backends.

### Quantization Modes

Diagram: Quantization Modes Hierarchy
```mermaid
graph TB
    subgraph "Affine Quantization"
        AffineInput["Input: float tensor"]
        AffineQuant["Quantize with scales + biases"]
        AffineOutput["Output: (quantized, scales, biases)"]
        AffineInput --> AffineQuant
        AffineQuant --> AffineOutput
        AffineBits["Bits: 2, 3, 4, 5, 6, 8"]
        AffineGroup["Group size: 32, 64, 128"]
    end
    
    subgraph "MXFP4 Quantization"
        MXInput["Input: float tensor"]
        MXQuant["Quantize with shared exponent"]
        MXOutput["Output: (quantized, scales)"]
        MXInput --> MXQuant
        MXQuant --> MXOutput
        MXBits["Bits: 4 only"]
        MXGroup["Group size: 32 only"]
    end

    subgraph "MXFP8 Quantization"
        MXFP8Input["Input: float tensor"]
        MXFP8Quant["Quantize with shared exponent"]
        MXFP8Output["Output: (quantized, scales)"]
        MXFP8Input --> MXFP8Quant
        MXFP8Quant --> MXFP8Output
        MXFP8Bits["Bits: 8 only"]
        MXFP8Group["Group size: 32 only"]
    end

    subgraph "NVFP4 Quantization"
        NVFP4Input["Input: float tensor"]
        NVFP4Quant["Quantize with shared exponent"]
        NVFP4Output["Output: (quantized, scales)"]
        NVFP4Input --> NVFP4Quant
        NVFP4Quant --> NVFP4Output
        NVFP4Bits["Bits: 4 only"]
        NVFP4Group["Group size: 16 only"]
    end
```

Sources: [python/tests/test_quantized.py:11-79](), [python/tests/test_quantized.py:54-108](), [python/tests/test_quantized.py:109-136](), [python/tests/test_quantized.py:159-196]()

The quantization modes differ in their representation schemes:

| Mode | Scales | Biases | Supported Bits | Supported Group Sizes | Formula |
|------|--------|--------|----------------|----------------------|---------|
| `affine` | ✓ | ✓ | 2, 3, 4, 5, 6, 8 | 32, 64, 128 | `value = scale * quantized + bias` |
| `mxfp4` | ✓ | ✗ | 4 | 32 | `value = scale * quantized` (shared exponent) |
| `mxfp8` | ✓ | ✗ | 8 | 32 | `value = scale * quantized` (shared exponent) |
| `nvfp4` | ✓ | ✗ | 4 | 16 | `value = scale * quantized` (shared exponent) |

Sources: [python/tests/test_quantized.py:23-40](), [python/tests/test_quantized.py:54-102](), [python/tests/test_quantized.py:109-130]()

## Core API Functions

### mx.quantize

Quantizes a floating-point tensor into a low-bit representation with scaling factors.

```python
# Affine mode (default)
w_q, scales, biases = mx.quantize(w, group_size=64, bits=4)

# MXFP4 mode
w_q, scales = mx.quantize(w, group_size=32, bits=4, mode="mxfp4")

# MXFP8 mode
w_q, scales = mx.quantize(w, group_size=32, bits=8, mode="mxfp8")

# NVFP4 mode
w_q, scales = mx.quantize(w, group_size=16, bits=4, mode="nvfp4")
```

**Parameters:**
- `w`: Input floating-point array (must be floating-point dtype)
- `group_size`: Number of elements per quantization group (default: 64)
- `bits`: Number of bits per quantized value (default: 4)
- `mode`: Quantization mode - `"affine"`, `"mxfp4"`, `"mxfp8"`, or `"nvfp4"` (default: `"affine"`)
- `global_scale`: Optional global scale for `nvfp4` mode, currently supported only on CPU and CUDA.

**Returns:**
- Affine mode: `(quantized_array, scales_array, biases_array)`
- MXFP4/MXFP8/NVFP4 modes: `(quantized_array, scales_array)`

Sources: [python/tests/test_quantized.py:23-32](), [python/tests/test_quantized.py:87-87](), [python/tests/test_quantized.py:119-119](), [python/tests/test_quantized.py:192-192]()

### mx.dequantize

Reconstructs floating-point values from quantized representation.

```python
# Affine mode
w_hat = mx.dequantize(w_q, scales, biases, group_size=64, bits=4)

# MXFP4 mode
w_hat = mx.dequantize(w_q, scales, mode="mxfp4")

# MXFP8 mode
w_hat = mx.dequantize(w_q, scales, mode="mxfp8")

# NVFP4 mode
w_hat = mx.dequantize(w_q, scales, mode="nvfp4")
```

The dequantization formula depends on the mode:
- **Affine**: Each group element is computed as `scale * quantized_value + bias`
- **MXFP4/MXFP8/NVFP4**: Each group shares an exponent, with values computed as `scale * quantized_value`

Sources: [python/tests/test_quantized.py:28-29](), [python/tests/test_quantized.py:100-100](), [python/tests/test_quantized.py:127-127]()

### mx.quantized_matmul

Performs matrix multiplication directly on quantized weights without full dequantization.

```python
# Affine mode - transposed weight matrix
y = mx.quantized_matmul(
    x, w_q, scales, biases, 
    transpose=True, 
    group_size=64, 
    bits=4
)

# MXFP4 mode
y = mx.quantized_matmul(
    x, w_q, scales, 
    transpose=True, 
    group_size=32, 
    mode="mxfp4"
)
```

**Parameters:**
- `x`: Input activation array
- `w_q`: Quantized weight array
- `scales`: Scaling factors
- `biases`: Bias terms (affine mode only)
- `transpose`: If `True`, computes `x @ w_q.T`; if `False`, computes `x @ w_q`
- `group_size`: Group size used during quantization
- `bits`: Bits per quantized value
- `mode`: Quantization mode
- `global_scale`: Optional global scale for `nvfp4` mode.

The operation supports automatic differentiation for training scenarios.

Sources: [python/tests/test_quantized.py:537-550]()

### mx.gather_qmm

Performs batched quantized matrix multiplication with indexed gathering, useful for MoE (Mixture of Experts) models.

```python
y = mx.gather_qmm(
    x, w_q, scales, biases,
    lhs_indices=None,
    rhs_indices=expert_indices,
    transpose=True,
    group_size=64,
    bits=4
)
```

**Parameters:**
- `lhs_indices`: Optional indices for gathering from left-hand side batches
- `rhs_indices`: Optional indices for gathering from right-hand side batches

Sources: [mlx/backend/metal/quantized.cpp:181-196]()

## Quantization Parameters

Diagram: Parameter Constraints per Mode
```mermaid
graph LR
    subgraph "ParameterConstraints"
        BitsNode["bits"]
        GroupNode["group_size"]
        ModeNode["mode"]
        
        BitsNode -->|"affine"| Affine2["2, 3, 4, 5, 6, 8"]
        BitsNode -->|"mxfp4"| MXFP4["4 only"]
        BitsNode -->|"mxfp8"| MXFP8["8 only"]
        BitsNode -->|"nvfp4"| NVFP4["4 only"]
        
        GroupNode -->|"affine"| AffineGS["32, 64, 128"]
        GroupNode -->|"mxfp4"| MXFPGS["32 only"]
        GroupNode -->|"mxfp8"| MXFP8GS["32 only"]
        GroupNode -->|"nvfp4"| NVFP4GS["16 only"]
        
        ModeNode --> AffineMode["affine: scales + biases"]
        ModeNode --> MXMode["mxfp4: scales only"]
        ModeNode --> MXFP8Mode["mxfp8: scales only"]
        ModeNode --> NVFP4Mode["nvfp4: scales only"]
    end
```

Sources: [python/tests/test_quantized.py:80-92](), [python/tests/test_quantized.py:113-125](), [python/tests/test_quantized.py:185-195]()

### Bit Width Selection

The `bits` parameter controls the precision of quantized values:

- **2 bits**: Maximum compression, 4 distinct values per element
- **3 bits**: 8 distinct values, non-power-of-2 packing
- **4 bits**: Common choice balancing size and accuracy, 16 distinct values
- **5 bits**: 32 distinct values, non-power-of-2 packing  
- **6 bits**: 64 distinct values, non-power-of-2 packing
- **8 bits**: Minimal compression but high accuracy, 256 distinct values

Non-power-of-2 bit widths (3, 5, 6) use custom bit extraction and packing logic defined in [mlx/backend/metal/kernels/quantized.h:17-26]() and [mlx/backend/cpu/quantized.cpp:65-94]().

Sources: [python/tests/test_quantized.py:26-26](), [mlx/backend/metal/kernels/quantized.h:17-26](), [mlx/backend/cpu/quantized.cpp:65-94]()

### Group Size

The `group_size` parameter determines how many consecutive elements share the same scale (and bias in affine mode). Smaller groups provide finer-grained quantization but increase metadata size.

```python
# Example: 128 elements with group_size=32 -> 4 scale/bias pairs
w = mx.random.normal(shape=(128, 512))
w_q, scales, biases = mx.quantize(w, group_size=32, bits=4)
# scales.shape == (128, 512 // 32) == (128, 16)
```

Sources: [python/tests/test_quantized.py:25-28]()

## Neural Network Integration

### nn.quantize and Quantized Layers

Converts neural network modules to use quantized linear or embedding layers.

```python
import mlx.nn as nn

# Quantize the model in-place
nn.quantize(model, group_size=64, bits=4, mode="affine")
```

The `nn.quantize()` function recursively traverses the module tree and replaces modules that define a `to_quantized()` method (such as `nn.Linear` or `nn.Embedding`) with their quantized equivalents (`QuantizedLinear`, `QQLinear`, `QuantizedEmbedding`).

Diagram: Neural Network Quantization Flow
```mermaid
graph TB
    subgraph "Python API Space"
        NNQuantize["nn.quantize()"]
        ModuleTree["Module tree traversal"]
        ToQuantized["Module::to_quantized()"]
        QuantLinear["QuantizedLinear / QQLinear"]
        QuantEmbed["QuantizedEmbedding"]
    end
    
    subgraph "Core API Space"
        MXQuantize["mx.quantize()"]
        MXQMM["mx.quantized_matmul()"]
    end
    
    NNQuantize --> ModuleTree
    ModuleTree --> ToQuantized
    ToQuantized --> QuantLinear
    ToQuantized --> QuantEmbed
    QuantLinear --> MXQMM
    QuantEmbed --> MXQuantize
```

Sources: [python/mlx/nn/layers/quantized.py:27-101](), [python/mlx/nn/layers/linear.py:72-107]()

## API Flow and Backend Dispatch

Diagram: Quantization API to Backend Dispatch
```mermaid
graph TB
    subgraph "Python API Space"
        Quantize["mx.quantize()"]
        Dequantize["mx.dequantize()"]
        QMM["mx.quantized_matmul()"]
        GatherQMM["mx.gather_qmm()"]
        NNQuantize["nn.quantize()"]
    end
    
    subgraph "C++ Primitive Space"
        QuantizePrim["Quantize primitive"]
        QMMPrim["QuantizedMatmul primitive"]
        GatherQMMPrim["GatherQMM primitive"]
    end
    
    subgraph "Metal Backend Dispatch"
        QMMEval["QuantizedMatmul::eval_gpu()"]
        GatherEval["GatherQMM::eval_gpu()"]
        FastEval["Quantize::eval_gpu()"]
    end
    
    subgraph "Kernel Selection"
        QMV["affine_qmv / fp_qmv"]
        QVM["affine_qvm / fp_qvm"]
        QMM_K["affine_qmm / fp_qmm"]
        GatherKernels["gather_qmm/qmv/qvm()"]
    end
    
    Quantize --> QuantizePrim
    Dequantize --> QuantizePrim
    QMM --> QMMPrim
    GatherQMM --> GatherQMMPrim
    NNQuantize --> QMMPrim
    
    QuantizePrim --> FastEval
    QMMPrim --> QMMEval
    GatherQMMPrim --> GatherEval
    
    QMMEval --> QMV
    QMMEval --> QVM
    QMMEval --> QMM_K
    
    GatherEval --> GatherKernels
```

Sources: [mlx/backend/metal/quantized.cpp:34-52](), [mlx/backend/metal/quantized.cpp:198-225]()

### Backend Kernel Dispatch

The `QuantizedMatmul::eval_gpu()` method selects appropriate kernels based on matrix dimensions, transpose settings, and hardware architecture features such as NAX tile acceleration [mlx/backend/metal/quantized.cpp:38-52]().

Sources: [mlx/backend/metal/quantized.cpp:38-52]()

## Mode-Specific Implementation Details

- **Affine Mode**: Computes per-group min/max values to derive scales and biases. Supports bit widths 2, 3, 4, 5, 6, and 8 [python/tests/test_quantized.py:25-28]().
- **MXFP4 Mode**: Microscaling FP4 format using shared exponents with group size 16 or 32 depending on specification [python/tests/test_quantized.py:54-93]().
- **MXFP8 Mode**: Microscaling FP8 format using shared exponents with group size 32 [python/tests/test_quantized.py:109-136]().
- **NVFP4 Mode**: 4-bit floating-point format using group size 16 and optional global scaling [python/tests/test_quantized.py:159-196]().

Sources: [python/tests/test_quantized.py:25-28](), [python/tests/test_quantized.py:54-93](), [python/tests/test_quantized.py:109-136](), [python/tests/test_quantized.py:159-196]()

Sources: [python/tests/test_quantized.py:1-2066](), [mlx/backend/metal/quantized.cpp:1-2185](), [python/mlx/nn/layers/quantized.py:1-431]()

---

# Page: Metal Backend Implementation

# Metal Backend Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/python/gather_mm_bench.py](benchmarks/python/gather_mm_bench.py)
- [benchmarks/python/gather_qmm_bench.py](benchmarks/python/gather_qmm_bench.py)
- [mlx/backend/metal/kernels/fp_quantized.h](mlx/backend/metal/kernels/fp_quantized.h)
- [mlx/backend/metal/kernels/fp_quantized.metal](mlx/backend/metal/kernels/fp_quantized.metal)
- [mlx/backend/metal/kernels/fp_quantized_nax.h](mlx/backend/metal/kernels/fp_quantized_nax.h)
- [mlx/backend/metal/kernels/fp_quantized_nax.metal](mlx/backend/metal/kernels/fp_quantized_nax.metal)
- [mlx/backend/metal/kernels/quantized.h](mlx/backend/metal/kernels/quantized.h)
- [mlx/backend/metal/kernels/quantized.metal](mlx/backend/metal/kernels/quantized.metal)
- [mlx/backend/metal/kernels/quantized_nax.h](mlx/backend/metal/kernels/quantized_nax.h)
- [mlx/backend/metal/kernels/quantized_nax.metal](mlx/backend/metal/kernels/quantized_nax.metal)
- [mlx/backend/metal/quantized.cpp](mlx/backend/metal/quantized.cpp)
- [python/tests/test_quantized.py](python/tests/test_quantized.py)

</details>



This document describes the Metal backend implementation for quantized operations in MLX. It covers kernel dispatch logic, specialized kernel variants (`qmv`, `qvm`, `qmm`, gather variants), NAx hardware acceleration, template instantiation systems, and memory management strategies specific to quantized matrix operations on Apple Silicon GPUs.

For general quantization API documentation, see [Quantization API and Modes](#7.1). For CUDA quantization support, see [CUDA Backend Support](#7.3).

---

## Overview

The Metal quantization backend provides optimized GPU compute kernels for executing matrix operations with quantized weights. It supports multiple quantization modes—including affine integer quantization, `mxfp4`, `mxfp8`, and `nvfp4`—across various bit widths (2, 3, 4, 5, 6, and 8 bits) [python/tests/test_quantized.py:28](), [mlx/backend/metal/kernels/fp_quantized_nax.metal:98-100](). The backend dynamically selects optimal kernel configurations based on matrix dimensions, transpose flags, and GPU architecture capabilities [mlx/backend/metal/quantized.cpp:85-142]().

The implementation relies on several key subsystems:
- **C++ Dispatch & Memory Layer** ([mlx/backend/metal/quantized.cpp]()): Coordinates inputs, enforces row-contiguity, and routes primitives to specific pipeline states.
- **Kernel Implementations** ([mlx/backend/metal/kernels/quantized.h](), [mlx/backend/metal/kernels/fp_quantized.h]()): Implements SIMD-aligned vector loading (`load_vector`), dot products (`qdot`), and block loaders (`QuantizedBlockLoader`).
- **Template Instantiation System** ([mlx/backend/metal/kernels/quantized.metal](), [mlx/backend/metal/kernels/fp_quantized_nax.metal]()): Pre-compiles and instantiates combinations of template parameters via macro expansions.

Sources: [python/tests/test_quantized.py:28](), [mlx/backend/metal/quantized.cpp:1-1541](), [mlx/backend/metal/kernels/fp_quantized_nax.metal:98-100]()

---

## Dispatch Architecture

Quantized operations flow from core primitives (`QuantizedMatmul`, `GatherQMM`) into the Metal backend dispatch routines, which inspect shapes, layouts, and hardware architecture to select the appropriate kernel.

### Dispatch Flow

```mermaid
graph TB
    subgraph "Primitive Entry Points"
        QM["QuantizedMatmul::eval_gpu"]
        GQM["GatherQMM::eval_gpu"]
    end
    
    subgraph "Memory Preparation"
        MEM["ensure_row_contiguous_matrix"]
        ALLOC["allocator::malloc"]
    end
    
    subgraph "Kernel Selection Logic"
        CHECK_M{"M >= vector_limit?"}
        CHECK_TRANS{"transpose?"}
        CHECK_K{"K dimension?"}
        CHECK_GATHER{"right_sorted && M==1 && B>=16?"}
    end
    
    subgraph "Kernel Variants"
        QMV["qmv / qmv_quad"]
        QVM["qvm / qvm_split_k"]
        QMM["qmm / qmm_nax"]
        GQMM["gather_qmm"]
        GQMM_RHS["gather_qmm_rhs"]
    end
    
    subgraph "Metal Execution"
        ENCODER["CommandEncoder"]
        DISPATCH["dispatch_threadgroups"]
    end
    
    QM --> MEM
    GQM --> MEM
    MEM --> ALLOC
    ALLOC --> CHECK_M
    
    CHECK_M -->|"M < vector_limit"| CHECK_TRANS
    CHECK_M -->|"M >= vector_limit"| QMM
    
    CHECK_TRANS -->|"transpose && K in {64,128}"| QMV
    CHECK_TRANS -->|"!transpose"| CHECK_K
    
    CHECK_K -->|"K < 1024"| QVM
    CHECK_K -->|"K >= 1024"| QVM
    
    GQM --> CHECK_GATHER
    CHECK_GATHER -->|"yes"| GQMM_RHS
    CHECK_GATHER -->|"no"| GQMM
    
    QMV --> ENCODER
    QVM --> ENCODER
    QMM --> ENCODER
    GQMM --> ENCODER
    GQMM_RHS --> ENCODER
    ENCODER --> DISPATCH
```

Sources: [mlx/backend/metal/quantized.cpp:1270-1444]()

### Vector Limit Calculation

The function `get_qmv_batch_limit()` computes whether an operation should use matrix-vector (`qmv`) or matrix-matrix (`qmm`) execution paths based on the device architecture generation and dimensions [mlx/backend/metal/quantized.cpp:85-142]().

| Architecture | D ≤ 2048, O ≤ 2048 | D ≤ 4096, O ≤ 4096 | Larger |
|--------------|--------------------|--------------------|--------|
| M3/M4 (Gen 17+) | 33 | 25 | 13 |
| M2 (Gen 15)  | 13 | 15 | 13 |
| M1 (Gen 13)  | 14 | 10 | 6  |

Sources: [mlx/backend/metal/quantized.cpp:85-142]()

---

## Kernel Variants

### QMV (Quantized Matrix-Vector)

`qmv` kernels are optimized for small batches ($M < \text{vector\_limit}$) with transposed weight matrices.

#### QMV Quad Kernel
Designed for small $K$ dimensions (64 or 128) using quad-group parallelism across threadgroups [mlx/backend/metal/kernels/quantized.h:692-747](). It computes 8 output results per quadgroup using `load_vector` and `qdot` [mlx/backend/metal/kernels/quantized.h:692-747]().

#### QMV Fast Kernel
Used when $N$ and $K$ meet alignment constraints ($N \pmod 8 == 0$, $K \pmod{512} == 0$), featuring fully unrolled inner loops [mlx/backend/metal/kernels/quantized.h:749-814]().

#### QMV General Kernel
Handles arbitrary matrix shapes with safe bounds checking (`load_vector_safe`) and reduction loops [mlx/backend/metal/kernels/quantized.h:816-969]().

Sources: [mlx/backend/metal/kernels/quantized.h:692-969](), [mlx/backend/metal/quantized.cpp:178-297]()

### QVM (Quantized Vector-Matrix)

`qvm` kernels handle non-transposed weight matrices for small $M$ and potentially large $K$ [mlx/backend/metal/kernels/quantized.h:971-1078]().

#### QVM Standard
Executes outer product accumulation where threads load bit-packed weights using `qouter()` to handle non-power-of-2 bit widths [mlx/backend/metal/kernels/quantized.h:971-1078]().

#### QVM Split-K
For large $K$ ($K \ge 1024$), the work is partitioned across a `split_k` dimension (e.g., `split_k = 32` for $K > 8192$), producing intermediate partial reductions that are combined via `strided_reduce_general_dispatch()` [mlx/backend/metal/quantized.cpp:299-417]().

Sources: [mlx/backend/metal/kernels/quantized.h:971-1078](), [mlx/backend/metal/quantized.cpp:299-471]()

### QMM (Quantized Matrix-Matrix)

For $M \ge \text{vector\_limit}$, `qmm` kernels invoke the Steel GEMM framework combined with `QuantizedBlockLoader` to dequantize weight tiles into threadgroup memory on-the-fly [mlx/backend/metal/kernels/quantized.h:1088-1205](), [mlx/backend/metal/quantized.cpp:680-772]().

Sources: [mlx/backend/metal/kernels/quantized.h:1088-1341](), [mlx/backend/metal/quantized.cpp:680-772]()

---

## NAx Acceleration

Apple's Neural Accelerator (NAx) provides hardware-accelerated matrix multiplication paths for transposed quantized GEMMs (`qmm_nax`, `gather_qmm_t_nax`) [mlx/backend/metal/kernels/fp_quantized_nax.metal:74-84]().

```mermaid
graph TD
    START["qmm() entry"]
    CHECK_NAX{"is_nax_available()?"}
    CHECK_TRANS{"transpose == true?"}
    CHECK_K{"K % 64 == 0?"}
    CHECK_TF32{"env::enable_tf32() || x.dtype() != float32?"}
    
    NAX["qmm_nax()"]
    STANDARD["Standard qmm_t/qmm_n"]
    
    START --> CHECK_NAX
    CHECK_NAX -->|"false"| STANDARD
    CHECK_NAX -->|"true"| CHECK_TRANS
    CHECK_TRANS -->|"false"| STANDARD
    CHECK_TRANS -->|"true"| CHECK_K
    CHECK_K -->|"false"| STANDARD
    CHECK_K -->|"true"| CHECK_TF32
    CHECK_TF32 -->|"false"| STANDARD
    CHECK_TF32 -->|"true"| NAX
```

NAx kernels utilize block configurations such as `BM=64, BN=64, BK=64` with warp tiling `WM=2, WN=2` [mlx/backend/metal/kernels/fp_quantized_nax.metal:75-84]().

Sources: [mlx/backend/metal/quantized.cpp:695-712](), [mlx/backend/metal/kernels/fp_quantized_nax.metal:74-84]()

---

## GatherQMM Operations

`GatherQMM` accelerates sparse operations like Mixture of Experts (MoE) layers where inputs are fetched via sparse row indices [benchmarks/python/gather_qmm_bench.py:43-67]().

When indices are sorted and batch dimensions are large ($M=1, B \ge 16$, `right_sorted`), `gather_qmm_rhs` optimizes memory reuse across experts [mlx/backend/metal/quantized.cpp:1120-1268]().

Sources: [mlx/backend/metal/quantized.cpp:989-1444](), [benchmarks/python/gather_qmm_bench.py:43-67]()

---

## Quantize and Dequantize Operations

### Quantization and Bit-Packing
Quantization compresses weights using affine scaling or block floating-point formats (`mxfp4`, `mxfp8`, `nvfp4`) [python/tests/test_quantized.py:28,54,109,159](). Bit-packing packs fractional bits into storage types (`uint8_t` or `uint32_t`) [mlx/backend/metal/kernels/quantized.h:17-26]().

| Bits | Pack Factor | Elements per Pack | Bytes per Pack |
|------|-------------|-------------------|----------------|
| 2    | 4           | 4 per byte        | 1              |
| 3    | 8           | 8 per 3 bytes     | 3              |
| 4    | 2           | 2 per byte        | 1              |
| 5    | 8           | 8 per 5 bytes     | 5              |
| 6    | 4           | 4 per 3 bytes     | 3              |
| 8    | 1           | 1 per byte        | 1              |

Sources: [mlx/backend/metal/kernels/quantized.h:17-26](), [mlx/backend/metal/kernels/quantized.cpp:1446-1530]()

### Dequantization
Dequantization unpacks stored values using bitmasks and shifts, then applies per-group scales and biases [mlx/backend/metal/kernels/quantized.h:191-224](), [mlx/backend/metal/kernels/fp_quantized.h:51-60](). Floating-point modes rely on `Dequantize` functors defined in `fp_quantized.h` [mlx/backend/metal/kernels/fp_quantized.h:51-60]().

Sources: [mlx/backend/metal/kernels/quantized.h:191-224](), [mlx/backend/metal/kernels/fp_quantized.h:30-60]()

---

## Memory Management and Utilities

- **Row Contiguity Enforcement:** `ensure_row_contiguous()` and `ensure_row_contiguous_matrix()` guarantee correct memory layouts by triggering GPU contiguous copies when necessary [mlx/backend/metal/quantized.cpp:53-83]().
- **Shape and Stride Encoding:** `add_strides_and_shapes()` binds array metadata and batch strides to compute command encoders [mlx/backend/metal/quantized.cpp:151-179]().
- **Template Instantiation System:** Kernels are instantiated using macro wrappers like `instantiate_quantized` in `quantized.metal` and retrieved dynamically via `get_quantized_kernel_wrapped()` [mlx/backend/metal/quantized.cpp:20-35](), [mlx/backend/metal/kernels/quantized.metal:9-15]().

Sources: [mlx/backend/metal/quantized.cpp:19-83,151-179](), [mlx/backend/metal/kernels/quantized.metal:9-15]()

---

# Page: CUDA Backend Support

# CUDA Backend Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/common/quantized.h](mlx/backend/common/quantized.h)
- [mlx/backend/cuda/cublas_utils.cpp](mlx/backend/cuda/cublas_utils.cpp)
- [mlx/backend/cuda/cublas_utils.h](mlx/backend/cuda/cublas_utils.h)
- [mlx/backend/cuda/device/qmm_naive.cuh](mlx/backend/cuda/device/qmm_naive.cuh)
- [mlx/backend/cuda/gemms/gather_gemm.cu](mlx/backend/cuda/gemms/gather_gemm.cu)
- [mlx/backend/cuda/gemms/gather_gemm.h](mlx/backend/cuda/gemms/gather_gemm.h)
- [mlx/backend/cuda/quantized/affine_quantize.cu](mlx/backend/cuda/quantized/affine_quantize.cu)
- [mlx/backend/cuda/quantized/cublas_qqmm.cpp](mlx/backend/cuda/quantized/cublas_qqmm.cpp)
- [mlx/backend/cuda/quantized/cublas_qqmm.h](mlx/backend/cuda/quantized/cublas_qqmm.h)
- [mlx/backend/cuda/quantized/fp_quantize.cu](mlx/backend/cuda/quantized/fp_quantize.cu)
- [mlx/backend/cuda/quantized/mxfp8_quantize.cuh](mlx/backend/cuda/quantized/mxfp8_quantize.cuh)
- [mlx/backend/cuda/quantized/nvfp4_quantize.cuh](mlx/backend/cuda/quantized/nvfp4_quantize.cuh)
- [mlx/backend/cuda/quantized/qmm/fp_qmv.cu](mlx/backend/cuda/quantized/qmm/fp_qmv.cu)
- [mlx/backend/cuda/quantized/qmm/qmm.cu](mlx/backend/cuda/quantized/qmm/qmm.cu)
- [mlx/backend/cuda/quantized/qmm/qmm.h](mlx/backend/cuda/quantized/qmm/qmm.h)
- [mlx/backend/cuda/quantized/qmm/qmm_naive.cu](mlx/backend/cuda/quantized/qmm/qmm_naive.cu)
- [mlx/backend/cuda/quantized/qmm/qmm_sm80.cu](mlx/backend/cuda/quantized/qmm/qmm_sm80.cu)
- [mlx/backend/cuda/quantized/qmm/qmm_sm90.cu](mlx/backend/cuda/quantized/qmm/qmm_sm90.cu)
- [mlx/backend/cuda/quantized/qmm/qmv.cu](mlx/backend/cuda/quantized/qmm/qmv.cu)
- [mlx/backend/cuda/quantized/qqmm.cpp](mlx/backend/cuda/quantized/qqmm.cpp)
- [mlx/backend/cuda/quantized/qqmm_utils.cu](mlx/backend/cuda/quantized/qqmm_utils.cu)
- [mlx/backend/cuda/quantized/qqmm_utils.h](mlx/backend/cuda/quantized/qqmm_utils.h)
- [mlx/backend/cuda/quantized/quantized.cpp](mlx/backend/cuda/quantized/quantized.cpp)
- [mlx/backend/cuda/steel/tiles.cuh](mlx/backend/cuda/steel/tiles.cuh)
- [mlx/backend/cuda/vector_types.cuh](mlx/backend/cuda/vector_types.cuh)
- [tests/tests.cpp](tests/tests.cpp)

</details>



This document describes the implementation of quantization support in the CUDA backend. While the CUDA backend provides GPU acceleration for NVIDIA hardware, its quantization implementation leverages specialized kernels and library integrations (cuBLAS) depending on the hardware architecture and CUDA toolkit version.

## Purpose and Scope

The CUDA backend for MLX implements quantized operations to enable efficient inference on NVIDIA GPUs. The implementation supports multiple quantization modes, including affine quantization and modern floating-point formats like **MXFP8** and **NVFP4**. The backend uses a dispatch mechanism to select the most efficient kernel (SM90-specific, SM80-specific, or Naive) based on the problem shape and hardware capabilities.

Sources: [mlx/backend/cuda/quantized/quantized.cpp:15-151](), [mlx/backend/cuda/quantized/qqmm.cpp:93-168]()

---

## Quantization Implementation Architecture

The CUDA backend implements quantization through the `QuantizedMatmul`, `GatherQMM`, `QQMatmul`, and `GatherQQMM` primitives. These primitives dispatch to specific CUDA kernels located in the `quantized/qmm` and `quantized/` directories.

### Kernel Dispatch Logic

The `QuantizedMatmul::eval_gpu` function acts as a central dispatcher. It evaluates the input shapes, data types, and hardware compute capability to select the optimal implementation [mlx/backend/cuda/quantized/quantized.cpp:15-152]().

```mermaid
graph TD
    subgraph "eval_gpu Dispatcher"
        START["QuantizedMatmul::eval_gpu"] --> CONTIG["ensure_row_contiguous(inputs)"]
        CONTIG --> CHECK_SM90{"supports_qmm_sm90?"}
    end

    subgraph "Kernel Selection"
        CHECK_SM90 -- Yes --> CALL_SM90["qmm_sm90"]
        CHECK_SM90 -- No --> CHECK_SM80{"supports_qmm_sm80?"}
        CHECK_SM80 -- Yes --> CHECK_VEC{"Is Vector (M=1 & B=1)?"}
        CHECK_VEC -- Yes --> CALL_QMV["qmv / fp_qmv"]
        CHECK_VEC -- No --> CALL_SM80["qmm_sm80"]
        CHECK_SM80 -- No --> CHECK_NAIVE{"supports_qmm_naive?"}
        CHECK_NAIVE -- Yes --> CALL_NAIVE["qmm_naive"]
        CHECK_NAIVE -- No --> CALL_QMV_FALLBACK["qmv"]
    end

    subgraph "Code Entities"
        CALL_SM90 -.-> FILE_SM90["qmm_sm90.cu"]
        CALL_SM80 -.-> FILE_SM80["qmm_sm80.cu"]
        CALL_QMV -.-> FILE_QMV["qmv.cu"]
        CALL_NAIVE -.-> FILE_NAIVE["qmm_naive.cu"]
    end

    style START stroke-width:2px
```
**Diagram: CUDA Quantized Matmul Dispatch Flow**

Sources: [mlx/backend/cuda/quantized/quantized.cpp:41-135](), [mlx/backend/cuda/quantized/qmm/qmm.cu:20-185]()

### Key Implementation Files

| Component | Source File | Description |
|-----------|-------------|-------------|
| **Dispatcher** | [mlx/backend/cuda/quantized/quantized.cpp]() | Logic for selecting kernels based on `supports_*` checks. |
| **SM90 Kernels** | [mlx/backend/cuda/quantized/qmm/qmm_sm90.cu]() | Optimized kernels for Hopper architecture (TMA-based). |
| **SM80 Kernels** | [mlx/backend/cuda/quantized/qmm/qmm_sm80.cu]() | Optimized kernels for Ampere architecture. |
| **Vector Kernels** | [mlx/backend/cuda/quantized/qmm/qmv.cu]() | Specialized kernels for Matrix-Vector (`M=1`) operations. |
| **Naive Kernels** | [mlx/backend/cuda/quantized/qmm/qmm_naive.cu]() | Fallback kernels for older architectures or non-standard shapes. |
| **FP Quantize** | [mlx/backend/cuda/quantized/fp_quantize.cu]() | Kernels for converting to/from MXFP8 and NVFP4 formats. |
| **Affine Quantize** | [mlx/backend/cuda/quantized/affine_quantize.cu]() | Kernels for affine quantization and dequantization [mlx/backend/cuda/quantized/affine_quantize.cu:16-195](). |
| **cuBLAS QQMM** | [mlx/backend/cuda/quantized/cublas_qqmm.cpp]() | Integration with cuBLASLt for quantized-quantized matrix multiplication. |

Sources: [mlx/backend/cuda/CMakeLists.txt:61-73]()

---

## Specialized Quantization Modes

### NVFP4, MXFP8, and Affine Quantization

MLX supports advanced 4-bit and 8-bit floating point formats as well as integer affine quantization. 

*   **Affine Quantization**: Encodes weights into integer bit-widths (`bits` from 2 to 8) using group-wise scales and biases [mlx/backend/cuda/quantized/affine_quantize.cu:16-127]().
*   **NVFP4**: Requires global scales for encoding. The implementation computes these via `create_nvfp4_scalars` and `compute_qqmm_pointers` [mlx/backend/cuda/quantized/qqmm.cpp:76-89](), [mlx/backend/cuda/quantized/qqmm_utils.cu:72-82]().
*   **MXFP8**: Uses block-based scaling factors stored as `float_ue8m0_t` [mlx/backend/cuda/quantized/fp_quantize.cu:103-185]().

Sources: [mlx/backend/cuda/quantized/qqmm.cpp:55-89](), [mlx/backend/cuda/quantized/fp_quantize.cu:53-128](), [mlx/backend/cuda/quantized/affine_quantize.cu:16-127]()

### cuBLAS QQMM Integration

For hardware with compute capability 10.0 or higher (Blackwell), MLX utilizes `QQMatmul` to perform matrix multiplications where both inputs are quantized, leveraging `cublasLtMatmul` [mlx/backend/cuda/quantized/qqmm.cpp:131-133](), [mlx/backend/cuda/cublas_utils.cpp:199-216](). Scales must be repacked into a tiled layout for tensor cores via `pad_and_swizzle_scales` [mlx/backend/cuda/quantized/qqmm.cpp:183-184]() and `swizzle_scales` [mlx/backend/cuda/quantized/qqmm_utils.cu:84-182]().

```mermaid
graph LR
    subgraph "QQMatmul Execution Flow"
        INP["Inputs: x_pre, w_pre"] --> CHECK_W{"Is w quantized?"}
        CHECK_W -- No --> QUANT_W["quantize_input(w_pre)"]
        CHECK_W -- Yes --> CONTIG_W["ensure_contiguous(w_pre)"]
        QUANT_W --> CHECK_CUBLAS{"compute_capability >= 10.0 & M > 1?"}
        CONTIG_W --> CHECK_CUBLAS
        CHECK_CUBLAS -- Yes --> SWIZZLE["Swizzle Scales & Quantize Activations"]
        SWIZZLE --> CUBLAS["cublasLtMatmul (qqmm_impl)"]
        CHECK_CUBLAS -- No --> QMM_FALLBACK["Fallback to qmm / qmv kernels"]
    end
```
**Diagram: QQMatmul Data Flow and cuBLAS Routing**

Sources: [mlx/backend/cuda/quantized/qqmm.cpp:107-168](), [mlx/backend/cuda/cublas_utils.cpp:179-216]()

---

## Detailed Kernel Analysis: QMV (Matrix-Vector) and QMM

The `qmv` kernel is highly optimized for inference where the batch size is small (`M=1`) [mlx/backend/cuda/quantized/quantized.cpp:107-116](). It performs fused dequantization and multiply-add operations in registers [mlx/backend/cuda/quantized/qmm/qmv.cu:17-47]().

### Dequantization Flow
1.  **Vectorized Read**: Loads quantized weights (4-bit or 8-bit) and scales into registers using `cutlass::Array` [mlx/backend/cuda/quantized/qmm/qmv.cu:23-25]().
2.  **Conversion**: Uses `cutlass::NumericArrayConverter` to promote quantized types to the accumulation type (`float16`, `bfloat16`, or `float`) [mlx/backend/cuda/quantized/qmm/qmv.cu:31-78]().
3.  **Fused Multiply-Add**: Applies the scale (and optional bias) and accumulates the dot product via `cutlass::fma` [mlx/backend/cuda/quantized/qmm/qmv.cu:46]().

Sources: [mlx/backend/cuda/quantized/qmm/qmv.cu:20-82](), [mlx/backend/cuda/quantized/qmm/qmv.cu:123-148]()

---

## Missing Functionality and Planned Support

While basic quantized matmuls and vector operations are supported, several areas are explicitly marked as unimplemented or fall back to the CPU:

### Explicitly Unimplemented Primitives
Certain complex linear algebra operations are currently not supported on the GPU backend and will throw a `runtime_error`:

*   **Linear Algebra**: `Inverse`, `Cholesky`, `SVD`, `Eigh` [mlx/backend/cuda/primitives.cpp:27-33]()
*   **Distributed**: `Send`, `Recv` [mlx/backend/cuda/primitives.cpp:36-37]()
*   **Global Scale on Non-Affine GatherQMM**: Global scale is restricted to the Metal backend for certain `GatherQMM` modes [mlx/backend/cuda/quantized/quantized.cpp:159-161]().

### Planned Functionality
1.  **Expanded SM90 Support**: Improving TMA (Tensor Memory Accelerator) alignment handling for more flexible shapes [mlx/backend/cuda/quantized/qmm/qmm.cu:35-37]().
2.  **Enhanced GatherQMM**: Expanding dedicated SM90 and cuBLAS paths for gathered quantized matrix multiplication.
3.  **JIT Kernel Specialization**: Further integration with `JitModule` to compile kernels optimized for specific `group_size` and `bits` at runtime [mlx/backend/cuda/quantized/qmm/qmm_naive.cu:68-71]().

Sources: [mlx/backend/cuda/quantized/quantized.cpp:153-276](), [mlx/backend/cuda/quantized/qmm/qmm_naive.cu:67-70]()

---

## Summary of Quantization Kernels

| Implementation | Support Check | Hardware | Use Case |
|----------------|---------------|----------|----------|
| `qmm_sm90` | `supports_qmm_sm90` | Hopper (SM90) | Large batches, TMA-aligned shapes [mlx/backend/cuda/quantized/qmm/qmm.cu:30-62](). |
| `qmm_sm80` | `supports_qmm_sm80` | Ampere (SM80+) | General purpose quantized matmul [mlx/backend/cuda/quantized/qmm/qmm.cu:64-100](). |
| `qmv` | `supports_qmv` | All | Inference (`Batch size = 1`) [mlx/backend/cuda/quantized/qmm/qmm.cu:159-185](). |
| `fp_qmv` | `supports_fp_qmv` | Blackwell+ | FP-specific quantization (`MXFP`/`NVFP`) [mlx/backend/cuda/quantized/qmm/qmm.cu:127-157](). |
| `qmm_naive` | `supports_qmm_naive` | All | Fallback for non-aligned shapes [mlx/backend/cuda/quantized/qmm/qmm.cu:102-125](). |

Sources: [mlx/backend/cuda/quantized/qmm/qmm.cu:20-185](), [mlx/backend/cuda/quantized/quantized.cpp:105-135]()

---

# Page: Build System and Distribution

# Build System and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-macos/action.yml](.github/actions/build-macos/action.yml)
- [.github/actions/build/action.yml](.github/actions/build/action.yml)
- [.github/actions/test-linux/action.yml](.github/actions/test-linux/action.yml)
- [.github/actions/test-macos/action.yml](.github/actions/test-macos/action.yml)
- [.github/actions/test-wheel/action.yml](.github/actions/test-wheel/action.yml)
- [.github/actions/test-windows/action.yml](.github/actions/test-windows/action.yml)
- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [cmake/Findnvpl.cmake](cmake/Findnvpl.cmake)
- [docs/src/install.rst](docs/src/install.rst)
- [examples/extensions/pyproject.toml](examples/extensions/pyproject.toml)
- [examples/extensions/requirements.txt](examples/extensions/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [python/mlx/_stub_patterns.txt](python/mlx/_stub_patterns.txt)
- [python/mlx/py.typed](python/mlx/py.typed)
- [python/tests/mlx_tests.py](python/tests/mlx_tests.py)
- [python/tests/run.py](python/tests/run.py)
- [python/tests/test_zero_copy.py](python/tests/test_zero_copy.py)
- [setup.py](setup.py)

</details>



This document describes the high-level build system and distribution infrastructure for MLX, covering CMake compilation, Python packaging, multi-stage PyPI releases, CI/CD pipelines, and documentation/benchmarking suites. 

As a parent page, this section provides an overview of the build and distribution architecture. For detailed technical specifications, configuration options, and deep dives, refer to the respective child pages:
- **[CMake Build Configuration](#8.1)** — Structure, backend selection, platform-specific settings, dependencies, and version handling.
- **[Multi-Stage Python Packaging](#8.2)** — Two-stage builds, `setup.py` configuration, wheel generation, and stub generation.
- **[CI/CD Pipeline and Testing](#8.3)** — GitHub Actions workflows, build matrices, test suites, and PyPI publishing.
- **[Documentation and Benchmarks](#8.4)** — Sphinx/Doxygen documentation sources and benchmark suites.

---

## Overview

MLX uses a hybrid build system combining CMake for C++ compilation and setuptools for Python packaging. The distribution strategy separates the main frontend package from platform-specific backend packages, allowing users to install only the hardware backends they require [setup.py:56-74](). The build process is controlled via environment variables and configuration options such as `MLX_BUILD_STAGE`, backend flags in `CMakeLists.txt`, and `CMAKE_ARGS` [setup.py:55-73](), [CMakeLists.txt:36-38]().

```mermaid
graph TB
    subgraph "Build Control"
        STAGE["MLX_BUILD_STAGE env var<br/>0=dev, 1=main pkg, 2=backend pkg"]
        CMAKE_FLAGS["CMAKE_ARGS env var<br/>MLX_BUILD_METAL/CUDA/CPU"]
    end
    
    subgraph "Build Systems"
        SETUP["setup.py<br/>Python packaging"]
        CMAKE["CMakeLists.txt<br/>C++ compilation"]
    end
    
    subgraph "Outputs"
        STAGE0["Stage 0: Editable install<br/>Local development"]
        STAGE1["Stage 1: mlx wheel<br/>Python code + bindings"]
        STAGE2_METAL["Stage 2: mlx-metal<br/>Metal backend"]
        STAGE2_CUDA["Stage 2: mlx-cuda-12/13<br/>CUDA backend"]
        STAGE2_CPU["Stage 2: mlx-cpu<br/>CPU backend"]
    end
    
    STAGE -->|"=0"| STAGE0
    STAGE -->|"=1"| STAGE1
    STAGE -->|"=2"| STAGE2_METAL
    STAGE -->|"=2"| STAGE2_CUDA
    STAGE -->|"=2"| STAGE2_CPU
    
    CMAKE_FLAGS --> CMAKE
    SETUP --> CMAKE
    CMAKE --> STAGE0
    CMAKE --> STAGE1
    CMAKE --> STAGE2_METAL
    CMAKE --> STAGE2_CUDA
    CMAKE --> STAGE2_CPU
    
    STAGE1 -.depends on.-> STAGE2_METAL
    STAGE1 -.depends on.-> STAGE2_CUDA
    STAGE1 -.depends on.-> STAGE2_CPU
```

**Sources:** [setup.py:56-74](), [CMakeLists.txt:36-38]()

---

## 8.1 CMake Build Configuration

The MLX build system uses CMake (`CMakeLists.txt`) to manage compilation of its C++ core and hardware backends. Version numbers are extracted from `mlx/version.h` via regex parsing [CMakeLists.txt:3-16]() or injected dynamically during packaging [setup.py:25-52](). 

Key build options include `MLX_BUILD_METAL`, `MLX_BUILD_CUDA`, `MLX_BUILD_CPU`, and `MLX_BUILD_PYTHON_BINDINGS` [CMakeLists.txt:32-50](). Platform detection automatically restricts Metal to macOS/iOS environments [CMakeLists.txt:59-78]() and links appropriate BLAS/LAPACK or GPU toolkits [CMakeLists.txt:159-210](), [CMakeLists.txt:242-310]().

For detailed configuration options, backend-specific compilation flags, JIT kernel settings (`MLX_METAL_JIT`), and sanitizer integrations (`USE_ASAN`, `USE_UBSAN`), see [CMake Build Configuration](#8.1).

**Sources:** [CMakeLists.txt:3-50](), [CMakeLists.txt:59-78](), [setup.py:25-52]()

---

## 8.2 Multi-Stage Python Packaging

MLX implements a multi-stage Python packaging model defined in `setup.py`. A custom `CMakeExtension` subclass intercepts `setuptools` build commands to invoke CMake [setup.py:79-169](). 

Releases are split into:
1. **Frontend Package (`mlx`)**: Contains Python frontend bindings, `mlx.core` nanobind modules, and type stubs (`.pyi`), depending on the appropriate platform backend wheel [setup.py:56-63]().
2. **Backend Packages (`mlx-metal`, `mlx-cuda-12`, `mlx-cuda-13`, `mlx-cpu`)**: Contain compiled C++ shared libraries (`libmlx.so` / `libmlx.dylib`), backend shaders (`mlx.metallib`), and hardware toolkit dependencies [setup.py:64-69]().

For details on wheel tagging strategies (`bdist_wheel`), stub generation patterns (`mlx/_stub_patterns.txt`), and editable installation workflows, see [Multi-Stage Python Packaging](#8.2).

**Sources:** [setup.py:56-169](), [python/mlx/_stub_patterns.txt:1-44]()

---

## 8.3 CI/CD Pipeline and Testing

Continuous integration and deployment are managed via GitHub Actions workflows under `.github/workflows/` (such as `release.yml`, `build_and_test.yml`, and `nightly.yml`) [.github/workflows/release.yml:1-257](), [.github/workflows/build_and_test.yml:1-205](). 

The CI matrix spans:
- **Platforms**: Linux (`x86_64`, `aarch64`), Windows (`x86_64`), and macOS (`arm64`) [.github/workflows/release.yml:55-150](), [.github/workflows/build_and_test.yml:33-87]()
- **Python Versions**: CPython 3.10 through 3.14, including free-threaded variants (`3.13t`, `3.14t`) [.github/workflows/release.yml:61]()
- **Hardware Toolkits**: CPU, Metal, and CUDA (versions 12.6, 12.9, 13.0) [.github/workflows/build_and_test.yml:36-87]()

Test suites execute both C++ unit tests (`./build/cpp/mlx/tests/tests`) and Python unit tests (`python/python/tests/run.py`), alongside distributed MPI and ring tests [.github/actions/test-linux/action.yml:18-59]().

For detailed workflow steps, bypass scripts, artifact uploading, and PyPI publishing mechanisms, see [CI/CD Pipeline and Testing](#8.3).

**Sources:** [.github/workflows/release.yml:1-257](), [.github/workflows/build_and_test.yml:1-205](), [.github/actions/test-linux/action.yml:1-60]()

---

## 8.4 Documentation and Benchmarks

MLX maintains comprehensive documentation and benchmarking tools to support developer onboarding and performance evaluation:
- **Documentation (`docs/`)**: Built using Sphinx and Doxygen, covering installation guides, user manuals, and API references [docs/src/install.rst:1-341]()
- **Benchmarks (`benchmarks/`)**: Includes comparative benchmark suites against PyTorch, per-operation throughput tests, and kernel micro-benchmarks.

For instructions on building documentation locally, running benchmark scripts, and profiling kernel performance, see [Documentation and Benchmarks](#8.4).

**Sources:** [docs/src/install.rst:1-341]()

---

# Page: CMake Build Configuration

# CMake Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/find-eligible-contributors.js](.github/scripts/find-eligible-contributors.js)
- [.github/scripts/update-bypass-list.js](.github/scripts/update-bypass-list.js)
- [.github/workflows/update_bypass_list.yml](.github/workflows/update_bypass_list.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [cmake/Findnvpl.cmake](cmake/Findnvpl.cmake)
- [docs/src/install.rst](docs/src/install.rst)
- [examples/extensions/pyproject.toml](examples/extensions/pyproject.toml)
- [examples/extensions/requirements.txt](examples/extensions/requirements.txt)
- [mlx/CMakeLists.txt](mlx/CMakeLists.txt)
- [mlx/backend/common/CMakeLists.txt](mlx/backend/common/CMakeLists.txt)
- [mlx/backend/common/reduce.cpp](mlx/backend/common/reduce.cpp)
- [mlx/backend/common/reduce.h](mlx/backend/common/reduce.h)
- [mlx/backend/no_cpu/CMakeLists.txt](mlx/backend/no_cpu/CMakeLists.txt)
- [mlx/mlx.h](mlx/mlx.h)
- [mlx/version.cpp](mlx/version.cpp)
- [mlx/version.h](mlx/version.h)
- [pyproject.toml](pyproject.toml)
- [python/mlx/__array_api_info.py](python/mlx/__array_api_info.py)
- [python/mlx/_stub_patterns.txt](python/mlx/_stub_patterns.txt)
- [python/mlx/py.typed](python/mlx/py.typed)
- [python/src/CMakeLists.txt](python/src/CMakeLists.txt)
- [python/src/mlx.cpp](python/src/mlx.cpp)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document details the CMake build configuration system for MLX, covering project initialization, build options, platform detection, backend configuration, and dependency management. The CMake system handles both C++ library builds and Python bindings compilation across multiple platforms (macOS, Linux, Windows) and backends (Metal, CUDA, CPU).

For information about Python packaging and distribution, see [Multi-Stage Python Packaging](#8.2). For CI/CD automation of builds, see [CI/CD Pipeline and Testing](#8.3).

## Project Initialization and Version Management

MLX's CMake configuration begins with version extraction from `mlx/version.h` and project setup. The system requires CMake 3.25 or later and C++20 standard support.

```mermaid
graph TB
    VersionH["mlx/version.h<br/>Defines MLX_VERSION_*"]
    ExtractVersion["Extract Version<br/>CMakeLists.txt:4-16"]
    ProjectInit["project(mlx)<br/>CMakeLists.txt:18-21"]
    Standards["Set C++ Standards<br/>CMAKE_CXX_STANDARD=20"]
    
    VersionH --> ExtractVersion
    ExtractVersion --> ProjectInit
    ProjectInit --> Standards
    
    ExtractVersion -.->|"MLX_VERSION_MAJOR"| VersionNumbers["Version Numbers<br/>MAJOR.MINOR.PATCH"]
    ExtractVersion -.->|"MLX_VERSION_MINOR"| VersionNumbers
    ExtractVersion -.->|"MLX_VERSION_PATCH"| VersionNumbers
    VersionNumbers --> ProjectInit
```

**Version Extraction Process**

The build system extracts version information from preprocessor definitions in `mlx/version.h` [CMakeLists.txt:4-16](). The version can be optionally overridden via the `MLX_VERSION` CMake variable, which `setup.py` uses to inject version strings including development and git hash suffixes [setup.py:26-53]().

**Sources:** [CMakeLists.txt:1-30](), [mlx/version.h:7-12](), [setup.py:26-53]()

## Build Options

MLX provides a comprehensive set of CMake options to control what components are built and how. These options enable fine-grained control over backends, bindings, format support, and optimization strategies.

| Option | Default | Description |
|--------|---------|-------------|
| `MLX_BUILD_TESTS` | ON | Build test suite |
| `MLX_BUILD_EXAMPLES` | ON | Build C++ examples |
| `MLX_BUILD_BENCHMARKS` | OFF | Build benchmark suite |
| `MLX_BUILD_PYTHON_BINDINGS` | OFF | Build Python bindings via nanobind |
| `MLX_BUILD_METAL` | ON | Enable Metal backend for macOS |
| `MLX_BUILD_CPU` | ON | Enable CPU backend |
| `MLX_BUILD_CUDA` | OFF | Enable CUDA backend for Linux |
| `MLX_METAL_DEBUG` | OFF | Enhance metal debug workflow |
| `MLX_ENABLE_X64_MAC` | OFF | Enable building for x86_64 macOS |
| `MLX_BUILD_GGUF` | ON | Include support for GGUF format |
| `MLX_BUILD_SAFETENSORS` | ON | Include support for safetensors format |
| `MLX_BUILD_PYTHON_STUBS` | ON | Build stub files for Python bindings |
| `MLX_METAL_JIT` | OFF | Use JIT compilation for Metal kernels |
| `MLX_USE_CCACHE` | ON | Use CCache for compilation cache when available |
| `BUILD_SHARED_LIBS` | OFF | Build mlx as a shared library |
| `USE_SYSTEM_FMT` | OFF | Use system's provided fmt library |
| `USE_ASAN` | OFF | Enable AddressSanitizer (ASan) |
| `USE_UBSAN` | OFF | Enable UndefinedBehaviorSanitizer (UBSan) |
| `USE_TSAN` | OFF | Enable ThreadSanitizer (TSan) |

**Sources:** [CMakeLists.txt:31-52]()

## Platform and Processor Detection

The CMake configuration implements strict platform validation to ensure MLX is built on supported architectures and operating systems.

```mermaid
graph TB
    SystemCheck["CMAKE_SYSTEM_NAME<br/>CMAKE_SYSTEM_PROCESSOR"]
    
    Darwin{"System == Darwin"}
    X86Mac{"Processor == x86_64"}
    EnableX64{"MLX_ENABLE_X64_MAC"}
    
    FatalError["FATAL_ERROR<br/>x86_64 not supported"]
    Warning["WARNING<br/>Unofficial support"]
    DisableMetal["Set MLX_BUILD_METAL=OFF"]
    
    Linux{"System != Darwin"}
    
    SystemCheck --> Darwin
    SystemCheck --> Linux
    
    Darwin --> X86Mac
    X86Mac -->|Yes| EnableX64
    EnableX64 -->|OFF| FatalError
    EnableX64 -->|ON| Warning
    Warning --> DisableMetal
    
    X86Mac -->|No| MetalEnabled["Metal Enabled<br/>Apple Silicon"]
    
    Linux -->|Linux| DisableMetal
```

**Platform Validation Logic**

The system checks `CMAKE_SYSTEM_NAME` and `CMAKE_SYSTEM_PROCESSOR` [CMakeLists.txt:54-78](). On Darwin (macOS), it verifies the processor is not x86_64 unless `MLX_ENABLE_X64_MAC` is explicitly enabled. x86_64 builds are unsupported and trigger a fatal error by default because Metal requires Apple Silicon [CMakeLists.txt:59-73](). On non-Darwin systems, the Metal backend is automatically disabled [CMakeLists.txt:77]().

**Sources:** [CMakeLists.txt:53-79]()

## Compiler Configuration and Optimization

### CCache Integration

When `MLX_USE_CCACHE` is enabled, the build system searches for the ccache program and configures it as a compiler launcher for C, C++, and CUDA [CMakeLists.txt:80-88](). Environment variables `CCACHE_BASEDIR`, `CCACHE_IGNOREHEADERS`, and `CCACHE_NOHASHDIR` are set during Python builds to avoid cache misses [setup.py:156-160]().

### Sanitizer Configuration

MLX supports three sanitizers with mutually exclusive constraints between ASan and TSan:

```mermaid
graph TB
    Sanitizers["Sanitizer Options"]
    
    ASAN["USE_ASAN"]
    UBSAN["USE_UBSAN"]
    TSAN["USE_TSAN"]
    
    ASANFlags["-fsanitize=address"]
    UBSANFlags["-fsanitize=undefined"]
    TSANFlags["-fsanitize=thread"]
    
    MutualCheck{"ASan AND TSan"}
    FatalError["FATAL_ERROR<br/>Mutually exclusive"]
    
    Sanitizers --> ASAN
    Sanitizers --> UBSAN
    Sanitizers --> TSAN
    
    ASAN --> ASANFlags
    UBSAN --> UBSANFlags
    TSAN --> TSANFlags
    
    ASAN --> MutualCheck
    TSAN --> MutualCheck
    MutualCheck -->|Both ON| FatalError
    
    ASANFlags --> CompileFlags["SANITIZER_COMPILE_FLAGS"]
    UBSANFlags --> CompileFlags
    TSANFlags --> CompileFlags
    
    ASANFlags --> LinkFlags["SANITIZER_LINK_FLAGS"]
    UBSANFlags --> LinkFlags
    TSANFlags --> LinkFlags
```

**Sanitizer Implementation**

The sanitizer flags are accumulated in `SANITIZER_COMPILE_FLAGS` and `SANITIZER_LINK_FLAGS` lists [CMakeLists.txt:97-145](), which are then applied to the `mlx` target [CMakeLists.txt:156-157](). TSan is prohibited on macOS and with MSVC compiler [CMakeLists.txt:130-137]().

**Sources:** [CMakeLists.txt:80-145](), [setup.py:156-160]()

## CUDA Backend Configuration

CUDA backend support is enabled via `MLX_BUILD_CUDA` and requires enabling the CUDA language in CMake [CMakeLists.txt:159-167]().

**CUDA Language Enable**

When `MLX_BUILD_CUDA` is ON, the CMake project enables CUDA as a language and finds the `CUDAToolkit` and `CUDNN` packages [CMakeLists.txt:159-162](). Toolkit version 13.1 is explicitly prohibited due to compatibility issues [CMakeLists.txt:163-166]().

**Architecture Targeting**

During Python wheel builds, `setup.py` configures CUDA architectures for compatibility across NVIDIA GPUs [setup.py:121-135]():
- **Real architectures**: 75-real, 80-real, 120a-real (and 90a-real, 100a-real, 121a-real on Linux)
- **Virtual architecture**: 120-virtual for forward compatibility

**Sources:** [CMakeLists.txt:159-167](), [setup.py:121-138]()

## Python Bindings and Stub Generation Integration

Python bindings are built using nanobind when `MLX_BUILD_PYTHON_BINDINGS=ON` [CMakeLists.txt:35](), [python/src/CMakeLists.txt:1-32]().

```mermaid
graph TB
    NanobindMod["nanobind_add_module(core)<br/>python/src/CMakeLists.txt:1-32"]
    StubGen{"MLX_BUILD_PYTHON_STUBS"}
    StubAdd["nanobind_add_stub(core_stub)<br/>python/src/CMakeLists.txt:34-64"]
    LinkTarget["target_link_libraries(core PRIVATE mlx)<br/>python/src/CMakeLists.txt:88"]
    
    NanobindMod --> StubGen
    StubGen -->|ON| StubAdd
    StubGen -->|OFF| LinkTarget
    StubAdd --> LinkTarget
```

**Stub Generation**

The `nanobind_add_stub` command generates `.pyi` type stubs for the `mlx.core` extension module [python/src/CMakeLists.txt:34-64](), utilizing pattern definitions from `python/mlx/_stub_patterns.txt` [python/src/CMakeLists.txt:44-45]() to ensure complete type hints for IDEs and static analysis tools.

**Sources:** [CMakeLists.txt:35](), [python/src/CMakeLists.txt:1-98](), [python/mlx/_stub_patterns.txt:1-44]()

## Build Targets and Subdirectories

The main `mlx` target is created as a library [CMakeLists.txt:153]() with position-independent code [CMakeLists.txt:27](). Subdirectories are conditionally added based on build options [mlx/CMakeLists.txt:1-116]():

```mermaid
graph TB
    RootCMake["mlx/CMakeLists.txt"]
    
    Common["add_subdirectory(backend/common)<br/>mlx/CMakeLists.txt:87"]
    CPUCheck{"MLX_BUILD_CPU"}
    CPUSub["backend/cpu"]
    NoCPU["backend/no_cpu"]
    
    MetalCheck{"MLX_BUILD_METAL"}
    MetalSub["backend/metal"]
    NoMetal["backend/no_metal.cpp"]
    
    CudaCheck{"MLX_BUILD_CUDA"}
    CudaSub["backend/cuda"]
    NoCuda["backend/no_cuda.cpp"]
    
    RootCMake --> Common
    RootCMake --> CPUCheck
    CPUCheck -->|ON| CPUSub
    CPUCheck -->|OFF| NoCPU
    
    RootCMake --> MetalCheck
    MetalCheck -->|ON| MetalSub
    MetalCheck -->|OFF| NoMetal
    
    RootCMake --> CudaCheck
    CudaCheck -->|ON| CudaSub
    CudaCheck -->|OFF| NoCuda
```

**Sources:** [CMakeLists.txt:1-189](), [mlx/CMakeLists.txt:1-116]()

---

# Page: Multi-Stage Python Packaging

# Multi-Stage Python Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [cmake/Findnvpl.cmake](cmake/Findnvpl.cmake)
- [docs/src/install.rst](docs/src/install.rst)
- [examples/extensions/pyproject.toml](examples/extensions/pyproject.toml)
- [examples/extensions/requirements.txt](examples/extensions/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [python/mlx/_stub_patterns.txt](python/mlx/_stub_patterns.txt)
- [python/mlx/extension.py](python/mlx/extension.py)
- [python/mlx/py.typed](python/mlx/py.typed)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes MLX's PyPI packaging strategy that separates Python bindings from backend-specific binaries. This approach minimizes the number of wheel files that need to be built and distributed while maintaining compatibility across multiple Python versions, platforms, and hardware backends.

For information about the underlying CMake build system, see [CMake Build Configuration](#8.1). For details on how packages are built in CI/CD, see [CI/CD Pipeline and Testing](#8.3).

Sources: [setup.py:56-74](), [CMakeLists.txt:32-48]()

## Two-Stage Build Strategy

MLX uses a two-stage build process to avoid combinatorial explosion of wheel variants. Instead of building wheels for every combination of Python version, platform, and backend, the build is split into two distinct stages:

* **Stage 1 — Frontend Package (`mlx`)**: Contains Python bindings, pure Python code (`mlx/*.py`), type stubs, and metadata. Excludes backend-specific binaries (`libmlx.dylib`, `mlx.metallib`, `libmlx.so`). Built for each Python version on each platform with Python ABI tags (e.g., `cp310-cp310`) [setup.py:56-63]().
* **Stage 2 — Backend Packages (`mlx-metal`, `mlx-cuda-12`, `mlx-cuda-13`, `mlx-cpu`)**: Contains only backend binaries and headers. Python-version agnostic (`py3-none`), built once per platform, and shared across all Python versions [setup.py:64-69]().

```mermaid
graph TB
    subgraph "Stage 1: Frontend Package"
        MLX["mlx package<br/>setup.py"]
        PyVersions["Python Versions:<br/>3.10+ (cp310, cp311, etc.)"]
        Platforms1["Platforms:<br/>macOS, Linux"]
    end
    
    subgraph "Stage 2: Backend Packages"
        Metal["mlx-metal<br/>setup.py"]
        CUDA["mlx-cuda-12 / mlx-cuda-13<br/>setup.py"]
        CPU["mlx-cpu<br/>setup.py"]
        BackendBinaries["Binaries:<br/>libmlx.so / libmlx.dylib,<br/>mlx.metallib"]
    end
    
    MLX --> PyVersions
    MLX --> Platforms1
    
    Metal --> BackendBinaries
    CUDA --> BackendBinaries
    CPU --> BackendBinaries
    
    MLX -.->|"install_requires dependency"| Metal
    MLX -.->|"extras_require dependency"| CUDA
    MLX -.->|"extras_require dependency"| CPU
```

Sources: [setup.py:56-69]()

---

## Stage 1: Frontend Package (`mlx`)

### Build Configuration

Stage 1 is triggered when `MLX_BUILD_FRONTEND_PACKAGE=1` is set in the environment [setup.py:70](). The `CMakeBuild` extension handler (`setup.py`) configures CMake to compile python bindings using `nanobind` while setting output directories to encapsulate only frontend assets [setup.py:85-168]().

```mermaid
graph TD
    Env["os.environ.get('MLX_BUILD_FRONTEND_PACKAGE')"] -->|Enabled| CB["CMakeBuild.build_extension()"]
    CB --> CMakeArgs["cmake_args configure:<br/>-DMLX_BUILD_PYTHON_BINDINGS=ON<br/>-DBUILD_SHARED_LIBS=ON"]
    CMakeArgs --> Binaries["Builds mlx.core extension module<br/>setup.py:174"]
```

Sources: [setup.py:70-74](), [setup.py:85-168]()

### Package Contents and Dependencies

The base `mlx` package declares platform-specific required and optional dependencies to pull in the matching backend package from Stage 2 [docs/src/install.rst:12-55]() :
- **macOS**: Automatically depends on `mlx-metal` matching the exact release version.
- **Linux**: Provides `extras_require` options for `cuda12`, `cuda13`, and `cpu` [docs/src/install.rst:28-55]().

Sources: [setup.py:26-53](), [docs/src/install.rst:12-55]()

---

## Stage 2: Backend Packages

### Build Configuration

Stage 2 is triggered via `MLX_BUILD_BACKEND_PACKAGE=1` [setup.py:71](). Depending on the target operating system and flags like `MLX_BUILD_CUDA=ON` [setup.py:73](), `setup.py` builds the appropriate backend package (`mlx-metal`, `mlx-cuda-12`, `mlx-cuda-13`, or `mlx-cpu`) [setup.py:308-335]().

```mermaid
graph TD
    BackendEnv["os.environ.get('MLX_BUILD_BACKEND_PACKAGE')"] -->|Enabled| SystemCheck{"platform.system()"}
    SystemCheck -->|Darwin| MetalBuild["mlx-metal<br/>CMakeLists.txt:36"]
    SystemCheck -->|Linux| CudaCheck{"MLX_BUILD_CUDA=ON?"}
    CudaCheck -->|Yes| CudaBuild["mlx-cuda-12 or mlx-cuda-13<br/>setup.py:17-23"]
    CudaCheck -->|No| CpuBuild["mlx-cpu<br/>CMakeLists.txt:37"]
```

Sources: [setup.py:16-23](), [setup.py:70-74](), [CMakeLists.txt:36-38]()

### Backend Artifacts

* **`mlx-metal`**: Contains `libmlx.dylib` and pre-compiled Metal kernels (`mlx.metallib`) or JIT compilation stubs [CMakeLists.txt:36](), [CMakeLists.txt:44]().
* **`mlx-cuda-12` / `mlx-cuda-13`**: Contains `libmlx.so` linked against CUDA toolkits, declaring runtime pip dependencies on NVIDIA libraries like `nvidia-cublas-cu12`, `nvidia-cudnn-cu12`, and `nvidia-nccl-cu12` [setup.py:16-23](), [CMakeLists.txt:159-167]().
* **`mlx-cpu`**: Contains `libmlx.so` built with `MLX_BUILD_METAL=OFF` and `MLX_BUILD_CUDA=OFF`, linking against system BLAS/LAPACK libraries [CMakeLists.txt:37](), [CMakeLists.txt:77](), [CMakeLists.txt:278-300]().

Sources: [setup.py:16-23](), [CMakeLists.txt:36-44](), [CMakeLists.txt:159-167](), [CMakeLists.txt:278-300]()

---

## Version Management

Version strings are dynamically evaluated from `mlx/version.h` via `get_version()` in `setup.py` [setup.py:26-53]():
- Parses `#define MLX_VERSION_MAJOR`, `_MINOR`, and `_PATCH` [setup.py:27-34]().
- Appends `.devYYYYMMDD` if `PYPI_RELEASE` or `DEV_RELEASE` environment variables indicate a development build [setup.py:36-40]().
- Appends the short git commit hash for local builds [setup.py:41-52]().

Sources: [setup.py:26-53]()

---

# Page: CI/CD Pipeline and Testing

# CI/CD Pipeline and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-docs/action.yml](.github/actions/build-docs/action.yml)
- [.github/actions/build-macos/action.yml](.github/actions/build-macos/action.yml)
- [.github/actions/build/action.yml](.github/actions/build/action.yml)
- [.github/actions/test-linux/action.yml](.github/actions/test-linux/action.yml)
- [.github/actions/test-macos/action.yml](.github/actions/test-macos/action.yml)
- [.github/actions/test-wheel/action.yml](.github/actions/test-wheel/action.yml)
- [.github/actions/test-windows/action.yml](.github/actions/test-windows/action.yml)
- [.github/scripts/find-eligible-contributors.js](.github/scripts/find-eligible-contributors.js)
- [.github/scripts/update-bypass-list.js](.github/scripts/update-bypass-list.js)
- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/update_bypass_list.yml](.github/workflows/update_bypass_list.yml)
- [mlx/backend/cuda/wddm.cpp](mlx/backend/cuda/wddm.cpp)
- [mlx/backend/cuda/wddm.h](mlx/backend/cuda/wddm.h)
- [mlx/memory.h](mlx/memory.h)
- [mlx/version.cpp](mlx/version.cpp)
- [mlx/version.h](mlx/version.h)
- [python/src/memory.cpp](python/src/memory.cpp)
- [python/tests/mlx_tests.py](python/tests/mlx_tests.py)
- [python/tests/run.py](python/tests/run.py)
- [python/tests/test_memory.py](python/tests/test_memory.py)
- [python/tests/test_zero_copy.py](python/tests/test_zero_copy.py)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/cuda_tests.cpp](tests/cuda_tests.cpp)

</details>



This document describes the GitHub Actions-based continuous integration and deployment (CI/CD) infrastructure for MLX. The system automates building, testing, and releasing MLX across multiple platforms (macOS, Linux with CPU/CUDA backends, Windows) and Python versions (including standard and free-threaded builds like `3.10`-`3.14t`).

The CI/CD pipeline implements the two-stage build strategy described in [Multi-Stage Python Packaging](#8.2), producing the main `mlx` package for all Python versions and platform-specific backend packages (`mlx-metal`, `mlx-cuda`, `mlx-cpu`) for Python 3.10. For information about the build system configuration itself, see [CMake Build Configuration](#8.1).

Sources: [.github/workflows/release.yml:1-120](), [.github/workflows/build_and_test.yml:1-80]()

## Workflow Architecture

The CI/CD system consists of primary workflows defined in `.github/workflows/`:

| Workflow File | Name | Trigger | Primary Purpose |
|--------------|------|---------|-----------------|
| `release.yml` | Release build | `push: tags: v*`, manual dispatch, schedule | Build Python wheels for nightly or official releases and deploy documentation |
| `build_and_test.yml` | Build and Test | `pull_request`, `push: branches: [main, test/*]`, manual dispatch | Core CI validation, lint checks, test suites across OSes, sanitizers, and container builds |
| `update_bypass_list.yml` | Update bypass list | `pull_request_target: types: closed`, schedule, manual dispatch | Updates interaction-limits bypass list with eligible contributors |
| `documentation.yml` | Documentation | Manual dispatch / Release integration | Build and deploy documentation |

### Workflow Job Structure

The diagram below shows the job dependency graph for the main PR/push and release workflows:

```mermaid
graph TB
    subgraph "Triggers"
        PR["pull_request / push"]
        TagPush["push: tags: v*"]
    end
    
    subgraph "build_and_test.yml Jobs"
        CheckLint["check_lint<br/>(pre-commit/action)"]
        BuildTest["build_and_test<br/>matrix: Linux/Windows x86_64/aarch64<br/>toolkits: cpu, cuda-12.6/12.9/13.0"]
        MacBuild["mac_build<br/>matrix: macos-target, toolkit"]
        MacTest["mac_test<br/>(self-hosted macOS runners)"]
        Sanitizer["linux_sanitizer_build_and_test<br/>matrix: ASAN, UBSAN"]
        Fedora["linux_fedora_build_cpp<br/>container: fedora:42"]
    end
    
    subgraph "release.yml Jobs"
        BuildDocs["build_documentation"]
        DeployDocs["deploy_documentation"]
        BuildFrontend["build_frontend<br/>matrix: Python 3.10-3.14t"]
        BuildBackend["build_backend<br/>matrix: CPU/CUDA toolkits"]
        BuildMacWheels["build_mac_wheels<br/>matrix: Python versions"]
    end
    
    PR --> CheckLint
    CheckLint --> BuildTest
    CheckLint --> MacBuild
    CheckLint --> Sanitizer
    CheckLint --> Fedora
    MacBuild --> MacTest
    
    TagPush --> BuildDocs
    TagPush --> BuildFrontend
    TagPush --> BuildBackend
    TagPush --> BuildMacWheels
    BuildDocs --> DeployDocs
```

Sources: [.github/workflows/release.yml:1-95](), [.github/workflows/build_and_test.yml:1-205](), [.github/workflows/update_bypass_list.yml:1-24]()

## Release Workflow and Build Matrix

The release workflow (`.github/workflows/release.yml`) builds MLX across an extensive matrix of operating systems, architectures, Python versions, and hardware toolkits.

### Matrix Dimensions

- **Python Versions (`*pyver`)**: `['3.10', '3.11', '3.12', '3.13', '3.13t', '3.14', '3.14t']` (with platform exclusions such as Windows on ARM skipping `3.10`) [.github/workflows/release.yml:61-66]()
- **Operating Systems & Architectures**: `Linux` and `Windows` (`x86_64`, `aarch64`), plus dedicated macOS runners (`macos-26-xlarge`) [.github/workflows/release.yml:58-60](), [.github/workflows/release.yml:144]()
- **Toolkits**: `cpu`, `metal`, `jit`, and CUDA variants (`cuda-12.9`, `cuda-13.0`) [.github/workflows/release.yml:103](), [.github/workflows/build_and_test.yml:36]()

### Two-Stage Build Process

The frontend bindings and backend libraries are compiled separately:
1. **Frontend (`build_frontend`, `MLX_BUILD_STAGE=1`)**: Produces core Python bindings and graph structures (`mlx-*.whl`) across all Python versions.
2. **Backend (`build_backend`, `MLX_BUILD_STAGE=2`)**: Produces hardware-accelerated kernels (`mlx_cpu`, `mlx_metal`, `mlx_cuda`) typically built for Python 3.10 or specialized targets.

Sources: [.github/workflows/release.yml:55-188](), [.github/actions/build-macos/action.yml:1-39]()

## Testing Infrastructure

Testing covers both Python and C++ layers, executed via composite actions like `test-linux` [.github/actions/test-linux/action.yml:1-69]() and `test-macos` [.github/actions/test-macos/action.yml:1-76]().

### C++ Unit Testing Suite (`doctest`)

C++ tests are orchestrated using the `doctest` framework (`tests/CMakeLists.txt:1-54`), compiling a standalone `tests` executable that runs modular test files:
- `allocator_tests.cpp`, `array_tests.cpp`, `autograd_tests.cpp` [.github/tests/../tests/CMakeLists.txt:26-29]()
- `compile_tests.cpp`, `custom_vjp_tests.cpp`, `eval_tests.cpp` [.github/tests/../tests/CMakeLists.txt:31-37]()
- `gpu_tests.cpp`, `cuda_tests.cpp`, `residency_tests.cpp` (when Metal or CUDA backends are enabled) [tests/CMakeLists.txt:9-20]()

### Python Testing Suite & Test Runners

Python tests use `unittest` combined with custom test harness classes defined in `python/tests/mlx_tests.py`:
- `MLXTestRunner`: Inherits from `unittest.TestProgram`, automatically clears streams on test completion and exits with appropriate status codes [python/tests/mlx_tests.py:34-44]().
- `MLXTestCase`: Base test case providing device switching (`setUp`/`tearDown`) and helper assertions like `assertCmpNumpy` and `assertEqualArray` [python/tests/mlx_tests.py:46-107]().
- Memory management validation is tested explicitly in `python/tests/test_memory.py` (`TestMemory`), checking array buffer sizing, active/peak memory limits, and cache limits [python/tests/test_memory.py:9-100]().

```mermaid
graph TB
    subgraph "Python Test Execution"
        RunPy["python python/tests/run.py -v"]
        MLXTest["python/tests/mlx_tests.py<br/>MLXTestCase / MLXTestRunner"]
        MemTest["python/tests/test_memory.py<br/>TestMemory"]
        DistTest["python/tests/mpi_test_distributed.py<br/>python/tests/ring_test_distributed.py"]
    end
    
    subgraph "C++ Test Execution"
        CppTests["build/tests/tests<br/>doctest runner"]
        AllocTests["allocator_tests.cpp"]
        ArrayTests["array_tests.cpp"]
        GPUTests["cuda_tests.cpp / gpu_tests.cpp"]
    end
    
    RunPy --> MLXTest
    MLXTest --> MemTest
    RunPy --> DistTest
    CppTests --> AllocTests
    CppTests --> ArrayTests
    CppTests --> GPUTests
```

Sources: [python/tests/mlx_tests.py:1-107](), [python/tests/test_memory.py:1-103](), [tests/CMakeLists.txt:1-53]()

### Distributed and Sanitizer Testing

- **MPI & Ring Distributed Tests**: Run across multiple ranks (`mpirun -np 8` or `mlx.launch -n 8`) to validate collective communications and ring topologies [.github/actions/test-linux/action.yml:18-32](), [.github/actions/test-macos/action.yml:36-47]().
- **Sanitizers**: Linux sanitizer jobs (`linux_sanitizer_build_and_test`) run AddressSanitizer (`ASAN`) and UndefinedBehaviorSanitizer (`UBSAN`) builds to catch memory corruption and UB [.github/workflows/build_and_test.yml:151-183]().
- **Container Build Checks**: Alpine/Fedora container builds (`linux_fedora_build_cpp`) verify strict cross-platform C++ compilation compatibility [.github/workflows/build_and_test.yml:184-205]().

Sources: [.github/workflows/build_and_test.yml:151-205](), [.github/actions/test-linux/action.yml:18-32]()

## Utility Workflows

- **Bypass List Maintenance**: The `.github/workflows/update_bypass_list.yml` workflow runs periodically or upon PR closures, using `.github/scripts/update-bypass-list.js` to manage interaction-limits bypass lists for eligible repository contributors [.github/workflows/update_bypass_list.yml:1-24]().

Sources: [.github/workflows/update_bypass_list.yml:1-24]()

Sources: [.github/workflows/release.yml:1-250](), [.github/workflows/build_and_test.yml:1-205](), [python/tests/mlx_tests.py:1-107](), [tests/CMakeLists.txt:1-53]()

---

# Page: Documentation and Benchmarks

# Documentation and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/cpp/autograd.cpp](benchmarks/cpp/autograd.cpp)
- [benchmarks/cpp/compare_devices.cpp](benchmarks/cpp/compare_devices.cpp)
- [benchmarks/cpp/irregular_strides.cpp](benchmarks/cpp/irregular_strides.cpp)
- [benchmarks/cpp/single_ops.cpp](benchmarks/cpp/single_ops.cpp)
- [benchmarks/python/comparative/bench_mlx.py](benchmarks/python/comparative/bench_mlx.py)
- [benchmarks/python/comparative/bench_torch.py](benchmarks/python/comparative/bench_torch.py)
- [benchmarks/python/comparative/compare.py](benchmarks/python/comparative/compare.py)
- [benchmarks/python/single_ops.py](benchmarks/python/single_ops.py)
- [benchmarks/python/time_utils.py](benchmarks/python/time_utils.py)
- [docs/Doxyfile](docs/Doxyfile)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/src/_static/mlx_logo.png](docs/src/_static/mlx_logo.png)
- [docs/src/_static/mlx_logo_dark.png](docs/src/_static/mlx_logo_dark.png)
- [docs/src/conf.py](docs/src/conf.py)
- [docs/src/cpp/ops.rst](docs/src/cpp/ops.rst)
- [docs/src/index.rst](docs/src/index.rst)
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
- [examples/cpp/distributed.cpp](examples/cpp/distributed.cpp)
- [examples/cpp/linear_regression.cpp](examples/cpp/linear_regression.cpp)
- [examples/cpp/logistic_regression.cpp](examples/cpp/logistic_regression.cpp)
- [examples/cpp/tutorial.cpp](examples/cpp/tutorial.cpp)
- [examples/python/linear_regression.py](examples/python/linear_regression.py)
- [mlx/backend/metal/kernels/reduction/ops.h](mlx/backend/metal/kernels/reduction/ops.h)

</details>



The MLX project maintains a comprehensive documentation structure built with Sphinx and Doxygen, alongside extensive performance and comparative benchmarking suites located in the `benchmarks/` directory. This infrastructure ensures rigorous API documentation, developer guides, and continuous performance tracking against frameworks like PyTorch across CPU, Metal, and CUDA backends.

---

## 1. Documentation Source Structure and Sphinx Configuration

The documentation sources reside entirely within the `docs/` directory. Sphinx parses ReStructuredText (`.rst`) files under `docs/src/`, configured by `docs/src/conf.py`. C++ API documentation is integrated using Breathe, which bridges Doxygen XML output (`docs/Doxyfile`) into Sphinx directives.

The project configuration defines project metadata, extensions (`sphinx.ext.autodoc`, `breathe`, etc.), Intersphinx mappings for external libraries (`python`, `numpy`), and custom hooks for handling `nanobind` function signatures `[docs/src/conf.py:20-86]().`

The top-level table of contents and document hierarchy are defined in `docs/src/index.rst`, organizing user guides, C++/Python API references, and developer extensions into distinct sections `[docs/src/index.rst:28-100]()`.

```mermaid
graph TD
    A["index.rst"] --> B["conf.py"]
    B --> C["SphinxDocEngine"]
    D["Doxyfile"] --> E["DoxygenXML"]
    E --> F["BreatheExtension"]
    F --> C
    C --> G["HTMLOutputDocs"]

    subgraph "Documentation Sources [docs/]"
    A
    B
    D
    end
```
*Figure 1: Documentation pipeline architecture mapping `docs/src/index.rst` and `docs/src/conf.py` to Sphinx and Breathe outputs.*

**Sources:** `docs/src/index.rst`, `docs/src/conf.py`

---

## 2. Python Comparative Benchmarking Suite

The comparative benchmarking suite (`benchmarks/python/comparative/`) evaluates MLX performance against PyTorch across standard deep learning primitives, operations, and data types.

### Orchestration and Filtering (`compare.py`)
The orchestrator script `benchmarks/python/comparative/compare.py` executes benchmark commands against both MLX and PyTorch implementations (`bench_mlx.py` and `bench_torch.py`), computing relative speedups and filtering benchmarks via regular expression matching.

- **`run_or_raise`**: Executes subprocesses capturing stdout/stderr and parses execution times `[benchmarks/python/comparative/compare.py:15-23]()`.
- **`compare`**: Runs `bench_mlx.py` and `bench_torch.py` with identical argument lists, calculating percentage performance differences `[benchmarks/python/comparative/compare.py:25-30]()`.
- **`make_predicate`**: Constructs positive and negative regex filters to select specific benchmark subsets (e.g., binary ops, reduction ops, matmuls) `[benchmarks/python/comparative/compare.py:48-64]()`.

### Backend Benchmarking Implementations (`bench_mlx.py` & `bench_torch.py`)
Both framework benchmark runners parse command-line arguments to construct tensors, execute a warmup phase of 10 iterations, and time 100 execution iterations using `time.perf_counter()` [benchmarks/python/comparative/bench_mlx.py:37-45](), [benchmarks/python/comparative/bench_torch.py:36-44]().

PyTorch benchmarks enforce explicit stream synchronization on non-CPU devices (`torch.mps.synchronize()` or `torch.cuda.synchronize()`) to account for asynchronous GPU kernel execution `[benchmarks/python/comparative/bench_torch.py:47-52]()`.

```mermaid
graph TD
    A["compare.py"] -->|"sys.executable bench_mlx.py"| B["bench_mlx.py"]
    A -->|"sys.executable bench_torch.py"| C["bench_torch.py"]
    B --> D["mx.eval / Warmup & Timing"]
    C --> E["torch.cuda.synchronize / Timing"]
    B --> F["Relative Speedup Metric"]
    C --> F

    subgraph "Comparative Benchmark Execution [benchmarks/python/comparative/]"
    A
    B
    C
    end
```
*Figure 2: Benchmark orchestration flow linking `compare.py` to framework-specific runners `bench_mlx.py` and `bench_torch.py`.*

**Sources:** `benchmarks/python/comparative/compare.py`, `benchmarks/python/comparative/bench_mlx.py`, `benchmarks/python/comparative/bench_torch.py`

---

## 3. C++ Performance and Kernel Micro-Benchmarks

In addition to Python comparisons, MLX provides C++ micro-benchmarks under `benchmarks/cpp/` to measure low-level kernel performance across complex memory layouts, strides, and hardware devices.

### Irregular Strides and Memory Layouts (`irregular_strides.cpp`)
The `irregular_strides.cpp` suite measures the overhead of non-contiguous memory access patterns, broadcasting, and transpositions on binary operations, reductions, and type conversions.

Key benchmark functions include:
- **`time_irregular_binary_ops_1D`**: Benchmarks strided 1-D slices (`mx::slice`) with custom step sizes on `mx::add` `[benchmarks/cpp/irregular_strides.cpp:18-28]()`.
- **`time_irregular_binary_ops_2D` / `3D` / `4D`**: Evaluates multi-dimensional transpose operations (`mx::transpose`), broadcasting across individual dimensions, and higher-rank tensor combinations `[benchmarks/cpp/irregular_strides.cpp:30-120]()`.
- **`time_irregular_reshape`**: Measures reshape performance on contiguous, transposed, and broadcasted multi-dimensional arrays `[benchmarks/cpp/irregular_strides.cpp:122-165]()`.
- **`time_irregular_astype_1D` / `2D`**: Measures type conversion overhead (`mx::astype`) on strided and broadcasted tensors `[benchmarks/cpp/irregular_strides.cpp:167-192]()`.

```
| Benchmark Function              | Target Operation           | Layout Characteristic         |
|---------------------------------|----------------------------|-------------------------------+
| `time_irregular_binary_ops_1D`  | `mx::add`                  | Strided 1D slices (step=2)    |
| `time_irregular_binary_ops_2D`  | `mx::add`, `mx::transpose` | Transposed & broadcasted 2D   |
| `time_irregular_reshape`        | `mx::reshape`              | Broadcasted input tensors     |
| `time_irregular_astype_1D`      | `mx::astype`               | Strided input conversion      |
```

**Sources:** `benchmarks/cpp/irregular_strides.cpp`

---

# Page: Additional APIs and Utilities

# Additional APIs and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/linalg.rst](docs/src/python/linalg.rst)
- [mlx/backend/cpu/CMakeLists.txt](mlx/backend/cpu/CMakeLists.txt)
- [mlx/io/load.cpp](mlx/io/load.cpp)
- [mlx/io/load.h](mlx/io/load.h)
- [mlx/io/safetensors.cpp](mlx/io/safetensors.cpp)
- [mlx/linalg.cpp](mlx/linalg.cpp)
- [mlx/linalg.h](mlx/linalg.h)
- [python/src/linalg.cpp](python/src/linalg.cpp)
- [python/src/load.cpp](python/src/load.cpp)
- [python/src/load.h](python/src/load.h)
- [python/tests/test_linalg.py](python/tests/test_linalg.py)
- [python/tests/test_load.py](python/tests/test_load.py)
- [tests/linalg_tests.cpp](tests/linalg_tests.cpp)

</details>



This page provides a high-level overview of supplementary APIs and utilities available in MLX, covering I/O and serialization, model export, linear algebra, Fast Fourier Transforms (FFT), einsum, random number generation, distributed computing, optimizers, training utilities, and memory/stream management. Each section briefly introduces the core functionality and links to dedicated child pages for in-depth documentation.

## I/O, Serialization and Export

MLX provides robust capabilities for saving and loading array data and models, supporting formats like NumPy's `.npy` and `.npz`, as well as specialized formats like `safetensors` and `GGUF`. Furthermore, computation graphs and functions can be exported and imported using serialization hooks [python/tests/test_export_import.py:33-36]().

The core `save` and `load` APIs manage single arrays in `.npy` format [mlx/io/load.cpp:144-226](), while collections of arrays are handled via `.npz` [python/src/load.cpp:215-239](). Model weights and metadata are efficiently serialized using `safetensors` [mlx/io/safetensors.cpp:111-214]() and `GGUF`.

Title: Serialization and I/O Code Entity Flow
```mermaid
graph TD
    "save" --> "mlx::core::save"
    "load" --> "mlx::core::load"
    "save_safetensors" --> "mlx::core::load_safetensors"
    "export_function" --> "mlx::core::export_function"
```

For details, see [I/O, Serialization and Export](#9.1).

Sources:
- [mlx/io/load.cpp:144-226]()
- [mlx/io/safetensors.cpp:111-214]()
- [python/src/load.cpp:215-239]()
- [python/tests/test_export_import.py:33-36]()

## Linear Algebra, FFT, Einsum and Random

The `mlx.core.linalg` submodule implements comprehensive linear algebra routines, including matrix decompositions, norms, solvers, and factorizations [mlx/linalg.h:26-118](). Supported operations include singular value decomposition (`svd`) [mlx/linalg.h:66-70](), QR factorization (`qr`) [mlx/linalg.h:64](), matrix inversion (`inv`) [mlx/linalg.h:72](), Cholesky factorization (`cholesky`) [mlx/linalg.h:78](), and eigenvalue solvers (`eigh`) [mlx/linalg.h:112-113]().

Additionally, MLX provides Fast Fourier Transforms (`fft`, `ifft`, `rfft`, `irfft`), einsum path optimization, and random number generation utilities (`mlx.core.random`) for sampling from uniform, normal, and other statistical distributions.

Title: Linear Algebra Submodule Routing
```mermaid
graph TD
    "norm" --> "mlx::core::linalg::norm"
    "qr" --> "mlx::core::linalg::qr"
    "svd" --> "mlx::core::linalg::svd"
    "inv" --> "mlx::core::linalg::inv"
```

For details, see [Linear Algebra, FFT, Einsum and Random](#9.2).

Sources:
- [mlx/linalg.h:26-118]()
- [python/src/linalg.cpp:23-58]()

## Distributed Computing

MLX supports distributed computing paradigms to scale training and inference workloads across multiple devices and nodes. This infrastructure relies on collective communication primitives to synchronize arrays and gradients efficiently.

Communication backends include MPI, NCCL, and custom ring or JACCL implementations. Multi-process launch utilities coordinate distributed execution across cluster topologies.

For details, see [Distributed Computing](#9.3).

Sources:
- [mlx/backend/cuda/cuda.h:7-8]()

## Optimizers and Training Utilities

The `mlx.optimizers` module offers standard optimization algorithms used to update model parameters during training, such as SGD and Adam. These are paired with learning rate schedulers to dynamically scale step sizes.

The `mlx.utils` namespace provides auxiliary tree manipulation functions (such as `tree_map` and `tree_flatten`) and training helpers like gradient clipping and checkpointing wrappers.

For details, see [Optimizers and Training Utilities](#9.4).

Sources:
- [mlx/utils.h:10-10]()

## Memory Management and Streams API

MLX exposes fine-grained control over memory allocation and execution streams via Python and C++ APIs. The underlying allocator manages buffer reuse, and users can inspect or set memory limits using functions like `mx.set_memory_limit` and `mx.clear_cache`.

Execution streams and devices can be explicitly manipulated to manage concurrency, synchronization fences, and multi-stream data dependencies.

For details, see [Memory Management and Streams API](#9.5).

Sources:
- [mlx/utils.h:10-10]()

---

# Page: I/O, Serialization and Export

# I/O, Serialization and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/usage/export.rst](docs/src/usage/export.rst)
- [mlx/dtype.cpp](mlx/dtype.cpp)
- [mlx/dtype.h](mlx/dtype.h)
- [mlx/export.cpp](mlx/export.cpp)
- [mlx/export.h](mlx/export.h)
- [mlx/export_impl.h](mlx/export_impl.h)
- [mlx/graph_utils.cpp](mlx/graph_utils.cpp)
- [mlx/graph_utils.h](mlx/graph_utils.h)
- [mlx/io.h](mlx/io.h)
- [mlx/io/CMakeLists.txt](mlx/io/CMakeLists.txt)
- [mlx/io/gguf.cpp](mlx/io/gguf.cpp)
- [mlx/io/gguf_quants.cpp](mlx/io/gguf_quants.cpp)
- [mlx/io/load.cpp](mlx/io/load.cpp)
- [mlx/io/load.h](mlx/io/load.h)
- [mlx/io/safetensors.cpp](mlx/io/safetensors.cpp)
- [python/src/export.cpp](python/src/export.cpp)
- [python/src/load.cpp](python/src/load.cpp)
- [python/src/load.h](python/src/load.h)
- [python/tests/test_export_import.py](python/tests/test_export_import.py)
- [python/tests/test_load.py](python/tests/test_load.py)
- [tests/export_import_tests.cpp](tests/export_import_tests.cpp)
- [tests/load_tests.cpp](tests/load_tests.cpp)

</details>



## Purpose and Scope

This page details the input/output (I/O) and serialization mechanisms within MLX, documenting how arrays, model weights, and full computational graphs are saved to and loaded from persistent storage or streams. It covers format-specific handlers for NumPy (`.npy`, `.npz`), Safetensors, and GGUF formats, the abstract stream interface (`Reader` and `Writer`), and the experimental graph export and import system (`mx.export_function` / `mx.import_function`).

---

## Array Serialization

MLX provides native support for saving and loading single arrays and collections of arrays via several file formats.

### NumPy `.npy` Format

The `.npy` format is used to serialize single MLX arrays alongside their layout metadata.

#### Saving `.npy` Arrays

The function `mlx.core.save` serializes an MLX array to `.npy` format using either a file path string or an output stream writer [mlx/io/load.cpp:145-231](). Before writing, the array is made contiguous and explicitly evaluated [mlx/io/load.cpp:149-150]() to ensure its underlying buffer is populated. A NumPy header is dynamically constructed specifying the data type (mapped via `dtype_to_array_protocol`), Fortran order flag (`col_contiguous`), and the array dimensions [mlx/io/load.cpp:167-174](). Depending on the header length, version 1 or version 2 of the format is chosen [mlx/io/load.cpp:176-210](), followed by raw data writes [mlx/io/load.cpp:213-220]().

#### Loading `.npy` Arrays

The function `mlx.core.load` parses `.npy` streams [mlx/io/load.cpp:234]() by validating the magic bytes (`0x93` followed by `NUMPY`) [mlx/io/load.cpp:28-35](), reading the header length and dictionary content, and parsing the type string via `dtype_from_array_protocol` [mlx/io/load.cpp:59-117](). The payload is mapped directly into an MLX array [mlx/io/load.cpp]() with the requested shape and data type.

Sources:
- [mlx/io/load.cpp:28-117]()
- [mlx/io/load.cpp:145-231]()

### NumPy `.npz` Format

The `.npz` format archives multiple `.npy` files inside a ZIP container to store dictionaries of named arrays.

#### Saving and Loading `.npz` Arrays

MLX relies on Python bindings to handle `.npz` files through Python's built-in `zipfile` module [python/src/load.cpp:44-92](). The helper `mlx_load_npz_helper` detects ZIP archives, wraps them using `ZipFileWrapper`, and iterates over entries, invoking `mlx.core.load` on individual archive members to populate a dictionary of arrays [python/src/load.cpp:215-236]().

Sources:
- [python/src/load.cpp:44-92]()
- [python/src/load.cpp:215-236]()

### Safetensors Format

Safetensors is a secure, zero-copy-friendly serialization format designed for tensor storage with JSON-based headers.

#### Saving Safetensors

The function `mlx.core.save_safetensors` serializes a string-to-array map and optional metadata [tests/load_tests.cpp:26](). It evaluates all tensors, constructs a JSON structure holding data types, shapes, and byte offsets, and streams the header followed by contiguous tensor buffers.

#### Loading Safetensors

The function `mlx.core.load_safetensors` reads the 8-byte header length and parses the subsequent JSON metadata [mlx/io/safetensors.cpp:124-151](). For each tensor, it records the `dtype`, `shape`, and `data_offsets` [mlx/io/safetensors.cpp:170-173](). Crucially, MLX constructs lazy arrays using a `Load` primitive [mlx/io/safetensors.cpp:205-211](), deferring actual disk reads until the array is evaluated. File boundary checks guard against malformed or truncated files [tests/load_tests.cpp:56-115]().

Sources:
- [mlx/io/safetensors.cpp:124-211]()
- [tests/load_tests.cpp:18-115]()

### GGUF Format

GGUF (GGML Universal Format) stores large language models and associated metadata, supporting both standard types and quantized representations (e.g., `Q4_0`, `Q4_1`, `Q8_0`).

#### Saving and Loading GGUF

GGUF files are processed via the vendored `gguflib` library [mlx/io/CMakeLists.txt:9-25](). `load_gguf` extracts metadata and tensors from the GGUF context [mlx/io/gguf.cpp](). For quantized tensors, specialized routines like `gguf_load_quantized` parse block-based quantized formats, unpacking scales, biases, and integer weights into distinct MLX arrays (e.g., `.scales`, `.biases`) adhering to expected naming conventions [mlx/io/gguf_quants.cpp:102-171]().

Sources:
- [mlx/io/CMakeLists.txt:9-25]()
- [mlx/io/gguf.cpp:17-50]()
- [mlx/io/gguf_quants.cpp:102-171]()

---

## Model Serialization and Export

MLX provides experimental facilities to export complete Python computational graphs to disk via `mlx.core.export_function` and restore them via `mlx.core.import_function` [python/tests/test_export_import.py:27-134]().

### Exporting and Importing Computation Graphs

The C++ `FunctionExporter` and `FunctionImporter` classes serialize graph operations, inputs, and parameter states into an `.mlxfn` file format [mlx/export.cpp](). Primitives register serialization callbacks using the `SERIALIZE_PRIMITIVE` macro [mlx/export.cpp:13-21](), which pairs each primitive type with its respective `serialize`, `deserialize`, and state-extraction routines [mlx/export.cpp:36-55](). Generic template functions handle arithmetic values, nested containers, optionals, and variants during serialization [mlx/export.cpp:115-220]().

### Diagram: Primitive Serialization Flow

```mermaid
graph TD
    A["FunctionExporter"] --> B["TraversalOfComputationGraph"]
    B --> C["PrimitiveSerializer"]
    C --> D["serialize_primitive<primitive>"]
    D --> E["Writer::write"]
    E --> F["FileStream.mlxfn"]
    F --> G["Reader::read"]
    G --> H["FunctionImporter"]
    H --> I["deserialize_primitive<primitive>"]
    I --> J["ReconstructedPrimitive"]
```
Title: "Primitive Serialization and Graph Export Flow"

Sources:
- [mlx/export.cpp:13-55]()
- [mlx/export.cpp:115-220]()
- [mlx/export.cpp:330-344]()

---

## I/O Stream Abstraction

MLX defines decoupled abstract interfaces for reading and writing streams, enabling uniform handling of local files, memory buffers, and Python file-like objects.

### Reader and Writer Interfaces

The `mlx::core::io::Reader` and `mlx::core::io::Writer` classes declare pure virtual methods for stream manipulation, including `tell`, `seek`, `read`, `write`, and `is_open` [mlx/io/load.h:34-61]().

- `ParallelFileReader`: Implements `Reader` using low-level file descriptors (`open`, `lseek`, `pread`) with multi-threaded block distribution via a local `ThreadPool` [mlx/io/load.h:63-131]().
- `FileWriter`: Implements `Writer` utilizing POSIX file operations with deferred opening semantics to allow lazy evaluation prior to file truncation [mlx/io/load.h:133-224]().
- `PyFileReader`: A Python-bound reader wrapping arbitrary Python file objects by bridging read/seek/tell commands through Python buffer protocols and the Global Interpreter Lock (GIL) [python/src/load.cpp:98-181]().

### Diagram: I/O Subsystem and Stream Classes

```mermaid
classDiagram
    direction LR
    class Reader {
        <<interface>>
        +is_open() bool
        +good() bool
        +tell() size_t
        +seek(int64_t, seekdir) void
        +read(char*, size_t) void
        +read(char*, size_t, size_t) void
        +label() string
    }
    class Writer {
        <<interface>>
        +is_open() bool
        +good() bool
        +tell() size_t
        +seek(int64_t, seekdir) void
        +write(const char*, size_t) void
        +label() string
    }
    class ParallelFileReader {
        -fd_ int
        -label_ string
        +read(char*, size_t, size_t) void
    }
    class FileWriter {
        -fd_ int
        -file_path_ string
        +open() void
        +write(const char*, size_t) void
    }
    class PyFileReader {
        -pyistream_ nb.object
        +read(char*, size_t) void
    }

    Reader <|-- ParallelFileReader
    Reader <|-- PyFileReader
    Writer <|-- FileWriter
```
Title: "MLX I/O Stream Abstraction Hierarchy"

Sources:
- [mlx/io/load.h:34-224]()
- [python/src/load.cpp:98-181]()

---

# Page: Linear Algebra, FFT, Einsum and Random

# Linear Algebra, FFT, Einsum and Random

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/python/einsum_bench.py](benchmarks/python/einsum_bench.py)
- [docs/src/python/fft.rst](docs/src/python/fft.rst)
- [docs/src/python/linalg.rst](docs/src/python/linalg.rst)
- [docs/src/python/random.rst](docs/src/python/random.rst)
- [mlx/backend/cpu/CMakeLists.txt](mlx/backend/cpu/CMakeLists.txt)
- [mlx/backend/metal/fft.cpp](mlx/backend/metal/fft.cpp)
- [mlx/backend/metal/kernels/fft.h](mlx/backend/metal/kernels/fft.h)
- [mlx/backend/metal/kernels/fft.metal](mlx/backend/metal/kernels/fft.metal)
- [mlx/backend/metal/kernels/fft/radix.h](mlx/backend/metal/kernels/fft/radix.h)
- [mlx/backend/metal/kernels/fft/readwrite.h](mlx/backend/metal/kernels/fft/readwrite.h)
- [mlx/backend/metal/kernels/steel/attn/attn.h](mlx/backend/metal/kernels/steel/attn/attn.h)
- [mlx/backend/metal/kernels/steel/attn/loader.h](mlx/backend/metal/kernels/steel/attn/loader.h)
- [mlx/backend/metal/kernels/steel/attn/transforms.h](mlx/backend/metal/kernels/steel/attn/transforms.h)
- [mlx/einsum.cpp](mlx/einsum.cpp)
- [mlx/einsum.h](mlx/einsum.h)
- [mlx/fft.cpp](mlx/fft.cpp)
- [mlx/fft.h](mlx/fft.h)
- [mlx/linalg.cpp](mlx/linalg.cpp)
- [mlx/linalg.h](mlx/linalg.h)
- [mlx/random.cpp](mlx/random.cpp)
- [mlx/random.h](mlx/random.h)
- [python/src/fft.cpp](python/src/fft.cpp)
- [python/src/linalg.cpp](python/src/linalg.cpp)
- [python/src/random.cpp](python/src/random.cpp)
- [python/tests/test_einsum.py](python/tests/test_einsum.py)
- [python/tests/test_fft.py](python/tests/test_fft.py)
- [python/tests/test_linalg.py](python/tests/test_linalg.py)
- [python/tests/test_random.py](python/tests/test_random.py)
- [tests/fft_tests.cpp](tests/fft_tests.cpp)
- [tests/linalg_tests.cpp](tests/linalg_tests.cpp)
- [tests/random_tests.cpp](tests/random_tests.cpp)

</details>



This page documents the linear algebra routines, Fast Fourier Transform (FFT) operations, tensor contraction path optimization (`einsum`), and random number generation APIs available in MLX core `mlx.core`. These functionalities form the backbone of advanced numerical computing, tensor manipulation, and statistical simulation pipelines.

---

## Linear Algebra (`mlx.core.linalg`)

MLX provides a comprehensive linear algebra module under `mlx.core.linalg`, implemented in C++ [mlx/linalg.cpp:12]() and exposed to Python via Nanobind [python/src/linalg.cpp:18-21](). Operations support CPU backends [mlx/linalg.cpp:14-21]() (leveraging LAPACK and BLAS) and are being expanded to support GPU streams.

### Norms and Core Decomposition APIs
- **Norm**: Computed via `mlx::core::linalg::norm` [mlx/linalg.cpp:176](), supporting vector and matrix norms depending on axes and `ord` specifications [python/src/linalg.cpp:60-77](). Vector norms support orders like `0`, `1`, `2`, `inf`, `-inf`, and general $p$-norms [python/src/linalg.cpp:90-105](). Matrix norms support Frobenius (`'fro'`), nuclear (`'nuc'`), operator 1/2/-1/-2/inf/-inf norms [python/src/linalg.cpp:90-105]().
- **QR Factorization**: Computed via `mlx::core::linalg::qr` [python/tests/test_linalg.py:129](), returning orthogonal `Q` and upper-triangular `R` matrices such that $A = Q R$ [python/tests/test_linalg.py:130]().
- **Singular Value Decomposition (SVD)**: Computed via `mlx::core::linalg::svd` [mlx/linalg.cpp:130](), returning `U`, `S`, and `Vt`.
- **Eigenvalue Decomposition (`eigh`)**: Computes eigenvalues and eigenvectors for symmetric/Hermitian matrices [python/src/linalg.cpp:300-319]().
- **Matrix Inverse (`inv`)**: Computes matrix multiplicative inverse [python/src/linalg.cpp:174-187]().

```mermaid
graph TD
    PyNorm["python/src/linalg.cpp: norm()"] --> CppNorm["mlx/linalg.cpp: mlx::core::linalg::norm()"]
    PyQR["python/src/linalg.cpp: qr()"] --> CppQR["mlx/linalg.h: mlx::core::linalg::qr()"]
    PySVD["python/src/linalg.cpp: svd()"] --> CppSVD["mlx/linalg.h: mlx::core::linalg::svd()"]
    CppNorm --> CPUStream["mlx::linalg.cpp: check_cpu_stream()"]
    CppQR --> CPUStream
    CppSVD --> CPUStream
    CPUStream --> LAPACK["External LAPACK / BLAS"]
```
Sources: [mlx/linalg.cpp:12-33](), [mlx/linalg.cpp:176-195](), [python/src/linalg.cpp:18-105]()

---

## Fast Fourier Transform (`mlx.core.fft`)

MLX provides a NumPy-compatible FFT suite under `mlx.core.fft` [python/tests/test_fft.py:18](). 

### Core and Multi-Dimensional Transforms
- **1D Transforms**: `fft`, `ifft`, `rfft`, `irfft` [python/tests/test_fft.py:29-60]().
- **N-Dimensional Transforms**: `fftn`, `ifftn`, `rfftn`, `irfftn`, alongside convenience wrappers `fft2`, `ifft2`, `rfft2`, and `irfft2` [python/tests/test_fft.py:70-78]().
- **Normalization Modes**: Supports `"backward"`, `"ortho"`, and `"forward"` scaling options [python/tests/test_fft.py:105-116]().

### Backend Implementation and Planning
The Metal backend implements highly optimized shared-memory and batched FFT routines [mlx/backend/metal/fft.cpp:26-27](). For sizing, `plan_fft(int n)` handles prime factorization [mlx/backend/metal/fft.cpp:40-54](), selecting between **Stockham FFT** for power-of-two/small composite sizes [mlx/backend/metal/fft.cpp:94-116](), **Rader's algorithm** for prime factors [mlx/backend/metal/fft.cpp:171-186](), **Bluestein's algorithm** for large arbitrary sizes [mlx/backend/metal/fft.cpp:152-156](), and **Four-Step FFT** for massive sizes exceeding threadgroup memory limits [mlx/backend/metal/fft.cpp:128-150]().

```mermaid
graph TD
    PythonFFT["python/tests/test_fft.py: mx.fft.*"] --> CppFFTPrv["mlx/fft.cpp: FFT Primitive"]
    CppFFTPrv --> MetalFFT["mlx/backend/metal/fft.cpp: plan_fft()"]
    MetalFFT --> CheckStockham{"n <= MAX_STOCKHAM_FFT_SIZE?"}
    CheckStockham -->|Yes| StockhamPlan["mlx/backend/metal/fft.cpp: plan_stockham_fft()"]
    CheckStockham -->|No| CheckFourStep{"Power of 2 or Bluestein?"}
    CheckFourStep -->|Power of 2| FourStep["mlx/backend/metal/fft.cpp: FourStepParams"]
    CheckFourStep -->|Arbitrary| Bluestein["mlx/backend/metal/fft.cpp: bluestein_n"]
```
Sources: [mlx/backend/metal/fft.cpp:26-192](), [python/tests/test_fft.py:18-131]()

---

## Einsum Path Optimization (`mlx.core.einsum`)

Tensor contractions via Einstein summation are processed in `mlx/einsum.cpp` following opt_einsum/NumPy heuristics [mlx/einsum.cpp:14-17]().

### Parsing and Path Planning
1. **Subscript Parsing**: The `parse` function strips whitespace and splits left-hand side inputs from right-hand side outputs, inferring missing output subscripts automatically [mlx/einsum.cpp:60-108]().
2. **Cost and Scaling**: `compute_cost_and_scaling` calculates operation FLOP costs and intermediate sizes [mlx/einsum.cpp:145-163]().
3. **Greedy Path Optimization**: `greedy_path` evaluates all pairwise contraction combinations, eliminating pairs exceeding memory limits or naive costs, and iteratively builds an optimal contraction sequence (`PathNode`) [mlx/einsum.cpp:165-239]().

```mermaid
graph TD
    EinsumExpr["mlx/einsum.cpp: parse(subscripts)"] --> ParseLHS["Extract and clean LHS/RHS"]
    ParseLHS --> ComputeCost["mlx/einsum.cpp: compute_cost_and_scaling()"]
    ComputeCost --> GreedyPath["mlx/einsum.cpp: greedy_path()"]
    GreedyPath --> EvaluatePairs["Iterate pairwise contractions"]
    EvaluatePairs --> FilterMem["Check memory_limit & cost_limit"]
    FilterMem --> EmitPath["Emit vector of PathNode"]
```
Sources: [mlx/einsum.cpp:60-239]()

---

## Random Number Generation (`mlx.core.random`)

MLX provides explicit, thread-safe, and parallelizable PRNG key management [python/src/random.cpp:61-65]() using the **Threefry 2x32** counter-based random number generator [tests/random_tests.cpp:78-84]().

### Key Management APIs
- `key(seed)`: Creates a 64-bit seed into a two-element `uint32` array `[k1, k2]` [mlx/random.h:39](), [mlx/random.cpp:31-35]().
- `split(key, num)`: Splits an RNG key into `num` independent sub-keys using `bits` generation [mlx/random.h:57-61](), [mlx/random.cpp:86-88]().
- `KeySequence`: Thread-local sequence tracker handling implicit default keys [mlx/random.h:15-36]().

### Distribution Functions
- `uniform(low, high, shape, dtype, key)`: Generates values in half-open interval $[low, high)$ [mlx/random.cpp:100-146]().
- `normal(shape, dtype, loc, scale, key)`: Samples normal distributions via inverse error function transformation (`erfinv`) [mlx/random.cpp:179-208]().
- Additional samplers include `multivariate_normal`, `randint`, `bernoulli`, `truncated_normal`, `gumbel`, `categorical`, and `laplace` [mlx/random.h:139-257]().

```mermaid
graph TD
    PyRandom["python/src/random.cpp: mx.random.uniform()"] --> CppUniform["mlx/random.cpp: mlx::core::random::uniform()"]
    CppUniform --> BitsPrv["mlx/random.cpp: mlx::core::random::bits()"]
    BitsPrv --> Threefry["Threefry 2x32 PRNG Kernel"]
    Threefry --> BackendDispatch["Dispatch to CPU/GPU Stream"]
    
    PyKey["python/src/random.cpp: mx.random.key()"] --> CppKey["mlx/random.cpp: mlx::core::random::key()"]
    CppKey --> KeyArr["array({k1, k2}, uint32)"]
```
Sources: [mlx/random.h:15-236](), [mlx/random.cpp:14-223](), [python/src/random.cpp:19-221]()

---

# Page: Distributed Computing

# Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/usage/distributed.rst](docs/src/usage/distributed.rst)
- [mlx/backend/cpu/distributed.cpp](mlx/backend/cpu/distributed.cpp)
- [mlx/backend/metal/distributed.cpp](mlx/backend/metal/distributed.cpp)
- [mlx/distributed/distributed.cpp](mlx/distributed/distributed.cpp)
- [mlx/distributed/distributed.h](mlx/distributed/distributed.h)
- [mlx/distributed/distributed_impl.h](mlx/distributed/distributed_impl.h)
- [mlx/distributed/jaccl/CMakeLists.txt](mlx/distributed/jaccl/CMakeLists.txt)
- [mlx/distributed/jaccl/jaccl.cpp](mlx/distributed/jaccl/jaccl.cpp)
- [mlx/distributed/jaccl/jaccl.h](mlx/distributed/jaccl/jaccl.h)
- [mlx/distributed/jaccl/lib/jaccl/group.h](mlx/distributed/jaccl/lib/jaccl/group.h)
- [mlx/distributed/jaccl/lib/jaccl/jaccl.cpp](mlx/distributed/jaccl/lib/jaccl/jaccl.cpp)
- [mlx/distributed/jaccl/lib/jaccl/jaccl.h](mlx/distributed/jaccl/lib/jaccl/jaccl.h)
- [mlx/distributed/jaccl/lib/jaccl/mesh.cpp](mlx/distributed/jaccl/lib/jaccl/mesh.cpp)
- [mlx/distributed/jaccl/lib/jaccl/mesh.h](mlx/distributed/jaccl/lib/jaccl/mesh.h)
- [mlx/distributed/jaccl/lib/jaccl/mesh_impl.h](mlx/distributed/jaccl/lib/jaccl/mesh_impl.h)
- [mlx/distributed/jaccl/lib/jaccl/rdma.cpp](mlx/distributed/jaccl/lib/jaccl/rdma.cpp)
- [mlx/distributed/jaccl/lib/jaccl/rdma.h](mlx/distributed/jaccl/lib/jaccl/rdma.h)
- [mlx/distributed/jaccl/lib/jaccl/reduction_ops.h](mlx/distributed/jaccl/lib/jaccl/reduction_ops.h)
- [mlx/distributed/jaccl/lib/jaccl/ring.cpp](mlx/distributed/jaccl/lib/jaccl/ring.cpp)
- [mlx/distributed/jaccl/lib/jaccl/ring.h](mlx/distributed/jaccl/lib/jaccl/ring.h)
- [mlx/distributed/jaccl/lib/jaccl/ring_impl.h](mlx/distributed/jaccl/lib/jaccl/ring_impl.h)
- [mlx/distributed/jaccl/lib/jaccl/threadpool.h](mlx/distributed/jaccl/lib/jaccl/threadpool.h)
- [mlx/distributed/mpi/mpi.cpp](mlx/distributed/mpi/mpi.cpp)
- [mlx/distributed/nccl/CMakeLists.txt](mlx/distributed/nccl/CMakeLists.txt)
- [mlx/distributed/ops.cpp](mlx/distributed/ops.cpp)
- [mlx/distributed/ops.h](mlx/distributed/ops.h)
- [mlx/distributed/primitives.cpp](mlx/distributed/primitives.cpp)
- [mlx/distributed/primitives.h](mlx/distributed/primitives.h)
- [mlx/distributed/ring/ring.cpp](mlx/distributed/ring/ring.cpp)
- [python/mlx/_distributed_utils/common.py](python/mlx/_distributed_utils/common.py)
- [python/mlx/_distributed_utils/config.py](python/mlx/_distributed_utils/config.py)
- [python/mlx/_distributed_utils/launch.py](python/mlx/_distributed_utils/launch.py)
- [python/src/distributed.cpp](python/src/distributed.cpp)
- [python/tests/mpi_test_distributed.py](python/tests/mpi_test_distributed.py)
- [python/tests/ring_test_distributed.py](python/tests/ring_test_distributed.py)

</details>



This page documents MLX's distributed computing capabilities, focusing on the available backends (MPI, NCCL, Ring, JACCL), collective operations, RDMA/mesh transports, and utilities for launching multi-process applications.

## Overview and Core Distributed Architecture

MLX provides a set of distributed communication operations that allow the computational cost of training or inference to be shared across multiple physical machines or devices. These operations are exposed through the `mlx.core.distributed` module [python/src/distributed.cpp:20-24]().

A core concept is the `Group` class [python/src/distributed.cpp:26-32](), which represents a collection of independent MLX processes that can communicate. Each process within a group has a unique `rank()` and the group has a `size()` [python/src/distributed.cpp:33-35]().

A key design principle is that distributed operations are no-ops when the distributed group has a size of one [docs/src/usage/distributed.rst:46-49](). This simplifies code, as explicit checks for distributed environments are not required.

### Initialization and Backend Selection

Distributed communication is initialized using `mx.distributed.init()` [python/src/distributed.cpp:80-122](). This function establishes the communication backend and creates the global communication group.

```python
import mlx.core as mx

# Initialize the distributed environment
world = mx.distributed.init(backend="ring")
print(f"Rank: {world.rank()}, Size: {world.size()}")
```

The `mlx::core::distributed::init` function [mlx/distributed/distributed.cpp:100-113]() is responsible for initializing the distributed environment. It takes a `backend` string argument which can be `"any"`, `"ring"`, `"mpi"`, `"nccl"`, or `"jaccl"`. If `backend` is `"any"`, it attempts to initialize backends in a specific order: JACCL, NCCL, MPI, then Ring [mlx/distributed/distributed.cpp:109-113]().

### Diagram: Backend Initialization Flow to Code Entities

```mermaid
graph TD
    A["mx.distributed.init()"] --> B{"backend == 'any'?"}
    B -- Yes --> C["mlx::core::distributed::jaccl::init()"]
    C -- "Success" --> J["JACCLGroup"]
    C -- "Fail" --> D["mlx::core::distributed::nccl::init()"]
    D -- "Success" --> N["NCCLGroup"]
    D -- "Fail" --> E["mlx::core::distributed::mpi::MPIWrapper::init_safe()"]
    E -- "Success" --> M["MPIGroup"]
    E -- "Fail" --> F["mlx::core::distributed::ring::init()"]
    F -- "Success" --> R["RingGroup"]
    F -- "Fail" --> G{"strict == true?"}
    G -- Yes --> H["throw RuntimeError"]
    G -- No --> I["Singleton Group"]
    B -- No --> K["Initialize Specified Backend"]
```
Sources: [python/src/distributed.cpp:80-122](), [mlx/distributed/distributed.cpp:100-113]()

## Distributed Backends

### MPI Backend

The MPI (Message Passing Interface) backend leverages the widely adopted MPI standard for distributed communication. MLX specifically requires Open MPI [mlx/distributed/mpi/mpi.cpp:117-118]().

The `MPIWrapper` struct [mlx/distributed/mpi/mpi.cpp:100]() dynamically loads MPI symbols using `dlsym` [mlx/distributed/mpi/mpi.cpp:104](). It checks for Open MPI specifically and warns if another MPI implementation is detected [mlx/distributed/mpi/mpi.cpp:110-121](). Custom MPI datatypes and reduction operations like `simple_sum`, `simple_max`, and `simple_min` are registered for `float16_t` and `bfloat16_t` types [mlx/distributed/mpi/mpi.cpp:41-193]().

The `MPIPrimitive` class serves as the base for MPI primitives, where `eval_cpu` directly invokes MPI communication functions [mlx/distributed/primitives.h:100](), [mlx/backend/cpu/distributed.cpp:16-18]().

Sources: [mlx/distributed/mpi/mpi.cpp:41-193](), [mlx/distributed/mpi/mpi.cpp:100-121](), [mlx/distributed/primitives.h:100](), [mlx/backend/cpu/distributed.cpp:16-18]()

### NCCL Backend

The NCCL (NVIDIA Collective Communications Library) backend is designed for high-performance communication on NVIDIA GPUs and is the backend of choice in CUDA environments [docs/src/usage/distributed.rst:26-28](). NCCL primitives (`NCCLPrimitive`) implement `eval_gpu` to execute GPU-to-GPU communications across CUDA streams [mlx/backend/cuda/distributed.cu:16-18]().

Sources: [docs/src/usage/distributed.rst:26-28](), [mlx/backend/cuda/distributed.cu:16-18]()

### Ring Backend

The Ring backend is a pure TCP socket-based implementation that does not depend on any third-party libraries, making it always available [docs/src/usage/distributed.rst:131-132](). It connects nodes in a ring topology where communication occurs sequentially between neighbors [docs/src/usage/distributed.rst:133-137]().

The `SocketThread` class [mlx/distributed/ring/ring.cpp:75-88]() manages asynchronous send and receive operations over non-blocking sockets using `std::promise` and `std::future` [mlx/distributed/ring/ring.cpp:91-143]().

Sources: [docs/src/usage/distributed.rst:131-137](), [mlx/distributed/ring/ring.cpp:75-143]()

### JACCL Backend and RDMA/Mesh Transports

JACCL (Just Another Collective Communications Library) provides low-latency communication with RDMA over Thunderbolt [docs/src/usage/distributed.rst:23-25](). It is crucial for tensor parallelism workloads.

The `IBVWrapper` class [mlx/distributed/jaccl/lib/jaccl/rdma.cpp:38-69]() loads Infiniverbs (`ibv_*`) symbols dynamically via `dlopen("librdma.dylib", ...)` [mlx/distributed/jaccl/lib/jaccl/rdma.cpp:39]() to configure protection domains, queue pairs, and completion queues.

```mermaid
graph TD
    A["JACCLGroup::all_sum()"] --> B["cpu::get_command_encoder(stream)"]
    B --> C["encoder.dispatch(...)"]
    C --> D["::jaccl::Group::all_sum()"]
    D --> E["IBVWrapper::post_send() / post_recv()"]
    E --> F["Hardware RDMA over Thunderbolt"]
```
Sources: [docs/src/usage/distributed.rst:23-25](), [mlx/distributed/jaccl/jaccl.cpp:64-92](), [mlx/distributed/jaccl/lib/jaccl/rdma.cpp:38-69]()

## Collective Operations and Primitives

MLX exposes collective communication primitives via `mlx.core.distributed` [python/src/distributed.cpp:161-412]():

*   `all_sum(x, group=None, stream=None)`: Sums `x` across all processes [mlx/distributed/ops.cpp:42-47]().
*   `all_max(x, group=None, stream=None)`: Computes the maximum across processes [mlx/distributed/ops.cpp:49-54]().
*   `all_min(x, group=None, stream=None)`: Computes the minimum across processes [mlx/distributed/ops.cpp:56-61]().
*   `all_gather(x, group=None, stream=None)`: Gathers arrays, concatenating along dimension 0 [mlx/distributed/ops.cpp:63-85]().
*   `send(x, dst, group=None, stream=None)`: Sends `x` to rank `dst` [mlx/distributed/ops.cpp:87-108]().
*   `recv_like(x, src, group=None, stream=None)`: Receives an array matching `x` from rank `src` [mlx/distributed/ops.cpp:136-142]().
*   `sum_scatter(x, group=None, stream=None)`: Performs a sum reduction followed by a scatter across the group [mlx/distributed/ops.cpp:144-169]().

These operations construct nodes in the lazy evaluation graph using underlying communication primitives (`AllReduce`, `AllGather`, `Send`, `Recv`, `ReduceScatter`) [mlx/distributed/ops.cpp:33-38]().

Sources: [python/src/distributed.cpp:161-412](), [mlx/distributed/ops.cpp:33-169]()

## Multi-Process Launch and Configuration Utilities

MLX provides `mlx.launch` to simplify running distributed scripts [docs/src/usage/distributed.rst:66-67]().

The `RemoteProcess` class [python/mlx/_distributed_utils/launch.py:47-107]() manages process execution locally or over SSH, setting environment variables such as `MLX_RANK` [python/mlx/_distributed_utils/launch.py:151](), capturing streams, and supporting cleanup via PID files [python/mlx/_distributed_utils/launch.py:162-174]().

Additionally, `mlx.distributed_config` assists in discovering Thunderbolt interfaces, generating static IP configurations, and producing `hostfile.json` files for `mlx.launch` [docs/src/usage/distributed.rst:170-177](), [python/mlx/_distributed_utils/config.py:123-186]().

Sources: [docs/src/usage/distributed.rst:66-67](), [python/mlx/_distributed_utils/launch.py:47-174](), [docs/src/usage/distributed.rst:170-177](), [python/mlx/_distributed_utils/config.py:123-186]()

---

# Page: Optimizers and Training Utilities

# Optimizers and Training Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.gitignore](docs/.gitignore)
- [docs/src/python/optimizers.rst](docs/src/python/optimizers.rst)
- [docs/src/python/optimizers/common_optimizers.rst](docs/src/python/optimizers/common_optimizers.rst)
- [docs/src/python/optimizers/optimizer.rst](docs/src/python/optimizers/optimizer.rst)
- [docs/src/python/optimizers/schedulers.rst](docs/src/python/optimizers/schedulers.rst)
- [python/mlx/optimizers/__init__.py](python/mlx/optimizers/__init__.py)
- [python/mlx/optimizers/optimizers.py](python/mlx/optimizers/optimizers.py)
- [python/mlx/optimizers/schedulers.py](python/mlx/optimizers/schedulers.py)
- [python/mlx/utils.py](python/mlx/utils.py)
- [python/src/random.h](python/src/random.h)
- [python/src/trees.cpp](python/src/trees.cpp)
- [python/src/trees.h](python/src/trees.h)
- [python/tests/test_optimizers.py](python/tests/test_optimizers.py)
- [python/tests/test_tree.py](python/tests/test_tree.py)

</details>



This page details the optimizer implementations, learning rate schedulers, tree traversal utilities, and general training utilities available in MLX. These components are essential for training machine learning models by adjusting model parameters based on computed gradients. The optimizers and utilities are designed to work seamlessly with `mlx.nn` modules and pure `mlx.core` functions [docs/src/python/optimizers.rst:8-12]().

---

## Optimizers

MLX provides a suite of common optimization algorithms, all inheriting from the base `Optimizer` class [python/mlx/optimizers/optimizers.py:10-13](). These optimizers manage their own internal state (e.g., momentum buffers, variance estimates) and update model parameters based on gradients.

### Optimizer Base Class

The `Optimizer` class serves as the foundation for all optimizers in MLX [python/mlx/optimizers/optimizers.py:10-13](). It defines the core interface for parameter updates and state management.

**Key Features:**
*   **State Management**: Each optimizer maintains an internal state dictionary (`_state`) [python/mlx/optimizers/optimizers.py:17](), which includes a `step` counter and stores optimizer-specific variables (e.g., momentum, variance).
*   **Initialization**: The `init(parameters)` method [python/mlx/optimizers/optimizers.py:31-74]() explicitly initializes the optimizer's state based on the provided model parameters. If not called explicitly, `apply_gradients` implicitly initializes the state [python/mlx/optimizers/optimizers.py:98-99]().
*   **Parameter Update**: The `apply_gradients(gradients, parameters)` method [python/mlx/optimizers/optimizers.py:85-110]() takes a tree of gradients and a tree of parameters, applies the optimization logic, and returns the updated parameters.
*   **Model Update**: The `update(model, gradients)` method [python/mlx/optimizers/optimizers.py:20-30]() is a convenience wrapper that calls `apply_gradients` and updates the `mlx.nn.Module`'s parameters.
*   **Learning Rate Scheduling**: Optimizers integrate with learning rate schedulers through the `_maybe_schedule` method [python/mlx/optimizers/optimizers.py:143-156](), allowing dynamic adjustment of parameters like the learning rate.

**Optimizer State and Data Flow (Code-Entity Mapping):**

```mermaid
graph TD
    A[ModelParameters] --> B["Optimizer.init(parameters: dict)"]
    B --> C["Optimizer._state"]
    D[Gradients] --> E["Optimizer.apply_gradients(gradients: dict, parameters: dict)"]
    C -- "Read/Write" --> E
    E --> F[UpdatedParameters]
    F --> G["Module.update(updated_parameters)"]
    C -- "Read/Write" --> H["Schedulers (exponential_decay, cosine_decay)"]
    H -- "Update scheduled variables" --> C
```
Sources:
- [python/mlx/optimizers/optimizers.py:10-156]()
- [python/mlx/optimizers/optimizers.py:17]()
- [python/mlx/optimizers/optimizers.py:31-74]()
- [python/mlx/optimizers/optimizers.py:98-99]()
- [python/mlx/optimizers/optimizers.py:85-110]()
- [python/mlx/optimizers/optimizers.py:20-30]()
- [python/mlx/optimizers/optimizers.py:143-156]()

### Common Optimizers

MLX implements several widely used optimization algorithms [docs/src/python/optimizers/common_optimizers.rst:12-22](). Each optimizer inherits from `Optimizer` and provides its specific `init_single` and `apply_single` methods to handle initialization and update logic for individual parameters [python/mlx/optimizers/optimizers.py:75-83](), [python/mlx/optimizers/optimizers.py:111-119]().

| Optimizer Class | Description | State Variables |
| :-------------- | :---------- | :-------------- |
| `SGD` [docs/src/python/optimizers/common_optimizers.rst:12]() | Stochastic Gradient Descent with optional momentum. | `v` (momentum buffer) |
| `RMSprop` [docs/src/python/optimizers/common_optimizers.rst:13]() | RMSprop optimizer. | `v` (squared gradient average) |
| `Adagrad` [docs/src/python/optimizers/common_optimizers.rst:14]() | Adagrad optimizer. | `v` (sum of squared gradients) |
| `Adafactor` [docs/src/python/optimizers/common_optimizers.rst:15]() | Adafactor optimizer. | Factorized second moments |
| `AdaDelta` [docs/src/python/optimizers/common_optimizers.rst:16]() | AdaDelta optimizer. | `v` (squared gradient average), `u` (squared parameter update average) |
| `Adam` [docs/src/python/optimizers/common_optimizers.rst:17]() | Adam optimizer. | `m` (first moment estimate), `v` (second moment estimate) |
| `AdamW` [docs/src/python/optimizers/common_optimizers.rst:18]() | AdamW optimizer (Adam with decoupled weight decay). | `m`, `v` |
| `Adamax` [docs/src/python/optimizers/common_optimizers.rst:19]() | Adamax optimizer. | `m`, `v` |
| `Lion` [docs/src/python/optimizers/common_optimizers.rst:20]() | Lion optimizer. | `m` (momentum) |
| `Muon` [docs/src/python/optimizers/common_optimizers.rst:22]() | Muon optimizer. | `m` (momentum) |

Sources:
- [docs/src/python/optimizers/common_optimizers.rst:12-22]()
- [python/mlx/optimizers/optimizers.py:75-83]()
- [python/mlx/optimizers/optimizers.py:111-119]()

### MultiOptimizer

The `MultiOptimizer` class allows applying different optimizers to different subsets of model parameters [python/mlx/optimizers/optimizers.py:157-170](). This is useful for scenarios like fine-tuning where different layers require different learning rates or optimization strategies.

**Usage:**
It takes a list of optimizers and a corresponding list of filters (predicates). Each filter is a callable taking the parameter's path and the parameter itself, returning `True` if the parameter should be handled by the associated optimizer. The last optimizer in the list acts as a fallback for any parameters not matched by previous filters [python/mlx/optimizers/optimizers.py:157-170]().

Sources:
- [python/mlx/optimizers/optimizers.py:157-170]()

---

## Learning Rate Schedulers

MLX provides utility functions to create learning rate schedulers [docs/src/python/optimizers/schedulers.rst:8-15](). These schedulers are callables that take the current training step and return the appropriate learning rate (or other scheduled parameter) [python/mlx/optimizers/schedulers.py]().

```mermaid
graph TD
    A["Scheduler Function (e.g. cosine_decay)"] --> B["Optimizer Constructor"]
    B --> C["Optimizer Instance"]
    C -- "optimizer.step" --> A
    A -- "Scheduled Value" --> C
```
Sources:
- [python/mlx/optimizers/schedulers.py]()

**Available Schedulers:**

*   `exponential_decay(init, decay_rate)` [python/mlx/optimizers/schedulers.py:9-31](): Decays the learning rate exponentially: `init * decay_rate**step`.
*   `step_decay(init, decay_rate, step_size)` [python/mlx/optimizers/schedulers.py:34-59](): Decays the learning rate by a factor `decay_rate` every `step_size` steps: `init * (decay_rate ** (step // step_size))`.
*   `cosine_decay(init, decay_steps, end=0.0)` [python/mlx/optimizers/schedulers.py:61-92](): Decays the learning rate following a cosine curve from `init` to `end` over `decay_steps`.
*   `linear_schedule(init, end, steps)` [python/mlx/optimizers/schedulers.py:135-162](): Linearly interpolates the learning rate from `init` to `end` over `steps`.
*   `join_schedules(schedules, boundaries)` [python/mlx/optimizers/schedulers.py:95-132](): Combines multiple schedules, transitioning between them at specified `boundaries`.

Sources:
- [python/mlx/optimizers/schedulers.py:9-31]()
- [python/mlx/optimizers/schedulers.py:34-59]()
- [python/mlx/optimizers/schedulers.py:61-92]()
- [python/mlx/optimizers/schedulers.py:135-162]()
- [python/mlx/optimizers/schedulers.py:95-132]()

---

## Training Utilities

### Gradient Clipping

MLX provides gradient clipping utilities to prevent exploding gradients during training [docs/src/python/optimizers.rst:78](). For instance, `clip_grad_norm` clips the gradients of an iterable of parameters by their L2 norm.

Sources:
- [docs/src/python/optimizers.rst:78]()

### Tree Utilities

Optimizers and training processes heavily rely on MLX's tree manipulation utilities, defined in `mlx.utils` [python/mlx/utils.py:8-260]() and backed by C++ extensions in `python/src/trees.cpp` [python/src/trees.cpp:1-85](). These functions allow for applying operations, flattening, and unflattening nested Python structures (dictionaries, lists, tuples) representing model parameters or gradients.

**Key Functions:**

*   `tree_map(fn, tree, *rest, is_leaf=None)` [python/mlx/utils.py:8-60](): Applies a function `fn` to the leaves of one or more Python trees.
*   `tree_map_with_path(fn, tree, *rest, is_leaf=None, path=None)` [python/mlx/utils.py:62-117](): Similar to `tree_map`, but `fn` also receives the path to the leaf.
*   `tree_flatten(tree, prefix="", is_leaf=None, destination=None)` [python/mlx/utils.py:119-193](): Flattens a Python tree into a list of `(key, value)` tuples or a dictionary using dot notation for nested structures.
*   `tree_unflatten(tree)` [python/mlx/utils.py]() (and `python/src/trees.cpp:50-54]()): Reconstructs a Python tree from its flattened representation.
*   `tree_merge(tree1, tree2, fn=None)` [python/tests/test_tree.py:26-35](): Merges two Python trees.

**Conceptual Diagram of Tree Utilities (Code-Entity Mapping):**

```mermaid
graph TD
    subgraph "Python Tree Structure"
        A[NestedDictOrList] --> B[InternalNode]
        B --> C["LeafNode (mx.array)"]
    end

    subgraph "mlx.utils Namespace"
        TM["tree_map()"]
        TMP["tree_map_with_path()"]
        TF["tree_flatten()"]
        TU["tree_unflatten()"]
        TMG["tree_merge()"]
    end

    A -- "Transform leaves" --> TM
    A -- "Transform with path" --> TMP
    A -- "Flatten to key-value pairs" --> TF
    TF -- "Reconstruct tree" --> TU
    A -- "Merge trees" --> TMG

    TM --> A_prime[NewTree]
    TMP --> A_prime
    TF --> F[FlatListOrDict]
    TU --> A_prime
    TMG --> A_prime
```
Sources:
- [python/mlx/utils.py:8-260]()
- [python/src/trees.cpp:1-85]()
- [python/tests/test_tree.py:26-35]()

---

## Saving and Loading Optimizer State

To save and load the state of an optimizer, serialize its `state` dictionary [docs/src/python/optimizers.rst:34-67](). This allows for resuming training seamlessly from a checkpoint file.

Note that not all optimizer configuration parameters are saved in the state dictionary. Parameters that can be scheduled (like `learning_rate`) are included, while static hyperparameters (such as `betas` or `eps` for Adam) are not and must be re-provided when recreating the optimizer instance [docs/src/python/optimizers.rst:64-67]().

Sources:
- [docs/src/python/optimizers.rst:34-67]()

---

# Page: Memory Management and Streams API

# Memory Management and Streams API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/memory_management.rst](docs/src/python/memory_management.rst)
- [mlx/backend/cuda/cuda.h](mlx/backend/cuda/cuda.h)
- [mlx/backend/cuda/wddm.cpp](mlx/backend/cuda/wddm.cpp)
- [mlx/backend/cuda/wddm.h](mlx/backend/cuda/wddm.h)
- [mlx/backend/no_gpu/allocator.cpp](mlx/backend/no_gpu/allocator.cpp)
- [mlx/memory.cpp](mlx/memory.cpp)
- [mlx/memory.h](mlx/memory.h)
- [mlx/utils.cpp](mlx/utils.cpp)
- [mlx/utils.h](mlx/utils.h)
- [python/src/device.cpp](python/src/device.cpp)
- [python/src/memory.cpp](python/src/memory.cpp)
- [python/src/stream.cpp](python/src/stream.cpp)
- [python/tests/test_device.py](python/tests/test_device.py)
- [python/tests/test_memory.py](python/tests/test_memory.py)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/allocator_tests.cpp](tests/allocator_tests.cpp)
- [tests/cuda_tests.cpp](tests/cuda_tests.cpp)

</details>



## Purpose and Scope
This document details the core memory management architecture, buffer allocation strategies, memory limiting APIs, device/stream abstractions, and utility helpers within MLX. It bridges the high-level Python interfaces (`mlx.core`) with the underlying C++ runtime components (`mlx/memory.h`, `mlx/allocator.h`, `mlx/stream.h`, `mlx/device.h`), providing comprehensive specifications for memory tracking, caching behavior, thread-safe and thread-unsafe streams, and context management.

Sources: [mlx/memory.h:1-93](), [mlx/utils.h:1-59]()

---

## 1. Allocator Interface and Buffer Caching

MLX decouples raw memory acquisition from the high-level evaluation engine via the abstract `Allocator` interface, implemented natively for CPU (`CommonAllocator`) and hardware-specific backends.

```mermaid
graph TD
    subgraph "Python Layer"
        A["mx.eval() / Array Allocation"]
    end
    subgraph "C++ Core Runtime"
        B["mlx::core::allocator::malloc()"]
        C["CommonAllocator::CommonAllocator"]
        D["BufferCache<void> buffer_cache_"]
    end
    subgraph "OS / System"
        E["std::malloc() / OS Memory"]
    end
    A --> B
    B --> C
    C --> D
    D -- "Cache Miss" --> E
    D -- "Cache Hit" --> B
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Buffer allocation lifecycle through `CommonAllocator` and `BufferCache`.*

### Allocator Architecture
The allocator infrastructure provides chunk-level reuse to minimize operating system allocation overheads. 
- **`Allocator` Interface**: The base virtual class defining core routines: `malloc(size_t size)`, `free(Buffer buffer)`, and `size(Buffer buffer)` [mlx/backend/no_gpu/allocator.cpp:37-43]().
- **`CommonAllocator`**: Implements a general CPU allocator with built-in buffer caching backed by `BufferCache<void>` [mlx/backend/no_gpu/allocator.cpp:37-79](). It tracks active memory consumption (`active_memory_`) and peak memory usage (`peak_memory_`) under thread locks (`std::unique_lock<std::mutex>`).
- **Cache Management**: When a buffer is freed, if the current cache size plus the buffer size remains under `cache_limit_`, the block is recycled into `buffer_cache_` rather than returned immediately to the OS via `std::free` [mlx/backend/no_gpu/allocator.cpp:112-123]().

Sources: [mlx/backend/no_gpu/allocator.cpp:35-185](), [tests/allocator_tests.cpp:21-69]()

---

## 2. Memory Limits, Caching, and Statistics APIs

MLX exposes global control over memory consumption, ceiling limits, and active footprint statistics via both C++ and Python bindings.

| Function (Python / C++) | Description | Default Value / Behavior |
| :--- | :--- | :--- |
| `mx.set_memory_limit(limit)` | Sets a guideline maximum for graph evaluation memory [mlx/memory.h:46-60]() | 1.5x Metal device working set size (GPU) or 80% system memory (CPU) |
| `mx.set_cache_limit(limit)` | Sets the upper limit for retained free cache memory [mlx/memory.h:65-74]() | Defaults to the active memory limit |
| `mx.clear_cache()` | Flushes all unreferenced cached memory buffers back to the system [mlx/memory.h:76-77]() | Synchronizes active CPU/GPU streams and empties `BufferCache` |
| `mx.get_active_memory()` | Returns size of currently active tensor backing buffers in bytes [mlx/memory.h:13-18]() | Excludes cached and auxiliary allocations |
| `mx.get_peak_memory()` | Returns historical maximum active memory usage [mlx/memory.h:28-33]() | Resettable via `mx.reset_peak_memory()` [mlx/memory.h:35-37]() |
| `mx.set_wired_limit(limit)` | Restricts wired/resident memory size (macOS 15+) [mlx/memory.h:79-91]() | `0` (Disabled by default) |

### Array Buffer Size Inspection
The function `mx.get_array_buffer_size(*args)` traverses arrays or arbitrary Python trees (`tree_flatten`), aggregating unique backing buffers and returning their total allocator-allocated size in bytes [python/src/memory.cpp:23-45](). Arrays must be evaluated before querying their buffer size [mlx/memory.h:20-25]().

Sources: [mlx/memory.h:1-93](), [python/src/memory.cpp:1-157](), [python/tests/test_memory.py:1-101]()

---

## 3. Device and Stream Abstraction Layer

Operations in MLX execute on specific hardware devices via execution `Stream` entities, managing concurrency and ordering guarantees.

```mermaid
graph TD
    subgraph "Python API Space"
        A["mx.default_device()"]
        B["mx.default_stream(device)"]
        C["mx.new_stream(device)"]
        D["mx.new_thread_unsafe_stream(device)"]
    end
    subgraph "C++ Core Space"
        E["mlx::core::Device"]
        F["mlx::core::Stream"]
        G["mlx::core::ThreadLocalStream"]
        H["mlx::core::StreamContext"]
    end
    A --> E
    B --> F
    C --> F
    D --> F
    F --> H
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Mapping of Python device and stream constructors to C++ underlying structures.*

### Device Management (`mx.Device`)
- **`Device` Class**: Encapsulates a hardware backend type (`Device::cpu` or `Device::gpu`) and an integer index [python/src/device.cpp:19-52]().
- **Queries**: `mx.is_available(device)` verifies backend support [python/src/device.cpp:67-71](), `mx.device_count(device_type)` returns available hardware instances [python/src/device.cpp:73-84](), and `mx.device_info(d)` returns a dictionary containing properties such as `device_name`, `architecture`, and `total_memory` [python/src/device.cpp:86-105]().

### Stream Management (`mx.Stream`, `mx.ThreadLocalStream`)
- **`Stream`**: Represents an ordered execution queue on a specific `Device` [python/src/stream.cpp:61-79]().
- **Thread-Affinity & Creation**:
  - `mx.new_stream(device)` creates a stream bound strictly to the creating thread [python/src/stream.cpp:124-133]().
  - `mx.new_thread_unsafe_stream(device)` creates a stream usable across arbitrary threads, requiring explicit user synchronization to prevent race conditions [python/src/stream.cpp:134-147]().
  - `mx.new_thread_local_stream(device)` allocates a stream unique per calling thread [python/src/stream.cpp:148-154]().
- **Synchronization**: `mx.synchronize(stream)` blocks execution until all queued operations on the target stream (or all streams if omitted) complete [python/src/stream.cpp:208-218]().

Sources: [python/src/device.cpp:1-106](), [python/src/stream.cpp:1-227](), [python/tests/test_device.py:1-189]()

---

## 4. Utility Helpers and Context Managers

To streamline ergonomic resource targeting, MLX provides polymorphism over stream/device specifications and thread-safe context scopes.

### `StreamOrDevice` and `to_stream`
C++ functions accept `StreamOrDevice`, a `std::variant` supporting `std::monostate`, `Stream`, `ThreadLocalStream`, `Device`, and `Device::DeviceType` [mlx/utils.h:21-26](). The helper `to_stream(StreamOrDevice s)` normalizes these variants into a concrete `Stream` instance [mlx/utils.h:27-28](), consulting thread-local defaults or default device states when `std::monostate` is encountered [mlx/utils.cpp:16-42]().

### Context Managers (`StreamContext`, `PyStreamContext`)
- **`StreamContext` (C++)**: An RAII struct that sets the default device and stream for the current thread upon construction and restores the previous context upon destruction [mlx/utils.h:30-59](). It enforces thread safety by validating that destruction occurs on the same thread (`std::this_thread::get_id()`) [mlx/utils.h:46-51]().
- **`mx.stream(...)` (Python)**: Exposes `PyStreamContext` as a reentrant context manager via `__enter__` and `__exit__` bindings, cleanly handling stacked defaults and exception safety [python/src/stream.cpp:21-59, 164-206]().

Sources: [mlx/utils.h:1-59](), [mlx/utils.cpp:16-42](), [python/src/stream.cpp:21-59]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/metal.rst](docs/src/python/metal.rst)
- [docs/src/python/ops.rst](docs/src/python/ops.rst)
- [mlx/allocator.h](mlx/allocator.h)
- [mlx/array.cpp](mlx/array.cpp)
- [mlx/array.h](mlx/array.h)
- [mlx/backend/metal/allocator.cpp](mlx/backend/metal/allocator.cpp)
- [mlx/backend/metal/allocator.h](mlx/backend/metal/allocator.h)
- [mlx/backend/metal/device.cpp](mlx/backend/metal/device.cpp)
- [mlx/backend/metal/device.h](mlx/backend/metal/device.h)
- [mlx/backend/metal/kernels/fp_quantized.h](mlx/backend/metal/kernels/fp_quantized.h)
- [mlx/backend/metal/kernels/fp_quantized.metal](mlx/backend/metal/kernels/fp_quantized.metal)
- [mlx/backend/metal/kernels/fp_quantized_nax.h](mlx/backend/metal/kernels/fp_quantized_nax.h)
- [mlx/backend/metal/kernels/quantized.h](mlx/backend/metal/kernels/quantized.h)
- [mlx/backend/metal/kernels/quantized.metal](mlx/backend/metal/kernels/quantized.metal)
- [mlx/backend/metal/kernels/quantized_nax.h](mlx/backend/metal/kernels/quantized_nax.h)
- [mlx/backend/metal/metal.cpp](mlx/backend/metal/metal.cpp)
- [mlx/backend/metal/metal.h](mlx/backend/metal/metal.h)
- [mlx/backend/metal/primitives.cpp](mlx/backend/metal/primitives.cpp)
- [mlx/backend/metal/quantized.cpp](mlx/backend/metal/quantized.cpp)
- [mlx/backend/metal/resident.cpp](mlx/backend/metal/resident.cpp)
- [mlx/backend/metal/resident.h](mlx/backend/metal/resident.h)
- [mlx/ops.cpp](mlx/ops.cpp)
- [mlx/ops.h](mlx/ops.h)
- [mlx/primitives.cpp](mlx/primitives.cpp)
- [mlx/primitives.h](mlx/primitives.h)
- [mlx/transforms.cpp](mlx/transforms.cpp)
- [mlx/types/bf16.h](mlx/types/bf16.h)
- [mlx/types/fp16.h](mlx/types/fp16.h)
- [python/src/metal.cpp](python/src/metal.cpp)
- [python/src/ops.cpp](python/src/ops.cpp)
- [python/tests/test_autograd.py](python/tests/test_autograd.py)
- [python/tests/test_ops.py](python/tests/test_ops.py)
- [python/tests/test_quantized.py](python/tests/test_quantized.py)
- [tests/array_tests.cpp](tests/array_tests.cpp)
- [tests/autograd_tests.cpp](tests/autograd_tests.cpp)
- [tests/ops_tests.cpp](tests/ops_tests.cpp)
- [tests/residency_tests.cpp](tests/residency_tests.cpp)

</details>



This page defines key terms, jargon, abbreviations, and domain concepts specific to the MLX codebase. It aims to provide an onboarding engineer with a comprehensive understanding of the terminology used throughout the project, along with relevant code pointers for deeper exploration.

## Array

The fundamental data structure in MLX, representing a multi-dimensional array. It is a core component of the computation graph and supports various data types. An `array` in MLX is a C++ object that holds metadata (shape, strides, dtype) and a pointer to the actual data buffer. It also tracks its computational history through a `Primitive` and its inputs, enabling lazy evaluation.

**Key Characteristics:**
*   **Lazy Evaluation:** Operations on `array`s are not immediately executed but rather build a computation graph. Evaluation happens only when explicitly requested (e.g., via `mx.eval()`) or when data is accessed.
*   **Data Types (`Dtype`):** MLX supports various data types, including floating-point (e.g., `float32`, `float16`, `bfloat16`), integer (e.g., `int32`, `uint32`), and boolean [mlx/ops.h:50-50]().
*   **Shape and Strides:** An `array`'s `Shape` defines its dimensions, and `Strides` define how to traverse its elements in memory [python/tests/test_ops.py:53-58]().
*   **Status:** An `array` can be `unscheduled`, `evaluated`, or `available`. `unscheduled` means it's part of the computation graph but not yet computed [mlx/transforms.cpp:124-124]().
*   **Primitive Association:** Each `array` that is the result of a computation is associated with a `Primitive` object, which describes the operation that produced it [mlx/transforms.cpp:86-89]().

**Code Pointers:**
*   Definition and operations: [mlx/ops.h:23-36]()
*   Python Bindings for shape casting: [python/src/ops.cpp:53-58]()

Sources: [mlx/ops.h](), [python/src/ops.cpp](), [mlx/transforms.cpp](), [python/tests/test_ops.py]()

## Primitive

An abstract base class representing a fundamental operation in MLX. Every operation (e.g., addition, matrix multiplication, reshape) is implemented as a concrete subclass of `Primitive`. Primitives are the nodes in the computation graph.

**Key Responsibilities:**
*   **`eval_cpu` / `eval_gpu`:** Implement the actual computation on the CPU or GPU [mlx/primitives.h:70-75]().
*   **`jvp` (Jacobian-Vector Product):** Defines how to compute the forward-mode automatic differentiation for the primitive [mlx/primitives.h:80-83]().
*   **`vjp` (Vector-Jacobian Product):** Defines how to compute the reverse-mode automatic differentiation (gradients) for the primitive [mlx/primitives.h:88-92]().
*   **`vmap`:** Defines how to vectorize the primitive [mlx/primitives.h:100-102]().
*   **`name`:** Returns a string name for the primitive [mlx/primitives.h:105-105]().
*   **`is_equivalent`:** Checks if two primitives are functionally equivalent (used for caching and graph optimization) [mlx/primitives.h:108-110]().
*   **`output_shapes`:** Infers the output shapes given the input shapes [mlx/primitives.h:114-115]().

**Code Pointers:**
*   Definition: [mlx/primitives.h:49-125]()
*   Example Implementations: `Abs` [mlx/primitives.h:162-174](), `Add` [mlx/primitives.h:176-188](), `AddMM` [mlx/primitives.h:190-205]()
*   Base `jvp`, `vjp`, `vmap` implementations (throwing `std::invalid_argument` if not overridden): [mlx/primitives.cpp:178-209]()

### Primitive Hierarchy Example
```mermaid
graph TD
    "Primitive" --> "UnaryPrimitive"
    "Primitive" --> "AddMM"
    "UnaryPrimitive" --> "Abs"
    "UnaryPrimitive" --> "Add"
```
Sources: [mlx/primitives.h](), [mlx/primitives.cpp]()

## Computation Graph

The implicit graph formed by `array`s and `Primitive`s. When operations are applied to `array`s, they don't immediately compute results but instead add nodes (primitives) and edges (arrays) to this graph. This enables lazy evaluation, automatic differentiation, and graph optimizations like compilation.

**Key Concepts:**
*   **Nodes:** `Primitive` instances representing operations.
*   **Edges:** `array` instances representing data flow between operations.
*   **Lazy Evaluation:** The graph is built first, and computation is deferred until `mx.eval()` is called or an array's data is accessed.
*   **Tracing:** The process of building the computation graph. This happens automatically when MLX operations are used.
*   **Tape:** During evaluation, a "tape" (a `std::deque<array>`) is constructed, which is an ordered list of arrays to be computed [mlx/transforms.cpp:80-81]().

**Code Pointers:**
*   Graph building logic (DFS traversal): [mlx/transforms.cpp:111-178]()
*   Tape construction: [mlx/transforms.cpp:180-210]()

### Computation Graph Example
```mermaid
graph TD
    "InputX" --> "Add"
    "InputY" --> "Add"
    "Add" --> "OutputZ"
    "OutputZ" --> "Multiply"
    "InputW" --> "Multiply"
    "Multiply" --> "FinalResult"
```
Sources: [mlx/transforms.cpp]()

## Lazy Evaluation

A core design principle in MLX where computations are not performed immediately when an operation is called. Instead, a computation graph is built, and execution is deferred until the results are explicitly needed (e.g., by calling `mx.eval()` or accessing an array's data). This allows for optimizations like graph fusion and efficient memory management.

**Mechanism:**
1.  **Graph Construction:** Each MLX operation on `array` objects creates a `Primitive` and links it to its input `array`s, forming a directed acyclic graph (DAG). The output `array`s are marked as `unscheduled` [mlx/transforms.cpp:86-89]().
2.  **Deferred Execution:** The actual computation (calling `eval_cpu` or `eval_gpu` on primitives) only occurs when `mx.eval()` is invoked or when an `array`'s data is accessed.
3.  **`eval_impl`:** The central function responsible for traversing the computation graph, scheduling primitives, and executing them on the appropriate backend [mlx/transforms.cpp:80-82]().

**Benefits:**
*   **Optimization:** Allows the MLX runtime to analyze the entire graph and apply optimizations (e.g., kernel fusion, memory reuse) before execution.
*   **Automatic Differentiation:** The computation graph is essential for efficiently computing gradients.
*   **Backend Agnostic:** The graph can be executed on different backends (CPU, Metal, CUDA) without changing the user-facing code.

**Code Pointers:**
*   `eval_impl` function: [mlx/transforms.cpp:80-210]()
*   Async eval checks: [mlx/transforms.cpp:125-128]()

Sources: [mlx/transforms.cpp]()

## Automatic Differentiation (Autograd)

MLX provides automatic differentiation capabilities, allowing users to compute gradients of functions with respect to their inputs. This is achieved through the `jvp` (Jacobian-Vector Product) for forward-mode AD and `vjp` (Vector-Jacobian Product) for reverse-mode AD.

**Key Concepts:**
*   **`jvp` (Jacobian-Vector Product):** Computes the product of the Jacobian of a function with a given tangent vector. Useful for forward-mode AD. Each `Primitive` can implement its own `jvp` method [mlx/primitives.h:80-83]().
*   **`vjp` (Vector-Jacobian Product):** Computes the product of a cotangent vector with the Jacobian of a function. This is the core of reverse-mode AD, used for backpropagation. Each `Primitive` can implement its own `vjp` method [mlx/primitives.h:88-92]().
*   **`mx.jvp` / `mx.vjp`:** Python functions that transform a function to evaluate directional derivatives and vector-Jacobian products [python/tests/test_autograd.py:21-42]().

**Code Pointers:**
*   `Primitive::jvp` virtual method: [mlx/primitives.h:80-83]()
*   `Primitive::vjp` virtual method: [mlx/primitives.h:88-92]()
*   Example `Abs::vjp` implementation: [mlx/primitives.cpp:219-226]()
*   Python autograd tests: [python/tests/test_autograd.py:20-60]()

Sources: [mlx/primitives.h](), [mlx/primitives.cpp](), [python/tests/test_autograd.py]()

## Compilation (`mx.compile`)

MLX offers a compilation feature (`mx.compile`) to optimize and fuse sequences of operations into a single, more efficient kernel. This can significantly improve performance by reducing overheads associated with launching multiple small kernels.

**Mechanism:**
1.  **Tracing:** When a function is compiled and executed, MLX traces its execution to build a computation graph [mlx/transforms.cpp:125-128]().
2.  **Graph Optimization:** The traced graph undergoes optimization passes, including simplification and fusion of operations.
3.  **Kernel Generation:** Specialized hardware kernels are generated for the fused subgraphs.
4.  **Caching:** Compiled primitives and kernels are cached based on input shapes and types for reuse.

**Code Pointers:**
*   Tracing restrictions in `eval_impl`: [mlx/transforms.cpp:125-134]()

Sources: [mlx/transforms.cpp]()

## Backend

MLX supports multiple hardware backends for computation, including CPU, Metal (for Apple Silicon), and CUDA (for NVIDIA GPUs). The backend is chosen automatically or can be specified by the user.

**Key Components:**
*   **`Device`:** An abstraction for a computational device (CPU, GPU).
*   **`Stream`:** Represents a sequence of operations on a specific device. Operations within a stream are ordered, but operations across different streams can run concurrently [mlx/transforms.cpp:144-153]().
*   **`CommandEncoder`:** A backend-specific object responsible for encoding commands (primitive executions) to the hardware.
    *   Metal: `metal::get_command_encoder` [mlx/backend/metal/quantized.cpp:58-58]()
*   **`eval_cpu` / `eval_gpu`:** Each `Primitive` implements these methods to perform its computation on the respective backend [mlx/primitives.h:70-75]().

**Code Pointers:**
*   Metal device singleton and library loading: [mlx/backend/metal/device.cpp:82-102]()
*   Quantized kernel wrapping for Metal: [mlx/backend/metal/quantized.cpp:20-36]()

### Backend Architecture
```mermaid
graph TD
    "CppAPI" --> "Primitive"
    "Primitive" --> "eval_cpu"
    "Primitive" --> "eval_gpu"
    "eval_cpu" --> "CPUBackend"
    "eval_gpu" --> "MetalBackend"
    "eval_gpu" --> "CUDABackend"
    "MetalBackend" --> "MTL_Device"
    "CUDABackend" --> "CUDA_Device"
```
Sources: [mlx/primitives.h](), [mlx/backend/metal/device.cpp](), [mlx/backend/metal/quantized.cpp](), [mlx/transforms.cpp]()

## Quantization

MLX supports various quantization schemes to reduce model size and improve inference speed, particularly on specialized hardware.

**Key Concepts:**
*   **Quantization Modes:**
    *   `Affine`: Standard affine quantization [mlx/primitives.h:155-155]().
    *   `Mxfp4`, `Mxfp8`: MLX-specific floating-point quantization formats (4-bit and 8-bit) [mlx/primitives.h:155-155]().
    *   `Nvfp4`: NVIDIA's 4-bit floating-point format [mlx/primitives.h:155-155]().
*   **`mx.quantize` / `mx.dequantize`:** Python APIs for quantizing and dequantizing arrays [python/tests/test_quantized.py:23-41]().
*   **Group Size (`group_size`):** The number of weights that share the same quantization parameters (scale and bias) [mlx/ops.cpp:110-116]().
*   **Bits (`bits`):** The number of bits used to represent each quantized weight [mlx/ops.cpp:110-116]().

**Code Pointers:**
*   Quantization modes definition: [mlx/primitives.h:155-160]()
*   `validate_quantized_input`: [mlx/ops.cpp:110-150]()
*   Quantization test suite: [python/tests/test_quantized.py:23-108]()

Sources: [mlx/primitives.h](), [mlx/ops.cpp](), [python/tests/test_quantized.py]()

## `mlx.fast`

A namespace within MLX that contains highly optimized implementations of common operations, often with custom kernels for specific backends. These operations are designed for performance-critical parts of neural networks.

**Key Features:**
*   **Specialized Kernels:** Leverages hand-optimized kernels for operations like normalization, attention, and positional encoding.

**Code Pointers:**
*   Quantized Metal operations utilizing fast primitives: [mlx/backend/metal/quantized.cpp:1-30]()

Sources: [mlx/backend/metal/quantized.cpp]()

## `StreamOrDevice`

A utility type used in MLX C++ APIs to allow functions to accept either a `Stream` object or a `Device` object. This provides flexibility for users to specify where and how an operation should be executed.

**Code Pointers:**
*   `arange` overloads accepting `StreamOrDevice`: [mlx/ops.h:23-36]()

Sources: [mlx/ops.h]()