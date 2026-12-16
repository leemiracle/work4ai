# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [WORKSPACE](WORKSPACE)
- [docs/jax.numpy.rst](docs/jax.numpy.rst)
- [docs/jax.rst](docs/jax.rst)
- [jax/__init__.py](jax/__init__.py)
- [jax/_src/config.py](jax/_src/config.py)
- [jax/_src/dtypes.py](jax/_src/dtypes.py)
- [jax/_src/numpy/lax_numpy.py](jax/_src/numpy/lax_numpy.py)
- [jax/_src/numpy/reductions.py](jax/_src/numpy/reductions.py)
- [jax/_src/numpy/ufuncs.py](jax/_src/numpy/ufuncs.py)
- [jax/_src/numpy/util.py](jax/_src/numpy/util.py)
- [jax/_src/public_test_util.py](jax/_src/public_test_util.py)
- [jax/_src/stages.py](jax/_src/stages.py)
- [jax/core.py](jax/core.py)
- [jax/dtypes.py](jax/dtypes.py)
- [jax/experimental/pjit.py](jax/experimental/pjit.py)
- [jax/interpreters/ad.py](jax/interpreters/ad.py)
- [jax/interpreters/batching.py](jax/interpreters/batching.py)
- [jax/interpreters/partial_eval.py](jax/interpreters/partial_eval.py)
- [jax/interpreters/pxla.py](jax/interpreters/pxla.py)
- [jax/interpreters/xla.py](jax/interpreters/xla.py)
- [jax/numpy/__init__.py](jax/numpy/__init__.py)
- [jax/numpy/__init__.pyi](jax/numpy/__init__.pyi)
- [jax/test_util.py](jax/test_util.py)
- [jax/tools/colab_tpu.py](jax/tools/colab_tpu.py)
- [jax/version.py](jax/version.py)
- [jaxlib/jax_python_wheel.bzl](jaxlib/jax_python_wheel.bzl)
- [setup.py](setup.py)
- [tests/api_test.py](tests/api_test.py)
- [tests/array_extensibility_test.py](tests/array_extensibility_test.py)
- [tests/core_test.py](tests/core_test.py)
- [tests/dtypes_test.py](tests/dtypes_test.py)
- [tests/lax_numpy_operators_test.py](tests/lax_numpy_operators_test.py)
- [tests/lax_numpy_reducers_test.py](tests/lax_numpy_reducers_test.py)
- [tests/lax_numpy_test.py](tests/lax_numpy_test.py)
- [tests/pmap_test.py](tests/pmap_test.py)
- [tests/version_test.py](tests/version_test.py)

</details>



## Purpose and Scope

JAX is a high-performance numerical computing library that provides composable function transformations (automatic differentiation, vectorization, parallelization), just-in-time compilation, and hardware acceleration for Python code. It implements a NumPy-compatible API while enabling advanced features like gradient computation, batching, and distributed execution across CPUs, GPUs, and TPUs.

This document introduces JAX's architecture, core concepts, and major subsystems. For detailed information on specific components:
- Core architecture and transformation system: [Core Architecture](#2)
- NumPy API implementation: [High-Level APIs](#3)
- Transformation primitives (jit, grad, vmap, pmap): [Function Transformations](#4)
- Multi-device and distributed computing: [Distributed Computing](#5)
- Custom kernel development: [Custom Kernels with Pallas](#6)
- TensorFlow interoperability: [Interoperability](#7)

## Five-Layer Architecture

JAX's codebase is organized into five distinct layers, each building on the one below:

```mermaid
graph TB
    subgraph Layer5["Layer 5: User-Facing APIs"]
        A1["jax.numpy<br/>NumPy-compatible functions"]
        A2["jax.random<br/>PRNG & distributions"]
        A3["jax.lax<br/>Low-level operations"]
        A4["jax.jit, jax.grad<br/>jax.vmap, jax.pmap"]
    end
    
    subgraph Layer4["Layer 4: Core JAX Systems"]
        B1["jax.Array<br/>Primary array type"]
        B2["Sharding System<br/>Mesh, PartitionSpec"]
        B3["Jaxpr IR<br/>Functional representation"]
        B4["Tracer System<br/>Operation interception"]
    end
    
    subgraph Layer3["Layer 3: Compilation"]
        C1["MLIR Lowering<br/>jax._src.interpreters.mlir"]
        C2["StableHLO<br/>Serialization format"]
        C3["XLA Compiler<br/>third_party/xla"]
        C4["Backend Selection<br/>CPU/GPU/TPU routing"]
    end
    
    subgraph Layer2["Layer 2: Hardware Backends"]
        D1["CPU Backend<br/>LLVM codegen"]
        D2["GPU Backend<br/>CUDA/ROCm"]
        D3["TPU Backend<br/>Google TPU"]
        D4["Pallas<br/>Custom kernels"]
    end
    
    subgraph Layer1["Layer 1: Foundation"]
        E1["jax.config<br/>Runtime configuration"]
        E2["jaxlib<br/>Compiled components"]
        E3["Bazel Build<br/>Build system"]
        E4["XLA Integration<br/>Version management"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    A4 --> B4
    
    B1 --> B3
    B2 --> B3
    B4 --> B3
    
    B3 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    
    C4 --> D1
    C4 --> D2
    C4 --> D3
    C4 --> D4
    
    E1 -.->|configures| A4
    E2 -.->|provides| D1
    E2 -.->|provides| D2
    E3 --> E4
    E4 --> C3
```

**Sources:** [jax/_src/numpy/lax_numpy.py:1-74](), [jax/__init__.py:1-107](), [setup.py:1-144]()

## Core Concepts

### Arrays and Data Representation

JAX's primary data structure is `jax.Array`, which represents both local and distributed arrays with associated sharding information.

```mermaid
graph TB
    subgraph ArraySystem["Array System"]
        Array["jax.Array<br/>Main array type"]
        ShapedArray["ShapedArray<br/>Abstract shape/dtype"]
        Sharding["Sharding<br/>Distribution spec"]
    end
    
    subgraph ShardingTypes["Sharding Types"]
        NamedSharding["NamedSharding<br/>Mesh + PartitionSpec"]
        SingleDevice["SingleDeviceSharding<br/>Single device placement"]
        PmapSharding["PmapSharding<br/>Legacy pmap sharding"]
    end
    
    subgraph DataTypes["Data Type System"]
        StandardDtypes["NumPy dtypes<br/>float32, int32, etc"]
        ExtendedDtypes["Extended dtypes<br/>bfloat16, float8_*"]
        KeyDtypes["PRNG key dtypes<br/>key<fry>, key<rbg>"]
    end
    
    Array --> ShapedArray
    Array --> Sharding
    Array --> StandardDtypes
    
    Sharding --> NamedSharding
    Sharding --> SingleDevice
    Sharding --> PmapSharding
    
    StandardDtypes -.extends.-> ExtendedDtypes
    ExtendedDtypes -.includes.-> KeyDtypes
```

**Sources:** [jax/_src/basearray.py](), [jax/core.py:1-132](), [jax/_src/dtypes.py:1-119]()

### Function Transformations via Tracing

JAX intercepts Python operations through a tracer system that builds an intermediate representation (Jaxpr), enabling composable transformations:

```mermaid
graph LR
    UserCode["Python Function<br/>def f(x): return x**2"]
    
    Trace["Tracer.process_primitive<br/>Intercept operations"]
    
    Jaxpr["Jaxpr IR<br/>Functional representation"]
    
    Transform["Transformation<br/>grad/vmap/jit/pmap"]
    
    Lowered["MLIR/StableHLO<br/>Compiler input"]
    
    Compiled["Executable<br/>Hardware code"]
    
    UserCode -->|"@jax.jit"| Trace
    Trace --> Jaxpr
    Jaxpr --> Transform
    Transform --> Lowered
    Lowered --> Compiled
```

**Sources:** [jax/core.py:19-68](), [jax/_src/interpreters/partial_eval.py:16-30]()

## Compilation Pipeline

JAX's compilation pipeline transforms Python functions into optimized hardware-specific executables:

```mermaid
graph TB
    Input["Python Function<br/>+ Input Signature"]
    
    Stage1["Stage 1: Tracing<br/>jax._src.core.trace_to_jaxpr_dynamic"]
    Stage2["Stage 2: Jaxpr Construction<br/>Functional IR with primitives"]
    Stage3["Stage 3: Transformation<br/>Apply grad/vmap/pmap rules"]
    Stage4["Stage 4: MLIR Lowering<br/>jax._src.interpreters.mlir"]
    Stage5["Stage 5: StableHLO<br/>Portable serialization"]
    Stage6["Stage 6: XLA Compilation<br/>Backend-specific optimization"]
    
    Output["Executable<br/>jax._src.stages.Compiled"]
    
    Input --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5
    Stage5 --> Stage6
    Stage6 --> Output
    
    Cache["Compilation Cache<br/>jax._src.compilation_cache"]
    Stage6 -.caches.-> Cache
```

Each stage produces well-defined intermediate outputs:
- **Traced**: `jax.stages.Traced` with captured Jaxpr
- **Lowered**: `jax.stages.Lowered` with MLIR/StableHLO
- **Compiled**: `jax.stages.Compiled` with executable and cost analysis

**Sources:** [jax/_src/stages.py:1-43](), [jax/_src/interpreters/mlir.py](), [jax/_src/compilation_cache.py]()

## Package Structure and Entry Points

```mermaid
graph TB
    subgraph PublicAPI["Public API (jax/)"]
        TopLevel["jax/__init__.py<br/>jit, grad, vmap, pmap<br/>Array, Device"]
        NumPy["jax/numpy/__init__.py<br/>NumPy-compatible API"]
        Random["jax/random/__init__.py<br/>PRNG and distributions"]
        Lax["jax/lax/__init__.py<br/>Low-level primitives"]
        SciPy["jax/scipy/<br/>SciPy-compatible APIs"]
    end
    
    subgraph Implementation["Implementation (jax/_src/)"]
        Core["jax/_src/core.py<br/>Tracer, AbstractValue"]
        API["jax/_src/api.py<br/>Transformation implementations"]
        Dispatch["jax/_src/dispatch.py<br/>Compilation and execution"]
        Config["jax/_src/config.py<br/>Configuration system"]
    end
    
    subgraph Interpreters["Interpreters (jax/_src/interpreters/)"]
        PartialEval["partial_eval.py<br/>JIT tracing"]
        AD["ad.py<br/>Automatic differentiation"]
        Batching["batching.py<br/>Vectorization (vmap)"]
        MLIR["mlir.py<br/>MLIR lowering"]
        Pxla["pxla.py<br/>Parallelization (pmap)"]
    end
    
    subgraph CompiledLib["Compiled Library (jaxlib)"]
        XLAClient["xla_client<br/>XLA Python bindings"]
        PJRT["PJRT<br/>Runtime interface"]
        Backends["CPU/GPU/TPU backends"]
    end
    
    TopLevel --> Core
    NumPy --> API
    TopLevel --> Dispatch
    
    API --> PartialEval
    API --> AD
    API --> Batching
    
    Dispatch --> MLIR
    MLIR --> XLAClient
    XLAClient --> PJRT
    PJRT --> Backends
    
    Config -.configures.-> API
```

**Key modules:**
- [jax/__init__.py:1-107]() - Main entry point exposing `jit`, `grad`, `vmap`, `pmap`, `Array`
- [jax/numpy/__init__.py:1-132]() - NumPy API implemented via [jax/_src/numpy/lax_numpy.py:1-74]()
- [jax/_src/api.py]() - Core transformation implementations
- [jax/_src/core.py:1-132]() - Fundamental abstractions (Tracer, AbstractValue, Jaxpr)
- [jax/_src/config.py:1-313]() - Runtime configuration system

**Sources:** [jax/__init__.py:1-159](), [jax/numpy/__init__.py:1-132](), [setup.py:51-143]()

## Primitive System

JAX operations are built on primitives that define behavior for each transformation:

```mermaid
graph TB
    Primitive["lax.Primitive<br/>Base operation class"]
    
    subgraph Rules["Transformation Rules"]
        Abstract["abstract_eval<br/>Shape/dtype inference"]
        JVP["jvp_rule<br/>Forward-mode AD"]
        Transpose["transpose_rule<br/>Reverse-mode AD"]
        Batch["batching_rule<br/>vmap behavior"]
        Lower["mlir_lowering<br/>Code generation"]
    end
    
    Examples["Examples:<br/>add_p, mul_p, dot_general_p<br/>conv_general_dilated_p"]
    
    Primitive --> Abstract
    Primitive --> JVP
    Primitive --> Transpose
    Primitive --> Batch
    Primitive --> Lower
    
    Examples -.instance.-> Primitive
```

Each primitive in `jax.lax` (e.g., `add_p`, `dot_general_p`) defines:
- **abstract_eval**: Computes output shape/dtype from input shapes/dtypes
- **JVP rule**: Forward-mode automatic differentiation behavior
- **transpose rule**: Reverse-mode automatic differentiation (used by `grad`)
- **batching rule**: Vectorization behavior (used by `vmap`)
- **MLIR lowering**: Translation to compiler IR

**Sources:** [jax/_src/core.py:19-68](), [jax/_src/lax/lax.py](), [jax/_src/interpreters/ad.py:1-43]()

## Hardware Backend Integration

JAX executes on multiple hardware backends through XLA:

```mermaid
graph TB
    subgraph XLA["XLA Compiler Infrastructure"]
        XLACore["XLA Core<br/>HLO optimization"]
        Backends["Backend Compilers"]
    end
    
    subgraph CPUPath["CPU Execution"]
        CPUCompiler["XLA CPU Backend<br/>LLVM codegen"]
        CPUExec["Native x86/ARM code"]
    end
    
    subgraph GPUPath["GPU Execution"]
        GPUCompiler["XLA GPU Backend<br/>CUDA/ROCm"]
        GPUStandard["Standard compilation<br/>PTX/CUBIN"]
        GPUPallas["Pallas GPU<br/>Custom kernels"]
    end
    
    subgraph TPUPath["TPU Execution"]
        TPUCompiler["XLA TPU Backend"]
        TPUStandard["Standard compilation"]
        TPUPallas["Pallas TPU<br/>Mosaic kernels"]
    end
    
    XLACore --> Backends
    Backends --> CPUCompiler
    Backends --> GPUCompiler
    Backends --> TPUCompiler
    
    CPUCompiler --> CPUExec
    
    GPUCompiler --> GPUStandard
    GPUCompiler --> GPUPallas
    
    TPUCompiler --> TPUStandard
    TPUCompiler --> TPUPallas
    
    PJRT["PJRT<br/>Runtime interface<br/>jax._src.lib.xla_client"]
    
    CPUExec --> PJRT
    GPUStandard --> PJRT
    GPUPallas --> PJRT
    TPUStandard --> PJRT
    TPUPallas --> PJRT
```

Backend selection is determined by:
1. `jax.default_device()` context manager
2. Explicit device argument to `jit`/`device_put`
3. Input array device placement
4. System default from `jax.devices()`

**Sources:** [jax/_src/xla_bridge.py](), [jax/_src/lib/xla_client.py](), [WORKSPACE:1-202]()

## Configuration System

JAX's runtime behavior is controlled through `jax.config`:

```mermaid
graph LR
    subgraph ConfigSystem["Configuration System"]
        State["State<br/>Thread-local context managers"]
        Flag["Flag<br/>Global settings"]
    end
    
    subgraph Examples["Common Configurations"]
        X64["jax_enable_x64<br/>64-bit precision"]
        DebugNans["jax_debug_nans<br/>NaN checking"]
        LogCompiles["jax_log_compiles<br/>Compilation logging"]
        DefaultDevice["jax_default_device<br/>Device placement"]
        Platform["jax_platforms<br/>Backend selection"]
    end
    
    State --> X64
    State --> DebugNans
    State --> LogCompiles
    State --> DefaultDevice
    Flag --> Platform
    
    UserCode["User Code"] -->|"with jax.enable_x64():"| State
    UserCode -->|"JAX_ENABLE_X64=1"| Flag
```

Configuration can be set via:
- **Environment variables**: `JAX_ENABLE_X64=1 python script.py`
- **Context managers**: `with jax.enable_x64(): ...`
- **Direct updates**: `jax.config.update('jax_enable_x64', True)`
- **Command-line flags**: `--jax_enable_x64=true` (requires `jax.config.config_with_absl()`)

**Sources:** [jax/_src/config.py:1-313](), [jax/__init__.py:47-80]()

## Build and Distribution

JAX is distributed as multiple packages:

| Package | Purpose | Contents |
|---------|---------|----------|
| `jax` | Core Python library | Pure Python implementation, NumPy API, transformations |
| `jaxlib` | Compiled components | XLA Python bindings, PJRT runtime, core CPU backend |
| `jax-cuda12-plugin` | CUDA 12 support | GPU backend with CUDA runtime |
| `jax-cuda13-plugin` | CUDA 13 support | GPU backend with CUDA runtime |
| `jax-rocm7-plugin` | AMD GPU support | ROCm backend |
| `libtpu` | Cloud TPU support | TPU runtime libraries |

**Versioning:** JAX follows effort-based versioning. The `jax` package requires a compatible `jaxlib` version (typically `jaxlib >= minimum_version, <= jax_version`). Current version: 0.9.1.

**Build system:** Bazel builds both `jax` and `jaxlib`, with XLA pinned to a specific version in [third_party/xla/revision.bzl]() for reproducibility.

**Sources:** [setup.py:1-144](), [WORKSPACE:1-202](), [jax/version.py:1-134]()

## Development and Testing

JAX includes extensive testing infrastructure:

```mermaid
graph TB
    TestUtils["jax.test_util<br/>Test utilities"]
    
    subgraph TestCategories["Test Categories"]
        APITests["API tests<br/>tests/api_test.py"]
        NumPyTests["NumPy compatibility<br/>tests/lax_numpy_test.py"]
        CoreTests["Core functionality<br/>tests/core_test.py"]
        PmapTests["Parallelization<br/>tests/pmap_test.py"]
        DtypeTests["Data type system<br/>tests/dtypes_test.py"]
    end
    
    TestUtils --> APITests
    TestUtils --> NumPyTests
    TestUtils --> CoreTests
    TestUtils --> PmapTests
    TestUtils --> DtypeTests
    
    MultiBackend["Multi-backend testing<br/>CPU/GPU/TPU"]
    
    APITests --> MultiBackend
    NumPyTests --> MultiBackend
```

Key testing utilities in [jax/test_util.py:1-23]():
- `check_grads()`: Verify gradient correctness
- `check_jvp()`: Test forward-mode AD
- `check_vjp()`: Test reverse-mode AD

**Sources:** [jax/test_util.py:1-23](), [tests/api_test.py:1-82](), [tests/lax_numpy_test.py:1-173]()

## Navigation Guide

To understand specific JAX features, follow these paths through the codebase:

**For NumPy API:**
1. Start at [jax/numpy/__init__.py:1-132]()
2. Implementation in [jax/_src/numpy/lax_numpy.py:1-74]()
3. Primitives in [jax/_src/lax/lax.py]()

**For transformations (jit/grad/vmap):**
1. Public API in [jax/__init__.py:40-159]()
2. Implementation in [jax/_src/api.py]()
3. Interpreters in [jax/_src/interpreters/]():
   - [partial_eval.py:1-30]() for JIT
   - [ad.py:1-43]() for grad
   - [batching.py:1-32]() for vmap
   - [pxla.py:1-218]() for pmap

**For compilation:**
1. Stages API in [jax/_src/stages.py:1-43]()
2. MLIR lowering in [jax/_src/interpreters/mlir.py]()
3. XLA integration in [jax/_src/xla_bridge.py]()

**For distributed computing:**
1. Sharding in [jax/sharding.py]()
2. Mesh utilities in [jax/_src/mesh.py]()
3. Pmap implementation in [jax/_src/interpreters/pxla.py:1-218]()

**Sources:** [jax/__init__.py:1-159](), [jax/numpy/__init__.py:1-132](), [jax/_src/api.py]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/jax.lax.rst](docs/jax.lax.rst)
- [jax/_src/lax/convolution.py](jax/_src/lax/convolution.py)
- [jax/_src/lax/lax.py](jax/_src/lax/lax.py)
- [jax/_src/lax/slicing.py](jax/_src/lax/slicing.py)
- [jax/_src/lax/windowed_reductions.py](jax/_src/lax/windowed_reductions.py)
- [jax/_src/stages.py](jax/_src/stages.py)
- [jax/core.py](jax/core.py)
- [jax/experimental/jet.py](jax/experimental/jet.py)
- [jax/experimental/pjit.py](jax/experimental/pjit.py)
- [jax/interpreters/ad.py](jax/interpreters/ad.py)
- [jax/interpreters/batching.py](jax/interpreters/batching.py)
- [jax/interpreters/partial_eval.py](jax/interpreters/partial_eval.py)
- [jax/interpreters/pxla.py](jax/interpreters/pxla.py)
- [jax/interpreters/xla.py](jax/interpreters/xla.py)
- [jax/lax/__init__.py](jax/lax/__init__.py)
- [tests/api_test.py](tests/api_test.py)
- [tests/core_test.py](tests/core_test.py)
- [tests/jet_test.py](tests/jet_test.py)
- [tests/lax_autodiff_test.py](tests/lax_autodiff_test.py)
- [tests/lax_test.py](tests/lax_test.py)
- [tests/lax_vmap_test.py](tests/lax_vmap_test.py)
- [tests/pmap_test.py](tests/pmap_test.py)

</details>



This document describes the foundational architecture of JAX, including the layered design from user-facing APIs down to compiled executables, the core abstractions that enable tracing and transformation, and the primitive operation layer that all higher-level functionality builds upon.

For information about specific transformations (jit, grad, vmap, pmap), see [Function Transformations](#4). For details on compilation stages and lowering to MLIR, see [Compilation Pipeline](#2.3). For distributed computing and sharding, see [Distributed Computing](#5).

## Layered Architecture

JAX is organized as a series of well-defined layers, each building upon the previous layer:

**System Layers**

```mermaid
graph TB
    subgraph "Layer 1: User-Facing APIs"
        NumPy["jax.numpy<br/>NumPy-compatible operations"]
        Random["jax.random<br/>PRNG operations"]
        Transforms["Transformation APIs<br/>jit(), grad(), vmap(), pmap()"]
    end
    
    subgraph "Layer 2: Primitive Operations"
        LAX["jax.lax<br/>Primitive operations<br/>(add, mul, dot, etc)"]
    end
    
    subgraph "Layer 3: Tracing & IR"
        Tracer["Tracer objects<br/>Abstract execution"]
        Jaxpr["Jaxpr<br/>JAX expression IR"]
        AbstractValue["AbstractValue<br/>ShapedArray, etc"]
    end
    
    subgraph "Layer 4: Compilation"
        Stages["Compilation Stages<br/>Traced → Lowered → Compiled"]
        MLIR["MLIR/StableHLO<br/>Intermediate representation"]
    end
    
    subgraph "Layer 5: Execution"
        XLA["XLA Compiler"]
        Backends["Backend Execution<br/>CPU/GPU/TPU"]
    end
    
    NumPy --> LAX
    Random --> LAX
    Transforms --> Tracer
    LAX --> Tracer
    Tracer --> Jaxpr
    Jaxpr --> Stages
    Stages --> MLIR
    MLIR --> XLA
    XLA --> Backends
    AbstractValue --> Jaxpr
```

Sources: [jax/_src/lax/lax.py:1-100](), [jax/core.py:1-132](), [jax/_src/api.py:1-100]()

**Design Principles**:
- Each layer provides a clean abstraction boundary
- Higher layers compile down to primitives in `jax.lax`
- All transformations operate on the Jaxpr IR representation
- The system is closed under transformations (e.g., grad of grad works)

## Core Abstractions

JAX's architecture centers on several fundamental abstractions that enable tracing, transformation, and compilation:

**Key Abstractions and Their Roles**

| Abstraction | Purpose | Key Module |
|-------------|---------|------------|
| `Tracer` | Represents values during abstract interpretation | `jax.core` |
| `Trace` | Manages the tracing context and transformation state | `jax.core` |
| `AbstractValue` | Represents abstract properties of values (shape, dtype) | `jax.core` |
| `ShapedArray` | Concrete implementation of AbstractValue with shape/dtype | `jax.core` |
| `Jaxpr` | JAX expression IR representing traced computations | `jax.core` |
| `Primitive` | Fundamental operation with transformation rules | `jax.core` |
| `JaxprEqn` | Single equation/operation in a Jaxpr | `jax.core` |

Sources: [jax/core.py:19-68](), [jax/_src/core.py:1-500]()

### Tracer and Trace

The `Tracer` and `Trace` system enables JAX to intercept Python operations and build an IR:

```mermaid
graph LR
    subgraph "Python Execution"
        PyFunc["Python Function<br/>def f(x): return x + 1"]
        PyValue["Python Values<br/>arrays, scalars"]
    end
    
    subgraph "Tracing Layer"
        Trace["Trace object<br/>Manages transformation context"]
        Tracer["Tracer objects<br/>Wrap abstract values"]
        MainTrace["MainTrace<br/>Global trace state"]
    end
    
    subgraph "IR Construction"
        Jaxpr["Jaxpr<br/>Built from traced operations"]
        Primitive["Primitive.bind()<br/>Records operations"]
    end
    
    PyFunc --> Tracer
    PyValue --> Tracer
    Tracer --> Trace
    Trace --> MainTrace
    Tracer --> Primitive
    Primitive --> Jaxpr
```

**Tracing Process**:
1. When a transformation like `jit(f)` is called, a new `Trace` is created
2. Input values are wrapped in `Tracer` objects
3. Operations on tracers call `Primitive.bind()` instead of executing
4. `bind()` records operations in a `Jaxpr` data structure
5. The completed Jaxpr represents the function's computation graph

Sources: [jax/core.py:34-35](), [jax/_src/core.py:500-1000](), [tests/core_test.py:1-100]()

### AbstractValue and ShapedArray

Abstract values represent properties of data without storing actual values:

```mermaid
graph TB
    AbstractValue["AbstractValue<br/>Base class for abstract values"]
    ShapedArray["ShapedArray<br/>shape + dtype + weak_type"]
    DShapedArray["DShapedArray<br/>Shape with dimension variables"]
    ConcreteArray["ConcreteArray<br/>Stores actual array value"]
    AbstractToken["AbstractToken<br/>Represents effect ordering"]
    
    AbstractValue --> ShapedArray
    AbstractValue --> DShapedArray
    AbstractValue --> ConcreteArray
    AbstractValue --> AbstractToken
    
    ShapedArray --> Usage1["Used in: Jaxpr variables<br/>Type checking<br/>Shape inference"]
```

**`ShapedArray` fields**:
- `shape`: tuple of integers representing dimensions
- `dtype`: NumPy dtype of elements
- `weak_type`: bool indicating weak type for promotion
- `sharding`: optional sharding specification

Sources: [jax/core.py:49](), [jax/_src/core.py:1000-1500]()

### Primitive Operations

A `Primitive` represents a fundamental operation with associated transformation rules:

```mermaid
graph TB
    Primitive["Primitive<br/>Base operation class"]
    
    subgraph "Primitive Components"
        Name["name: str<br/>Unique identifier"]
        Bind["bind(*args, **kwargs)<br/>Records operation"]
        ImplRule["impl(*args, **kwargs)<br/>Concrete implementation"]
    end
    
    subgraph "Transformation Rules"
        JVPRule["JVP rule<br/>Forward-mode AD"]
        TransposeRule["Transpose rule<br/>Reverse-mode AD"]
        BatchRule["Batch rule<br/>Vectorization"]
        AbstractEval["Abstract eval<br/>Shape/dtype inference"]
    end
    
    Primitive --> Name
    Primitive --> Bind
    Primitive --> ImplRule
    Primitive --> JVPRule
    Primitive --> TransposeRule
    Primitive --> BatchRule
    Primitive --> AbstractEval
```

**Example**: The `add_p` primitive from [jax/_src/lax/lax.py:1600-1700]():
- `add_p.bind(x, y)` records an addition operation
- JVP rule: `lambda primals, tangents: (x + y, dx + dy)`
- Transpose rule: maps cotangent back to inputs
- Batch rule: handles vectorization via `vmap`
- Abstract eval: computes output shape/dtype

Sources: [jax/core.py:22](), [jax/_src/lax/lax.py:1500-2000](), [jax/_src/core.py:2000-3000]()

## LAX Primitive Layer

The `jax.lax` module defines the fundamental operations that all higher-level APIs compile down to. This layer provides a closed set of operations with well-defined transformation rules.

**LAX Primitive Categories**

```mermaid
graph TB
    subgraph "Elementwise Operations"
        Unary["Unary: neg, abs, exp, log<br/>sin, cos, tanh, etc"]
        Binary["Binary: add, mul, div<br/>max, min, pow, etc"]
        Compare["Comparison: eq, ne, lt, gt<br/>le, ge"]
    end
    
    subgraph "Array Operations"
        Reshape["Shape: reshape, transpose<br/>broadcast, squeeze"]
        Slice["Indexing: slice, dynamic_slice<br/>gather, scatter"]
        Concat["Combining: concatenate<br/>pad, select"]
    end
    
    subgraph "Linear Algebra"
        Dot["dot_general<br/>Generalized dot product"]
        Conv["conv_general_dilated<br/>Convolution operations"]
        Reduce["reduce_sum, reduce_max<br/>Reduction operations"]
    end
    
    subgraph "Control Flow"
        Cond["cond<br/>Conditional execution"]
        While["while_loop<br/>Iteration"]
        Scan["scan<br/>Sequential application"]
    end
    
    LAX["jax.lax<br/>Primitive Layer"]
    
    LAX --> Unary
    LAX --> Binary
    LAX --> Compare
    LAX --> Reshape
    LAX --> Slice
    LAX --> Concat
    LAX --> Dot
    LAX --> Conv
    LAX --> Reduce
    LAX --> Cond
    LAX --> While
    LAX --> Scan
```

**Key Primitive Definitions**:

| Primitive | Purpose | StableHLO Op |
|-----------|---------|--------------|
| `add_p` | Element-wise addition | `stablehlo.add` |
| `mul_p` | Element-wise multiplication | `stablehlo.multiply` |
| `dot_general_p` | General matrix multiplication | `stablehlo.dot_general` |
| `conv_general_dilated_p` | Convolution | `stablehlo.convolution` |
| `reduce_sum_p` | Sum reduction | `stablehlo.reduce` |
| `broadcast_in_dim_p` | Broadcasting | `stablehlo.broadcast_in_dim` |
| `transpose_p` | Dimension permutation | `stablehlo.transpose` |
| `slice_p` | Array slicing | `stablehlo.slice` |
| `dynamic_slice_p` | Dynamic slicing | `stablehlo.dynamic_slice` |
| `gather_p` | Gather operation | `stablehlo.gather` |
| `scatter_p` | Scatter operation | `stablehlo.scatter` |

Sources: [jax/_src/lax/lax.py:85-800](), [jax/lax/__init__.py:1-300](), [tests/lax_test.py:90-150]()

**Primitive Registration**: Each primitive has transformation rules registered in interpreter modules:

```mermaid
graph LR
    Primitive["add_p = Primitive('add')"]
    
    subgraph "Rule Registration"
        JVP["ad.primitive_jvps[add_p]<br/>= add_jvp_rule"]
        Transpose["ad.primitive_transposes[add_p]<br/>= add_transpose_rule"]
        Batch["batching.primitive_batchers[add_p]<br/>= add_batch_rule"]
        MLIR["mlir.register_lowering(add_p)<br/>= add_mlir_lowering"]
    end
    
    Primitive --> JVP
    Primitive --> Transpose
    Primitive --> Batch
    Primitive --> MLIR
```

Sources: [jax/_src/lax/lax.py:1500-2500](), [jax/_src/interpreters/ad.py:1-100](), [jax/_src/interpreters/batching.py:1-100]()

### How jax.numpy Uses LAX

Higher-level APIs like `jax.numpy` are implemented by composing LAX primitives:

**Example**: `jnp.sum()` implementation flow:

1. User calls `jnp.sum(arr, axis=0)`
2. `jax.numpy.sum` [jax/_src/numpy/reductions.py:100-200]() processes arguments
3. Calls `lax.reduce_sum(arr, axes=(0,))` 
4. `reduce_sum` binds `reduce_sum_p` primitive
5. During compilation, `reduce_sum_p` lowers to `stablehlo.reduce`

Sources: [jax/_src/numpy/reductions.py:1-300](), [jax/_src/lax/lax.py:1000-1200]()

## Intermediate Representation: Jaxpr

`Jaxpr` (JAX expression) is the core IR that represents traced computations as a functional program.

**Jaxpr Structure**

```mermaid
graph TB
    Jaxpr["Jaxpr<br/>Functional IR representation"]
    
    subgraph "Jaxpr Components"
        InVars["invars: list[Var]<br/>Input variables"]
        OutVars["outvars: list[Atom]<br/>Output variables/literals"]
        ConstVars["constvars: list[Var]<br/>Closed-over constants"]
        Eqns["eqns: list[JaxprEqn]<br/>Computation equations"]
        Effects["effects: Effects<br/>Side effects"]
    end
    
    subgraph "JaxprEqn Components"
        Primitive["primitive: Primitive<br/>Operation being performed"]
        InVars2["invars: list[Atom]<br/>Input atoms"]
        OutVars2["outvars: list[Var]<br/>Output variables"]
        Params["params: dict<br/>Operation parameters"]
    end
    
    Jaxpr --> InVars
    Jaxpr --> OutVars
    Jaxpr --> ConstVars
    Jaxpr --> Eqns
    Jaxpr --> Effects
    
    Eqns --> JaxprEqn
    
    JaxprEqn --> Primitive
    JaxprEqn --> InVars2
    JaxprEqn --> OutVars2
    JaxprEqn --> Params
```

**Example Jaxpr**: For the function `lambda x: x + 1`:

```
{ lambda ; a:f32[4]. let
    b:f32[4] = add a 1.0
  in (b,) }
```

- `a:f32[4]` is an input variable with shape (4,) and dtype float32
- `add` is the primitive operation
- `b:f32[4]` is the output variable

Sources: [jax/_src/core.py:3000-4000](), [tests/core_test.py:100-300]()

### Jaxpr Type System

Each variable in a Jaxpr has an associated `AbstractValue`:

```mermaid
graph TB
    Var["Var<br/>Named variable"]
    Literal["Literal<br/>Concrete value"]
    DropVar["DropVar<br/>Unused output"]
    
    Atom["Atom = Var | Literal"]
    
    Atom --> Var
    Atom --> Literal
    
    Var --> Aval["aval: AbstractValue<br/>Type information"]
    Literal --> Val["val: Any<br/>Concrete value"]
    
    Aval --> ShapedArray["ShapedArray<br/>shape + dtype"]
```

**Type Checking**: `check_jaxpr(jaxpr)` verifies:
- Variables are used before definition
- Operation input/output types match primitive's abstract eval
- No type mismatches between equations

Sources: [jax/core.py:40](), [jax/_src/core.py:4000-5000]()

### Jaxpr Transformations

Jaxprs can be transformed to implement derivatives, vectorization, etc:

```mermaid
graph LR
    InputJaxpr["Input Jaxpr<br/>Original computation"]
    
    subgraph "Transformation Operations"
        JVP["jvp_jaxpr<br/>Add tangent equations"]
        VJP["vjp_jaxpr<br/>Reverse and transpose"]
        Vmap["vmap_jaxpr<br/>Add batch dimension"]
        Partial["partial_eval<br/>Specialize unknowns"]
    end
    
    subgraph "Output"
        TransJaxpr["Transformed Jaxpr<br/>New computation"]
    end
    
    InputJaxpr --> JVP
    InputJaxpr --> VJP
    InputJaxpr --> Vmap
    InputJaxpr --> Partial
    
    JVP --> TransJaxpr
    VJP --> TransJaxpr
    Vmap --> TransJaxpr
    Partial --> TransJaxpr
```

**Example**: Vectorizing `lambda x: x + 1` with `vmap`:
- Input: `{ lambda ; a:f32[]. let b:f32[] = add a 1.0 in (b,) }`
- After `vmap` with batch size 4:
- Output: `{ lambda ; a:f32[4]. let b:f32[4] = add a 1.0 in (b,) }`

The batch dimension is propagated through the Jaxpr using batching rules.

Sources: [jax/_src/interpreters/partial_eval.py:1-100](), [jax/_src/interpreters/batching.py:1-100](), [tests/batching_test.py:1-100]()

## Compilation Pipeline Overview

JAX compiles Python functions through a multi-stage pipeline:

**Compilation Stages**

```mermaid
graph TB
    subgraph "Stage 1: Tracing"
        PyFunc["Python Function<br/>User code"]
        Trace["trace_to_jaxpr<br/>Abstract interpretation"]
        Jaxpr1["High-level Jaxpr<br/>jax.numpy/lax operations"]
    end
    
    subgraph "Stage 2: Lowering"
        Lower["Lower to MLIR<br/>jaxpr_to_mlir"]
        StableHLO["StableHLO IR<br/>Platform-independent"]
        HLO["HLO<br/>XLA input format"]
    end
    
    subgraph "Stage 3: Optimization"
        XLAOpt["XLA Optimizations<br/>Fusion, layout, etc"]
        BackendCode["Backend Code<br/>LLVM IR, CUDA, etc"]
    end
    
    subgraph "Stage 4: Execution"
        Compile["Compile to Binary"]
        Exec["Executable<br/>Platform-specific binary"]
        Run["Execute on Device"]
    end
    
    PyFunc --> Trace
    Trace --> Jaxpr1
    Jaxpr1 --> Lower
    Lower --> StableHLO
    StableHLO --> HLO
    HLO --> XLAOpt
    XLAOpt --> BackendCode
    BackendCode --> Compile
    Compile --> Exec
    Exec --> Run
```

**Stage Objects**: JAX exposes stages through the `stages` module:

| Stage | Class | Purpose |
|-------|-------|---------|
| Wrapped | `Wrapped` | Original Python function with arguments |
| Traced | `Traced` | Function traced to Jaxpr |
| Lowered | `Lowered` | Jaxpr lowered to MLIR/HLO |
| Compiled | `Compiled` | Platform-specific compiled executable |

Sources: [jax/_src/stages.py:1-200](), [jax/_src/api.py:1000-1500](), [tests/api_test.py:175-250]()

### Tracing Stage

Converting Python to Jaxpr:

```mermaid
graph LR
    Input["Input: Python function + example args"]
    
    subgraph "Tracing Process"
        AbstractArgs["Create abstract arguments<br/>ShapedArray from array shapes"]
        Trace["Create DynamicJaxprTrace"]
        Execute["Execute function with tracers"]
        Record["Record primitive.bind calls"]
    end
    
    Output["Output: ClosedJaxpr<br/>Jaxpr + constant values"]
    
    Input --> AbstractArgs
    AbstractArgs --> Trace
    Trace --> Execute
    Execute --> Record
    Record --> Output
```

**Key Functions**:
- `trace_to_jaxpr_dynamic(fun, in_avals)` [jax/interpreters/partial_eval.py:28]() - Main entry point
- `DynamicJaxprTrace` - Trace object that builds Jaxpr during execution
- `Tracer.full_lower()` - Ensures all tracers are converted to variables

Sources: [jax/_src/interpreters/partial_eval.py:1-500](), [jax/_src/core.py:5000-6000]()

### Lowering Stage

Converting Jaxpr to MLIR/StableHLO:

```mermaid
graph TB
    Jaxpr["Input: ClosedJaxpr"]
    
    subgraph "MLIR Lowering"
        Context["MLIRContext<br/>MLIR compilation context"]
        LowerCtx["LoweringRuleContext<br/>Per-primitive context"]
        Rules["MLIR lowering rules<br/>Registered per primitive"]
        Module["MLIR Module<br/>Contains func.func operations"]
    end
    
    Output["Output: MLIR/StableHLO text"]
    
    Jaxpr --> Context
    Context --> LowerCtx
    LowerCtx --> Rules
    Rules --> Module
    Module --> Output
```

**Lowering Process**:
1. Create MLIR module and function signature from Jaxpr inputs/outputs
2. For each equation in Jaxpr:
   - Look up primitive's MLIR lowering rule
   - Call rule with equation's inputs and parameters
   - Rule generates StableHLO operations
3. Connect outputs and return from function

**Example Primitive Lowering**: `add_p` to StableHLO:
```python
def add_lowering(ctx, x, y):
    return hlo.AddOp(x, y).results
    
mlir.register_lowering(add_p, add_lowering)
```

Sources: [jax/_src/interpreters/mlir.py:1-1000](), [jax/_src/lax/lax.py:2000-3000]()

### Compilation and Execution

The lowered MLIR is compiled by XLA:

```mermaid
graph LR
    MLIR["MLIR/StableHLO"]
    
    subgraph "XLA Compilation"
        XLA["XLA Compiler"]
        Opt["Optimizations<br/>Fusion, layout, etc"]
        Backend["Backend Compiler<br/>LLVM/NVPTX/TPU"]
    end
    
    subgraph "Execution"
        Executable["PjRtExecutable<br/>Compiled binary"]
        Execute["Execute on device(s)"]
        Result["Array results"]
    end
    
    MLIR --> XLA
    XLA --> Opt
    Opt --> Backend
    Backend --> Executable
    Executable --> Execute
    Execute --> Result
```

**Caching**: Compiled executables are cached based on:
- Jaxpr structure (primitive sequence and parameters)
- Input shapes and dtypes
- Device type and count
- Sharding specifications

Sources: [jax/_src/dispatch.py:1-500](), [jax/_src/compiler.py:1-500](), [tests/api_test.py:686-750]()

## Interpreter System

JAX uses multiple interpreters to implement transformations. Each interpreter defines how to handle primitives:

**Interpreter Architecture**

```mermaid
graph TB
    subgraph "Core Interpreters"
        Eval["eval<br/>Concrete evaluation"]
        PartialEval["partial_eval<br/>Tracing & staging"]
        AbstractEval["abstract_eval<br/>Shape/dtype inference"]
    end
    
    subgraph "Transformation Interpreters"
        AD["ad<br/>Automatic differentiation"]
        Batching["batching<br/>Vectorization (vmap)"]
        Pxla["pxla<br/>Parallel execution (pmap)"]
    end
    
    subgraph "Lowering Interpreters"
        MLIR["mlir<br/>StableHLO lowering"]
        XLA["xla<br/>Legacy XLA lowering"]
    end
    
    Primitive["Primitive Operation"] --> Eval
    Primitive --> PartialEval
    Primitive --> AbstractEval
    Primitive --> AD
    Primitive --> Batching
    Primitive --> Pxla
    Primitive --> MLIR
    Primitive --> XLA
```

**Rule Dictionaries**: Each interpreter maintains dictionaries mapping primitives to rules:

| Interpreter | Rule Dictionary | Purpose |
|-------------|----------------|---------|
| `ad` | `primitive_jvps` | Forward-mode AD (JVP) |
| `ad` | `primitive_transposes` | Reverse-mode AD (VJP) |
| `batching` | `primitive_batchers` | Vectorization rules |
| `mlir` | Registered via `register_lowering()` | MLIR/StableHLO generation |
| `partial_eval` | `custom_partial_eval_rules` | Custom tracing behavior |

Sources: [jax/interpreters/ad.py:1-50](), [jax/interpreters/batching.py:1-50](), [jax/interpreters/mlir.py:1-50]()

### Abstract Evaluation

Every primitive must define abstract evaluation to determine output shapes/dtypes:

```mermaid
graph LR
    Inputs["Input AbstractValues<br/>e.g., ShapedArray(shape=(4,), dtype=float32)"]
    
    Primitive["Primitive.abstract_eval"]
    
    Output["Output AbstractValue<br/>e.g., ShapedArray(shape=(4,), dtype=float32)"]
    
    Inputs --> Primitive
    Primitive --> Output
    
    Primitive --> Rules["Abstract eval rules:<br/>- Broadcast shapes<br/>- Promote dtypes<br/>- Check constraints"]
```

**Example**: `add_p.def_abstract_eval(add_abstract_eval)` where:
```python
def add_abstract_eval(x_aval, y_aval):
    out_shape = broadcast_shapes(x_aval.shape, y_aval.shape)
    out_dtype = promote_dtypes(x_aval.dtype, y_aval.dtype)
    return ShapedArray(out_shape, out_dtype)
```

Sources: [jax/_src/lax/lax.py:1500-2000](), [jax/_src/core.py:3000-4000]()

## Data Flow Through JAX

Putting it all together, here's how data flows through the system:

**End-to-End Data Flow**

```mermaid
graph TB
    subgraph "User Code"
        PyCode["@jax.jit<br/>def f(x):<br/>  return x + 1"]
        Input["x = jnp.array([1, 2, 3])"]
    end
    
    subgraph "Tracing"
        Abstract["AbstractArgs: ShapedArray(shape=(3,), dtype=int32)"]
        TraceExec["Execute with Tracers"]
        BuildJaxpr["Build Jaxpr from bind() calls"]
    end
    
    subgraph "IR"
        Jaxpr2["Jaxpr:<br/>{ lambda ; a:i32[3].<br/>  let b:i32[3] = add a 1<br/>  in (b,) }"]
    end
    
    subgraph "Lowering"
        MLIRLower["Lower each primitive to StableHLO"]
        StableHLO2["func @main(%a: tensor<3xi32>):<br/>  %b = stablehlo.add %a, 1<br/>  return %b"]
    end
    
    subgraph "Compilation"
        XLAComp["XLA compiles to backend code"]
        Cache["Cache executable"]
    end
    
    subgraph "Execution"
        Exec2["Execute on device"]
        Result2["result = [2, 3, 4]"]
    end
    
    PyCode --> Input
    Input --> Abstract
    Abstract --> TraceExec
    TraceExec --> BuildJaxpr
    BuildJaxpr --> Jaxpr2
    Jaxpr2 --> MLIRLower
    MLIRLower --> StableHLO2
    StableHLO2 --> XLAComp
    XLAComp --> Cache
    Cache --> Exec2
    Exec2 --> Result2
```

**Transformation Flow**: When transformations are composed (e.g., `jit(grad(f))`):

1. `grad(f)` creates a new function that:
   - Traces `f` to Jaxpr
   - Transforms Jaxpr using AD interpreter
   - Returns function executing transformed Jaxpr

2. `jit(grad(f))` then:
   - Traces the gradient function to Jaxpr
   - Lowers to MLIR/StableHLO
   - Compiles with XLA
   - Returns cached executable

Sources: [jax/_src/api.py:500-1500](), [jax/_src/traceback_util.py:1-100](), [tests/api_test.py:1-500]()

## Summary

JAX's core architecture is built on several key principles:

1. **Layered Design**: Clean separation between user APIs, primitives, IR, and execution
2. **Tracing-based**: Python functions are traced to an IR (Jaxpr) through abstract interpretation
3. **Primitive Operations**: Everything compiles down to a closed set of operations in `jax.lax`
4. **Transformation Rules**: Each primitive defines how it transforms under jit, grad, vmap, etc.
5. **MLIR Lowering**: Jaxpr lowers to StableHLO, then compiles with XLA
6. **Type Safety**: Abstract values track shapes and dtypes through compilation

This architecture enables JAX's composable transformations while maintaining performance through aggressive compilation and caching.

Sources: [jax/core.py:1-132](), [jax/_src/core.py:1-6000](), [jax/_src/lax/lax.py:1-4000](), [jax/_src/api.py:1-2000](), [jax/_src/interpreters/mlir.py:1-2000]()

---

# Page: Core Abstractions and Tracing

# Core Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/_src/stages.py](jax/_src/stages.py)
- [jax/core.py](jax/core.py)
- [jax/experimental/pjit.py](jax/experimental/pjit.py)
- [jax/interpreters/ad.py](jax/interpreters/ad.py)
- [jax/interpreters/batching.py](jax/interpreters/batching.py)
- [jax/interpreters/partial_eval.py](jax/interpreters/partial_eval.py)
- [jax/interpreters/pxla.py](jax/interpreters/pxla.py)
- [jax/interpreters/xla.py](jax/interpreters/xla.py)
- [tests/api_test.py](tests/api_test.py)
- [tests/core_test.py](tests/core_test.py)
- [tests/pmap_test.py](tests/pmap_test.py)

</details>



## Purpose and Scope

This page documents JAX's fundamental abstractions that enable program transformation and compilation. These abstractions form the foundation of JAX's tracing system, which allows Python functions to be captured, transformed (via `jit`, `grad`, `vmap`, etc.), and compiled to optimized machine code.

The core abstractions covered here are:
- **Tracers**: Dynamic values that track operations during program execution
- **Abstract Values**: Type-level representations of runtime values
- **Jaxpr**: JAX's intermediate representation (IR) for computations
- **Primitives**: Atomic operations that form the building blocks of all JAX programs
- **Tracing Mechanism**: The process that ties these abstractions together

For information about how these abstractions are used in specific transformations, see [Program Transformation System](#2.4). For details on primitive operations, see [LAX Primitives](#2.2). For compilation and lowering, see [MLIR Lowering and XLA Integration](#2.3).

---

## System Overview

The following diagram shows how the core abstractions relate to each other during JAX's execution:

```mermaid
graph TB
    subgraph "Python Function Space"
        PY_FUN["Python Function<br/>def f(x): return x + 1"]
    end
    
    subgraph "Tracing Layer"
        TRACE["Trace<br/>(JaxprTrace, BatchTrace, etc.)"]
        TRACER["Tracer<br/>(JaxprTracer, BatchTracer, etc.)"]
        AVAL["AbstractValue<br/>(ShapedArray, AbstractToken)"]
    end
    
    subgraph "Intermediate Representation"
        JAXPR["Jaxpr<br/>(equations, invars, outvars)"]
        JAXPR_EQN["JaxprEqn<br/>(primitive + params + invars/outvars)"]
        PRIMITIVE["Primitive<br/>(add_p, mul_p, dot_general_p)"]
    end
    
    subgraph "Concrete Values"
        LITERAL["Literal<br/>(known constants)"]
        VAR["Var<br/>(unknown inputs/intermediates)"]
    end
    
    PY_FUN -->|traced with| TRACE
    TRACE -->|creates| TRACER
    TRACER -->|carries| AVAL
    TRACER -->|builds| JAXPR
    JAXPR -->|contains| JAXPR_EQN
    JAXPR_EQN -->|references| PRIMITIVE
    JAXPR_EQN -->|uses| VAR
    JAXPR -->|may include| LITERAL
    
    style TRACER fill:#e1f5ff,stroke:#333,stroke-width:2px
    style AVAL fill:#ffe1e1,stroke:#333,stroke-width:2px
    style JAXPR fill:#e1ffe1,stroke:#333,stroke-width:2px
    style PRIMITIVE fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Sources:** [jax/core.py:1-96](), [jax/_src/interpreters/partial_eval.py:40-56]()

---

## Tracers

Tracers are the dynamic values that flow through JAX programs during transformation. When a JAX transformation (like `jit`, `grad`, or `vmap`) is applied, concrete input values are replaced with tracers that record operations performed on them.

### Tracer Hierarchy

```mermaid
graph TB
    TRACER["core.Tracer<br/>Base class for all tracers"]
    
    JAXPR_TRACER["JaxprTracer<br/>Records ops into Jaxpr IR"]
    JVP_TRACER["JVPTracer<br/>Tracks primal-tangent pairs"]
    BATCH_TRACER["BatchTracer<br/>Tracks batched dimensions"]
    
    TRACER --> JAXPR_TRACER
    TRACER --> JVP_TRACER
    TRACER --> BATCH_TRACER
    
    JAXPR_TRACER --> BUILDS["Builds Jaxpr during<br/>partial evaluation"]
    JVP_TRACER --> COMPUTES["Computes forward-mode<br/>derivatives (JVP)"]
    BATCH_TRACER --> MAPS["Maps operations over<br/>batch dimensions (vmap)"]
    
    style TRACER fill:#e1f5ff,stroke:#333,stroke-width:3px
    style JAXPR_TRACER fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [jax/core.py:36](), [jax/_src/interpreters/partial_eval.py:113-211](), [jax/_src/interpreters/ad.py:23-45](), [jax/_src/interpreters/batching.py:32-68]()

### Key Tracer Characteristics

| Characteristic | Description | Code Location |
|---------------|-------------|---------------|
| **Type tracking** | Each tracer carries an `AbstractValue` (`aval`) describing its type | [jax/_src/interpreters/partial_eval.py:113-143]() |
| **Trace linkage** | Tracers belong to a specific `Trace` instance | [jax/_src/interpreters/partial_eval.py:125-127]() |
| **Operation recording** | Operations on tracers create `JaxprEqn` in the IR | [jax/_src/interpreters/partial_eval.py:174-211]() |
| **Recipe tracking** | `JaxprTracer` has a `recipe` field recording how it was created | [jax/_src/interpreters/partial_eval.py:196-210]() |

### JaxprTracer Implementation

The `JaxprTracer` is the most fundamental tracer, used during `jit` compilation and partial evaluation:

```mermaid
graph LR
    JAXPR_TRACER["JaxprTracer"]
    TRACE["_trace: JaxprTrace"]
    PVAL["pval: PartialVal"]
    RECIPE["recipe: JaxprTracerRecipe | None"]
    
    JAXPR_TRACER --> TRACE
    JAXPR_TRACER --> PVAL
    JAXPR_TRACER --> RECIPE
    
    PVAL --> KNOWN["(None, concrete_value)<br/>for known values"]
    PVAL --> UNKNOWN["(AbstractValue, None)<br/>for unknown values"]
    
    RECIPE --> LITERAL["Literal(value, aval)"]
    RECIPE --> CONST_VAR["ConstVar(value)"]
    RECIPE --> LAMBDA["LambdaBinding()"]
    RECIPE --> EQN["JaxprEqnRecipe"]
    
    style JAXPR_TRACER fill:#e1f5ff,stroke:#333,stroke-width:3px
    style PVAL fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [jax/_src/interpreters/partial_eval.py:113-172]()

The `PartialVal` represents either:
- **Known value**: `(None, concrete_value)` - a constant known at trace time
- **Unknown value**: `(AbstractValue, None)` - a value that varies with inputs

**Sources:** [jax/_src/interpreters/partial_eval.py:65-106]()

---

## Abstract Values

Abstract values (`AbstractValue`) provide type-level information about runtime values without requiring the actual values. They enable JAX to reason about program behavior during tracing and transformation.

### AbstractValue Types

```mermaid
graph TB
    AVAL["AbstractValue<br/>Base class"]
    
    SHAPED["ShapedArray<br/>shape + dtype + weak_type"]
    TOKEN["AbstractToken<br/>represents effects/ordering"]
    REF["AbstractRef<br/>mutable reference"]
    
    AVAL --> SHAPED
    AVAL --> TOKEN
    AVAL --> REF
    
    SHAPED --> EXAMPLE1["Example:<br/>ShapedArray((3, 4), float32)"]
    TOKEN --> EXAMPLE2["Used for:<br/>I/O, side effects, ordering"]
    REF --> EXAMPLE3["Used for:<br/>stateful operations"]
    
    style AVAL fill:#e1f5ff,stroke:#333,stroke-width:3px
    style SHAPED fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [jax/core.py:20](), [jax/core.py:19](), [jax/_src/state/types.py:1-40]()

### ShapedArray Properties

The most common abstract value is `ShapedArray`, which represents array-like values:

| Property | Type | Description |
|----------|------|-------------|
| `shape` | `tuple[int, ...]` | Array shape (dimensions) |
| `dtype` | `np.dtype` | Element data type |
| `weak_type` | `bool` | Whether type promotion is weak (e.g., Python scalars) |
| `named_shape` | `dict` | Named dimensions for axis names |

**Sources:** [jax/core.py:35]()

### Abstract Value Operations

Abstract values support several key operations:

```mermaid
graph LR
    AVAL["AbstractValue"]
    
    JOIN["join(aval1, aval2)<br/>least upper bound"]
    MAP["mapped_aval(size, axis, aval)<br/>add batch dimension"]
    UNMAP["unmapped_aval(axis, aval)<br/>remove batch dimension"]
    TANGENT["to_tangent_aval()<br/>type for derivatives"]
    
    AVAL --> JOIN
    AVAL --> MAP
    AVAL --> UNMAP
    AVAL --> TANGENT
    
    JOIN --> RESULT1["Used for:<br/>type inference, control flow"]
    MAP --> RESULT2["Used by:<br/>vmap, batching"]
    UNMAP --> RESULT3["Used by:<br/>unbatching operations"]
    TANGENT --> RESULT4["Used by:<br/>automatic differentiation"]
    
    style AVAL fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Sources:** [jax/core.py:61-63](), [jax/_src/interpreters/batching.py:1-68]()

---

## Jaxpr: JAX's Intermediate Representation

Jaxpr (JAX Expression) is JAX's typed, functional intermediate representation. It represents computations as a sequence of equations operating on typed variables.

### Jaxpr Structure

```mermaid
graph TB
    JAXPR["Jaxpr"]
    
    INVARS["invars: list[Var]<br/>input variables"]
    OUTVARS["outvars: list[Atom]<br/>output variables/literals"]
    EQNS["eqns: list[JaxprEqn]<br/>computation equations"]
    CONSTVARS["constvars: list[Var]<br/>closed-over constants"]
    EFFECTS["effects: Effects<br/>side effects present"]
    
    JAXPR --> INVARS
    JAXPR --> OUTVARS
    JAXPR --> EQNS
    JAXPR --> CONSTVARS
    JAXPR --> EFFECTS
    
    EQNS --> EQN1["JaxprEqn"]
    EQN1 --> PRIM["primitive: Primitive"]
    EQN1 --> IN["invars: list[Atom]"]
    EQN1 --> OUT["outvars: list[Var]"]
    EQN1 --> PARAMS["params: dict"]
    
    style JAXPR fill:#e1f5ff,stroke:#333,stroke-width:3px
    style EQNS fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [jax/_src/interpreters/partial_eval.py:40-56]()

### Jaxpr Example

For the Python function:
```python
def f(x, y):
  return x + y * 2.0
```

The corresponding Jaxpr (simplified) would be:

```
{ lambda ; a:f32[] b:f32[].
  let c:f32[] = mul b 2.0
      d:f32[] = add a c
  in (d,) }
```

This shows:
- **Input variables**: `a`, `b` (with types `f32[]`)
- **Equations**: `mul` and `add` operations
- **Output**: single variable `d`

**Sources:** [tests/core_test.py:42-70]()

### ClosedJaxpr

A `ClosedJaxpr` packages a `Jaxpr` with its constant values:

| Component | Description |
|-----------|-------------|
| `jaxpr` | The `Jaxpr` IR |
| `consts` | Concrete constant values referenced by `constvars` |

This ensures the Jaxpr is self-contained and can be executed or analyzed independently.

**Sources:** [jax/core.py:42-52]()

---

## Primitives

Primitives are the atomic operations in JAX. All JAX computations ultimately decompose into primitive operations.

### Primitive Structure

```mermaid
graph TB
    PRIM["Primitive<br/>(e.g., add_p, dot_general_p)"]
    
    NAME["name: str"]
    MULTIPLE["multiple_results: bool"]
    CALL_PRIM["call_primitive: bool"]
    
    PRIM --> NAME
    PRIM --> MULTIPLE
    PRIM --> CALL_PRIM
    
    RULES["Transformation Rules"]
    ABSTRACT["abstract_eval<br/>infers output types"]
    JVP["jvp/transpose<br/>AD rules"]
    BATCH["batching rule<br/>vmap support"]
    LOWER["lowering rule<br/>to MLIR/StableHLO"]
    
    PRIM --> RULES
    RULES --> ABSTRACT
    RULES --> JVP
    RULES --> BATCH
    RULES --> LOWER
    
    style PRIM fill:#e1f5ff,stroke:#333,stroke-width:3px
    style RULES fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [jax/core.py:22](), [jax/_src/interpreters/ad.py:23-45](), [jax/_src/interpreters/batching.py:20-32]()

### Primitive Registration Example

Each primitive must register rules for various transformations:

| Rule Type | Purpose | Registry Location |
|-----------|---------|-------------------|
| **Abstract evaluation** | Type inference | `primitive.def_abstract_eval()` |
| **JVP** | Forward-mode AD | `ad.primitive_jvps[primitive]` |
| **Transpose** | Reverse-mode AD | `ad.primitive_transposes[primitive]` |
| **Batching** | vmap support | `batching.primitive_batchers[primitive]` |
| **MLIR lowering** | Code generation | `mlir.register_lowering()` |

**Sources:** [jax/_src/interpreters/ad.py:29-42](), [jax/_src/interpreters/batching.py:28-31](), [jax/_src/interpreters/mlir.py:1-56]()

### Example: Custom Primitive

From the test files, we can see custom primitive registration:

```
prim_non_existent_custom_call.def_abstract_eval(lambda x_aval: x_aval)
mlir.register_lowering(prim_non_existent_custom_call, lowering_fn)
batching.primitive_batchers[prim_non_existent_custom_call] = batch_fn
```

This shows the minimal requirements: abstract evaluation, lowering, and batching rules.

**Sources:** [tests/lax_control_flow_test.py:119-128]()

---

## Tracing Mechanism

Tracing is the process by which JAX captures Python function behavior into Jaxpr IR. This mechanism is central to all JAX transformations.

### Tracing Flow

```mermaid
graph TB
    START["Python Function<br/>f(x, y)"]
    
    WRAP["Wrap with<br/>lu.WrappedFun"]
    TRACE_INIT["Initialize JaxprTrace"]
    CREATE_TRACERS["Create JaxprTracer<br/>for inputs"]
    
    EXECUTE["Execute function<br/>with tracers"]
    RECORD["Record operations<br/>as JaxprEqn"]
    BUILD["Build Jaxpr from<br/>recorded equations"]
    
    RESULT["Return:<br/>ClosedJaxpr + output tracers"]
    
    START --> WRAP
    WRAP --> TRACE_INIT
    TRACE_INIT --> CREATE_TRACERS
    CREATE_TRACERS --> EXECUTE
    EXECUTE --> RECORD
    RECORD --> BUILD
    BUILD --> RESULT
    
    style START fill:#e1f5ff,stroke:#333,stroke-width:2px
    style RECORD fill:#ffe1e1,stroke:#333,stroke-width:2px
    style RESULT fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Sources:** [jax/_src/interpreters/partial_eval.py:113-267]()

### Trace Context Management

JAX maintains a trace stack to handle nested transformations:

```mermaid
graph LR
    STACK["Trace Stack"]
    
    TOP["Current Trace<br/>(e.g., JaxprTrace)"]
    PARENT["Parent Trace<br/>(e.g., EvalTrace)"]
    ROOT["Root Trace<br/>(EvalTrace)"]
    
    STACK --> TOP
    TOP --> PARENT
    PARENT --> ROOT
    
    OPERATION["Operation:<br/>x + y"]
    
    OPERATION -->|finds top trace| TOP
    TOP -->|processes with| HANDLER["Trace-specific handler"]
    
    style STACK fill:#e1f5ff,stroke:#333,stroke-width:2px
    style TOP fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [jax/core.py:69-72](), [jax/_src/interpreters/partial_eval.py:113-119]()

### Key Tracing Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `trace_to_jaxpr_dynamic` | Trace function to Jaxpr with unknown inputs | [jax/_src/interpreters/partial_eval.py:18-32]() |
| `trace_to_jaxpr_nounits` | Trace without unit-typed values | [jax/_src/interpreters/partial_eval.py:18-32]() |
| `new_arg()` | Create tracer for function input | [jax/_src/interpreters/partial_eval.py:144-154]() |
| `process_primitive()` | Handle primitive operation on tracers | [jax/_src/interpreters/partial_eval.py:174-211]() |

### Partial Evaluation

During tracing, JAX performs partial evaluation to distinguish known (constant) values from unknown (varying) values:

```mermaid
graph TB
    INPUT["Inputs"]
    
    KNOWN["Known Values<br/>(constants, literals)"]
    UNKNOWN["Unknown Values<br/>(depend on inputs)"]
    
    INPUT --> PARTITION["Partition into<br/>known/unknown"]
    PARTITION --> KNOWN
    PARTITION --> UNKNOWN
    
    KNOWN --> EVAL_NOW["Evaluate immediately<br/>(constant folding)"]
    UNKNOWN --> STAGE["Stage into Jaxpr<br/>(create JaxprEqn)"]
    
    EVAL_NOW --> RESULT["Concrete outputs"]
    STAGE --> RESULT2["Jaxpr IR"]
    
    style PARTITION fill:#e1f5ff,stroke:#333,stroke-width:2px
    style STAGE fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [jax/_src/interpreters/partial_eval.py:65-106](), [jax/_src/interpreters/partial_eval.py:182-211]()

---

## Tracer Type Errors

JAX raises `UnexpectedTracerError` when tracers leak outside their intended scope:

```python
# Causes error: tracer escapes jit boundary
@jit
def f(x):
  global escaped
  escaped = x  # Error: can't leak tracer
  return x + 1
```

This error occurs because tracers are tied to a specific trace context and cannot be used outside it.

**Sources:** [tests/api_test.py:68-69](), [jax/_src/core.py:1-96]()

---

## Integration with Transformations

The core abstractions enable JAX's transformation system:

```mermaid
graph TB
    ABSTRACTIONS["Core Abstractions<br/>Tracer, AbstractValue, Jaxpr, Primitive"]
    
    JIT["jit<br/>Compilation"]
    GRAD["grad<br/>Differentiation"]
    VMAP["vmap<br/>Vectorization"]
    PMAP["pmap<br/>Parallelization"]
    
    ABSTRACTIONS --> JIT
    ABSTRACTIONS --> GRAD
    ABSTRACTIONS --> VMAP
    ABSTRACTIONS --> PMAP
    
    JIT --> JAXPR_TRACE["Uses JaxprTrace<br/>to build IR"]
    GRAD --> AD_TRACE["Uses JVPTrace<br/>for derivatives"]
    VMAP --> BATCH_TRACE["Uses BatchTrace<br/>for batching"]
    PMAP --> PARALLEL["Uses sharding<br/>annotations"]
    
    style ABSTRACTIONS fill:#e1f5ff,stroke:#333,stroke-width:3px
```

For details on how these transformations work, see [Program Transformation System](#2.4).

**Sources:** [jax/_src/interpreters/partial_eval.py:1-290](), [jax/_src/interpreters/ad.py:1-193](), [jax/_src/interpreters/batching.py:1-224]()

---

## Summary Table

| Abstraction | Purpose | Key Types | Primary Files |
|-------------|---------|-----------|---------------|
| **Tracer** | Track operations during transformation | `Tracer`, `JaxprTracer`, `JVPTracer`, `BatchTracer` | [jax/core.py:36](), [jax/_src/interpreters/partial_eval.py:113-211]() |
| **Abstract Value** | Type-level representation | `AbstractValue`, `ShapedArray`, `AbstractToken` | [jax/core.py:20]() |
| **Jaxpr** | Intermediate representation | `Jaxpr`, `ClosedJaxpr`, `JaxprEqn` | [jax/_src/interpreters/partial_eval.py:40-56]() |
| **Primitive** | Atomic operation | `Primitive`, `CallPrimitive` | [jax/core.py:22]() |
| **Trace** | Manages tracing process | `Trace`, `JaxprTrace`, `JVPTrace` | [jax/core.py:36](), [jax/_src/interpreters/partial_eval.py:113-267]() |

---

# Page: LAX Primitives

# LAX Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/jax.lax.rst](docs/jax.lax.rst)
- [jax/_src/lax/convolution.py](jax/_src/lax/convolution.py)
- [jax/_src/lax/lax.py](jax/_src/lax/lax.py)
- [jax/_src/lax/slicing.py](jax/_src/lax/slicing.py)
- [jax/_src/lax/windowed_reductions.py](jax/_src/lax/windowed_reductions.py)
- [jax/experimental/jet.py](jax/experimental/jet.py)
- [jax/lax/__init__.py](jax/lax/__init__.py)
- [tests/jet_test.py](tests/jet_test.py)
- [tests/lax_autodiff_test.py](tests/lax_autodiff_test.py)
- [tests/lax_test.py](tests/lax_test.py)
- [tests/lax_vmap_test.py](tests/lax_vmap_test.py)

</details>



## Purpose and Scope

This document describes the `jax.lax` primitive operations layer, which provides the foundational operations that all higher-level APIs in JAX compile down to. LAX primitives serve as the atomic building blocks for JAX's computation model, sitting between user-facing APIs (like `jax.numpy`) and the intermediate representation (Jaxpr).

For information about how these primitives are traced into Jaxpr, see [Core Abstractions and Tracing](#2.1). For details on how primitives are lowered and compiled, see [Compilation Pipeline](#2.3) and [XLA Compiler Integration](#2.4).

---

## Overview

LAX primitives are the fundamental operations in JAX's computational model. Every JAX computation, regardless of which high-level API is used, eventually compiles down to a composition of LAX primitives. These primitives are:

- **Atomic**: Each primitive represents a single, indivisible operation
- **Transformable**: Each primitive defines how it behaves under transformations (JIT, grad, vmap)
- **Lowerable**: Each primitive knows how to lower to StableHLO/XLA operations
- **Typed**: Each primitive has abstract evaluation rules for shape and dtype inference

The relationship between user APIs and primitives:

```mermaid
graph TD
    UserCode["User Code<br/>(jax.numpy, jax.scipy)"]
    LAXFunctions["LAX Functions<br/>(lax.add, lax.dot)"]
    Primitives["LAX Primitives<br/>(add_p, dot_general_p)"]
    Jaxpr["Jaxpr IR"]
    
    UserCode --> LAXFunctions
    LAXFunctions --> Primitives
    Primitives --> Jaxpr
    
    style Primitives fill:#fff4e1
```

Sources: [jax/_src/lax/lax.py:1-100](), [jax/lax/__init__.py:1-50]()

---

## Primitive Architecture

### Core Primitive Class

All LAX primitives are instances of `core.Primitive`, defined in the JAX core. A primitive object encapsulates:

1. **Name**: A string identifier (e.g., `"add"`, `"dot_general"`)
2. **Multiple results flag**: Whether the primitive returns multiple values
3. **Transformation rules**: Methods for abstract evaluation, batching, AD, etc.

```mermaid
graph TB
    Primitive["core.Primitive<br/>Base Class"]
    
    PrimInstance1["add_p"]
    PrimInstance2["dot_general_p"]
    PrimInstance3["conv_general_dilated_p"]
    
    AbstractEval["Abstract Evaluation"]
    Batching["Batching Rule"]
    JVP["JVP Rule"]
    Transpose["Transpose Rule"]
    MLIR["MLIR Lowering"]
    
    Primitive --> PrimInstance1
    Primitive --> PrimInstance2
    Primitive --> PrimInstance3
    
    PrimInstance1 --> AbstractEval
    PrimInstance1 --> Batching
    PrimInstance1 --> JVP
    PrimInstance1 --> Transpose
    PrimInstance1 --> MLIR
    
    style Primitive fill:#e1f5ff
    style AbstractEval fill:#fff4e1
    style Batching fill:#fff4e1
    style JVP fill:#fff4e1
    style Transpose fill:#fff4e1
    style MLIR fill:#fff4e1
```

Sources: [jax/_src/lax/lax.py:49-50](), [jax/_src/core.py]()

### User-Facing Functions vs Primitives

LAX provides two layers:

1. **User-facing functions**: Python functions that validate inputs and call `bind()`
2. **Primitive objects**: The actual primitive instances with transformation rules

**Example: The `neg` operation**

| Component | Code Entity | Location |
|-----------|-------------|----------|
| User function | `lax.neg(x)` | [jax/_src/lax/lax.py:247-264]() |
| Primitive object | `neg_p` | [jax/_src/lax/lax.py:~3900]() |
| Binding call | `neg_p.bind(x)` | [jax/_src/lax/lax.py:264]() |
| StableHLO op | `stablehlo.negate` | Documented in function docstring |

Sources: [jax/_src/lax/lax.py:247-264](), [jax/_src/lax/lax.py:3900-4000]()

---

## Categories of Primitives

LAX primitives are organized into several functional categories:

### Elementwise Unary Operations

Operations that apply element-wise to a single input array.

```mermaid
graph LR
    subgraph "Arithmetic"
        neg_p["neg_p"]
        abs_p["abs_p"]
        sign_p["sign_p"]
    end
    
    subgraph "Transcendental"
        exp_p["exp_p"]
        log_p["log_p"]
        sin_p["sin_p"]
        cos_p["cos_p"]
        tanh_p["tanh_p"]
    end
    
    subgraph "Rounding"
        floor_p["floor_p"]
        ceil_p["ceil_p"]
        round_p["round_p"]
    end
    
    subgraph "Special"
        sqrt_p["sqrt_p"]
        rsqrt_p["rsqrt_p"]
        cbrt_p["cbrt_p"]
    end
```

**Key primitives:**
- Mathematical: `neg_p`, `abs_p`, `sign_p`, `reciprocal_p`
- Exponential/Logarithmic: `exp_p`, `exp2_p`, `expm1_p`, `log_p`, `log1p_p`
- Trigonometric: `sin_p`, `cos_p`, `tan_p`, `asin_p`, `acos_p`, `atan_p`
- Hyperbolic: `sinh_p`, `cosh_p`, `tanh_p`, `asinh_p`, `acosh_p`, `atanh_p`
- Rounding: `floor_p`, `ceil_p`, `round_p`
- Power/Root: `sqrt_p`, `rsqrt_p`, `cbrt_p`
- Special: `erf_p`, `erfc_p`, `lgamma_p`, `digamma_p`, `bessel_i0e_p`

Sources: [jax/_src/lax/lax.py:247-990](), [jax/_src/lax/special.py]()

### Elementwise Binary Operations

Operations combining two input arrays element-wise.

| Category | Primitives | StableHLO Mapping |
|----------|-----------|-------------------|
| Arithmetic | `add_p`, `sub_p`, `mul_p`, `div_p`, `rem_p` | `stablehlo.add`, etc. |
| Comparison | `eq_p`, `ne_p`, `lt_p`, `le_p`, `gt_p`, `ge_p` | `stablehlo.compare` |
| Bitwise | `and_p`, `or_p`, `xor_p`, `not_p` | `stablehlo.and`, etc. |
| Power | `pow_p`, `integer_pow_p` | `stablehlo.pow` |
| Min/Max | `min_p`, `max_p` | `stablehlo.minimum`, `stablehlo.maximum` |
| Complex | `complex_p`, `atan2_p` | `stablehlo.complex`, `stablehlo.atan2` |

Sources: [jax/_src/lax/lax.py:1150-2000]()

### Shape Manipulation Primitives

Operations that change array shape or layout without changing data.

```mermaid
graph TB
    subgraph "Core Shape Ops"
        reshape_p["reshape_p"]
        transpose_p["transpose_p"]
        broadcast_in_dim_p["broadcast_in_dim_p"]
        squeeze_p["squeeze_p"]
    end
    
    subgraph "Indexing Ops"
        slice_p["slice_p"]
        dynamic_slice_p["dynamic_slice_p"]
        gather_p["gather_p"]
        dynamic_update_slice_p["dynamic_update_slice_p"]
        scatter_p["scatter_p"]
    end
    
    subgraph "Concatenation"
        concatenate_p["concatenate_p"]
        split_p["split_p"]
    end
```

**Key operations:**
- **Reshape/Transpose**: `reshape_p`, `transpose_p`, `squeeze_p`, `expand_dims`
- **Broadcasting**: `broadcast_p`, `broadcast_in_dim_p`, `broadcasted_iota`
- **Slicing**: `slice_p`, `dynamic_slice_p`, `slice_in_dim`
- **Updating**: `dynamic_update_slice_p`, `scatter_p`, `scatter_add_p`
- **Gathering**: `gather_p`, `index_take`, `index_in_dim`
- **Concatenation**: `concatenate_p`, `split_p`

Sources: [jax/_src/lax/lax.py:2500-3500](), [jax/_src/lax/slicing.py:1-400]()

### Reduction Primitives

Operations that reduce arrays along specified dimensions.

| Primitive | Operation | Identity |
|-----------|-----------|----------|
| `reduce_sum_p` | Sum reduction | 0 |
| `reduce_prod_p` | Product reduction | 1 |
| `reduce_max_p` | Maximum reduction | -∞ |
| `reduce_min_p` | Minimum reduction | +∞ |
| `reduce_and_p` | Logical AND | True |
| `reduce_or_p` | Logical OR | False |
| `reduce_xor_p` | Logical XOR | False |
| `reduce_p` | Custom reduction | User-defined |

Reduction primitives also power higher-level operations:
- **Windowed reductions**: `reduce_window_p`, `reduce_window_sum_p`, `reduce_window_max_p`
- **Cumulative operations**: `cumsum_p`, `cumprod_p`, `cummax_p`, `cummin_p`

Sources: [jax/_src/lax/lax.py:1000-1500](), [jax/_src/lax/windowed_reductions.py:100-300]()

### Linear Algebra Primitives

High-level operations for linear algebra.

```mermaid
graph LR
    dot_p["dot_p<br/>(deprecated)"]
    dot_general_p["dot_general_p<br/>(general matrix multiply)"]
    conv_general_dilated_p["conv_general_dilated_p<br/>(n-d convolution)"]
    
    dot_p -.-> dot_general_p
    
    subgraph "Precision Control"
        Precision["Precision enum:<br/>DEFAULT/HIGH/HIGHEST"]
    end
    
    subgraph "Dimension Numbers"
        DotDims["DotDimensionNumbers<br/>(contracting/batch dims)"]
        ConvDims["ConvDimensionNumbers<br/>(spatial/feature dims)"]
    end
    
    dot_general_p --> Precision
    dot_general_p --> DotDims
    conv_general_dilated_p --> Precision
    conv_general_dilated_p --> ConvDims
```

**Key primitives:**
- `dot_general_p`: General matrix multiplication with batching
- `conv_general_dilated_p`: General n-dimensional convolution
- Additional linalg operations in `jax.lax.linalg`: `cholesky`, `qr`, `svd`, `eig`, `eigh`

Sources: [jax/_src/lax/lax.py:700-1000](), [jax/_src/lax/convolution.py:61-189]()

### Parallel/Collective Primitives

Operations for multi-device computation, used within `pmap` and `shard_map`.

```mermaid
graph TB
    subgraph "All-Reduce"
        psum_p["psum_p"]
        pmax_p["pmax_p"]
        pmin_p["pmin_p"]
    end
    
    subgraph "All-Gather"
        all_gather_p["all_gather_p"]
        all_to_all_p["all_to_all_p"]
    end
    
    subgraph "Permutation"
        ppermute_p["ppermute_p"]
        psend_p["psend_p"]
        precv_p["precv_p"]
    end
    
    subgraph "Utility"
        axis_index_p["axis_index_p"]
        axis_size_p["axis_size_p"]
    end
```

**Key operations:**
- **Reductions**: `psum_p` (all-reduce sum), `pmax_p`, `pmin_p`
- **Scatter/Gather**: `all_gather_p`, `psum_scatter`, `all_to_all_p`
- **Communication**: `ppermute_p`, `psend_p`, `precv_p`
- **Metadata**: `axis_index_p`, `axis_size_p`

Sources: [jax/_src/lax/parallel.py:50-500]()

---

## Primitive Definition Pattern

### Structure of a Primitive

Each LAX primitive follows a standard pattern:

```mermaid
graph TB
    UserFunction["User Function<br/>def neg(x): ...."]
    PrimitiveObject["Primitive Object<br/>neg_p = Primitive('neg')"]
    
    UserFunction -->|"calls bind()"| PrimitiveObject
    
    subgraph "Transformation Rules"
        Abstract["Abstract Eval<br/>_neg_abstract_eval"]
        Batch["Batching Rule<br/>_neg_batching_rule"]
        JVP["JVP Rule<br/>_neg_jvp"]
        Transpose["Transpose Rule<br/>_neg_transpose"]
    end
    
    subgraph "Lowering"
        MLIRLower["MLIR Lowering<br/>_neg_lowering"]
        HLOOp["stablehlo.negate"]
    end
    
    PrimitiveObject --> Abstract
    PrimitiveObject --> Batch
    PrimitiveObject --> JVP
    PrimitiveObject --> Transpose
    PrimitiveObject --> MLIRLower
    MLIRLower --> HLOOp
```

Sources: [jax/_src/lax/lax.py:247-264](), [jax/_src/lax/lax.py:3900-4100]()

### Example: The `add` Primitive

**1. User-facing function** (with type hints and documentation):
```python
# Location: jax/_src/lax/lax.py:~1200
def add(x: ArrayLike, y: ArrayLike) -> Array:
  """Elementwise addition: x + y"""
  return add_p.bind(x, y)
```

**2. Primitive object creation**:
```python
# Location: jax/_src/lax/lax.py:~4000
add_p = standard_primitive(
    shape_rule=_nary_broadcast_shape_rule,
    dtype_rule=_nary_dtype_rule,
    name='add')
```

**3. Abstract evaluation** (determines output shape/dtype):
- Handled by `_nary_broadcast_shape_rule` - broadcasts input shapes
- Handled by `_nary_dtype_rule` - determines output dtype

**4. Batching rule** (for `vmap`):
```python
# Registered via batching.defvectorized
# Vectorizes over batch dimensions automatically
```

**5. AD rules** (for `grad`):
```python
# JVP: d(x + y) = dx + dy
ad.defbilinear(add_p, add, add)

# Transpose: cotangent flows to both inputs
```

**6. MLIR lowering**:
```python
# Location: jax/_src/interpreters/mlir.py
# Lowers to: stablehlo.add
mlir.register_lowering(add_p, _add_lowering)
```

Sources: [jax/_src/lax/lax.py:1150-1250](), [jax/_src/lax/lax.py:3900-4200]()

### Registration Mechanisms

Primitives register their transformation rules through various mechanisms:

| Rule Type | Registration Method | Module |
|-----------|-------------------|---------|
| Abstract evaluation | `primitive.def_impl()`, `primitive.def_abstract_eval()` | `jax._src.core` |
| Batching | `batching.primitive_batchers[p]` | `jax._src.interpreters.batching` |
| JVP | `ad.primitive_jvps[p]` | `jax._src.interpreters.ad` |
| Transpose | `ad.primitive_transposes[p]` | `jax._src.interpreters.ad` |
| MLIR lowering | `mlir.register_lowering()` | `jax._src.interpreters.mlir` |

Sources: [jax/_src/lax/lax.py:3800-4500]()

---

## Integration with Transformations

### Tracing and Binding

When a primitive is called, it participates in JAX's tracing system:

```mermaid
graph LR
    Call["lax.add(x, y)"]
    Bind["add_p.bind(x, y)"]
    Check["Check if inputs<br/>are Tracers"]
    
    Traced["Yes: Record in Jaxpr"]
    Concrete["No: Execute directly"]
    
    Call --> Bind
    Bind --> Check
    Check -->|"isinstance(x, Tracer)"| Traced
    Check -->|"concrete values"| Concrete
    
    Traced --> AbstractEval["Abstract Evaluation"]
    Concrete --> DirectExec["Direct Execution"]
    
    style Check fill:#fff4e1
```

**Concrete execution**: If inputs are concrete (not Tracers), primitives can execute directly using their `impl` rule.

**Traced execution**: If inputs are Tracers, the primitive records its application in the Jaxpr being built.

Sources: [jax/_src/core.py](), [jax/_src/lax/lax.py:100-200]()

### Transformation Rules

Each transformation interprets primitives differently:

**JIT Compilation (`@jax.jit`)**
- Traces the function to build a Jaxpr
- Primitives record their applications in the Jaxpr
- Jaxpr is lowered to StableHLO, then compiled by XLA

**Automatic Differentiation (`jax.grad`)**
- **Forward-mode (JVP)**: Each primitive defines how to compute `d(f(x))` given `dx`
- **Reverse-mode (VJP)**: Each primitive defines how to compute cotangents (transpose rule)

**Vectorization (`jax.vmap`)**
- Each primitive defines a batching rule
- Batching rule specifies how to handle an extra batch dimension
- Example: `add` with batch dims `(0, 0)` → output has batch dim `0`

**Example transformation rules for `add_p`:**

| Transformation | Rule | Behavior |
|----------------|------|----------|
| Abstract eval | Shape: broadcast, Dtype: promotion | `add(f32[3,1], f32[1,4]) → f32[3,4]` |
| JVP | `jvp(add)(x, y, dx, dy) = (x+y, dx+dy)` | Linear in both arguments |
| Transpose | `transpose(add, ct) = (ct, ct)` | Cotangent flows to both inputs |
| Batching | Broadcast batch dims | `vmap(add)(x[B,N], y[B,N]) → z[B,N]` |

Sources: [jax/_src/lax/lax.py:4000-4200](), [jax/_src/interpreters/ad.py](), [jax/_src/interpreters/batching.py]()

---

## Lowering to StableHLO

### MLIR Lowering Process

LAX primitives lower to StableHLO operations through MLIR:

```mermaid
graph TB
    Jaxpr["Jaxpr<br/>(LAX primitives)"]
    MLIRLower["MLIR Lowering"]
    StableHLO["StableHLO Ops"]
    XLA["XLA Compilation"]
    
    Jaxpr --> MLIRLower
    
    subgraph "Lowering Registry"
        LowerFunc["mlir.register_lowering<br/>(primitive, lowering_fn)"]
    end
    
    MLIRLower --> LowerFunc
    LowerFunc --> StableHLO
    
    subgraph "StableHLO Operations"
        HLOAdd["stablehlo.add"]
        HLODot["stablehlo.dot_general"]
        HLOConv["stablehlo.convolution"]
        HLOReduce["stablehlo.reduce"]
    end
    
    StableHLO --> HLOAdd
    StableHLO --> HLODot
    StableHLO --> HLOConv
    StableHLO --> HLOReduce
    
    StableHLO --> XLA
```

Sources: [jax/_src/interpreters/mlir.py](), [jax/_src/lax/lax.py:4500-5000]()

### Mapping Table: Common Primitives to StableHLO

| LAX Primitive | StableHLO Operation | Notes |
|---------------|-------------------|-------|
| `neg_p` | `stablehlo.negate` | Direct 1:1 mapping |
| `add_p` | `stablehlo.add` | Direct 1:1 mapping |
| `mul_p` | `stablehlo.multiply` | Direct 1:1 mapping |
| `div_p` | `stablehlo.divide` | Direct 1:1 mapping |
| `sin_p` | `stablehlo.sine` | Direct for reals, composed for complex |
| `exp_p` | `stablehlo.exponential` | Direct 1:1 mapping |
| `log_p` | `stablehlo.log` | Direct 1:1 mapping |
| `dot_general_p` | `stablehlo.dot_general` | Direct 1:1 mapping |
| `conv_general_dilated_p` | `stablehlo.convolution` | Direct 1:1 mapping |
| `reduce_sum_p` | `stablehlo.reduce` | With add combiner |
| `slice_p` | `stablehlo.slice` | Direct 1:1 mapping |
| `dynamic_slice_p` | `stablehlo.dynamic_slice` | Direct 1:1 mapping |
| `gather_p` | `stablehlo.gather` | Complex dimension mapping |
| `scatter_p` | `stablehlo.scatter` | Complex dimension mapping |

Sources: [jax/_src/lax/lax.py:4500-6000](), [jax/_src/interpreters/mlir.py]()

### Complex Lowerings

Some primitives require more complex lowering:

**`broadcast_in_dim_p`**: May lower to `stablehlo.broadcast_in_dim` or `stablehlo.reshape` depending on parameters.

**`reduce_p`**: Lowers to `stablehlo.reduce` with a custom reduction function (another MLIR region).

**`while_p`**: Lowers to `stablehlo.while` with condition and body as separate MLIR regions.

**`scan_p`**: May lower to `stablehlo.while` or be unrolled depending on scan length and compilation flags.

Sources: [jax/_src/lax/lax.py:5000-6000](), [jax/_src/lax/control_flow.py]()

---

## Primitive Categories in Code

### File Organization

The LAX primitive layer is organized across multiple files:

```mermaid
graph TB
    subgraph "Core Operations"
        lax_py["jax/_src/lax/lax.py<br/>Elementwise, shape, reductions"]
    end
    
    subgraph "Specialized Operations"
        slicing_py["jax/_src/lax/slicing.py<br/>slice, gather, scatter"]
        convolution_py["jax/_src/lax/convolution.py<br/>convolution operations"]
        windowed_py["jax/_src/lax/windowed_reductions.py<br/>reduce_window, pooling"]
        parallel_py["jax/_src/lax/parallel.py<br/>psum, all_gather, etc."]
        control_flow_py["jax/_src/lax/control_flow.py<br/>cond, while, scan"]
        fft_py["jax/_src/lax/fft.py<br/>FFT operations"]
        special_py["jax/_src/lax/special.py<br/>Special functions"]
    end
    
    subgraph "Public API"
        init_py["jax/lax/__init__.py<br/>Public exports"]
    end
    
    lax_py --> init_py
    slicing_py --> init_py
    convolution_py --> init_py
    windowed_py --> init_py
    parallel_py --> init_py
    control_flow_py --> init_py
    fft_py --> init_py
    special_py --> init_py
    
    style lax_py fill:#e1f5ff
```

Sources: [jax/_src/lax/](), [jax/lax/__init__.py:1-430]()

### Utility Functions

The LAX module also provides utilities for primitive definition:

| Utility | Purpose | Location |
|---------|---------|----------|
| `standard_primitive()` | Creates primitive with standard rules | [jax/_src/lax/utils.py]() |
| `standard_unop()` | Helper for unary operations | [jax/_src/lax/lax.py:~4000]() |
| `standard_binop()` | Helper for binary operations | [jax/_src/lax/lax.py:~4100]() |
| `standard_naryop()` | Helper for n-ary operations | [jax/_src/lax/lax.py:~4200]() |
| `_nary_broadcast_shape_rule()` | Broadcasting shape rule | [jax/_src/lax/lax.py:~3800]() |
| `_reduction_jaxpr()` | Build Jaxpr for reduction | [jax/_src/lax/lax.py:~1500]() |

Sources: [jax/_src/lax/lax.py:3700-4500](), [jax/_src/lax/utils.py]()

---

## Testing Primitives

### Test Organization

LAX primitives are extensively tested in `tests/lax_test.py`:

```mermaid
graph LR
    subgraph "Test Categories"
        OpTests["testOp<br/>Basic operation tests"]
        NumPyTests["testOpAgainstNumpy<br/>Numerical correctness"]
        GradTests["Gradient tests<br/>check_grads()"]
        VmapTests["vmap tests<br/>batching correctness"]
    end
    
    subgraph "Test Data"
        TestUtil["lax_test_util<br/>Operation metadata"]
        Records["OpRecord objects<br/>(op, dtypes, nargs)"]
    end
    
    TestUtil --> Records
    Records --> OpTests
    Records --> NumPyTests
```

**Test structure:**
1. `LaxTest.testOp`: Tests compilation and execution of each primitive
2. `LaxTest.testOpAgainstNumpy`: Compares results against NumPy/reference implementation
3. Gradient tests: Verify JVP and VJP rules using `jtu.check_grads()`
4. Batching tests: Verify vmap behavior

Sources: [tests/lax_test.py:90-150](), [jax/_src/internal_test_util/lax_test_util.py]()

---

## Summary

LAX primitives form the foundational layer of JAX's computation model:

- **Atomic operations** that all JAX code compiles to
- **Transformation-aware** with explicit JVP, transpose, and batching rules
- **Directly mapped** to StableHLO operations for XLA compilation
- **Organized by category** (elementwise, reductions, linear algebra, etc.)
- **Extensible** through the primitive definition pattern

The primitive layer enables JAX's key features:
- JIT compilation through Jaxpr tracing
- Automatic differentiation through AD rules
- Vectorization through batching rules
- Multi-device execution through sharding and parallel primitives

For details on how primitives are traced and used in the compilation pipeline, see [Core Abstractions and Tracing](#2.1) and [Compilation Pipeline](#2.3).

Sources: [jax/_src/lax/lax.py:1-6000](), [jax/lax/__init__.py:1-430](), [docs/jax.lax.rst:1-306]()

---

# Page: Compilation Pipeline

# MLIR Lowering and XLA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/_src/ad_checkpoint.py](jax/_src/ad_checkpoint.py)
- [jax/_src/api.py](jax/_src/api.py)
- [jax/_src/array.py](jax/_src/array.py)
- [jax/_src/core.py](jax/_src/core.py)
- [jax/_src/custom_derivatives.py](jax/_src/custom_derivatives.py)
- [jax/_src/dispatch.py](jax/_src/dispatch.py)
- [jax/_src/interpreters/ad.py](jax/_src/interpreters/ad.py)
- [jax/_src/interpreters/mlir.py](jax/_src/interpreters/mlir.py)
- [jax/_src/interpreters/partial_eval.py](jax/_src/interpreters/partial_eval.py)
- [jax/_src/interpreters/pxla.py](jax/_src/interpreters/pxla.py)
- [jax/_src/mesh.py](jax/_src/mesh.py)
- [jax/_src/pjit.py](jax/_src/pjit.py)
- [jax/_src/sharding.py](jax/_src/sharding.py)
- [jax/_src/sharding_impls.py](jax/_src/sharding_impls.py)
- [jax/_src/stages.py](jax/_src/stages.py)
- [jax/_src/test_util.py](jax/_src/test_util.py)
- [jax/core.py](jax/core.py)
- [jax/experimental/pjit.py](jax/experimental/pjit.py)
- [jax/interpreters/ad.py](jax/interpreters/ad.py)
- [jax/interpreters/batching.py](jax/interpreters/batching.py)
- [jax/interpreters/mlir.py](jax/interpreters/mlir.py)
- [jax/interpreters/partial_eval.py](jax/interpreters/partial_eval.py)
- [jax/interpreters/pxla.py](jax/interpreters/pxla.py)
- [jax/interpreters/xla.py](jax/interpreters/xla.py)
- [tests/api_test.py](tests/api_test.py)
- [tests/array_test.py](tests/array_test.py)
- [tests/core_test.py](tests/core_test.py)
- [tests/pickle_test.py](tests/pickle_test.py)
- [tests/pjit_test.py](tests/pjit_test.py)
- [tests/pmap_test.py](tests/pmap_test.py)

</details>



## Purpose and Scope

This document describes how JAX converts its intermediate representation (Jaxpr) to MLIR/StableHLO and compiles it via the XLA compiler. This is the bridge between JAX's Python-level transformations and hardware execution.

For information about Jaxpr creation and the transformation system, see [Core Abstractions](#2.1) and [Program Transformation System](#2.4). For information about hardware backends and execution, see [Backend Infrastructure](#7).

---

## Architecture Overview

JAX's compilation pipeline converts traced Python functions into hardware-executable binaries through several stages. The MLIR lowering phase is the critical bridge that translates JAX's high-level Jaxpr representation into MLIR's StableHLO dialect, which XLA can then compile to optimized machine code.

### Compilation Pipeline Flow

```mermaid
graph TB
    subgraph "User Code"
        A["Python Function"]
    end
    
    subgraph "Tracing & Transformation"
        B["jax.jit wrapper"]
        C["Trace to Jaxpr"]
        D["Apply Transformations<br/>(grad, vmap, etc)"]
    end
    
    subgraph "MLIR Lowering"
        E["lower_jaxpr_to_module"]
        F["LoweringRuleContext"]
        G["Emit StableHLO Ops"]
        H["Add Sharding Annotations"]
    end
    
    subgraph "XLA Compilation"
        I["XLA Optimizer"]
        J["Backend Code Generation"]
        K["MeshExecutable"]
    end
    
    subgraph "Execution"
        L["Device Buffers"]
        M["Run on Hardware"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```

**Sources**: [jax/_src/interpreters/mlir.py:1-100](), [jax/_src/pjit.py:135-183](), [jax/_src/dispatch.py:85-96]()

---

## Jaxpr to MLIR Translation

The `mlir.py` module implements the core lowering logic that converts Jaxpr equations into MLIR operations. Each Jaxpr equation becomes one or more MLIR operations in the StableHLO dialect.

### Core Lowering Components

```mermaid
graph TB
    subgraph "Input: Jaxpr"
        J1["ClosedJaxpr"]
        J2["Jaxpr.eqns<br/>(JaxprEqn list)"]
        J3["Jaxpr.invars<br/>Jaxpr.outvars"]
    end
    
    subgraph "Lowering Context"
        MC["ModuleContext"]
        LRC["LoweringRuleContext"]
        SI["ShapePolyLoweringState"]
    end
    
    subgraph "Type System"
        AT["aval_to_ir_type"]
        DT["dtype_to_ir_type"]
        IT["ir.RankedTensorType"]
    end
    
    subgraph "Lowering Execution"
        L1["lower_jaxpr_to_module"]
        L2["jaxpr_subcomp"]
        L3["per-primitive lowering rules"]
    end
    
    subgraph "Output: MLIR Module"
        M1["ir.Module"]
        M2["func.FuncOp"]
        M3["hlo operations"]
    end
    
    J1 --> L1
    J2 --> L2
    J3 --> L2
    
    MC --> L1
    LRC --> L3
    SI --> L2
    
    AT --> DT
    DT --> IT
    IT --> M3
    
    L1 --> M1
    L1 --> M2
    L2 --> L3
    L3 --> M3
```

**Sources**: [jax/_src/interpreters/mlir.py:200-218](), [jax/_src/interpreters/mlir.py:800-1200]()

### Key Classes and Functions

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `lower_jaxpr_to_module` | Main entry point for lowering a closed Jaxpr to an MLIR module | [jax/_src/interpreters/mlir.py:1500-1800]() |
| `LoweringRuleContext` | Context object passed to primitive lowering rules containing IR builder, block arguments, etc | [jax/_src/interpreters/mlir.py:600-800]() |
| `ModuleContext` | Global context for the module being constructed, tracks tokens, platform, etc | [jax/_src/interpreters/mlir.py:400-600]() |
| `jaxpr_subcomp` | Lowers a Jaxpr by iterating over equations and invoking lowering rules | [jax/_src/interpreters/mlir.py:1200-1500]() |
| `aval_to_ir_type` | Converts JAX abstract values to MLIR types | [jax/_src/interpreters/mlir.py:200-218]() |
| `ir_constant` | Creates MLIR constant operations from Python values | [jax/_src/interpreters/mlir.py:235-266]() |

**Sources**: [jax/_src/interpreters/mlir.py:1-1000]()

---

## Type System Mapping

JAX's abstract values must be translated to MLIR types. This mapping is defined by handlers registered in `ir_type_handlers`.

### JAX Abstract Values to MLIR Types

```mermaid
graph LR
    subgraph "JAX Abstract Values"
        SA["ShapedArray<br/>(shape, dtype)"]
        DSA["DShapedArray<br/>(dynamic shapes)"]
        TOK["AbstractToken"]
        REF["AbstractRef"]
    end
    
    subgraph "MLIR Types"
        RT["ir.RankedTensorType"]
        DRT["Dynamic RankedTensorType"]
        HT["hlo.TokenType"]
        MT["MemRef-like types"]
    end
    
    subgraph "Dtype Mapping"
        NPD["np.dtype"]
        IRT["ir.IntegerType<br/>ir.F32Type<br/>ir.ComplexType"]
    end
    
    SA --> RT
    DSA --> DRT
    TOK --> HT
    REF --> MT
    
    SA --> NPD
    NPD --> IRT
    IRT --> RT
```

### Dtype to IR Type Mapping Table

| NumPy dtype | MLIR Type | Handler |
|-------------|-----------|---------|
| `np.bool_` | `ir.IntegerType.get_signless(1)` | Integer type, 1 bit |
| `np.int8` | `ir.IntegerType.get_signless(8)` | Signless integer, 8 bits |
| `np.int32` | `ir.IntegerType.get_signless(32)` | Signless integer, 32 bits |
| `np.float32` | `ir.F32Type.get()` | 32-bit float |
| `np.float64` | `ir.F64Type.get()` | 64-bit float |
| `np.complex64` | `ir.ComplexType.get(ir.F32Type.get())` | Complex with F32 components |
| `dtypes.bfloat16` | `ir.BF16Type.get()` | Brain float 16 |
| `dtypes.float8_e4m3fn` | `ir.Float8E4M3FNType.get()` | 8-bit float format |

**Sources**: [jax/_src/interpreters/mlir.py:141-171](), [jax/_src/interpreters/mlir.py:173-186](), [jax/_src/interpreters/mlir.py:187-197]()

### Dynamic Shape Handling

For dynamic shapes (where shape dimensions are not known at compile time), JAX creates MLIR types with dynamic dimensions:

```mermaid
graph TB
    A["DShapedArray<br/>shape=(d1, d2, 4)<br/>d1, d2 are DBIdx"]
    B["_dynamic_array_ir_types"]
    C["ir.ShapedType.get_dynamic_size()"]
    D["ir.RankedTensorType<br/>(?, ?, 4)"]
    
    A --> B
    B --> C
    C --> D
```

**Sources**: [jax/_src/interpreters/mlir.py:193-196]()

---

## Lowering Rules and Primitive Dispatch

Each JAX primitive (e.g., `add_p`, `dot_general_p`, `psum_p`) has an associated lowering rule that emits MLIR operations. These rules are registered in dictionaries and dispatched during Jaxpr lowering.

### Lowering Rule Registration

```mermaid
graph TB
    subgraph "Primitive Definition"
        P["Primitive('add_p')"]
    end
    
    subgraph "Lowering Rule"
        LR["def add_lowering(ctx, x, y):<br/>  return hlo.add(x, y)"]
    end
    
    subgraph "Registration"
        R1["register_lowering(add_p, add_lowering)"]
        R2["_lowerings dict"]
        R3["_platform_specific_lowerings"]
    end
    
    subgraph "Dispatch During Lowering"
        D1["jaxpr_subcomp iterates eqns"]
        D2["lookup rule for eqn.primitive"]
        D3["invoke rule with LoweringRuleContext"]
    end
    
    P --> LR
    LR --> R1
    R1 --> R2
    R1 --> R3
    
    R2 --> D2
    R3 --> D2
    D1 --> D2
    D2 --> D3
```

### LoweringRuleContext Structure

The `LoweringRuleContext` object is passed to every lowering rule and contains:

| Field | Type | Purpose |
|-------|------|---------|
| `module_context` | `ModuleContext` | Global module-level state (platform, name stack, etc) |
| `primitive` | `Primitive` | The primitive being lowered |
| `avals_in` | `Sequence[AbstractValue]` | Input abstract values |
| `avals_out` | `Sequence[AbstractValue]` | Output abstract values |
| `tokens_in` | `TokenSet` | Effect tokens for ordered effects |
| `tokens_out` | `TokenSet` | Effect tokens after this operation |
| `axis_size_env` | `Mapping[AxisName, ir.Value]` | Named axis sizes for batching |

**Sources**: [jax/_src/interpreters/mlir.py:600-800]()

### Example: Lowering a Simple Primitive

When lowering an equation like `c = add a b`, the process is:

1. `jaxpr_subcomp` encounters `JaxprEqn(invars=[a, b], outvars=[c], primitive=add_p)`
2. Look up lowering rule: `_lowerings[add_p]`
3. Create `LoweringRuleContext` with input/output avals
4. Invoke rule: `rule(ctx, ir_value_a, ir_value_b)`
5. Rule emits: `hlo.add(ir_value_a, ir_value_b)`
6. Return value becomes the IR representation of `c`

**Sources**: [jax/_src/interpreters/mlir.py:1200-1500]()

---

## Constant Handling

Constants in JAX are handled specially during lowering. Small constants (scalars) are embedded directly in the MLIR, while large constants (arrays) are passed as function arguments to avoid large IR modules.

### Constant Lowering Strategy

```mermaid
graph TB
    subgraph "Input Constant"
        C["Python value<br/>(np.ndarray, scalar, etc)"]
    end
    
    subgraph "Constant Classification"
        CS["Check size and type"]
        SC["Is scalar or small?"]
    end
    
    subgraph "Small Constants"
        IC["ir_constant"]
        DA["ir.DenseElementsAttr"]
        HLC["hlo.constant"]
    end
    
    subgraph "Large Constants"
        CV["Jaxpr.constvars"]
        FA["Function argument"]
        CL["const_lowering dict"]
    end
    
    C --> CS
    CS --> SC
    SC -->|Yes| IC
    SC -->|No| CV
    
    IC --> DA
    DA --> HLC
    
    CV --> FA
    FA --> CL
```

### Constant Handler Registration

JAX registers handlers for different Python types to convert them to MLIR constants:

| Type | Handler | Behavior |
|------|---------|----------|
| `np.ndarray` | `_ndarray_constant_handler` | Creates `ir.DenseElementsAttr`, handles zero-stride broadcasting |
| Python scalars (int, float) | `_python_scalar_handler` | Converts to array then to MLIR constant |
| `np.ma.MaskedArray` | `_masked_array_constant_handler` | Raises error (not supported) |
| `ShapeDtypeStruct` | `_shape_dtype_struct_constant_handler` | Raises error (no value) |

**Sources**: [jax/_src/interpreters/mlir.py:235-340]()

### Special Case: Zero-Stride Arrays

For arrays created with `np.broadcast_to` or `np.zeros`, which have zero-stride dimensions, JAX avoids creating huge literals:

```mermaid
graph LR
    A["np.array with zero strides<br/>e.g., broadcast_to([1,2], (1000, 2))"]
    B["Detect zero in strides"]
    C["Collapse array<br/>to small literal"]
    D["hlo.broadcast_in_dim<br/>expand to full size"]
    
    A --> B
    B --> C
    C --> D
```

**Sources**: [jax/_src/interpreters/mlir.py:290-323]()

---

## Sharding Annotations and SPMD

When compiling for distributed execution, sharding information must be embedded in the MLIR. JAX uses custom attributes to annotate tensors with their sharding specifications.

### Sharding Flow Through Lowering

```mermaid
graph TB
    subgraph "Input: NamedSharding"
        NS["NamedSharding<br/>(mesh, PartitionSpec)"]
        M["Mesh(devices, axis_names)"]
        PS["PartitionSpec('x', 'y')"]
    end
    
    subgraph "Conversion to OpSharding"
        TXH["_to_xla_hlo_sharding"]
        OPS["xc.HloSharding / xc.OpSharding"]
    end
    
    subgraph "MLIR Annotation"
        SA["sharding attribute"]
        CSA["custom_call with sharding"]
        FSC["func args with sharding"]
    end
    
    subgraph "Shardy Integration"
        SDY["SdyArray / SdyDim"]
        SDYA["sdy.sharding attribute"]
    end
    
    NS --> TXH
    M --> TXH
    PS --> TXH
    TXH --> OPS
    
    OPS --> SA
    SA --> CSA
    SA --> FSC
    
    NS --> SDY
    SDY --> SDYA
```

### Sharding Constraint Lowering

The `with_sharding_constraint` primitive inserts explicit sharding annotations in the MLIR:

```mermaid
graph LR
    A["with_sharding_constraint(x, sharding)"]
    B["sharding_constraint_p.bind"]
    C["Lowering rule"]
    D["hlo.custom_call<br/>@Sharding<br/>with sharding attr"]
    
    A --> B
    B --> C
    C --> D
```

When `config.use_shardy_partitioner.value` is True, JAX uses the Shardy partitioner which has a different representation:

```
sdy.sharding<@mesh, [{"x"}, {"y"}]>
```

**Sources**: [jax/_src/interpreters/mlir.py:1800-2200](), [tests/pjit_test.py:474-502]()

---

## XLA Integration

JAX depends on the XLA compiler for optimizing and compiling MLIR to hardware-specific code. The integration is managed through Bazel workspace rules.

### XLA Dependency Management

```mermaid
graph TB
    subgraph "JAX Repository"
        WS["third_party/xla/workspace.bzl"]
        REV["third_party/xla/revision.bzl"]
    end
    
    subgraph "XLA Source"
        GH["GitHub:<br/>openxla/xla"]
        TB["Tarball at specific commit"]
    end
    
    subgraph "Build System"
        BZ["Bazel workspace"]
        THA["tf_http_archive"]
    end
    
    subgraph "JAX Build"
        JL["jaxlib compilation"]
        XML["XLA MLIR infrastructure"]
        XC["XLA compiler"]
    end
    
    REV --> WS
    WS --> THA
    THA --> TB
    TB --> GH
    
    BZ --> THA
    THA --> XML
    XML --> JL
    XML --> XC
```

### XLA Version Pinning

JAX pins specific XLA versions to ensure reproducibility. The version is specified in [third_party/xla/revision.bzl:24-25]():

```python
XLA_COMMIT = "7dd7d4cc580d6bc393a6bae353150b3df86b5f8a"
XLA_SHA256 = "0adfdce3417c26a52cf744f9ae50db5734b939ae80874f7280659d7fb3cf321f"
```

The workspace rule in [third_party/xla/workspace.bzl:19-29]() fetches this specific version:

```python
def repo():
    tf_http_archive(
        name = "xla",
        sha256 = XLA_SHA256,
        type = "tar.gz",
        strip_prefix = "openxla-xla-{commit}".format(commit = XLA_COMMIT[:7]),
        urls = tf_mirror_urls("https://api.github.com/repos/openxla/xla/tarball/{commit}".format(commit = XLA_COMMIT)),
    )
```

**Sources**: [third_party/xla/workspace.bzl:1-43](), [third_party/xla/revision.bzl:1-26]()

### Compilation Process

The compilation from MLIR to executable happens in several stages:

```mermaid
graph TB
    subgraph "MLIR Module"
        MM["ir.Module<br/>(StableHLO ops)"]
    end
    
    subgraph "XLA Compilation"
        MB["module_to_bytecode"]
        XB["xla_bridge.get_backend"]
        CO["CompileOptions"]
        XE["backend.compile(mlir_module, options)"]
    end
    
    subgraph "Executable"
        ME["MeshExecutable"]
        XLA_EXE["xla_executable"]
        UEC["unsafe_call callback"]
    end
    
    subgraph "Execution"
        SH["Shard args"]
        EXEC["Execute on devices"]
        UA["Unshard results"]
    end
    
    MM --> MB
    MB --> XE
    XB --> XE
    CO --> XE
    XE --> XLA_EXE
    
    XLA_EXE --> ME
    ME --> UEC
    
    UEC --> SH
    SH --> EXEC
    EXEC --> UA
```

**Key Functions:**

| Function | Purpose | Location |
|----------|---------|----------|
| `module_to_bytecode` | Serializes MLIR module to bytes | [jax/_src/interpreters/mlir.py:2500-2550]() |
| `backend.compile` | Invokes XLA compiler on MLIR bytecode | [jax/_src/lib/xla_client]() |
| `MeshExecutable` | Wrapper around compiled XLA executable with sharding info | [jax/_src/interpreters/pxla.py:600-1200]() |

**Sources**: [jax/_src/interpreters/pxla.py:1-500](), [jax/_src/dispatch.py:1-100]()

---

## Compilation Caching

JAX aggressively caches compiled executables to avoid expensive recompilation. The cache key includes argument shapes, dtypes, static argument values, and sharding specifications.

### Cache Architecture

```mermaid
graph TB
    subgraph "Cache Key Components"
        AS["Argument shapes"]
        AD["Argument dtypes"]
        SA["Static argument values"]
        SH["Shardings"]
        PL["Platform"]
    end
    
    subgraph "Cache Lookup"
        CK["Compute cache key"]
        CC["Check cpp cache"]
        CM["Cache miss?"]
    end
    
    subgraph "On Cache Hit"
        EXE["Return cached executable"]
        FP["Setup fastpath"]
    end
    
    subgraph "On Cache Miss"
        TR["Trace function"]
        JX["Create Jaxpr"]
        LW["Lower to MLIR"]
        CP["Compile with XLA"]
        ST["Store in cache"]
    end
    
    AS --> CK
    AD --> CK
    SA --> CK
    SH --> CK
    PL --> CK
    
    CK --> CC
    CC --> CM
    CM -->|Hit| EXE
    CM -->|Miss| TR
    
    EXE --> FP
    
    TR --> JX
    JX --> LW
    LW --> CP
    CP --> ST
```

### CPP Cache Implementation

JAX uses C++ caches for performance. There are two separate caches:

1. **`_cpp_pjit_cache_fun_only`**: For `jax.jit(f)` with only the function argument
2. **`_cpp_pjit_cache_explicit_attributes`**: For `jax.jit(f, donate_argnums=...)` etc

Both are `xc._xla.PjitFunctionCache` instances with capacity 8192.

**Sources**: [jax/_src/pjit.py:232-251]()

### Cache Key Structure

The `JitGlobalCppCacheKeys` structure in [jax/_src/pjit.py:274-286]() contains:

- `donate_argnums` / `donate_argnames`
- `device` / `backend`
- `in_shardings_treedef` / `in_shardings_leaves`
- `out_shardings_treedef` / `out_shardings_leaves`
- `in_layouts_treedef` / `in_layouts_leaves`
- `out_layouts_treedef` / `out_layouts_leaves`
- `compiler_options_kvs`

**Sources**: [jax/_src/pjit.py:274-286]()

---

## Lowering Stages and Stages API

JAX exposes a multi-stage lowering API through the `stages` module, allowing users to inspect and manipulate compiled code at different stages.

### Stages in the Lowering Pipeline

```mermaid
graph TB
    A["jit_func.lower(*args)"]
    B["stages.Lowered"]
    C["stages.Compiled"]
    
    A --> B
    B --> C
    
    subgraph "Lowered Stage"
        L1["compiler_ir()<br/>Get MLIR module"]
        L2["as_text()<br/>Human-readable MLIR"]
        L3["compile()<br/>Invoke XLA compiler"]
    end
    
    subgraph "Compiled Stage"
        C1["runtime_executable()<br/>Get XLA executable"]
        C2["cost_analysis()<br/>Performance estimates"]
        C3["memory_analysis()<br/>Memory usage"]
        C4["Execute as callable"]
    end
    
    B --> L1
    B --> L2
    B --> L3
    L3 --> C
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
```

### Example Usage

Users can inspect lowered code:

```python
f = jax.jit(lambda x: x + 1)
lowered = f.lower(jnp.array([1, 2, 3]))

# Get MLIR module
mlir_module = lowered.compiler_ir()
print(mlir_module)  # Shows StableHLO operations

# Get HLO text
hlo_text = lowered.as_text(dialect='hlo')

# Compile and inspect
compiled = lowered.compile()
executable = compiled.runtime_executable()
```

**Sources**: [jax/_src/stages.py:1-500](), [tests/pjit_test.py:843-1051]()

---

## MLIR Dialects and Operations

JAX primarily emits operations in the StableHLO dialect, which is XLA's stable interface. The HLO dialect is used internally by XLA.

### Common StableHLO Operations

| JAX Operation | MLIR Operation | Purpose |
|---------------|----------------|---------|
| `add(x, y)` | `hlo.add` | Element-wise addition |
| `dot_general` | `hlo.dot_general` | General matrix multiplication with contracting/batching dims |
| `reshape(x, shape)` | `hlo.reshape` | Change tensor shape |
| `broadcast_in_dim` | `hlo.broadcast_in_dim` | Broadcast with explicit dimension mapping |
| `reduce` | `hlo.reduce` | Reduction with custom computation |
| `concatenate` | `hlo.concatenate` | Concatenate along an axis |
| `slice` | `hlo.slice` | Extract subtensor |
| `pad` | `hlo.pad` | Pad tensor with values |
| `conv` | `hlo.convolution` | Convolution operation |
| `custom_call` | `hlo.custom_call` | Call external function (for sharding constraints, custom kernels, etc) |

**Sources**: [jax/_src/interpreters/mlir.py:2000-3000](), [jax/_src/lib/mlir/dialects/hlo]()

### Effect Tokens

For ordered effects (I/O, callbacks, etc), JAX threads tokens through the computation:

```mermaid
graph LR
    A["Token Input"]
    B["Operation with effect"]
    C["Token Output"]
    D["Next operation"]
    
    A -->|token| B
    B -->|updated token| C
    C -->|token| D
```

The `TokenSet` in `LoweringRuleContext` manages these tokens. Operations with effects consume and produce tokens to ensure correct ordering.

**Sources**: [jax/_src/interpreters/mlir.py:300-400]()

---

## Platform-Specific Lowering

Some operations have different implementations for different backends (CPU, GPU, TPU). JAX supports platform-specific lowering rules.

### Platform Dispatch

```mermaid
graph TB
    P["Primitive with platform variants"]
    
    D["_platform_specific_lowerings[prim]"]
    
    CPU["CPU lowering rule"]
    GPU["GPU lowering rule"]
    TPU["TPU lowering rule"]
    DEF["Default lowering rule"]
    
    P --> D
    D -->|platform='cpu'| CPU
    D -->|platform='gpu'| GPU
    D -->|platform='tpu'| TPU
    D -->|no match| DEF
```

### Registration Example

Platform-specific rules are registered separately:

```python
register_lowering(primitive, default_rule)
register_lowering(primitive, cpu_rule, platform='cpu')
register_lowering(primitive, gpu_rule, platform='gpu')
```

During lowering, the platform from `ModuleContext` determines which rule to use.

**Sources**: [jax/_src/interpreters/mlir.py:2800-3000]()

---

## Dynamic Shapes and Shape Polymorphism

When using dynamic shapes (via `abstracted_axes` in `jax.jit`), JAX must handle shape dimensions that are not known until runtime.

### Dynamic Shape Representation

```mermaid
graph TB
    subgraph "Python Level"
        A["jit(f, abstracted_axes={'n': 0})"]
        B["Function argument<br/>with varying size"]
    end
    
    subgraph "Jaxpr Level"
        C["DBIdx (dimension binder index)"]
        D["DShapedArray<br/>shape=(DBIdx(0), 3)"]
    end
    
    subgraph "MLIR Level"
        E["Implicit function argument<br/>for dimension size"]
        F["ir.RankedTensorType<br/>(?, 3)"]
        G["hlo.get_dimension_size"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
```

### Lowering Dynamic Shapes

During lowering:

1. **Extract implicit dimension arguments**: [jax/_src/pjit.py:690-708]()
2. **Create dynamic MLIR types**: Use `ir.ShapedType.get_dynamic_size()` for unknown dims [jax/_src/interpreters/mlir.py:193-196]()
3. **Thread dimension values**: Pass dimension sizes as additional function arguments
4. **Shape operations**: Use `hlo.get_dimension_size` when dimension values are needed in the computation

**Sources**: [jax/_src/interpreters/mlir.py:193-196](), [jax/_src/pjit.py:690-708](), [jax/_src/core.py:2260-2400]()

---

## Error Handling and Debugging

Understanding errors in the lowering process requires mapping between Python source, Jaxpr, and MLIR.

### Error Context Propagation

```mermaid
graph TB
    subgraph "Python Source"
        PS["User code<br/>source location"]
    end
    
    subgraph "Jaxpr Level"
        SI["SourceInfo"]
        NS["Name stack"]
        JE["JaxprEqn.source_info"]
    end
    
    subgraph "MLIR Level"
        LOC["ir.Location"]
        DBG["Debug info attributes"]
    end
    
    subgraph "Error Messages"
        EM["Exception with<br/>context traceback"]
    end
    
    PS --> SI
    SI --> JE
    JE --> LOC
    LOC --> DBG
    
    LOC --> EM
    SI --> EM
```

### Inspecting Lowered Code

To debug lowering issues:

1. **View Jaxpr**: Use `jax.make_jaxpr(f)(*args)` to see the intermediate representation
2. **View MLIR**: Use `f.lower(*args).as_text()` to see StableHLO operations
3. **View HLO**: Use `f.lower(*args).as_text(dialect='hlo')` for HLO text
4. **Check types**: Verify `aval_to_ir_type` produces expected types

**Sources**: [jax/_src/interpreters/mlir.py:1-100](), [tests/pjit_test.py:930-972]()

---

## Integration with JAX Transformations

The MLIR lowering must correctly handle transformed code from `grad`, `vmap`, `pmap`, etc. Each transformation produces Jaxprs with specific patterns that must be lowered appropriately.

### Transformation-Specific Lowering Considerations

| Transformation | Lowering Consideration |
|----------------|------------------------|
| `grad` / `vjp` | Lowered Jaxpr contains backward-pass computations, may have custom VJP rules |
| `vmap` | Batched dimensions become leading dimensions in MLIR tensors |
| `pmap` | Creates replicated or sharded MLIR with collectives for cross-replica communication |
| `scan` / `while_loop` | Lowered as `hlo.while` or `hlo.reduce` operations with body/condition subcomputations |
| `custom_jvp` / `custom_vjp` | May have special lowering rules that bypass standard primitive lowering |

**Sources**: [jax/_src/interpreters/ad.py:1-100](), [jax/_src/interpreters/batching.py:1-100](), [jax/_src/interpreters/mlir.py:1500-2000]()

---

## Summary

The MLIR lowering and XLA integration system in JAX provides:

1. **Jaxpr to MLIR translation** via `lower_jaxpr_to_module` and per-primitive lowering rules
2. **Type system mapping** from JAX abstract values to MLIR types
3. **Constant handling** that balances IR size with runtime performance
4. **Sharding annotations** for distributed execution via SPMD partitioning
5. **XLA integration** through versioned dependencies and compilation APIs
6. **Compilation caching** to minimize recompilation overhead
7. **Platform-specific optimizations** for CPU, GPU, and TPU backends
8. **Dynamic shape support** for shape polymorphism
9. **Error context** preservation from Python through MLIR

This infrastructure enables JAX to compile high-level Python code to efficient hardware-specific binaries while maintaining composability of transformations and supporting advanced features like automatic differentiation and distributed computing.

**Sources**: [jax/_src/interpreters/mlir.py:1-3000](), [jax/_src/pjit.py:1-1000](), [jax/_src/interpreters/pxla.py:1-1000](), [third_party/xla/workspace.bzl:1-43]()

---

# Page: XLA Compiler Integration

# XLA Compiler Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODULE.bazel](MODULE.bazel)
- [jax/_src/ad_checkpoint.py](jax/_src/ad_checkpoint.py)
- [jax/_src/api.py](jax/_src/api.py)
- [jax/_src/array.py](jax/_src/array.py)
- [jax/_src/core.py](jax/_src/core.py)
- [jax/_src/custom_derivatives.py](jax/_src/custom_derivatives.py)
- [jax/_src/dispatch.py](jax/_src/dispatch.py)
- [jax/_src/interpreters/ad.py](jax/_src/interpreters/ad.py)
- [jax/_src/interpreters/mlir.py](jax/_src/interpreters/mlir.py)
- [jax/_src/interpreters/partial_eval.py](jax/_src/interpreters/partial_eval.py)
- [jax/_src/interpreters/pxla.py](jax/_src/interpreters/pxla.py)
- [jax/_src/mesh.py](jax/_src/mesh.py)
- [jax/_src/pjit.py](jax/_src/pjit.py)
- [jax/_src/sharding.py](jax/_src/sharding.py)
- [jax/_src/sharding_impls.py](jax/_src/sharding_impls.py)
- [jax/_src/test_util.py](jax/_src/test_util.py)
- [jax/interpreters/mlir.py](jax/interpreters/mlir.py)
- [tests/array_test.py](tests/array_test.py)
- [tests/pickle_test.py](tests/pickle_test.py)
- [tests/pjit_test.py](tests/pjit_test.py)
- [third_party/external_deps/BUILD.bazel](third_party/external_deps/BUILD.bazel)
- [third_party/external_deps/external_deps.bzl.tpl](third_party/external_deps/external_deps.bzl.tpl)
- [third_party/external_deps/workspace.bzl](third_party/external_deps/workspace.bzl)
- [third_party/xla/revision.bzl](third_party/xla/revision.bzl)
- [third_party/xla/workspace.bzl](third_party/xla/workspace.bzl)

</details>



## Purpose and Scope

This document describes how JAX integrates with the XLA (Accelerated Linear Algebra) compiler to transform high-level JAX programs into efficient hardware-specific executables. It covers XLA version management, the MLIR lowering pipeline, compilation options, the PJRT runtime interface, and backend-specific compilation strategies.

For information about the compilation pipeline stages before XLA (Python to Jaxpr), see [Compilation Pipeline](#2.3). For details on Jaxpr IR construction, see [Core Abstractions and Tracing](#2.1).

## XLA Version Management

JAX pins specific XLA versions to ensure reproducibility and compatibility across builds. The version pinning mechanism uses Bazel's workspace system to fetch XLA from a specific git commit.

### Version Pinning Structure

```mermaid
graph TD
    revision["third_party/xla/revision.bzl<br/>XLA_COMMIT + XLA_SHA256"]
    workspace["third_party/xla/workspace.bzl<br/>tf_http_archive()"]
    module["MODULE.bazel<br/>bazel_dep()"]
    
    revision --> workspace
    workspace --> module
    
    workspace --> fetch["Fetch XLA from GitHub<br/>github.com/openxla/xla"]
    fetch --> verify["SHA256 Verification"]
    verify --> build["Build Integration"]
```

The version pinning is defined in two key files:

**XLA Commit Definition**
- `XLA_COMMIT`: Git hash identifying the exact XLA version
- `XLA_SHA256`: SHA256 checksum for tarball verification
- Example: [third_party/xla/revision.bzl:24-25]()

**Workspace Configuration**
- `tf_http_archive`: Bazel rule to fetch XLA from GitHub
- URL constructed using commit hash
- Supports local override for development: [third_party/xla/workspace.bzl:27-38]()

Sources: [third_party/xla/revision.bzl:1-26](), [third_party/xla/workspace.bzl:1-39](), [MODULE.bazel:1-80]()

## Compilation Pipeline Architecture

JAX's compilation pipeline transforms Jaxpr IR through multiple stages before XLA produces hardware-specific executables.

### End-to-End Compilation Flow

```mermaid
graph LR
    jaxpr["Jaxpr IR<br/>(core.Jaxpr)"]
    mlir["MLIR Module<br/>(ir.Module)"]
    stablehlo["StableHLO"]
    xla["XLA HLO"]
    exec["XLA Executable<br/>(xc.LoadedExecutable)"]
    
    jaxpr -->|"lower_jaxpr_to_module()"| mlir
    mlir -->|"StableHLO dialect"| stablehlo
    stablehlo -->|"XLA compiler"| xla
    xla -->|"Backend codegen"| exec
    
    subgraph "jax._src.interpreters.mlir"
        mlir
    end
    
    subgraph "XLA (external)"
        xla
        exec
    end
```

### Compilation Entry Points

| Component | Function | Purpose |
|-----------|----------|---------|
| `pjit.py` | `_pjit_call_impl_python()` | Python-side JIT compilation entry | 
| `pjit.py` | `_cpp_pjit()` | C++ fast-path JIT compilation |
| `mlir.py` | `lower_jaxpr_to_module()` | Jaxpr to MLIR conversion |
| `compiler.py` | Backend compilation | XLA executable generation |
| `pxla.py` | `MeshExecutable` | Multi-device executable wrapper |

Sources: [jax/_src/pjit.py:131-178](), [jax/_src/interpreters/mlir.py:1-67](), [jax/_src/dispatch.py:60-62]()

## MLIR Lowering to StableHLO

JAX lowers Jaxpr to MLIR using the StableHLO dialect, which provides a stable intermediate representation for XLA compilation.

### MLIR Lowering Context

```mermaid
graph TD
    ctx["LoweringRuleContext<br/>(mlir.LoweringRuleContext)"]
    module["ModuleContext<br/>(mlir.ModuleContext)"]
    
    ctx --> module
    ctx --> platform["Platform: CPU/GPU/TPU"]
    ctx --> tokens["TokenSet<br/>(effect tracking)"]
    
    module --> ir_ctx["ir.Context"]
    module --> ir_mod["ir.Module"]
    module --> sym_table["Symbol Table"]
    
    jaxpr["Jaxpr Equation<br/>(core.JaxprEqn)"] --> ctx
    ctx --> stablehlo["StableHLO Operations<br/>(hlo.* dialect)"]
```

**Key Lowering Components**

The MLIR lowering process uses several context structures:

- **`LoweringRuleContext`**: Per-operation lowering context containing:
  - Module context reference
  - Platform information
  - Token tracking for effects
  - Aval to IR type mapping
  - [jax/_src/interpreters/mlir.py:800-850]()

- **`ModuleContext`**: Module-level context managing:
  - MLIR context and module
  - Constant caching
  - Name stack for debugging
  - Axis environment for parallel operations
  - [jax/_src/interpreters/mlir.py:600-700]()

**Type System Mapping**

| JAX Type | MLIR Type | Handler |
|----------|-----------|---------|
| `ShapedArray` | `RankedTensorType` | `_array_ir_types()` |
| `AbstractToken` | `TokenType` | `hlo.TokenType.get()` |
| `np.float32` | `F32Type` | `dtype_to_ir_type()` |
| `np.int32` | `IntegerType.get_signless(32)` | `dtype_to_ir_type()` |
| `bfloat16` | `BF16Type` | `dtype_to_ir_type()` |

Sources: [jax/_src/interpreters/mlir.py:132-220](), [jax/_src/interpreters/mlir.py:176-189]()

### Primitive Lowering Registration

Each JAX primitive defines how it lowers to StableHLO operations:

```mermaid
graph LR
    prim["JAX Primitive<br/>(core.Primitive)"]
    rule["Lowering Rule<br/>(Callable)"]
    reg["_lowerings dict<br/>or platform-specific"]
    
    prim --> rule
    rule --> reg
    reg --> dispatch["mlir.lower_fun()"]
    
    dispatch --> stablehlo["StableHLO op<br/>(hlo.add, etc.)"]
```

**Registration Methods**

- `register_lowering(prim, rule)`: Register generic lowering
- `_platform_specific_lowerings`: Backend-specific rules
- Custom call mechanism for external operations
- [jax/interpreters/mlir.py:31-61]()

Sources: [jax/_src/interpreters/mlir.py:1-67](), [jax/interpreters/mlir.py:15-71]()

## Compilation Options and Configuration

XLA compilation behavior is controlled through `CompileOptions` and various configuration flags.

### Compilation Option Structure

```mermaid
graph TD
    opts["CompileOptions<br/>(xc.CompileOptions)"]
    
    opts --> exec["executable_build_options"]
    opts --> debug["debug_options"]
    opts --> env["env_option_overrides"]
    
    exec --> replica["num_replicas"]
    exec --> partition["num_partitions"]
    exec --> devices["device_assignment"]
    
    debug --> dump["xla_dump_to"]
    debug --> flags["xla_flags"]
    
    env --> compiler["compiler_options_kvs"]
```

**Key Compilation Parameters**

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `num_replicas` | Mesh topology | Data parallelism factor |
| `num_partitions` | SPMD sharding | Model parallelism factor |
| `device_assignment` | Sharding spec | Device placement mapping |
| `compiler_options` | User config | Backend-specific options |
| `use_shardy_partitioner` | Config flag | Enable Shardy for SPMD |

**Compilation Configuration Flags**

The following config flags affect XLA compilation:

- `jax_disable_jit`: Bypass JIT compilation entirely
- `jax_xla_backend`: Select backend (cpu/gpu/tpu)
- `jax_enable_x64`: Enable 64-bit precision
- `jax_use_shardy_partitioner`: Use Shardy partitioner
- `jax_compiler_options`: Pass options to XLA

Sources: [jax/_src/dispatch.py:72-73](), [jax/_src/pjit.py:346-421](), [tests/pjit_test.py:971-973]()

### Compilation Timing and Monitoring

JAX tracks compilation events for performance analysis:

```mermaid
graph LR
    trace["JAXPR_TRACE_EVENT"]
    lower["JAXPR_TO_MLIR_MODULE_EVENT"]
    compile["BACKEND_COMPILE_EVENT"]
    
    trace --> lower
    lower --> compile
    
    compile --> exec["Executable Ready"]
    
    timing["log_elapsed_time()<br/>Context Manager"] --> trace
    timing --> lower
    timing --> compile
```

**Monitoring Events**

- `JAXPR_TRACE_EVENT`: Time spent tracing and building Jaxpr
- `JAXPR_TO_MLIR_MODULE_EVENT`: Time converting Jaxpr to MLIR
- `BACKEND_COMPILE_EVENT`: Time XLA spends compiling
- [jax/_src/dispatch.py:60-62]()

Sources: [jax/_src/dispatch.py:184-217](), [jax/_src/pjit.py:518-527]()

## PJRT Runtime Interface

PJRT (Plugin JAX Runtime) provides a uniform interface for executing compiled XLA programs across different hardware backends.

### PJRT Architecture

```mermaid
graph TD
    client["xc.Client<br/>(PJRT Client)"]
    
    client --> cpu["CPU Client"]
    client --> gpu["GPU Client<br/>(CUDA/ROCm)"]
    client --> tpu["TPU Client"]
    
    executable["xc.LoadedExecutable"]
    
    cpu --> executable
    gpu --> executable
    tpu --> executable
    
    executable --> execute["Execute()"]
    execute --> buffers["xc.ArrayImpl<br/>(Device Buffers)"]
    
    sharding["Sharding Spec"] --> execute
    inputs["Input Arrays"] --> execute
```

**PJRT Client Operations**

The PJRT client provides these key operations:

| Operation | Method | Purpose |
|-----------|--------|---------|
| Compilation | `client.compile()` | Compile MLIR/HLO to executable |
| Buffer creation | `client.buffer_from_pyval()` | Create device buffer from Python |
| Device query | `client.devices()` | Get available devices |
| Memory transfer | `client.host_to_device_transfer()` | Copy data to device |
| Executable load | `client.load_executable()` | Load pre-compiled executable |

**Array Copy Semantics**

PJRT supports different buffer copy behaviors:

- `REUSE_INPUT`: Reuse input buffer when possible
- `ALWAYS_COPY`: Always create new buffer
- `DONATE_INPUT`: Transfer ownership (buffer donation)
- [jax/_src/dispatch.py:70]()

Sources: [jax/_src/xla_bridge.py:1-100](), [jax/_src/interpreters/pxla.py:108-224](), [jax/_src/dispatch.py:70]()

### Device Buffer Management

```mermaid
graph TD
    array["jax.Array"]
    sharding["Sharding<br/>(NamedSharding, etc.)"]
    buffers["list[xc.ArrayImpl]<br/>(per-device buffers)"]
    
    array --> sharding
    array --> buffers
    
    buffers --> buf0["Buffer 0<br/>Device 0"]
    buffers --> buf1["Buffer 1<br/>Device 1"]
    buffers --> bufn["Buffer N<br/>Device N"]
    
    shard_args["pxla.shard_args()"] --> buffers
    batched_put["batched_device_put()"] --> buffers
```

**Buffer Sharding Functions**

- `shard_args()`: Distribute arguments across devices per sharding
- `batched_device_put()`: Efficiently batch device transfers
- `shard_arg_handlers`: Type-specific sharding logic
- [jax/_src/interpreters/pxla.py:110-212]()

Sources: [jax/_src/interpreters/pxla.py:110-252](), [jax/_src/array.py:230-251]()

## Backend-Specific Compilation

XLA compiles to different backends with platform-specific optimizations.

### Backend Compilation Paths

```mermaid
graph TD
    stablehlo["StableHLO Module"]
    
    stablehlo --> cpu_path["CPU Backend"]
    stablehlo --> gpu_path["GPU Backend"]
    stablehlo --> tpu_path["TPU Backend"]
    
    cpu_path --> llvm["LLVM IR"]
    llvm --> x86["x86/ARM Native Code"]
    
    gpu_path --> ptx["LLVM PTX"]
    ptx --> cubin["CUDA Executable<br/>(PTX/CUBIN)"]
    
    gpu_path --> pallas_gpu["Pallas Mosaic GPU<br/>(Custom Kernels)"]
    
    tpu_path --> tpu_compiler["TPU Compiler"]
    tpu_compiler --> tpu_exec["TPU Executable"]
    
    tpu_path --> pallas_tpu["Pallas Mosaic TPU<br/>(Custom Kernels)"]
```

**CPU Backend**

- Uses LLVM for code generation
- Produces native x86 or ARM machine code
- Optimizations: vectorization, loop unrolling
- Platform identifier: `"cpu"`

**GPU Backend (CUDA/ROCm)**

- LLVM-based PTX generation for NVIDIA GPUs
- Support for TensorCore operations via cuBLAS/cuDNN
- Custom kernel path via Pallas for advanced operations
- Runtime: CUDA Driver API or ROCm
- Platform identifiers: `"cuda"`, `"rocm"`

**TPU Backend**

- Specialized TPU compiler pipeline
- Direct memory hierarchy control (HBM, VMEM)
- Pallas support for custom TPU kernels
- SPMD partitioning optimizations
- Platform identifier: `"tpu"`

Sources: [jax/_src/interpreters/pxla.py:1-100](), [jax/_src/xla_bridge.py:1-50]()

### SPMD Partitioning with XLA

For distributed execution, XLA's GSPMD partitioner handles automatic sharding:

```mermaid
graph TD
    sharding["NamedSharding<br/>(Mesh + PartitionSpec)"]
    
    sharding --> gspmd["XLA GSPMD Partitioner"]
    
    gspmd --> annotation["HLO Sharding Annotations"]
    annotation --> propagation["Sharding Propagation"]
    propagation --> collective["Collective Insertion<br/>(all-reduce, etc.)"]
    
    collective --> replicated["Per-replica HLO"]
    replicated --> compile["Backend Compilation"]
    
    mesh["Mesh Topology"] --> sharding
    pspec["PartitionSpec"] --> sharding
```

**GSPMD Process**

1. **Sharding Annotation**: JAX annotates HLO operations with sharding specs
   - Input/output shardings from `jit` decorators
   - Intermediate shardings from `with_sharding_constraint`
   - [jax/_src/pjit.py:475-503]()

2. **Sharding Propagation**: XLA propagates shardings through the graph
   - Forward propagation from inputs
   - Backward propagation from outputs
   - Constraint resolution at merge points

3. **Collective Insertion**: XLA inserts communication operations
   - `all-reduce` for reductions across shards
   - `all-gather` for gathering distributed data
   - `all-to-all` for resharding

4. **Per-Replica Compilation**: Each device gets specialized code
   - Device-specific buffer slices
   - Optimized communication schedules

**Sharding Configuration**

- `use_shardy_partitioner`: Modern partitioner with better SPMD support
- `num_partitions`: Number of partitions in SPMD mode
- Device assignment from mesh topology
- [tests/pjit_test.py:492-502]()

Sources: [jax/_src/pjit.py:475-578](), [jax/_src/op_shardings.py:1-50](), [jax/_src/interpreters/pxla.py:50-100]()

## Compilation Caching

JAX implements multi-level caching to avoid redundant compilation.

### Cache Architecture

```mermaid
graph TD
    call["Function Call"]
    
    call --> cpp_cache["C++ Global Cache<br/>(_cpp_pjit_cache_*)"]
    
    cpp_cache -->|miss| py_cache["Python Cache<br/>(_infer_params_cached)"]
    
    py_cache -->|miss| trace["Tracing"]
    trace --> jaxpr["Jaxpr Generation"]
    jaxpr --> compile["Compilation"]
    
    cpp_cache -->|hit| fastpath["Fast Path Execution"]
    
    compile --> persist["Persistent Cache<br/>(optional)"]
    
    subgraph "Cache Keys"
        sig["Argument Signature"]
        static["Static Args"]
        shardings["Shardings"]
        options["Compiler Options"]
    end
    
    sig --> cpp_cache
    static --> cpp_cache
    shardings --> cpp_cache
    options --> cpp_cache
```

**Cache Levels**

1. **C++ Global Cache**: Fast-path cache in C++
   - Two separate caches: function-only and with-attributes
   - Capacity: 8192 entries each
   - Key: `JitGlobalCppCacheKeys` including shardings, devices, options
   - [jax/_src/pjit.py:230-244]()

2. **Python Compilation Cache**: Weakref-based cache
   - Caches `PjitParams` (Jaxpr + metadata)
   - Key: function, argument signature, avals, mesh
   - Uses `weakref_lru_cache` for automatic cleanup
   - [jax/_src/pjit.py:584-614]()

3. **Persistent Compilation Cache**: Optional on-disk cache
   - Enabled via `jax_compilation_cache_dir` config
   - Persists across Python sessions
   - Cache key includes XLA hash and compilation options
   - [jax/_src/compilation_cache.py:1-100]()

**Cache Key Components**

| Component | Type | Source |
|-----------|------|--------|
| `fun` | Weakref | Wrapped function |
| `static_argnums` | Tuple[int] | Static argument positions |
| `donate_argnums` | Tuple[int] | Donated buffer positions |
| `in_shardings` | PyTreeDef + leaves | Input sharding specification |
| `out_shardings` | PyTreeDef + leaves | Output sharding specification |
| `device/backend` | Device/str | Target device/backend |
| `compiler_options` | Tuple[tuple] | XLA compiler options |

**Fastpath Data**

For eligible compilations, JAX caches fastpath data for zero-overhead execution:

- Pre-computed sharding information
- Token effect tracking disabled
- No ref state effects
- [jax/_src/pjit.py:184-224]()

Sources: [jax/_src/pjit.py:226-294](), [jax/_src/pjit.py:584-614](), [jax/_src/interpreters/partial_eval.py:1-100]()

### Cache Invalidation

Caches are invalidated when:

- Function object is garbage collected (weakref cache)
- Static argument values change
- Sharding specifications change
- Compiler options change
- Device assignment changes
- Explicit `clear_cache()` call

Sources: [jax/_src/pjit.py:310-313](), [jax/_src/util.py:1-100]()

## Custom Calls and External Integration

XLA supports custom call mechanisms for integrating external libraries or hand-written kernels.

### Custom Call Interface

```mermaid
graph LR
    jax["JAX Primitive"]
    
    jax --> lowering["Custom Call Lowering"]
    lowering --> target["Target Name<br/>(string identifier)"]
    lowering --> mlir_op["stablehlo.custom_call"]
    
    mlir_op --> xla["XLA Custom Call"]
    xla --> registry["XLA Custom Call Registry"]
    
    registry --> impl["C++ Implementation"]
    impl --> execute["Kernel Execution"]
    
    operands["Operands"] --> mlir_op
    attrs["Backend Config"] --> mlir_op
```

**Custom Call Components**

- **Target Name**: String identifier for the custom operation
- **Backend Config**: Opaque configuration passed to kernel
- **API Version**: Custom call API version (typically `API_VERSION_STATUS_RETURNING`)
- **Operand/Result Types**: MLIR type information for XLA

**Usage Patterns**

Custom calls are used for:

- cuBLAS/cuDNN integration on GPU
- Custom CUDA kernels
- TPU collective operations
- External library integration (e.g., cusolver)

Sources: [jax/_src/interpreters/mlir.py:1-100](), [jax/_src/lib/xla_client.py:1-50]()

## Debugging and Diagnostics

JAX provides several tools for debugging XLA compilation:

### Compilation Artifacts

| Config Flag | Purpose | Output |
|------------|---------|--------|
| `jax_log_compiles` | Log compilation events | Compilation timing |
| `xla_dump_to` | Dump XLA artifacts | HLO, optimized HLO, PTX |
| `xla_dump_hlo_as_text` | Text HLO output | Human-readable HLO |
| `jax_debug_nans` | NaN detection | Runtime checks |
| `jax_debug_infs` | Inf detection | Runtime checks |

**Lowering Inspection**

Users can inspect compilation stages:

- `jitted_fn.lower(*args)`: Get lowered representation
- `lowered.as_text()`: View MLIR/StableHLO text
- `lowered.compiler_ir(dialect='hlo')`: Get HLO representation
- `lowered.compile()`: Proceed to compilation
- [tests/pjit_test.py:932-960]()

**Cost Analysis**

- `lowered.cost_analysis()`: Get operation counts and memory estimates
- `compiled.memory_analysis()`: Analyze memory usage
- Available on both `Lowered` and `Compiled` stages
- [tests/pjit_test.py:1002-1038]()

Sources: [jax/_src/stages.py:1-100](), [tests/pjit_test.py:932-1053](), [jax/_src/dispatch.py:184-217]()

---

# Page: High-Level APIs

# High-Level APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/jax.numpy.rst](docs/jax.numpy.rst)
- [docs/jax.random.rst](docs/jax.random.rst)
- [jax/_src/dtypes.py](jax/_src/dtypes.py)
- [jax/_src/numpy/lax_numpy.py](jax/_src/numpy/lax_numpy.py)
- [jax/_src/numpy/reductions.py](jax/_src/numpy/reductions.py)
- [jax/_src/numpy/ufuncs.py](jax/_src/numpy/ufuncs.py)
- [jax/_src/numpy/util.py](jax/_src/numpy/util.py)
- [jax/_src/prng.py](jax/_src/prng.py)
- [jax/_src/public_test_util.py](jax/_src/public_test_util.py)
- [jax/_src/random.py](jax/_src/random.py)
- [jax/dtypes.py](jax/dtypes.py)
- [jax/numpy/__init__.py](jax/numpy/__init__.py)
- [jax/numpy/__init__.pyi](jax/numpy/__init__.pyi)
- [jax/random.py](jax/random.py)
- [jax/test_util.py](jax/test_util.py)
- [tests/array_extensibility_test.py](tests/array_extensibility_test.py)
- [tests/dtypes_test.py](tests/dtypes_test.py)
- [tests/lax_numpy_operators_test.py](tests/lax_numpy_operators_test.py)
- [tests/lax_numpy_reducers_test.py](tests/lax_numpy_reducers_test.py)
- [tests/lax_numpy_test.py](tests/lax_numpy_test.py)
- [tests/random_lax_test.py](tests/random_lax_test.py)
- [tests/random_test.py](tests/random_test.py)

</details>



## Purpose and Scope

This page provides an overview of JAX's high-level user-facing APIs. These APIs form the primary interface through which users interact with JAX, providing NumPy-compatible array operations, random number generation, and other high-level functionality. All high-level APIs are implemented by composing primitive operations from `jax.lax` (documented in [LAX Primitives](#2.2)), which enables automatic differentiation and other transformations.

The high-level API layer consists of:
- **`jax.numpy`** - NumPy-compatible array operations including ufuncs, linear algebra, FFT, and array manipulation
- **`jax.random`** - Functional pseudo-random number generation with explicit key management
- **Additional utilities** - Scipy-compatible APIs, testing utilities, and array protocols

This page focuses on the overall organization and design principles of these APIs. For implementation details, see:
- [NumPy API Implementation](#3.1) - How `jax.numpy` reimplements NumPy using LAX primitives
- [Random Number Generation](#3.2) - PRNG system architecture and key management

**Sources:** [jax/numpy/__init__.py:1-498](), [jax/random.py:1-256](), [jax/_src/numpy/lax_numpy.py:15-25](), [docs/jax.numpy.rst:1-50]()

## API Architecture Overview

High-level APIs in JAX follow a layered design that separates user-facing functionality from underlying primitives:

**High-Level API Architecture**

```mermaid
graph TB
    subgraph "User Interface Layer"
        JNP["jax.numpy<br/>NumPy-compatible operations"]
        JRAND["jax.random<br/>PRNG operations"]
        JSCIPY["jax.scipy<br/>SciPy-compatible operations"]
    end
    
    subgraph "API Implementation Layer"
        UFUNC["ufuncs.py<br/>Universal functions"]
        CREATION["array_creation.py<br/>Array constructors"]
        REDUCE["reductions.py<br/>Aggregations"]
        LINALG["linalg/<br/>Linear algebra"]
        RANDOM_IMPL["random.py<br/>Sampling functions"]
        PRNG["prng.py<br/>PRNG infrastructure"]
    end
    
    subgraph "Type & Shape Handling"
        DTYPE["dtypes.py<br/>Type system & promotion"]
        UTIL["util.py<br/>Shape broadcasting"]
    end
    
    subgraph "Primitive Layer"
        LAX["jax.lax<br/>Primitive operations"]
    end
    
    JNP --> UFUNC
    JNP --> CREATION
    JNP --> REDUCE
    JNP --> LINALG
    JRAND --> RANDOM_IMPL
    RANDOM_IMPL --> PRNG
    
    UFUNC --> DTYPE
    CREATION --> DTYPE
    REDUCE --> DTYPE
    UFUNC --> UTIL
    REDUCE --> UTIL
    
    DTYPE --> LAX
    UTIL --> LAX
    UFUNC --> LAX
    CREATION --> LAX
    REDUCE --> LAX
    LINALG --> LAX
    PRNG --> LAX
```

**Sources:** [jax/numpy/__init__.py:1-498](), [jax/random.py:1-256](), [jax/_src/numpy/lax_numpy.py:1-50](), [jax/_src/random.py:1-120](), [jax/_src/prng.py:78-103]()

## Module Organization

### jax.numpy: NumPy API Compatibility

The `jax.numpy` module reimplements the NumPy API using JAX primitives. It is organized into functional categories:

| Category | Module Location | Example Functions |
|----------|----------------|-------------------|
| **Array Construction** | `array_creation.py` | `zeros()`, `ones()`, `arange()`, `linspace()` |
| **Universal Functions** | `ufuncs.py` | `sin()`, `cos()`, `exp()`, `add()`, `multiply()` |
| **Reductions** | `reductions.py` | `sum()`, `mean()`, `max()`, `min()`, `all()`, `any()` |
| **Linear Algebra** | `linalg/` | `matmul()`, `dot()`, `svd()`, `eig()`, `inv()` |
| **FFT Operations** | `fft/` | `fft()`, `ifft()`, `fft2()`, `rfft()` |
| **Indexing** | `indexing.py` | `take()`, `put()`, `take_along_axis()` |
| **Shape Manipulation** | `lax_numpy.py` | `reshape()`, `transpose()`, `stack()`, `concatenate()` |

The module provides two sub-namespaces:
- **`jax.numpy.fft`** - Fast Fourier Transform operations
- **`jax.numpy.linalg`** - Linear algebra routines

**Sources:** [jax/numpy/__init__.py:18-308](), [docs/jax.numpy.rst:1-100]()

### jax.random: Functional PRNG

The `jax.random` module provides functional pseudo-random number generation with explicit key management:

| Category | Example Functions |
|----------|-------------------|
| **Key Management** | `key()`, `split()`, `fold_in()`, `key_data()` |
| **Uniform Sampling** | `uniform()`, `randint()`, `choice()`, `permutation()` |
| **Normal Distributions** | `normal()`, `truncated_normal()`, `multivariate_normal()` |
| **Discrete Distributions** | `bernoulli()`, `categorical()`, `poisson()` |
| **Continuous Distributions** | `exponential()`, `gamma()`, `beta()`, `cauchy()` |

Unlike NumPy's stateful random number generator, JAX requires explicit PRNG keys, enabling reproducibility and parallel sampling.

**Sources:** [jax/random.py:1-256](), [jax/_src/random.py:1-150](), [docs/jax.random.rst:1-100]()

## Relationship to Lower Layers

High-level APIs are implemented entirely in terms of LAX primitives, enabling transformations to work uniformly:

**NumPy to LAX Lowering Examples**

```mermaid
graph LR
    subgraph "jax.numpy"
        ADD["jnp.add(x, y)"]
        SIN["jnp.sin(x)"]
        SUM["jnp.sum(x, axis=0)"]
        DOT["jnp.dot(A, b)"]
    end
    
    subgraph "Type/Shape Processing"
        PROMO["promote_dtypes()<br/>promote_shapes()"]
    end
    
    subgraph "jax.lax Primitives"
        ADD_P["lax.add"]
        SIN_P["lax.sin"]
        REDUCE["lax.reduce"]
        DOT_GEN["lax.dot_general"]
    end
    
    ADD --> PROMO
    SIN --> PROMO
    SUM --> PROMO
    DOT --> PROMO
    
    PROMO --> ADD_P
    PROMO --> SIN_P
    PROMO --> REDUCE
    PROMO --> DOT_GEN
```

Common lowering patterns:
- **Element-wise operations** → Direct LAX primitive calls after type promotion
- **Reductions** → `lax.reduce()` with appropriate combining functions
- **Matrix operations** → `lax.dot_general()` with dimension specifications
- **Indexing** → `lax.gather()` or `lax.dynamic_slice()`
- **Updates** → `lax.scatter()` variants for functional array updates

This layered design means that:
1. Transformations (JIT, grad, vmap) only need to understand LAX primitives
2. New primitives automatically work with all transformations
3. High-level APIs inherit optimization and compilation benefits from LAX

**Sources:** [jax/_src/numpy/lax_numpy.py:15-25](), [jax/_src/numpy/ufuncs.py:66-82](), [jax/_src/numpy/reductions.py:1-100]()

## Core Design Principles

### Functional Programming Model

JAX's high-level APIs follow functional programming principles to enable transformations and compilation:

**Immutability**: JAX arrays are immutable. Updates create new arrays rather than modifying in place:

```python
# NumPy (in-place mutation)
x[i] = y

# JAX (functional update)
x_new = x.at[i].set(y)
```

The `.at` property provides functional update operations: `set()`, `add()`, `mul()`, `min()`, `max()`.

**Pure Functions**: Operations have no side effects and produce the same output for the same input, enabling:
- Safe parallelization and reordering
- Caching and memoization (JIT compilation)
- Reproducible random number generation

**Explicit State**: State that would be implicit in NumPy must be explicit in JAX:
- Random number generation requires explicit keys (no global state)
- Device placement is explicit (no default device)
- Sharding specifications are explicit when needed

**Sources:** [jax/_src/ops/scatter.py:42-88](), [docs/jax.numpy.rst:14-23]()

### Type Promotion and Broadcasting

High-level APIs handle type promotion and shape broadcasting automatically:

**Type Promotion**: JAX uses configurable type promotion rules via `jax_numpy_dtype_promotion`:
- `"standard"` - Array API compliant, less aggressive than NumPy
- `"strict"` - Minimal implicit promotion
- Legacy mode for NumPy compatibility

**Shape Broadcasting**: Arrays are automatically broadcast to compatible shapes following NumPy rules. The `jax_numpy_rank_promotion` flag controls implicit rank promotion:
- `"allow"` - Permit rank promotion (NumPy-like)
- `"warn"` - Allow but warn
- `"raise"` - Disallow rank promotion

These features are implemented in the type/shape handling layer and applied before calling LAX primitives.

**Sources:** [jax/_src/numpy/util.py:46-117](), [jax/_src/dtypes.py:248-510]()

### Device Placement

Arrays can be explicitly placed on devices using `device` or `out_sharding` parameters:

```python
# Place on specific device
x = jnp.array([1, 2, 3], device=jax.devices()[0])

# Place with sharding specification
from jax.sharding import NamedSharding, PartitionSpec as P
x = jnp.arange(8, out_sharding=NamedSharding(mesh, P('x')))
```

Device placement is handled at array construction time and preserved through operations.

**Sources:** [jax/_src/numpy/lax_numpy.py:60-72](), [jax/_src/sharding_impls.py]() (referenced)

## API Surface Overview

### jax.numpy Categories

The `jax.numpy` API covers approximately 450 functions organized into categories:

| Category | Count | Examples |
|----------|-------|----------|
| **Array Creation** | ~40 | `array()`, `zeros()`, `ones()`, `arange()`, `linspace()`, `eye()` |
| **Universal Functions** | ~100 | `sin()`, `cos()`, `exp()`, `add()`, `multiply()`, `abs()`, `sqrt()` |
| **Array Manipulation** | ~60 | `reshape()`, `transpose()`, `concatenate()`, `stack()`, `split()` |
| **Indexing** | ~20 | `take()`, `put()`, `where()`, `compress()`, `extract()` |
| **Reductions** | ~30 | `sum()`, `mean()`, `max()`, `min()`, `all()`, `any()`, `std()` |
| **Linear Algebra** | ~30 | `dot()`, `matmul()`, `svd()`, `eig()`, `inv()`, `solve()` |
| **FFT** | ~15 | `fft()`, `ifft()`, `rfft()`, `fft2()`, `fftn()` |
| **Statistical** | ~25 | `mean()`, `median()`, `std()`, `var()`, `corrcoef()`, `histogram()` |
| **Sorting** | ~10 | `sort()`, `argsort()`, `partition()`, `searchsorted()` |
| **Logic** | ~20 | `all()`, `any()`, `isnan()`, `isinf()`, `allclose()` |
| **Other** | ~100 | Type handling, I/O, polynomial operations, window functions |

**Sources:** [jax/numpy/__init__.py:18-493](), [docs/jax.numpy.rst:44-437]()

### jax.random Categories  

The `jax.random` API provides approximately 40 functions:

| Category | Count | Examples |
|----------|-------|----------|
| **Key Management** | ~7 | `key()`, `split()`, `fold_in()`, `key_data()`, `wrap_key_data()` |
| **Continuous Distributions** | ~15 | `uniform()`, `normal()`, `exponential()`, `gamma()`, `beta()` |
| **Discrete Distributions** | ~8 | `bernoulli()`, `categorical()`, `poisson()`, `randint()`, `choice()` |
| **Specialized** | ~10 | `multivariate_normal()`, `truncated_normal()`, `ball()`, `orthogonal()` |

**Sources:** [jax/random.py:207-255](), [docs/jax.random.rst:9-70]()

## Differences from NumPy

JAX's NumPy implementation differs from standard NumPy in several important ways to support functional programming and JIT compilation:

### Core Differences

| Aspect | NumPy | JAX NumPy | Reason |
|--------|-------|-----------|--------|
| **Mutability** | Arrays are mutable: `x[i] = y` | Arrays are immutable: `x = x.at[i].set(y)` | Functional programming model |
| **Out Parameter** | Supported: `np.add(x, y, out=z)` | Not supported | Arrays are immutable |
| **Views** | `reshape()`, `transpose()` return views | Always return copies (optimized by XLA) | Simplifies memory model |
| **Dynamic Shapes** | `nonzero()`, `unique()` work directly | Require `size` parameter for JIT | Static shape requirement |
| **Type Promotion** | Aggressive float64 promotion | Configurable, less aggressive by default | Performance and compatibility |
| **Random State** | Global state: `np.random.seed()` | Explicit keys: `jax.random.key()` | Reproducibility and purity |

### Type Promotion Behavior

JAX's type promotion can be configured via `jax_numpy_dtype_promotion`:
- **`"standard"`** (recommended) - Follows Array API standard, less aggressive promotion
- **`"strict"`** - Strict type checking, minimal implicit promotion  
- Legacy mode available for NumPy compatibility

Example difference:
```python
import numpy as np
import jax.numpy as jnp

# NumPy promotes to float64 by default
np.array([1, 2, 3]).mean()  # dtype: float64

# JAX promotes to float32 by default (unless jax_enable_x64=True)
jnp.array([1, 2, 3]).mean()  # dtype: float32
```

### Data-Dependent Shapes

Operations with output shapes depending on input *values* require explicit `size` parameter:

```python
# NumPy - works fine
np_result = np.nonzero(x)  # shape depends on x values

# JAX - needs size for JIT
jax_result = jnp.nonzero(x, size=10)  # must specify max size
```

Affected functions: `nonzero()`, `where()`, `unique()`, `argwhere()`, `flatnonzero()`

### Extended Dtypes

JAX supports additional dtypes for hardware acceleration:
- **`bfloat16`** - Brain floating point (TPU-optimized)
- **`float8_e4m3fn`, `float8_e5m2`** - 8-bit floating point types
- **`int4`, `uint4`** - 4-bit integer types
- **`int2`, `uint2`** - 2-bit integer types

**Sources:** [docs/jax.numpy.rst:8-32](), [jax/_src/numpy/lax_numpy.py:15-25](), [jax/_src/dtypes.py:1-250]()

## Array API Standard Compatibility

Starting with JAX v0.4.32, `jax.Array` and `jax.numpy` are compatible with the Python Array API Standard. Access the Array API namespace via:

```python
def f(x):
    nx = x.__array_namespace__()
    return nx.sin(x) ** 2 + nx.cos(x) ** 2
```

JAX departs from the standard in areas related to mutability, as JAX arrays are immutable.

**Sources:** [docs/jax.numpy.rst:536-568]()

---

# Page: NumPy API Implementation

# NumPy API Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/jax.numpy.rst](docs/jax.numpy.rst)
- [jax/_src/dtypes.py](jax/_src/dtypes.py)
- [jax/_src/numpy/lax_numpy.py](jax/_src/numpy/lax_numpy.py)
- [jax/_src/numpy/reductions.py](jax/_src/numpy/reductions.py)
- [jax/_src/numpy/ufuncs.py](jax/_src/numpy/ufuncs.py)
- [jax/_src/numpy/util.py](jax/_src/numpy/util.py)
- [jax/_src/public_test_util.py](jax/_src/public_test_util.py)
- [jax/dtypes.py](jax/dtypes.py)
- [jax/numpy/__init__.py](jax/numpy/__init__.py)
- [jax/numpy/__init__.pyi](jax/numpy/__init__.pyi)
- [jax/test_util.py](jax/test_util.py)
- [tests/array_extensibility_test.py](tests/array_extensibility_test.py)
- [tests/dtypes_test.py](tests/dtypes_test.py)
- [tests/lax_numpy_operators_test.py](tests/lax_numpy_operators_test.py)
- [tests/lax_numpy_reducers_test.py](tests/lax_numpy_reducers_test.py)
- [tests/lax_numpy_test.py](tests/lax_numpy_test.py)

</details>



## Purpose and Scope

The `jax.numpy` module implements a NumPy-compatible API using primitives from `jax.lax`. This layer translates high-level NumPy operations into lower-level LAX primitives, enabling automatic differentiation, vectorization, and compilation through JAX's transformation system. NumPy operations are **not primitive** in JAX; instead, they are composite operations built from LAX primitives, which means transformation rules (gradients, batching, etc.) are automatically derived from the underlying LAX operations.

For information about the LAX primitives layer, see [LAX Primitives](#2.2). For array transformation operations (jit, grad, vmap), see [Function Transformations](#4).

**Sources**: [jax/_src/numpy/lax_numpy.py:16-25]()

## Architecture Overview

The NumPy API implementation follows a clear layered design where user-facing NumPy functions are decomposed into LAX primitive operations.

### Layer Structure

```mermaid
graph TB
    subgraph "User_Layer"
        UserCode["User Code<br/>x = jnp.array([1,2,3])<br/>y = jnp.sum(x * 2)"]
    end
    
    subgraph "jax_numpy_Module"
        MainAPI["jax/numpy/__init__.py<br/>array, asarray, sum, etc."]
        LaxNumPy["lax_numpy.py<br/>trunc, convolve, histogram,<br/>fmin, fmax, clip"]
        Ufuncs["ufuncs.py<br/>add, multiply, sin, exp,<br/>negative, floor, ceil"]
        Reductions["reductions.py<br/>_reduction(), _reduce_sum(),<br/>mean, prod, max, min"]
        Indexing["indexing.py<br/>NDIndexer, GatherIndexer,<br/>take, put, put_along_axis"]
        ArrayCreation["array_creation.py<br/>zeros, ones, empty,<br/>linspace, full"]
        TensorOps["tensor_contractions.py<br/>dot, matmul, tensordot,<br/>inner, outer, vecdot"]
        Util["util.py<br/>promote_dtypes(),<br/>promote_shapes(),<br/>ensure_arraylike()"]
    end
    
    subgraph "jax_lax_Layer"
        LAXPrimitives["jax.lax<br/>lax.add, lax.mul, lax.reduce,<br/>lax.gather, lax.scatter,<br/>lax.convert_element_type"]
    end
    
    subgraph "Transformation_Layer"
        Jaxpr["Jaxpr IR<br/>core.Jaxpr,<br/>core.ClosedJaxpr"]
    end
    
    UserCode --> MainAPI
    MainAPI --> LaxNumPy
    MainAPI --> Ufuncs
    MainAPI --> Reductions
    MainAPI --> Indexing
    MainAPI --> ArrayCreation
    MainAPI --> TensorOps
    
    LaxNumPy --> Util
    Ufuncs --> Util
    Reductions --> Util
    
    LaxNumPy --> LAXPrimitives
    Ufuncs --> LAXPrimitives
    Reductions --> LAXPrimitives
    Indexing --> LAXPrimitives
    ArrayCreation --> LAXPrimitives
    TensorOps --> LAXPrimitives
    
    LAXPrimitives --> Jaxpr
```

**Sources**: [jax/numpy/__init__.py:1-498](), [jax/_src/numpy/lax_numpy.py:1-74](), [jax/_src/numpy/ufuncs.py:1-50](), [jax/_src/numpy/reductions.py:1-50]()

### Module Organization

The implementation is organized into specialized modules:

| Module | Primary Responsibility | Key Functions/Classes | Lines |
|--------|----------------------|----------------------|-------|
| `lax_numpy.py` | Core array operations | `trunc`, `fmin`, `fmax`, `clip`, `convolve`, `correlate`, `histogram`, `histogram_bin_edges` | [jax/_src/numpy/lax_numpy.py:514-883]() |
| `ufuncs.py` | Universal functions (ufuncs) | `unary_ufunc`, `binary_ufunc` decorators; `add`, `multiply`, `sin`, `exp`, `negative`, `floor`, `ceil` | [jax/_src/numpy/ufuncs.py:66-600]() |
| `reductions.py` | Reduction operations | `_reduction()`, `_reduce_sum()`, `sum`, `mean`, `prod`, `max`, `min`, `all`, `any` | [jax/_src/numpy/reductions.py:94-236]() |
| `indexing.py` | Advanced indexing | `NDIndexer`, `GatherIndexer`, `ParsedIndex`, `IndexType`, `take`, `put`, `put_along_axis` | [jax/_src/numpy/indexing.py:59-257]() |
| `array_creation.py` | Array constructors | `zeros`, `ones`, `empty`, `full`, `linspace`, `arange`, `geomspace` | [jax/_src/numpy/array_creation.py]() |
| `tensor_contractions.py` | Matrix operations | `dot`, `matmul`, `tensordot`, `inner`, `outer`, `vecdot`, `matvec`, `vecmat` | [jax/_src/numpy/tensor_contractions.py]() |
| `util.py` | Type promotion helpers | `promote_dtypes()`, `promote_shapes()`, `ensure_arraylike()`, `check_arraylike()`, `_where()` | [jax/_src/numpy/util.py:46-180]() |

**Sources**: [jax/numpy/__init__.py:27-492](), [jax/_src/numpy/lax_numpy.py:51-74](), [jax/_src/numpy/ufuncs.py:1-50](), [jax/_src/numpy/reductions.py:1-50](), [jax/_src/numpy/indexing.py:59-257]()

## Core Components

### Array Creation and Manipulation

**Title**: Array Creation Implementation Flow

```mermaid
graph LR
    subgraph "User_API"
        array["jnp.array()"]
        asarray["jnp.asarray()"]
        zeros["jnp.zeros()"]
        arange["jnp.arange()"]
    end
    
    subgraph "array_constructors"
        array_impl["array_constructors.array()<br/>device, sharding, dtype"]
        asarray_impl["array_constructors.asarray()<br/>copy parameter"]
    end
    
    subgraph "array_creation"
        zeros_impl["zeros(shape, dtype)<br/>→ lax.full(shape, 0, dtype)"]
        arange_impl["arange(start, stop, step)<br/>→ lax.iota() + offset"]
    end
    
    subgraph "LAX_Layer"
        lax_full["lax.full<br/>fill primitive"]
        lax_iota["lax.iota<br/>range primitive"]
        lax_convert["lax.convert_element_type"]
    end
    
    array --> array_impl
    asarray --> asarray_impl
    zeros --> zeros_impl
    arange --> arange_impl
    
    array_impl --> lax_convert
    zeros_impl --> lax_full
    arange_impl --> lax_iota
```

**Array manipulation operations** mapping to LAX primitives:

| `jax.numpy` Function | LAX Primitive | File Reference |
|---------------------|---------------|----------------|
| `reshape(a, shape)` | `lax.reshape` | [jax/_src/numpy/lax_numpy.py]() |
| `transpose(a, axes)` | `lax.transpose` | [jax/_src/numpy/lax_numpy.py]() |
| `concatenate(arrays, axis)` | `lax.concatenate` | [jax/_src/numpy/lax_numpy.py]() |
| `stack(arrays, axis)` | `lax.concatenate` + `expand_dims` | [jax/_src/numpy/lax_numpy.py]() |
| `split(a, indices, axis)` | `lax.slice` | [jax/_src/numpy/lax_numpy.py]() |
| `squeeze(a, axis)` | `lax.squeeze` | [jax/_src/numpy/lax_numpy.py]() |
| `expand_dims(a, axis)` | `lax.expand_dims` | [jax/_src/numpy/lax_numpy.py]() |

**Sources**: [jax/_src/numpy/array_constructors.py](), [jax/_src/numpy/array_creation.py](), [jax/_src/numpy/lax_numpy.py:51-74](), [jax/numpy/__init__.py:27-30]()

### Universal Functions (ufuncs)

Universal functions operate element-wise on arrays. JAX implements ufuncs using the `ufunc` class [jax/_src/numpy/ufunc_api.py:42-266]() with support for broadcasting, type promotion, and reduction methods.

**Title**: Ufunc Implementation Architecture

```mermaid
graph TB
    subgraph "Definition_Pattern"
        decorator["@binary_ufunc(identity=0)<br/>or @unary_ufunc"]
        func_impl["def add(x, y):<br/>  return lax.add(x, y)"]
        ufunc_obj["ufunc instance<br/>nin=2, nout=1, identity=0,<br/>reduce=_reduce_add"]
    end
    
    subgraph "ufunc_Methods"
        call["__call__(x, y)<br/>Element-wise"]
        reduce["reduce(a, axis)<br/>Reduction"]
        accumulate["accumulate(a, axis)<br/>Cumulative"]
        at["at(a, indices, b)<br/>Indexed update"]
        outer["outer(a, b)<br/>Outer product"]
    end
    
    subgraph "Implementation_Details"
        jit_inline["@jit(inline=True)"]
        promote["promote_args(x, y)"]
        lax_op["lax.add(x, y)"]
    end
    
    decorator --> ufunc_obj
    func_impl --> decorator
    
    ufunc_obj --> call
    ufunc_obj --> reduce
    ufunc_obj --> accumulate
    ufunc_obj --> at
    ufunc_obj --> outer
    
    call --> jit_inline
    jit_inline --> promote
    promote --> lax_op
```

**Concrete ufunc implementations**:

| ufunc | LAX primitive | Identity | `reduce` method | File location |
|-------|---------------|----------|----------------|---------------|
| `add` | `lax.add` | 0 | `_reduce_add` | [jax/_src/numpy/ufuncs.py]() |
| `multiply` | `lax.mul` | 1 | `_reduce_multiply` | [jax/_src/numpy/ufuncs.py]() |
| `negative` | `lax.neg` | N/A | N/A | [jax/_src/numpy/ufuncs.py:192-233]() |
| `exp` | `lax.exp` | N/A | N/A | [jax/_src/numpy/ufuncs.py:416-453]() |
| `floor` | `lax.floor` | N/A | N/A | [jax/_src/numpy/ufuncs.py:338-372]() |
| `ceil` | `lax.ceil` | N/A | N/A | [jax/_src/numpy/ufuncs.py:375-411]() |

**Ufunc creation functions**:
- `unary_ufunc(func)` [jax/_src/numpy/ufuncs.py:66-69](): Wraps unary function as `ufunc` with `nin=1, nout=1`
- `binary_ufunc(identity, reduce, accumulate, at, reduceat)` [jax/_src/numpy/ufuncs.py:72-81](): Decorator for binary ufuncs with optional methods

**Sources**: [jax/_src/numpy/ufuncs.py:66-81](), [jax/_src/numpy/ufuncs.py:192-453](), [jax/_src/numpy/ufunc_api.py:42-266]()

### Reductions

Reduction operations aggregate array elements along specified axes using the unified `_reduction()` helper [jax/_src/numpy/reductions.py:94-159]().

**Title**: Reduction Operation Implementation Flow

```mermaid
graph TB
    subgraph "User_API"
        sum["jnp.sum(a, axis, dtype,<br/>keepdims, initial, where)"]
        mean["jnp.mean(a, axis, dtype,<br/>keepdims, where)"]
        max_fn["jnp.max(a, axis,<br/>keepdims, initial, where)"]
        any_fn["jnp.any(a, axis,<br/>keepdims, where)"]
    end
    
    subgraph "Wrapper_Functions"
        reduce_sum["_reduce_sum()<br/>@api.jit(static_argnames)"]
        reduce_mean["_mean()"]
    end
    
    subgraph "Core_Logic"
        reduction["_reduction(a, name, op, init_val,<br/>has_identity, preproc, bool_op,<br/>upcast_f16_for_computation,<br/>axis, dtype, keepdims,<br/>initial, where_, parallel_reduce,<br/>promote_integers)"]
    end
    
    subgraph "Processing_Pipeline"
        step1["1. ensure_arraylike(name, a)"]
        step2["2. check_where(name, where_)"]
        step3["3. preproc(a) if preproc"]
        step4["4. _reduction_dims(a, axis)"]
        step5["5. Determine result_dtype"]
        step6["6. _upcast_f16(result_dtype)"]
        step7["7. lax.convert_element_type(a, dtype)"]
        step8["8. _where(where_, a, init_val)"]
        step9["9. lax.reduce(a, init_val, op, dims)"]
        step10["10. Apply initial if specified"]
        step11["11. lax.expand_dims if keepdims"]
        step12["12. lax.convert_element_type to result_dtype"]
    end
    
    sum --> reduce_sum
    mean --> reduce_mean
    max_fn --> reduction
    any_fn --> reduction
    
    reduce_sum --> reduction
    reduce_mean --> reduction
    
    reduction --> step1
    step1 --> step2
    step2 --> step3
    step3 --> step4
    step4 --> step5
    step5 --> step6
    step6 --> step7
    step7 --> step8
    step8 --> step9
    step9 --> step10
    step10 --> step11
    step11 --> step12
```

**Concrete reduction implementations**:

| `jax.numpy` Function | LAX operation | Identity value | Preprocessing function | File location |
|---------------------|---------------|----------------|----------------------|---------------|
| `sum(a)` | `lax.add` | 0 | `_cast_to_numeric` | [jax/_src/numpy/reductions.py:221-236]() |
| `prod(a)` | `lax.mul` | 1 | `_cast_to_numeric` | [jax/_src/numpy/reductions.py:238-253]() |
| `max(a)` | `lax.max` | `-inf` | None | [jax/_src/numpy/reductions.py]() |
| `min(a)` | `lax.min` | `+inf` | None | [jax/_src/numpy/reductions.py]() |
| `all(a)` | `lax.bitwise_and` | `True` | `_cast_to_bool` | [jax/_src/numpy/reductions.py]() |
| `any(a)` | `lax.bitwise_or` | `False` | `_cast_to_bool` | [jax/_src/numpy/reductions.py]() |
| `mean(a)` | `lax.add` then divide | N/A | `_cast_to_numeric` | [jax/_src/numpy/reductions.py]() |

**Helper functions** in [jax/_src/numpy/reductions.py]():
- `_reduction(a, name, op, init_val, ...)` [jax/_src/numpy/reductions.py:94-159](): Core implementation
- `_reduction_dims(a, axis)` [jax/_src/numpy/reductions.py:164-177](): Canonicalizes axis specification
- `_reduction_init_val(a, init_val)` [jax/_src/numpy/reductions.py:179-194](): Converts identity to array
- `_cast_to_bool(operand)` [jax/_src/numpy/reductions.py:196-199](): Boolean conversion for logical ops
- `_cast_to_numeric(operand)` [jax/_src/numpy/reductions.py:201-202](): Promotes to numeric type
- `_upcast_f16(dtype)` [jax/_src/numpy/reductions.py:62-65](): Upcasts float16/bfloat16 to float32
- `check_where(name, where)` [jax/_src/numpy/reductions.py:82-90](): Validates `where` mask

**Sources**: [jax/_src/numpy/reductions.py:94-159](), [jax/_src/numpy/reductions.py:164-202](), [jax/_src/numpy/reductions.py:221-253]()

### Advanced Indexing

JAX implements NumPy's indexing semantics through the `NDIndexer` class [jax/_src/numpy/indexing.py:178-257](), which parses indices and generates `lax.gather`/`lax.scatter` operations.

**Title**: Advanced Indexing Implementation

```mermaid
graph TB
    subgraph "User_Operations"
        getitem["arr[idx]<br/>__getitem__"]
        at_set["arr.at[idx].set(val)<br/>Functional update"]
    end
    
    subgraph "Index_Parsing"
        raw_indices["Raw indices:<br/>int, slice, array, bool"]
        eliminate_list["eliminate_deprecated_list_indexing()"]
        parse_indices["_parse_indices(shape, indices)<br/>→ list[ParsedIndex]"]
    end
    
    subgraph "NDIndexer_Class"
        from_raw["NDIndexer.from_raw_indices(shape, indices)"]
        indexer_obj["NDIndexer<br/>shape: Shape<br/>indices: list[ParsedIndex]"]
        expand_bool["expand_bool_indices(indexer)<br/>bool → integer arrays"]
        to_gather["to_gather(indexer)<br/>→ GatherIndexer"]
    end
    
    subgraph "Gather_Scatter"
        gather_indexer["GatherIndexer<br/>gather_indices: Array<br/>dnums: GatherDimensionNumbers"]
        lax_gather["lax.gather(operand, indices, dnums)"]
        lax_scatter["lax.scatter(operand, indices, updates, dnums)"]
    end
    
    subgraph "IndexType_Enum"
        NONE["IndexType.NONE<br/>newaxis"]
        SLICE["IndexType.SLICE<br/>slice object"]
        ELLIPSIS["IndexType.ELLIPSIS<br/>..."]
        INTEGER["IndexType.INTEGER<br/>int index"]
        BOOLEAN["IndexType.BOOLEAN<br/>bool mask"]
        ARRAY["IndexType.ARRAY<br/>int array"]
    end
    
    getitem --> raw_indices
    at_set --> raw_indices
    
    raw_indices --> eliminate_list
    eliminate_list --> parse_indices
    
    parse_indices --> from_raw
    from_raw --> indexer_obj
    indexer_obj --> expand_bool
    expand_bool --> to_gather
    
    to_gather --> gather_indexer
    gather_indexer --> lax_gather
    gather_indexer --> lax_scatter
    
    parse_indices -.determines.-> NONE
    parse_indices -.determines.-> SLICE
    parse_indices -.determines.-> ELLIPSIS
    parse_indices -.determines.-> INTEGER
    parse_indices -.determines.-> BOOLEAN
    parse_indices -.determines.-> ARRAY
```

**Core indexing classes and functions**:

| Component | Type | Purpose | File location |
|-----------|------|---------|---------------|
| `IndexType` | `enum.Enum` | Classifies indices: `NONE`, `SLICE`, `ELLIPSIS`, `INTEGER`, `BOOLEAN`, `ARRAY` | [jax/_src/numpy/indexing.py:59-108]() |
| `ParsedIndex` | `NamedTuple` | Stores `index_type: IndexType`, `consumed_axes: int`, `value: Any` | [jax/_src/numpy/indexing.py:110-115]() |
| `NDIndexer` | class | Main abstraction with `shape`, `indices`, `int_indexer_shape` | [jax/_src/numpy/indexing.py:178-257]() |
| `GatherIndexer` | `NamedTuple` | Low-level spec: `gather_indices`, `dnums: GatherDimensionNumbers` | [jax/_src/numpy/indexing.py]() |
| `_parse_indices()` | function | Parses raw indices into `list[ParsedIndex]` | [jax/_src/numpy/indexing.py]() |
| `expand_bool_indices()` | function | Converts boolean masks to integer arrays via `jnp.where` | [jax/_src/numpy/indexing.py]() |

**Indexing lowering strategies**:

| Strategy | When used | LAX operation | Description |
|----------|-----------|---------------|-------------|
| `STATIC_SLICE` | Static integer/slice indices | Compiled directly | No runtime overhead |
| `DYNAMIC_SLICE` | Simple dynamic slices | `lax.dynamic_slice` | Runtime slice with fixed shape |
| `GATHER` | Integer/boolean arrays | `lax.gather` | Advanced indexing |
| `SCATTER` | Updates via `.at[]` | `lax.scatter` | Functional array updates |

**Sources**: [jax/_src/numpy/indexing.py:59-257](), [jax/_src/numpy/indexing.py:178-257](), [tests/lax_numpy_indexing_test.py:71-188]()

### Type Promotion and Broadcasting

**Title**: Type and Shape Promotion Implementation

```mermaid
graph LR
    subgraph "Type_Promotion"
        inputs["Input arrays/scalars"]
        lattice["dtypes.lattice_result_type(*args)<br/>→ (to_dtype, weak_type)"]
        convert["lax._convert_element_type(x, dtype, weak)"]
        output["Promoted arrays"]
    end
    
    subgraph "Shape_Promotion"
        input_shapes["Input shapes"]
        check_config["config.numpy_rank_promotion<br/>allow/warn/raise"]
        broadcast_shapes["lax.broadcast_shapes(*shapes)"]
        broadcast_to_rank["lax.broadcast_to_rank(arg, result_rank)"]
        promoted_shapes["Arrays with compatible shapes"]
    end
    
    subgraph "Specialized_Promotions"
        inexact["promote_dtypes_inexact(*args)<br/>→ dtypes.to_inexact_dtype()"]
        numeric["promote_dtypes_numeric(*args)<br/>→ dtypes.to_numeric_dtype()"]
        complex_fn["promote_dtypes_complex(*args)<br/>→ dtypes.to_complex_dtype()"]
    end
    
    inputs --> lattice
    lattice --> convert
    convert --> output
    
    input_shapes --> check_config
    check_config --> broadcast_shapes
    broadcast_shapes --> broadcast_to_rank
    broadcast_to_rank --> promoted_shapes
```

**Type promotion functions** [jax/_src/numpy/util.py:79-116]():

| Function | Implementation | Output constraint | Usage |
|----------|----------------|-------------------|-------|
| `promote_dtypes(*args)` | `lattice_result_type(*args)` then convert | Lattice result type | General element-wise ops |
| `promote_dtypes_inexact(*args)` | Promote via `to_inexact_dtype()` | float or complex | Requires inexact arithmetic |
| `promote_dtypes_numeric(*args)` | Promote via `to_numeric_dtype()` | Non-boolean | Numeric operations |
| `promote_dtypes_complex(*args)` | Promote via `to_complex_dtype()` | Complex dtype | Complex-specific ops |

**Shape promotion** via `promote_shapes(fun_name, *args)` [jax/_src/numpy/util.py:46-61]():
1. Check if all args have same rank → use `lax` promotion (no rank change)
2. Check if all nonscalar ranks are same → use `lax` scalar promotion
3. Otherwise check `config.numpy_rank_promotion`:
   - `"allow"`: Perform rank promotion
   - `"warn"`: Emit warning and promote
   - `"raise"`: Raise `ValueError`
4. Call `lax.broadcast_shapes(*shapes)` to compute result shape
5. Call `lax.broadcast_to_rank(arg, result_rank)` for each arg

**Helper functions** [jax/_src/numpy/util.py]():

| Function | Purpose | File location |
|----------|---------|---------------|
| `ensure_arraylike(fun_name, *args)` | Validates and converts to arrays | [jax/_src/numpy/util.py:137-152]() |
| `check_arraylike(fun_name, *args)` | Type checking only | [jax/_src/numpy/util.py:164-180]() |
| `_where(condition, x, y)` | Conditional select helper | [jax/_src/numpy/util.py]() |
| `_broadcast_to(arr, shape)` | Shape broadcasting | [jax/_src/numpy/util.py]() |

**Sources**: [jax/_src/numpy/util.py:46-116](), [jax/_src/numpy/util.py:137-180](), [jax/_src/dtypes.py:459-530]()

## Implementation Patterns

### Pattern: NumPy Function → LAX Primitive Decomposition

Most NumPy operations follow a standard decomposition pattern:

```mermaid
graph TB
    subgraph "Standard Pattern"
        user_fn["@export<br/>@api.jit<br/>def numpy_fn(x, y)"]
        validate["ensure_arraylike()<br/>check inputs"]
        promote["promote_dtypes()<br/>promote_shapes()"]
        lax_call["lax.primitive_op()"]
        return_val["return Array"]
    end
    
    subgraph "Example: jnp.fmin"
        fmin_def["@export<br/>@api.jit<br/>def fmin(x1, x2)"]
        fmin_logic["where(<br/>  less(x1, x2) | isnan(x2),<br/>  x1, x2<br/>)"]
        fmin_lax["lax.select<br/>lax.lt<br/>lax.ne"]
    end
    
    subgraph "Example: jnp.trunc"
        trunc_def["@api.jit<br/>def trunc(x)"]
        trunc_check["if integral: return x"]
        trunc_logic["where(<br/>  lt(x, 0),<br/>  ceil(x), floor(x)<br/>)"]
        trunc_lax["lax.select<br/>lax.lt<br/>lax.ceil, lax.floor"]
    end
    
    user_fn --> validate
    validate --> promote
    promote --> lax_call
    lax_call --> return_val
    
    fmin_def --> fmin_logic
    fmin_logic --> fmin_lax
    
    trunc_def --> trunc_check
    trunc_check --> trunc_logic
    trunc_logic --> trunc_lax
```

**Examples from codebase**:

1. **`fmin(x1, x2)`** [jax/_src/numpy/lax_numpy.py:222-269]():
   ```
   fmin(x1, x2) = where(less(x1, x2) | isnan(x2), x1, x2)
                 → lax.select(lax.lt(...) | lax.ne(...), x1, x2)
   ```

2. **`trunc(x)`** [jax/_src/numpy/lax_numpy.py:514-546]():
   ```
   trunc(x) = where(lt(x, 0), ceil(x), floor(x))
            → lax.select(lax.lt(x, 0), lax.ceil(x), lax.floor(x))
   ```

3. **`convolve(a, v)`** [jax/_src/numpy/lax_numpy.py:589-662]():
   ```
   convolve → flip array → lax_conv.conv_general_dilated()
   ```

**Sources**: [jax/_src/numpy/lax_numpy.py:222-269](), [jax/_src/numpy/lax_numpy.py:514-546](), [jax/_src/numpy/lax_numpy.py:589-662]()

### Pattern: Reduction Operations

Reductions follow a unified pattern through the `_reduction()` helper:

```mermaid
graph TB
    reduce_fn["jnp.sum/prod/max/min"]
    static_jit["@api.jit<br/>static_argnames"]
    reduction_helper["_reduction(a, name, op, init_val,<br/>  axis, dtype, keepdims,<br/>  initial, where, ...)"]
    
    steps["1. Validate inputs<br/>2. Apply preprocessing<br/>3. Compute reduction dims<br/>4. Promote dtype<br/>5. Apply where mask<br/>6. lax.reduce(op, init)<br/>7. Apply initial value<br/>8. Reshape if keepdims<br/>9. Convert dtype"]
    
    lax_reduce["lax.reduce(a, init_val, op, dims)"]
    
    reduce_fn --> static_jit
    static_jit --> reduction_helper
    reduction_helper --> steps
    steps --> lax_reduce
```

**Common operations**: `sum`, `prod`, `mean`, `max`, `min`, `all`, `any`, `var`, `std`, with nan-aware variants (`nansum`, `nanmean`, etc.)

**Sources**: [jax/_src/numpy/reductions.py:94-159](), [jax/_src/numpy/reductions.py:221-236]()

### Pattern: Universal Functions

Ufuncs use decorators to add reduction and accumulation methods:

```mermaid
graph TB
    define["def operation(x, y):<br/>  return lax.primitive(x, y)"]
    decorator["@binary_ufunc(<br/>  identity=...,<br/>  reduce=...,<br/>)"]
    ufunc_obj["ufunc object with:<br/>- __call__<br/>- reduce<br/>- accumulate<br/>- at<br/>- outer"]
    jit_inline["@jit(inline=True)<br/>for compilation"]
    
    define --> decorator
    decorator --> jit_inline
    jit_inline --> ufunc_obj
```

**Ufunc methods** [jax/_src/numpy/ufunc_api.py]():
- `reduce()`: Reduction along axis
- `accumulate()`: Cumulative operation
- `at()`: In-place-style updates (functional)
- `outer()`: Outer product operation

**Sources**: [jax/_src/numpy/ufuncs.py:66-82](), [jax/_src/numpy/ufunc_api.py]()

## Differences from NumPy

JAX's NumPy implementation differs from standard NumPy in several key ways:

### Immutability and Functional Updates

**NumPy (in-place)**:
```python
x[i] = y  # Mutates x
```

**JAX (functional)**:
```python
x = x.at[i].set(y)  # Returns new array
```

The `.at[]` property provides functional alternatives: `set()`, `add()`, `mul()`, `min()`, `max()`, `get()`.

**Sources**: [docs/jax.numpy.rst:13-17](), [jax/_src/ops/scatter.py:42-149]()

### Views vs Copies

NumPy often returns views; JAX returns copies (though XLA optimizes them away during compilation).

**Operations affected**: `transpose`, `reshape`, `squeeze`, `expand_dims`, `ravel`

**Sources**: [docs/jax.numpy.rst:19-22]()

### Type Promotion

JAX is less aggressive with float64 promotion than NumPy:

- Controlled by `jax_enable_x64` config flag
- Default behavior promotes to float32/int32
- Explicit dtype specifications override defaults

**Key config**: `jax_numpy_rank_promotion` (allow/warn/raise) for implicit rank promotion

**Sources**: [docs/jax.numpy.rst:24-26](), [jax/_src/numpy/util.py:64-76]()

### Data-Dependent Shapes

Operations with dynamic output shapes require `size` parameter for JIT:

| Function | Requirement | Example |
|----------|-------------|---------|
| `nonzero()` | size parameter | `jnp.nonzero(x, size=10)` |
| `unique()` | size parameter | `jnp.unique(x, size=5)` |
| `argwhere()` | size parameter | `jnp.argwhere(x, size=20)` |

**Sources**: [docs/jax.numpy.rst:27-31](), [jax/_src/numpy/lax_numpy.py:335-404]()

### Static vs Dynamic Indexing

JAX distinguishes between static and dynamic indices for optimization:

```mermaid
graph LR
    indexing["arr[idx]"]
    
    subgraph "Index Strategy"
        static["STATIC_SLICE<br/>Compiled into computation"]
        dynamic["DYNAMIC_SLICE<br/>Runtime slicing"]
        gather["GATHER<br/>Advanced indexing"]
    end
    
    static_check{"Static integer<br/>or slice?"}
    dynamic_check{"Simple slice?"}
    
    indexing --> static_check
    static_check -->|Yes| static
    static_check -->|No| dynamic_check
    dynamic_check -->|Yes| dynamic
    dynamic_check -->|No| gather
```

**Sources**: [jax/_src/numpy/indexing.py:440-474](), [tests/lax_numpy_indexing_test.py:444-490]()

### Precision and Numerical Behavior

- **Float16/bfloat16**: May be upcast to float32 for intermediate computations
- **Default precision**: Controlled by `jax_default_matmul_precision` config
- **Complex numbers**: Ordering operations raise errors (no implicit comparison)

**Sources**: [jax/_src/numpy/reductions.py:62-65](), [jax/_src/numpy/reductions.py:134-137](), [jax/_src/numpy/lax_numpy.py:833-850]()

## Key Configuration Options

JAX's NumPy implementation behavior is controlled by several configuration flags:

| Config Flag | Values | Effect | Default |
|-------------|--------|--------|---------|
| `jax_enable_x64` | bool | Enable 64-bit dtypes | False |
| `jax_numpy_rank_promotion` | allow/warn/raise | Control implicit rank promotion | warn |
| `jax_numpy_dtype_promotion` | standard/strict | Dtype promotion semantics | standard |
| `jax_default_matmul_precision` | default/high/highest | Matrix multiply precision | default |

**Sources**: [jax/_src/numpy/util.py:58-76](), [docs/jax.numpy.rst:24-26]()

## Testing Infrastructure

The NumPy implementation has extensive test coverage:

**Test files**:
- `tests/lax_numpy_test.py` [tests/lax_numpy_test.py:1-50](): Core NumPy API tests (907 lines of test definitions)
- `tests/lax_numpy_indexing_test.py` [tests/lax_numpy_indexing_test.py:1-50](): Indexing operations (131 lines)
- `tests/lax_numpy_reducers_test.py` [tests/lax_numpy_reducers_test.py:1-50](): Reduction operations (47 lines)
- `tests/lax_numpy_operators_test.py` [tests/lax_numpy_operators_test.py:1-50](): Element-wise operators (28 lines)

**Test infrastructure** [tests/lax_numpy_test.py:173-184]():
- `_GetArgsMaker()`: Generate test arguments with RNG
- `_CheckAgainstNumpy()`: Compare JAX output to NumPy
- `_CompileAndCheck()`: Verify JIT compilation correctness
- `OpRecord`: Named tuple for test case specification

**Example test pattern**:
```mermaid
graph LR
    op_record["OpRecord<br/>(name, dtypes, shapes, rng)"]
    test_gen["@jtu.sample_product"]
    args_maker["lambda: [rng(shape, dtype)]"]
    np_fun["np_fun = lambda x: np.op(x)"]
    jnp_fun["jnp_fun = lambda x: jnp.op(x)"]
    check["_CheckAgainstNumpy()"]
    compile["_CompileAndCheck()"]
    
    op_record --> test_gen
    test_gen --> args_maker
    args_maker --> np_fun
    args_maker --> jnp_fun
    np_fun --> check
    jnp_fun --> check
    jnp_fun --> compile
```

**Sources**: [tests/lax_numpy_test.py:141-175](), [tests/lax_numpy_test.py:176-184]()

---

# Page: Random Number Generation

# Random Number Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/jax.random.rst](docs/jax.random.rst)
- [jax/_src/prng.py](jax/_src/prng.py)
- [jax/_src/random.py](jax/_src/random.py)
- [jax/random.py](jax/random.py)
- [tests/random_lax_test.py](tests/random_lax_test.py)
- [tests/random_test.py](tests/random_test.py)

</details>



JAX implements pseudo-random number generation (PRNG) through a functional, stateless system where random state is passed explicitly as arguments rather than maintained as mutable global state. The core abstraction is `PRNGKeyArray`, an array subclass that encapsulates both PRNG implementation details and key data.

The PRNG system consists of four main components:

1. **Key Arrays**: `PRNGKeyArray` objects with extended dtypes (`key<fry>`, `key<rbg>`) that wrap uint32 key data
2. **Key Operations**: `random.key()`, `random.split()`, `random.fold_in()` for key lifecycle management
3. **PRNG Implementations**: Pluggable backends via `PRNGImpl` interface (threefry2x32, rbg, unsafe_rbg)
4. **Samplers**: Distribution functions (`uniform`, `normal`, etc.) built atop `random_bits_p` primitive

All random operations are deterministic given the same key, fully compatible with `jax.jit`, `jax.vmap`, and `jax.grad`, and designed for parallel execution without coordination.

**Sources:** [jax/random.py:15-202](), [jax/_src/random.py:66-132](), [jax/_src/prng.py:78-126]()

## System Architecture

### Three-Layer Architecture

The PRNG system is organized in three layers:

**Diagram: PRNG System Layers**
```mermaid
graph TB
    subgraph Layer1["User API Layer (jax.random)"]
        key["random.key()"]
        split["random.split()"]
        fold_in["random.fold_in()"]
        uniform["random.uniform()"]
        normal["random.normal()"]
        gamma["random.gamma()"]
        bits["random.bits()"]
        key_data["random.key_data()"]
        wrap["random.wrap_key_data()"]
    end
    
    subgraph Layer2["Implementation Layer (jax._src.prng)"]
        PRNGKeyArray["PRNGKeyArray"]
        KeyTy["KeyTy (extended dtype)"]
        PRNGImpl["PRNGImpl (NamedTuple)"]
        threefry_impl["threefry_prng_impl"]
        rbg_impl["rbg_prng_impl"]
        unsafe_rbg_impl["unsafe_rbg_prng_impl"]
    end
    
    subgraph Layer3["Primitive Layer (jax._src.prng)"]
        random_seed_p["random_seed_p"]
        random_split_p["random_split_p"]
        random_fold_in_p["random_fold_in_p"]
        random_bits_p["random_bits_p"]
        random_wrap_p["random_wrap_p"]
        random_unwrap_p["random_unwrap_p"]
    end
    
    key --> random_seed_p
    split --> random_split_p
    fold_in --> random_fold_in_p
    uniform --> random_bits_p
    normal --> random_bits_p
    gamma --> random_bits_p
    bits --> random_bits_p
    key_data --> random_unwrap_p
    wrap --> random_wrap_p
    
    PRNGKeyArray --> KeyTy
    PRNGKeyArray --> PRNGImpl
    PRNGImpl --> threefry_impl
    PRNGImpl --> rbg_impl
    PRNGImpl --> unsafe_rbg_impl
    
    random_seed_p --> PRNGImpl
    random_split_p --> PRNGImpl
    random_fold_in_p --> PRNGImpl
    random_bits_p --> PRNGImpl
```

**Layer 1 (User API)**: Public functions in `jax.random` module provide high-level interface for key management and sampling. All functions accept `ArrayLike` keys and perform dtype validation.

**Layer 2 (Implementation)**: `PRNGKeyArray` class wraps key data with PRNG implementation. `PRNGImpl` interface defines required operations. Multiple implementations registered in `prng.prngs` dict.

**Layer 3 (Primitives)**: Core JAX primitives with abstract evaluation, JIT lowering, and batching rules. These primitives are the fundamental operations that transformations like `jit`, `vmap`, and `grad` understand.

**Sources:** [jax/_src/prng.py:78-126](), [jax/_src/random.py:123-132](), [jax/random.py:207-255]()

### Key Design Properties

| Property | Description | Benefit |
|----------|-------------|---------|
| **Stateless** | PRNG keys are immutable; operations return new keys | Thread-safe, no hidden global state |
| **Deterministic** | Same key + operation always produces same output | Perfect reproducibility |
| **Splittable** | `split()` generates independent subkeys from parent | Parallel random generation without coordination |
| **Typed** | Keys carry PRNG implementation in their `dtype` | No ambiguity about which PRNG is used |
| **Functional** | Pure functions with explicit key arguments | Composable with `jit`, `vmap`, `grad` |

**Sources:** [jax/random.py:30-115](), [jax/_src/prng.py:145-170]()

## PRNGKeyArray Structure

### Typed Keys (Recommended)

`PRNGKeyArray` is a JAX array subclass that wraps random state and PRNG implementation. Created via `jax.random.key()`:

```python
key = jax.random.key(seed=42)  # dtype: key<fry> (threefry2x32)
key = jax.random.key(seed=42, impl='rbg')  # dtype: key<rbg>
```

**Diagram: PRNGKeyArray Structure**
```mermaid
graph TB
    PRNGKeyArray["PRNGKeyArray"]
    
    PRNGKeyArray --> impl["_impl: PRNGImpl"]
    PRNGKeyArray --> base["_base_array: jax.Array"]
    PRNGKeyArray --> consumed["_consumed: bool or ndarray"]
    PRNGKeyArray --> source["_source_info: SourceInfo or None"]
    
    impl --> seed["seed: Callable"]
    impl --> split["split: Callable"]
    impl --> random_bits["random_bits: Callable"]
    impl --> fold_in["fold_in: Callable"]
    impl --> key_shape["key_shape: tuple"]
    impl --> name["name: str"]
    impl --> tag["tag: str"]
    
    base --> base_dtype["dtype: uint32"]
    base --> base_shape["shape: (..., *key_shape)"]
    
    PRNGKeyArray --> dtype_prop["dtype property returns KeyTy"]
    dtype_prop --> KeyTy["KeyTy(_impl=PRNGImpl)"]
```

The `PRNGKeyArray` class inherits from `jax.Array` but restricts operations to those appropriate for PRNG keys (no arithmetic). The `_base_array` field holds the actual uint32 key data with shape `(*batch_dims, *impl.key_shape)`. The `dtype` property returns a `KeyTy` instance that encapsulates the implementation.

**Sources:** [jax/_src/prng.py:145-303](), [jax/_src/prng.py:459-482]()

### Key Attributes and Methods

| Attribute/Method | Type | Description |
|------------------|------|-------------|
| `._impl` | `PRNGImpl` | PRNG implementation instance |
| `._base_array` | `jax.Array` | Underlying uint32 array with shape `(*batch_shape, *key_shape)` |
| `._consumed` | `bool` or `np.ndarray` | Key reuse tracking state |
| `._source_info` | `SourceInfo` or `None` | Debug information for error reporting |
| `.dtype` | `KeyTy` | Extended dtype property returning `KeyTy(_impl)` |
| `.shape` | `tuple[int, ...]` | Logical shape, equal to `_base_array.shape[:-len(key_shape)]` |
| `.size` | `int` | Product of shape dimensions |
| `.ndim` | `int` | Number of dimensions in logical shape |
| `.device` | `Device` | Device where `_base_array` resides |
| `.sharding` | `Sharding` | Logical sharding from `_base_array.sharding` |
| `.copy()` | `PRNGKeyArray` | Returns new `PRNGKeyArray` with copied `_base_array` |
| `.block_until_ready()` | `PRNGKeyArray` | Blocks until `_base_array` is ready, returns self |

**Sources:** [jax/_src/prng.py:189-302]()

### Legacy Keys (Backward Compatibility)

Raw uint32 arrays created via `jax.random.PRNGKey()`. Shape `(2,)` for threefry, no impl info in dtype:

```python
key = jax.random.PRNGKey(seed=42)  # dtype: uint32, shape: (2,)
# Automatically wrapped to PRNGKeyArray when passed to random functions
```

Legacy keys trigger warnings/errors based on `jax_legacy_prng_key` config (`'allow'`, `'warn'`, `'error'`).

**Sources:** [jax/_src/random.py:72-114](), [jax/_src/random.py:222-248](), [jax/random.py:68-77]()

## Key Operations

### Core Key Functions

**Diagram: Key Operations and Primitives**
```mermaid
graph TB
    subgraph Creation["Key Creation"]
        key_fn["random.key(seed, impl)"]
        key_fn --> validate1["Validate scalar seed"]
        validate1 --> random_seed_p["random_seed_p.bind(seeds_arr, impl)"]
        random_seed_p --> seed_impl["random_seed_impl(seeds, impl)"]
        seed_impl --> iterated_vmap1["iterated_vmap_unary(ndim, impl.seed)"]
        iterated_vmap1 --> base_arr1["base_arr: uint32 array"]
        base_arr1 --> wrap1["PRNGKeyArray(impl, base_arr)"]
    end
    
    subgraph Splitting["Key Splitting"]
        split_fn["random.split(key, num)"]
        split_fn --> check_key1["_check_prng_key(key)"]
        check_key1 --> random_split_p["random_split_p.bind(keys, shape)"]
        random_split_p --> split_impl["random_split_impl(keys, shape)"]
        split_impl --> iterated_vmap2["iterated_vmap_unary(ndim, impl.split)"]
        iterated_vmap2 --> base_arr2["base_arr with shape (*key.shape, *num)"]
        base_arr2 --> wrap2["PRNGKeyArray(impl, base_arr)"]
    end
    
    subgraph Folding["Key Folding"]
        fold_fn["random.fold_in(key, data)"]
        fold_fn --> check_key2["_check_prng_key(key)"]
        check_key2 --> validate2["Validate scalar data"]
        validate2 --> random_fold_in_p["random_fold_in_p.bind(keys, msgs)"]
        random_fold_in_p --> fold_impl["random_fold_in_impl(keys, msgs)"]
        fold_impl --> iterated_vmap3["iterated_vmap_binary_bcast(impl.fold_in)"]
        iterated_vmap3 --> base_arr3["base_arr with broadcast shape"]
        base_arr3 --> wrap3["PRNGKeyArray(impl, base_arr)"]
    end
```

Each operation follows a pattern: user function validates inputs, binds to primitive with abstract evaluation, implementation calls impl-specific operation with automatic vmapping for batch dimensions, wraps result in `PRNGKeyArray`.

**Sources:** [jax/_src/random.py:190-293](), [jax/_src/prng.py:549-672]()

### Key Operation Reference

| Function | Signature | Primitive | Purpose |
|----------|-----------|-----------|---------|
| `key()` | `key(seed: int, impl: str) → PRNGKeyArray` | `random_seed_p` | Create key from integer seed |
| `split()` | `split(key: Array, num: int \| tuple) → PRNGKeyArray` | `random_split_p` | Generate independent subkeys |
| `fold_in()` | `fold_in(key: Array, data: int) → PRNGKeyArray` | `random_fold_in_p` | Derive key by mixing in data |
| `key_data()` | `key_data(keys: Array) → Array` | `random_unwrap_p` | Extract underlying uint32 data |
| `wrap_key_data()` | `wrap_key_data(arr: Array, impl: str) → PRNGKeyArray` | `random_wrap_p` | Create key from uint32 array |

**Sources:** [jax/_src/random.py:202-336](), [jax/_src/prng.py:561-801]()

### Usage Patterns

**Sequential Key Splitting (Most Common):**
```python
key = jax.random.key(0)
for i in range(num_steps):
    key, subkey = jax.random.split(key)
    # Use subkey for random operations
    samples = jax.random.normal(subkey, shape=(batch_size,))
```

**Parallel Key Generation:**
```python
key = jax.random.key(0)
keys = jax.random.split(key, num=1000)  # Shape: (1000,)
# Use each key independently in parallel computations
```

**Folding in Iteration Counter:**
```python
key = jax.random.key(0)
for i in range(num_steps):
    step_key = jax.random.fold_in(key, i)
    # step_key is deterministic function of key and i
```

**Sources:** [jax/random.py:23-28](), [tests/random_test.py:119-131]()

## PRNG Implementations

### PRNGImpl Interface

The `PRNGImpl` class is a `NamedTuple` defining the interface that all PRNG implementations must satisfy:

**Diagram: PRNGImpl Interface**
```mermaid
graph TB
    PRNGImpl["PRNGImpl (NamedTuple)"]
    
    PRNGImpl --> key_shape["key_shape: tuple[int, ...]"]
    PRNGImpl --> seed["seed: Callable"]
    PRNGImpl --> split["split: Callable"]
    PRNGImpl --> random_bits["random_bits: Callable"]
    PRNGImpl --> fold_in["fold_in: Callable"]
    PRNGImpl --> name["name: str"]
    PRNGImpl --> tag["tag: str"]
    
    key_shape --> ks_desc["Shape of raw key data<br/>threefry: (2,)<br/>rbg: (4,)"]
    seed --> seed_desc["Signature: seed(int[]) -> uint32[*key_shape]"]
    split --> split_desc["Signature: split(uint32[*key_shape], shape) -> uint32[*shape, *key_shape]"]
    random_bits --> bits_desc["Signature: random_bits(uint32[*key_shape], bit_width, shape) -> uint[*shape]"]
    fold_in --> fold_desc["Signature: fold_in(uint32[*key_shape], int[]) -> uint32[*key_shape]"]
    name --> name_desc["Full name used in prng.prngs dict"]
    tag --> tag_desc["Short identifier for dtype name<br/>threefry: 'fry'<br/>rbg: 'rbg'"]
```

Implementations are registered via `register_prng(impl)` which adds them to the global `prng.prngs` dictionary. The `default_prng_impl()` function returns the implementation specified by `jax_default_prng_impl` config.

**Sources:** [jax/_src/prng.py:80-125]()

### Implementation Registry

PRNG implementations are registered in `prng.prngs` dictionary by name:

```python
# From jax._src.prng
prngs: dict[str, PRNGImpl] = {}

def register_prng(impl: PRNGImpl):
    prngs[impl.name] = impl
```

Available implementations: `'threefry2x32'` (default), `'rbg'`, `'unsafe_rbg'`.

**Sources:** [jax/_src/prng.py:120-126](), [jax/_src/random.py:123-131]()

### Implementation Comparison

| Implementation | Key Derivation | Generation | Randomness Testing | Platform Consistency | TPU Performance | Sharding Support |
|----------------|----------------|------------|-------------------|---------------------|-----------------|------------------|
| **threefry2x32** | Threefry hash | Threefry hash | ✓ Tested (BigCrush) | ✓ Identical everywhere | Moderate | `jax_threefry_partitionable=True` |
| **rbg** | Threefry hash | XLA RBG | Partial (generation only) | ✗ Platform-dependent | ✓ Fast | XLA flag required |
| **unsafe_rbg** | XLA RBG | XLA RBG | ✗ Untested | ✗ Platform-dependent | ✓ Fastest | XLA flag required |

**Sources:** [jax/random.py:119-202]()

### Selecting Implementation

```python
# Method 1: Per-key selection
key = jax.random.key(42, impl='threefry2x32')

# Method 2: Context manager (temporary)
with jax.default_prng_impl('rbg'):
    key = jax.random.key(42)

# Method 3: Global config (persistent)
jax.config.update('jax_default_prng_impl', 'rbg')
```

**Sources:** [jax/_src/random.py:167-187](), [tests/random_test.py:539-546]()

### Threefry Algorithm

The default `threefry2x32` implementation uses the Threefry-2x32 counter-based PRNG from the Random123 library. It is a cryptographic-quality PRNG based on the Threefish block cipher.

**Diagram: Threefry-2x32 Operation**
```mermaid
graph TB
    seed_input["Seed (scalar int)"]
    seed_input --> threefry_seed["threefry_seed(seed)"]
    threefry_seed --> key_data["key: uint32[2]"]
    
    counter_input["Counter: uint32[2]"]
    key_data --> threefry_2x32["threefry_2x32(key, counter)"]
    counter_input --> threefry_2x32
    
    threefry_2x32 --> rounds["20 rounds of:<br/>- Rotation<br/>- XOR<br/>- Addition<br/>- Key injection every 4 rounds"]
    rounds --> output["output: uint32[2]"]
    
    split_call["threefry_split(key, shape)"]
    split_call --> split_mode{"Partitionable mode?"}
    split_mode -->|Yes| counter_based["Counter-based splitting<br/>(efficient for sharding)"]
    split_mode -->|No| hash_based["Hash-based splitting<br/>(legacy)"]
```

**Core Functions:**

| Function | Signature | Purpose |
|----------|-----------|---------|
| `threefry_seed` | `(int[]) -> uint32[2]` | Converts integer seed to uint32[2] key |
| `threefry_2x32` | `(uint32[2], uint32[2]) -> uint32[2]` | Core Threefry hash (20 rounds) |
| `threefry_split` | `(uint32[2], shape) -> uint32[*shape, 2]` | Generates subkeys |
| `threefry_random_bits` | `(uint32[2], int, shape) -> uint[*shape]` | Generates random bits |
| `threefry_fold_in` | `(uint32[2], int[]) -> uint32[2]` | Mixes data into key |

The `jax_threefry_partitionable` config flag (default `True` as of JAX 0.5.0) enables efficient counter-based splitting that allows automatic sharding by SPMD partitioner.

**Sources:** [jax/_src/prng.py:802-1046](), [tests/random_test.py:204-244]()

### Configuration Flags

| Flag | Values | Effect |
|------|--------|--------|
| `jax_default_prng_impl` | `'threefry2x32'`, `'rbg'`, `'unsafe_rbg'` | Default PRNG for `key()` calls |
| `jax_threefry_partitionable` | `True` (default), `False` | Enable efficient threefry splitting for auto-sharding |
| `jax_legacy_prng_key` | `'allow'`, `'warn'`, `'error'` | Control behavior when legacy uint32 keys used |

**Sources:** [jax/random.py:167-183](), [tests/random_test.py:437-448]()

## Random Sampling Architecture

### Sampling Pipeline

All distribution samplers are built atop the `random_bits_p` primitive, which generates uniformly distributed unsigned integers. Each distribution applies a mathematical transformation to convert uniform bits into the desired probability distribution.

**Diagram: Sampling Function Pipeline**
```mermaid
graph TB
    subgraph API["Distribution Functions (jax._src.random)"]
        uniform["uniform(key, shape, minval, maxval)"]
        normal["normal(key, shape, dtype)"]
        randint["randint(key, shape, minval, maxval)"]
        gamma["gamma(key, a, shape, dtype)"]
        beta["beta(key, a, b, shape, dtype)"]
        poisson["poisson(key, lam, shape, dtype)"]
        categorical["categorical(key, logits, axis, shape)"]
    end
    
    subgraph Transforms["Distribution Algorithms"]
        uniform_impl["_uniform:<br/>1. Bit manipulation to [0,1)<br/>2. Scale to [minval, maxval)"]
        normal_impl["_normal:<br/>Box-Muller transform"]
        randint_impl["_randint:<br/>Double-width modular arithmetic"]
        gamma_impl["_gamma:<br/>Marsaglia-Tsang rejection"]
        beta_impl["_beta:<br/>gamma(a) / (gamma(a) + gamma(b))"]
        poisson_impl["_poisson:<br/>Knuth (small λ)<br/>Rejection (large λ)"]
        categorical_impl["_categorical:<br/>Gumbel-max trick:<br/>argmax(logits + gumbel(key))"]
    end
    
    subgraph Primitive["Primitive Layer"]
        _random_bits["_random_bits(key, bit_width, shape)"]
        random_bits_p["random_bits_p.bind(keys, bit_width, shape)"]
        impl_random_bits["impl.random_bits(key, bit_width, shape)"]
    end
    
    uniform --> uniform_impl
    normal --> normal_impl
    randint --> randint_impl
    gamma --> gamma_impl
    beta --> beta_impl
    poisson --> poisson_impl
    categorical --> categorical_impl
    
    uniform_impl --> _random_bits
    normal_impl --> _random_bits
    randint_impl --> _random_bits
    gamma_impl --> _random_bits
    beta_impl --> _random_bits
    poisson_impl --> _random_bits
    categorical_impl --> _random_bits
    
    _random_bits --> random_bits_p
    random_bits_p --> impl_random_bits
```

The `_random_bits()` helper function is used internally by all samplers. It validates the key dtype and delegates to `random_bits_p.bind()`.

**Sources:** [jax/_src/random.py:116-119](), [jax/_src/prng.py:675-716](), [jax/_src/random.py:360-389]()

### random_bits Primitive

The `random_bits_p` primitive generates uniformly distributed unsigned integers and is the foundation of all distribution samplers:

```
random_bits_p = core.Primitive('random_bits')

# Abstract evaluation
@random_bits_p.def_abstract_eval
def random_bits_abstract_eval(keys_aval, *, bit_width, shape):
    out_shape = (*keys_aval.shape, *shape)
    out_dtype = dtypes.dtype(f'uint{bit_width}')
    return core.ShapedArray(out_shape, out_dtype, ...)

# Implementation
@random_bits_p.def_impl
def random_bits_impl(keys, *, bit_width, shape):
    return random_bits_impl_base(keys._impl, keys._base_array, 
                                  keys.ndim, bit_width, shape)

def random_bits_impl_base(impl, base_arr, keys_ndim, *, bit_width, shape):
    bits = iterated_vmap_unary(
        keys_ndim, lambda k: impl.random_bits(k, bit_width, shape))
    return bits(base_arr)
```

The primitive uses `iterated_vmap_unary()` to automatically handle batched keys. For a key array with shape `(batch_size,)`, it vmaps the impl's `random_bits` function over the batch dimension, producing output shape `(batch_size, *shape)`.

**Sources:** [jax/_src/prng.py:678-716]()

## Sampling Functions

### Basic Samplers

**bits()** - Uniform random integers with specified bit width:
```python
bits = jax.random.bits(key, shape=(1000,), dtype=jnp.uint32)
# Directly calls random_bits_p with dtype's bit width
```
**Sources:** [jax/_src/random.py:360-389]()

**uniform()** - Uniform floats in `[minval, maxval)`:

```python
samples = jax.random.uniform(key, shape=(1000,), minval=0.0, maxval=1.0)
```

**Algorithm (from `_uniform` function):**

1. Generate random unsigned integers: `bits = _random_bits(key, rng_bits, shape)`
2. Right-shift to keep only mantissa bits: `float_bits = bits >> (rng_bits - nmant)`
3. Set exponent to 1.0: `float_bits = float_bits | (1.0 in bit representation)`
4. Bitcast to float: `floats = bitcast(float_bits) - 1.0` → range `[0.0, 1.0)`
5. Scale to target range: `result = floats * (maxval - minval) + minval`

For float32 (23 mantissa bits), this generates uniform values with 2^-23 spacing. The algorithm uses the full mantissa precision of the target dtype.

**Sources:** [jax/_src/random.py:434-478]()

**randint()** - Uniform integers in `[minval, maxval)`:

```python
ints = jax.random.randint(key, shape=(1000,), minval=0, maxval=10, dtype='int32')
```

**Algorithm (from `_randint` function):**

1. Split key: `k1, k2 = _split(key)`
2. Generate double-width random bits: `higher_bits = _random_bits(k1, nbits, shape)`, `lower_bits = _random_bits(k2, nbits, shape)`
3. Compute span: `span = (maxval - minval) as unsigned`
4. Handle edge cases: `span = 1 if maxval <= minval`
5. Compute multiplier: `multiplier = (2^nbits) % span` using `(2^(nbits/2) % span)^2 % span`
6. Compute offset: `offset = (higher_bits % span * multiplier + lower_bits % span) % span`
7. Return: `minval + offset as signed`

**Bias:** For non-power-of-2 ranges, bias is approximately `(maxval - minval) * (2^nbits % (maxval - minval)) / 2^(2*nbits)`. By sampling 2*nbits bits and using 8-bit/16-bit values sampled at 32-bit, bias is negligible in practice.

**Sources:** [jax/_src/random.py:580-658]()

### Distribution Function Reference

| Function | Parameters | Algorithm | Sources |
|----------|------------|-----------|---------|
| `normal()` | `shape, dtype` | Box-Muller transform | [jax/_src/random.py:867-955]() |
| `truncated_normal()` | `lower, upper, shape, dtype` | Rejection sampling on normal | [jax/_src/random.py:974-1063]() |
| `bernoulli()` | `p, shape` | Compare `uniform() < p` | [jax/_src/random.py:1065-1112]() |
| `categorical()` | `logits, axis, shape` | Gumbel-max trick | [jax/_src/random.py:1180-1319]() |
| `exponential()` | `shape, dtype` | `-log(uniform)` | [jax/_src/random.py:1444-1468]() |
| `gamma()` | `a, shape, dtype` | Marsaglia-Tsang | [jax/_src/random.py:1216-1363]() |
| `loggamma()` | `a, shape, dtype` | Log-space gamma | [jax/_src/random.py:1365-1382]() |
| `beta()` | `a, b, shape, dtype` | `gamma(a) / (gamma(a) + gamma(b))` | [jax/_src/random.py:1142-1178]() |
| `poisson()` | `lam, shape, dtype` | Knuth (small λ) + rejection (large λ) | [jax/_src/random.py:1384-1442]() |
| `gumbel()` | `shape, dtype` | `-log(-log(uniform))` | [jax/_src/random.py:1470-1494]() |
| `laplace()` | `shape, dtype` | `sign(uniform - 0.5) * log(uniform)` | [jax/_src/random.py:1496-1518]() |
| `cauchy()` | `shape, dtype` | `tan(pi * (uniform - 0.5))` | [jax/_src/random.py:964-972]() |
| `multivariate_normal()` | `mean, cov, shape, method` | Cholesky/SVD/eigh + normal | [jax/_src/random.py:1612-1750]() |
| `dirichlet()` | `alpha, shape, dtype` | Normalize gamma samples | [jax/_src/random.py:1114-1140]() |

**Sources:** [jax/_src/random.py:757-1800]()

### Implementation Examples

**Normal Distribution (Box-Muller Transform):**

The `_normal` function uses the Box-Muller transform to convert two uniform samples into two normal samples:

```
Algorithm (_normal function):
1. Split key for independent uniform samples
2. u1 = uniform(key1, half_shape, dtype)
3. u2 = uniform(key2, half_shape, dtype)
4. r = sqrt(-2.0 * log(u1))
5. theta = 2.0 * pi * u2
6. z0 = r * cos(theta)
7. z1 = r * sin(theta)
8. return concatenate([z0, z1], axis=-1)
```

For complex dtypes, generates two independent normal samples for real and imaginary parts, each with variance 0.5.

**Gamma Distribution (Marsaglia-Tsang Algorithm):**

The `_gamma` function implements the Marsaglia-Tsang-Ziggurat algorithm with rejection sampling:

```
Algorithm (_gamma function):
1. If a < 1: use boosting (sample from gamma(a+1) and multiply by U^(1/a))
2. Set d = a - 1/3, c = 1/sqrt(9*d)
3. Rejection loop:
   - Sample z ~ Normal(0,1)
   - Compute v = (1 + c*z)^3
   - Sample u ~ Uniform(0,1)
   - Accept if u < 1 - 0.0331*z^4 or log(u) < 0.5*z^2 + d*(1-v+log(v))
   - If accepted: return d*v
   - Otherwise: retry
4. Uses lax.while_loop for rejection sampling in JIT
```

**Categorical (Gumbel-Max Trick):**

The `_categorical` function uses the Gumbel-max trick for efficient categorical sampling:

```
Algorithm (_categorical function):
1. Generate Gumbel noise: g = gumbel(key, shape=logits.shape)
2. Add to logits: perturbed = logits + g
3. Return argmax(perturbed, axis=axis)
```

This approach is efficient and vectorizes well. For sampling without replacement, uses successive Gumbel-max with masking.

**Sources:** [jax/_src/random.py:867-955](), [jax/_src/random.py:1216-1363](), [jax/_src/random.py:1180-1319]()

### Shape and Dtype Handling

Distribution functions validate shapes and canonicalize dtypes before sampling:

**Shape Validation:** The `_check_shape` function ensures parameter shapes are broadcast-compatible with the requested output shape. For example:

```python
# From _uniform function
_check_shape("uniform", shape, minval.shape, maxval.shape)
# Raises ValueError if broadcast(shape, minval.shape, maxval.shape) != shape
```

**Dtype Canonicalization:** Uses `dtypes.check_and_canonicalize_user_dtype()` to convert dtype specifications to canonical forms:

```python
# Input: dtype='float32' or dtype=np.float32 or dtype=jnp.float32
# Output: np.dtype('float32')

dtype = dtypes.check_and_canonicalize_user_dtype(dtype)
```

**Broadcasting:** Parameters like `minval`, `maxval`, `a`, `b` are broadcast to match the output shape using `lax.broadcast_to_rank()`. The functions verify that the result of broadcasting equals the requested shape.

**Sources:** [jax/_src/random.py:341-349](), [jax/_src/random.py:423-432](), [jax/_src/random.py:436-478]()

## JAX vs NumPy Random API

### Key Differences

| Aspect | NumPy `Generator` | JAX `jax.random` |
|--------|-------------------|------------------|
| **State** | Mutable internal state | Immutable explicit keys |
| **Calls** | `rng.normal()` advances state | `random.normal(key)` is pure function |
| **Reuse** | Automatic advancement | Must manually `split()` keys |
| **Reproducibility** | Sequential order-dependent | Deterministic, order-independent |
| **Parallelization** | Problematic (shared state) | Natural (split keys) |
| **JIT** | Not supported | Fully supported |
| **vmap** | Not applicable | Works with vmapped keys |
| **AD** | Not applicable | Differentiable (some distributions) |

**Sources:** [jax/random.py:30-58]()

### API Examples

**NumPy (Stateful):**
```python
rng = np.random.default_rng(seed=0)
x = rng.normal(size=100)
y = rng.normal(size=100)  # Different from x (state advanced)
z = rng.normal(size=100)  # Different from x and y
```

**JAX (Functional):**
```python
key = jax.random.key(0)
x = jax.random.normal(key, shape=(100,))
y = jax.random.normal(key, shape=(100,))  # SAME as x! Must split:

key, subkey1, subkey2 = jax.random.split(key, 3)
x = jax.random.normal(subkey1, shape=(100,))
y = jax.random.normal(subkey2, shape=(100,))  # Different from x
```

**Common JAX Patterns:**

```python
# Pattern 1: Sequential splitting (training loops)
key = jax.random.key(0)
for epoch in range(num_epochs):
    key, subkey = jax.random.split(key)
    batch = jax.random.normal(subkey, shape=(batch_size, dim))
    # train_step(batch)

# Pattern 2: Parallel splitting (parallel sampling)
keys = jax.random.split(key, num=1000)
samples = jax.vmap(lambda k: jax.random.normal(k, shape=(10,)))(keys)

# Pattern 3: Fold-in (incorporating metadata)
for i in range(num_steps):
    step_key = jax.random.fold_in(key, i)
    data = jax.random.uniform(step_key, shape=(batch_size,))
```

**Sources:** [jax/random.py:23-28](), [tests/random_test.py:198-201]()

## Transformation Compatibility

### JIT Compilation

All random functions are fully JIT-compatible:

```python
@jax.jit
def sample_and_process(key, batch_size):
    data = jax.random.normal(key, shape=(batch_size, 128))
    return data.mean(axis=0)

key = jax.random.key(0)
result = sample_and_process(key, 32)  # Compiled
result = sample_and_process(key, 32)  # Reuses compiled code
```

**Key tracing:** `PRNGKeyArray` objects are traced as abstract arrays with `KeyTy` dtype. The primitive operations (`random_seed_p`, `random_split_p`, etc.) are lowered to MLIR/XLA.

**Sources:** [tests/random_test.py:198-213](), [jax/_src/prng.py:591-599]()

### Vectorization (vmap)

Random functions vmap over keys to generate independent samples:

```python
# Parallel key generation
keys = jax.random.split(jax.random.key(0), num=1000)  # Shape: (1000,)

# Vmap over keys
samples = jax.vmap(lambda k: jax.random.normal(k, shape=(10,)))(keys)
# samples.shape = (1000, 10)

# Equivalent to:
# samples = jnp.stack([jax.random.normal(keys[i], shape=(10,)) for i in range(1000)])
```

**Caveat:** RBG implementations (`'rbg'`, `'unsafe_rbg'`) have non-standard vmap behavior — they use only the first key in a vmapped batch, not each key independently.

**Sources:** [jax/random.py:151-159](), [tests/random_test.py:797-805]()

### Automatic Differentiation

Select distributions support AD through their parameters:

```python
# Differentiable gamma sampling
def expected_gamma(alpha):
    key = jax.random.key(0)
    samples = jax.random.gamma(key, alpha, shape=(10000,))
    return samples.mean()

# Gradient of expected value w.r.t. alpha
grad_alpha = jax.grad(expected_gamma)(2.0)
```

**AD Support by Distribution:**

| Distribution | Parameter Gradient | Implementation |
|--------------|-------------------|----------------|
| `gamma(key, a, ...)` | ✓ `∂E[X]/∂a` | Custom JVP rule via implicit differentiation |
| `loggamma(key, a, ...)` | ✓ `∂E[log X]/∂a` | Custom JVP rule |
| `beta(key, a, b, ...)` | ✓ `∂E[X]/∂a, ∂E[X]/∂b` | Uses gamma gradients |
| `dirichlet(key, alpha, ...)` | ✓ `∂E[X]/∂alpha` | Uses gamma gradients |
| `normal(key, ...)` | N/A (no parameters) | - |
| `uniform(key, minval, maxval, ...)` | ✗ | Derivative discontinuous |
| `categorical(key, logits, ...)` | ✗ | Discrete output |
| `poisson(key, lam, ...)` | ✗ | Discrete output |

For continuous distributions with differentiable parameters, JAX implements gradient estimators based on the reparameterization trick or implicit differentiation of the CDF.

**Sources:** [jax/_src/random.py:1216-1363](), [tests/random_lax_test.py:621-649]()

### Sharding and Parallelism

Random keys integrate with JAX's sharding system for distributed random generation:

```python
from jax.sharding import NamedSharding, PartitionSpec as P, Mesh

# Create mesh and sharding
mesh = Mesh(jax.devices(), ('data',))
sharding = NamedSharding(mesh, P('data'))

# Generate sharded random data
@jax.jit
def sharded_sample(key):
    return jax.random.normal(key, shape=(1024, 128), out_sharding=sharding)

key = jax.random.key(0)
samples = sharded_sample(key)  # Distributed across devices
```

**Requires:** `jax_threefry_partitionable=True` (default) for efficient auto-partitioning of threefry keys.

**Sources:** [jax/random.py:165-183](), [jax/_src/random.py:351-398]()

## Configuration and Advanced Usage

### Global Configuration Flags

Key configuration options affecting random number generation:

| Flag | Purpose | Values |
|------|---------|--------|
| `jax_default_prng_impl` | Default PRNG implementation | `'threefry2x32'`, `'rbg'`, `'unsafe_rbg'` |
| `jax_threefry_partitionable` | Enable efficient splitting for sharding | `True` (default), `False` |
| `jax_legacy_prng_key` | Control legacy key warnings | `'allow'`, `'warn'`, `'error'` |
| `jax_enable_x64` | Enable 64-bit dtypes | `True`, `False` (default) |

**Sources:** [jax/_src/config.py](), [jax/random.py:116-183]()

### Context Managers

Temporary configuration changes via context managers:

```python
# Temporarily use different PRNG
with jax.default_prng_impl('rbg'):
    key = jax.random.key(42)  # Uses RBG
    samples = jax.random.normal(key, shape=(100,))

# Seed offset for reproducibility experiments
with jax.config.random_seed_offset(1000):
    key = jax.random.key(42)  # Effectively key(1042)
```

**Sources:** [tests/random_test.py:422-427]()

### Key Reuse Detection

JAX can optionally detect and warn about key reuse (disabled by default for performance):

```python
with jax.debug_key_reuse(True):
    key = jax.random.key(0)
    x = jax.random.normal(key, shape=(10,))
    y = jax.random.normal(key, shape=(10,))  # Warning: key reused!
```

**Sources:** [jax/_src/prng.py:163-165]()

---

# Page: Function Transformations

# Function Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/_src/stages.py](jax/_src/stages.py)
- [jax/core.py](jax/core.py)
- [jax/experimental/pjit.py](jax/experimental/pjit.py)
- [jax/interpreters/ad.py](jax/interpreters/ad.py)
- [jax/interpreters/batching.py](jax/interpreters/batching.py)
- [jax/interpreters/partial_eval.py](jax/interpreters/partial_eval.py)
- [jax/interpreters/pxla.py](jax/interpreters/pxla.py)
- [jax/interpreters/xla.py](jax/interpreters/xla.py)
- [tests/api_test.py](tests/api_test.py)
- [tests/core_test.py](tests/core_test.py)
- [tests/pmap_test.py](tests/pmap_test.py)

</details>



This page provides an overview of JAX's core function transformations and their underlying tracer-based implementation. Function transformations are composable operations that modify the behavior of JAX functions, enabling just-in-time compilation, automatic differentiation, automatic vectorization, and parallelization. For detailed information about specific transformations, see [JIT Compilation](#4.1), [Automatic Differentiation](#4.2), [Vectorization (vmap)](#4.3), [Parallelization (pmap)](#4.4), and [Control Flow Primitives](#4.5).

## Core Function Transformations

JAX provides four primary function transformations that can be applied individually or composed together to modify function behavior:

| Transformation | User API | Purpose | Key Feature |
|----------------|----------|---------|-------------|
| JIT Compilation | `jax.jit` | Compile functions to XLA | Caching, static/dynamic args, buffer donation |
| Automatic Differentiation | `jax.grad`, `jax.vjp`, `jax.jvp` | Compute derivatives | Forward/reverse mode, custom derivatives |
| Vectorization | `jax.vmap` | Map over batch dimensions | Automatic batching rules |
| Parallelization | `jax.pmap` | SPMD parallelization | Collective operations, device mapping |

Sources: [tests/api_test.py:45-46](), [jax/_src/stages.py:914-950]()

### Transformation Pipeline

```mermaid
graph TB
    A["Python Function"] -->|"@jax.jit"| B["Wrapped Function"]
    B -->|"Call with args"| C["Tracing Phase"]
    C -->|"Intercept operations"| D["Build Jaxpr IR"]
    D -->|".lower()"| E["MLIR Lowering"]
    E -->|".compile()"| F["XLA Compilation"]
    F -->|"Execute"| G["jax.Array Results"]
    
    H["Tracer System"] -.intercepts.-> C
    I["Primitive Rules"] -.guides.-> D
    
    subgraph "Staged API"
        J["Traced"]
        K["Lowered"]
        L["Compiled"]
    end
    
    D --> J
    E --> K
    F --> L
    
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

**Transformation Pipeline: From Python to Execution**

Sources: [jax/_src/stages.py:399-434](), [jax/_src/stages.py:532-607](), [jax/_src/stages.py:663-817]()

## Tracer-Based Transformation System

JAX's transformation system is built on a tracer infrastructure that intercepts operations during function execution. When a function is transformed, JAX replaces concrete values with special `Tracer` objects that record operations rather than executing them immediately.

### Tracer Architecture

```mermaid
graph TD
    A["core.Tracer<br/>(Base Class)"] --> B["JaxprTracer<br/>(JIT tracing)"]
    A --> C["JVPTracer<br/>(Forward-mode AD)"]
    A --> D["BatchTracer<br/>(vmap batching)"]
    A --> E["MapTracer<br/>(pmap parallel)"]
    
    B -.builds.-> F["Jaxpr IR"]
    C -.tracks.-> G["Primal + Tangent"]
    D -.manages.-> H["Batch Dimension"]
    E -.coordinates.-> I["Device Mapping"]
    
    J["Primitive Operations"] -->|"intercepts"| A
    
    K["abstract_eval"] -.infers shapes/dtypes.-> J
    L["JVP rule"] -.forward derivative.-> J
    M["transpose rule"] -.reverse derivative.-> J
    N["batching rule"] -.vmap behavior.-> J
    O["MLIR lowering"] -.code generation.-> J
```

**Tracer System: Specialized tracers for each transformation**

Sources: [jax/core.py:34-36](), [jax/interpreters/partial_eval.py:17-18](), [jax/interpreters/ad.py:23-24](), [jax/interpreters/batching.py:20-32](), [jax/interpreters/pxla.py:30-32]()

### How Tracing Works

When a transformed function is called, JAX:

1. **Replaces inputs with tracers**: Concrete array values become `Tracer` objects carrying abstract shape/dtype information
2. **Intercepts primitive operations**: Operations on tracers are recorded rather than executed
3. **Builds intermediate representation**: The sequence of operations becomes a Jaxpr (JAX expression)
4. **Applies transformation-specific logic**: Each tracer type implements transformation semantics (e.g., differentiation rules, batching rules)

```mermaid
graph LR
    A["x = jnp.array(3.0)"] --> B["@jax.jit<br/>def f(x)"]
    B --> C["x becomes<br/>JaxprTracer"]
    C --> D["y = jnp.sin(x)"]
    D --> E["Records sin_p<br/>operation"]
    E --> F["z = y * 2"]
    F --> G["Records mul_p<br/>operation"]
    G --> H["Jaxpr:<br/>sin_p, mul_p"]
    
    style C fill:#f9f9f9
    style E fill:#f9f9f9
    style G fill:#f9f9f9
```

**Tracing Process: Concrete values become tracers that record operations**

Sources: [tests/api_test.py:88-134](), [tests/core_test.py:405-443]()

## Core Transformation Overview

### JIT Compilation (`jax.jit`)

Compiles functions to optimized XLA executables with caching based on input signatures. Supports:
- Static arguments that trigger recompilation when changed
- Buffer donation for memory efficiency  
- Explicit device placement
- AOT (ahead-of-time) compilation via `.lower().compile()`

```python
# Usage examples from tests
jit(f, static_argnums=(0, 1))  # Static arguments
jit(f, donate_argnums=(0,))    # Buffer donation
jit(f, device=device)           # Device placement
```

Sources: [tests/api_test.py:82-161](), [tests/api_test.py:417-607]()

### Automatic Differentiation (`jax.grad`, `jax.vjp`, `jax.jvp`)

Implements both forward-mode (JVP) and reverse-mode (VJP) automatic differentiation:
- `jax.grad`: Reverse-mode gradient computation
- `jax.jvp`: Forward-mode derivative with Jacobian-vector product
- `jax.vjp`: Reverse-mode derivative returning primal and VJP function
- `jax.linearize`: Separate primal computation from linearization

The AD system uses `JVPTracer` objects that track both primal values and their tangents.

Sources: [jax/interpreters/ad.py:22-43](), [tests/api_test.py:46]()

### Vectorization (`jax.vmap`)

Automatically vectorizes functions by mapping over batch dimensions:
- `in_axes`: Specifies which axes to map over
- `out_axes`: Controls output batch dimension placement
- Batching rules define how primitives handle batch dimensions

The `BatchTracer` manages the batch dimension through the computation.

Sources: [jax/interpreters/batching.py:20-32](), [tests/pmap_test.py:72-99]()

### Parallelization (`jax.pmap`)

SPMD (Single Program Multiple Data) parallelization across devices:
- `axis_name`: Named axes for collective operations
- Collective operations: `psum`, `pmean`, `all_gather`, `ppermute`
- Device mesh mapping for multi-device execution

The `MapTracer` coordinates parallel execution.

Sources: [jax/interpreters/pxla.py:30-32](), [tests/pmap_test.py:119-184]()

## Transformation Composition

JAX transformations compose freely, enabling complex program transformations. The tracer system handles composition by stacking transformation contexts:

```mermaid
graph TD
    A["Original Function<br/>f(x)"] --> B["jit(f)"]
    B --> C["grad(jit(f))"]
    C --> D["vmap(grad(jit(f)))"]
    
    E["Execution Stack"] --> F["BatchTrace<br/>(vmap)"]
    F --> G["JVPTrace<br/>(grad)"]
    G --> H["DynamicJaxprTrace<br/>(jit)"]
    H --> I["Base Operations"]
    
    J["Outer → Inner"] -.trace order.-> E
    
    style F fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
```

**Transformation Composition: Transformations stack with outermost applied first**

### Composition Examples

```python
# From test suite
jit(partial(jvp, f), (args, tangents))  # JIT of differentiation
jit(jit(f))                             # Nested JIT (flattened)
vmap(grad(f))                           # Per-example gradients
grad(jit(f))                            # Differentiate compiled function
```

Composition rules:
1. **Outermost transformation applied first** during tracing
2. **Transformations can wrap other transformed functions** (e.g., `jit(grad(f))`)
3. **Nested same-transformation optimizations** (e.g., `jit(jit(f))` → `jit(f)`)
4. **Primitive rules must handle all transformation combinations**

Sources: [tests/api_test.py:144-158](), [tests/core_test.py:126-158]()

## Staged API

JAX exposes a staged compilation API through three primary classes representing different stages of the transformation pipeline:

```mermaid
graph LR
    A["Wrapped Function<br/>(PjitFunction)"] --> B["trace()"]
    B --> C["Traced Stage<br/>(Jaxpr IR)"]
    
    C --> D["lower()"]
    D --> E["Lowered Stage<br/>(StableHLO/MLIR)"]
    
    E --> F["compile()"]
    F --> G["Compiled Stage<br/>(XLA Executable)"]
    
    A -.direct call.-> H["__call__()"]
    H -.traces, lowers,<br/>compiles, caches.-> G
    
    C -.args_info<br/>out_info.-> C
    E -.args_info<br/>out_info<br/>compiler_ir().-> E
    G -.args_info<br/>out_info<br/>input_shardings<br/>output_shardings.-> G
```

**Staged API: Explicit control over transformation stages**

### Stage Interfaces

| Stage | Class | Key Methods | Purpose |
|-------|-------|-------------|---------|
| Traced | `Traced` | `lower()`, `.jaxpr`, `.out_info` | Traced Jaxpr with metadata |
| Lowered | `Lowered` | `compile()`, `as_text()`, `compiler_ir()`, `cost_analysis()` | Compiler input (StableHLO) |
| Compiled | `Compiled` | `__call__()`, `as_text()`, `cost_analysis()`, `memory_analysis()` | Executable with execution info |

Each stage provides progressively more detailed information:
- **Traced**: Function structure, argument types, output types
- **Lowered**: Compiler IR, pre-optimization cost estimates
- **Compiled**: Input/output shardings, memory usage, optimized code

Sources: [jax/_src/stages.py:399-494](), [jax/_src/stages.py:532-661](), [jax/_src/stages.py:663-892]()

### Usage Pattern

```python
# Explicit staging (from tests)
f = jax.jit(lambda x: x + 1)
traced = f.trace(x)          # Get Traced with Jaxpr
lowered = traced.lower()      # Get Lowered with StableHLO
compiled = lowered.compile()  # Get Compiled executable
result = compiled(x)          # Execute

# Or use shortcuts
lowered = f.lower(x)          # trace + lower
compiled = f.lower(x).compile()
```

Sources: [tests/pmap_test.py:185-233]()

## Primitive-Based Implementation

All JAX transformations operate on primitives (low-level operations). Each primitive defines rules for each transformation:

```mermaid
graph TD
    A["Primitive<br/>(e.g., sin_p, mul_p)"] --> B["abstract_eval"]
    A --> C["JVP rule"]
    A --> D["transpose rule"]
    A --> E["batching rule"]
    A --> F["MLIR lowering"]
    
    B -.used by.-> G["JaxprTracer"]
    C -.used by.-> H["JVPTracer"]
    D -.used by.-> I["Reverse-mode AD"]
    E -.used by.-> J["BatchTracer"]
    F -.used by.-> K["Compilation"]
    
    L["User Operation<br/>jnp.sin(x)"] --> M["Maps to<br/>lax.sin_p"]
    M --> A
```

**Primitive System: Each primitive defines transformation behavior**

Primitive rules enable transformation composition:
- `abstract_eval`: Shape/dtype inference for tracing
- `JVP rule`: Forward-mode differentiation behavior
- `transpose rule`: Reverse-mode differentiation behavior  
- `batching rule`: How to handle vectorization
- `MLIR lowering`: Code generation

When transformations compose, primitive rules are applied in sequence according to the tracer stack.

Sources: [jax/core.py:22-23](), [jax/interpreters/ad.py:28-43](), [jax/interpreters/batching.py:20-32]()

## Relationship to Other Systems

Function transformations interact with several other JAX subsystems:

- **Core Architecture ([#2](#2))**: Transformations build on the tracer system and Jaxpr IR
- **LAX Primitives ([#2.2](#2.2))**: Transformations operate on primitive operations
- **Compilation Pipeline ([#2.3](#2.3))**: Transformations feed into MLIR lowering and XLA compilation
- **Sharding System ([#5.1](#5.1))**: Transformations respect array sharding annotations
- **Control Flow Primitives ([#4.5](#4.5))**: Special primitives like `cond`, `while_loop`, `scan` require special transformation rules

The transformation system is the primary user-facing interface to JAX's program transformation capabilities, abstracting the complexity of the underlying tracer and compilation infrastructure.

Sources: [tests/api_test.py:1-76](), [jax/_src/stages.py:1-60]()

---

# Page: JIT Compilation

# JIT Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/_src/ad_checkpoint.py](jax/_src/ad_checkpoint.py)
- [jax/_src/api.py](jax/_src/api.py)
- [jax/_src/array.py](jax/_src/array.py)
- [jax/_src/core.py](jax/_src/core.py)
- [jax/_src/custom_derivatives.py](jax/_src/custom_derivatives.py)
- [jax/_src/dispatch.py](jax/_src/dispatch.py)
- [jax/_src/interpreters/ad.py](jax/_src/interpreters/ad.py)
- [jax/_src/interpreters/mlir.py](jax/_src/interpreters/mlir.py)
- [jax/_src/interpreters/partial_eval.py](jax/_src/interpreters/partial_eval.py)
- [jax/_src/interpreters/pxla.py](jax/_src/interpreters/pxla.py)
- [jax/_src/mesh.py](jax/_src/mesh.py)
- [jax/_src/pjit.py](jax/_src/pjit.py)
- [jax/_src/sharding.py](jax/_src/sharding.py)
- [jax/_src/sharding_impls.py](jax/_src/sharding_impls.py)
- [jax/_src/stages.py](jax/_src/stages.py)
- [jax/_src/test_util.py](jax/_src/test_util.py)
- [jax/core.py](jax/core.py)
- [jax/experimental/pjit.py](jax/experimental/pjit.py)
- [jax/interpreters/ad.py](jax/interpreters/ad.py)
- [jax/interpreters/batching.py](jax/interpreters/batching.py)
- [jax/interpreters/mlir.py](jax/interpreters/mlir.py)
- [jax/interpreters/partial_eval.py](jax/interpreters/partial_eval.py)
- [jax/interpreters/pxla.py](jax/interpreters/pxla.py)
- [jax/interpreters/xla.py](jax/interpreters/xla.py)
- [tests/api_test.py](tests/api_test.py)
- [tests/array_test.py](tests/array_test.py)
- [tests/core_test.py](tests/core_test.py)
- [tests/pickle_test.py](tests/pickle_test.py)
- [tests/pjit_test.py](tests/pjit_test.py)
- [tests/pmap_test.py](tests/pmap_test.py)

</details>



## Purpose and Scope

JIT (Just-In-Time) compilation in JAX transforms Python functions into optimized, hardware-accelerated executables that can run on CPUs, GPUs, and TPUs. When a function is decorated with `@jax.jit`, JAX traces the function once to capture its computational graph, compiles it via XLA, and caches the result for subsequent invocations with compatible inputs.

This document covers:
- The `jax.jit` API and its parameters
- Static arguments and compilation cache keys
- Buffer donation for memory efficiency
- The stages API for introspection
- Internal compilation pipeline implementation

For information about distributed JIT compilation across multiple devices, see Sharding System [5.1](#5.1). For JIT's interaction with automatic differentiation, see Automatic Differentiation [4.2](#4.2). For vectorization over JIT, see Vectorization (vmap) [4.3](#4.3).

Sources: [jax/_src/api.py:194-354](), [jax/_src/pjit.py:1-13]()

---

## The `jax.jit` API

The primary entry point for JIT compilation is the `jax.jit` function, which can be used as a decorator or called directly on a function. The implementation delegates to the unified `pjit` infrastructure.

### Function Signature

```python
jax.jit(
  fun: Callable, /, *,
  in_shardings: Any = UNSPECIFIED,
  out_shardings: Any = UNSPECIFIED,
  static_argnums: int | Sequence[int] | None = None,
  static_argnames: str | Iterable[str] | None = None,
  donate_argnums: int | Sequence[int] | None = None,
  donate_argnames: str | Iterable[str] | None = None,
  keep_unused: bool = False,
  device: Device | None = None,
  backend: str | None = None,
  inline: bool = False,
  compiler_options: dict[str, Any] | None = None,
) -> JitWrapped
```

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `fun` | `Callable` | Python function to be JIT-compiled |
| `static_argnums` | `int \| Sequence[int]` | Positional argument indices to treat as compile-time constants |
| `static_argnames` | `str \| Iterable[str]` | Named arguments to treat as compile-time constants |
| `donate_argnums` | `int \| Sequence[int]` | Argument buffers that can be overwritten (memory optimization) |
| `donate_argnames` | `str \| Iterable[str]` | Named argument buffers that can be donated |
| `keep_unused` | `bool` | Whether to keep unused arguments in compiled executable |
| `in_shardings` | `Sharding` | Specification for how inputs are sharded across devices |
| `out_shardings` | `Sharding` | Specification for how outputs should be sharded |
| `device` | `Device` | Specific device to run on (deprecated) |
| `backend` | `str` | Backend to use: 'cpu', 'gpu', or 'tpu' (deprecated) |
| `inline` | `bool` | Whether to inline this function into enclosing jaxprs |
| `compiler_options` | `dict` | Additional options passed to XLA compiler |

Sources: [jax/_src/api.py:194-354](), [jax/_src/pjit.py:337-420]()

---

## JIT Compilation Flow

The following diagram shows how `jax.jit` processes a function call from the user API down to hardware execution:

```mermaid
graph TD
    User["User calls<br/>@jax.jit decorated<br/>function"]
    API["jax.jit API<br/>[jax/_src/api.py]"]
    MakeJit["make_jit()<br/>[jax/_src/pjit.py:422]"]
    ParseArgs["_parse_jit_arguments()<br/>Creates PjitInfo"]
    CppPjit["_cpp_pjit()<br/>[jax/_src/pjit.py:247]"]
    
    User --> API
    API --> MakeJit
    MakeJit --> ParseArgs
    ParseArgs --> CppPjit
    
    subgraph "C++ Fast Path"
        CppCache["xc._xla.PjitFunctionCache<br/>_cpp_pjit_cache_fun_only"]
        CppExec["C++ JIT execution<br/>with fastpath"]
    end
    
    subgraph "Python Slow Path (Cache Miss)"
        InferParams["_infer_params()<br/>Resolve shardings/layouts"]
        Trace["_trace_for_jit()<br/>pe.trace_to_jaxpr()"]
        Jaxpr["Jaxpr IR<br/>(functional IR)"]
        Lower["MLIR lowering<br/>mlir.lower_jaxpr_to_module()"]
        Compile["XLA compilation<br/>backend_compile()"]
        Exec["MeshExecutable"]
    end
    
    CppPjit --> CppCache
    CppCache -->|Hit| CppExec
    CppCache -->|Miss| InferParams
    InferParams --> Trace
    Trace --> Jaxpr
    Jaxpr --> Lower
    Lower --> Compile
    Compile --> Exec
    Exec --> CppExec
    
    CppExec --> Results["Return jax.Array<br/>results to user"]
```

Sources: [jax/_src/api.py:345-354](), [jax/_src/pjit.py:247-294](), [jax/_src/pjit.py:422-444]()

---

## Static Arguments

Static arguments are treated as compile-time constants and become part of the compilation cache key. Functions recompile when called with different values for static arguments.

### Specification Methods

Arguments can be marked static using either positional indices (`static_argnums`) or names (`static_argnames`):

```python
# Using static_argnums
@jax.jit(static_argnums=(1,))
def f(x, n):
  for i in range(n):  # n must be known at compile time
    x = x * 2
  return x

# Using static_argnames
@jax.jit(static_argnames=['n'])
def g(x, n):
  for i in range(n):
    x = x * 2
  return x
```

### Argument Resolution

When both `static_argnums` and `static_argnames` are provided, JAX uses `inspect.signature()` to convert between positional and named arguments:

```mermaid
graph LR
    Input["User-specified<br/>static_argnums<br/>static_argnames"]
    FunSig["inspect.signature(fun)<br/>[jax/_src/pjit.py:395]"]
    Resolve["api_util.resolve_argnums()<br/>[jax/_src/pjit.py:397]"]
    Output["Normalized<br/>static_argnums tuple<br/>static_argnames tuple"]
    
    Input --> FunSig
    FunSig --> Resolve
    Resolve --> Output
```

### Requirements for Static Arguments

Static arguments must be:
1. **Hashable**: Must implement `__hash__()` and `__eq__()`
2. **Immutable**: Changing values triggers recompilation
3. **Not array-like**: Use pytrees of arrays as regular arguments instead

If a static argument is not hashable, JAX raises a `ValueError`:

```python
# This will fail:
@jax.jit(static_argnums=(1,))
def bad_func(x, unhashable_list):
  return x + len(unhashable_list)

bad_func(jnp.array([1, 2]), [3, 4])  # ValueError: Non-hashable static arguments
```

Sources: [jax/_src/pjit.py:337-420](), [jax/_src/api_util.py:resolve_argnums](), [tests/api_test.py:174-206](), [tests/api_test.py:909-927]()

---

## Buffer Donation

Buffer donation allows JAX to reuse input buffers for outputs, reducing memory consumption. This is particularly useful for large arrays when you no longer need the input after the computation.

### How Donation Works

```mermaid
graph TD
    Input["Input buffer<br/>jax.Array"]
    Jitted["@jax.jit(donate_argnums=0)<br/>def f(x): return x + 1"]
    
    subgraph "Without Donation"
        NoDonate1["Input buffer<br/>(preserved)"]
        NoDonate2["Output buffer<br/>(newly allocated)"]
        NoDonate1 -.->|Copy data| NoDonate2
    end
    
    subgraph "With Donation"
        Donate1["Input buffer<br/>(invalidated)"]
        Donate2["Output buffer<br/>(reuses input memory)"]
        Donate1 -->|In-place update| Donate2
    end
    
    Input --> Jitted
    Jitted -->|donate=False| NoDonate1
    Jitted -->|donate=True| Donate1
```

### Donation Parameters

Like static arguments, donation can be specified by position or name:

```python
# Donate by position
@jax.jit(donate_argnums=(0, 1))
def f(x, y, z):
  return x + y + z  # x and y can be donated

# Donate by name
@jax.jit(donate_argnames=('x', 'y'))
def g(x, y, z):
  return x + y + z

# Mix both approaches
@jax.jit(donate_argnums=0, donate_argnames='y')
def h(x, y, z):
  return x + y + z
```

### Donation Constraints

1. **Deleted buffers**: Donated buffers become invalid after the function call
2. **XLA limitations**: Not all operations can reuse buffers; donations are hints
3. **No double donation**: Passing the same array to multiple donated parameters raises an error

```python
@jax.jit(donate_argnums=(0,))
def add(x, y):
  return x + y

x = jnp.ones(1000)
result = add(x, x)  # RuntimeError: double donation attempt
```

### Donation Tracking in AOT Mode

The lowered and compiled representations track which arguments are donated:

```python
f = jax.jit(lambda x, y: x + y, donate_argnums=1)
lowered = f.lower(x, y)
# lowered.args_info shows donation status for each argument
# args_info[1].donated == True
```

Sources: [jax/_src/pjit.py:397-399](), [tests/api_test.py:437-443](), [tests/api_test.py:608-633](), [tests/pjit_test.py:296-323]()

---

## Compilation Caching

JAX maintains compilation caches to avoid recompiling functions with the same signature. The caching strategy uses both C++ and Python layers.

### Cache Architecture

```mermaid
graph TB
    subgraph "Global C++ Caches"
        FunOnlyCache["_cpp_pjit_cache_fun_only<br/>capacity=8192<br/>[jax/_src/pjit.py:230]"]
        ExplicitCache["_cpp_pjit_cache_explicit_attributes<br/>capacity=8192<br/>[jax/_src/pjit.py:237]"]
    end
    
    subgraph "Cache Key Components"
        StaticArgs["Static argument values<br/>(static_argnums)"]
        ArgTypes["Input abstract types<br/>(shapes, dtypes, shardings)"]
        Shardings["in_shardings, out_shardings"]
        Donation["donate_argnums"]
        CompilerOpts["compiler_options"]
        DeviceBackend["device, backend"]
    end
    
    subgraph "Per-Function Cache"
        TraceCache["pe.trace_to_jaxpr cache<br/>(weakref-based)"]
        InferCache["_infer_params_cached<br/>[jax/_src/pjit.py:313]"]
    end
    
    JitCall["jax.jit function call"]
    JitCall --> FunOnlyCache
    JitCall --> ExplicitCache
    
    StaticArgs --> FunOnlyCache
    ArgTypes --> FunOnlyCache
    StaticArgs --> ExplicitCache
    ArgTypes --> ExplicitCache
    Shardings --> ExplicitCache
    Donation --> ExplicitCache
    CompilerOpts --> ExplicitCache
    DeviceBackend --> ExplicitCache
    
    FunOnlyCache -->|Miss| TraceCache
    ExplicitCache -->|Miss| TraceCache
    TraceCache --> InferCache
```

### Cache Selection Logic

The C++ implementation uses two separate caches to optimize for common cases:

1. **`_cpp_pjit_cache_fun_only`**: Used when only `fun` is specified (no explicit attributes)
2. **`_cpp_pjit_cache_explicit_attributes`**: Used when any optional arguments are provided

```python
def _get_cpp_global_cache(contains_explicit_attributes: bool):
  if contains_explicit_attributes:
    return _cpp_pjit_cache_explicit_attributes
  else:
    return _cpp_pjit_cache_fun_only
```

### Cache Key Structure

The cache key includes:

| Component | Description |
|-----------|-------------|
| Function identity | Weak reference to the Python function object |
| Static argument values | Actual values of arguments marked static |
| Abstract argument types | Shapes, dtypes, shardings of dynamic arguments |
| `donate_argnums` | Which arguments can be donated |
| `in_shardings` | Input sharding specifications |
| `out_shardings` | Output sharding specifications |
| `device` / `backend` | Target device or backend |
| `compiler_options` | XLA compiler flags |

### Cache Invalidation

Caches can be cleared explicitly:

```python
@jax.jit
def f(x):
  return x * 2

f.clear_cache()  # Empties the compilation cache for this function
```

The cache is also automatically invalidated when:
- The function object is garbage collected (weak references)
- Static argument values change
- Input array shapes or dtypes change
- Sharding specifications change

Sources: [jax/_src/pjit.py:226-244](), [jax/_src/pjit.py:310-313](), [tests/api_test.py:686-715]()

---

## The Stages API

The stages API provides introspection into the compilation pipeline without executing the function. It exposes three stages: `Traced`, `Lowered`, and `Compiled`.

### Stage Hierarchy

```mermaid
graph LR
    Jitted["JitWrapped function<br/>jax.jit(f)"]
    
    Traced["Traced<br/>[jax/_src/stages.py]<br/>Contains Jaxpr"]
    Lowered["Lowered<br/>Contains MLIR module"]
    Compiled["Compiled<br/>Contains XLA executable"]
    
    Jitted -->|".trace(*args)"| Traced
    Traced -->|".lower()"| Lowered
    Lowered -->|".compile()"| Compiled
    Compiled -->|"(*args)"| Results["Execution results"]
```

### Stage 1: Traced

The `Traced` stage represents the function after tracing but before lowering to MLIR:

```python
@jax.jit
def f(x):
  return x * 2 + 1

traced = f.trace(jnp.array([1.0, 2.0, 3.0]))
# traced.jaxpr: The Jaxpr functional IR
# traced.in_tree: PyTree structure of inputs
# traced.out_tree: PyTree structure of outputs
```

**Key attributes:**
- `jaxpr`: The core functional IR representation
- `in_avals`: Abstract values for inputs (shapes/dtypes)
- `out_avals`: Abstract values for outputs
- `in_tree`, `out_tree`: PyTree structures for flattening/unflattening

### Stage 2: Lowered

The `Lowered` stage contains the MLIR module before XLA compilation:

```python
lowered = traced.lower()
# or directly: lowered = f.lower(x)

# Inspect MLIR
mlir_text = lowered.as_text()
stablehlo = lowered.compiler_ir()  # StableHLO representation

# Access metadata
lowered.in_avals  # Input abstract values
lowered.out_avals  # Output abstract values
lowered.donate_argnums  # Donation configuration
```

**Key attributes:**
- `compiler_ir()`: Returns MLIR module (StableHLO dialect)
- `as_text()`: Human-readable MLIR text
- `cost_analysis()`: XLA cost estimates
- `args_info`: Information about argument donation and types

### Stage 3: Compiled

The `Compiled` stage contains the final XLA executable:

```python
compiled = lowered.compile()
# or directly: compiled = f.lower(x).compile()

# Execute
result = compiled(x)

# Inspect compilation artifacts
compiled.runtime_executable()  # XLA executable object
compiled.donate_argnums  # Donation configuration preserved
```

**Key attributes:**
- `runtime_executable()`: Access to low-level XLA executable
- Memory footprint information
- Execution-ready callable

### Introspection Example

```python
import jax
import jax.numpy as jnp

@jax.jit
def matrix_multiply(x, y):
  return x @ y

x = jnp.ones((100, 100))
y = jnp.ones((100, 100))

# Stage 1: Trace
traced = matrix_multiply.trace(x, y)
print("Jaxpr:", traced.jaxpr)

# Stage 2: Lower
lowered = traced.lower()
print("MLIR:", lowered.as_text())

# Stage 3: Compile
compiled = lowered.compile()
print("Cost:", lowered.cost_analysis())

# Execute
result = compiled(x, y)
```

Sources: [jax/_src/stages.py:1-50](), [jax/_src/pjit.py:296-308](), [tests/api_test.py:185-194](), [tests/pjit_test.py:843-891]()

---

## Internal Implementation Architecture

The JIT implementation consists of multiple layers, from the Python API down to hardware execution. This section details the core components.

### Component Overview

```mermaid
graph TB
    subgraph "Python API Layer"
        JitAPI["jax.jit()<br/>[jax/_src/api.py:194]"]
        MakeJit["pjit.make_jit()<br/>[jax/_src/pjit.py:422]"]
    end
    
    subgraph "Configuration & Preprocessing"
        ParseArgs["_parse_jit_arguments()<br/>Creates PjitInfo"]
        PjitInfo["PjitInfo<br/>NamedTuple with:<br/>- fun_sourceinfo<br/>- in/out_shardings<br/>- static_argnums<br/>- donate_argnums<br/>- compiler_options"]
    end
    
    subgraph "C++ Entry Point"
        CppPjit["_cpp_pjit()<br/>[jax/_src/pjit.py:247]"]
        CppJitFunc["xc._xla.pjit()<br/>C++ JIT implementation"]
        CacheMiss["cache_miss callback<br/>[jax/_src/pjit.py:250]"]
    end
    
    subgraph "Tracing & Lowering"
        InferParams["_infer_params()<br/>Resolve shardings"]
        RunPython["_run_python_pjit()<br/>[jax/_src/pjit.py:131]"]
        TraceJit["_trace_for_jit()<br/>[jax/_src/pjit.py:460]"]
        TraceToJaxpr["pe.trace_to_jaxpr()<br/>Build Jaxpr IR"]
        PjitCallImpl["_pjit_call_impl_python<br/>Lower & compile"]
    end
    
    subgraph "Compilation Backend"
        LowerJaxpr["mlir.lower_jaxpr_to_module<br/>Jaxpr → MLIR"]
        XlaCompile["backend.compile()<br/>MLIR → Executable"]
        MeshExec["MeshExecutable<br/>Wrapped XLA executable"]
    end
    
    JitAPI --> MakeJit
    MakeJit --> ParseArgs
    ParseArgs --> PjitInfo
    PjitInfo --> CppPjit
    
    CppPjit --> CppJitFunc
    CppJitFunc -->|Cache miss| CacheMiss
    CacheMiss --> InferParams
    InferParams --> RunPython
    RunPython --> TraceJit
    TraceJit --> TraceToJaxpr
    RunPython --> PjitCallImpl
    
    PjitCallImpl --> LowerJaxpr
    LowerJaxpr --> XlaCompile
    XlaCompile --> MeshExec
    
    MeshExec --> FastpathData["MeshExecutableFastpathData<br/>Optimized execution"]
```

### Core Data Structures

#### PjitInfo

Stores compile-time configuration:

```python
class PjitInfo(NamedTuple):
  fun_sourceinfo: str
  fun_signature: inspect.Signature | None
  user_specified_in_shardings: bool
  in_shardings_treedef: PyTreeDef
  in_shardings_leaves: tuple[Any, ...]
  out_shardings_treedef: PyTreeDef
  out_shardings_leaves: tuple[Any, ...]
  in_layouts_treedef: PyTreeDef
  in_layouts_leaves: tuple[Any, ...]
  out_layouts_treedef: PyTreeDef
  out_layouts_leaves: tuple[Any, ...]
  static_argnums: tuple[int, ...]
  static_argnames: tuple[str, ...]
  donate_argnums: tuple[int, ...]
  donate_argnames: tuple[str, ...]
  device: xc.Device | None
  backend: str | None
  keep_unused: bool
  inline: bool
  use_resource_env: bool
  compiler_options_kvs: tuple[tuple[str, Any], ...]
```

#### PjitParams

Contains traced function information:

```python
class PjitParams(NamedTuple):
  consts: list[ArrayLike]  # Jaxpr constants
  params: dict[str, Any]    # Parameters for pjit_call_impl_python
  in_avals: tuple[core.AbstractValue, ...]
  in_tree: PyTreeDef
  out_tree: PyTreeDef
  arg_names: tuple[str, ...]
```

Sources: [jax/_src/pjit.py:93-128](), [jax/_src/pjit.py:447-457](), [jax/_src/pjit.py:247-294]()

---

## Compilation Pipeline

The compilation pipeline transforms a Python function into hardware-executable code through several stages.

### Pipeline Stages

```mermaid
graph TD
    PyFunc["Python function<br/>with JAX operations"]
    
    subgraph "Stage 1: Tracing"
        AbstractArgs["Abstract values<br/>(ShapedArray)"]
        Trace["JaxprTrace<br/>Intercepts operations"]
        Jaxpr["Jaxpr IR<br/>Functional representation"]
    end
    
    subgraph "Stage 2: Transformations"
        JaxprOpt["Jaxpr optimizations<br/>- Dead code elimination<br/>- Constant folding"]
        ClosedJaxpr["ClosedJaxpr<br/>With constants"]
    end
    
    subgraph "Stage 3: MLIR Lowering"
        MLIRLower["mlir.lower_jaxpr_to_module()<br/>[jax/_src/interpreters/mlir.py]"]
        MLIRModule["MLIR Module<br/>StableHLO dialect"]
        MLIRText["Human-readable MLIR"]
    end
    
    subgraph "Stage 4: XLA Compilation"
        XLACompile["backend.compile()<br/>[jax/_src/dispatch.py]"]
        HLOOpt["HLO optimizations<br/>- Fusion<br/>- Layout assignment<br/>- Memory planning"]
        Codegen["Backend codegen<br/>LLVM/PTX/TPU"]
        Executable["XLA Executable"]
    end
    
    subgraph "Stage 5: Execution"
        MeshExec["MeshExecutable<br/>[jax/_src/interpreters/pxla.py]"]
        Fastpath["Fastpath execution<br/>Direct buffer passing"]
        Results["jax.Array results"]
    end
    
    PyFunc --> AbstractArgs
    AbstractArgs --> Trace
    Trace --> Jaxpr
    
    Jaxpr --> JaxprOpt
    JaxprOpt --> ClosedJaxpr
    
    ClosedJaxpr --> MLIRLower
    MLIRLower --> MLIRModule
    MLIRModule -.inspection.-> MLIRText
    
    MLIRModule --> XLACompile
    XLACompile --> HLOOpt
    HLOOpt --> Codegen
    Codegen --> Executable
    
    Executable --> MeshExec
    MeshExec --> Fastpath
    Fastpath --> Results
```

### Stage 1: Tracing

Tracing converts a Python function into a functional IR by executing it with abstract tracers:

```python
def _trace_for_jit(fun, ji: PjitInfo, ctx_mesh, dbg, avals, args, kwargs):
  # Build abstract argument types
  in_type = avals_ft.map2(
    lambda a, x: core.AvalQDD(a, cur_qdd(x)) if a.has_qdd else a,
    args_ft)
  
  # Trace to Jaxpr
  if ji.use_resource_env:  # pjit
    with mesh_lib.use_abstract_mesh(ctx_mesh.abstract_mesh):
      jaxpr, out_avals = pe.trace_to_jaxpr(fun, in_type, dbg, qdd_token)
  else:  # jit
    jaxpr, out_avals = pe.trace_to_jaxpr(fun, in_type, dbg, qdd_token)
  
  return jaxpr
```

**Key concepts:**
- **Abstract values**: Represent shapes and dtypes without concrete data
- **Tracers**: Special objects that record operations instead of executing them
- **Jaxpr**: Functional IR with explicit data dependencies

### Stage 2: Jaxpr Processing

The Jaxpr undergoes transformations:

1. **Dead code elimination**: Remove unused operations
2. **Constant folding**: Evaluate constant expressions at compile time
3. **Closure conversion**: Convert free variables to explicit arguments

### Stage 3: MLIR Lowering

Jaxpr is lowered to MLIR (Multi-Level Intermediate Representation) using the StableHLO dialect:

```python
module = mlir.lower_jaxpr_to_module(
  lowering_module_name, 
  closed_jaxpr,
  ordered_effects,
  ...
)
```

The MLIR module contains:
- Function signatures with tensor types
- StableHLO operations (e.g., `stablehlo.add`, `stablehlo.dot_general`)
- Sharding annotations for distributed execution
- Memory layout specifications

### Stage 4: XLA Compilation

The MLIR module is compiled by XLA:

```python
compile_options = compiler.get_compile_options(
  num_replicas=1,
  num_partitions=num_devices,
  device_assignment=device_assignment,
  ...
)

xla_executable = backend.compile(
  computation=mlir_module,
  compile_options=compile_options
)
```

XLA performs:
- **Operator fusion**: Combine multiple operations into single kernels
- **Layout optimization**: Choose memory layouts for efficiency
- **Buffer assignment**: Allocate and reuse memory
- **Code generation**: Generate device-specific code (LLVM IR, PTX, or TPU instructions)

### Stage 5: Execution Wrapper

The XLA executable is wrapped in a `MeshExecutable` that handles:
- Input buffer preparation (sharding arguments)
- Output buffer allocation
- Token management for ordered effects
- Result unflattening to match output PyTree structure

Sources: [jax/_src/pjit.py:460-584](), [jax/_src/interpreters/mlir.py:1-50](), [jax/_src/dispatch.py:60-62](), [jax/_src/interpreters/pxla.py:1-100]()

---

## Fastpath Optimization

For hot paths, JAX uses a fastpath that bypasses Python overhead and executes compiled functions directly from C++.

### Fastpath Eligibility

A compilation is eligible for fastpath if:
1. The executable is a `MeshExecutable`
2. No ordered or unordered effects are present
3. No reference state effects (mutable arrays)
4. PRNG key reuse checking is disabled
5. All outputs are `xc.ArrayImpl` instances
6. FDO (Feedback-Directed Optimization) profiling is not active

```python
def _get_fastpath_data(
    executable, out_tree, args_flat, out_flat, effects, consts_for_constvars,
    pgle_profiler, const_args
) -> pxla.MeshExecutableFastpathData | None:
  if (
      executable is None
      or not isinstance(executable, pxla.MeshExecutable)
      or not isinstance(executable.unsafe_call, pxla.ExecuteReplicated)
      or executable.unsafe_call.ordered_effects
      or executable.unsafe_call.has_unordered_effects
      or any(isinstance(e, RefEffect) for e in effects)
      or _need_to_rebuild_with_fdo(pgle_profiler)
      or config.no_execution.value
  ):
    return None
  
  # Build fastpath data structure
  return pxla.MeshExecutableFastpathData(...)
```

### Fastpath Execution Flow

```mermaid
graph TB
    Call["Function call<br/>with concrete arguments"]
    
    subgraph "C++ JIT Layer"
        CppCache["C++ cache lookup"]
        FastpathCheck{{"Fastpath data<br/>available?"}}
    end
    
    subgraph "Fastpath (No Python)"
        DirectExec["xla_executable.execute()<br/>Direct C++ call"]
        ShardArgs["Shard arguments<br/>using cached shardings"]
        XlaCall["XLA runtime execution"]
        UnflattenCpp["Unflatten results<br/>using cached out_tree"]
    end
    
    subgraph "Slowpath (Python)"
        PythonDispatch["Python dispatch<br/>_run_python_pjit()"]
        ArgCheck["Check & canonicalize args"]
        Execute["Execute with full overhead"]
        UnflattenPy["Unflatten in Python"]
    end
    
    Call --> CppCache
    CppCache --> FastpathCheck
    
    FastpathCheck -->|Yes| ShardArgs
    ShardArgs --> DirectExec
    DirectExec --> XlaCall
    XlaCall --> UnflattenCpp
    UnflattenCpp --> Return["Return results"]
    
    FastpathCheck -->|No| PythonDispatch
    PythonDispatch --> ArgCheck
    ArgCheck --> Execute
    Execute --> UnflattenPy
    UnflattenPy --> Return
```

### MeshExecutableFastpathData Structure

```python
class MeshExecutableFastpathData(NamedTuple):
  xla_executable: Any                    # Raw XLA executable
  out_tree: PyTreeDef                    # Output PyTree structure
  in_shardings: Sequence[Sharding]       # Input shardings
  out_shardings: Sequence[Sharding]      # Output shardings
  out_avals: Sequence[core.AbstractValue] # Output abstract values
  out_committed: Sequence[bool]          # Output commitment status
  kept_var_bitvec: Sequence[bool]        # Which variables are kept
  in_layouts: Sequence[Layout | None]    # Input memory layouts
  const_args: Sequence[ArrayLike]        # Constant arguments
```

This structure contains all information needed to execute the function without consulting Python-level caches or performing type checking.

Sources: [jax/_src/pjit.py:184-224](), [jax/_src/interpreters/pxla.py:MeshExecutableFastpathData]()

---

## Interaction with Transformations

JIT composes with other JAX transformations like `grad`, `vmap`, and `pmap`. The composition order affects performance and semantics.

### Composition Patterns

```mermaid
graph LR
    subgraph "jit(grad(f))"
        JG1["@jax.jit"]
        JG2["def wrapper(x):<br/>  return jax.grad(f)(x)"]
        JG3["Compile differentiated code"]
    end
    
    subgraph "grad(jit(f))"
        GJ1["@jax.grad"]
        GJ2["def wrapper(x):<br/>  return jax.jit(f)(x)"]
        GJ3["Differentiate compiled code"]
    end
    
    subgraph "vmap(jit(f))"
        VJ1["@jax.vmap"]
        VJ2["def wrapper(x):<br/>  return jax.jit(f)(x)"]
        VJ3["Batch over compiled code<br/>(separate calls)"]
    end
    
    subgraph "jit(vmap(f))"
        JV1["@jax.jit"]
        JV2["def wrapper(x):<br/>  return jax.vmap(f)(x)"]
        JV3["Compile batched code<br/>(single fused kernel)"]
    end
```

### Recommended Patterns

| Pattern | When to Use | Benefits |
|---------|-------------|----------|
| `jit(grad(f))` | Most cases | Compiles differentiated code; best performance |
| `grad(jit(f))` | Rarely needed | May be useful for debugging or partial differentiation |
| `jit(vmap(f))` | **Recommended** | Single compiled kernel for batched computation |
| `vmap(jit(f))` | Multiple devices | Compiles once, runs on multiple devices via `vmap` |
| `jit(pmap(f))` | Not recommended | Creates unnecessary nesting; use `jit` directly |

### Example: JIT with Grad

```python
import jax
import jax.numpy as jnp

def loss(params, x, y):
  pred = params['w'] @ x + params['b']
  return jnp.mean((pred - y) ** 2)

# Recommended: jit(grad(...))
grad_fn = jax.jit(jax.grad(loss))

params = {'w': jnp.ones((10, 5)), 'b': jnp.zeros(10)}
x = jnp.ones((5,))
y = jnp.ones((10,))

# Single compilation, efficient execution
grads = grad_fn(params, x, y)
```

The `jit(grad(f))` pattern traces the differentiated computation once and compiles it, avoiding repeated tracing overhead.

Sources: [tests/api_test.py:1076-1148](), [jax/_src/pjit.py:use_resource_env]()

---

## Debugging and Introspection

### Disabling JIT

For debugging, JIT can be temporarily disabled:

```python
with jax.disable_jit():
  result = jitted_function(x)  # Executes eagerly without compilation
```

This executes the Python function normally, printing intermediate values and allowing debuggers to step through code.

### Viewing Intermediate Representations

The stages API provides access to internal representations:

```python
@jax.jit
def f(x):
  return x * 2 + 1

x = jnp.array([1.0, 2.0])

# View Jaxpr
print(f.trace(x).jaxpr)

# View MLIR
print(f.lower(x).as_text())

# View cost analysis
print(f.lower(x).cost_analysis())
```

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Recompilation | Slow repeated calls | Check static args, input shapes, sharding changes |
| Tracer errors | `UnexpectedTracerError` | Ensure all control flow uses `jax.lax` primitives |
| Memory errors | OOM during compilation | Reduce batch size, use gradient checkpointing |
| Type errors | Shape mismatches | Verify input/output shapes match declarations |

Sources: [jax/_src/api.py:362-410](), [tests/api_test.py:745-760](), [jax/_src/stages.py]()

---

# Page: Automatic Differentiation

# Automatic Differentiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/_src/stages.py](jax/_src/stages.py)
- [jax/core.py](jax/core.py)
- [jax/experimental/pjit.py](jax/experimental/pjit.py)
- [jax/interpreters/ad.py](jax/interpreters/ad.py)
- [jax/interpreters/batching.py](jax/interpreters/batching.py)
- [jax/interpreters/partial_eval.py](jax/interpreters/partial_eval.py)
- [jax/interpreters/pxla.py](jax/interpreters/pxla.py)
- [jax/interpreters/xla.py](jax/interpreters/xla.py)
- [tests/api_test.py](tests/api_test.py)
- [tests/core_test.py](tests/core_test.py)
- [tests/pmap_test.py](tests/pmap_test.py)

</details>



This page covers JAX's automatic differentiation (AD) system, which enables computing derivatives of Python functions through program transformation. This includes both forward-mode differentiation (JVP) and reverse-mode differentiation (VJP), custom derivative rules, and the underlying trace-based implementation.

For just-in-time compilation that often works with differentiation, see [JIT Compilation](#4.1). For automatic vectorization that composes with AD, see [Vectorization (vmap)](#4.3).

## Overview of JAX's AD System

JAX implements automatic differentiation through a trace-based transformation system that intercepts primitive operations and applies differentiation rules. The system supports both forward-mode and reverse-mode AD, with the ability to compose transformations and define custom derivative rules.

```mermaid
graph TB
    subgraph "User APIs"
        A["jax.grad()"]
        B["jax.jvp()"] 
        C["jax.vjp()"]
        D["jax.jacfwd()"]
        E["jax.jacrev()"]
    end
    
    subgraph "AD Implementation"
        F["JVPTrace"]
        G["JVPTracer"] 
        H["backward_pass()"]
        I["linearize()"]
    end
    
    subgraph "Custom Derivatives"
        J["custom_jvp"]
        K["custom_vjp"]
        L["CustomJVPCallPrimitive"]
        M["CustomVJPCallPrimitive"]
    end
    
    subgraph "Primitive Rules"
        N["primitive_jvps"]
        O["primitive_transposes"] 
        P["defjvp()"]
        Q["deflinear()"]
    end
    
    A --> H
    B --> F
    C --> H
    D --> F
    E --> H
    
    F --> G
    F --> N
    H --> O
    I --> F
    
    J --> L
    K --> M
    L --> F
    M --> H
    
    P --> N
    Q --> O
```

**JAX Automatic Differentiation Architecture**

Sources: [jax/interpreters/ad.py:1-79](), [jax/_src/custom_derivatives.py:94-306]()

## Forward-Mode Differentiation (JVP)

Forward-mode AD computes Jacobian-vector products by propagating tangent values alongside primal values. JAX implements this through the `JVPTrace` and `JVPTracer` classes.

### JVP Tracing Infrastructure

```mermaid
graph LR
    subgraph "JVP Execution Flow"
        A["jax.jvp(f, primals, tangents)"]
        B["JVPTrace.process_primitive()"]
        C["JVPTracer objects"]
        D["primitive_jvps[op]"]
        E["Primal + Tangent results"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Special Values"
        F["Zero tangents"]
        G["UndefinedPrimal"]
        H["instantiate_zeros()"]
    end
    
    C --> F
    B --> G
    F --> H
```

**JVP Trace Execution Flow**

The `JVPTrace` class manages forward-mode differentiation by maintaining both primal and tangent values:

| Component | Purpose | Location |
|-----------|---------|----------|
| `JVPTrace` | Main trace for forward AD | [jax/interpreters/ad.py:21]() |
| `JVPTracer` | Tracer carrying primal+tangent | [jax/interpreters/ad.py:22]() |
| `primitive_jvps` | JVP rules for primitives | [jax/interpreters/ad.py:57]() |
| `Zero` | Symbolic zero tangent | [jax/interpreters/ad.py:24]() |

### JVP Rule Definition

Primitive operations define their JVP behavior through the `defjvp` mechanism:

```mermaid
graph TB
    subgraph "JVP Rule Registration"
        A["lax.add_p"]
        B["defjvp(add_p, add_jvp_rule)"]
        C["primitive_jvps[add_p]"]
        D["JVP computation"]
    end
    
    A --> B
    B --> C
    C --> D
    
    subgraph "Rule Types"
        E["defjvp() - general rules"]
        F["deflinear() - linear ops"] 
        G["defjvp_zero() - zero tangent"]
        H["defbilinear() - bilinear ops"]
    end
    
    E --> C
    F --> C
    G --> C
    H --> C
```

**JVP Rule Registration System**

Sources: [jax/interpreters/ad.py:36-41](), [jax/interpreters/ad.py:55-63]()

## Reverse-Mode Differentiation (VJP)

Reverse-mode AD computes vector-Jacobian products by running a forward pass to collect residuals, then a backward pass to compute gradients. This is implemented through the `backward_pass` function and transpose rules.

### VJP Implementation Structure

```mermaid
graph TB
    subgraph "VJP Phases"
        A["Forward Pass"]
        B["Residual Collection"]
        C["Backward Pass"]
        D["Cotangent Propagation"]
    end
    
    subgraph "Key Functions"
        E["vjp(f, *primals)"]
        F["linearize(f, *primals)"]
        G["backward_pass()"]
        H["primitive_transposes"]
    end
    
    subgraph "Data Flow"
        I["Jaxpr trace"]
        J["Residuals"]
        K["Cotangents"]
        L["Gradients"]
    end
    
    E --> A
    A --> B
    B --> C
    C --> D
    
    F --> A
    G --> C
    H --> D
    
    A --> I
    B --> J
    C --> K
    D --> L
```

**VJP Implementation Architecture**

The reverse-mode system works by:
1. Tracing the function to build a Jaxpr representation
2. Running the forward pass while collecting residuals 
3. Running the backward pass using transpose rules

| Component | Purpose | Location |
|-----------|---------|----------|
| `backward_pass` | Main reverse AD engine | [jax/interpreters/ad.py:28]() |
| `primitive_transposes` | Transpose rules registry | [jax/interpreters/ad.py:58]() |
| `linear_transpose` | Linear function transpose | [jax/interpreters/ad.py:51]() |
| `vjp` | User-facing VJP function | [jax/interpreters/ad.py:65]() |

Sources: [jax/interpreters/ad.py:65-79](), [jax/interpreters/ad.py:28-34]()

## Custom Derivative Rules

JAX provides `custom_jvp` and `custom_vjp` decorators for defining custom differentiation behavior, useful for numerical stability, efficiency, or mathematical correctness.

### Custom JVP Decorator

```mermaid
graph LR
    subgraph "custom_jvp Usage"
        A["@custom_jvp<br/>def f(x, y)"]
        B["f.defjvp(jvp_rule)"]
        C["CustomJVPCallPrimitive"]
        D["custom_jvp_call_p.bind()"]
    end
    
    subgraph "Execution Path"
        E["Function call"]
        F["Check for tracers"]
        G["Flatten arguments"]
        H["Call primitive"]
        I["Execute custom rule"]
    end
    
    A --> B
    B --> C
    E --> F
    F --> G
    G --> H
    H --> D
    D --> I
    C --> D
```

**Custom JVP Execution Flow**

The `custom_jvp` class allows users to override the automatic differentiation behavior:

```mermaid
graph TB
    subgraph "custom_jvp Structure"
        A["custom_jvp.__init__()"]
        B["custom_jvp.defjvp()"] 
        C["custom_jvp.__call__()"]
        D["_flatten_jvp()"]
    end
    
    subgraph "Primitive Binding"
        E["custom_jvp_call_p"]
        F["CustomJVPCallPrimitive"]
        G["Lowering rules"]
        H["Type checking"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
```

**Custom JVP Implementation Components**

Sources: [jax/_src/custom_derivatives.py:98-306](), [jax/_src/custom_derivatives.py:385-514]()

### Custom VJP Decorator

The `custom_vjp` decorator provides more control over reverse-mode differentiation by allowing users to specify both forward and backward passes:

| Component | Purpose | Location |
|-----------|---------|----------|
| `custom_vjp.__init__` | Initialize decorator | [jax/_src/custom_derivatives.py:553-577]() |
| `custom_vjp.defvjp` | Define forward/backward rules | [jax/_src/custom_derivatives.py:580-677]() |
| `CustomVJPCallPrimitive` | Primitive for custom VJP | [jax/_src/custom_derivatives.py:980-1033]() |
| `_flatten_fwd` | Forward pass transformation | [jax/_src/custom_derivatives.py:822-893]() |
| `_flatten_bwd` | Backward pass transformation | [jax/_src/custom_derivatives.py:898-967]() |

```mermaid
graph TB
    subgraph "custom_vjp Phases"
        A["Forward: f_fwd(primals)"]
        B["Returns: (output, residuals)"]
        C["Backward: f_bwd(residuals, cotangents)"]
        D["Returns: input cotangents"]
    end
    
    subgraph "Integration Points"
        E["custom_vjp_call_p"]
        F["Type checking"]
        G["DCE rules"]  
        H["Lowering"]
    end
    
    A --> B
    B --> C
    C --> D
    
    E --> F
    E --> G
    E --> H
```

**Custom VJP Execution Phases**

Sources: [jax/_src/custom_derivatives.py:519-742](), [jax/_src/custom_derivatives.py:980-1108]()

## AD Interpreter Integration

JAX's AD system integrates deeply with the core transformation infrastructure through traces and primitive processing.

### Trace Interaction

```mermaid
graph TB
    subgraph "Trace Stack"
        A["User Function Call"]
        B["AD Trace Layer"]
        C["Other Transforms"]
        D["Base Evaluation"]
    end
    
    subgraph "Primitive Processing"
        E["process_primitive()"]
        F["Lookup AD rule"]
        G["Apply rule"]
        H["Create output tracers"]
    end
    
    subgraph "Rule Resolution"
        I["primitive_jvps"]
        J["primitive_transposes"]
        K["Default rules"]
        L["Error handling"]
    end
    
    A --> B
    B --> C
    C --> D
    
    B --> E
    E --> F
    F --> G
    G --> H
    
    F --> I
    F --> J
    F --> K
    F --> L
```

**AD Trace Integration with JAX Transform System**

The AD system works by intercepting primitive operations and applying differentiation rules:

| Mechanism | Purpose | Implementation |
|-----------|---------|----------------|
| `JVPTrace.process_primitive` | Forward mode rule application | [jax/interpreters/ad.py:21]() |
| `backward_pass` | Reverse mode execution | [jax/interpreters/ad.py:28]() |
| `primitive_jvps` | Forward rule registry | [jax/interpreters/ad.py:57]() |
| `primitive_transposes` | Reverse rule registry | [jax/interpreters/ad.py:58]() |

### Composition with Other Transforms

JAX's AD system composes with other transformations like `jit`, `vmap`, and `pmap`:

```mermaid
graph LR
    subgraph "Transform Composition"
        A["grad(jit(f))"]
        B["jit(grad(f))"]
        C["vmap(grad(f))"]
        D["grad(vmap(f))"]
    end
    
    subgraph "Implementation"
        E["Trace ordering"]
        F["Rule composition"] 
        G["Batching AD rules"]
        H["JIT compilation of gradients"]
    end
    
    A --> E
    B --> H
    C --> G
    D --> F
```

**AD Composition with Other JAX Transforms**

Sources: [jax/interpreters/ad.py:40-76](), [tests/api_test.py:712-741]()

## Specialized AD Features

### Zero Tangent Handling

JAX optimizes differentiation by tracking zero tangents symbolically through the `Zero` class:

```mermaid
graph TB
    subgraph "Zero Tangent Types"
        A["Zero(aval)"]
        B["SymbolicZero(aval)"]
        C["instantiate_zeros()"]
        D["add_tangents()"]
    end
    
    subgraph "Optimization Benefits"
        E["Memory efficiency"]
        F["Computation skipping"]
        G["Sparse gradients"]
        H["Rule simplification"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

**Zero Tangent Optimization System**

### Linear Function Handling

JAX provides special handling for linear functions through `deflinear` and related mechanisms:

| Component | Purpose | Usage |
|-----------|---------|-------|
| `deflinear` | Mark functions as linear | [jax/interpreters/ad.py:39]() |
| `linear_transpose` | Transpose linear functions | [jax/interpreters/ad.py:51]() |
| `bilinear_transpose` | Handle bilinear operations | [jax/interpreters/ad.py:29]() |

Sources: [jax/interpreters/ad.py:24-67](), [jax/_src/custom_derivatives.py:69-78]()

---

# Page: Vectorization (vmap)

# Vectorization (vmap)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/jax.lax.rst](docs/jax.lax.rst)
- [jax/_src/lax/convolution.py](jax/_src/lax/convolution.py)
- [jax/_src/lax/lax.py](jax/_src/lax/lax.py)
- [jax/_src/lax/slicing.py](jax/_src/lax/slicing.py)
- [jax/_src/lax/windowed_reductions.py](jax/_src/lax/windowed_reductions.py)
- [jax/_src/stages.py](jax/_src/stages.py)
- [jax/core.py](jax/core.py)
- [jax/experimental/jet.py](jax/experimental/jet.py)
- [jax/experimental/pjit.py](jax/experimental/pjit.py)
- [jax/interpreters/ad.py](jax/interpreters/ad.py)
- [jax/interpreters/batching.py](jax/interpreters/batching.py)
- [jax/interpreters/partial_eval.py](jax/interpreters/partial_eval.py)
- [jax/interpreters/pxla.py](jax/interpreters/pxla.py)
- [jax/interpreters/xla.py](jax/interpreters/xla.py)
- [jax/lax/__init__.py](jax/lax/__init__.py)
- [tests/api_test.py](tests/api_test.py)
- [tests/core_test.py](tests/core_test.py)
- [tests/jet_test.py](tests/jet_test.py)
- [tests/lax_autodiff_test.py](tests/lax_autodiff_test.py)
- [tests/lax_test.py](tests/lax_test.py)
- [tests/lax_vmap_test.py](tests/lax_vmap_test.py)
- [tests/pmap_test.py](tests/pmap_test.py)

</details>



## Purpose and Scope

This document describes JAX's automatic vectorization system, implemented through the `vmap` transformation. Vectorization in JAX allows functions written for single examples to be automatically mapped over batch dimensions without explicit loops. This document covers:

- The batching interpreter and its core abstractions
- The user-facing `vmap` API and its parameters
- How batching rules are defined for primitives
- Integration with other transformations (jit, grad, pmap)

For parallel execution across devices, see [Parallelization (pmap)](#4.4). For distributed array sharding, see [Sharding System](#5.1). For the broader transformation infrastructure, see [Program Transformation System](#2.4).

## Overview

`vmap` (vectorizing map) is a function transformation that automatically vectorizes computations by introducing and manipulating batch dimensions. Instead of writing explicit loops over batch dimensions, users write functions for single examples and `vmap` handles the vectorization.

### Basic Operation

```mermaid
graph TB
    Input["Input Array<br/>(batch_size, ...dims...)"]
    VMapped["vmap(f, in_axes=0)"]
    Function["Function f<br/>operates on (...dims...)"]
    BatchedOps["Batched Operations<br/>Automatic vectorization"]
    Output["Output Array<br/>(batch_size, ...out_dims...)"]
    
    Input --> VMapped
    VMapped --> Function
    Function --> BatchedOps
    BatchedOps --> Output
    
    Note["in_axes=0: batch along axis 0<br/>out_axes=0: output batch along axis 0"]
    Note -.-> VMapped
```

**Sources:** [jax/_src/interpreters/batching.py](), [tests/api_test.py]()

### Conceptual Model

When `vmap` is applied to a function, it:

1. **Traces** the function with special `BatchTracer` objects that track batch dimensions
2. **Transforms** each primitive operation using registered batching rules
3. **Produces** a vectorized computation that operates on the full batch

The batch dimension (bdim) is an integer indicating which axis of an array represents the batch. A value of `None` indicates no batch dimension (broadcasted).

**Sources:** [jax/interpreters/batching.py:1-237]()

## Core Abstractions

### BatchTrace and BatchTracer

The batching interpreter uses specialized tracer objects to track batch dimensions through computations:

```mermaid
graph TB
    subgraph "Batching_Interpreter"
        BatchTrace["BatchTrace<br/>core.Trace subclass"]
        BatchTracer["BatchTracer<br/>core.Tracer subclass<br/>Stores (val, batch_dim)"]
        NotMapped["not_mapped<br/>Singleton sentinel"]
    end
    
    subgraph "Abstract_Values"
        AbstractValue["core.AbstractValue"]
        MappedAval["Mapped aval<br/>Batch dim removed from shape"]
    end
    
    subgraph "Primitive_Batching"
        Primitive["core.Primitive"]
        PrimitiveBatchers["primitive_batchers dict<br/>Primitive → batching_rule"]
        BatchingRule["batching_rule(args, dims, **params)<br/>→ (out, out_dim)"]
    end
    
    BatchTrace --> BatchTracer
    BatchTracer --> MappedAval
    BatchTracer --> NotMapped
    
    BatchTracer --> Primitive
    Primitive --> PrimitiveBatchers
    PrimitiveBatchers --> BatchingRule
    BatchingRule --> BatchTracer
```

**Key Types:**

| Type | Purpose | Location |
|------|---------|----------|
| `BatchTrace` | Trace object managing batching transformation | [jax/_src/interpreters/batching.py]() |
| `BatchTracer` | Tracer carrying `(val, batch_dim)` pairs where `batch_dim` is `int | NotMapped` | [jax/_src/interpreters/batching.py]() |
| `not_mapped` | Singleton sentinel indicating no batch dimension (exported as constant) | [jax/interpreters/batching.py:28]() |
| `primitive_batchers` | Registry mapping primitives to batching rules | [jax/interpreters/batching.py:29]() |
| `NotMapped` | Type representing unbatched values (deprecated) | [jax/interpreters/batching.py:78-80]() |

**Sources:** [jax/interpreters/batching.py:20-32](), [jax/_src/interpreters/batching.py]()

### Batch Dimensions

A batch dimension (`bdim`) is represented as an optional integer:

- **Integer `n`**: Array has a batch dimension at axis `n`
- **`None`**: No batch dimension; value is broadcasted across the batch

```mermaid
graph LR
    subgraph "Batched Array"
        BA["shape: (B, D1, D2)<br/>bdim: 0"]
    end
    
    subgraph "Unbatched Array"
        UA["shape: (D1, D2)<br/>bdim: None<br/>(broadcasted)"]
    end
    
    subgraph "Batched at axis 1"
        BA1["shape: (D1, B, D2)<br/>bdim: 1"]
    end
    
    BA -.->|"most common"| Note1["Batch is first axis"]
    UA -.->|"mapped over all batch elements"| Note2["Same value for all"]
    BA1 -.->|"can batch at any axis"| Note3["Flexible batch placement"]
```

**Sources:** [jax/_src/interpreters/batching.py](), [tests/api_test.py]()

## User-Facing API

### The vmap Function

The primary entry point is `jax.vmap`, which vectorizes a function:

```python
# Signature (conceptual)
vmap(
    fun: Callable,
    in_axes: int | None | Sequence[Any] = 0,
    out_axes: int | None | Sequence[Any] = 0,
    axis_name: str | None = None,
    axis_size: int | None = None
) -> Callable
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `fun` | `Callable` | Function to vectorize |
| `in_axes` | `int | None | Sequence` | Specifies which axes are batch dimensions in inputs |
| `out_axes` | `int | None | Sequence` | Specifies where batch dimensions appear in outputs |
| `axis_name` | `str | None` | Optional name for the mapped axis (used with collectives) |
| `axis_size` | `int | None` | Size of mapped axis (for abstract evaluation) |

**Sources:** [jax/_src/api.py](), [tests/api_test.py]()

### in_axes Specification

`in_axes` controls how input arguments are batched:

```mermaid
graph TB
    subgraph "in_axes Examples"
        Ex1["in_axes=0<br/>All args batched at axis 0"]
        Ex2["in_axes=None<br/>All args broadcasted"]
        Ex3["in_axes=(0, None, 1)<br/>Mixed batching:<br/>- arg0: batched at axis 0<br/>- arg1: broadcasted<br/>- arg2: batched at axis 1"]
        Ex4["in_axes={'x': 0, 'y': None}<br/>Named arguments"]
    end
    
    PyTree["in_axes matches input pytree structure"]
    
    Ex1 --> PyTree
    Ex2 --> PyTree
    Ex3 --> PyTree
    Ex4 --> PyTree
```

**Rules:**
- `in_axes` must be a pytree prefix of the input arguments
- Each leaf in `in_axes` is either an integer (axis position) or `None` (broadcast)
- If a single value, applies to all arguments

**Sources:** [tests/api_test.py](), [tests/pmap_test.py:659-676]()

### out_axes Specification

`out_axes` controls where batch dimensions appear in outputs:

```mermaid
graph LR
    Input["Batched Computation"]
    
    subgraph "out_axes=0 (default)"
        Out0["Output shape: (B, ...)<br/>Batch first"]
    end
    
    subgraph "out_axes=1"
        Out1["Output shape: (D1, B, D2, ...)<br/>Batch at position 1"]
    end
    
    subgraph "out_axes=None"
        OutNone["Reduce over batch<br/>(rare, special handling)"]
    end
    
    Input --> Out0
    Input --> Out1
    Input --> OutNone
```

**Sources:** [tests/pmap_test.py](), [jax/_src/interpreters/batching.py]()

## Batching Rules

Each JAX primitive must have a batching rule that defines how it operates on batched inputs. These rules are registered in `primitive_batchers`.

### Batching Rule Structure

```mermaid
graph TB
    subgraph "Batching_Rule_Signature"
        Inputs["args: Sequence[Any]<br/>dims: Sequence[int | NotMapped]<br/>**params: primitive params"]
        Rule["batching_rule function"]
        Output["tuple[Any, int | NotMapped]<br/>or tuple[Sequence[Any], Sequence[int | NotMapped]]"]
    end
    
    Inputs --> Rule
    Rule --> Output
    
    subgraph "Rule_Implementation"
        CheckDims["Check batch_dim values"]
        AlignDims["Call bdim_at_front or moveaxis<br/>to normalize batch position"]
        ApplyPrim["primitive.bind(...)<br/>on aligned arrays"]
        OutputDim["Return (result, out_bdim)"]
    end
    
    Rule --> CheckDims
    CheckDims --> AlignDims
    AlignDims --> ApplyPrim
    ApplyPrim --> OutputDim
```

**Common Batching Patterns:**

| Pattern | Registration Function | Description | Source |
|---------|---------------------|-------------|--------|
| Vectorized | `defvectorized(prim)` | Element-wise ops that naturally vectorize | [jax/interpreters/batching.py:26]() |
| Reducer | `defreducer(prim)` | Reductions that need axis adjustment | [jax/interpreters/batching.py:25]() |
| Broadcasting | `defbroadcasting(prim)` | Broadcasting operations | [jax/interpreters/batching.py:24]() |
| Custom | `primitive_batchers[prim] = rule` | Complex primitives needing manual rules | [jax/interpreters/batching.py:29]() |

**Sources:** [jax/interpreters/batching.py:20-32](), [jax/_src/interpreters/batching.py]()

### Example: Element-wise Operations

Element-wise operations use the `defvectorized` helper to automatically generate batching rules. The generated rule aligns batch dimensions and applies the primitive:

```python
# Conceptual batching rule registered via defvectorized(add_p)
# Actual implementation in jax/_src/interpreters/batching.py

def vectorized_batching_rule(prim, args, dims, **params):
    # For binary ops like add_p
    (x, y), (x_dim, y_dim) = args, dims
    
    # Handle case where both are batched
    if x_dim is not not_mapped and y_dim is not not_mapped:
        if x_dim != y_dim:
            # Move both to axis 0 for consistency
            x = moveaxis(x, x_dim, 0)
            y = moveaxis(y, y_dim, 0)
            return prim.bind(x, y, **params), 0
        return prim.bind(x, y, **params), x_dim
    
    # Handle case where only one is batched
    if x_dim is not_mapped:
        x = broadcast(x, y.shape[y_dim], y_dim)
        return prim.bind(x, y, **params), y_dim
    else:  # y_dim is not_mapped
        y = broadcast(y, x.shape[x_dim], x_dim)
        return prim.bind(x, y, **params), x_dim
```

**Actual Registration:** Primitives like `add_p`, `mul_p`, `sub_p` are registered using `defvectorized` which handles the batch dimension alignment automatically.

**Sources:** [jax/_src/interpreters/batching.py](), [jax/_src/lax/lax.py]()

### Example: Reduction Operations

Reductions use the `defreducer` helper to handle batch dimension adjustments in reduction axes:

```python
# Conceptual batching rule registered via defreducer(reduce_sum_p)
# Actual implementation in jax/_src/interpreters/batching.py

def reducer_batching_rule(prim, args, dims, *, axes, **params):
    (x,), (x_dim,) = args, dims
    
    if x_dim is not_mapped:
        # No batch dimension, apply normally
        return prim.bind(x, axes=axes, **params), not_mapped
    
    # Adjust reduction axes to account for batch dimension
    # If reducing axis i and i >= x_dim, shift it by 1
    adjusted_axes = tuple(
        ax + (ax >= x_dim) for ax in axes
    )
    out = prim.bind(x, axes=adjusted_axes, **params)
    
    # Output batch dim shifts down if axes before it were reduced
    num_reduced_before = sum(ax < x_dim for ax in adjusted_axes)
    out_dim = x_dim - num_reduced_before
    return out, out_dim
```

**Actual Registration:** Reduction primitives like `reduce_sum_p`, `reduce_max_p`, `reduce_min_p` are registered using `defreducer`.

**Sources:** [jax/_src/interpreters/batching.py](), [jax/_src/lax/lax.py]()

### Registering Batching Rules

```mermaid
graph TB
    subgraph "Registration_Methods"
        DefVec["defvectorized(prim)<br/>jax.interpreters.batching"]
        DefRed["defreducer(prim)<br/>jax.interpreters.batching"]
        DefBroad["defbroadcasting(prim)<br/>jax.interpreters.batching"]
        Manual["primitive_batchers[prim] = rule<br/>Direct dict assignment"]
    end
    
    subgraph "Rule_Registry"
        Registry["primitive_batchers<br/>dict[core.Primitive, Callable]<br/>Maps primitive to batching function"]
    end
    
    DefVec --> Registry
    DefRed --> Registry
    DefBroad --> Registry
    Manual --> Registry
    
    subgraph "Special_Registries"
        Axis["axis_primitive_batchers<br/>dict[core.Primitive, Callable]<br/>For collectives (psum, all_gather)"]
        Fancy["fancy_primitive_batchers<br/>dict[core.Primitive, Callable]<br/>For complex rules (gather, scatter)"]
    end
    
    Registry -.-> Axis
    Registry -.-> Fancy
```

**Registration Locations:**

| Registry | Export | Usage |
|----------|--------|-------|
| `primitive_batchers` | [jax/interpreters/batching.py:29]() | Standard batching rules |
| `axis_primitive_batchers` | [jax/interpreters/batching.py:21]() | Collective operations with named axes |
| `fancy_primitive_batchers` | [jax/interpreters/batching.py:27]() | Primitives needing special handling |

**Sources:** [jax/interpreters/batching.py:20-32](), [jax/_src/interpreters/batching.py]()

## Interaction with Other Transformations

### vmap with jit

`vmap` composes seamlessly with `jit` for compiled vectorized code:

```mermaid
graph LR
    subgraph "vmap(jit(f))"
        VM1["vmap wraps jit"]
        Trace1["Batch tracing"]
        Compile1["Each batch element compiled"]
    end
    
    subgraph "jit(vmap(f))"
        VM2["jit wraps vmap"]
        Trace2["Batch tracing first"]
        Compile2["Vectorized code compiled"]
    end
    
    VM1 --> Trace1 --> Compile1
    VM2 --> Trace2 --> Compile2
    
    Note["jit(vmap(f)) is typically more efficient:<br/>compiles vectorized computation once"]
    Note -.-> VM2
```

**Sources:** [tests/api_test.py](), [jax/_src/api.py]()

### vmap with grad

Vectorization and differentiation compose in both orders:

```mermaid
graph TB
    subgraph "vmap(grad(f))"
        VG["Vectorize gradient computation"]
        UseCase1["Use: Gradient over batch of inputs"]
    end
    
    subgraph "grad(vmap(f))"
        GV["Differentiate vectorized function"]
        UseCase2["Use: Gradient of batched computation"]
    end
    
    subgraph "Jacobian Patterns"
        Jac1["jax.vmap(jax.grad(f))<br/>Per-example gradients"]
        Jac2["jax.jacrev or jax.jacfwd<br/>Full Jacobian"]
    end
    
    VG --> UseCase1
    GV --> UseCase2
    
    UseCase1 --> Jac1
    UseCase2 --> Jac2
```

**Key Points:**
- `vmap(grad(f))`: Computes gradient independently for each example
- `grad(vmap(f))`: Computes gradient through the batched operation
- Both are valid but have different semantics and performance

**Sources:** [tests/api_test.py](), [jax/_src/interpreters/ad.py]()

### vmap with pmap

`vmap` and `pmap` can be nested for batching within parallel computation:

```mermaid
graph TB
    subgraph "Nested Vectorization"
        PMV["pmap(vmap(f))<br/>Device parallelism + vectorization"]
        VMP["vmap(pmap(f))<br/>Batch over device parallelism"]
    end
    
    subgraph "Usage Patterns"
        Pattern1["pmap over devices<br/>vmap within each device"]
        Pattern2["vmap over data batch<br/>pmap for model parallelism"]
    end
    
    PMV --> Pattern1
    VMP --> Pattern2
    
    Note["Device layout:<br/>(n_devices, batch_per_device, ...dims...)"]
    Note -.-> PMV
```

**Sources:** [tests/pmap_test.py:462-468](), [jax/interpreters/pxla.py]()

### Batching with Control Flow

Control flow primitives (`scan`, `while_loop`, `cond`) have special batching rules:

```mermaid
graph TB
    subgraph "Scan Batching"
        ScanIn["vmap(scan)<br/>Batch over scan iterations"]
        ScanRule["scan_batching_rule<br/>Vectorize loop body"]
        ScanOut["Batched scan output"]
    end
    
    subgraph "Cond Batching"
        CondIn["vmap(cond)<br/>Batch over conditions"]
        CondRule["cond_batching_rule<br/>Handle per-example branching"]
        CondOut["Batched conditional output"]
    end
    
    ScanIn --> ScanRule --> ScanOut
    CondIn --> CondRule --> CondOut
    
    Note["Control flow batching rules ensure<br/>correct semantics for vectorized control"]
    Note -.-> ScanRule
```

**Sources:** [jax/_src/lax/control_flow/](), [tests/api_test.py]()

## Implementation Details

### Tracing Mechanism

The `vmap` transformation works through the batching interpreter:

```mermaid
graph TB
    subgraph "vmap_Execution_Flow"
        Entry["jax.vmap(f, in_axes, out_axes)(*args)"]
        FlattenArgs["tree_flatten(args)<br/>Extract leaves"]
        ParseAxes["_parse_axes(in_axes, args)<br/>Match axes to flat args"]
        CreateTrace["BatchTrace(axis_size, axis_name)"]
        CreateTracers["BatchTracer(val, batch_dim)<br/>for each arg"]
        ExecuteFun["Execute f with BatchTracers"]
        PrimitiveOps["Primitive.bind intercepts"]
        LookupRule["primitive_batchers[prim]"]
        ApplyRule["batching_rule(args, dims, **params)"]
        CollectOutputs["Collect (out, out_dim) tuples"]
        MoveAxes["Move batch dims to out_axes positions"]
        UnflattenOut["tree_unflatten to original structure"]
    end
    
    Entry --> FlattenArgs
    FlattenArgs --> ParseAxes
    ParseAxes --> CreateTrace
    CreateTrace --> CreateTracers
    CreateTracers --> ExecuteFun
    ExecuteFun --> PrimitiveOps
    PrimitiveOps --> LookupRule
    LookupRule --> ApplyRule
    ApplyRule --> CollectOutputs
    CollectOutputs --> MoveAxes
    MoveAxes --> UnflattenOut
```

**Key Functions:**

- **`batch`**: Main entry point in [jax/_src/interpreters/batching.py]()
- **`BatchTrace.process_primitive`**: Looks up and applies batching rules
- **`BatchTracer.aval`**: Returns abstract value with batch dimension removed from shape

**Sources:** [jax/_src/interpreters/batching.py](), [jax/_src/api.py]()

### Batch Dimension Management

Key utilities for managing batch dimensions:

| Function | Purpose | Export Location |
|----------|---------|-----------------|
| `bdim_at_front(ndim, bdim, size, x)` | Move batch dim to position 0, add if not_mapped | [jax/interpreters/batching.py:22]() |
| `broadcast(x, sz, axis)` | Insert broadcast dimension of size `sz` at `axis` | [jax/interpreters/batching.py:23]() |
| `not_mapped` | Singleton sentinel value for unbatched arguments | [jax/interpreters/batching.py:28]() |

**Internal Utilities** (in [jax/_src/interpreters/batching.py]()):

- **`moveaxis(x, src, dst)`**: Move axis from `src` position to `dst`
- **`matchaxis(axis_size, src_axis, dst_axis, x)`**: Broadcast or move axis to match target position
- **`batch_jaxpr(jaxpr, axis_size, in_dims, out_dims)`**: Batch a Jaxpr computation
- **`_bdim_at_front`**: Internal implementation of `bdim_at_front`

**Sources:** [jax/interpreters/batching.py:20-32](), [jax/_src/interpreters/batching.py]()

### Vmappable Types

The vmappable system allows custom types to define batching behavior beyond standard pytrees:

```mermaid
graph TB
    subgraph "Vmappable_API"
        Register["register_vmappable(aval_type)<br/>jax.interpreters.batching"]
        Unregister["unregister_vmappable(aval_type)<br/>Remove registration"]
        Check["is_vmappable(x)<br/>Internal check"]
    end
    
    subgraph "Handler_Functions"
        ToElt["to_elt(aval, axis_size, axis)<br/>Batch → Element conversion"]
        FromElt["from_elt(aval, axis_size, axis)<br/>Element → Batch conversion"]
        MakeIota["make_iota(aval, axis_size, axis)<br/>Create index array"]
    end
    
    subgraph "Usage"
        Arrays["JAX Arrays<br/>Built-in support via ShapedArray"]
        CustomTypes["Custom AbstractValue types<br/>Opt-in registration"]
    end
    
    Register --> Handler_Functions
    Register --> Check
    
    Arrays -.->|"automatic"| Check
    CustomTypes -.->|"explicit"| Register
```

**Vmappable APIs:**

| Function | Purpose | Export |
|----------|---------|--------|
| `register_vmappable(aval_type, ...)` | Register custom type as vmappable with handlers | [jax/interpreters/batching.py:30]() |
| `unregister_vmappable(aval_type)` | Remove vmappable registration | [jax/interpreters/batching.py:31]() |

**Note:** Most users don't need vmappable registration; standard JAX arrays and pytrees work automatically. This is for advanced use cases with custom abstract value types.

**Sources:** [jax/interpreters/batching.py:30-31](), [jax/_src/interpreters/batching.py]()

### Advanced Features

#### Symbolic Zeros

The batching system integrates with automatic differentiation's symbolic zero system:

```python
# When batching gradients, zero tangents may be batched
# Example from jax/_src/interpreters/ad.py
from jax.interpreters.ad import Zero

# In a batched gradient computation:
# If tangent is Zero(), batching preserves it symbolically
def batch_zero(val, bdim):
    if bdim is not_mapped:
        return Zero.from_value(val), not_mapped
    return Zero.from_value(val), bdim  # Batched zero
```

**Key Integration Points:**

- `Zero` type from [jax/interpreters/ad.py:26]() represents symbolic zero tangents
- Batching rules check for `Zero` instances and preserve them without materialization
- Useful when batching over `vmap(grad(f))` where many tangents may be zero

**Sources:** [jax/_src/interpreters/ad.py](), [jax/_src/ad_util.py](), [jax/interpreters/ad.py:26]()

#### Dynamic Shapes

`vmap` supports arrays with dynamic (traced) batch sizes:

```mermaid
graph LR
    Static["Static batch size<br/>Known at trace time"]
    Dynamic["Dynamic batch size<br/>Traced dimension"]
    
    Static --> |"common case"| Efficient["Efficient compilation"]
    Dynamic --> |"advanced use"| Flexible["Flexible computation"]
```

**Sources:** [jax/_src/interpreters/batching.py]()

## Performance Considerations

### Memory Layout

Batch dimensions at the front (axis 0) are typically most efficient:

| Layout | Efficiency | Notes |
|--------|-----------|-------|
| `(batch, ...dims)` | ✓ High | Contiguous memory access |
| `(...dims, batch)` | ○ Medium | May require transposes |
| `(dim1, batch, dim2)` | ○ Medium | Depends on operation |

**Sources:** [tests/pmap_test.py](), [jax/_src/interpreters/batching.py]()

### Compilation Caching

`jit(vmap(f))` compiles the vectorized function once and caches it:

```mermaid
graph TB
    FirstCall["First call:<br/>jit(vmap(f))(x)"]
    Trace["Trace batched computation"]
    Lower["Lower to XLA"]
    Compile["Compile vectorized code"]
    Cache["Cache compiled executable"]
    
    SubsequentCall["Subsequent calls"]
    Lookup["Lookup in cache"]
    Execute["Execute cached code"]
    
    FirstCall --> Trace --> Lower --> Compile --> Cache
    SubsequentCall --> Lookup --> Execute
    
    Cache -.->|"cache hit"| Lookup
```

**Sources:** [jax/_src/stages.py](), [tests/api_test.py]()

### Best Practices

1. **Batch at axis 0**: Most efficient memory layout
2. **Compose with jit**: Use `jit(vmap(f))` for compiled vectorized code  
3. **Batch primitive operations**: Define batching rules for custom primitives
4. **Avoid in_axes pytree mismatch**: Ensure `in_axes` structure matches input structure

**Sources:** [tests/api_test.py](), [jax/_src/interpreters/batching.py]()

---

# Page: Parallelization (pmap)

# Parallelization (pmap)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/_src/ad_checkpoint.py](jax/_src/ad_checkpoint.py)
- [jax/_src/api.py](jax/_src/api.py)
- [jax/_src/array.py](jax/_src/array.py)
- [jax/_src/core.py](jax/_src/core.py)
- [jax/_src/custom_derivatives.py](jax/_src/custom_derivatives.py)
- [jax/_src/dispatch.py](jax/_src/dispatch.py)
- [jax/_src/interpreters/ad.py](jax/_src/interpreters/ad.py)
- [jax/_src/interpreters/mlir.py](jax/_src/interpreters/mlir.py)
- [jax/_src/interpreters/partial_eval.py](jax/_src/interpreters/partial_eval.py)
- [jax/_src/interpreters/pxla.py](jax/_src/interpreters/pxla.py)
- [jax/_src/mesh.py](jax/_src/mesh.py)
- [jax/_src/pjit.py](jax/_src/pjit.py)
- [jax/_src/sharding.py](jax/_src/sharding.py)
- [jax/_src/sharding_impls.py](jax/_src/sharding_impls.py)
- [jax/_src/stages.py](jax/_src/stages.py)
- [jax/_src/test_util.py](jax/_src/test_util.py)
- [jax/core.py](jax/core.py)
- [jax/experimental/pjit.py](jax/experimental/pjit.py)
- [jax/interpreters/ad.py](jax/interpreters/ad.py)
- [jax/interpreters/batching.py](jax/interpreters/batching.py)
- [jax/interpreters/mlir.py](jax/interpreters/mlir.py)
- [jax/interpreters/partial_eval.py](jax/interpreters/partial_eval.py)
- [jax/interpreters/pxla.py](jax/interpreters/pxla.py)
- [jax/interpreters/xla.py](jax/interpreters/xla.py)
- [tests/api_test.py](tests/api_test.py)
- [tests/array_test.py](tests/array_test.py)
- [tests/core_test.py](tests/core_test.py)
- [tests/pickle_test.py](tests/pickle_test.py)
- [tests/pjit_test.py](tests/pjit_test.py)
- [tests/pmap_test.py](tests/pmap_test.py)

</details>



## Purpose and Scope

This document describes `jax.pmap`, JAX's Single Program Multiple Data (SPMD) parallelization transformation that maps a function across multiple devices using axis names and collective operations. `pmap` replicates a function across devices and enables cross-replica communication through collective operations like `psum` and `pmean`.

For general multi-device sharding without SPMD replication, see [Sharding System](#5.1). For manual per-device control with explicit collective operations, see [Shard Map](#5.2). Note that `pmap` is considered legacy and is being gradually replaced by `jit(shard_map)` or direct use of `jax.jit` with sharding specifications.

---

## Overview

`pmap` parallelizes a function by executing it independently on multiple devices, with each device operating on a different slice of the input data along a "mapped" axis. The transformation introduces an **axis name** that serves as a handle for collective communication operations between replicas.

**Key Characteristics:**
- **SPMD Execution**: Same program runs on all devices with different data
- **Axis-Based Mapping**: Data is split along a leading axis (by default) and distributed across devices
- **Named Axes**: Axis names enable collective operations and nested parallelism
- **Collective Operations**: Built-in primitives for cross-replica communication (`psum`, `pmean`, `pmax`, etc.)
- **Device Assignment**: Maps to physical devices in a specific order

**Basic Example Pattern:**
```python
# Map function across devices along axis 0
f = pmap(lambda x: x * 2, axis_name='i')
x = jnp.arange(8 * 4).reshape(8, 4)  # First dim matches device count
result = f(x)  # Each device gets one slice
```

Sources: [jax/_src/api.py:1235-1350](), [tests/pmap_test.py:119-194]()

---

## Core Primitive and Execution

### The xla_pmap Primitive

The `xla_pmap_p` primitive is the fundamental building block of `pmap`. It encapsulates the logic for device mapping, data sharding, and replica management.

```mermaid
graph TB
    subgraph "User Code"
        A["pmap(f, axis_name='i')"]
    end
    
    subgraph "Transformation Layer"
        B["xla_pmap_impl"]
        C["xla_pmap_impl_lazy"]
        D["parallel_callable"]
    end
    
    subgraph "Compilation"
        E["MeshComputation"]
        F["PmapExecutable"]
        G["XLA Compilation"]
    end
    
    subgraph "Execution"
        H["ExecuteReplicated"]
        I["Device Assignment"]
        J["Result Handling"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    
    style A fill:#e1f5ff
    style F fill:#ffe1e1
    style H fill:#e1ffe1
```

**xla_pmap Primitive Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `axis_name` | `AxisName` | Identifier for collective operations |
| `axis_size` | `int` | Number of replicas (typically device count) |
| `global_axis_size` | `int` | Total axis size across all hosts |
| `devices` | `Sequence[Device]` | Specific device assignment |
| `in_axes` | `Sequence[int \| None]` | Which axes to map over per input |
| `out_axes` | `Sequence[int \| None]` | Which axes are mapped in outputs |
| `donated_invars` | `Sequence[bool]` | Buffer donation flags |
| `backend` | `str \| None` | Target backend (cpu, gpu, tpu) |

Sources: [jax/_src/interpreters/pxla.py:330-368](), [jax/_src/interpreters/pxla.py:3165-3181]()

---

## Axis Names and Collective Operations

### Axis Names

Axis names are hashable identifiers that label the mapped dimension. They serve as handles for:
- **Collective operations**: Operations that communicate across replicas
- **Nested parallelism**: Multiple `pmap` calls can use different axis names
- **Debugging**: Provides semantic meaning to parallel dimensions

```python
# Single axis
pmap(f, axis_name='batch')

# Multiple axes (nested pmap)
pmap(pmap(f, axis_name='model'), axis_name='data')
```

### Collective Operations

Collective operations reduce values across all replicas identified by an axis name. They are implemented as special primitives that insert cross-replica communication.

**Available Collectives:**

| Operation | Function | Description |
|-----------|----------|-------------|
| Sum | `lax.psum(x, 'axis')` | Sum across replicas |
| Mean | `lax.pmean(x, 'axis')` | Average across replicas |
| Max | `lax.pmax(x, 'axis')` | Maximum across replicas |
| Min | `lax.pmin(x, 'axis')` | Minimum across replicas |
| All-gather | `lax.all_gather(x, 'axis')` | Gather values from all replicas |
| All-to-all | `lax.all_to_all(x, 'axis', ...)` | Transpose across replicas |
| Permute | `lax.ppermute(x, 'axis', perm)` | Arbitrary permutation |

```mermaid
graph LR
    subgraph "Replica 0"
        R0["x = 1"]
    end
    
    subgraph "Replica 1"
        R1["x = 2"]
    end
    
    subgraph "Replica 2"
        R2["x = 3"]
    end
    
    subgraph "Replica 3"
        R3["x = 4"]
    end
    
    R0 --> C["psum(x, 'i')"]
    R1 --> C
    R2 --> C
    R3 --> C
    
    C --> O0["result = 10"]
    C --> O1["result = 10"]
    C --> O2["result = 10"]
    C --> O3["result = 10"]
    
    style C fill:#ffe1e1
```

**Collective Implementation:**

Collectives are lowered to XLA `AllReduce`, `AllGather`, and other cross-replica HLO operations. The axis name is resolved to a specific channel ID during compilation.

Sources: [jax/_src/interpreters/pxla.py:2818-2866](), [jax/_src/lax/parallel.py]()

---

## Device Mapping and Sharding

### PmapSharding

`PmapSharding` encapsulates the device assignment and index mapping for `pmap`-produced arrays. It wraps a `ShardingSpec` that describes how data is partitioned.

```mermaid
graph TB
    subgraph "PmapSharding Components"
        A["devices: np.ndarray"]
        B["ShardingSpec"]
        C["sharding_spec"]
    end
    
    subgraph "ShardingSpec Structure"
        D["sharding: Sequence[AvalDimSharding]"]
        E["mesh_mapping: Sequence[MeshDimAssignment]"]
    end
    
    subgraph "Sharding Types"
        F["NoSharding: Replicated"]
        G["Chunked: Split into equal pieces"]
        H["Unstacked: Fully sharded along axis"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    
    D --> F
    D --> G
    D --> H
    
    style A fill:#e1f5ff
    style C fill:#ffe1e1
```

**Key PmapSharding Methods:**

- `devices_indices_map(shape)`: Returns mapping from device to array indices
- `addressable_devices_indices_map(shape)`: Like above, but only local devices
- `shard_shape(global_shape)`: Returns the shape of data on each device
- `is_fully_replicated`: Whether all devices have full copy

### Device Assignment

By default, `pmap` uses `jax.local_devices()` in order. Custom device assignment is possible via the `devices` parameter:

```python
# Default: uses all local devices
f = pmap(fn)

# Custom: specify exact devices
devices = jax.devices()[:4]
f = pmap(fn, devices=devices)

# Backend-specific
f = pmap(fn, backend='cpu')
```

Device order matters: the first dimension of input arrays is split and distributed to devices in the specified order.

Sources: [jax/_src/sharding_impls.py:650-850](), [jax/_src/interpreters/pxla.py:2120-2250]()

---

## Tracing and Compilation Pipeline

### MapTracer

When a `pmap`-ped function is traced, `MapTracer` instances represent values inside the mapped context. Each `MapTracer` tracks:
- The original value (`val`)
- The batch dimension (`batch_dim`)
- The axis size

```mermaid
graph TB
    subgraph "Tracing Pipeline"
        A["pmap(f)(args)"]
        B["trace_to_jaxpr"]
        C["MapTrace"]
        D["MapTracer instances"]
        E["Jaxpr with mapped ops"]
    end
    
    subgraph "Primitive Handling"
        F["JVPTrace for AD"]
        G["BatchTrace for vmap"]
        H["MapTrace for pmap"]
    end
    
    subgraph "Batching Rules"
        I["primitive.def_batch"]
        J["batching_rules dict"]
        K["Handle batch dimension"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    C --> H
    H --> I
    I --> J
    J --> K
    
    style C fill:#e1f5ff
    style E fill:#ffe1e1
    style K fill:#fff4e1
```

**Batching Rules:**

Each primitive must define how it handles batched (mapped) inputs. The batching rule specifies:
- Which inputs are batched and along which dimension
- How to transform the operation for batched execution
- Which outputs are batched and their batch dimensions

Example batching rule structure:
```python
def primitive_batch(batched_args, batch_dims, **params):
    # batched_args: tuple of arrays, some batched
    # batch_dims: tuple of (int | None) indicating batch axis
    result = ...  # Transform primitive for batched execution
    result_batch_dim = ...  # Which axis is batched in result
    return result, result_batch_dim
```

Sources: [jax/_src/interpreters/pxla.py:150-280](), [jax/_src/interpreters/batching.py:300-500]()

---

## Compilation Architecture

### parallel_callable

The `parallel_callable` function is the core compilation coordinator for `pmap`. It:
1. Traces the function to produce a Jaxpr
2. Applies any transformations (AD, vmap)
3. Performs sharding inference
4. Lowers to MLIR/HLO
5. Compiles to a `PmapExecutable`

```mermaid
graph TB
    subgraph "Compilation Stages"
        A["parallel_callable"]
        B["Hash arguments for cache"]
        C["trace_to_jaxpr"]
        D["apply_primitive_specialization"]
        E["lower_mesh_computation"]
    end
    
    subgraph "Lowering"
        F["MeshComputation"]
        G["MLIR lowering"]
        H["XLA HLO generation"]
        I["Backend compilation"]
    end
    
    subgraph "Result"
        J["PmapExecutable"]
        K["ExecuteReplicated"]
        L["Result handlers"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    
    style A fill:#e1f5ff
    style F fill:#ffe1e1
    style J fill:#e1ffe1
```

### PmapExecutable

`PmapExecutable` wraps the compiled XLA executable and provides:
- **Execution**: `ExecuteReplicated` path for running across devices
- **Result handling**: Assembling sharded outputs into `jax.Array`
- **Device management**: Tracking which devices participate
- **Buffer donation**: Support for in-place updates

Key methods:
- `unsafe_call(*args)`: Execute with minimal overhead
- `__call__(*args)`: Execute with error checking
- Lower-level execution goes through `xla_extension.execute_replicated()`

Sources: [jax/_src/interpreters/pxla.py:800-1200](), [jax/_src/interpreters/pxla.py:1350-1500]()

---

## Input and Output Axes

### in_axes Parameter

The `in_axes` parameter specifies which axis of each input should be mapped over. It can be:
- `int`: Map over this axis (0 is default)
- `None`: Do not map (replicate across devices)
- Nested structure matching input pytree

```python
# Map over axis 0 of all inputs
pmap(f, in_axes=0)

# Don't map first arg, map second arg over axis 1
pmap(f, in_axes=(None, 1))

# Nested structure
pmap(f, in_axes={'a': 0, 'b': None})
```

### out_axes Parameter

The `out_axes_thunk` parameter (typically provided as `out_axes` in public API) specifies where the mapped axis appears in outputs:
- `int`: Mapped axis is at this position
- `None`: Output is not mapped (same across all devices)

```python
# Output has mapped axis at position 0
pmap(f, out_axes=0)

# Output has mapped axis at position 1
pmap(f, out_axes=1)
```

**Axis Movement:**

If `in_axes != out_axes`, JAX automatically moves axes:

```python
# Input: (n_devices, batch, features)
# in_axes=0, out_axes=1
# Output: (batch, n_devices, features)
f = pmap(lambda x: x, in_axes=0, out_axes=1)
```

Sources: [jax/_src/api.py:1235-1350](), [jax/_src/interpreters/pxla.py:2350-2450]()

---

## Nested pmap

Multiple `pmap` calls can be nested to create multi-dimensional device grids. Each level must have a unique axis name.

```python
# 2D device mesh: 4x2 = 8 devices
@pmap(axis_name='rows')
@pmap(axis_name='cols')
def f(x):
    # Can use psum with either 'rows' or 'cols'
    return lax.psum(x, 'rows') + lax.psum(x, 'cols')

# Input shape: (4, 2, batch_size, features)
x = jnp.ones((4, 2, 32, 128))
result = f(x)
```

**Nested Axis Resolution:**

```mermaid
graph TB
    subgraph "Outer pmap: axis_name='rows'"
        A["4 devices"]
        A1["Device 0"]
        A2["Device 1"]
        A3["Device 2"]
        A4["Device 3"]
    end
    
    subgraph "Inner pmap: axis_name='cols'"
        B["2 devices per row"]
        B1["Row 0: [D0, D1]"]
        B2["Row 1: [D2, D3]"]
        B3["Row 2: [D4, D5]"]
        B4["Row 3: [D6, D7]"]
    end
    
    subgraph "Collective Operations"
        C["psum(x, 'rows'): Sum within column"]
        D["psum(x, 'cols'): Sum within row"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    
    B1 --> C
    B1 --> D
    
    style A fill:#e1f5ff
    style B fill:#ffe1e1
    style C fill:#fff4e1
```

Nested `pmap` is less common now due to the introduction of `pjit` which handles multi-dimensional partitioning more naturally.

Sources: [tests/pmap_test.py:650-750](), [jax/_src/interpreters/pxla.py:2950-3050]()

---

## Static Arguments

Arguments can be marked as static (compile-time constant) using `static_broadcasted_argnums`:

```python
@pmap(static_broadcasted_argnums=(1,))
def f(x, mode):
    if mode == 'train':
        return x * 2
    else:
        return x

# Different 'mode' values trigger recompilation
result = f(x, 'train')
```

Static arguments:
- Are not mapped across devices
- Are broadcasted to all replicas
- Can be any hashable Python object
- Trigger recompilation when changed

Sources: [jax/_src/api.py:1335-1350](), [tests/pmap_test.py:1250-1350]()

---

## Comparison with pjit and shard_map

| Feature | pmap | pjit | shard_map |
|---------|------|------|-----------|
| **Primary Use** | SPMD replication | General sharding | Manual per-shard control |
| **Sharding Control** | Axis-based | PartitionSpec | Manual in_specs/out_specs |
| **Collective Ops** | Built-in (psum, pmean) | Via with_sharding_constraint | Explicit in function |
| **Device Mesh** | Implicit 1D | Explicit multi-D | Explicit multi-D |
| **Nested Parallelism** | Multiple pmaps | Single pjit call | Single shard_map call |
| **Status** | Legacy | Current | Advanced |

**Migration Path:**

```python
# Old pmap style
@pmap(axis_name='i')
def old_fn(x):
    return lax.psum(x, 'i')

# New pjit style
from jax.experimental.shard_map import shard_map
mesh = Mesh(devices, ('i',))
@jax.jit
@shard_map(mesh, in_specs=P('i'), out_specs=P('i'))
def new_fn(x):
    return lax.psum(x, 'i')
```

Sources: [jax/_src/pjit.py:1-100](), [jax/_src/shard_map.py:1-200](), [jax/interpreters/pxla.py:24-48]()

---

## Implementation Details

### Core Function Flow

```mermaid
graph TB
    subgraph "User API"
        A["jax.pmap(f, ...)"]
    end
    
    subgraph "API Layer jax/_src/api.py"
        B["pmap function wrapper"]
        C["Validate parameters"]
        D["Create PmappedFunction"]
    end
    
    subgraph "Execution jax/_src/interpreters/pxla.py"
        E["xla_pmap_impl_lazy"]
        F["abstractify arguments"]
        G["parallel_callable"]
    end
    
    subgraph "Compilation"
        H["trace_to_jaxpr"]
        I["MeshComputation"]
        J["lower_mesh_computation"]
        K["PmapExecutable"]
    end
    
    subgraph "Runtime"
        L["ExecuteReplicated"]
        M["shard_args"]
        N["Result assembly"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
    
    style A fill:#e1f5ff
    style G fill:#ffe1e1
    style K fill:#fff4e1
    style L fill:#e1ffe1
```

### Key Classes and Functions

| Entity | Location | Purpose |
|--------|----------|---------|
| `pmap` | [jax/_src/api.py:1235-1350]() | Public API entry point |
| `xla_pmap_p` | [jax/_src/interpreters/pxla.py:3165]() | Core primitive |
| `xla_pmap_impl` | [jax/_src/interpreters/pxla.py:369]() | Primitive implementation |
| `parallel_callable` | [jax/_src/interpreters/pxla.py:600-800]() | Compilation coordinator |
| `PmapExecutable` | [jax/_src/interpreters/pxla.py:1200-1400]() | Compiled executable wrapper |
| `MapTracer` | [jax/_src/interpreters/pxla.py:150-280]() | Tracer for pmap context |
| `PmapSharding` | [jax/_src/sharding_impls.py:650-850]() | Sharding specification |
| `ExecuteReplicated` | [jax/_src/interpreters/pxla.py:1450-1550]() | Execution strategy |

Sources: [jax/_src/api.py:1235-1350](), [jax/_src/interpreters/pxla.py:1-4000]()

---

## Configuration and Debugging

### Relevant Configuration Flags

```python
# Disable JIT to debug pmap
jax.config.update('jax_disable_jit', True)

# Enable pmap-shard_map merge optimization
jax.config.update('jax_pmap_shmap_merge', True)

# Debug distributed execution
jax.config.update('jax_distributed_debug', True)
```

### Common Debugging Techniques

1. **Check device assignment:**
   ```python
   result = pmap(f)(x)
   print(result.sharding.devices)
   ```

2. **Inspect compilation:**
   ```python
   f_pmap = pmap(f)
   lowered = f_pmap.lower(x)
   print(lowered.as_text())
   ```

3. **Profile execution:**
   ```python
   with jax.profiler.trace("pmap_profile"):
       result = pmap(f)(x)
   ```

Sources: [jax/_src/config.py:1-500](), [tests/pmap_test.py:100-200]()

---

# Page: Control Flow Primitives

# Control Flow Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/jax.lax.rst](docs/jax.lax.rst)
- [jax/_src/lax/convolution.py](jax/_src/lax/convolution.py)
- [jax/_src/lax/lax.py](jax/_src/lax/lax.py)
- [jax/_src/lax/slicing.py](jax/_src/lax/slicing.py)
- [jax/_src/lax/windowed_reductions.py](jax/_src/lax/windowed_reductions.py)
- [jax/_src/stages.py](jax/_src/stages.py)
- [jax/core.py](jax/core.py)
- [jax/experimental/jet.py](jax/experimental/jet.py)
- [jax/experimental/pjit.py](jax/experimental/pjit.py)
- [jax/interpreters/ad.py](jax/interpreters/ad.py)
- [jax/interpreters/batching.py](jax/interpreters/batching.py)
- [jax/interpreters/partial_eval.py](jax/interpreters/partial_eval.py)
- [jax/interpreters/pxla.py](jax/interpreters/pxla.py)
- [jax/interpreters/xla.py](jax/interpreters/xla.py)
- [jax/lax/__init__.py](jax/lax/__init__.py)
- [tests/api_test.py](tests/api_test.py)
- [tests/core_test.py](tests/core_test.py)
- [tests/jet_test.py](tests/jet_test.py)
- [tests/lax_autodiff_test.py](tests/lax_autodiff_test.py)
- [tests/lax_test.py](tests/lax_test.py)
- [tests/lax_vmap_test.py](tests/lax_vmap_test.py)
- [tests/pmap_test.py](tests/pmap_test.py)

</details>



## Purpose and Scope

This document describes JAX's structured control flow primitives: `lax.cond`, `lax.switch`, `lax.while_loop`, `lax.fori_loop`, and `lax.scan`. These primitives enable conditional execution and iterative computation within JAX programs while maintaining compatibility with all JAX transformations (jit, grad, vmap, pmap).

For general function transformations, see [Function Transformations](#4). For JIT compilation details, see [JIT Compilation](#4.1). For automatic differentiation, see [Automatic Differentiation](#4.2).

---

## Overview

JAX's control flow primitives provide structured alternatives to Python's native control flow (`if`, `while`, `for`) that can be traced, compiled, differentiated, and vectorized. Unlike Python control flow, these primitives:

- **Compile to efficient XLA operations** without unrolling loops at trace time
- **Support automatic differentiation** with proper gradient semantics
- **Work with vmap and pmap** for batched and distributed execution
- **Maintain functional purity** by operating on immutable state

All control flow primitives are accessed via the `jax.lax` module.

| Primitive | Purpose | Python Equivalent |
|-----------|---------|-------------------|
| `lax.cond` | Two-way conditional branch | `if`/`else` |
| `lax.switch` | Multi-way branch | `switch`/`case` |
| `lax.while_loop` | Condition-based iteration | `while` |
| `lax.fori_loop` | Fixed-count iteration | `for i in range(n)` |
| `lax.scan` | Stateful iteration with outputs | list comprehension with accumulator |

**Sources:** [tests/lax_control_flow_test.py:15-178]()

---

## Control Flow Primitives Architecture

```mermaid
graph TB
    subgraph "User API"
        Cond["lax.cond(pred, true_fn, false_fn, *args)"]
        Switch["lax.switch(index, branches, *args)"]
        While["lax.while_loop(cond_fn, body_fn, init)"]
        Fori["lax.fori_loop(lower, upper, body_fn, init)"]
        Scan["lax.scan(fn, init, xs)"]
    end
    
    subgraph "Core Primitives"
        CondP["cond_p"]
        SwitchP["switch_p (via cond_p)"]
        WhileP["while_p"]
        ScanP["scan_p"]
    end
    
    subgraph "Transformation Rules"
        JIT["JIT: Lower to XLA"]
        Grad["Grad: Custom VJP/JVP rules"]
        Vmap["Vmap: Batch over control flow"]
        Pmap["Pmap: Collective operations"]
    end
    
    subgraph "Compilation"
        Jaxpr["Jaxpr with control flow eqns"]
        MLIR["MLIR scf dialect"]
        XLA["XLA While/Conditional ops"]
    end
    
    Cond --> CondP
    Switch --> SwitchP
    While --> WhileP
    Fori --> WhileP
    Scan --> ScanP
    
    CondP --> JIT
    WhileP --> JIT
    ScanP --> JIT
    
    CondP --> Grad
    WhileP --> Grad
    ScanP --> Grad
    
    CondP --> Vmap
    WhileP --> Vmap
    ScanP --> Vmap
    
    JIT --> Jaxpr
    Jaxpr --> MLIR
    MLIR --> XLA
```

**Sources:** [tests/lax_control_flow_test.py:44-156](), [tests/api_test.py:45-73]()

---

## lax.cond: Conditional Branching

### Basic Usage

`lax.cond` implements a two-way conditional branch that selects between two functions based on a boolean predicate:

```python
lax.cond(pred, true_fun, false_fun, *operands)
```

**Parameters:**
- `pred`: Boolean scalar determining which branch to execute
- `true_fun`: Function called when `pred` is True
- `false_fun`: Function called when `pred` is False  
- `*operands`: Arguments passed to whichever function is selected

**Returns:** Output of the selected branch

### Type Requirements

Both branches must:
- Accept the same input types
- Return the same output types (same PyTree structure and dtypes)
- Be pure functions without side effects

**Sources:** [tests/lax_control_flow_test.py:54-68](), [tests/core_test.py:587-597]()

### Compilation Behavior

```mermaid
graph LR
    subgraph "Python Level"
        CondCall["lax.cond(x < 0, sin_fn, cos_fn, x)"]
    end
    
    subgraph "Tracing"
        TraceBoth["Trace both branches"]
        BranchJaxpr["Create branch_jaxprs"]
    end
    
    subgraph "Jaxpr"
        CondEqn["cond equation with branches"]
    end
    
    subgraph "Lowering"
        MLIRCond["scf.if in MLIR"]
        XLACond["XLA Conditional op"]
    end
    
    CondCall --> TraceBoth
    TraceBoth --> BranchJaxpr
    BranchJaxpr --> CondEqn
    CondEqn --> MLIRCond
    MLIRCond --> XLACond
```

During tracing, both branches are traced to create their Jaxprs. At runtime, only one branch executes.

**Sources:** [tests/lax_control_flow_test.py:54-68](), [tests/core_test.py:462-484]()

### Differentiation

`lax.cond` supports automatic differentiation. The gradient flows through the branch that was executed:

- **Forward mode (JVP):** Applies JVP to the executed branch
- **Reverse mode (VJP):** Applies VJP to the executed branch

The predicate itself is not differentiable and must not depend on traced values in a way that requires differentiation.

**Sources:** [tests/lax_control_flow_test.py:64-68]()

### Batching with vmap

When vmapped, `lax.cond` applies the conditional per-batch-element:

```python
# Each element follows its own branch
vmap(lambda x: lax.cond(x < 0, lambda y: -y, lambda y: y, x))
```

The predicate can vary per batch element, allowing different elements to execute different branches.

**Sources:** Test patterns show vmap compatibility throughout [tests/lax_control_flow_test.py]()

---

## lax.switch: Multi-way Branching

### Basic Usage

`lax.switch` generalizes `lax.cond` to multiple branches:

```python
lax.switch(index, branches, *operands)
```

**Parameters:**
- `index`: Integer scalar selecting which branch (0-indexed)
- `branches`: List of functions, one per branch
- `*operands`: Arguments passed to the selected function

**Returns:** Output of the selected branch

### Implementation

`lax.switch` can be implemented using `lax.cond` for a two-branch case:

[tests/lax_control_flow_test.py:55-57]()
```python
def cond_via_switch(pred, true_fun, false_fun, *args):
  index = lax.convert_element_type(pred, np.int32)
  return lax.switch(index, [false_fun, true_fun], *args)
```

For more branches, it compiles to nested conditionals or a switch statement in XLA.

**Sources:** [tests/lax_control_flow_test.py:54-68]()

---

## lax.while_loop: Conditional Iteration

### Basic Usage

`lax.while_loop` implements a while loop with a condition function:

```python
lax.while_loop(cond_fun, body_fun, init_val)
```

**Parameters:**
- `cond_fun`: Function `carry -> bool` that determines whether to continue
- `body_fun`: Function `carry -> carry` that updates the loop state
- `init_val`: Initial carry value

**Returns:** Final carry value after condition becomes False

### Carry State

The "carry" is the loop state that persists across iterations. It can be any PyTree structure:

[tests/lax_control_flow_test.py:180-201]()
```python
def loop_cond(state):
  pos, _ = state
  return lax.lt(pos, limit)

def loop_body(state):
  pos, count = state
  return (lax.add(pos, 1), lax.add(count, 1))

result = lax.while_loop(loop_cond, loop_body, (init, 0))
```

**Sources:** [tests/lax_control_flow_test.py:180-248]()

### Type Checking

The condition and body functions must satisfy strict type requirements:

```mermaid
graph TD
    InitVal["init_val: PyTree[T]"]
    CondFun["cond_fun(carry)"]
    BodyFun["body_fun(carry)"]
    
    CondOut["Returns: bool scalar"]
    BodyOut["Returns: PyTree[T]"]
    
    InitVal -->|"Same structure"| BodyFun
    BodyFun --> BodyOut
    BodyOut -->|"Must match init_val structure"| InitVal
    
    InitVal --> CondFun
    CondFun --> CondOut
    
    style CondOut fill:#f9f9f9
    style BodyOut fill:#f9f9f9
```

**Error Cases:**

[tests/lax_control_flow_test.py:313-337]()
- Condition must return a boolean scalar, not a tuple or other type
- Body input and output must have identical PyTree structure
- Body input and output must have matching dtypes

**Sources:** [tests/lax_control_flow_test.py:313-337]()

### Nested While Loops

While loops can be nested with closures capturing outer state:

[tests/lax_control_flow_test.py:214-248]()
```python
def outer_loop(num):
  def cond_fun(state):
    num, i, _ = state
    return lax.lt(i, num)
  
  def body_fun(state):
    num, i, count = state
    return (num, lax.add(i, 1), inner_loop(i, count))
  
  _, i, count = lax.while_loop(cond_fun, body_fun, (num, 0, 0))
  return (i, count)
```

**Sources:** [tests/lax_control_flow_test.py:214-248]()

### Batching Behavior

When vmapped, `lax.while_loop` batches over the carry state. Each batch element runs its own independent loop:

[tests/lax_control_flow_test.py:421-432]()
```python
def fun(x):
  return lax.while_loop(lambda x: x < 3, lambda x: x + 2, x)

ans = jax.vmap(fun)(np.array([0, 1, 2, 3]))
# expected = np.array([4, 3, 4, 3])
```

Different batch elements may execute different numbers of iterations.

**Sources:** [tests/lax_control_flow_test.py:421-475]()

### Differentiation

`lax.while_loop` supports automatic differentiation using implicit function theorem. The gradient computation involves:

1. Forward pass stores intermediate values
2. Backward pass runs loop in reverse, computing gradients

Special care is needed for loops with data-dependent termination conditions.

**Sources:** Implicit from test structure in [tests/lax_control_flow_test.py:90-96]()

---

## lax.fori_loop: Fixed-Count Iteration

### Basic Usage

`lax.fori_loop` implements a for loop with a fixed iteration count:

```python
lax.fori_loop(lower, upper, body_fun, init_val)
```

**Parameters:**
- `lower`: Starting index (inclusive)
- `upper`: Ending index (exclusive)
- `body_fun`: Function `(i, carry) -> carry` executed each iteration
- `init_val`: Initial carry value

**Returns:** Final carry value after `upper - lower` iterations

### Implementation

`lax.fori_loop` is implemented as a `lax.while_loop` with index tracking:

[tests/lax_control_flow_test.py:629-641]()
```python
def count(num):
  def body_fun(i, tot):
    return lax.add(tot, i)
  return lax.fori_loop(0, num, body_fun, 0)
```

**Sources:** [tests/lax_control_flow_test.py:525-657]()

### Unrolling

`lax.fori_loop` supports loop unrolling when the iteration count is static:

```python
lax.fori_loop(0, 10, body_fun, init, unroll=3)
```

**Unroll Options:**
- `unroll=True` or `unroll=False`: Boolean flag
- `unroll=N`: Unroll by factor of N
- Only works with static (compile-time constant) bounds

[tests/lax_control_flow_test.py:542-579]()

When unrolling is requested with dynamic bounds, JAX raises an error:

```
ValueError: Can only use `unroll` with static loop bounds
```

**Sources:** [tests/lax_control_flow_test.py:542-579]()

### Edge Cases

When `upper <= lower`, the loop body never executes and `init_val` is returned unchanged:

[tests/lax_control_flow_test.py:592-604]()
```python
# Returns init_val for non-positive iteration count
fori_loop(0, 0, body, init)   # returns init
fori_loop(0, -1, body, init)  # returns init
```

**Sources:** [tests/lax_control_flow_test.py:592-604]()

---

## lax.scan: Stateful Sequential Computation

### Basic Usage

`lax.scan` applies a function cumulatively over an input sequence, maintaining state:

```python
carry, ys = lax.scan(f, init, xs)
```

**Parameters:**
- `f`: Function `(carry, x) -> (carry, y)` applied to each element
- `init`: Initial carry value
- `xs`: Input sequence (leading dimension is scanned)

**Returns:**
- `carry`: Final carry state
- `ys`: Stacked outputs from all iterations

### Scan Function Signature

The scan function transforms carry and input to new carry and output:

```mermaid
graph LR
    subgraph "Iteration i"
        CarryIn["carry[i]"]
        Input["xs[i]"]
        ScanFn["f(carry, x)"]
        CarryOut["carry[i+1]"]
        Output["ys[i]"]
    end
    
    CarryIn --> ScanFn
    Input --> ScanFn
    ScanFn --> CarryOut
    ScanFn --> Output
    
    CarryOut -.->|"Next iteration"| CarryIn
```

[tests/lax_control_flow_test.py:105-112]()
```python
def scan_reference(f, init, xs):
  carry = init
  ys = []
  for x in xs:
    (carry, y) = f(carry, x)
    ys.append(y)
  return carry, concatenate(ys, axis=0)
```

**Sources:** [tests/lax_control_flow_test.py:105-112]()

### Scan Variants and Optimizations

JAX provides multiple scan implementations with different compilation strategies:

| Variant | Description | Use Case |
|---------|-------------|----------|
| `lax.scan` | Default implementation | General purpose |
| `lax.scan(unroll=N)` | Unroll N iterations | Small, fixed-size loops |
| `lax.scan(_split_transpose=True)` | Split transpose computation | AD optimization |
| `jax.checkpoint(lax.scan)` | Checkpoint for memory | Long sequences in AD |

**Sources:** [tests/lax_control_flow_test.py:74-88]()

### Checkpointing for Memory Efficiency

Scan can be wrapped with `jax.checkpoint` to trade computation for memory during differentiation:

[tests/lax_control_flow_test.py:74-79]()
```python
def scan_with_checkpoint(f, *args, **kwargs):
  return jax.checkpoint(
    partial(lax.scan, f, **kwargs),
    policy=checkpoint_policies.nothing_saveable
  )(*args)
```

This is useful for long sequences where storing all intermediate values would be prohibitive.

**Sources:** [tests/lax_control_flow_test.py:74-88]()

### Type Checking

Scan requires consistent types throughout:
- `init` type must match carry type from `f`
- All `ys[i]` must have the same type
- Leading dimension of `xs` determines iteration count

[tests/core_test.py:486-494]()

**Sources:** [tests/core_test.py:486-494]()

### Batching with vmap

When vmapped, scan batches over both the carry and the input sequence:

```python
# xs has shape (batch, sequence_length, features)
# Runs independent scans for each batch element
vmap(lambda xs: lax.scan(f, init, xs))(xs)
```

**Sources:** [tests/lax_control_flow_test.py:462-468]()

---

## Compilation and Transformation Pipeline

### Control Flow in Jaxpr

Control flow primitives appear as equations in Jaxpr with sub-Jaxprs for branches/bodies:

```mermaid
graph TB
    subgraph "High-level Function"
        UserCode["def f(x):<br/>  if x < 0:<br/>    return sin(x)<br/>  else:<br/>    return cos(x)"]
    end
    
    subgraph "Jaxpr Representation"
        CondEqn["cond equation"]
        TrueBranch["true_jaxpr: sin(x)"]
        FalseBranch["false_jaxpr: cos(x)"]
    end
    
    subgraph "Lowering to MLIR"
        ScfIf["scf.if operation"]
        TrueBlock["true block"]
        FalseBlock["false block"]
    end
    
    subgraph "XLA Compilation"
        XLACond["XLA Conditional"]
        XLATrue["true computation"]
        XLAFalse["false computation"]
    end
    
    UserCode --> CondEqn
    CondEqn --> TrueBranch
    CondEqn --> FalseBranch
    
    CondEqn --> ScfIf
    TrueBranch --> TrueBlock
    FalseBranch --> FalseBlock
    
    ScfIf --> XLACond
    TrueBlock --> XLATrue
    FalseBlock --> XLAFalse
```

**Sources:** [tests/core_test.py:462-484](), [tests/lax_control_flow_test.py:118-156]()

### Jaxpr Type Checking

JAX validates control flow Jaxpr structures to ensure type safety:

[tests/core_test.py:462-484]()
```python
# Both branches must have same input/output types
jaxpr = make_jaxpr(lambda x: lax.switch(0, [jnp.sin, jnp.cos], x))(1.).jaxpr
# Error if branches[0] has different signature than branches[1]
```

Common errors:
- Branch input/output count mismatch
- Branch type mismatches
- Carry state structure mismatch in loops

**Sources:** [tests/core_test.py:458-527]()

### Interaction with JIT

Control flow primitives are designed to work efficiently with `jax.jit`:

```python
@jax.jit
def f(x, n):
  def body(i, carry):
    return carry + jnp.sin(i)
  return lax.fori_loop(0, n, body, x)
```

JIT compilation:
1. Traces control flow to create Jaxpr
2. Lowers Jaxpr to MLIR with structured control flow
3. XLA compiles to native while/conditional operations
4. No Python loops executed at runtime

**Sources:** [tests/lax_control_flow_test.py:118-156]()

### Interaction with Automatic Differentiation

Control flow primitives have custom AD rules:

**While Loop Gradient:**
```mermaid
graph TB
    Forward["Forward pass:<br/>Store (cond, body) traces"]
    Backward["Backward pass:<br/>Reconstruct intermediate values"]
    Gradient["Compute gradients via<br/>implicit function theorem"]
    
    Forward --> Backward
    Backward --> Gradient
```

**Scan Gradient:**
- Forward mode: Scan through with tangents
- Reverse mode: Reverse scan through cotangents
- Checkpointing controls memory/compute tradeoff

**Sources:** [tests/lax_control_flow_test.py:74-96]()

---

## Advanced Features and Patterns

### Nested Control Flow

Control flow primitives can be arbitrarily nested:

[tests/lax_control_flow_test.py:214-248]()
```python
# While loop containing a while loop
def outer_loop(num):
  def body_fun(state):
    return (num, i + 1, inner_loop(i, count))
  return lax.while_loop(cond_fun, body_fun, init)

# Scan containing a cond
def scan_fn(carry, x):
  y = lax.cond(x > 0, lambda x: x**2, lambda x: -x, x)
  return carry + y, y
```

**Sources:** [tests/lax_control_flow_test.py:214-248](), [tests/lax_control_flow_test.py:352-395]()

### Dynamic Update Inside Loops

Control flow can contain dynamic array updates:

[tests/lax_control_flow_test.py:352-395]()
```python
def body_fun(state):
  i, arr, out = state
  arr_i_j = lax.dynamic_index_in_dim(arr, i, 0)
  out = lax.dynamic_update_slice(out, arr_i_j, (i, j))
  return (i + 1, arr, out)

result = lax.while_loop(cond_fun, body_fun, (0, arr, out))
```

**Sources:** [tests/lax_control_flow_test.py:352-395]()

### Complex Predicates

While loop conditions can use complex boolean logic:

[tests/lax_control_flow_test.py:397-419]()
```python
def cond_fun(state):
  arr, num, i, _ = state
  # Conjunction of multiple conditions
  return lax.bitwise_and(lax.lt(i, num), lax.lt(i, arr.shape[0]))
```

**Sources:** [tests/lax_control_flow_test.py:397-419]()

### Axis Names in Vectorized Contexts

Control flow primitives respect axis names when used inside vmap or pmap:

[tests/lax_control_flow_test.py:434-450]()
```python
def fun(x):
  # Uses axis index from vmap's axis_name
  return lax.while_loop(
    lambda x: x < lax.axis_index('i'),
    lambda x: x + 2,
    x
  )

ans = jax.vmap(fun, axis_name='i')(np.array([0, 0, 0, 0]))
```

**Sources:** [tests/lax_control_flow_test.py:434-450]()

---

## Error Handling and Validation

### Callable Validation

All control flow primitives validate that branch/body functions are callable:

[tests/lax_control_flow_test.py:165-178]()
```python
not_callable = 42

# All raise TypeError with message indicating expected callable
lax.fori_loop(0, 1, not_callable, 0)  # "lax.fori_loop.*callable"
lax.while_loop(not_callable, not_callable, 0)  # "lax.while_loop.*callable"  
lax.cond(0, not_callable, not_callable)  # "lax.cond.*callable"
lax.scan(not_callable, 0, 1)  # "lax.scan.*callable"
```

**Sources:** [tests/lax_control_flow_test.py:165-178]()

### Type Mismatch Errors

Control flow primitives provide detailed error messages for type mismatches:

```
TypeError: while_loop body function carry input and carry output must 
have the same pytree structure, but they differ:

The input carry c is a tuple with 2 elements
The output carry is a tuple with 3 elements
```

[tests/lax_control_flow_test.py:313-337]()

**Sources:** [tests/lax_control_flow_test.py:313-337]()

### Reference Implementations

Test utilities provide reference Python implementations for verification:

[tests/lax_control_flow_test.py:99-112]()
```python
def while_loop_reference(cond, body, carry):
  while cond(carry):
    carry = body(carry)
  return carry

def scan_reference(f, init, xs):
  carry = init
  ys = []
  for x in xs:
    (carry, y) = f(carry, x)
    ys.append(y)
  return carry, concatenate(ys, axis=0)
```

**Sources:** [tests/lax_control_flow_test.py:99-112]()

---

## Summary Table: Control Flow Primitives

| Primitive | Key Parameters | Output | AD Support | Vmap Support | Pmap Support |
|-----------|---------------|---------|------------|--------------|--------------|
| `lax.cond` | pred, true_fn, false_fn | Selected branch output | ✓ | ✓ | ✓ |
| `lax.switch` | index, branches | Selected branch output | ✓ | ✓ | ✓ |
| `lax.while_loop` | cond_fn, body_fn, init | Final carry | ✓ | ✓ | ✓ |
| `lax.fori_loop` | lower, upper, body_fn, init | Final carry | ✓ | ✓ | ✓ |
| `lax.scan` | f, init, xs | (final carry, outputs) | ✓ | ✓ | ✓ |

**Key Design Principles:**
- All primitives maintain functional purity
- All primitives support the full JAX transformation system
- All primitives compile to efficient native operations
- All primitives provide detailed error messages for type mismatches

**Sources:** [tests/lax_control_flow_test.py:15-657](), [tests/core_test.py:458-597]()

---

# Page: Distributed Computing

# Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/_src/BUILD](jax/_src/BUILD)
- [jax/_src/ad_checkpoint.py](jax/_src/ad_checkpoint.py)
- [jax/_src/api.py](jax/_src/api.py)
- [jax/_src/array.py](jax/_src/array.py)
- [jax/_src/core.py](jax/_src/core.py)
- [jax/_src/custom_derivatives.py](jax/_src/custom_derivatives.py)
- [jax/_src/deprecations.py](jax/_src/deprecations.py)
- [jax/_src/dispatch.py](jax/_src/dispatch.py)
- [jax/_src/hijax.py](jax/_src/hijax.py)
- [jax/_src/interpreters/ad.py](jax/_src/interpreters/ad.py)
- [jax/_src/interpreters/mlir.py](jax/_src/interpreters/mlir.py)
- [jax/_src/interpreters/partial_eval.py](jax/_src/interpreters/partial_eval.py)
- [jax/_src/interpreters/pxla.py](jax/_src/interpreters/pxla.py)
- [jax/_src/lax/parallel.py](jax/_src/lax/parallel.py)
- [jax/_src/mesh.py](jax/_src/mesh.py)
- [jax/_src/pjit.py](jax/_src/pjit.py)
- [jax/_src/shard_map.py](jax/_src/shard_map.py)
- [jax/_src/sharding.py](jax/_src/sharding.py)
- [jax/_src/sharding_impls.py](jax/_src/sharding_impls.py)
- [jax/_src/test_util.py](jax/_src/test_util.py)
- [jax/experimental/shard_map.py](jax/experimental/shard_map.py)
- [jax/interpreters/mlir.py](jax/interpreters/mlir.py)
- [tests/array_test.py](tests/array_test.py)
- [tests/custom_api_test.py](tests/custom_api_test.py)
- [tests/hijax_test.py](tests/hijax_test.py)
- [tests/pickle_test.py](tests/pickle_test.py)
- [tests/pjit_test.py](tests/pjit_test.py)
- [tests/shard_map_test.py](tests/shard_map_test.py)

</details>



JAX provides distributed computing capabilities for executing computations across multiple devices, from single-machine multi-GPU setups to large-scale multi-host clusters. This page provides an overview of the core concepts and APIs.

**Subsection Organization:**
- **Section 5.1 Sharding System**: Detailed coverage of `Mesh`, `PartitionSpec`, `NamedSharding`, and the unified `jax.jit` API with automatic SPMD partitioning
- **Section 5.2 Shard Map**: Manual per-device computation with explicit collective operations using `jax.shard_map`

---

## Overview

JAX's distributed computing model is based on Single Program Multiple Data (SPMD) execution, where the same program runs on multiple devices with different data shards:

**Key Components:**

| Component | Description | Primary Files |
|-----------|-------------|---------------|
| `Mesh` | Named device grid topology | [jax/_src/mesh.py:1-300]() |
| `PartitionSpec` | Specification of how array dimensions map to mesh axes | [jax/_src/partition_spec.py]() |
| `NamedSharding` | Combines `Mesh` and `PartitionSpec` to define array layout | [jax/_src/named_sharding.py](), [jax/_src/sharding_impls.py:37-42]() |
| `jax.jit` with shardings | Automatic distributed execution with SPMD partitioning | [jax/_src/pjit.py:422-679](), [jax/_src/api.py:194-354]() |
| `jax.shard_map` | Manual per-device programming with explicit collectives | [jax/_src/shard_map.py]() |
| Collective operations | `psum`, `all_gather`, `all_to_all`, etc. | [jax/_src/lax/parallel.py:59-500]() |

**Execution Flow:**

1. User defines `Mesh` and `PartitionSpec` to describe data distribution
2. `jax.jit` with `in_shardings`/`out_shardings` compiles function with SPMD semantics
3. XLA SPMD partitioner automatically inserts collective communication
4. PJRT runtime executes per-device computations with cross-device synchronization

Sources: [jax/_src/pjit.py:1-100](), [jax/_src/api.py:194-354](), [jax/_src/mesh.py:1-50](), [jax/_src/sharding_impls.py:1-100]()

---

## Core Abstractions

### Mesh

**Mesh Class - Device Grid Topology**

```mermaid
graph TB
    subgraph "Mesh Construction"
        devices_input["np.array(jax.devices())<br/>Device array"]
        axis_names_input["axis_names: tuple[str, ...]<br/>e.g. ('x', 'y')"]
        mesh_init["Mesh.__init__()"]
    end
    
    subgraph "Mesh Instance"
        mesh_devices["mesh.devices: np.ndarray"]
        mesh_shape["mesh.shape: dict[str, int]"]
        mesh_axis_names["mesh.axis_names: tuple"]
        abstract_mesh["mesh.abstract_mesh: AbstractMesh"]
        device_ids["mesh.device_ids: np.ndarray<br/>Device IDs for indexing"]
    end
    
    subgraph "Context Management"
        context_enter["mesh.__enter__()"]
        thread_resources["mesh_lib.thread_resources.env<br/>ThreadLocalState"]
        physical_mesh_storage["physical_mesh attribute"]
    end
    
    devices_input --> mesh_init
    axis_names_input --> mesh_init
    mesh_init --> mesh_devices
    mesh_init --> mesh_shape
    mesh_init --> mesh_axis_names
    mesh_init --> abstract_mesh
    mesh_init --> device_ids
    
    mesh_init --> context_enter
    context_enter --> thread_resources
    thread_resources --> physical_mesh_storage
```

The `Mesh` class ([jax/_src/mesh.py:178-350]()) organizes devices into a multi-dimensional grid with named axes:

```python
# Create 2x2 mesh from 4 devices
devices = np.array(jax.devices()[:4]).reshape(2, 2)
mesh = Mesh(devices, axis_names=('x', 'y'))

# Access properties
mesh.shape       # {'x': 2, 'y': 2}
mesh.devices     # 2x2 np.ndarray of Device objects
mesh.axis_names  # ('x', 'y')
mesh.device_ids  # Integer IDs for device indexing
```

**Context Manager Pattern:**

The mesh context manager ([jax/_src/mesh.py:242-260]()) stores the mesh in `mesh_lib.thread_resources`:

```python
with mesh:
    # mesh is active for jit/shard_map calls
    result = jax.jit(fn, in_shardings=P('x'))(x)
```

Sources: [jax/_src/mesh.py:178-350](), [jax/_src/mesh.py:70-120](), [tests/pjit_test.py:223-240]()

### PartitionSpec

**PartitionSpec - Dimension to Mesh Axis Mapping**

```mermaid
graph TB
    subgraph "PartitionSpec Variants"
        p_single["P('x')<br/>Single axis"]
        p_multi["P('x', 'y')<br/>Multiple axes"]
        p_none["P(None, 'x')<br/>Replicated + sharded"]
        p_tuple["P(('x', 'y'))<br/>Flattened mesh axes"]
        p_replicated["P() or P(None)<br/>Fully replicated"]
        p_unconstrained["P(P.UNCONSTRAINED)<br/>Compiler decides"]
    end
    
    subgraph "PartitionSpec Processing"
        flatten_spec["flatten_spec(spec)<br/>Normalize to tuple"]
        prepare_axis_resources["prepare_axis_resources()<br/>Validate against mesh"]
        canonicalize_spec["Canonicalize None values"]
    end
    
    subgraph "Sharding Creation"
        named_sharding["NamedSharding(mesh, spec)"]
        to_gspmd["to_gspmd_sharding()<br/>Convert to XLA OpSharding"]
    end
    
    p_single --> flatten_spec
    p_multi --> flatten_spec
    p_none --> flatten_spec
    p_tuple --> flatten_spec
    flatten_spec --> prepare_axis_resources
    prepare_axis_resources --> canonicalize_spec
    canonicalize_spec --> named_sharding
    named_sharding --> to_gspmd
```

`PartitionSpec` ([jax/_src/partition_spec.py:58-180]()) specifies how array dimensions map to mesh axes:

**Syntax Examples:**

| PartitionSpec | Meaning | Array Sharding |
|---------------|---------|----------------|
| `P('x')` | Shard dim 0 over mesh axis 'x' | Each device gets 1/N of dim 0 |
| `P('x', 'y')` | Shard dims 0,1 over 'x','y' | Each device gets 1/(N×M) slice |
| `P(None, 'x')` | Replicate dim 0, shard dim 1 | Dim 0 replicated, dim 1 split |
| `P(('x', 'y'))` | Flatten 'x','y', shard dim 0 | Dim 0 split across N×M devices |
| `P()` or `P(None)` | Fully replicated | All devices have full array |
| `P(P.UNCONSTRAINED)` | Compiler chooses | XLA decides optimal sharding |

**Processing Functions:**

- `flatten_spec()` ([jax/_src/named_sharding.py:72-90]()): Normalizes PartitionSpec to flat tuple
- `prepare_axis_resources()` ([jax/_src/sharding_impls.py:935-1015]()): Validates and prepares specs for compilation
- Validation ensures axis names exist in mesh and spec length matches array ndim

Sources: [jax/_src/partition_spec.py:58-180](), [jax/_src/named_sharding.py:72-90](), [jax/_src/sharding_impls.py:935-1015](), [tests/pjit_test.py:267-291]()

### NamedSharding

**NamedSharding - Concrete Array Layout Specification**

```mermaid
graph TB
    subgraph "NamedSharding Construction"
        mesh_input["Mesh instance"]
        spec_input["PartitionSpec instance"]
        named_sharding_init["NamedSharding.__init__()"]
    end
    
    subgraph "NamedSharding Methods"
        device_assignment["_device_assignment<br/>Flattened device list"]
        shard_shape["shard_shape(global_shape)<br/>Per-device shape calculation"]
        devices_indices_map["devices_indices_map(global_shape)<br/>Device -> Index mapping"]
        is_fully_replicated["is_fully_replicated<br/>Check if replicated"]
        addressable_devices_indices_map["addressable_devices_indices_map()<br/>Local device indices"]
    end
    
    subgraph "Conversion & Usage"
        to_xla["_to_xla_hlo_sharding()<br/>Convert to OpSharding proto"]
        named_sharding_to_xla["named_sharding_to_xla_hlo_sharding()"]
        pjit_in_shardings["jax.jit in_shardings parameter"]
        device_put_usage["jax.device_put(arr, sharding)"]
        sharding_constraint["with_sharding_constraint(x, sharding)"]
    end
    
    mesh_input --> named_sharding_init
    spec_input --> named_sharding_init
    named_sharding_init --> device_assignment
    named_sharding_init --> shard_shape
    named_sharding_init --> devices_indices_map
    named_sharding_init --> is_fully_replicated
    named_sharding_init --> addressable_devices_indices_map
    
    named_sharding_init --> to_xla
    to_xla --> named_sharding_to_xla
    named_sharding_init --> pjit_in_shardings
    named_sharding_init --> device_put_usage
    named_sharding_init --> sharding_constraint
```

`NamedSharding` ([jax/_src/named_sharding.py:155-400]()) combines `Mesh` and `PartitionSpec`:

```python
mesh = Mesh(devices, ('x', 'y'))
sharding = NamedSharding(mesh, P('x', 'y'))

# Create sharded array
arr = jax.device_put(data, sharding)

# Use in jit
@jax.jit(in_shardings=sharding, out_shardings=sharding)
def f(x):
    return x * 2
```

**Key Methods:**

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `shard_shape(shape)` | Calculate per-device shape | [jax/_src/sharding_impls.py:250-280]() |
| `devices_indices_map(shape)` | Map devices to array slices | [jax/_src/named_sharding.py:230-270]() |
| `is_fully_replicated` | Check if replicated | [jax/_src/sharding_impls.py:320-330]() |
| `_to_xla_hlo_sharding()` | Convert to XLA OpSharding | [jax/_src/named_sharding.py:400-500]() |
| `addressable_devices_indices_map()` | Local process device mapping | [jax/_src/sharding_impls.py:450-480]() |

**Internal Conversion:**

`NamedSharding` → `GSPMDSharding` → XLA `OpSharding` proto via `named_sharding_to_xla_hlo_sharding()` ([jax/_src/named_sharding.py:665-750]())

Sources: [jax/_src/named_sharding.py:155-400](), [jax/_src/sharding_impls.py:250-480](), [tests/pjit_test.py:503-576]()

---

## Distributed Execution with jax.jit

```mermaid
graph TB
    subgraph "User Code"
        Function["def f(x, y):<br/>  return x @ y"]
        InputArrays["x: Array<br/>y: Array"]
    end
    
    subgraph "Sharding Specification"
        InShardings["in_shardings=<br/>(P('x'), P('y'))"]
        OutShardings["out_shardings=<br/>P('x', 'y')"]
        MeshContext["Mesh context<br/>or explicit mesh"]
    end
    
    subgraph "Compilation"
        PjitInfo["PjitInfo<br/>Parsed arguments"]
        Tracing["Trace function<br/>with abstract inputs"]
        Jaxpr["Jaxpr IR<br/>with sharding annotations"]
        MLIR["MLIR/StableHLO<br/>with GSPMD shardings"]
        XLA["XLA compilation<br/>SPMD partitioner"]
    end
    
    subgraph "Execution"
        ShardInputs["Shard input arrays<br/>across devices"]
        Execute["Execute per-device<br/>computations"]
        Collectives["Insert collectives<br/>for communication"]
        GatherOutputs["Assemble output<br/>arrays"]
    end
    
    Function --> InShardings
    InputArrays --> InShardings
    InShardings --> PjitInfo
    OutShardings --> PjitInfo
    MeshContext --> PjitInfo
    PjitInfo --> Tracing
    Tracing --> Jaxpr
    Jaxpr --> MLIR
    MLIR --> XLA
    XLA --> ShardInputs
    ShardInputs --> Execute
    Execute --> Collectives
    Collectives --> GatherOutputs
```

**jax.jit with Sharding**

The `jax.jit` transformation supports distributed execution through `in_shardings` and `out_shardings` parameters:

```python
@jax.jit(
    in_shardings=P('x', 'y'),       # Input sharding spec
    out_shardings=P('x', None)      # Output sharding spec
)
def f(x):
    return jnp.sum(x, axis=1)

# With mesh context
mesh = Mesh(devices, ('x', 'y'))
with mesh:
    result = f(input_array)
```

**Key Parameters:**

- `in_shardings`: Tree prefix of input positional args, specifies how inputs should be sharded
- `out_shardings`: Tree prefix of outputs, specifies desired output sharding
- If mesh is not provided, uses `mesh_lib.thread_resources.env.physical_mesh` from context
- Sharding specs can be `PartitionSpec`, `NamedSharding`, or `UNSPECIFIED`

**Sharding Propagation:**

When shardings are not fully specified, JAX automatically propagates them:
- If `in_shardings=UNSPECIFIED`: Infer from actual input array shardings
- If `out_shardings=UNSPECIFIED`: Infer from computation
- `with_sharding_constraint` can guide intermediate shardings

Sources: [jax/_src/pjit.py:341-449](), [jax/_src/api.py:194-354](), [tests/pjit_test.py:103-152]()

### Sharding Constraints

```mermaid
graph TB
    subgraph "with_sharding_constraint"
        Input["x: Array<br/>Current sharding"]
        Constraint["with_sharding_constraint(x, P('x'))"]
        Output["x: Array<br/>Resharded to P('x')"]
    end
    
    subgraph "Compilation Behavior"
        CompileTime["At compile time:<br/>Insert resharding ops"]
        RuntimeReshard["At runtime:<br/>Collective communication"]
    end
    
    subgraph "Use Cases"
        GuideCompiler["Guide compiler<br/>sharding decisions"]
        ManualReshard["Explicit reshard<br/>for performance"]
        Intermediate["Control intermediate<br/>array sharding"]
    end
    
    Input --> Constraint
    Constraint --> Output
    Constraint --> CompileTime
    CompileTime --> RuntimeReshard
    Output --> GuideCompiler
    Output --> ManualReshard
    Output --> Intermediate
```

**with_sharding_constraint**

`jax.lax.with_sharding_constraint` allows specifying sharding for intermediate values:

```python
def f(x):
    # x might be sharded as P('x', None)
    y = x @ x.T
    # Force y to be sharded as P('x', 'y')
    y = with_sharding_constraint(y, P('x', 'y'))
    return y.sum()
```

This inserts a resharding operation if the current sharding doesn't match the constraint. The operation compiles to collective communication at runtime.

Sources: [jax/_src/lax/lax.py:8000-8100](), [tests/pjit_test.py:473-554]()

---

## Collective Operations

**Collective Communication Primitives**

```mermaid
graph TB
    subgraph "Primitive Definitions"
        psum_p["psum_p: Primitive<br/>All-reduce sum"]
        pmean_p["pmean_p: Primitive<br/>All-reduce mean"]
        pmax_p["pmax_p: Primitive<br/>All-reduce max"]
        all_gather_p["all_gather_p: Primitive<br/>Concatenate from all"]
        all_to_all_p["all_to_all_p: Primitive<br/>Scatter-gather exchange"]
        ppermute_p["ppermute_p: Primitive<br/>Permuted send-recv"]
        axis_index_p["axis_index_p: Primitive<br/>Device position query"]
    end
    
    subgraph "User API Functions"
        psum_fn["psum(x, axis_name, axis_index_groups)"]
        pmean_fn["pmean(x, axis_name)"]
        all_gather_fn["all_gather(x, axis_name, axis, tiled)"]
        ppermute_fn["ppermute(x, axis_name, perm)"]
        axis_index_fn["axis_index(axis_name)"]
    end
    
    subgraph "Lowering to HLO"
        mlir_lowering["MLIR lowering rules"]
        hlo_all_reduce["HLO AllReduce op"]
        hlo_all_gather["HLO AllGather op"]
        hlo_collective_permute["HLO CollectivePermute op"]
        replica_groups["Replica groups from<br/>axis_index_groups"]
    end
    
    psum_p --> psum_fn
    all_gather_p --> all_gather_fn
    ppermute_p --> ppermute_fn
    axis_index_p --> axis_index_fn
    
    psum_fn --> mlir_lowering
    all_gather_fn --> mlir_lowering
    mlir_lowering --> hlo_all_reduce
    mlir_lowering --> hlo_all_gather
    mlir_lowering --> hlo_collective_permute
    mlir_lowering --> replica_groups
```

JAX provides collective operations ([jax/_src/lax/parallel.py:59-500]()) for inter-device communication:

**All-Reduce Operations:**

| Function | Primitive | Operation | Parameters |
|----------|-----------|-----------|------------|
| `psum(x, axis_name)` | `psum_p` | Sum across devices | `axis_index_groups` for subgroups |
| `pmean(x, axis_name)` | Derived | Mean (sum / axis_size) | Same as psum |
| `pmax(x, axis_name)` | `pmax_p` | Maximum across devices | `axis_index_groups` |
| `pmin(x, axis_name)` | `pmin_p` | Minimum across devices | `axis_index_groups` |

**Gathering Operations:**

- `all_gather(x, axis_name, axis=0, tiled=True)` ([jax/_src/lax/parallel.py:350-400]())
  - `tiled=True`: Concatenates along `axis`
  - `tiled=False`: Adds new leading dimension
  - Primitive: `all_gather_p`

- `all_to_all(x, axis_name, split_axis, concat_axis)` ([jax/_src/lax/parallel.py:450-500]())
  - Scatter-gather pattern for resharding
  - Primitive: `all_to_all_p`

**Other Operations:**

- `ppermute(x, axis_name, perm)`: Permuted point-to-point communication
- `axis_index(axis_name)`: Returns integer device position on axis

**Usage Contexts:**

Collectives require an axis name from the enclosing scope:
- `pmap(fn, axis_name='i')`: Uses axis name 'i'
- `shard_map(fn, mesh=mesh)`: Uses mesh axis names
- `vmap(fn, spmd_axis_name='i')`: Creates SPMD axis

**Example in shard_map:**

```python
@shard_map(mesh, in_specs=P('x'), out_specs=P())
def distributed_sum(x_shard):
    return psum(x_shard, 'x')  # Sum across 'x' axis
```

Sources: [jax/_src/lax/parallel.py:59-500](), [jax/_src/lax/parallel.py:141-160](), [tests/shard_map_test.py:94-127](), [tests/pjit_test.py:1-100]()

### Collective Communication Patterns

```mermaid
graph TB
    subgraph "psum Pattern"
        psum_in["Each device: local value"]
        psum_compute["All-reduce sum"]
        psum_out["Each device: global sum"]
        psum_in --> psum_compute --> psum_out
    end
    
    subgraph "all_gather Pattern"
        ag_in["Each device: shard_i"]
        ag_compute["Gather and concatenate"]
        ag_out["Each device: full array"]
        ag_in --> ag_compute --> ag_out
    end
    
    subgraph "all_to_all Pattern"
        a2a_in["Each device: full array"]
        a2a_compute["Reshape and exchange"]
        a2a_out["Each device: different shard"]
        a2a_in --> a2a_compute --> a2a_out
    end
    
    subgraph "ppermute Pattern"
        pp_in["Each device: value"]
        pp_compute["Permuted send/recv"]
        pp_out["Each device: permuted value"]
        pp_in --> pp_compute --> pp_out
    end
```

**Communication Patterns Explained:**

1. **psum**: Each device contributes a local value, all devices receive the global sum
2. **all_gather**: Each device has a shard, all devices receive the full concatenated array
3. **all_to_all**: Redistributes data by splitting along one axis and concatenating along another
4. **ppermute**: Each device sends its value to a specific target device according to a permutation

Sources: [jax/_src/lax/parallel.py:59-500](), [tests/shard_map_test.py:94-200]()

---

## Implementation Architecture

**Code Path from User API to Execution**

```mermaid
graph TB
    subgraph "User API - jax/_src/api.py"
        jit_decorator["jit() decorator"]
        make_jit["make_jit()"]
        cpp_pjit["_cpp_pjit()"]
    end
    
    subgraph "Sharding Definitions - jax/_src/"
        Mesh_class["mesh.Mesh class"]
        PartitionSpec_class["partition_spec.PartitionSpec"]
        NamedSharding_class["named_sharding.NamedSharding"]
        GSPMDSharding_class["sharding_impls.GSPMDSharding"]
    end
    
    subgraph "Compilation - jax/_src/pjit.py"
        parse_jit_arguments["_parse_jit_arguments()"]
        PjitInfo["PjitInfo dataclass"]
        infer_params["_infer_params()"]
        trace_for_jit["_trace_for_jit()"]
        pjit_call_impl["_pjit_call_impl_python()"]
    end
    
    subgraph "Lowering - jax/_src/interpreters/"
        trace_to_jaxpr["pe.trace_to_jaxpr()"]
        ClosedJaxpr["ClosedJaxpr with shardings"]
        lower_jaxpr_to_module["mlir.lower_jaxpr_to_module()"]
        MLIRModule["MLIR Module with mhlo.sharding"]
    end
    
    subgraph "XLA Compilation"
        xla_computation["XLA HloModuleProto"]
        spmd_partitioner["XLA SPMDPartitioner"]
        hlo_module["Partitioned HLO Module"]
        pjrt_executable["PJRT LoadedExecutable"]
    end
    
    subgraph "Execution - jax/_src/interpreters/pxla.py"
        shard_args_fn["shard_args()"]
        MeshExecutable["MeshExecutable"]
        ExecuteReplicated["ExecuteReplicated.__call__()"]
        result_handlers["global_aval_to_result_handler()"]
        ArrayImpl_result["ArrayImpl with sharding"]
    end
    
    jit_decorator --> make_jit
    make_jit --> cpp_pjit
    cpp_pjit --> parse_jit_arguments
    parse_jit_arguments --> PjitInfo
    
    NamedSharding_class --> PjitInfo
    Mesh_class --> NamedSharding_class
    PartitionSpec_class --> NamedSharding_class
    
    PjitInfo --> infer_params
    infer_params --> trace_for_jit
    trace_for_jit --> trace_to_jaxpr
    trace_to_jaxpr --> ClosedJaxpr
    
    ClosedJaxpr --> pjit_call_impl
    pjit_call_impl --> lower_jaxpr_to_module
    lower_jaxpr_to_module --> MLIRModule
    
    NamedSharding_class --> GSPMDSharding_class
    GSPMDSharding_class --> MLIRModule
    
    MLIRModule --> xla_computation
    xla_computation --> spmd_partitioner
    spmd_partitioner --> hlo_module
    hlo_module --> pjrt_executable
    
    pjrt_executable --> MeshExecutable
    MeshExecutable --> shard_args_fn
    shard_args_fn --> ExecuteReplicated
    ExecuteReplicated --> result_handlers
    result_handlers --> ArrayImpl_result
```

**Key Implementation Modules:**

| Module | Key Components | Purpose |
|--------|---------------|---------|
| [jax/_src/api.py:194-354]() | `jit()`, `make_jit()` | User-facing JIT API |
| [jax/_src/pjit.py:337-449]() | `_parse_jit_arguments()`, `PjitInfo` | Parse and validate sharding specs |
| [jax/_src/pjit.py:460-578]() | `_trace_for_jit()`, `_infer_params()` | Trace function with sharding |
| [jax/_src/interpreters/partial_eval.py:1660-1750]() | `trace_to_jaxpr()` | Build Jaxpr IR |
| [jax/_src/interpreters/mlir.py:500-800]() | `lower_jaxpr_to_module()` | Convert Jaxpr to MLIR |
| [jax/_src/sharding_impls.py:1-200]() | `NamedSharding`, `GSPMDSharding` | Sharding representation |
| [jax/_src/named_sharding.py:665-750]() | `named_sharding_to_xla_hlo_sharding()` | Convert to XLA OpSharding |
| [jax/_src/interpreters/pxla.py:110-250]() | `shard_args()`, `shard_arg_handlers` | Distribute inputs |
| [jax/_src/interpreters/pxla.py:1500-2000]() | `MeshExecutable`, `ExecuteReplicated` | Execute on devices |
| [jax/_src/interpreters/pxla.py:300-320]() | `global_aval_to_result_handler()` | Assemble outputs |

**Data Flow:**

1. **User code**: `@jax.jit(in_shardings=...)` decorates function
2. **Parse**: `_parse_jit_arguments()` creates `PjitInfo` with shardings
3. **Trace**: `_trace_for_jit()` → `trace_to_jaxpr()` builds `ClosedJaxpr`
4. **Lower**: `lower_jaxpr_to_module()` converts to MLIR with sharding annotations
5. **Compile**: XLA SPMD Partitioner creates per-device computation
6. **Execute**: `shard_args()` distributes inputs, `ExecuteReplicated` runs, result handlers assemble outputs

Sources: [jax/_src/pjit.py:337-578](), [jax/_src/api.py:194-354](), [jax/_src/interpreters/pxla.py:110-320](), [jax/_src/interpreters/mlir.py:500-800](), [jax/_src/sharding_impls.py:1-200]()

---

## Sharding Inference and Propagation

```mermaid
graph LR
    subgraph "Input Shardings"
        user_in["User-specified<br/>in_shardings"]
        inferred_in["Inferred from<br/>input arrays"]
        default_in["Default:<br/>Replicated"]
    end
    
    subgraph "Propagation"
        forward_prop["Forward propagation<br/>through operations"]
        constraints["with_sharding_constraint<br/>guides propagation"]
        xla_prop["XLA SPMD partitioner<br/>final decisions"]
    end
    
    subgraph "Output Shardings"
        user_out["User-specified<br/>out_shardings"]
        inferred_out["Inferred from<br/>computation"]
        propagated_out["Propagated from<br/>inputs"]
    end
    
    user_in --> forward_prop
    inferred_in --> forward_prop
    default_in --> forward_prop
    forward_prop --> constraints
    constraints --> xla_prop
    xla_prop --> user_out
    xla_prop --> inferred_out
    xla_prop --> propagated_out
```

**Sharding Inference Rules:**

1. **Input Shardings:**
   - If `in_shardings` is specified: Validate inputs match and use specified sharding
   - If `UNSPECIFIED`: Infer from actual input array shardings
   - Default: Replicated across all devices

2. **Operation Sharding:**
   - Elementwise ops: Preserve input sharding
   - Reductions: Remove reduced dimensions from sharding
   - Matrix multiply: Follows sharding rules (e.g., `(i,k) @ (k,j) -> (i,j)`)

3. **Output Shardings:**
   - If `out_shardings` specified: Acts as `with_sharding_constraint` on outputs
   - Otherwise: Determined by operation semantics and input shardings

4. **XLA SPMD Partitioner:**
   - Takes HLO with sharding annotations
   - Propagates shardings through graph
   - Inserts collectives for communication
   - Optimizes communication patterns

Sources: [jax/_src/pjit.py:464-600](), [jax/_src/interpreters/pxla.py:2000-3000]()

---

## Example Usage Patterns

### Basic Distributed Matrix Multiply

```python
# Create mesh of 4 devices in 2x2 grid
devices = np.array(jax.devices()).reshape(2, 2)
mesh = Mesh(devices, ('x', 'y'))

# Shard inputs: A across 'x', B across 'y'
a_sharding = NamedSharding(mesh, P('x', None))
b_sharding = NamedSharding(mesh, P(None, 'y'))

@jax.jit(
    in_shardings=(a_sharding, b_sharding),
    out_shardings=NamedSharding(mesh, P('x', 'y'))
)
def distributed_matmul(a, b):
    return a @ b

# Input shapes: (100, 64) @ (64, 128) = (100, 128)
# Device sharding:
#   A: Each device gets (50, 64)
#   B: Each device gets (64, 64)
#   Output: Each device gets (50, 64)
result = distributed_matmul(a, b)
```

Sources: [tests/pjit_test.py:196-222]()

### Data Parallel Training Step

```python
mesh = Mesh(jax.devices(), 'data')
replicated = NamedSharding(mesh, P())
data_sharded = NamedSharding(mesh, P('data'))

@jax.jit(
    in_shardings=(replicated, data_sharded),  # params, batch
    out_shardings=(replicated, None)           # params, loss
)
def train_step(params, batch):
    def loss_fn(p):
        predictions = model(p, batch)
        return jnp.mean((predictions - batch['labels'])**2)
    
    # Compute gradient (automatically averaged across devices)
    loss, grads = jax.value_and_grad(loss_fn)(params)
    
    # psum is inserted automatically for gradient all-reduce
    new_params = jax.tree.map(
        lambda p, g: p - 0.01 * g, params, grads
    )
    return new_params, loss
```

Sources: [tests/pjit_test.py:669-708]()

### Explicit Collective with shard_map

```python
mesh = Mesh(devices, 'x')

@shard_map(
    mesh=mesh,
    in_specs=P('x'),
    out_specs=P()
)
def custom_all_reduce(x_shard):
    # Each device processes its shard
    local_result = jnp.sum(x_shard)
    
    # Manually sum across all devices
    global_result = psum(local_result, 'x')
    
    return global_result

result = custom_all_reduce(input_array)
```

Sources: [tests/shard_map_test.py:75-93](), [jax/_src/shard_map.py:1-500]()

---

# Page: Sharding System

# Sharding System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/_src/ad_checkpoint.py](jax/_src/ad_checkpoint.py)
- [jax/_src/api.py](jax/_src/api.py)
- [jax/_src/array.py](jax/_src/array.py)
- [jax/_src/core.py](jax/_src/core.py)
- [jax/_src/custom_derivatives.py](jax/_src/custom_derivatives.py)
- [jax/_src/dispatch.py](jax/_src/dispatch.py)
- [jax/_src/interpreters/ad.py](jax/_src/interpreters/ad.py)
- [jax/_src/interpreters/mlir.py](jax/_src/interpreters/mlir.py)
- [jax/_src/interpreters/partial_eval.py](jax/_src/interpreters/partial_eval.py)
- [jax/_src/interpreters/pxla.py](jax/_src/interpreters/pxla.py)
- [jax/_src/mesh.py](jax/_src/mesh.py)
- [jax/_src/pjit.py](jax/_src/pjit.py)
- [jax/_src/sharding.py](jax/_src/sharding.py)
- [jax/_src/sharding_impls.py](jax/_src/sharding_impls.py)
- [jax/_src/test_util.py](jax/_src/test_util.py)
- [jax/interpreters/mlir.py](jax/interpreters/mlir.py)
- [tests/array_test.py](tests/array_test.py)
- [tests/pickle_test.py](tests/pickle_test.py)
- [tests/pjit_test.py](tests/pjit_test.py)

</details>



## Purpose and Scope

The sharding system defines how JAX arrays and computations are distributed across multiple devices in multi-device and multi-host environments. It provides abstractions for describing device topology (`Mesh`), data layout across devices (`PartitionSpec`), and the execution strategy (`Sharding` types). The sharding system is used primarily with `jax.jit` (via `pjit`) to enable SPMD (Single Program Multiple Data) parallelization.

For information about manual per-device control beyond automatic SPMD partitioning, see [Shard Map](#5.2). For information about the legacy `pmap` API, see [Parallelization (pmap)](#4.4).

---

## Core Abstractions

### Mesh: Device Topology

The `Mesh` class represents a logical multidimensional grid of devices with named axes. It defines how physical devices are organized for distributed computation.

```mermaid
graph TB
    Mesh["Mesh(devices, axis_names)"]
    Mesh --> devices["devices: ndarray[Device]"]
    Mesh --> axis_names["axis_names: tuple[str, ...]"]
    Mesh --> shape["shape: tuple[int, ...]"]
    
    devices --> d1["Device array arranged<br/>in mesh topology"]
    axis_names --> a1["Named axes like<br/>('x', 'y', 'z')"]
    
    Mesh --> AbstractMesh["AbstractMesh<br/>(for abstract tracing)"]
    
    Example["Example: Mesh(devices, ('x', 'y'))"]
    Example --> E1["4x2 device grid with<br/>axes 'x' (size 4) and 'y' (size 2)"]
```

**Key Components:**

| Component | Type | Description |
|-----------|------|-------------|
| `devices` | `np.ndarray` | Physical device array arranged in mesh topology |
| `axis_names` | `tuple[str, ...]` | Named axes for the mesh dimensions |
| `shape` | `tuple[int, ...]` | Shape of the device mesh |
| `size` | `int` | Total number of devices in the mesh |

**Sources:** [jax/_src/mesh.py:67-285]()

The `Mesh` class is created by users and accessed via context managers or passed to sharding specifications:

```python
# Example usage pattern (not from files):
# mesh = Mesh(devices, ('x', 'y'))
# with mesh:
#     result = f(array)
```

The mesh is accessed through a thread-local resource environment managed by `thread_resources` in [jax/_src/mesh.py:339-368]().

### PartitionSpec: Array Sharding Specification

`PartitionSpec` (aliased as `P`) describes how array dimensions map to mesh axes. It specifies which mesh axes shard which array dimensions.

```mermaid
graph LR
    PS["PartitionSpec / P"]
    
    PS --> None1["P('x'): First dim sharded<br/>across 'x' axis"]
    PS --> None2["P('x', 'y'): Dims sharded<br/>across 'x' and 'y'"]
    PS --> None3["P(None, 'x'): First dim replicated,<br/>second sharded across 'x'"]
    PS --> None4["P(('x', 'y')): First dim sharded<br/>across both 'x' and 'y'"]
    PS --> None5["P(): Fully replicated"]
```

**Special Values:**

| Value | Meaning |
|-------|---------|
| `None` | Dimension is replicated across all devices |
| `'axis_name'` | Dimension is sharded across named mesh axis |
| `('axis1', 'axis2')` | Dimension is sharded across multiple mesh axes (flattened) |
| `P()` | Entire array is fully replicated |
| `P.UNCONSTRAINED` | Dimension sharding is unconstrained (compiler may choose) |

**Sources:** [jax/_src/partition_spec.py:1-150](), [tests/pjit_test.py:44]()

### Sharding Base Class and Hierarchy

The `Sharding` base class defines the interface for all sharding implementations. Different concrete sharding types describe various distribution strategies.

```mermaid
graph TB
    Sharding["Sharding (base class)"]
    
    Sharding --> NamedSharding["NamedSharding<br/>(Mesh + PartitionSpec)"]
    Sharding --> GSPMDSharding["GSPMDSharding<br/>(XLA HLO sharding)"]
    Sharding --> SingleDeviceSharding["SingleDeviceSharding<br/>(single device)"]
    Sharding --> PmapSharding["PmapSharding<br/>(legacy pmap)"]
    
    NamedSharding --> NS1["User-friendly API"]
    NamedSharding --> NS2["Combines mesh topology<br/>with partition spec"]
    
    GSPMDSharding --> GS1["Low-level XLA sharding"]
    GSPMDSharding --> GS2["Used internally after<br/>lowering to MLIR/HLO"]
    
    SingleDeviceSharding --> SS1["Array on one device"]
    
    PmapSharding --> PS1["Backward compatibility<br/>with pmap"]
```

**Key Methods on Sharding:**

| Method | Purpose |
|--------|---------|
| `devices_indices_map(shape)` | Returns mapping from device to array index slices |
| `shard_shape(shape)` | Returns shape of data on each device |
| `is_fully_replicated` | Whether array is replicated on all devices |
| `_to_xla_hlo_sharding(ndim)` | Converts to XLA's HLO sharding representation |

**Sources:** [jax/_src/sharding.py:1-164](), [jax/_src/sharding_impls.py:1-50]()

### NamedSharding: User-Facing Sharding

`NamedSharding` is the primary user-facing sharding type that combines a `Mesh` and `PartitionSpec` to describe array distribution.

```mermaid
graph TB
    NS["NamedSharding"]
    
    NS --> create["NamedSharding(mesh, spec)"]
    
    create --> mesh["mesh: Mesh<br/>Device topology"]
    create --> spec["spec: PartitionSpec<br/>Dimension mapping"]
    
    NS --> methods["Key Operations"]
    
    methods --> dim["devices_indices_map()<br/>Computes which devices<br/>hold which slices"]
    methods --> shard["shard_shape()<br/>Computes per-device<br/>shard shape"]
    methods --> hlo["_to_xla_hlo_sharding()<br/>Converts to XLA HLO sharding"]
    
    Example["Example:<br/>NamedSharding(mesh, P('x', 'y'))"]
    Example --> E1["Shards (8, 16) array<br/>with 4x2 mesh:<br/>Each device gets (2, 8)"]
```

**NamedSharding Construction and Conversion:**

The system internally converts `PartitionSpec` to `NamedSharding` when a mesh context is available, using functions in [jax/_src/pjit.py:689-703](). The conversion happens in `_create_sharding_for_array` which checks if a mesh is available and creates a `NamedSharding` from the spec.

**Sources:** [jax/_src/named_sharding.py:1-350](), [jax/_src/sharding_impls.py:100-400]()

### Other Sharding Types

#### GSPMDSharding

Wraps XLA's low-level HLO sharding representation (`xla_client.HloSharding`). Used internally after MLIR lowering.

```mermaid
graph LR
    GSPMD["GSPMDSharding"]
    
    GSPMD --> hlo["_hlo_sharding:<br/>xc.HloSharding"]
    GSPMD --> devices["_devices:<br/>tuple[Device, ...]"]
    
    hlo --> tile["Tile assignment<br/>information"]
    hlo --> replica["Replication<br/>information"]
```

**Sources:** [jax/_src/sharding_impls.py:500-750]()

#### SingleDeviceSharding

Places an entire array on a single device. The simplest sharding type.

```mermaid
graph LR
    SDS["SingleDeviceSharding"]
    SDS --> device["_device: Device"]
    SDS --> memory["memory_kind: str | None"]
```

**Sources:** [jax/_src/sharding_impls.py:99-200]()

#### PmapSharding

Legacy sharding type for backward compatibility with `pmap`. Maps devices and sharding specs from pmap-style parallelization.

**Sources:** [jax/_src/sharding_impls.py:820-1050]()

---

## Using Sharding with pjit/jit

The sharding system is integrated with `jax.jit` (which uses `pjit` internally) through `in_shardings` and `out_shardings` arguments. These specify how inputs and outputs should be distributed across devices.

```mermaid
graph TB
    User["User Code"]
    
    User --> jit["@jax.jit(in_shardings=...,<br/>out_shardings=...)"]
    
    jit --> parse["Parse sharding specs<br/>(pjit.py)"]
    
    parse --> input_process["Process input shardings:<br/>PartitionSpec → NamedSharding<br/>if mesh available"]
    parse --> output_process["Process output shardings:<br/>Similar conversion"]
    
    input_process --> trace["Trace function<br/>to Jaxpr"]
    output_process --> trace
    
    trace --> lower["Lower to MLIR"]
    
    lower --> convert["Convert NamedSharding<br/>to GSPMDSharding<br/>(XLA HLO sharding)"]
    
    convert --> spmd["SPMD partitioner<br/>in XLA compiler"]
    
    spmd --> exec["Distributed execution"]
```

**Sharding Processing Flow:**

1. **Parse and Validate** [jax/_src/pjit.py:337-420](): User-provided sharding specs are parsed, validated, and converted to internal representation
2. **Flatten and Tree Match** [jax/_src/pjit.py:719-810](): Shardings are flattened to match the structure of function inputs/outputs
3. **Create NamedSharding** [jax/_src/pjit.py:689-703](): When mesh context exists, `PartitionSpec` is converted to `NamedSharding`
4. **Trace to Jaxpr** [jax/_src/pjit.py:520-578](): Function is traced with sharding information attached to abstract values
5. **Lower to MLIR** [jax/_src/interpreters/mlir.py:1000-1500](): Jaxpr is lowered to MLIR with sharding annotations
6. **Convert to HLO Sharding** [jax/_src/op_shardings.py:1-500](): `NamedSharding` is converted to XLA's HLO sharding representation
7. **SPMD Partitioning** [jax/_src/interpreters/pxla.py:2000-2500](): XLA's SPMD partitioner generates per-device code

**Sources:** [jax/_src/pjit.py:337-810](), [jax/_src/interpreters/pxla.py:1800-2500]()

### Example: Sharding Specification in pjit

```python
# Pattern from tests (not verbatim code):
# mesh = Mesh(devices, ('x', 'y'))
# @partial(pjit, 
#          in_shardings=P('x', 'y'),
#          out_shardings=P('x'))
# def f(x):
#     return x.sum(axis=1)
```

In this example:
- Input is sharded across both 'x' and 'y' mesh axes
- Output is sharded only across 'x' axis (reduced over 'y')
- The compiler inserts appropriate collective operations (like `all_reduce`) as needed

**Sources:** [tests/pjit_test.py:196-223]()

---

## SPMD Partitioning

SPMD (Single Program Multiple Data) partitioning is the core mechanism by which JAX distributes computation across devices. The partitioner analyzes shardings and generates device-specific code.

```mermaid
graph TB
    Input["Input Jaxpr<br/>with sharding annotations"]
    
    Input --> analyze["Analyze shardings<br/>(pxla.py)"]
    
    analyze --> ops["For each operation:"]
    
    ops --> check["Check input/output<br/>shardings compatible"]
    ops --> insert["Insert resharding ops<br/>if needed"]
    ops --> collectives["Insert collective ops<br/>(all_reduce, all_gather, etc.)"]
    
    insert --> mlir["Lower to MLIR/StableHLO<br/>with sharding attrs"]
    collectives --> mlir
    
    mlir --> xla["Pass to XLA SPMD partitioner"]
    
    xla --> perdev["Generate per-device<br/>executable code"]
    
    perdev --> exec["Execute on devices"]
```

**Key Components of SPMD Partitioning:**

### Device Index Mapping

Each sharding provides a mapping from devices to array index slices via `devices_indices_map`. This determines what portion of the global array each device holds.

```mermaid
graph TB
    Mapping["devices_indices_map(global_shape)"]
    
    Mapping --> impl["Implementation varies<br/>by sharding type"]
    
    impl --> named["NamedSharding:<br/>Computed from mesh<br/>and partition spec"]
    impl --> gspmd["GSPMDSharding:<br/>Computed from HLO<br/>sharding tile assignment"]
    
    named --> result["Dict[Device, Index]"]
    gspmd --> result
    
    result --> example["Example:<br/>Device 0 → (slice(0,4), slice(0,8))<br/>Device 1 → (slice(4,8), slice(0,8))"]
```

**Index Calculation:**

For `NamedSharding`, indices are computed by:
1. Determining how each array dimension is sharded by mesh axes
2. Computing the tile assignment (which device gets which chunk)
3. Generating slice objects for each device's portion

**Sources:** [jax/_src/sharding.py:35-90](), [jax/_src/sharding_impls.py:200-350]()

### Sharding Constraints

The `with_sharding_constraint` primitive allows users to explicitly specify intermediate shardings within a computation, guiding the SPMD partitioner.

```mermaid
graph LR
    WSC["with_sharding_constraint(x, sharding)"]
    
    WSC --> identity["Identity operation<br/>in forward pass"]
    WSC --> annotation["Adds sharding annotation<br/>in Jaxpr"]
    
    annotation --> compiler["XLA compiler uses<br/>annotation to guide<br/>SPMD partitioning"]
    
    compiler --> reshard["May insert resharding<br/>if current sharding differs"]
```

**Sources:** [tests/pjit_test.py:475-503](), [jax/_src/lax/parallel.py:1-200]()

### Resharding Operations

When shardings don't match between operations, the compiler automatically inserts resharding operations that redistribute data across devices using collective communication.

**Common Resharding Patterns:**

| Source Sharding | Target Sharding | Communication Required |
|-----------------|-----------------|------------------------|
| `P('x')` | `P('y')` | All-to-all across devices |
| `P('x')` | `P()` | All-gather from sharded to replicated |
| `P()` | `P('x')` | Slice from replicated to sharded (local) |
| `P('x', 'y')` | `P('x')` | All-gather along y, reduce along x |

**Sources:** [jax/_src/interpreters/pxla.py:1200-1800]()

---

## jax.Array with Sharding

`jax.Array` (implemented as `ArrayImpl`) is JAX's core array type that carries sharding information. Each array knows how it's distributed across devices.

```mermaid
graph TB
    Array["jax.Array (ArrayImpl)"]
    
    Array --> aval["aval: ShapedArray<br/>(shape, dtype)"]
    Array --> sharding["_sharding: Sharding<br/>(distribution strategy)"]
    Array --> arrays["_arrays: list[ArrayImpl]<br/>(per-device buffers)"]
    Array --> committed["_committed: bool<br/>(device placement fixed?)"]
    
    sharding --> access["Provides device mapping<br/>and index information"]
    
    arrays --> shard["Each buffer is a shard<br/>on one device"]
    
    Array --> methods["Key Methods"]
    methods --> addressable["addressable_shards:<br/>List of Shard objects"]
    methods --> devices_method["devices():<br/>Set of devices"]
    methods --> shard_shape["Per-shard shape"]
```

**Shard Object:**

Each `Shard` represents one piece of the distributed array:

| Attribute | Description |
|-----------|-------------|
| `device` | The device this shard resides on |
| `index` | The slice into the global array (e.g., `(slice(0,4), slice(0,8))`) |
| `replica_id` | Replica ID (0 for non-replicated data) |
| `data` | The actual array data on this device |

**Sources:** [jax/_src/array.py:70-119](), [jax/_src/array.py:178-300]()

### Creating Arrays with Sharding

Arrays can be created with explicit sharding using `jax.device_put` or `jax.make_array_from_callback`:

```python
# Pattern from tests (not verbatim):
# array = jax.device_put(data, NamedSharding(mesh, P('x', 'y')))
# 
# Or via callback for large arrays:
# def callback(index):
#     return global_data[index]
# array = jax.make_array_from_callback(shape, sharding, callback)
```

**Sources:** [tests/array_test.py:50-56](), [jax/_src/array.py:700-900]()

---

## Sharding Implementation Details

### Internal Sharding Utilities

The sharding system uses several utility functions for common operations:

**Hashed Index for Replica Detection** [jax/_src/sharding_impls.py:60-64]():
```python
# Used to determine if two devices hold the same data (replicas)
def hashed_index(x) -> int:
    # Creates hash from index tuple for replica detection
```

**Device Replica ID Mapping** [jax/_src/sharding_impls.py:68-84]():
```python
# Computes replica IDs for each device
# Devices with same index hash share a replica ID
def device_replica_id_map(sharding, global_shape) -> Mapping[Device, int]
```

**Cached Index Calculations** [jax/_src/array.py:130-140]():

The system caches device-to-index mappings extensively to avoid recomputation:
- `_cached_index_calc` caches unique indices per sharding
- `_addressable_devices_indices_map` caches addressable device mappings

**Sources:** [jax/_src/sharding_impls.py:60-84](), [jax/_src/array.py:130-154]()

### NamedSharding to XLA HLO Sharding Conversion

The conversion from user-facing `NamedSharding` to XLA's internal `HloSharding` happens in multiple steps:

```mermaid
graph TD
    NS["NamedSharding(mesh, spec)"]
    
    NS --> flatten["Flatten PartitionSpec"]
    
    flatten --> resolve["Resolve mesh axis mapping<br/>to device IDs"]
    
    resolve --> tile["Compute tile assignment<br/>Device array layout"]
    
    tile --> proto["Create OpSharding proto<br/>(XLA format)"]
    
    proto --> hlo["Create HloSharding object"]
    
    hlo --> gspmd["GSPMDSharding wrapper"]
```

**Key Conversion Function:** `named_sharding_to_xla_hlo_sharding` in [jax/_src/named_sharding.py:200-350]()

This function:
1. Analyzes the PartitionSpec to determine sharding per dimension
2. Computes device assignment based on mesh topology
3. Creates XLA's `OpSharding` protobuf representation
4. Wraps in `GSPMDSharding` for use in compilation

**Sources:** [jax/_src/named_sharding.py:200-350](), [jax/_src/op_shardings.py:1-300]()

---

## Summary

The JAX sharding system provides a flexible, composable framework for distributed computing:

| Component | Purpose | Key Types |
|-----------|---------|-----------|
| **Mesh** | Device topology | `Mesh`, `AbstractMesh` |
| **PartitionSpec** | Dimension-to-axis mapping | `PartitionSpec` (aliased as `P`) |
| **Sharding** | Distribution strategy | `NamedSharding`, `GSPMDSharding`, `SingleDeviceSharding` |
| **SPMD Partitioning** | Compilation strategy | XLA SPMD partitioner with collective ops |
| **jax.Array** | Distributed array | `ArrayImpl` with `_sharding` attribute |

The system enables automatic parallelization through `jax.jit` with sharding specifications, allowing JAX to scale computations across multiple devices and hosts with minimal user intervention beyond specifying the desired data layout.

**Sources:** [jax/_src/pjit.py:1-2000](), [jax/_src/sharding_impls.py:1-1200](), [jax/_src/array.py:1-1000](), [jax/_src/mesh.py:1-400]()

---

# Page: Shard Map

# Shard Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/_src/BUILD](jax/_src/BUILD)
- [jax/_src/deprecations.py](jax/_src/deprecations.py)
- [jax/_src/hijax.py](jax/_src/hijax.py)
- [jax/_src/lax/parallel.py](jax/_src/lax/parallel.py)
- [jax/_src/shard_map.py](jax/_src/shard_map.py)
- [jax/experimental/shard_map.py](jax/experimental/shard_map.py)
- [tests/custom_api_test.py](tests/custom_api_test.py)
- [tests/hijax_test.py](tests/hijax_test.py)
- [tests/shard_map_test.py](tests/shard_map_test.py)

</details>



`jax.shard_map` provides explicit control over per-device computation in SPMD programs. The function enables users to write code that executes on individual shards (per-device data), with direct access to collective communication primitives for inter-device coordination.

**Key Distinction from Automatic Sharding**: While the Sharding System (page 5.1) uses compiler analysis to partition arrays and computation, `shard_map` requires users to explicitly specify how inputs are sharded, write per-device code, and control output assembly. The mapped function `f` receives local shard data and can call collective operations (`lax.all_gather`, `lax.psum`, `lax.psum_scatter`, etc.) that reference mesh axis names.

**API Location**: The primary API is `jax.shard_map` (defined in [jax/_src/shard_map.py:86-137]()). A deprecated alias exists at `jax.experimental.shard_map` [jax/experimental/shard_map.py:18-23]() that redirects to the main implementation.

Sources: [jax/_src/shard_map.py:86-137](), [jax/experimental/shard_map.py:1-42](), [tests/shard_map_test.py:73-92]()

## API and Function Signature

The `shard_map` function wraps computation in a primitive that executes per-device code. The public API is:

```python
def shard_map(f=None, /, *, out_specs: Specs,
              in_specs: Specs | None | InferFromArgs = Infer,
              mesh: Mesh | AbstractMesh | None = None,
              axis_names: Set[AxisName] = frozenset(),
              check_vma: bool = True)
```

Defined in [jax/_src/shard_map.py:86-137](). The implementation delegates to `_shard_map` [jax/_src/shard_map.py:147-284]() which performs validation and binds to `shard_map_p` primitive.

**Parameter Details**

| Parameter | Type | Description |
|-----------|------|-------------|
| `f` | Callable | Function receiving per-device shard data. May call collective ops that reference mesh axis names. |
| `mesh` | `Mesh` or `AbstractMesh` or None | Device mesh topology. If None, inferred from context set via `jax.set_mesh`. Mesh axis names used in collective operations. |
| `in_specs` | PyTree of `PartitionSpec` or `Infer` | Input sharding specification. Each `PartitionSpec` maps array dimensions to mesh axes. If `Infer` (default), all mesh axes must be `Explicit` type and specs are inferred from argument shardings. |
| `out_specs` | PyTree of `PartitionSpec` | Output assembly specification. Dimensions mentioning mesh axes are concatenated; unmentioned axes must be replicated (all devices produce identical values). |
| `check_vma` | bool | Enable Varying Mesh Axis validation. Checks that unsharded output dimensions are correctly replicated across devices. |
| `axis_names` | set of `AxisName` | Mesh axes over which `f` is manual (default: empty set means all axes). Used for nested `shard_map` contexts. |

Sources: [jax/_src/shard_map.py:86-137](), [jax/_src/shard_map.py:147-284]()

**Execution Flow: shard_map Processing**

```mermaid
graph TB
    Input["Input Array (8,8)\nNamedSharding(mesh, P('x','y'))"]
    Mesh["Mesh: 2x2 devices\ndevices.reshape(2,2)\naxis_names=('x','y')"]
    
    ValidateIn["_check_specs(in_specs, mesh)\nValidate specs against mesh"]
    ProcessIn["_process_in_specs(in_specs, args)\nBroadcast specs to arg tree"]
    
    Shard0["Device[0,0]: shard (4,4)\naxis_index('x')=0, axis_index('y')=0"]
    Shard1["Device[0,1]: shard (4,4)\naxis_index('x')=0, axis_index('y')=1"]
    Shard2["Device[1,0]: shard (4,4)\naxis_index('x')=1, axis_index('y')=0"]
    Shard3["Device[1,1]: shard (4,4)\naxis_index('x')=1, axis_index('y')=1"]
    
    FuncBody["f(local_shard)\nPer-device execution"]
    
    Collective["lax.psum(x, 'x')\nCommunicate across 'x' axis"]
    
    Out0["Device[0,0]: result"]
    Out1["Device[0,1]: result"]
    Out2["Device[1,0]: result"]
    Out3["Device[1,1]: result"]
    
    AssembleOut["_xla_unshard() or\nsdy.ManualComputationOp\nAssemble via out_specs=P('x','y')"]
    
    Output["Output Array\nNamedSharding(mesh, out_specs)"]
    
    Input --> Mesh
    Mesh --> ValidateIn
    ValidateIn --> ProcessIn
    
    ProcessIn --> Shard0
    ProcessIn --> Shard1
    ProcessIn --> Shard2
    ProcessIn --> Shard3
    
    Shard0 --> FuncBody
    Shard1 --> FuncBody
    Shard2 --> FuncBody
    Shard3 --> FuncBody
    
    FuncBody --> Collective
    
    Collective --> Out0
    Collective --> Out1
    Collective --> Out2
    Collective --> Out3
    
    Out0 --> AssembleOut
    Out1 --> AssembleOut
    Out2 --> AssembleOut
    Out3 --> AssembleOut
    
    AssembleOut --> Output
```

The `_shard_map` implementation [jax/_src/shard_map.py:147-284]() performs:

1. **Spec Validation**: `_check_specs(in_specs, mesh)` [jax/_src/shard_map.py:404-443]() validates that PartitionSpec axis names exist in mesh
2. **Spec Broadcasting**: `_process_in_specs(in_specs, args)` [jax/_src/shard_map.py:286-330]() broadcasts specs to match argument pytree structure
3. **Arg-Spec Checking**: `_check_specs_vs_args(flat_specs, flat_avals)` [jax/_src/shard_map.py:451-469]() verifies shape compatibility
4. **Primitive Binding**: Binds to `shard_map_p` primitive [jax/_src/shard_map.py:261-280]() with validated parameters

Sources: [jax/_src/shard_map.py:147-284](), [jax/_src/shard_map.py:286-330](), [jax/_src/shard_map.py:404-443](), [jax/_src/shard_map.py:451-469](), [tests/shard_map_test.py:75-92]()

## Sharding Specifications with PartitionSpec

`shard_map` uses `PartitionSpec` (aliased as `P` from `jax.sharding`) to map array dimensions to mesh axes. Each entry in a `PartitionSpec` specifies which mesh axis (or axes) shard that array dimension.

**PartitionSpec Syntax**

```python
from jax.sharding import Mesh, PartitionSpec as P

mesh = Mesh(devices.reshape(2, 2, 2), ('x', 'y', 'z'))

# Single axis per dimension
P('x', 'y')         # dim0→'x', dim1→'y'
P('x', None)        # dim0→'x', dim1 replicated
P(None, 'z')        # dim0 replicated, dim1→'z'

# Multiple axes per dimension (flattened)
P(('x', 'y'), 'z')  # dim0→'x'×'y' flattened, dim1→'z'
                    # For mesh shape {x:2, y:2, z:2} and array shape (8,4):
                    # dim0 divided by 2×2=4, dim1 divided by 2
                    # Local shard shape: (2, 2)
```

**Input Sharding: in_specs**

The `in_specs` parameter determines how global inputs are partitioned to local shards. Processing occurs in `_shard_shaped_array` [jax/_src/shard_map.py:741-760]():

1. Extract axis names via `_spec_to_names(spec)` [jax/_src/shard_map.py:733-735]() which returns `{dim_idx: frozenset(axis_names)}`
2. For each dimension, compute local size = global_size / product(mesh_axis_sizes)
3. Apply `shard_aval(aval, axis_env, axis_names)` from [jax/_src/core.py]() to create local abstract value

**Example**:
```python
# Global array shape: (8, 16)
# in_specs=P('x', ('y', 'z'))
# mesh shape: {'x': 2, 'y': 2, 'z': 2}

# _spec_to_names returns: {0: {'x'}, 1: {'y', 'z'}}
# Dimension 0: 8 / 2 = 4 (sharded on 'x')
# Dimension 1: 16 / (2*2) = 4 (sharded on 'y' and 'z')
# Local shard shape: (4, 4)
```

**Output Assembly: out_specs**

The `out_specs` parameter specifies how local outputs are assembled into global arrays. Processing in `_unshard_shaped_array` [jax/_src/shard_map.py:763-804]() reverses the sharding:

1. Extract axis names from spec
2. For each dimension mentioned in spec: global_size = local_size × product(mesh_axis_sizes)
3. Apply `unshard_aval(aval, axis_env, axis_names)` from [jax/_src/core.py]()

**Replication and VMA Checking**: Mesh axes *not* mentioned in `out_specs` imply replication—the function must produce identical values along those axes. When `check_vma=True`, `_check_vmas` [jax/_src/shard_map.py:1158-1162]() validates this by tracking "Varying Mesh Axes" through the function and ensuring output VMA sets match the `out_specs`.

**Spec Processing Pipeline**

```mermaid
graph TB
    UserSpecs["User provides:\nin_specs, out_specs"]
    
    CheckSpecs["_check_specs(specs, mesh)\nValidate axis names exist"]
    
    ProcessIn["_process_in_specs(in_specs, args)\nBroadcast to arg tree structure"]
    
    FlattenSpecs["Flatten specs and args\nvia tree_flatten"]
    
    SpecToNames["_spec_to_names(spec)\nExtract {dim: frozenset(axes)}"]
    
    ShardAval["shard_aval(aval, axis_env, axes)\nCompute local shard abstract value\nfrom jax._src.core"]
    
    FunctionTrace["Trace function body\nwith shard abstract values"]
    
    UnshardAval["unshard_aval(aval, axis_env, axes)\nCompute global output abstract value\nfrom jax._src.core"]
    
    ValidateOut["Validate out_specs\nagainst traced output avals"]
    
    UserSpecs --> CheckSpecs
    CheckSpecs --> ProcessIn
    ProcessIn --> FlattenSpecs
    FlattenSpecs --> SpecToNames
    SpecToNames --> ShardAval
    ShardAval --> FunctionTrace
    FunctionTrace --> UnshardAval
    UnshardAval --> ValidateOut
```

Sources: [jax/_src/shard_map.py:404-443](), [jax/_src/shard_map.py:286-330](), [jax/_src/shard_map.py:733-735](), [jax/_src/shard_map.py:741-760](), [jax/_src/shard_map.py:763-804](), [jax/_src/core.py]() (for `shard_aval` and `unshard_aval`)

## Collective Operations

Inside a `shard_map` function, collective operations from `jax.lax` enable communication between devices. These operations reference mesh axis names from the enclosing `shard_map` call.

**Available Collective Operations**

| Operation | Function Signature | Semantics | Implementation |
|-----------|-------------------|-----------|----------------|
| All-gather | `lax.all_gather(x, axis_name, axis=0, tiled=True)` | Gather local shards from all devices along `axis_name`, concatenate on `axis`. `tiled=True` means concatenation, `False` means stacking. | `all_gather_p` in [jax/_src/lax/parallel.py:548-630]() |
| All-reduce sum | `lax.psum(x, axis_name)` | Sum local values across devices along `axis_name`. | `psum_p` in [jax/_src/lax/parallel.py:59-176]() |
| All-reduce max | `lax.pmax(x, axis_name)` | Maximum local values across devices. | `pmax_p` in [jax/_src/lax/parallel.py:211-239]() |
| All-reduce min | `lax.pmin(x, axis_name)` | Minimum local values across devices. | `pmin_p` in [jax/_src/lax/parallel.py:242-270]() |
| Reduce-scatter | `lax.psum_scatter(x, axis_name, scatter_dimension, tiled=True)` | Sum across `axis_name`, then scatter result along `scatter_dimension`. | `psum_scatter_p` in [jax/_src/lax/parallel.py:714-752]() |
| All-to-all | `lax.all_to_all(x, axis_name, split_axis, concat_axis, tiled=True)` | Split local array on `split_axis`, distribute to devices, concatenate on `concat_axis`. | `all_to_all_p` in [jax/_src/lax/parallel.py:491-563]() |
| Permute | `lax.ppermute(x, axis_name, perm)` | Permute data between devices according to `perm=[(src, dst), ...]` pairs. | `ppermute_p` in [jax/_src/lax/parallel.py:334-365]() |
| Broadcast | `lax.pbroadcast(x, axis_name, source)` | Replicate value from `source` device to all devices along `axis_name`. | `pbroadcast_p` in [jax/_src/lax/parallel.py:305-332]() |
| Send | `lax.psend(x, axis_name, perm)` | Send local data to devices specified by `perm` (async, returns token). | `psend_p` in [jax/_src/lax/parallel.py:367-400]() |
| Receive | `lax.precv(token, out_shape, axis_name, perm)` | Receive data from devices (async, consumes token). | `precv_p` in [jax/_src/lax/parallel.py:402-438]() |
| Axis index | `lax.axis_index(axis_name)` | Return device's index along `axis_name` (0 to axis_size-1). | `axis_index_p` in [jax/_src/lax/parallel.py:821-844]() |
| Axis size | `lax.axis_size(axis_name)` | Return number of devices along `axis_name`. | Direct computation from mesh |

**Collective Operation Examples**

```python
# Setup: 2x2 mesh with 8x8 array sharded as P('x', 'y')
# Each device has (4, 4) local shard
mesh = Mesh(devices.reshape(2, 2), ('x', 'y'))
arr = jnp.arange(64).reshape(8, 8)

@jax.jit
@shard_map(mesh=mesh, in_specs=P('x', 'y'), out_specs=P('x', None))
def all_gather_example(x):
    # x.shape = (4, 4) on each device
    gathered = lax.all_gather(x, 'x', axis=0, tiled=True)
    # gathered.shape = (8, 4) - concatenated all 'x' axis shards
    return gathered

@jax.jit  
@shard_map(mesh=mesh, in_specs=P('x', 'y'), out_specs=P('x', 'y'))
def reduce_scatter_example(x):
    # Compute per-device sum, then scatter result
    reduced = x.sum()  # scalar per device
    expanded = jnp.broadcast_to(reduced, (4, 4))
    return lax.psum_scatter(expanded, 'y', scatter_dimension=1, tiled=True)
    # Output shape: (4, 2) per device
```

**Collective Primitive Context**

Within `shard_map`, collective operations access the mesh context established by `_extend_axis_env` [jax/_src/shard_map.py:692-694]():

```python
def _extend_axis_env(axis_env, mesh, axis_names):
    # Adds mesh axis name→size mapping to core.AxisEnv
    # Enables collectives to query axis size via core.axis_frame(name)
```

When tracing the function body in `_shard_map_staging` [jax/_src/shard_map.py:696-729](), the axis environment includes mesh axes, allowing collective primitives to validate axis names and determine communication patterns.

**Axis Index Groups**: Many collectives accept `axis_index_groups` parameter to partition communication into subgroups:

```python
# Split 4 devices into 2 groups of 2
lax.psum(x, 'x', axis_index_groups=[[0, 1], [2, 3]])
# Devices 0,1 reduce together; devices 2,3 reduce together
```

See [tests/shard_map_test.py:171-191]() for `all_gather` with groups, [tests/shard_map_test.py:295-326]() for `psum_scatter` with groups.

Sources: [jax/_src/lax/parallel.py:59-176](), [jax/_src/lax/parallel.py:548-630](), [jax/_src/lax/parallel.py:714-752](), [jax/_src/shard_map.py:692-694](), [tests/shard_map_test.py:93-110](), [tests/shard_map_test.py:272-293]()

## Primitive Implementation and Lowering

`shard_map` is implemented as a JAX primitive to enable composition with transformations. The primitive is `shard_map_p`, defined as an instance of `ShardMapPrimitive` [jax/_src/shard_map.py:3368]():

```python
shard_map_p = ShardMapPrimitive('shard_map')
```

**ShardMapPrimitive Class**

`ShardMapPrimitive` [jax/_src/shard_map.py:3323-3368]() extends `core.Primitive` with special behavior:

```python
class ShardMapPrimitive(core.Primitive):
    multiple_results = True  # Always returns a tuple
    
    def bind(self, fun, *args, **params):
        # Custom binding to support higher-order function argument
        return self._true_bind(fun, *args, **params)
    
    def bind_with_trace(self, trace, fun_and_args, params):
        # Dispatch to trace-specific handler
        fun, *args = fun_and_args
        return trace.process_shard_map(shard_map_p, fun, args, **params)
```

The `bind_with_trace` method allows different trace types (staging, AD, batching) to implement custom handling via `process_shard_map`.

**Staging and Tracing**

During staging (under `jax.jit`), the trace calls `_shard_map_staging` [jax/_src/shard_map.py:696-729]() which performs:

1. **Create Manual Mesh**: Convert mesh to manual mode via `_as_manual_mesh` [jax/_src/shard_map.py:687-690](), marking `axis_names` as manual axes
2. **Shard Input Avals**: Apply `_shard_shaped_array` [jax/_src/shard_map.py:741-760]() to compute local shard abstract values
3. **Trace Function Body**: Call `pe.trace_to_jaxpr_dynamic(f, flat_in_avals)` to build Jaxpr representation with shard avals
4. **Validate Outputs**: Check traced output avals match expected shapes from `out_specs`
5. **Unshard Output Avals**: Apply `_unshard_shaped_array` [jax/_src/shard_map.py:763-804]() to compute global output avals
6. **Emit Primitive**: Bind `shard_map_p` with Jaxpr to enclosing trace

The key insight is that the function body `f` is traced with *local shard* abstract values, not global arrays.

**MLIR Lowering to XLA**

The primitive lowers to MLIR/XLA via `_shard_map_lowering` [jax/_src/shard_map.py:968-993](). Two lowering paths exist:

**Path 1: Shardy Partitioner** (when `config.use_shardy_partitioner.value == True`):
- Implemented in `_shard_map_lowering_shardy` [jax/_src/shard_map.py:868-966]()
- Emits `sdy.ManualComputationOp` from Shardy dialect [jax/_src/lib/mlir.dialects.sdy]()
- Marks `manual_axes` as the axes under manual control
- Attaches `sdy.sharding` attributes via `_shardy_shard_map_sharding` [jax/_src/shard_map.py:840-851]()
- Shardy compiler handles actual partitioning

**Path 2: XLA SPMD Partitioner** (default):
- Shards inputs: `_xla_shard` [jax/_src/shard_map.py:1003-1019]() wraps inputs with `wrap_with_full_to_shard_op`
- Lowers function body: Calls `mlir.call_lowering` to emit MLIR for Jaxpr
- Unshards outputs: `_xla_unshard` [jax/_src/shard_map.py:1021-1039]() wraps outputs with `wrap_with_shard_to_full_op`
- Custom call ops signal to XLA that sharding/unsharding must occur at boundaries

**Primitive Compilation Pipeline**

```mermaid
graph TB
    UserCall["@shard_map(...) def f(x)"]
    
    Bind["shard_map_p.bind(f, *args)"]
    
    Staging["_shard_map_staging(trace, f, args)\nProcessed during jax.jit"]
    
    ManualMesh["_as_manual_mesh(mesh, axis_names)\nMark axes as manual"]
    
    ShardAvals["_shard_shaped_array(aval, in_spec)\nCompute local shard avals"]
    
    TraceBody["pe.trace_to_jaxpr_dynamic(f, shard_avals)\nTrace f with shard abstract values"]
    
    UnshardAvals["_unshard_shaped_array(out_aval, out_spec)\nCompute global output avals"]
    
    EmitPrim["Emit shard_map_p to trace\nwith jaxpr, in_specs, out_specs"]
    
    Lowering["_shard_map_lowering(ctx, *args)\nMLIR lowering phase"]
    
    CheckShardy{"config.use_shardy_partitioner?"}
    
    ShardyLower["_shard_map_lowering_shardy()\nEmit sdy.ManualComputationOp"]
    
    XLALower["XLA SPMD lowering:\n1. _xla_shard(args)\n2. mlir.call_lowering(jaxpr)\n3. _xla_unshard(results)"]
    
    ShardyOp["sdy.ManualComputationOp in MLIR\nwith manual_axes and shardings"]
    
    XLAOps["wrap_with_full_to_shard_op\n+ function body MLIR\n+ wrap_with_shard_to_full_op"]
    
    XLACompile["XLA compilation to HLO"]
    
    UserCall --> Bind
    Bind --> Staging
    Staging --> ManualMesh
    ManualMesh --> ShardAvals
    ShardAvals --> TraceBody
    TraceBody --> UnshardAvals
    UnshardAvals --> EmitPrim
    EmitPrim --> Lowering
    
    Lowering --> CheckShardy
    CheckShardy -->|True| ShardyLower
    CheckShardy -->|False| XLALower
    
    ShardyLower --> ShardyOp
    XLALower --> XLAOps
    
    ShardyOp --> XLACompile
    XLAOps --> XLACompile
```

Sources: [jax/_src/shard_map.py:3323-3368](), [jax/_src/shard_map.py:696-729](), [jax/_src/shard_map.py:868-966](), [jax/_src/shard_map.py:968-993](), [jax/_src/shard_map.py:1003-1019](), [jax/_src/shard_map.py:1021-1039]()

## Implementation Details

The `shard_map` implementation spans multiple layers, from the public API to low-level primitive operations.

**Implementation Layer Structure**
```mermaid
graph TB
    subgraph "Public API Layer"
        ExpAPI["jax.experimental.shard_map"]
        MainAPI["jax.shard_map"]
    end
    
    subgraph "Core Implementation"
        ShardMapImpl["_shard_map()"]
        SpecProcessing["_process_in_specs()"]
        MeshHandling["_mesh_setup()"]
        VMAChecker["_check_vma()"]
    end
    
    subgraph "Primitive Layer"  
        ShardMapPrim["shard_map_p"]
        PrimBind["primitive.bind()"]
        AbstractEval["_shard_map_abstract_eval()"]
    end
    
    subgraph "Transformation Rules"
        BatchingRule["_shard_map_batch_rule()"]
        JVPRule["_shard_map_jvp()"]
        VJPRule["_shard_map_vjp()"] 
        ParEvalRule["_shard_map_partial_eval()"]
    end
    
    ExpAPI --> ShardMapImpl
    MainAPI --> ShardMapImpl
    
    ShardMapImpl --> SpecProcessing
    ShardMapImpl --> MeshHandling
    ShardMapImpl --> VMAChecker
    ShardMapImpl --> PrimBind
    
    PrimBind --> ShardMapPrim
    ShardMapPrim --> AbstractEval
    
    ShardMapPrim --> BatchingRule
    ShardMapPrim --> JVPRule
    ShardMapPrim --> VJPRule
    ShardMapPrim --> ParEvalRule
```

Sources: [jax/_src/shard_map.py:147-284](), [jax/_src/shard_map.py:2247-2285](), [jax/_src/shard_map.py:2314-2370]()

Key implementation components include:

- **Spec Processing**: Validates and normalizes `PartitionSpec` objects against mesh topology
- **Mesh Context**: Sets up device mesh context for collective operations
- **VMA Checking**: Validates Variable Mesh Axes for correctness when `check_vma=True`
- **Primitive Binding**: Converts high-level API calls to primitive operations
- **Transformation Rules**: Implements rules for each JAX transformation

The implementation ensures that `shard_map` functions can be seamlessly composed with other JAX transformations while maintaining the SPMD execution model and providing efficient compilation to XLA.

Sources: [jax/_src/shard_map.py:1-3700](), [jax/experimental/shard_map.py:1-83](), [tests/shard_map_test.py:1-2900]()

---

# Page: Custom Kernels with Pallas

# Custom Kernels with Pallas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/jax.experimental.pallas.mosaic_gpu.rst](docs/jax.experimental.pallas.mosaic_gpu.rst)
- [jax/_src/pallas/core.py](jax/_src/pallas/core.py)
- [jax/_src/pallas/mosaic/__init__.py](jax/_src/pallas/mosaic/__init__.py)
- [jax/_src/pallas/mosaic/core.py](jax/_src/pallas/mosaic/core.py)
- [jax/_src/pallas/mosaic/interpret/interpret_pallas_call.py](jax/_src/pallas/mosaic/interpret/interpret_pallas_call.py)
- [jax/_src/pallas/mosaic/lowering.py](jax/_src/pallas/mosaic/lowering.py)
- [jax/_src/pallas/mosaic/pallas_call_registration.py](jax/_src/pallas/mosaic/pallas_call_registration.py)
- [jax/_src/pallas/mosaic/primitives.py](jax/_src/pallas/mosaic/primitives.py)
- [jax/_src/pallas/mosaic_gpu/BUILD](jax/_src/pallas/mosaic_gpu/BUILD)
- [jax/_src/pallas/mosaic_gpu/core.py](jax/_src/pallas/mosaic_gpu/core.py)
- [jax/_src/pallas/mosaic_gpu/lowering.py](jax/_src/pallas/mosaic_gpu/lowering.py)
- [jax/_src/pallas/mosaic_gpu/pallas_call_registration.py](jax/_src/pallas/mosaic_gpu/pallas_call_registration.py)
- [jax/_src/pallas/mosaic_gpu/pipeline.py](jax/_src/pallas/mosaic_gpu/pipeline.py)
- [jax/_src/pallas/mosaic_gpu/primitives.py](jax/_src/pallas/mosaic_gpu/primitives.py)
- [jax/_src/pallas/pallas_call.py](jax/_src/pallas/pallas_call.py)
- [jax/_src/pallas/primitives.py](jax/_src/pallas/primitives.py)
- [jax/_src/pallas/triton/lowering.py](jax/_src/pallas/triton/lowering.py)
- [jax/_src/pallas/triton/pallas_call_registration.py](jax/_src/pallas/triton/pallas_call_registration.py)
- [jax/_src/tpu_custom_call.py](jax/_src/tpu_custom_call.py)
- [jax/experimental/mosaic/gpu/__init__.py](jax/experimental/mosaic/gpu/__init__.py)
- [jax/experimental/mosaic/gpu/core.py](jax/experimental/mosaic/gpu/core.py)
- [jax/experimental/mosaic/gpu/dialect_lowering.py](jax/experimental/mosaic/gpu/dialect_lowering.py)
- [jax/experimental/mosaic/gpu/examples/matmul_blackwell.py](jax/experimental/mosaic/gpu/examples/matmul_blackwell.py)
- [jax/experimental/mosaic/gpu/fragmented_array.py](jax/experimental/mosaic/gpu/fragmented_array.py)
- [jax/experimental/mosaic/gpu/launch_context.py](jax/experimental/mosaic/gpu/launch_context.py)
- [jax/experimental/mosaic/gpu/mma_utils.py](jax/experimental/mosaic/gpu/mma_utils.py)
- [jax/experimental/mosaic/gpu/tcgen05.py](jax/experimental/mosaic/gpu/tcgen05.py)
- [jax/experimental/mosaic/gpu/utils.py](jax/experimental/mosaic/gpu/utils.py)
- [jax/experimental/mosaic/gpu/wgmma.py](jax/experimental/mosaic/gpu/wgmma.py)
- [jax/experimental/pallas/mosaic_gpu.py](jax/experimental/pallas/mosaic_gpu.py)
- [jax/experimental/pallas/ops/gpu/attention_mgpu.py](jax/experimental/pallas/ops/gpu/attention_mgpu.py)
- [jax/experimental/pallas/tpu.py](jax/experimental/pallas/tpu.py)
- [tests/mosaic/gpu_test.py](tests/mosaic/gpu_test.py)
- [tests/pallas/mgpu_attention_test.py](tests/pallas/mgpu_attention_test.py)
- [tests/pallas/mosaic_gpu_test.py](tests/pallas/mosaic_gpu_test.py)
- [tests/pallas/ops_test.py](tests/pallas/ops_test.py)
- [tests/pallas/pallas_test.py](tests/pallas/pallas_test.py)
- [tests/pallas/tpu_ops_test.py](tests/pallas/tpu_ops_test.py)
- [tests/pallas/tpu_pallas_test.py](tests/pallas/tpu_pallas_test.py)

</details>



## Purpose and Scope

This page provides an overview of the Pallas framework for writing custom GPU and TPU kernels in Python. Pallas enables developers to write high-performance kernels with explicit control over memory hierarchy and execution patterns while remaining within JAX's ecosystem. 

For detailed information about specific components:
- Core API and abstractions: see [Pallas Core and API](#6.1)
- TPU-specific features: see [TPU Backend (Mosaic)](#6.2)
- GPU-specific features: see [GPU Backend (Triton and Mosaic GPU)](#6.3)
- TPU compiler infrastructure: see [TPU Compiler Infrastructure](#6.4)

---

## What is Pallas?

Pallas is JAX's framework for writing custom kernels that execute on GPUs and TPUs. Unlike standard JAX operations that are automatically compiled by XLA, Pallas allows fine-grained control over:

- **Memory hierarchy**: Explicit management of different memory spaces (GMEM, SMEM, VMEM, TMEM)
- **Execution grid**: Control over how work is partitioned across hardware
- **Data movement**: Manual control of data transfers between memory levels
- **Hardware-specific features**: Access to specialized instructions (WGMMA, TMA, async operations)

Pallas kernels are written in Python using JAX primitives and are lowered to backend-specific representations (Mosaic for TPU, Triton or Mosaic GPU for NVIDIA GPUs).

**Sources**: [jax/_src/pallas/core.py:1-54](), [jax/_src/pallas/pallas_call.py:1-76]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "User Code"
        A["Python Kernel Function"]
        B["pallas_call invocation"]
    end
    
    subgraph "Pallas Core"
        C["pallas_call_p primitive"]
        D["GridMapping"]
        E["BlockSpec"]
        F["MemorySpace abstractions"]
    end
    
    subgraph "Backend Selection"
        G["TPU Backend"]
        H["GPU Triton Backend"]
        I["GPU Mosaic Backend"]
    end
    
    subgraph "Lowering"
        J["Mosaic TPU Lowering"]
        K["Triton Lowering"]
        L["Mosaic GPU Lowering"]
    end
    
    subgraph "Hardware Execution"
        M["TPU HW<br/>VMEM, SMEM, HBM"]
        N["GPU HW<br/>Registers, SMEM, GMEM"]
        O["GPU HW<br/>TMEM, SMEM, GMEM"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    
    C --> G
    C --> H
    C --> I
    
    G --> J
    H --> K
    I --> L
    
    J --> M
    K --> N
    L --> O
    
    style C fill:#f9f9f9
    style J fill:#f9f9f9
    style K fill:#f9f9f9
    style L fill:#f9f9f9
```

**Diagram: Pallas Architecture - From User Code to Hardware**

**Sources**: [jax/_src/pallas/pallas_call.py:75-89](), [jax/_src/pallas/core.py:1-100]()

---

## Memory Hierarchy

Pallas exposes different memory spaces that correspond to hardware memory levels. Understanding these is crucial for writing efficient kernels.

| Memory Space | Hardware | Speed | Size | Typical Use |
|--------------|----------|-------|------|-------------|
| `GMEM` (Global Memory) | GPU DRAM / TPU HBM | Slowest | Largest (GB) | Input/output buffers |
| `SMEM` (Shared Memory) | GPU Shared Memory / TPU SMEM | Fast | Medium (KB) | Block-level collaboration |
| `VMEM` (Vector Memory) | TPU Vector Memory | Very Fast | Small (MB) | TPU vector operations |
| `TMEM` (Tensor Memory) | GPU Tensor Memory (Hopper+) | Very Fast | Small (KB) | Tensor Core accumulation |
| `REGS` (Registers) | Thread registers | Fastest | Tiny | Thread-local computation |

**Memory Space Definitions**:
- TPU: [jax/_src/pallas/mosaic/core.py:86-90]()
- GPU: [jax/_src/pallas/mosaic_gpu/core.py:56-67]()

```mermaid
graph LR
    subgraph "GPU Memory Hierarchy"
        GPU_GMEM["GMEM<br/>Global Memory<br/>~GB"]
        GPU_SMEM["SMEM<br/>Shared Memory<br/>~100KB"]
        GPU_TMEM["TMEM<br/>Tensor Memory<br/>Hopper+ only"]
        GPU_REGS["REGS<br/>Registers<br/>per thread"]
        
        GPU_GMEM --> GPU_SMEM
        GPU_SMEM --> GPU_REGS
        GPU_SMEM --> GPU_TMEM
    end
    
    subgraph "TPU Memory Hierarchy"
        TPU_HBM["HBM<br/>High Bandwidth Memory<br/>~GB"]
        TPU_VMEM["VMEM<br/>Vector Memory<br/>~MB"]
        TPU_SMEM["SMEM<br/>Scalar Memory<br/>~KB"]
        
        TPU_HBM --> TPU_VMEM
        TPU_HBM --> TPU_SMEM
    end
```

**Diagram: Memory Hierarchy on GPU and TPU**

**Sources**: [jax/_src/pallas/mosaic/core.py:86-93](), [jax/_src/pallas/mosaic_gpu/core.py:1-67]()

---

## Core Abstractions

### GridMapping and BlockSpec

Pallas uses a **grid-and-block** execution model similar to CUDA:

- **Grid**: Defines how many parallel program instances (blocks) execute
- **BlockSpec**: Defines which portion of an array each block accesses
- **GridMapping**: Maps grid indices to block specifications for each operand

```mermaid
graph TB
    subgraph "Execution Grid"
        G00["Block (0,0)"]
        G01["Block (0,1)"]
        G10["Block (1,0)"]
        G11["Block (1,1)"]
    end
    
    subgraph "Input Array"
        I0["Block 0<br/>rows 0-127"]
        I1["Block 1<br/>rows 128-255"]
    end
    
    subgraph "Output Array"
        O00["Block (0,0)<br/>rows 0-127<br/>cols 0-127"]
        O01["Block (0,1)<br/>rows 0-127<br/>cols 128-255"]
        O10["Block (1,0)<br/>rows 128-255<br/>cols 0-127"]
        O11["Block (1,1)<br/>rows 128-255<br/>cols 128-255"]
    end
    
    G00 --> |"index_map(0,0)"| O00
    G01 --> |"index_map(0,1)"| O01
    G10 --> |"index_map(1,0)"| O10
    G11 --> |"index_map(1,1)"| O11
    
    G00 --> |"reads"| I0
    G10 --> |"reads"| I1
```

**Diagram: Grid and Block Mapping**

**Key Classes**:
- `GridMapping`: [jax/_src/pallas/core.py:800-900]()
- `BlockSpec`: [jax/_src/pallas/core.py:600-750]()
- `BlockMapping`: [jax/_src/pallas/core.py:450-590]()

**Sources**: [jax/_src/pallas/core.py:450-900]()

---

## The pallas_call API

The primary entry point for Pallas is the `pallas_call` function (or its backend-specific variants).

### Basic Structure

```python
# Conceptual example (not executable)
def kernel(x_ref, y_ref, output_ref):
    # x_ref, y_ref are input references (read-only)
    # output_ref is output reference (write)
    x = x_ref[:]           # Read from GMEM
    y = y_ref[:]
    output_ref[:] = x + y  # Write to GMEM

result = pl.pallas_call(
    kernel,
    out_shape=jax.ShapeDtypeStruct((128,), jnp.float32),
    grid=(1,)              # Single block
)(x, y)
```

### Key Components

| Parameter | Type | Purpose |
|-----------|------|---------|
| `kernel` | Callable | The kernel function to execute |
| `out_shape` | ShapeDtypeStruct or tuple | Shape/dtype of outputs |
| `in_specs` | BlockSpec or list | How inputs are blocked |
| `out_specs` | BlockSpec or list | How outputs are blocked |
| `grid` | int or tuple | Number of parallel invocations |
| `compiler_params` | CompilerParams | Backend-specific parameters |
| `input_output_aliases` | dict | Input-output buffer aliasing |

**Sources**: [jax/_src/pallas/pallas_call.py:400-600]()

### Reference Parameters

Kernel functions receive **references** (`Ref` types) rather than arrays:

- **Input references**: Read-only views of input arrays
- **Output references**: Write-only views of output arrays
- **Scratch references**: Temporary memory in SMEM/VMEM

```mermaid
graph LR
    subgraph "Host Memory"
        H_IN["Input Array"]
        H_OUT["Output Array"]
    end
    
    subgraph "Kernel Execution"
        K_IN_REF["x_ref<br/>AbstractRef"]
        K_OUT_REF["output_ref<br/>AbstractRef"]
        K_COMPUTE["Kernel Computation"]
        
        K_IN_REF --> K_COMPUTE
        K_COMPUTE --> K_OUT_REF
    end
    
    H_IN -.->|"bound to"| K_IN_REF
    K_OUT_REF -.->|"written to"| H_OUT
```

**Diagram: Reference-Based Kernel Interface**

**Sources**: [jax/_src/pallas/core.py:200-350](), [jax/_src/state/types.py:1-100]()

---

## Kernel Definition Pattern

### Typical Kernel Structure

```python
# Example pattern (conceptual)
def matmul_kernel(x_ref, y_ref, out_ref):
    # 1. Load inputs from GMEM to local memory
    x_block = x_ref[...]
    y_block = y_ref[...]
    
    # 2. Compute
    result = jnp.dot(x_block, y_block)
    
    # 3. Store result back to GMEM
    out_ref[...] = result
```

### Key Operations

| Operation | Purpose | Example |
|-----------|---------|---------|
| `ref[...]` | Read from reference | `x = x_ref[:]` |
| `ref[...] = val` | Write to reference | `out_ref[:] = result` |
| `pl.load()` | Explicit load (GPU) | `x = pl.load(x_ref, ...)` |
| `pl.store()` | Explicit store (GPU) | `pl.store(out_ref, result)` |
| `pl.dot()` | Matrix multiplication | `c = pl.dot(a, b)` |
| `pl.program_id(axis)` | Get grid index | `i = pl.program_id(0)` |

**Sources**: [jax/_src/pallas/primitives.py:1-300]()

---

## Backend Differences

Pallas supports multiple backends, each with different capabilities and programming models.

### Backend Comparison

| Feature | TPU (Mosaic) | GPU (Triton) | GPU (Mosaic) |
|---------|--------------|--------------|--------------|
| **Primary Memory** | VMEM | SMEM | SMEM + TMEM |
| **Target Hardware** | Google TPU | NVIDIA GPU (all) | NVIDIA Hopper+ |
| **Async Operations** | Yes (DMA) | Limited | Yes (TMA, TensorCore) |
| **Semaphores** | Yes | No | Yes (Barriers) |
| **Layout Control** | Implicit | Limited | Explicit (FragmentedArray) |
| **Tensor Core Access** | Native | Via primitives | Explicit (WGMMA) |

**Backend Selection**:
- Automatic based on device type
- Override via `compiler_params` parameter
- [jax/_src/pallas/pallas_call.py:200-250]()

```mermaid
graph TB
    subgraph "Pallas Call"
        PC["pallas_call_p.bind"]
    end
    
    subgraph "Backend Detection"
        BD["Backend Selection"]
        BD_TPU["is TPU?"]
        BD_GPU["is GPU?"]
        BD_TRITON["use Triton?"]
        BD_MGPU["use Mosaic GPU?"]
    end
    
    subgraph "Lowering Rules"
        LR_TPU["mosaic.lowering.lower_jaxpr_to_module"]
        LR_TRITON["triton.lowering.lower_jaxpr_to_triton_module"]
        LR_MGPU["mosaic_gpu.lowering.lower_jaxpr_to_module"]
    end
    
    PC --> BD
    BD --> BD_TPU
    BD --> BD_GPU
    
    BD_TPU -->|"Yes"| LR_TPU
    BD_GPU -->|"Yes"| BD_TRITON
    BD_TRITON -->|"Yes"| LR_TRITON
    BD_TRITON -->|"No"| BD_MGPU
    BD_MGPU -->|"Yes"| LR_MGPU
```

**Diagram: Backend Selection and Lowering**

**Sources**: [jax/_src/pallas/pallas_call.py:200-300](), [jax/_src/pallas/mosaic/lowering.py:1-50](), [jax/_src/pallas/triton/lowering.py:1-50](), [jax/_src/pallas/mosaic_gpu/lowering.py:1-50]()

---

## GPU Backend: FragmentedArray

On GPU with Mosaic backend, data in registers and tensor memory is represented as **FragmentedArray**, which provides explicit control over data layout.

```mermaid
graph TB
    subgraph "FragmentedArray"
        FA["FragmentedArray<br/>shape: (128, 128)<br/>dtype: float32"]
        FA_REG["registers<br/>ndarray of ir.Value"]
        FA_LAYOUT["layout<br/>TiledLayout"]
        FA_SHAPE["shape<br/>logical shape"]
        
        FA --> FA_REG
        FA --> FA_LAYOUT
        FA --> FA_SHAPE
    end
    
    subgraph "Operations"
        OP_LOAD["load_strided<br/>load_tiled"]
        OP_STORE["store_untiled<br/>store_tiled"]
        OP_ARITH["Arithmetic ops<br/>+, -, *, /"]
        OP_LAYOUT["to_layout<br/>layout_cast"]
    end
    
    FA --> OP_LOAD
    FA --> OP_STORE
    FA --> OP_ARITH
    FA --> OP_LAYOUT
```

**Diagram: FragmentedArray Structure**

**Key Layouts**:
- `WGMMA_LAYOUT`: Layout for tensor core operations
- `WGMMA_ROW_LAYOUT`, `WGMMA_COL_LAYOUT`: Specialized WGMMA layouts
- Custom tiled layouts with swizzling

**Sources**: [jax/experimental/mosaic/gpu/fragmented_array.py:1-100](), [jax/experimental/mosaic/gpu/fragmented_array.py:300-450]()

---

## TPU Backend: Async Operations and Semaphores

TPU kernels can use asynchronous DMA operations with semaphores for synchronization.

```mermaid
graph LR
    subgraph "Async Copy Pattern"
        START["Start DMA<br/>HBM -> VMEM"]
        SEM_SIGNAL["Semaphore Signal"]
        COMPUTE["Compute on<br/>previous data"]
        SEM_WAIT["Semaphore Wait"]
        USE["Use copied data"]
        
        START --> SEM_SIGNAL
        SEM_SIGNAL --> COMPUTE
        COMPUTE --> SEM_WAIT
        SEM_WAIT --> USE
    end
```

**Diagram: TPU Asynchronous Copy with Semaphore**

**Key Primitives**:
- `pltpu.async_copy()`: Initiate async copy
- `pltpu.async_remote_copy()`: Copy between devices
- `pltpu.semaphore_signal()`: Signal completion
- `pltpu.semaphore_wait()`: Wait for completion

**Sources**: [jax/_src/pallas/mosaic/primitives.py:1-200](), [jax/experimental/pallas/tpu.py:1-100]()

---

## Common Patterns

### Pattern 1: Simple Elementwise Operation

```python
# Conceptual example
@pl.pallas_call(
    out_shape=jax.ShapeDtypeStruct(shape, dtype),
    grid=(num_blocks,)
)
def add_kernel(x_ref, y_ref, out_ref):
    out_ref[:] = x_ref[:] + y_ref[:]
```

### Pattern 2: Blocked Matrix Multiplication

```python
# Conceptual example with tiling
@pl.pallas_call(
    in_specs=[
        pl.BlockSpec((block_m, K), lambda i, j: (i, 0)),
        pl.BlockSpec((K, block_n), lambda i, j: (0, j)),
    ],
    out_specs=pl.BlockSpec((block_m, block_n), lambda i, j: (i, j)),
    grid=(M // block_m, N // block_n)
)
def matmul_kernel(x_ref, y_ref, out_ref):
    # Accumulate partial results
    acc = jnp.zeros(out_ref.shape)
    for k in range(num_k_blocks):
        x_block = x_ref[:, k*block_k:(k+1)*block_k]
        y_block = y_ref[k*block_k:(k+1)*block_k, :]
        acc += pl.dot(x_block, y_block)
    out_ref[:] = acc
```

**Example Sources**: [tests/pallas/pallas_test.py:73-98](), [tests/pallas/ops_test.py:1-100]()

### Pattern 3: Using Scratch Memory

```python
# Conceptual example
@pl.pallas_call(
    out_shape=output_spec,
    scratch_shapes=[
        pl.SMEM((scratch_size,), dtype)  # GPU
        # or pltpu.VMEM((scratch_size,), dtype)  # TPU
    ]
)
def kernel_with_scratch(x_ref, out_ref, scratch_ref):
    # Use scratch_ref for intermediate computations
    scratch_ref[:] = process(x_ref[:])
    out_ref[:] = finalize(scratch_ref[:])
```

**Sources**: [jax/_src/pallas/core.py:1000-1100]()

---

## Integration with JAX Transformations

Pallas kernels work with JAX transformations:

- **`jax.jit`**: Always JIT compiled (Pallas itself is JIT-based)
- **`jax.grad`**: Can differentiate through kernels (with limitations)
- **`jax.vmap`**: Can be vmapped over batch dimensions
- **`shard_map`**: Can be used within distributed computations

```mermaid
graph LR
    subgraph "JAX Transformations"
        JIT["jax.jit"]
        GRAD["jax.grad"]
        VMAP["jax.vmap"]
        SHARD["shard_map"]
    end
    
    subgraph "Pallas Kernels"
        KERNEL["pallas_call"]
    end
    
    JIT -.->|"always applied"| KERNEL
    GRAD -.->|"custom rules"| KERNEL
    VMAP -.->|"batching rules"| KERNEL
    SHARD -.->|"mesh integration"| KERNEL
```

**Diagram: JAX Transformation Integration**

**Sources**: [jax/_src/pallas/pallas_call.py:500-700]()

---

## Lowering Pipeline

```mermaid
graph TB
    subgraph "Python"
        PY_KERNEL["Kernel Function"]
        PY_CALL["pallas_call"]
    end
    
    subgraph "JAX IR"
        JAX_PRIM["pallas_call_p primitive"]
        JAX_JAXPR["Jaxpr with state effects"]
    end
    
    subgraph "Backend Lowering"
        BE_TPU["Mosaic TPU"]
        BE_TRITON["Triton"]
        BE_MGPU["Mosaic GPU"]
    end
    
    subgraph "MLIR"
        MLIR_TPU["TPU Dialect + Vector"]
        MLIR_TRITON["Triton Dialect"]
        MLIR_MGPU["Mosaic GPU Dialect"]
    end
    
    subgraph "Code Generation"
        CG_TPU["Mosaic Compiler"]
        CG_TRITON["Triton Compiler"]
        CG_MGPU["Mosaic GPU Compiler"]
    end
    
    subgraph "Hardware"
        HW_TPU["TPU Executable"]
        HW_GPU["PTX/CUBIN"]
    end
    
    PY_KERNEL --> PY_CALL
    PY_CALL --> JAX_PRIM
    JAX_PRIM --> JAX_JAXPR
    
    JAX_JAXPR --> BE_TPU
    JAX_JAXPR --> BE_TRITON
    JAX_JAXPR --> BE_MGPU
    
    BE_TPU --> MLIR_TPU
    BE_TRITON --> MLIR_TRITON
    BE_MGPU --> MLIR_MGPU
    
    MLIR_TPU --> CG_TPU
    MLIR_TRITON --> CG_TRITON
    MLIR_MGPU --> CG_MGPU
    
    CG_TPU --> HW_TPU
    CG_TRITON --> HW_GPU
    CG_MGPU --> HW_GPU
```

**Diagram: Pallas Lowering Pipeline**

**Sources**: [jax/_src/pallas/pallas_call.py:75-200](), [jax/_src/pallas/mosaic/lowering.py:727-800](), [jax/_src/pallas/triton/lowering.py:302-373](), [jax/_src/pallas/mosaic_gpu/lowering.py:1-100]()

---

## Summary

Pallas provides a Python-based framework for writing custom kernels with the following key features:

| Aspect | Description |
|--------|-------------|
| **API Entry** | `pallas_call` primitive (via `pl.pallas_call()`) |
| **Execution Model** | Grid-and-block with explicit memory hierarchy |
| **Memory Spaces** | GMEM, SMEM, VMEM (TPU), TMEM (GPU Hopper+), REGS |
| **Backends** | TPU (Mosaic), GPU (Triton), GPU (Mosaic) |
| **Key Abstractions** | `GridMapping`, `BlockSpec`, references (`Ref`) |
| **Integration** | Works with JAX transformations (jit, grad, vmap) |

For implementation details:
- Core API: [Pallas Core and API](#6.1)
- TPU specifics: [TPU Backend (Mosaic)](#6.2)
- GPU specifics: [GPU Backend (Triton and Mosaic GPU)](#6.3)
- Compiler infrastructure: [TPU Compiler Infrastructure](#6.4)

**Sources**: [jax/_src/pallas/core.py:1-100](), [jax/_src/pallas/pallas_call.py:1-150](), [jax/experimental/pallas/mosaic_gpu.py:1-50](), [jax/experimental/pallas/tpu.py:1-50]()

---

# Page: Pallas Core and API

# Pallas Core and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/_src/pallas/core.py](jax/_src/pallas/core.py)
- [jax/_src/pallas/mosaic/__init__.py](jax/_src/pallas/mosaic/__init__.py)
- [jax/_src/pallas/mosaic/core.py](jax/_src/pallas/mosaic/core.py)
- [jax/_src/pallas/mosaic/interpret/interpret_pallas_call.py](jax/_src/pallas/mosaic/interpret/interpret_pallas_call.py)
- [jax/_src/pallas/mosaic/lowering.py](jax/_src/pallas/mosaic/lowering.py)
- [jax/_src/pallas/mosaic/pallas_call_registration.py](jax/_src/pallas/mosaic/pallas_call_registration.py)
- [jax/_src/pallas/mosaic/primitives.py](jax/_src/pallas/mosaic/primitives.py)
- [jax/_src/pallas/mosaic_gpu/pallas_call_registration.py](jax/_src/pallas/mosaic_gpu/pallas_call_registration.py)
- [jax/_src/pallas/pallas_call.py](jax/_src/pallas/pallas_call.py)
- [jax/_src/pallas/primitives.py](jax/_src/pallas/primitives.py)
- [jax/_src/pallas/triton/lowering.py](jax/_src/pallas/triton/lowering.py)
- [jax/_src/pallas/triton/pallas_call_registration.py](jax/_src/pallas/triton/pallas_call_registration.py)
- [jax/_src/tpu_custom_call.py](jax/_src/tpu_custom_call.py)
- [jax/experimental/pallas/tpu.py](jax/experimental/pallas/tpu.py)
- [tests/pallas/ops_test.py](tests/pallas/ops_test.py)
- [tests/pallas/pallas_test.py](tests/pallas/pallas_test.py)
- [tests/pallas/tpu_ops_test.py](tests/pallas/tpu_ops_test.py)
- [tests/pallas/tpu_pallas_test.py](tests/pallas/tpu_pallas_test.py)

</details>



This page documents the core Pallas abstractions and API for writing custom kernels in JAX. Pallas provides a grid-based programming model where computation is decomposed into blocks that execute across hardware accelerators (GPUs and TPUs).

**Core concepts covered:**
- `pallas_call`: The main API for invoking custom kernels
- `GridMapping` and `BlockMapping`: Abstractions for mapping computation to hardware
- `BlockSpec`: User-facing specification for block access patterns
- `MemorySpace`: Hardware memory hierarchy abstraction
- Kernel programming model: Writing kernel functions with references

For backend-specific implementations, see [TPU Backend (Mosaic)](#6.2) and [GPU Backend (Triton and Mosaic GPU)](#6.3).

## The pallas_call API

The `pallas_call` function is the primary interface for invoking custom Pallas kernels. It wraps a kernel function and manages the compilation and execution across different hardware backends.

**API signature from pallas_call function:**

```mermaid
graph TB
    subgraph "pallas_call Parameters"
        A["f: kernel_function"] --> B["pallas_call"]
        C["out_shape: ShapeDtypeStruct"] --> B
        D["grid: GridSpec"] --> B
        E["in_specs: BlockSpec[]"] --> B
        F["out_specs: BlockSpec[]"] --> B
        G["compiler_params"] --> B
    end
    
    subgraph "pallas_call_p Primitive"
        B --> H["pallas_call_p.bind()"]
        H --> I["Abstract Evaluation"]
        H --> J["Backend Selection"]
    end
    
    subgraph "Execution Path"
        J --> K["mosaic_gpu_lowering"]
        J --> L["mosaic_tpu_lowering"]
        J --> M["triton_lowering"]
        J --> N["interpret_mode"]
    end
```

**Key API components:**

| Parameter | Type | Purpose | File Reference |
|-----------|------|---------|----------------|
| `f` | `Callable` | Kernel function taking ref arguments | [jax/_src/pallas/pallas_call.py:140-160]() |
| `out_shape` | `ShapeDtypeStruct \| Sequence` | Output array shapes and dtypes | [jax/_src/pallas/pallas_call.py:160-170]() |
| `grid` | `GridSpec` | Defines parallel execution dimensions | [jax/_src/pallas/pallas_call.py:170-180]() |
| `in_specs` | `BlockSpec \| Sequence` | Input block access patterns | [jax/_src/pallas/pallas_call.py:180-190]() |
| `out_specs` | `BlockSpec \| Sequence` | Output block access patterns | [jax/_src/pallas/pallas_call.py:190-200]() |
| `compiler_params` | `CompilerParams` | Backend-specific parameters | [jax/_src/pallas/pallas_call.py:200-220]() |

The `pallas_call` function is implemented in [jax/_src/pallas/pallas_call.py:77-250]() and creates a `pallas_call_p` primitive that binds the kernel for compilation and execution.

Sources: [jax/_src/pallas/pallas_call.py:77-250](), [jax/_src/pallas/core.py:50-100]()

## Grid and Block Abstractions

### GridMapping

The `GridMapping` class (defined in [jax/_src/pallas/core.py:1100-1300]()) is the central abstraction that maps grid coordinates to memory block accesses. It is constructed internally from user-provided `BlockSpec` objects.

**GridMapping structure:**

```mermaid
graph TB
    subgraph "GridMapping Class"
        A["GridMapping"] --> B["grid: tuple[int, ...]"]
        A --> C["block_mappings: tuple[BlockMapping, ...]"]
        A --> D["vmapped_dims: tuple[int, ...]"]
        A --> E["grid_names: tuple[Hashable, ...] | None"]
        A --> F["num_index_operands: int"]
        A --> G["num_scratch_operands: int"]
    end
    
    subgraph "Grid Execution"
        B --> H["Defines parallel dimensions"]
        D --> I["Tracks vectorized dims from vmap"]
        E --> J["Named axes for shard_map"]
    end
    
    subgraph "Operand Organization"
        C --> K["Maps each input/output to blocks"]
        F --> L["Scalar prefetch operands"]
        G --> M["Temporary scratch space"]
    end
```

**Key attributes:**

- `grid`: Tuple defining the number of parallel kernel invocations in each dimension
- `block_mappings`: One `BlockMapping` per input/output operand
- `vmapped_dims`: Grid dimensions introduced by `jax.vmap` transformations
- `index_map_jaxpr`: Jaxpr for computing block indices from grid coordinates

Sources: [jax/_src/pallas/core.py:1100-1300](), [jax/_src/pallas/pallas_call.py:260-340]()

### BlockSpec and BlockMapping

`BlockSpec` is the user-facing API for specifying how grid elements access memory blocks. It is converted to `BlockMapping` during compilation.

**BlockSpec to BlockMapping conversion:**

```mermaid
graph LR
    subgraph "User API - BlockSpec"
        A["BlockSpec"] --> B["block_shape"]
        A --> C["index_map"]
        A --> D["memory_space"]
        B --> E["tuple[int | None, ...]"]
        C --> F["Callable[[*grid_indices], indices]"]
        D --> G["MemorySpace enum"]
    end
    
    subgraph "Internal - BlockMapping"
        H["BlockMapping"] --> I["block_shape: tuple[BlockDim, ...]"]
        H --> J["index_map_jaxpr: ClosedJaxpr"]
        H --> K["array_shape_dtype: ShapedArray"]
        H --> L["indexing_mode: IndexingMode"]
    end
    
    A --> M["_convert_block_spec_to_block_mapping"]
    M --> H
```

**BlockSpec attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `block_shape` | `tuple[int \| None, ...]` | Shape of blocks accessed per grid element | `(128, 128)` for 128x128 tiles |
| `index_map` | `Callable` | Maps grid indices to array indices | `lambda i, j: (i, j)` |
| `memory_space` | `MemorySpace` | Where data resides (GMEM, SMEM, etc.) | `MemorySpace.ANY` |

**BlockDim types:**

The `block_shape` in `BlockMapping` uses typed dimensions:
- `Blocked(block_size: int)`: Regular blocked access with given block size
- `Squeezed()`: Dimension is squeezed (accessed with scalar index)
- `Element()`: Single element access (unblocked)

Sources: [jax/_src/pallas/core.py:700-850](), [jax/_src/pallas/core.py:1000-1100](), [jax/_src/pallas/pallas_call.py:340-420]()

### Grid Specification

The `grid` parameter defines the parallel execution space. It can be specified in multiple ways:

```python
# Integer: 1D grid
grid = 8  # 8 parallel invocations

# Tuple: Multi-dimensional grid
grid = (4, 8)  # 4x8 = 32 parallel invocations

# Dynamic grid with placeholder
grid = (N, M)  # Grid dimensions determined at runtime
```

Grid indices are accessible within the kernel via `pl.program_id(axis)`, defined in [jax/_src/pallas/primitives.py:100-150]().

Sources: [jax/_src/pallas/core.py:150-250](), [jax/_src/pallas/pallas_call.py:420-480]()

## Memory Space Abstraction

Pallas provides a `MemorySpace` abstraction to represent different levels of the hardware memory hierarchy. This allows kernels to explicitly control data placement for performance.

**Memory space hierarchy:**

```mermaid
graph TB
    subgraph "Core MemorySpace Enum"
        A["pallas_core.MemorySpace"] --> B["ANY"]
        A --> C["ERROR"]
        A --> D["INDEX"] 
        A --> E["KEY"]
    end
    
    subgraph "GPU Memory Spaces"
        F["gpu_core.MemorySpace"] --> G["GMEM: Global Memory"]
        F --> H["SMEM: Shared Memory"]
        F --> I["TMEM: Tensor Memory"]
        F --> J["REGS: Register Memory"]
    end
    
    subgraph "TPU Memory Spaces"
        K["tpu_core.MemorySpace"] --> L["VMEM: Vector Memory"]
        K --> M["SMEM: Scalar Memory"]
        K --> N["HBM: High Bandwidth Memory"]
    end
```

**Memory space characteristics:**

| Memory | GPU Name | TPU Name | Speed | Size | Scope |
|--------|----------|----------|-------|------|-------|
| Global | `GMEM` | `HBM` | Slowest | Largest | Device-wide |
| Shared | `SMEM` | `VMEM` | Fast | Small | Block/Warpgroup |
| Tensor | `TMEM` | N/A | Very Fast | Tiny | Warpgroup (GPU) |
| Scalar | N/A | `SMEM` | Fast | Small | Block (TPU) |
| Registers | `REGS` | N/A | Fastest | Smallest | Thread-local |

**Usage in BlockSpec:**

```python
# GPU example - allocate in shared memory
scratch_spec = pl.BlockSpec(
    block_shape=(128, 128),
    memory_space=plgpu.SMEM
)

# TPU example - allocate in vector memory  
scratch_spec = pl.BlockSpec(
    block_shape=(128, 128),
    memory_space=pltpu.VMEM
)
```

The memory space abstraction is backend-specific but follows a common pattern. GPU memory spaces are defined in [jax/_src/pallas/mosaic_gpu/core.py:60-80](), while TPU memory spaces are in [jax/_src/pallas/mosaic/core.py:88-92]().

Sources: [jax/_src/pallas/core.py:170-200](), [jax/_src/pallas/mosaic_gpu/core.py:60-80](), [jax/_src/pallas/mosaic/core.py:88-92]()

## Kernel Programming Model

Pallas kernels are written as Python functions that operate on array references (`Ref` types) rather than concrete arrays. This allows the compiler to optimize memory access patterns.

**Kernel function signature:**

```mermaid
graph LR
    subgraph "Kernel Function"
        A["def kernel(*refs)"] --> B["Input Refs"]
        A --> C["Output Refs"]
        A --> D["Scratch Refs"]
    end
    
    subgraph "Reference Operations"
        E["ref[indices]"] --> F["Load: Read from ref"]
        G["ref[indices] = value"] --> H["Store: Write to ref"]
        I["ref.shape"] --> J["Query ref metadata"]
        K["ref.dtype"] --> J
    end
    
    subgraph "Program State"
        L["pl.program_id(axis)"] --> M["Current grid coordinate"]
        N["pl.num_programs(axis)"] --> O["Grid size"]
    end
```

**Example kernel implementation:**

```python
def matmul_kernel(x_ref, y_ref, out_ref):
    """Kernel that computes matrix multiplication block.
    
    Args:
        x_ref: Input matrix X reference [M, K]
        y_ref: Input matrix Y reference [K, N]  
        out_ref: Output matrix reference [M, N]
    """
    # Access grid coordinates
    i = pl.program_id(0)
    j = pl.program_id(1)
    
    # Read input blocks
    x_block = x_ref[i, :]  # Shape [M, K]
    y_block = y_ref[:, j]  # Shape [K, N]
    
    # Compute and store result
    out_ref[i, j] = jnp.dot(x_block, y_block)
```

**Ref vs Array semantics:**

| Aspect | Regular JAX Array | Pallas Ref |
|--------|------------------|------------|
| Type | `jax.Array` | `state.AbstractRef` |
| Mutability | Immutable | Mutable (in-place updates) |
| Indexing | Returns new array | Returns view or loads data |
| Assignment | Not allowed | `ref[idx] = value` updates in-place |
| Shape | `arr.shape` | `ref.shape` (metadata only) |

The reference abstraction is implemented in [jax/_src/state/types.py:50-200]() and specialized for Pallas in [jax/_src/pallas/core.py:300-400]().

Sources: [jax/_src/pallas/core.py:300-500](), [jax/_src/state/types.py:50-200](), [jax/_src/pallas/primitives.py:80-150]()

## Backend Selection and Compilation

Pallas kernels compile to different backends based on hardware and compiler parameters:

**Backend dispatch flow:**

```mermaid
graph TB
    subgraph "pallas_call_p.bind"
        A["pallas_call invocation"] --> B["Check compiler_params"]
        B --> C{"Backend Type"}
    end
    
    subgraph "Backend Lowering"
        C -->|GPU| D["triton_lowering or<br/>mosaic_gpu_lowering"]
        C -->|TPU| E["mosaic_tpu_lowering"]
        C -->|Interpret| F["hlo_interpreter"]
    end
    
    subgraph "MLIR Generation"
        D --> G["lower_jaxpr_to_triton_module<br/>or<br/>lower_pipelined_jaxpr_to_module"]
        E --> H["lower_jaxpr_to_module"]
        F --> I["Direct JAX execution"]
    end
    
    subgraph "Compilation Output"
        G --> J["Triton IR → LLVM IR → PTX"]
        G --> K["Mosaic GPU MLIR → PTX"]
        H --> L["Mosaic TPU MLIR → TPU binary"]
    end
```

**Backend selection logic:**

| Condition | Backend Selected | Entry Point |
|-----------|-----------------|-------------|
| `isinstance(compiler_params, pltriton.CompilerParams)` | Triton GPU | [jax/_src/pallas/triton/lowering.py:302-373]() |
| `isinstance(compiler_params, plmgpu.CompilerParams)` | Mosaic GPU | [jax/_src/pallas/mosaic_gpu/lowering.py:2550-2700]() |
| TPU platform | Mosaic TPU | [jax/_src/pallas/mosaic/lowering.py:628-780]() |
| `interpret=True` | HLO Interpreter | [jax/_src/pallas/hlo_interpreter.py:1-100]() |

The backend selection and lowering registration is coordinated in [jax/_src/pallas/pallas_call.py:77-117]() and backend-specific registration modules like [jax/_src/pallas/mosaic/pallas_call_registration.py:1-100]().

Sources: [jax/_src/pallas/pallas_call.py:77-150](), [jax/_src/pallas/mosaic_gpu/lowering.py:2550-2700](), [jax/_src/pallas/triton/lowering.py:302-373](), [jax/_src/pallas/mosaic/lowering.py:628-780]()

## Mosaic GPU Backend

The Mosaic GPU backend provides advanced GPU kernel compilation with support for modern GPU features:

```mermaid
graph TB
    subgraph "Mosaic GPU Pipeline"
        A[lower_pipelined_jaxpr_to_module] --> B[GridMapping_analysis]
        B --> C[ResourceEstimator]
        C --> D[ModuleContext]
        D --> E[LoweringRuleContext]
        
        E --> F[primitive_lowering]
        F --> G[FragmentedArray]
        G --> H[WGMMA_operations]
        H --> I[MLIR_output]
    end
    
    subgraph "Memory Management"
        J[SMEM_allocation] --> K[TMEM_allocation]
        K --> L[barrier_management]
        L --> M[async_copies]
    end
    
    subgraph "Specialized Features"
        N[TensorCore_operations] --> O[WGMMA]
        P[Collective_operations] --> Q[cluster_barriers]
        R[Pipeline_execution] --> S[concurrent_steps]
    end
```

### Key Components

The Mosaic GPU backend introduces several specialized abstractions:

- `FragmentedArray`: Represents tensors distributed across GPU threads with specific layouts
- `WGMMA`: Warpgroup matrix multiply-accumulate operations for modern GPUs
- `TensorCore`: Integration with specialized tensor computation units

Sources: [jax/_src/pallas/mosaic_gpu/lowering.py:690-750](), [jax/experimental/mosaic/gpu/fragmented_array.py:1-100](), [jax/experimental/mosaic/gpu/wgmma.py:1-50]()

## Kernel Execution Flow

### Compilation and Execution Pipeline

```mermaid
flowchart TD
    A["User Kernel Function"] --> B[pallas_call]
    B --> C[GridMapping_creation]
    C --> D[BlockMapping_analysis]
    D --> E[backend_selection]
    
    E --> F{Backend Type}
    
    F -->|GPU| G[mosaic_gpu_lowering]
    F -->|TPU| H[mosaic_tpu_lowering]
    F -->|Interpret| I[hlo_interpreter]
    
    G --> J[MLIR_generation]
    H --> K[TPU_MLIR_generation]
    I --> L[JAX_execution]
    
    J --> M[GPU_compilation]
    K --> N[TPU_compilation]
    
    M --> O[GPU_kernel_launch]
    N --> P[TPU_kernel_execution]
    L --> Q[Interpreted_execution]
```

### Resource Management

The compilation pipeline includes sophisticated resource estimation and management:

| Resource Type | Estimation Logic | Files |
|---------------|------------------|-------|
| SMEM | Block size × data type size | [jax/_src/pallas/mosaic_gpu/lowering.py:186-205]() |
| TMEM | Layout-aware column counting | [jax/_src/pallas/mosaic_gpu/lowering.py:305-330]() |
| Barriers | Collective operation analysis | [jax/_src/pallas/mosaic_gpu/lowering.py:267-290]() |

Sources: [jax/_src/pallas/pallas_call.py:77-117](), [jax/_src/pallas/mosaic_gpu/lowering.py:180-350]()

## Integration with JAX Transformations

Pallas kernels integrate with JAX's transformation system through custom transformation rules:

```mermaid
graph TB
    subgraph "JAX Transformations"
        A[jit_transformation] --> B[pallas_call_jit_rule]
        C[grad_transformation] --> D[pallas_call_jvp_rule]
        E[vmap_transformation] --> F[pallas_call_vmap_rule]
        G[pmap_transformation] --> H[pallas_call_pmap_rule]
    end
    
    subgraph "Kernel Adaptation"
        B --> I[GridMapping_adjustment]
        D --> J[autodiff_support]
        F --> K[vectorization_mapping]
        H --> L[parallelization_mapping]
    end
    
    subgraph "Backend Propagation"
        I --> M[backend_specific_adjustments]
        J --> N[gradient_kernel_generation]
        K --> O[vmapped_grid_expansion]
        L --> P[distributed_execution]
    end
```

Sources: [jax/_src/pallas/pallas_call.py:119-200](), [jax/_src/pallas/pallas_call.py:300-400]()

---

# Page: TPU Backend (Mosaic)

# TPU Backend (Mosaic)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/_src/pallas/core.py](jax/_src/pallas/core.py)
- [jax/_src/pallas/mosaic/__init__.py](jax/_src/pallas/mosaic/__init__.py)
- [jax/_src/pallas/mosaic/core.py](jax/_src/pallas/mosaic/core.py)
- [jax/_src/pallas/mosaic/interpret/interpret_pallas_call.py](jax/_src/pallas/mosaic/interpret/interpret_pallas_call.py)
- [jax/_src/pallas/mosaic/lowering.py](jax/_src/pallas/mosaic/lowering.py)
- [jax/_src/pallas/mosaic/pallas_call_registration.py](jax/_src/pallas/mosaic/pallas_call_registration.py)
- [jax/_src/pallas/mosaic/primitives.py](jax/_src/pallas/mosaic/primitives.py)
- [jax/_src/pallas/mosaic_gpu/pallas_call_registration.py](jax/_src/pallas/mosaic_gpu/pallas_call_registration.py)
- [jax/_src/pallas/pallas_call.py](jax/_src/pallas/pallas_call.py)
- [jax/_src/pallas/primitives.py](jax/_src/pallas/primitives.py)
- [jax/_src/pallas/triton/lowering.py](jax/_src/pallas/triton/lowering.py)
- [jax/_src/pallas/triton/pallas_call_registration.py](jax/_src/pallas/triton/pallas_call_registration.py)
- [jax/_src/tpu_custom_call.py](jax/_src/tpu_custom_call.py)
- [jax/experimental/pallas/tpu.py](jax/experimental/pallas/tpu.py)
- [tests/pallas/ops_test.py](tests/pallas/ops_test.py)
- [tests/pallas/pallas_test.py](tests/pallas/pallas_test.py)
- [tests/pallas/tpu_ops_test.py](tests/pallas/tpu_ops_test.py)
- [tests/pallas/tpu_pallas_test.py](tests/pallas/tpu_pallas_test.py)

</details>



## Purpose and Scope

This page documents the Pallas TPU backend, which uses the Mosaic dialect to compile JAX kernels for Google TPU hardware. The Mosaic backend provides low-level control over TPU vector units, memory hierarchies, and DMA operations. 

For general Pallas concepts including kernels, grids, and block specs, see [Pallas Core and API](#6.1). For GPU backends, see [GPU Backend (Triton and Mosaic GPU)](#6.3).

## Architecture Overview

The TPU backend lowers Pallas kernels through a multi-stage pipeline that transforms JAX operations into TPU-specific Mosaic dialect operations, applies layout inference and optimization passes, and generates code for TPU hardware.

**TPU Backend Compilation Pipeline**

```mermaid
graph TB
    A["Pallas Kernel<br/>(Python)"]
    B["Jaxpr IR<br/>(core.Jaxpr)"]
    C["Mosaic Lowering<br/>(lowering.py)"]
    D["Mosaic Dialect IR<br/>(MLIR)"]
    E["Vector Layout<br/>Inference Pass"]
    F["Apply Vector<br/>Layout Pass"]
    G["Canonicalization<br/>Pass"]
    H["TPU Binary"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    
    subgraph "Python Layer"
        A
        B
        C
    end
    
    subgraph "MLIR/Mosaic Layer"
        D
        E
        F
        G
    end
```

Sources: [jax/_src/pallas/mosaic/lowering.py:1-100](), [jax/_src/pallas/mosaic/pallas_call_registration.py:1-50]()

## Memory Hierarchy

TPUs have a distinct memory hierarchy with three primary memory spaces, each with specific access patterns and performance characteristics.

**TPU Memory Spaces**

```mermaid
graph TB
    HBM["HBM<br/>(High-Bandwidth Memory)<br/>Off-chip, Large"]
    VMEM["VMEM<br/>(Vector Memory)<br/>On-chip, 16MB per core"]
    SMEM["SMEM<br/>(Scalar Memory)<br/>On-chip, Small"]
    SEM["SEMAPHORE<br/>(Synchronization)<br/>Special memory"]
    
    CPU["Host/CPU"]
    
    CPU -->|"DMA"| HBM
    HBM -->|"DMA Async"| VMEM
    VMEM -->|"Load/Store"| SMEM
    VMEM -.->|"Sync via"| SEM
    
    VMEM -->|"Vector Ops<br/>MatMul, etc."| VMEM
```

The memory spaces are defined as an enum in the core:

- **ANY**: Backend-determined memory space (maps to VMEM by default)
- **VMEM**: Primary working memory for vector operations, 16MB per TPU core
- **SMEM**: Scalar memory for indices, control flow, and small values
- **HBM**: Off-chip high-bandwidth memory for large arrays
- **SEMAPHORE**: Special memory for synchronization primitives

Sources: [jax/_src/pallas/mosaic/core.py:57-140](), [jax/_src/pallas/mosaic/lowering.py:86-91](), [jaxlib/mosaic/dialect/tpu/tpu.td:161-179]()

## Vector Layout System

The vector layout system describes how multi-dimensional arrays are tiled and distributed across TPU vector registers (vregs). Each vreg is 8×128 elements for 32-bit types.

**Vector Layout Representation**

```mermaid
graph TB
    subgraph "VectorLayout Components"
        BW["bitwidth<br/>(32, 16, 8, etc.)"]
        OFF["offsets<br/>(sublane, lane)"]
        TILE["tiling<br/>(8, 128) for native"]
        IMP["implicit_dim<br/>(kNone, kMinor, kSecondMinor)"]
    end
    
    subgraph "Array in Memory"
        ARR["Logical Array<br/>(M, N)"]
    end
    
    subgraph "Physical Vregs"
        V1["vreg[0,0]"]
        V2["vreg[0,1]"]
        V3["vreg[1,0]"]
        V4["vreg[1,1]"]
    end
    
    ARR -->|"Apply Layout"| BW
    BW --> OFF
    OFF --> TILE
    TILE --> IMP
    IMP --> V1
    IMP --> V2
    IMP --> V3
    IMP --> V4
```

The `VectorLayout` class encodes:
- **Bitwidth**: Element size (affects packing)
- **Offsets**: `(sublane_offset, lane_offset)` - position within the first tile
- **Tiling**: Tile dimensions, typically `(8, 128)` for native 32-bit layout
- **Implicit dimension**: How 1D arrays map to 2D vregs

Key operations:
- `infer_vector_layout.cc`: Infers optimal layouts for operations
- `apply_vector_layout.cc`: Rewrites operations to respect inferred layouts
- Layout changes require explicit relayout operations (sublane/lane shuffles)

Sources: [jaxlib/mosaic/dialect/tpu/layout.h:1-200](), [jaxlib/mosaic/dialect/tpu/layout.cc:1-200](), [jaxlib/mosaic/dialect/tpu/transforms/infer_vector_layout.cc:1-100]()

## Lowering Pipeline

The lowering process transforms Jaxpr to Mosaic dialect through several key functions and data structures.

**Lowering Code Flow**

```mermaid
graph TB
    Entry["lower_jaxpr_to_module<br/>(lowering.py:725)"]
    GridMap["MosaicGridMapping<br/>(lowering.py:434)"]
    FuncOp["lower_jaxpr_to_func<br/>(lowering.py:967)"]
    Rules["lowering_rules dict<br/>(lowering.py:378)"]
    
    LCtx["LoweringContext<br/>(lowering.py:179)"]
    RCtx["LoweringRuleContext<br/>(lowering.py:229)"]
    
    Entry --> GridMap
    GridMap --> LCtx
    LCtx --> FuncOp
    FuncOp --> Rules
    Rules --> RCtx
    
    subgraph "Key Structures"
        LCtx
        RCtx
        GridMap
    end
    
    subgraph "Entry Points"
        Entry
        FuncOp
    end
    
    Prim1["lax.add_p"]
    Prim2["lax.dot_general_p"]
    Prim3["state.get_p"]
    
    Rules -.->|"dispatch"| Prim1
    Rules -.->|"dispatch"| Prim2
    Rules -.->|"dispatch"| Prim3
```

### Key Data Structures

**`LoweringContext`** holds global lowering state:
- `grid_sizes`: Grid dimensions including vmap axes
- `block_shapes`: Block shapes for each operand
- `mesh_context`: Information for distributed execution
- `kernel_type`: TC (TensorCore) or SC (ScalarCore) kernel

**`LoweringRuleContext`** provides per-operation context:
- `avals_in`: Input abstract values
- `avals_out`: Output abstract values  
- `block_shapes`: Block specifications for memory references

**`MosaicGridMapping`** extends `GridMapping` with TPU specifics:
- Maps grid dimensions to memory layouts
- Tracks scalar prefetch operands
- Handles dimension semantics (parallel, arbitrary, etc.)

Sources: [jax/_src/pallas/mosaic/lowering.py:179-250](), [jax/_src/pallas/mosaic/lowering.py:434-620](), [jax/_src/pallas/mosaic/lowering.py:725-965]()

### Primitive Lowering

Each JAX primitive has a lowering rule registered via `register_lowering_rule`:

```mermaid
graph LR
    subgraph "Primitive Registration"
        Reg["register_lowering_rule<br/>(lowering.py:385)"]
        Dict["lowering_rules dict<br/>per kernel_type"]
    end
    
    subgraph "Example Rules"
        Add["_add_lowering_rule"]
        Load["_load_lowering_rule"]
        Store["_store_lowering_rule"]
        Dot["_dot_general_lowering"]
    end
    
    Reg --> Dict
    Dict --> Add
    Dict --> Load
    Dict --> Store
    Dict --> Dot
    
    Add -.->|"emits"| ArithOp["arith.addf"]
    Load -.->|"emits"| LoadOp["tpu.load"]
    Store -.->|"emits"| StoreOp["tpu.store"]
    Dot -.->|"emits"| MatmulOp["tpu.matmul"]
```

Lowering rules emit Mosaic dialect operations:
- Memory operations: `tpu.load`, `tpu.store`, `tpu.strided_load`
- Compute operations: `tpu.matmul`, arithmetic operations
- Data movement: `tpu.rotate`, `tpu.dynamic_rotate`, `tpu.gather`
- Synchronization: `tpu.sem_signal`, `tpu.sem_wait`, `tpu.dma_start`, `tpu.dma_wait`

Sources: [jax/_src/pallas/mosaic/lowering.py:385-399](), [jax/_src/pallas/mosaic/lowering.py:1500-2000]()

## Memory Operations

TPU memory operations bridge the memory hierarchy with specific access patterns and alignment requirements.

**Memory Operation Types**

| Operation | Memory Spaces | Description | Alignment |
|-----------|---------------|-------------|-----------|
| `tpu.load` | HBM/SMEM → VMEM | Load with sublane masking | Tile-aligned |
| `tpu.store` | VMEM → HBM/SMEM | Store with sublane masking | Tile-aligned |
| `tpu.vector_load` | Any → VMEM | Load with strides and masks | Element-aligned |
| `tpu.vector_store` | VMEM → Any | Store with strides and masks | Element-aligned |
| `tpu.dma_start` | HBM ↔ VMEM | Async DMA transfer | Block-aligned |
| `tpu.dma_wait` | - | Wait for DMA completion | - |

### Block Alignment Requirements

The TPU backend enforces strict alignment rules checked in `_check_block_mappings`:

For 2D+ blocks in VMEM:
- Last dimension: Multiple of 128 or equal to array dimension
- Second-to-last dimension: Multiple of 8 or equal to array dimension

For 1D blocks in VMEM:
- Dimension: Multiple of `128 * packing` or equal to array dimension
- Packing = `32 / bitwidth`

Sources: [jax/_src/pallas/mosaic/lowering.py:622-723](), [jaxlib/mosaic/dialect/tpu/tpu.td:254-356]()

## DMA and Synchronization

TPUs support asynchronous DMA operations with semaphore-based synchronization for pipelining memory transfers with computation.

**DMA and Semaphore Flow**

```mermaid
sequenceDiagram
    participant Compute as Compute Core
    participant VMEM as VMEM Buffer
    participant DMA as DMA Engine
    participant HBM as HBM Memory
    participant Sem as DMA Semaphore
    
    Compute->>DMA: tpu.dma_start(src, dst, sem)
    DMA->>HBM: Begin async transfer
    Compute->>Compute: Continue other work
    DMA->>VMEM: Transfer data
    DMA->>Sem: Signal completion
    Compute->>Sem: tpu.dma_wait(sem)
    Sem-->>Compute: Wait until ready
    Compute->>VMEM: Use transferred data
```

### Semaphore Types

**DMA Semaphores** (`tpu.dma_semaphore`):
- Track DMA operation completion
- Operations: `tpu.dma_start`, `tpu.dma_wait`
- Automatically managed by DMA hardware

**Regular Semaphores** (`tpu.semaphore`):
- General-purpose synchronization
- Operations: `tpu.sem_signal`, `tpu.sem_wait`
- Manually controlled counters

**Barrier Semaphores** (`tpu.barrier_semaphore`):
- Multi-core synchronization
- Used with collective operations

Sources: [jax/_src/pallas/mosaic/core.py:75-124](), [jax/_src/pallas/mosaic/primitives.py:200-400](), [jaxlib/mosaic/dialect/tpu/tpu.td:81-84]()

## Compiler Passes

The Mosaic backend applies several critical MLIR passes to optimize and prepare code for TPU execution.

**Compiler Pass Pipeline**

```mermaid
graph TB
    Input["Mosaic Dialect IR"]
    
    Infer["InferVectorLayoutPass<br/>(infer_vector_layout.cc)"]
    Apply["ApplyVectorLayoutPass<br/>(apply_vector_layout.cc)"]
    Canon["CanonicalizeMosaicPass<br/>(canonicalize_mosaic.cc)"]
    MemRef["InferMemRefLayoutPass<br/>(infer_memref_layout.cc)"]
    
    Output["Optimized IR"]
    
    Input --> Infer
    Infer --> Apply
    Apply --> Canon
    Canon --> MemRef
    MemRef --> Output
    
    Infer -.->|"Attaches"| Layouts["in_layout and<br/>out_layout attributes"]
    Apply -.->|"Inserts"| Relayout["Relayout operations<br/>(rotate, gather)"]
```

### InferVectorLayoutPass

Determines optimal vector layouts for all operations based on:
- Native tiling preferences (8×128 for 32-bit)
- Operation requirements (e.g., matmul needs specific layouts)
- Data dependencies between operations

Attaches `in_layout` and `out_layout` attributes to every operation.

Sources: [jaxlib/mosaic/dialect/tpu/transforms/infer_vector_layout.cc:1-500]()

### ApplyVectorLayoutPass

Rewrites operations to conform to inferred layouts:
- Inserts sublane/lane rotations for layout changes
- Converts logical operations to physical vreg manipulations
- Implements complex operations (transpose, broadcast) using layout-aware primitives

For example, a simple element-wise operation may require relayout if inputs have incompatible layouts.

Sources: [jaxlib/mosaic/dialect/tpu/transforms/apply_vector_layout.cc:1-500]()

### CanonicalizeMosaicPass

Optimizes and simplifies Mosaic dialect:
- Folds constants
- Eliminates redundant operations
- Applies algebraic simplifications
- Combines adjacent memory operations

Sources: [jaxlib/mosaic/dialect/tpu/transforms/canonicalize_mosaic.cc:1-200]()

### InferMemRefLayoutPass

Determines physical memory layouts (tiling, packing) for memrefs based on:
- Access patterns
- Data types
- Memory space
- Hardware generation

Annotates memrefs with `TiledLayoutAttr` specifying tile structure.

Sources: [jaxlib/mosaic/dialect/tpu/transforms/infer_memref_layout.h:1-100](), [jaxlib/mosaic/dialect/tpu/transforms/infer_memref_layout.cc:1-300]()

## TPU-Specific Operations

The Mosaic dialect provides TPU-specific operations beyond standard MLIR operations.

### Matrix Multiplication

**`tpu.matmul`**: Hardware-accelerated matrix multiplication
- Uses TPU MXU (Matrix Multiply Unit)
- Supports various precisions (BF16, FP32)
- Layout requirements: LHS and RHS must have compatible vector layouts
- Accumulates into result with optional initialization

```
tpu.matmul %lhs, %rhs, %acc {precision = #tpu.contract_precision<bf16>}
```

Sources: [jaxlib/mosaic/dialect/tpu/tpu.td:600-650]()

### Data Movement

**`tpu.rotate`**: Static rotation along sublane or lane dimension
```
tpu.rotate %input, %amount, %dimension
```

**`tpu.dynamic_rotate`**: Dynamic rotation with runtime-computed amount
```
tpu.dynamic_rotate %input, %indices, %dimension
```

**`tpu.gather`**: Gather elements using static indices
```
tpu.gather %input, %indices, %dimension
```

**`tpu.dynamic_gather`**: Gather with runtime-computed indices
```
tpu.dynamic_gather %input, %indices, %dimension
```

Sources: [jaxlib/mosaic/dialect/tpu/tpu.td:430-500]()

### Collective Operations

**`tpu.all_reduce`**: Reduction across multiple cores
```
tpu.all_reduce %input {dim = 0 : i64, kind = #tpu.reduction_kind<sum>}
```

Supported reduction kinds: sum, max, min, arg_max, arg_min

Sources: [jaxlib/mosaic/dialect/tpu/tpu.td:204-211]()

## Pipeline Mode

Pallas TPU kernels support pipelined execution with buffering to overlap computation and memory transfers.

**Pipeline Modes**:
- **Synchronous** (`pl.Buffered(1)`): Single buffering, no overlap
- **Double-buffered** (`pl.Buffered(2)`): Double buffering, overlaps transfers with compute

The pipeline mode is specified per BlockSpec and controls:
- Number of VMEM buffers allocated
- When DMA operations are issued
- Synchronization points

Example from window parameters:
```python
pl.BlockSpec(block_shape, lambda i: i, pipeline_mode=pl.Buffered(2))
```

Sources: [jax/_src/pallas/mosaic/lowering.py:828-890](), [jax/_src/pallas/core.py:135-148]()

## Dimension Semantics

Grid dimensions can have semantic annotations affecting code generation:

| Semantic | Meaning | Example Use |
|----------|---------|-------------|
| `parallel` | Independent iterations, can run concurrently | Data parallelism |
| `core_parallel` | Parallel across TPU cores | Multi-core kernels |
| `subcore_parallel` | Parallel across subcores | SC kernels |
| `arbitrary` | No assumptions, sequential | Loop-carried dependencies |

Specified via `dimension_semantics` parameter to `pallas_call` or through `GridSpec`.

Sources: [jax/_src/pallas/mosaic/core.py:49-54](), [jax/_src/pallas/mosaic/lowering.py:425-431](), [jaxlib/mosaic/dialect/tpu/tpu.td:85-99]()

## Error Handling

The Mosaic backend provides error handling through the error_handling module:

- **Checkify integration**: Supports JAX checkify for runtime assertions
- **Trace operations**: `tpu.trace` for debugging values
- **Bounds checking**: Automatic or manual memory access validation

Sources: [jax/_src/pallas/mosaic/error_handling.py:1-100]()

---

# Page: GPU Backend (Triton and Mosaic GPU)

# GPU Backend (Triton and Mosaic GPU)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/jax.experimental.pallas.mosaic_gpu.rst](docs/jax.experimental.pallas.mosaic_gpu.rst)
- [jax/_src/pallas/mosaic_gpu/BUILD](jax/_src/pallas/mosaic_gpu/BUILD)
- [jax/_src/pallas/mosaic_gpu/core.py](jax/_src/pallas/mosaic_gpu/core.py)
- [jax/_src/pallas/mosaic_gpu/lowering.py](jax/_src/pallas/mosaic_gpu/lowering.py)
- [jax/_src/pallas/mosaic_gpu/pipeline.py](jax/_src/pallas/mosaic_gpu/pipeline.py)
- [jax/_src/pallas/mosaic_gpu/primitives.py](jax/_src/pallas/mosaic_gpu/primitives.py)
- [jax/experimental/mosaic/gpu/__init__.py](jax/experimental/mosaic/gpu/__init__.py)
- [jax/experimental/mosaic/gpu/core.py](jax/experimental/mosaic/gpu/core.py)
- [jax/experimental/mosaic/gpu/dialect_lowering.py](jax/experimental/mosaic/gpu/dialect_lowering.py)
- [jax/experimental/mosaic/gpu/examples/matmul_blackwell.py](jax/experimental/mosaic/gpu/examples/matmul_blackwell.py)
- [jax/experimental/mosaic/gpu/fragmented_array.py](jax/experimental/mosaic/gpu/fragmented_array.py)
- [jax/experimental/mosaic/gpu/launch_context.py](jax/experimental/mosaic/gpu/launch_context.py)
- [jax/experimental/mosaic/gpu/mma_utils.py](jax/experimental/mosaic/gpu/mma_utils.py)
- [jax/experimental/mosaic/gpu/tcgen05.py](jax/experimental/mosaic/gpu/tcgen05.py)
- [jax/experimental/mosaic/gpu/utils.py](jax/experimental/mosaic/gpu/utils.py)
- [jax/experimental/mosaic/gpu/wgmma.py](jax/experimental/mosaic/gpu/wgmma.py)
- [jax/experimental/pallas/mosaic_gpu.py](jax/experimental/pallas/mosaic_gpu.py)
- [jax/experimental/pallas/ops/gpu/attention_mgpu.py](jax/experimental/pallas/ops/gpu/attention_mgpu.py)
- [tests/mosaic/gpu_test.py](tests/mosaic/gpu_test.py)
- [tests/pallas/mgpu_attention_test.py](tests/pallas/mgpu_attention_test.py)
- [tests/pallas/mosaic_gpu_test.py](tests/pallas/mosaic_gpu_test.py)

</details>



## Purpose and Scope

This page documents JAX's GPU backends for Pallas, which enable custom kernel programming on NVIDIA GPUs. JAX provides two distinct GPU backends:

1. **Triton Backend**: A simpler backend using the Triton compiler, suitable for general CUDA programming
2. **Mosaic GPU Backend**: An advanced backend with direct control over GPU hardware features like WGMMA, TMA, and tensor memory

For general Pallas concepts and the core API, see [Pallas Core and API](#6.1). For TPU-specific backends, see [TPU Backend (Mosaic)](#6.2).

Sources: [jax/_src/pallas/triton/lowering.py:1-62](), [jax/_src/pallas/mosaic_gpu/lowering.py:1-90]()

---

## Architecture Overview

The GPU backends translate Pallas kernels into executable GPU code through distinct compilation paths:

**High-Level Compilation Flow**

```mermaid
graph TB
    subgraph UserAPI["User API"]
        PallasCall["pl.pallas_call()"]
        KernelFunc["User Kernel Function"]
        CompilerParams["CompilerParams"]
    end
    
    subgraph CoreProcessing["Core Processing"]
        PallasPrim["pallas_call_p primitive"]
        GridMapping["GridMapping"]
        BlockMapping["BlockMapping"]
        Jaxpr["Jaxpr IR"]
    end
    
    subgraph BackendSelection["Backend Selection"]
        BackendSwitch["Backend Router"]
    end
    
    subgraph TritonPath["Triton Backend"]
        TritonLower["triton/lowering.py<br/>lower_jaxpr_to_triton_module()"]
        TritonIR["Triton IR"]
        TritonCompiler["Triton Compiler"]
    end
    
    subgraph MosaicPath["Mosaic GPU Backend"]
        MosaicLower["mosaic_gpu/lowering.py<br/>lower_jaxpr_to_mosaic_gpu()"]
        ResourceEst["_estimate_resources()"]
        ModuleContext["ModuleContext"]
        LaunchContext["LaunchContext"]
        LowerRules["Lowering Rules"]
        MLIRModule["MLIR Module"]
        DialectLower["dialect_lowering.py<br/>lower_mgpu_dialect()"]
        LayoutInfer["layout_inference.py<br/>infer_layout()"]
    end
    
    subgraph Output["Output"]
        PTXCode["PTX/CUBIN Code"]
        Executable["GPU Executable"]
    end
    
    PallasCall --> PallasPrim
    KernelFunc --> PallasPrim
    CompilerParams --> PallasPrim
    PallasPrim --> Jaxpr
    PallasPrim --> GridMapping
    PallasPrim --> BlockMapping
    
    Jaxpr --> BackendSwitch
    CompilerParams --> BackendSwitch
    
    BackendSwitch -->|"BACKEND='triton'"| TritonLower
    BackendSwitch -->|"BACKEND='mosaic_gpu'"| MosaicLower
    
    TritonLower --> TritonIR
    TritonIR --> TritonCompiler
    TritonCompiler --> PTXCode
    
    Jaxpr --> MosaicLower
    MosaicLower --> ResourceEst
    ResourceEst --> ModuleContext
    ModuleContext --> LaunchContext
    LaunchContext --> LowerRules
    LowerRules --> MLIRModule
    MLIRModule --> LayoutInfer
    MLIRModule --> DialectLower
    DialectLower --> PTXCode
    
    PTXCode --> Executable
```

**Backend Selection via CompilerParams**

The backend is chosen by setting the `BACKEND` class variable in `CompilerParams`:

| Backend | CompilerParams Class | Hardware Target | Primary Use Case |
|---------|---------------------|-----------------|------------------|
| Triton | `pallas_core.CompilerParams(BACKEND="triton")` | General CUDA GPUs | Simpler API, general kernels |
| Mosaic GPU | `mosaic_gpu.CompilerParams(BACKEND="mosaic_gpu")` | Hopper (SM90+) / Blackwell (SM100+) | Advanced features, hardware control |

The Mosaic GPU backend requires `lowering_semantics` specification:

```python
mosaic_gpu.CompilerParams(
    BACKEND="mosaic_gpu",
    lowering_semantics=mgpu.LoweringSemantics.Lane,  # or .Warpgroup
    approx_math=False,
    dimension_semantics=["parallel", "sequential"],
    max_concurrent_steps=1,
)
```

Sources: [jax/_src/pallas/mosaic_gpu/core.py:78-134](), [jax/_src/pallas/mosaic_gpu/lowering.py:15-90](), [jax/experimental/mosaic/gpu/core.py:159-169]()

---

## Triton Backend

### Overview

The Triton backend provides a straightforward path to GPU kernel execution using the Triton compiler infrastructure. It converts JAX primitives to Triton IR operations.

```mermaid
graph LR
    subgraph "Lowering Pipeline"
        Jaxpr["JAX Jaxpr"]
        LowerCtx["ModuleContext<br/>grid_mapping<br/>program_ids<br/>platform"]
        Rules["triton_lowering_rules"]
        TritonOps["Triton Operations<br/>tt_dialect.*"]
        Module["ir.Module<br/>with Triton dialect"]
    end
    
    Jaxpr --> LowerCtx
    LowerCtx --> Rules
    Rules --> TritonOps
    TritonOps --> Module
```

### Key Components

**ModuleContext** [jax/_src/pallas/triton/lowering.py:76-82]()

```python
@dataclasses.dataclass
class ModuleContext:
  name: str
  grid_mapping: GridMapping
  program_ids: Sequence[ir.Value]
  traceback_caches: mlir.TracebackCaches
  platform: str
```

Holds state during lowering, including grid configuration and program ID values.

**Lowering Rules** [jax/_src/pallas/triton/lowering.py:207-214]()

Lowering rules map JAX primitives to Triton operations. Register via:

```python
@register_lowering(primitive)
def lowering_rule(ctx: LoweringRuleContext, *args, **params):
    # Convert to Triton IR
```

**Grid Processing** [jax/_src/pallas/triton/lowering.py:217-276]()

The function `_process_grid_to_3d_grid()` transforms multi-dimensional Pallas grids into 3D CUDA grids, handling CUDA's dimension limits (Y and Z must be < 2^16).

### Limitations

- Dynamic grid bounds not supported [jax/_src/pallas/triton/lowering.py:308-311]()
- Scalar prefetch not implemented [jax/_src/pallas/triton/lowering.py:312-315]()
- Scratch memory not implemented [jax/_src/pallas/triton/lowering.py:316-319]()
- Tensor sizes must be powers of 2 [jax/_src/pallas/triton/lowering.py:286-299]()

Sources: [jax/_src/pallas/triton/lowering.py:75-320](), [jax/_src/pallas/triton/pallas_call_registration.py:1-50]()

---

## Mosaic GPU Backend

### Core Architecture

Mosaic GPU provides low-level control over modern GPU features, particularly for Hopper (SM90) and Blackwell (SM100) architectures.

```mermaid
graph TB
    subgraph "Memory Hierarchy"
        GMEM["GMEM<br/>Global Memory"]
        SMEM["SMEM<br/>Shared Memory<br/>Swizzled layouts"]
        TMEM["TMEM<br/>Tensor Memory<br/>(Blackwell only)"]
        REGS["REGS<br/>Register File<br/>FragmentedArray"]
    end
    
    subgraph "Core Abstractions"
        CompilerParams["CompilerParams<br/>lowering_semantics<br/>dimension_semantics<br/>max_concurrent_steps"]
        MemorySpace["MemorySpace enum<br/>GMEM/SMEM/TMEM/REGS"]
        AbstractRef["AbstractRef<br/>memory_space<br/>layout"]
        AbstractRefUnion["AbstractRefUnion<br/>TMEM multi-view"]
    end
    
    subgraph "Layout System"
        SomeLayout["SomeLayout protocol"]
        WGMMALayout["Layout.WGMMA<br/>64x8 tiles"]
        TCGen05Layout["Layout.TCGEN05<br/>Blackwell MMA"]
        CustomLayout["Layout.CUSTOM"]
    end
    
    subgraph "Hardware Operations"
        WGMMA["WGMMA<br/>Warpgroup MMA"]
        TMA["TMA<br/>Tensor Memory Accelerator"]
        ClusterOps["Cluster Operations<br/>Multicast/Reduce"]
    end
    
    CompilerParams --> MemorySpace
    AbstractRef --> MemorySpace
    AbstractRef --> SomeLayout
    AbstractRefUnion --> TMEM
    
    SomeLayout --> WGMMALayout
    SomeLayout --> TCGen05Layout
    SomeLayout --> CustomLayout
    
    GMEM --> TMA
    TMA --> SMEM
    SMEM --> WGMMA
    WGMMA --> REGS
    REGS --> TMEM
    
    ClusterOps --> SMEM
```

### Memory Spaces

**MemorySpace Enum** [jax/_src/pallas/mosaic_gpu/core.py:130-143]()

| Memory Space | Description | Alignment |
|--------------|-------------|-----------|
| `GMEM` | Global memory (HBM) | N/A |
| `SMEM` | Shared memory per block | 1024 bytes |
| `TMEM` | Tensor memory (Blackwell) | 4 columns |
| `REGS` | Register file | N/A |

**SMEM Alignment** [jax/_src/pallas/mosaic_gpu/core.py:60-61]()

All SMEM allocations are aligned to 1024 bytes to ensure compatibility with TMA and WGMMA operations.

**TMEM Specifics** [jax/_src/pallas/mosaic_gpu/core.py:136-137]()

- Available only on Blackwell (SM100+)
- Fixed dimensions: 128 rows × up to 512 columns
- Column alignment: 4 columns (8 bytes)
- Accessed via `AbstractRefUnion` for multiple view types

Sources: [jax/_src/pallas/mosaic_gpu/core.py:130-143](), [jax/_src/pallas/mosaic_gpu/core.py:56-62]()

### Lowering Semantics

**LoweringSemantics** [jax/experimental/mosaic/gpu/core.py]()

Mosaic GPU supports two lowering modes:

```mermaid
graph LR
    subgraph "Lane Semantics"
        LaneCode["Each lane executes<br/>independently"]
        LaneFragmented["FragmentedArray<br/>in registers"]
        LaneBarriers["Manual barriers<br/>required"]
    end
    
    subgraph "Warpgroup Semantics"
        WGCode["Warpgroup collective<br/>operations"]
        WGDialect["Dialect operations<br/>mgpu.dialect.*"]
        WGAutoBarrier["Automatic barriers"]
    end
    
    CompParams["CompilerParams<br/>lowering_semantics"]
    CompParams -->|"Lane"| LaneCode
    CompParams -->|"Warpgroup"| WGCode
    
    LaneCode --> LaneFragmented
    LaneFragmented --> LaneBarriers
    
    WGCode --> WGDialect
    WGDialect --> WGAutoBarrier
```

**Lane Semantics** [jax/_src/pallas/mosaic_gpu/lowering.py:428-436]()

- Each thread lane operates independently
- Uses `FragmentedArray` for register layouts
- Requires explicit synchronization via barriers
- Direct NVVM/NVPTX operations

**Warpgroup Semantics** [jax/_src/pallas/mosaic_gpu/lowering.py]()

- Operations are warpgroup-collective
- Uses high-level `mgpu.dialect` operations
- Automatic barrier insertion
- Simpler programming model

Sources: [jax/_src/pallas/mosaic_gpu/core.py:117](), [jax/_src/pallas/mosaic_gpu/lowering.py:417-436]()

### Layout System and FragmentedArray

#### FragmentedArray Architecture

The `FragmentedArray` class is the core abstraction for managing register-allocated data in Mosaic GPU. It represents arrays distributed across GPU threads with specific layouts optimized for hardware operations.

**FragmentedArray Components**

```mermaid
graph TB
    subgraph FragmentedArrayClass["FragmentedArray Class"]
        Registers["_registers: np.ndarray<br/>Array of ir.Value (MLIR SSA values)"]
        Layout["_layout: FragmentedLayout<br/>Distribution specification"]
        IsSigned["_is_signed: bool | None<br/>Integer signedness"]
    end
    
    subgraph FragmentedLayout["FragmentedLayout (Protocol)"]
        TiledLayout["TiledLayout<br/>Warpgroup distribution"]
        WGSplatFragLayout["WGSplatFragLayout<br/>Replicated across warpgroup"]
        WGStridedFragLayout["WGStridedFragLayout<br/>Strided distribution"]
    end
    
    subgraph TiledLayoutComponents["TiledLayout Details"]
        Tiling["tiling: Tiling<br/>Multi-level tile sizes"]
        WarpDims["warp_dims: tuple[int|Replicated]<br/>Warp partitioning"]
        LaneDims["lane_dims: tuple[int|Replicated]<br/>Lane partitioning"]
        VectorDim["vector_dim: int<br/>SIMD vector dimension"]
    end
    
    subgraph Operations["Key Operations"]
        LoadTiled["load_tiled(ref, swizzle)<br/>Load from swizzled SMEM"]
        StoreTiled["store_tiled(ref, swizzle)<br/>Store to swizzled SMEM"]
        ToLayout["to_layout(new_layout)<br/>Transform layout"]
        Astype["astype(dtype, is_signed)<br/>Type conversion"]
        Foreach["foreach(fn)<br/>Element-wise operation"]
    end
    
    FragmentedArrayClass --> Layout
    Layout --> TiledLayout
    Layout --> WGSplatFragLayout
    Layout --> WGStridedFragLayout
    
    TiledLayout --> Tiling
    TiledLayout --> WarpDims
    TiledLayout --> LaneDims
    TiledLayout --> VectorDim
    
    FragmentedArrayClass --> LoadTiled
    FragmentedArrayClass --> StoreTiled
    FragmentedArrayClass --> ToLayout
    FragmentedArrayClass --> Astype
    FragmentedArrayClass --> Foreach
```

#### TiledLayout: Thread-Level Data Distribution

A `TiledLayout` describes how logical array elements map to physical registers across a warpgroup (128 threads). The key insight is that data is hierarchically partitioned:

**Tiling Hierarchy Example**

For `WGMMA_LAYOUT` with tiling `(64,8)(16,8)(8,8)(1,2)` applied to a 128×128 array:

| Stage | Operation | Result Shape | Description |
|-------|-----------|--------------|-------------|
| 0 | Original | `(128, 128)` | Logical array |
| 1 | Tile `(64, 8)` | `(2, 16, 64, 8)` | Split into 2×16 tiles of 64×8 |
| 2 | Tile `(16, 8)` | `(2, 16, 4, 1, 16, 8)` | Further subdivide |
| 3 | Tile `(8, 8)` | `(2, 16, 4, 1, 2, 1, 8, 8)` | Continue subdivision |
| 4 | Tile `(1, 2)` | `(2, 16, 4, 1, 2, 1, 8, 4, 1, 2)` | Final tiled shape |

**Thread Partitioning**

After tiling, dimensions are assigned to thread hierarchy:

```python
# WGMMA_LAYOUT specification
TiledLayout(
    tiling=(64, 8)(16, 8)(8, 8)(1, 2),
    warp_dims=(-8,),        # Dim 8 from end → size 4 → 4 warps
    lane_dims=(-4, -3),     # Dims 4,3 from end → sizes 8,4 → 32 lanes
    vector_dim=-1           # Dim 1 from end → size 2 → 2-elem vector
)
```

The partitioning means:
- Dimension -8 (size 4) is split across 4 warps in a warpgroup
- Dimensions -4 and -3 (sizes 8×4=32) are split across 32 lanes per warp
- Dimension -1 (size 2) becomes a 2-element SIMD vector in each register

**Registers Shape Calculation**

The `registers_shape()` method computes per-thread register allocation:

```python
# For a 128×128 array with WGMMA_LAYOUT
registers_shape = layout.registers_shape((128, 128))
# Returns: (2, 16, 1, 1, 2, 1, 8, 1, 1, 1)
#           ^   ^   ^  ^  ^  ^  ^  ^  ^  ^
#           |   |   |  |  |  |  |  |  |  +-- vector_dim: set to 1 (2 elems in vector)
#           |   |   |  |  |  |  |  +-- lane_dims[1]: set to 1 (split across lanes)
#           |   |   |  |  |  |  +-- lane_dims[0]: set to 1 (split across lanes)
#           |   |   |  |  |  +-- warp_dims[0]: set to 1 (split across warps)
#           |   |   |  +-- remaining tiling dimensions
#           +-- major dimensions (not partitioned)
```

Sources: [jax/experimental/mosaic/gpu/fragmented_array.py:519-620](), [jax/experimental/mosaic/gpu/fragmented_array.py:287-473]()

#### FragmentedArray Operations

**Core API Methods**

The `FragmentedArray` class provides methods for creating, loading, storing, and transforming register-allocated arrays:

| Method | Signature | Purpose | Collective? |
|--------|-----------|---------|-------------|
| `splat()` | `splat(value, shape, layout, is_signed)` | Create constant-filled array | No |
| `load_strided()` | `load_strided(ref, is_signed)` | Load from contiguous memory | No |
| `load_tiled()` | `load_tiled(ref, swizzle, is_signed, layout)` | Load from swizzled SMEM | Yes (warpgroup) |
| `store_untiled()` | `store_untiled(ref, optimized)` | Store to contiguous memory | No |
| `store_tiled()` | `store_tiled(ref, swizzle, tiling_rank)` | Store to swizzled SMEM | Yes (warpgroup) |
| `to_layout()` | `to_layout(new_layout)` | Transform data layout | Depends on layout |
| `astype()` | `astype(dtype, is_signed)` | Type conversion | No |
| `foreach()` | `foreach(fn, create_array)` | Element-wise operation | No |
| `reshape()` | `reshape(shape)` | Reshape array | No |
| `broadcast_in_dim()` | `broadcast_in_dim(shape, dims, layout)` | Broadcast to shape | No |

**Layout Transformations**

The `to_layout()` method handles conversions between different FragmentedLayout types. Performance characteristics:

| From Layout | To Layout | Cost | Method |
|-------------|-----------|------|--------|
| `WGMMA_LAYOUT` | `WGMMA_LAYOUT_UPCAST_2X` | Zero-cost | Register reinterpretation |
| `WGMMA_LAYOUT_UPCAST_2X` | `WGMMA_LAYOUT_UPCAST_4X` | Zero-cost | Register reinterpretation |
| `WGMMA_LAYOUT` | `TCGEN05_LAYOUT` | Medium | Register reshuffling |
| `WGMMA_LAYOUT` | `WG_SPLAT` | High | Warpgroup reduction |
| `TCGEN05_LAYOUT` | `WGMMA_LAYOUT` | Medium | Register reshuffling |

**Swizzled Memory Operations**

Loading and storing with tiled layouts requires matching swizzle patterns:

```python
# Loading from swizzled SMEM
fa_array = fa.FragmentedArray.load_tiled(
    smem_ref,              # memref with swizzle pattern
    swizzle=128,           # Swizzle in bytes (16, 32, 64, or 128)
    is_signed=False,       # Integer signedness
    layout=fa.WGMMA_LAYOUT # Target layout
)

# Storing to swizzled SMEM
fa_array.store_tiled(
    smem_ref,              # Destination with matching swizzle
    swizzle=128,           # Must match SMEM allocation
    tiling_rank=None       # Optional: specify rank for partial tiling
)
```

**Swizzle Pattern Requirements**

The swizzle parameter must be consistent with the SMEM allocation's tiling:

```python
# Allocate SMEM with transforms
smem_ref = plgpu.SMEM(
    shape=(128, 128),
    dtype=jnp.float16,
    transforms=(
        plgpu.TilingTransform((8, 64)),  # 64 elems × 2 bytes = 128 bytes
        plgpu.SwizzleTransform(128),     # Swizzle = 128 bytes
    )
)
```

Common swizzle values for 2-byte elements (fp16/bf16):
- 128 bytes → 64 elements wide
- 64 bytes → 32 elements wide  
- 32 bytes → 16 elements wide

Sources: [jax/experimental/mosaic/gpu/fragmented_array.py:628-650](), [jax/experimental/mosaic/gpu/fragmented_array.py:731-800](), [jax/experimental/mosaic/gpu/fragmented_array.py:875-945](), [jax/experimental/mosaic/gpu/fragmented_array.py:1040-1120]()

#### Predefined Layouts

| Layout Constant | Tiling | Warp Dims | Lane Dims | Vector Dim | Use Case |
|-----------------|--------|-----------|-----------|------------|----------|
| `WGMMA_LAYOUT` | (64,8)(16,8)(8,8)(1,2) | (-8,) | (-4,-3) | -1 | WGMMA results |
| `WGMMA_LAYOUT_8BIT` | (64,16)(16,16)(8,8)(1,2) | (-8,) | (-4,-3) | -1 | 8-bit WGMMA |
| `WGMMA_LAYOUT_UPCAST_2X` | Same tiling | Same | Same | -1 | 4-bit → 8-bit cast |
| `WGMMA_LAYOUT_UPCAST_4X` | Same tiling | Same | Same | -1 | 4-bit → 16-bit cast |
| `TCGEN05_LAYOUT` | (128,8)(8,8)(1,2) | (-5,-6) | (-4,-3) | -1 | Blackwell MMA |
| `TCGEN05_TRANSPOSED_LAYOUT` | (128,8)(8,8)(2,1) | (-5,-6) | (-4,-3) | -1 | Transposed result |

#### Load and Store Operations

**Loading from Swizzled SMEM** [jax/experimental/mosaic/gpu/fragmented_array.py:731-800]()

```python
fa.FragmentedArray.load_tiled(
    smem_ref,              # ir.Value (memref to SMEM)
    swizzle=128,           # Swizzle pattern in bytes
    is_signed=False,       # Signedness for integer types
    layout=fa.WGMMA_LAYOUT # Target layout
)
```

The swizzle parameter must match the SMEM allocation's swizzle pattern. Common values:
- 128 bytes: For 64×8 tiles with 16-bit elements
- 64 bytes: For smaller tiles
- 32 bytes: For 8-bit elements

**Storing to Swizzled SMEM** [jax/experimental/mosaic/gpu/fragmented_array.py:875-945]()

```python
fragmented_array.store_tiled(
    smem_ref,     # Destination SMEM reference
    swizzle=128   # Must match SMEM swizzle
)
```

Stores are collective operations within a warpgroup. All 128 threads must participate.

Sources: [jax/experimental/mosaic/gpu/fragmented_array.py:293-342](), [jax/experimental/mosaic/gpu/fragmented_array.py:519-650](), [jax/experimental/mosaic/gpu/fragmented_array.py:731-945](), [jax/experimental/mosaic/gpu/fragmented_array.py:1040-1280]()

### Advanced Features

**TMA (Tensor Memory Accelerator)** [jax/_src/pallas/mosaic_gpu/primitives.py:136-432]()

#### TMA Overview

The Tensor Memory Accelerator provides hardware-accelerated asynchronous copies between global memory (GMEM) and shared memory (SMEM) on Hopper GPUs:

```mermaid
graph TB
    subgraph "TMA Copy Operations"
        GMEMRead["GMEM Source<br/>Can be remote"]
        TMAEngine["TMA Hardware<br/>Async copy engine"]
        SMEMDst["SMEM Destination<br/>Swizzled layout"]
        SMEMSrc["SMEM Source<br/>Committed data"]
        GMEMWrite["GMEM Destination<br/>Can be remote"]
    end
    
    subgraph "Synchronization"
        Barrier["Barrier<br/>plgpu.Barrier()"]
        Arrive["barrier_arrive()"]
        Wait["barrier_wait()"]
    end
    
    GMEMRead --> TMAEngine
    TMAEngine --> SMEMDst
    SMEMDst --> Barrier
    Barrier --> Arrive
    Arrive --> Wait
    
    SMEMSrc --> TMAEngine
    TMAEngine --> GMEMWrite
```

#### GMEM to SMEM Copies

**copy_gmem_to_smem() Function** [jax/_src/pallas/mosaic_gpu/primitives.py:654-721]()

```python
plgpu.copy_gmem_to_smem(
    src,                    # GMEM reference (possibly indexed)
    dst,                    # SMEM reference (possibly indexed)
    barrier,                # Barrier for synchronization
    *,
    collective_axes=None   # For TMA multicast
)
```

**Execution Model**:
1. TMA engine initiates async copy in background
2. Copy progresses independently of threads
3. Must call `plgpu.barrier_wait(barrier)` before accessing destination

**Multicast TMA** [jax/_src/pallas/mosaic_gpu/primitives.py:866-928]()

When `collective_axes` is specified, TMA multicasts data to multiple SMs in a cluster:

```python
plgpu.copy_gmem_to_smem(
    x_ref,
    smem_ref,
    barrier_ref,
    collective_axes="cluster"  # Broadcast to all cluster members
)
```

All cluster members receive the same data simultaneously.

#### SMEM to GMEM Copies

**copy_smem_to_gmem() Function** [jax/_src/pallas/mosaic_gpu/primitives.py:381-432]()

```python
plgpu.copy_smem_to_gmem(
    src,                      # SMEM reference
    dst,                      # GMEM reference
    predicate=None,           # Optional condition
    *,
    commit_group=True,        # Commit to wait group
    reduction_op=None         # Optional atomic reduction
)
```

**Commit Groups** [jax/_src/pallas/mosaic_gpu/primitives.py:397-405]()

Copies can be grouped for joint synchronization:

```python
# Start multiple async stores
plgpu.copy_smem_to_gmem(src1, dst1, commit_group=False)
plgpu.copy_smem_to_gmem(src2, dst2, commit_group=False)
plgpu.copy_smem_to_gmem(src3, dst3, commit_group=True)  # Commit all

# Wait for entire group
plgpu.wait_smem_to_gmem(0)
```

**Atomic Reductions** [jax/_src/pallas/mosaic_gpu/primitives.py:388-392]()

TMA supports atomic reduction operations when storing to GMEM:

```python
plgpu.copy_smem_to_gmem(
    src_ref,
    dst_ref,
    reduction_op="add"  # Atomically add to destination
)
```

Supported operations: `"add"`, `"min"`, `"max"`, `"inc"`, `"dec"`, `"and"`, `"or"`, `"xor"`

#### Barrier Operations

**Barrier Types** [jax/_src/pallas/mosaic_gpu/primitives.py:933-1010]()

```python
# Regular barrier: Single-block synchronization
barrier = plgpu.Barrier(num_arrivals=1)

# Cluster barrier: Multi-block synchronization
cluster_barrier = plgpu.ClusterBarrier(
    collective_dims="cluster",
    num_arrivals=1
)
```

**Barrier API**:

```python
plgpu.barrier_arrive(barrier)  # Signal arrival
plgpu.barrier_wait(barrier)    # Wait for completion
```

The `num_arrivals` parameter specifies how many TMA operations must complete. When using `copy_gmem_to_smem()`, one arrival is automatically added.

#### Transform Support

**Indexing and Slicing** [jax/_src/pallas/mosaic_gpu/primitives.py:312-363]()

TMA operations support complex indexing on GMEM references:

```python
# Static slicing
plgpu.copy_gmem_to_smem(
    gmem_ref.at[i, :64],    # Extract specific rows
    smem_ref,
    barrier
)

# Dynamic indexing
idx = pl.program_id(0)
plgpu.copy_gmem_to_smem(
    gmem_ref.at[idx * 64 : (idx + 1) * 64],
    smem_ref,
    barrier
)
```

**Swizzle Patterns** [jax/_src/pallas/mosaic_gpu/primitives.py:365-378]()

SMEM destinations can have transform annotations specifying swizzle patterns:

```python
# Allocation with swizzle
smem = plgpu.SMEM(
    shape,
    dtype,
    transforms=(
        plgpu.TilingTransform((8, swizzle_elems)),
        plgpu.SwizzleTransform(128),
    )
)
```

The TMA hardware automatically applies the inverse swizzle when storing to SMEM.

Sources: [jax/_src/pallas/mosaic_gpu/primitives.py:136-243](), [jax/_src/pallas/mosaic_gpu/primitives.py:381-432](), [jax/_src/pallas/mosaic_gpu/primitives.py:654-721](), [jax/_src/pallas/mosaic_gpu/primitives.py:866-1010]()

**WGMMA Operations**

#### WGMMA Overview

Warpgroup Matrix Multiply-Accumulate (WGMMA) is a Hopper (SM90) instruction that performs matrix multiplication across a warpgroup (128 threads = 4 warps). It operates directly on SMEM operands and register accumulators.

**WGMMA Execution Model**

```mermaid
graph TB
    subgraph InputOperands["Input Operands"]
        ASMem["A Matrix in SMEM<br/>Shape: (m, k)<br/>Swizzled 128B pattern"]
        BSMem["B Matrix in SMEM<br/>Shape: (k, n)<br/>Swizzled 128B pattern"]
        AccRegs["Accumulator<br/>FragmentedArray<br/>WGMMA_LAYOUT<br/>Shape: (m, n)"]
    end
    
    subgraph WGMMAOp["WGMMA Operation"]
        WGMMAInstr["wgmma(acc, a_ref, b_ref)<br/>nvvm.wgmma.mma_async"]
        Desc["WGMMA Descriptor<br/>m, n, k, dtypes<br/>transpose flags"]
    end
    
    subgraph OutputResult["Output Result"]
        ResultRegs["Updated Accumulator<br/>FragmentedArray<br/>WGMMA_LAYOUT<br/>Shape: (m, n)"]
        WGMMAFence["wgmma_fence()<br/>nvvm.wgmma.fence.aligned"]
    end
    
    subgraph ThreadCoordination["Thread Coordination"]
        WG["Warpgroup (128 threads)"]
        Warp0["Warp 0 (lanes 0-31)"]
        Warp1["Warp 1 (lanes 32-63)"]
        Warp2["Warp 2 (lanes 64-95)"]
        Warp3["Warp 3 (lanes 96-127)"]
    end
    
    ASMem --> WGMMAInstr
    BSMem --> WGMMAInstr
    AccRegs --> WGMMAInstr
    Desc --> WGMMAInstr
    
    WGMMAInstr --> ResultRegs
    ResultRegs --> WGMMAFence
    
    WG --> Warp0
    WG --> Warp1
    WG --> Warp2
    WG --> Warp3
    WG --> WGMMAInstr
```
</old_str>

<old_str>
## Lowering Pipeline

### Mosaic GPU Lowering Flow

The Mosaic GPU lowering pipeline transforms Jaxpr (JAX's intermediate representation) into MLIR with GPU-specific dialects, then further lowers to PTX/CUBIN.

**Complete Lowering Pipeline**

```mermaid
graph TB
    subgraph Input["Input Stage"]
        Jaxpr["Jaxpr<br/>JAX intermediate representation"]
        GridMapping["GridMapping<br/>Block specifications"]
        CompParams["CompilerParams<br/>lowering_semantics<br/>dimension_semantics"]
    end
    
    subgraph ResourceAnalysis["Resource Analysis Stage"]
        EstimateRes["_estimate_resources()<br/>jax/_src/pallas/mosaic_gpu/lowering.py:208-231"]
        ResCtx["ResourceEstimatorContext<br/>reduction_scratch_bytes<br/>axis_names"]
        Resources["Resources<br/>smem_scratch_bytes<br/>tmem_scratch_cols<br/>tmem_collective_scratch_cols<br/>barrier_counts<br/>scoped_gmem_semaphores"]
    end
    
    subgraph ContextSetup["Context Setup Stage"]
        CreateModCtx["Create ModuleContext<br/>lowering.py:399-473"]
        AllocSMEM["Allocate SMEM base<br/>gpu.dynamic_shared_memory()"]
        AllocTMEM["Allocate TMEM base<br/>tcgen05.alloc_tmem()"]
        AllocBarriers["Initialize Barriers<br/>mgpu.BarrierRef, ClusterBarrier"]
        CreateLaunchCtx["Create LaunchContext<br/>launch_context.py"]
    end
    
    subgraph PrimitiveLowering["Primitive Lowering Stage"]
        LowerJaxpr["lower_jaxpr_to_mosaic_gpu()<br/>lowering.py:688-925"]
        IterateEqns["Iterate equations"]
        LookupRule["Lookup lowering rule"]
        HandleRef["_handle_transforms()<br/>lowering.py:1800-2000"]
        EmitMLIR["Emit MLIR operations<br/>mgpu.dialect, nvvm"]
    end
    
    subgraph PostProcessing["Post-Processing Stage"]
        DialectLower["lower_mgpu_dialect()<br/>dialect_lowering.py:83-104"]
        LayoutInfer["infer_layout()<br/>layout_inference.py"]
        Optimize["MLIR optimization passes"]
    end
    
    subgraph Output["Output Stage"]
        MLIRModule["ir.Module with<br/>mgpu/nvvm/gpu dialects"]
        PTXCode["PTX/CUBIN code"]
    end
    
    Jaxpr --> EstimateRes
    GridMapping --> EstimateRes
    CompParams --> ResCtx
    EstimateRes --> Resources
    
    Resources --> CreateModCtx
    CompParams --> CreateModCtx
    CreateModCtx --> AllocSMEM
    CreateModCtx --> AllocTMEM
    CreateModCtx --> AllocBarriers
    CreateModCtx --> CreateLaunchCtx
    
    Jaxpr --> LowerJaxpr
    CreateModCtx --> LowerJaxpr
    CreateLaunchCtx --> LowerJaxpr
    
    LowerJaxpr --> IterateEqns
    IterateEqns --> LookupRule
    LookupRule --> HandleRef
    HandleRef --> EmitMLIR
    
    EmitMLIR --> MLIRModule
    MLIRModule --> DialectLower
    DialectLower --> LayoutInfer
    LayoutInfer --> Optimize
    Optimize --> PTXCode
```
</old_str>
<new_str>
**Cluster Operations**

#### Cluster Architecture

Clusters are groups of thread blocks (SMs) that can cooperate via shared resources on Hopper+ GPUs. Mosaic GPU provides primitives for cluster-wide coordination.

**Cluster Features**

```mermaid
graph TB
    subgraph ClusterTopology["Cluster Topology"]
        Grid["Grid Dimensions<br/>(grid_x, grid_y, grid_z)"]
        Cluster["Cluster Dimensions<br/>(cluster_x, cluster_y, cluster_z)"]
        Blocks["Thread Blocks (SMs)<br/>cluster_x × cluster_y × cluster_z"]
    end
    
    subgraph ClusterOps["Cluster Operations"]
        ClusterBarrier["ClusterBarrier<br/>Multi-block synchronization"]
        MulticastTMA["Multicast TMA<br/>One-to-many copy"]
        ClusterRef["cluster_ref(smem, dim, peer_idx)<br/>Remote SMEM access"]
    end
    
    subgraph ClusterSync["Synchronization"]
        Arrive["barrier_arrive()<br/>Signal on cluster barrier"]
        Wait["barrier_wait()<br/>Wait for all blocks"]
    end
    
    Grid --> Cluster
    Cluster --> Blocks
    
    Blocks --> ClusterBarrier
    Blocks --> MulticastTMA
    Blocks --> ClusterRef
    
    ClusterBarrier --> Arrive
    ClusterBarrier --> Wait
```

**Cluster Barrier Usage**

```python
# Allocate cluster barrier
cluster_barrier = plgpu.ClusterBarrier(
    collective_dims=("cluster_x", "cluster_y"),  # Participating dimensions
    num_arrivals=1                                # TMA operations to complete
)

# In kernel with cluster=(2, 2, 1):
plgpu.barrier_arrive(cluster_barrier)  # Each block arrives
plgpu.barrier_wait(cluster_barrier)    # All blocks wait
```

**Multicast TMA**

Multicast TMA broadcasts data from GMEM to SMEM across all blocks in a cluster:

```python
plgpu.copy_gmem_to_smem(
    gmem_ref,           # Source in global memory
    smem_ref,           # Destination in shared memory
    barrier_ref,        # Cluster barrier
    collective_axes="cluster"  # Enable multicast
)
# All blocks in cluster receive identical data
```

**Remote SMEM Access**

Access peer block's shared memory within a cluster:

```python
peer_smem = ctx.get_cluster_ref(
    smem_ref,               # Local SMEM reference
    gpu.Dimension.x,        # Cluster dimension
    peer_block_idx          # Peer block index in that dimension
)
# Read/write to peer's SMEM
```

Sources: [jax/_src/pallas/mosaic_gpu/primitives.py:866-928](), [jax/_src/pallas/mosaic_gpu/primitives.py:933-1010](), [jax/experimental/mosaic/gpu/launch_context.py:1-100]()

---

**TCGEN05 (Blackwell)**

#### TCGEN05 Architecture

TCGEN05 is the Blackwell (SM100+) generation tensor core instruction set, providing enhanced matrix operations and native TMEM (Tensor Memory) support.

**TCGEN05 vs WGMMA Comparison**

| Feature | WGMMA (Hopper) | TCGEN05 (Blackwell) |
|---------|----------------|---------------------|
| Instruction Set | `wgmma.mma_async` | `tcgen05.mma` |
| Memory Operands | SMEM only | SMEM or TMEM |
| Max M Dimension | 256 | 256 |
| Max N Dimension | 256 | 256 |
| Accumulator Storage | Registers | Registers or TMEM |
| Native Layout | `WGMMA_LAYOUT` | `TCGEN05_LAYOUT` |
| Scaled MMA | Limited | Enhanced (f8/f6/f4) |

**TMEMRef: Tensor Memory Abstraction**

TMEM is a new memory space on Blackwell that acts as a scratchpad for tensor operations:

```python
@dataclasses.dataclass(frozen=True)
class TMEMRef:
    address: ir.Value       # Base address in TMEM
    shape: tuple[int, ...]  # Logical shape
    dtype: ir.Type          # Element type
    layout: TMEMLayout      # Memory layout
```

**TMEM Properties**:
- Fixed dimensions: 128 rows × 512 columns (maximum)
- Column-major storage
- Alignment: 4 columns (8 bytes)
- Access: Through `TMEMRef` operations

**TCGEN05 MMA Operation**

```python
tcgen05.mma(
    d_ref,                  # TMEMRef or None (registers)
    a_operand,              # TMEMRef or ir.Value (SMEM)
    b_ref,                  # ir.Value (SMEM)
    *,
    swizzle=128,           # SMEM swizzle pattern
    transpose_a=False,      # Transpose A matrix
    transpose_b=False,      # Transpose B matrix
)
```

**Scaled TCGEN05 Operations**

TCGEN05 supports scaled matrix multiplication with per-row/column scaling factors:

```python
tcgen05.mma_scaled_f8f6f4(
    d_ref,                  # Destination accumulator
    a_ref,                  # A operand with type in {f8e4m3, f8e5m2, f4e2m1}
    b_ref,                  # B operand (same type as A)
    a_scales,               # Per-row scale factors
    b_scales,               # Per-column scale factors
    scale_type=ir.Float8E8M0FNUType.get(),  # or Float8E4M3FNType
    *,
    transpose_a=False,
    transpose_b=False,
)
```

**TMEM Layout System**

TMEM uses a different layout model than WGMMA:

```python
# Native TMEM layout (128×8 tiles)
TMEM_NATIVE_LAYOUT = fa.tmem_native_layout(vector_length=8)

# TCGEN05 computation layout
TCGEN05_LAYOUT = fa.TiledLayout(
    tiling=(128, 8)(8, 8)(1, 2),
    warp_dims=(-5, -6),   # Different from WGMMA
    lane_dims=(-4, -3),
    vector_dim=-1
)
```

**Predefined TCGEN05 Layouts**

| Layout Constant | Tiling | Purpose |
|----------------|--------|---------|
| `TCGEN05_LAYOUT` | (128,8)(8,8)(1,2) | Standard MMA result |
| `TCGEN05_TRANSPOSED_LAYOUT` | (128,8)(8,8)(2,1) | Transposed result |
| `TCGEN05_ROW_LAYOUT` | (128,8)(1,8) | Row-major projection |
| `TCGEN05_COL_LAYOUT` | (8,8)(8,1) | Column-major projection |
| `TMEM_NATIVE_LAYOUT` | (128,8) | Direct TMEM storage |

Sources: [jax/experimental/mosaic/gpu/tcgen05.py:1-170](), [jax/experimental/mosaic/gpu/tcgen05.py:36-45](), [jax/experimental/mosaic/gpu/fragmented_array.py:40-44](), [jax/_src/pallas/mosaic_gpu/core.py:136-143]()

#### WGMMAAccumulator Class

**WGMMAAccumulator** [jax/experimental/mosaic/gpu/wgmma.py:38-84]()

A special wrapper around `FragmentedArray` that ensures proper synchronization for use as WGMMA accumulator:

```python
@dataclasses.dataclass
class WGMMAAccumulator:
  _original_layout: fa.FragmentedLayout  # Layout before optimization
  _value: fa.FragmentedArray              # Current value
  
  @classmethod
  def zero(cls, m, n, dtype=None):
    """Create zero-initialized accumulator."""
    # Returns accumulator in WGMMA_LAYOUT
  
  @classmethod
  def from_registers(cls, registers):
    """Wrap existing FragmentedArray."""
    # Inserts wgmma_fence() for synchronization
  
  @property
  def value(self) -> fa.FragmentedArray:
    """Get value in original layout."""
```

The accumulator automatically inserts `nvvm.wgmma_fence()` operations to ensure async proxy synchronization.

#### WGMMA Function API

**wgmma() Function** [jax/experimental/mosaic/gpu/wgmma.py:220-270]()

```python
mgpu.wgmma(
    acc,                    # WGMMAAccumulator: accumulator
    a_ref,                  # ir.Value: A matrix in SMEM
    b_ref,                  # ir.Value: B matrix in SMEM
    *,
    a_swizzle=128,         # Swizzle for A (bytes)
    b_swizzle=128,         # Swizzle for B (bytes)
    rhs_transpose=False,   # Transpose B matrix
)
```

**Supported Shapes**: m ∈ {64, 128, 192, 256}, n ∈ {8, 16, ..., 256}, k = 16 (for fp16)

**Type Combinations** [jax/experimental/mosaic/gpu/wgmma.py:120-180]():

| A Type | B Type | Acc Type | K Size | Notes |
|--------|--------|----------|--------|-------|
| fp16 | fp16 | fp16/fp32 | 16 | Most common |
| bf16 | bf16 | fp32 | 16 | Training |
| fp8e4m3 | fp8e4m3 | fp16/fp32 | 32 | High throughput |
| fp8e5m2 | fp8e5m2 | fp16/fp32 | 32 | Dynamic range |
| int8 | int8 | int32 | 32 | Integer ops |

#### WGMMA Execution Details

**Memory Layout Requirements** [jax/experimental/mosaic/gpu/wgmma.py:90-150]()

1. **Input Matrices**: Must be in swizzled SMEM with specific tiling:
   - A: Tiled as (64, swizzle_elems) where swizzle_elems = 8×swizzle÷element_bits
   - B: Tiled as (k, swizzle_elems)
   
2. **Accumulator**: Must be in `WGMMA_LAYOUT` or `WGMMA_LAYOUT_ACC_32BIT`

3. **Result**: Returned in same layout as accumulator

**Synchronization** [jax/experimental/mosaic/gpu/wgmma.py:186-220]()

```python
def wgmma_fence(acc: fa.FragmentedArray) -> fa.FragmentedArray:
    """Insert fence to sync with async proxy."""
    # Emits nvvm.wgmma_fence_aligned()
    # Required before using WGMMA result in other operations
```

The fence ensures all prior WGMMA operations complete before subsequent use of the accumulator.

Sources: [jax/experimental/mosaic/gpu/wgmma.py:38-84](), [jax/experimental/mosaic/gpu/wgmma.py:90-270]()

**Cluster Operations** [jax/_src/pallas/mosaic_gpu/primitives.py]()

Multi-SM coordination:
- Cluster barriers across SMs
- Multicast TMA within cluster
- Collective reductions
- Axis naming via `cluster_names`

**TCGEN05 (Blackwell)** [jax/experimental/mosaic/gpu/tcgen05.py]()

Blackwell-specific tensor core features:
- TMEM as scratchpad
- Native TCGEN05 layouts
- Enhanced matrix operations
- `TMEMRef` abstraction

Sources: [jax/_src/pallas/mosaic_gpu/primitives.py:136-600](), [jax/experimental/mosaic/gpu/wgmma.py:1-100](), [jax/experimental/mosaic/gpu/tcgen05.py:1-100]()

---

### Key Lowering Functions and Data Structures

**Resource Estimation**

The `_estimate_resources()` function traverses the Jaxpr to compute required GPU resources:

```python
def _estimate_resources(
    ctx: ResourceEstimatorContext,
    jaxpr: jax_core.Jaxpr
) -> Resources
```

**Resource Estimators by Primitive**

| Primitive | Resource Requirements | Reference |
|-----------|----------------------|-----------|
| `run_scoped_p` | SMEM/TMEM allocations, barriers | [lowering.py:286-363]() |
| `reduce_sum/max/min_p` | `reduction_scratch_bytes` | [lowering.py:366-376]() |
| `lax.cond_p` | Max of branches | [lowering.py:234-242]() |
| `lax.scan_p` | Body jaxpr resources | [lowering.py:245-250]() |
| `lax.while_p` | Max of cond and body | [lowering.py:253-264]() |

**ModuleContext Structure**

The `ModuleContext` maintains global state during lowering:

```python
@dataclasses.dataclass
class ModuleContext:
    name: str                          # Kernel name
    axis_names: _AxisNames             # Grid/cluster axis names
    program_ids: Sequence[ir.Value]    # Grid indices
    approx_math: bool                  # Use approximate math ops
    single_wg_lane_predicate: ir.Value # First lane in warpgroup
    single_warp_lane_predicate: ir.Value # First lane in warp
    smem_requested_bytes: int          # Total SMEM allocation
    smem_used_bytes: int               # Current SMEM usage
    tmem_requested_cols: int           # Total TMEM columns
    tmem_used_cols: int                # Current TMEM usage
    tmem_base: ir.Value | None         # TMEM base pointer
    scoped_gmem_used_semaphores: dict  # Semaphore tracking
    runtime_barriers: MutableMapping   # Barrier allocation
    lowering_semantics: mgpu.LoweringSemantics  # Lane or Warpgroup
    primitive_semantics: gpu_core.PrimitiveSemantics  # Warp or Warpgroup
    auto_barriers: bool                # Insert barriers automatically
    reduction_scratch_bytes: int       # Scratch space for reductions
```

**Key ModuleContext Methods**

```python
@contextlib.contextmanager
def scratch_view(self, struct: jax.ShapeDtypeStruct) -> Iterator[ir.Value]:
    """Allocate temporary SMEM view."""
    # Creates memref into dynamic SMEM
    # Automatically manages offsets and alignment

@contextlib.contextmanager  
def alloc_tmem(
    self,
    struct: jax.ShapeDtypeStruct,
    *,
    layout: tcgen05.TMEMLayout
) -> Iterator[tcgen05.TMEMRef | ir.Value]:
    """Allocate temporary TMEM."""
    # Allocates columns in TMEM
    # Returns TMEMRef for access

@contextlib.contextmanager
def reserve_barrier(
    self, barrier: mgpu.Barrier
) -> Iterator[mgpu.BarrierRef]:
    """Reserve a barrier from the pool."""
    # Manages barrier lifetimes
    # Ensures no double-reservation
```

**Transform Handling**

The `_handle_transforms()` function processes `TransformedRef` objects to apply indexing, slicing, and layout operations:

```python
def _handle_transforms(
    ctx: LoweringRuleContext,
    aval: state_types.AbstractRef,
    ref: ir.Value,
    transforms_avals: Sequence,
    transforms: Sequence,
    *,
    handle_transposes: bool = True
) -> tuple[ir.Value, AbstractRef, Sequence]:
    """Process reference transforms.
    
    Returns:
        (transformed_ref, transformed_aval, remaining_transforms)
    """
```

**Supported Transform Types**:

| Transform | Processing | Reference |
|-----------|-----------|-----------|
| `indexing.NDIndexer` | Convert to memref.subview or slice | [lowering.py:1850-1950]() |
| `TransposeTransform` | Apply memref.transpose or update layout | [lowering.py:1950-2000]() |
| `SwizzleTransform` | Annotate with swizzle attribute | [lowering.py:2000-2050]() |
| `TilingTransform` | Update layout metadata | [lowering.py:2050-2100]() |

**Primitive Lowering Registration**

Lowering rules are registered per primitive and lowering semantic:

```python
@lowering.register_lowering_rule(primitive, mgpu.LoweringSemantics.Lane)
def lower_prim_lane(
    ctx: LoweringRuleContext,
    *args,
    **params
) -> Sequence[ir.Value]:
    # Lane-semantic lowering
    # Returns MLIR SSA values

@lowering.register_lowering_rule(primitive, mgpu.LoweringSemantics.Warpgroup)
def lower_prim_wg(
    ctx: LoweringRuleContext,
    *args,
    **params
) -> Sequence[ir.Value]:
    # Warpgroup-semantic lowering
    # Uses mgpu.dialect operations
```

**LoweringRuleContext**

Passed to all lowering rules:

```python
@dataclasses.dataclass(frozen=True)
class LoweringRuleContext:
    module_ctx: ModuleContext           # Global context
    launch_ctx: mgpu.LaunchContext      # Launch-specific context
    prim: jax_core.Primitive            # Current primitive
    avals_in: Sequence[ShapedAbstractValue]   # Input abstract values
    avals_out: Sequence[ShapedAbstractValue]  # Output abstract values
    out_layout_hint: mgpu.FragmentedLayout | None  # Suggested output layout
```

Sources: [jax/_src/pallas/mosaic_gpu/lowering.py:208-231](), [jax/_src/pallas/mosaic_gpu/lowering.py:399-562](), [jax/_src/pallas/mosaic_gpu/lowering.py:585-605](), [jax/_src/pallas/mosaic_gpu/lowering.py:1800-2100]()

### Key Lowering Functions

**Resource Estimation** [jax/_src/pallas/mosaic_gpu/lowering.py:196-231]()

Before lowering, `_estimate_resources()` traverses the Jaxpr to compute:
- SMEM scratch bytes needed
- TMEM column allocation
- Barrier counts by type
- Semaphore requirements

**Lowering Context Setup** [jax/_src/pallas/mosaic_gpu/lowering.py:399-473]()

`ModuleContext` maintains:
- Runtime memory pointers (SMEM base, TMEM base)
- Barrier allocation tracking
- Single-lane predicates for conditionals
- Axis name environment for collectives

**Transform Handling** [jax/_src/pallas/mosaic_gpu/lowering.py:1800-2000]()

`_handle_transforms()` processes `TransformedRef` objects:
- Indexing operations (slices, scalars)
- Transpose operations
- Layout transformations
- Memory view casts

**Primitive Lowering** [jax/_src/pallas/mosaic_gpu/lowering.py]()

Each primitive has a registered lowering rule:

```python
@lowering.register_lowering_rule(prim, mgpu.LoweringSemantics.Lane)
def lower_prim(ctx: LoweringRuleContext, *args, **params):
    # Convert to IR operations
```

Rules are registered per lowering semantic (Lane vs Warpgroup).

Sources: [jax/_src/pallas/mosaic_gpu/lowering.py:196-600](), [jax/_src/pallas/mosaic_gpu/lowering.py:1800-2100]()

### Triton Lowering Flow

```mermaid
graph TB
    subgraph "Input Processing"
        TritonJaxpr["Jaxpr"]
        GridMap["GridMapping"]
        Process3D["_process_grid_to_3d_grid()<br/>Collapse to CUDA 3D grid"]
    end
    
    subgraph "Module Setup"
        TritonCtx["ModuleContext"]
        FuncDef["@triton_kernel function"]
        ProgramIDs["program_id(axis)"]
    end
    
    subgraph "Body Lowering"
        TritonLower["lower_jaxpr_to_triton_ir()"]
        EvalIndexMap["_eval_index_map()<br/>Compute block indices"]
        LoadStore["Load/Store with BlockSpec"]
    end
    
    subgraph "Operations"
        BcastOps["_bcast() broadcasting"]
        ScalarOps["Scalar operations"]
        TensorOps["Tensor operations<br/>tt_dialect.*"]
    end
    
    TritonJaxpr --> Process3D
    GridMap --> Process3D
    Process3D --> TritonCtx
    
    TritonCtx --> FuncDef
    FuncDef --> ProgramIDs
    
    TritonJaxpr --> TritonLower
    TritonCtx --> TritonLower
    
    TritonLower --> EvalIndexMap
    EvalIndexMap --> LoadStore
    
    TritonLower --> BcastOps
    TritonLower --> ScalarOps
    TritonLower --> TensorOps
    
    TensorOps --> TritonModule["Triton ir.Module"]
```

**Block Indexing** [jax/_src/pallas/triton/lowering.py:114-148]()

`_eval_index_map()` computes start indices for each block based on:
- Program IDs from `_program_id()`
- `BlockSpec.index_map` function
- Block shape (Blocked vs Squeezed)

**Broadcasting** [jax/_src/pallas/triton/lowering.py:161-204]()

`_bcast()` and `_bcast_to()` handle automatic broadcasting between scalars and tensors using `tt_dialect.splat` and `tt_dialect.broadcast`.

Sources: [jax/_src/pallas/triton/lowering.py:114-400]()

---

## Testing Infrastructure

### Test Organization

```mermaid
graph TB
    subgraph "Test Class Hierarchy"
        JaxTestCase["jtu.JaxTestCase"]
        PallasTestMeta["PallasTestMetaclass<br/>Parametrizes semantics"]
        PallasTest["PallasTest<br/>Base with helpers"]
        Sm90ATest["PallasSm90ATest<br/>Hopper-specific"]
        Sm100ATest["PallasSm100ATest<br/>Blackwell-specific"]
    end
    
    subgraph "Test Categories"
        CallTests["PallasCallTest<br/>High-level API tests"]
        WGMMATests["WGMMATest<br/>Matrix multiply tests"]
        LayoutTests["WGMMALayoutTest<br/>Layout transformation tests"]
        MemRefTests["MemRefTest<br/>Memory operations"]
    end
    
    subgraph "Low-Level Tests"
        MosaicGPUTests["TestCase<br/>gpu_test.py<br/>Direct mgpu API"]
        FragmentedTests["Fragmented array tests"]
        DialectTests["Dialect lowering tests"]
    end
    
    JaxTestCase --> PallasTest
    PallasTestMeta --> PallasTest
    PallasTest --> Sm90ATest
    PallasTest --> Sm100ATest
    
    PallasTest --> CallTests
    CallTests --> WGMMATests
    CallTests --> LayoutTests
    CallTests --> MemRefTests
    
    JaxTestCase --> MosaicGPUTests
    MosaicGPUTests --> FragmentedTests
    MosaicGPUTests --> DialectTests
```

### Key Test Classes

**PallasCallTest** [tests/pallas/mosaic_gpu_test.py:119-169]()

Base test class for Mosaic GPU with helper methods:
- `kernel()`: Creates kernel with CompilerParams
- `pallas_call()`: Wrapper with semantic selection
- `default_transforms()`: Default SMEM transforms
- `skip_if_wg_semantics()`: Conditional skipping

**Test Decorators** [tests/pallas/mosaic_gpu_test.py:111-116]()

```python
class PallasTestMetaclass(parameterized.TestGeneratorMetaclass):
    def __new__(mcs, *args, lowering_semantics=plgpu.LoweringSemantics.Lane):
        cls = super().__new__(mcs, *args)
        cls.LOWERING_SEMANTICS = lowering_semantics
        return cls
```

Allows running same tests under different semantics.

**Architecture-Specific Tests**

- `PallasSm90ATest`: SM90a (Hopper) specific [tests/pallas/mosaic_gpu_test.py:170-174]()
- `PallasSm100ATest`: SM100a (Blackwell) specific [tests/pallas/mosaic_gpu_test.py:177-181]()

### Example Test Pattern

```python
def test_copy_gmem_to_smem(self):
    @functools.partial(
        self.pallas_call,
        out_shape=jax.ShapeDtypeStruct([256], jnp.float32),
        in_specs=(pl.BlockSpec(memory_space=plgpu.GMEM),),
        scratch_shapes=[
            plgpu.SMEM((256,), jnp.float32),
            plgpu.Barrier(),
        ],
    )
    def kernel(x_ref_gmem, o_ref, scratch_ref, barrier_ref):
        plgpu.copy_gmem_to_smem(
            x_ref_gmem.at[indexer], scratch_ref.at[indexer], barrier_ref
        )
        plgpu.barrier_wait(barrier_ref)
        o_ref[...] = scratch_ref[...] + 1
```

Sources: [tests/pallas/mosaic_gpu_test.py:119-800](), [tests/mosaic/gpu_test.py:221-260]()

---

# Page: TPU Compiler Infrastructure

# TPU Compiler Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jaxlib/mosaic/BUILD](jaxlib/mosaic/BUILD)
- [jaxlib/mosaic/dialect/tpu/layout.cc](jaxlib/mosaic/dialect/tpu/layout.cc)
- [jaxlib/mosaic/dialect/tpu/layout.h](jaxlib/mosaic/dialect/tpu/layout.h)
- [jaxlib/mosaic/dialect/tpu/tpu.td](jaxlib/mosaic/dialect/tpu/tpu.td)
- [jaxlib/mosaic/dialect/tpu/tpu_dialect.cc](jaxlib/mosaic/dialect/tpu/tpu_dialect.cc)
- [jaxlib/mosaic/dialect/tpu/tpu_dialect.h](jaxlib/mosaic/dialect/tpu/tpu_dialect.h)
- [jaxlib/mosaic/dialect/tpu/tpu_ops.cc](jaxlib/mosaic/dialect/tpu/tpu_ops.cc)
- [jaxlib/mosaic/dialect/tpu/tpu_ops.td](jaxlib/mosaic/dialect/tpu/tpu_ops.td)
- [jaxlib/mosaic/dialect/tpu/tpu_ops_verification_test.cc](jaxlib/mosaic/dialect/tpu/tpu_ops_verification_test.cc)
- [jaxlib/mosaic/dialect/tpu/transforms/linalg_vectorization.cc](jaxlib/mosaic/dialect/tpu/transforms/linalg_vectorization.cc)
- [jaxlib/mosaic/dialect/tpu/transforms/linalg_vectorization.h](jaxlib/mosaic/dialect/tpu/transforms/linalg_vectorization.h)
- [jaxlib/mosaic/dialect/tpu/util.cc](jaxlib/mosaic/dialect/tpu/util.cc)
- [jaxlib/mosaic/dialect/tpu/util.h](jaxlib/mosaic/dialect/tpu/util.h)

</details>



## Purpose and Scope

This page documents the MLIR TPU dialect and compiler infrastructure that underlies Pallas TPU kernel compilation. It covers the type system, memory model, vector layout abstractions, and compiler passes that transform high-level Pallas kernels into executable TPU code.

For information about writing Pallas TPU kernels, see [TPU Backend (Mosaic)](#6.2). For the Pallas API itself, see [Pallas Core and API](#6.1).

## TPU Dialect Overview

The TPU dialect is implemented as an MLIR dialect that provides TPU-specific operations, types, and attributes. The dialect is defined in TableGen and includes operations for vector computation, memory access, and synchronization.

### Dialect Registration

The `TPUDialect` class manages dialect initialization and registration:

```mermaid
graph TB
    TPUDialect["TPUDialect"]
    Initialize["initialize()"]
    AddTypes["addTypes()"]
    AddAttrs["addAttributes()"]
    AddOps["addOperations()"]
    
    TPUDialect --> Initialize
    Initialize --> AddTypes
    Initialize --> AddAttrs
    Initialize --> AddOps
    
    AddTypes --> SemaphoreType["SemaphoreType"]
    AddTypes --> DMASemaphoreType["DMASemaphoreType"]
    AddTypes --> Float8EXMYType["Float8EXMYType"]
    
    AddAttrs --> VectorLayoutAttr["VectorLayoutAttr"]
    AddAttrs --> TiledLayoutAttr["TiledLayoutAttr"]
    AddAttrs --> MemorySpaceAttr["MemorySpaceAttr"]
    
    AddOps --> VectorLoadOp["VectorLoadOp"]
    AddOps --> VectorStoreOp["VectorStoreOp"]
    AddOps --> MatmulOp["MatmulOp"]
```

Sources: [jaxlib/mosaic/dialect/tpu/tpu_dialect.cc:85-98](), [jaxlib/mosaic/dialect/tpu/tpu_dialect.h:36-48]()

### Core Type System

| Type | Description | Element Type Interface |
|------|-------------|----------------------|
| `SemaphoreType` | Synchronization primitive | MemRefElementTypeInterface |
| `DMASemaphoreType` | DMA synchronization | MemRefElementTypeInterface |
| `Float8EXMYType` | 8-bit floating point with configurable mantissa/exponent | FloatTypeInterface |

Sources: [jaxlib/mosaic/dialect/tpu/tpu.td:58-85](), [jaxlib/mosaic/dialect/tpu/tpu_ops.td:58-60]()

## Memory Model

### Memory Spaces

The TPU memory hierarchy is represented by the `MemorySpace` enum:

| Memory Space | Value | Description |
|--------------|-------|-------------|
| `kVmem` | 0 | Vector memory - fastest, on-chip |
| `kSmem` | 1 | Scalar memory |
| `kHbm` | 2 | High bandwidth memory - off-chip DRAM |
| `kCmem` | 3 | Constant memory |
| `kSemaphoreMem` | 4 | Semaphore memory |
| `kVmemShared` | 5 | Shared vector memory |
| `kHost` | 6 | Host memory |
| `kAny` | 4294967295 | Wildcard for any space |

```mermaid
graph LR
    Host["Host Memory<br/>(kHost)"]
    HBM["HBM<br/>(kHbm)<br/>Off-chip DRAM"]
    VMEM["VMEM<br/>(kVmem)<br/>On-chip vector"]
    SMEM["SMEM<br/>(kSmem)<br/>On-chip scalar"]
    CMEM["CMEM<br/>(kCmem)<br/>Constants"]
    SemMem["Semaphore Mem<br/>(kSemaphoreMem)"]
    
    Host -->|DMA| HBM
    HBM -->|Load/Store| VMEM
    HBM -->|Load/Store| SMEM
    VMEM -.sync.-> SemMem
```

Sources: [jaxlib/mosaic/dialect/tpu/tpu_ops.td:165-182](), [jaxlib/mosaic/dialect/tpu/util.h:221-225]()

### Memory Operations

Memory operations include utilities to query memory space:

- `HasMemorySpace(MemRefType, MemorySpace)` - Checks if a memref has a specific memory space
- `getMemRefType(Value)` - Retrieves the memref type with layout information

Sources: [jaxlib/mosaic/dialect/tpu/util.cc:221-225]()

## Vector Layout System

### VectorLayout Class

`VectorLayout` describes how arbitrarily-sized values are mapped into vector registers (vregs). It is the core abstraction for managing data layout in TPU vector registers.

#### Layout Components

```mermaid
graph TB
    VectorLayout["VectorLayout"]
    
    VectorLayout --> Bitwidth["bitwidth_<br/>8, 16, 32 bits"]
    VectorLayout --> Offsets["offsets_<br/>LayoutOffsets<br/>[sublane, lane]"]
    VectorLayout --> Tiling["tiling_<br/>array&lt;int64_t, 2&gt;<br/>[rows, cols]"]
    VectorLayout --> ImplicitDim["implicit_dim_<br/>ImplicitDim enum"]
    
    Offsets --> Replicated["nullopt = replicated"]
    Offsets --> Fixed["int64_t = fixed offset"]
    
    ImplicitDim --> kNone["kNone"]
    ImplicitDim --> kMinor["kMinor"]
    ImplicitDim --> kSecondMinor["kSecondMinor"]
    ImplicitDim --> kBoth["kMinorAndSecondMinor"]
```

Sources: [jaxlib/mosaic/dialect/tpu/layout.h:185-530]()

#### Layout Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `bitwidth_` | `int8_t` | Element bitwidth (8, 16, or 32) |
| `offsets_` | `LayoutOffsets` | Starting position in vreg; `nullopt` means replicated |
| `tiling_` | `array<int64_t, 2>` | Tile dimensions `[rows, cols]` |
| `implicit_dim_` | `ImplicitDim` | Indicates implicit singleton dimensions |

The `packing()` method returns `32 / bitwidth`, indicating how many sub-32-bit elements pack into one 32-bit vreg slot.

Sources: [jaxlib/mosaic/dialect/tpu/layout.h:197-237]()

#### Implicit Dimensions

The `ImplicitDim` enum allows tiling of 1D values by inserting implicit singleton dimensions:

```mermaid
graph LR
    Shape1D["1D Shape<br/>[128]"]
    
    Shape1D -->|kNone| Shape2D_None["[1, 128]<br/>No implicit"]
    Shape1D -->|kMinor| Shape2D_Minor["[128, 1]<br/>Implicit minor"]
    Shape1D -->|kSecondMinor| Shape2D_2nd["[1, 128]<br/>Implicit 2nd minor"]
    Shape1D -->|kBoth| Shape2D_Both["[1, 1]<br/>Implicit both"]
```

Sources: [jaxlib/mosaic/dialect/tpu/layout.h:187-196](), [jaxlib/mosaic/dialect/tpu/layout.cc:527-552]()

### TiledLayoutAttr

`TiledLayoutAttr` is an MLIR attribute representing tiled layouts in memrefs. It supports multi-level tiling with restrictions:

- Additional tiling levels cannot add padding
- Additional levels cannot tile across first-level tiles
- Tile strides must be decreasing with increasing dimension number

```mermaid
graph TB
    TiledLayoutAttr["TiledLayoutAttr"]
    
    TiledLayoutAttr --> Tiles["tiles_<br/>ArrayRef&lt;xla::Tile&gt;"]
    TiledLayoutAttr --> Strides["tile_strides_<br/>ArrayRef&lt;int64_t&gt;"]
    
    Tiles --> FirstLevel["First-level tile<br/>Primary subdivision"]
    Tiles --> NestedLevel["Nested tiles<br/>Sub-subdivisions"]
    
    Strides --> StrideCalc["Stride in units of<br/>first tile size"]
    
    TiledLayoutAttr --> Methods["Key Methods"]
    Methods --> GetAffineMap["getAffineMap()<br/>Linear layout mapping"]
    Methods --> GetExpandedShape["getExpandedShape()<br/>Shape with tiles"]
    Methods --> IsContiguous["tilesAreKnownContiguous()"]
```

Sources: [jaxlib/mosaic/dialect/tpu/tpu_ops.td:126-163](), [jaxlib/mosaic/dialect/tpu/tpu_dialect.cc:332-442]()

#### Tile Layout Example

For a memref with shape `[4, 128]` and tiling `(2, 64)`:

```
Original shape: [4, 128]
Tile: (2, 64)
Expanded shape: [2, 2, 2, 64]
                 ^     ^  ^
                 |     |  └─ tile cols (64)
                 |     └──── tile rows (2)
                 └────────── num tiles in each dimension
```

Sources: [jaxlib/mosaic/dialect/tpu/tpu_dialect.cc:387-413]()

### VRegDataBounds

`VRegDataBounds` defines which portions of a vector register contain valid data versus padding. Two implementations exist:

| Implementation | Use Case |
|----------------|----------|
| `SingleRowVRegBounds` | 1D tiling with packing |
| `TiledRectangularVregBounds` | 2D tiling |

Both provide methods to generate masks:
- `maskVariesAlong(Direction, target_shape)` - Checks if masking is needed
- `getVectorMask(builder, loc, generation, target_shape)` - Generates vector mask
- `getSublaneMask(mlir_ctx, target_shape)` - Generates sublane mask

Sources: [jaxlib/mosaic/dialect/tpu/layout.h:54-86](), [jaxlib/mosaic/dialect/tpu/layout.cc:64-371]()

## Vector Operations

### Load and Store Operations

#### VectorLoadOp

```mermaid
graph LR
    VectorLoadOp["tpu.vector_load"]
    
    Base["base: MemRef"]
    Indices["indices: Index[]"]
    Strides["strides: i32[]"]
    Mask["mask: Vector&lt;i1&gt;<br/>(optional)"]
    Result["result: Vector"]
    
    Base --> VectorLoadOp
    Indices --> VectorLoadOp
    Strides --> VectorLoadOp
    Mask --> VectorLoadOp
    VectorLoadOp --> Result
    
    VectorLoadOp --> Verify["Verification"]
    Verify --> CheckRank["Rank matches"]
    Verify --> CheckType["Element types match"]
    Verify --> CheckMemSpace["base in VMEM"]
```

Constraints:
- Base memref must be in `kVmem` memory space
- Indices must match memref rank
- Mask (if present) must be broadcastable to result shape
- For masked loads with non-32-bit types: only 32-bit masking supported

Sources: [jaxlib/mosaic/dialect/tpu/tpu_ops.td:334-360](), [jaxlib/mosaic/dialect/tpu/tpu_ops.cc:759-776]()

#### VectorStoreOp

```mermaid
graph LR
    VectorStoreOp["tpu.vector_store"]
    
    Value["valueToStore: Vector"]
    Base["base: MemRef"]
    Indices["indices: Index[]"]
    Mask["mask: Vector&lt;i1&gt;<br/>(optional)"]
    Add["add: bool<br/>(accumulate mode)"]
    
    Value --> VectorStoreOp
    Base --> VectorStoreOp
    Indices --> VectorStoreOp
    Mask --> VectorStoreOp
    Add --> VectorStoreOp
```

The `add` attribute enables accumulation mode where the stored value is added to existing memory contents rather than overwriting.

Sources: [jaxlib/mosaic/dialect/tpu/tpu_ops.td:317-332](), [jaxlib/mosaic/dialect/tpu/tpu_ops.cc:719-733]()

### Indexed Load and Store

#### VectorLoadIdxOp

Loads with per-element index vectors (gather operation):

- Takes one index vector per memref dimension
- All index vectors must have the same shape as the result
- Enables irregular memory access patterns

Sources: [jaxlib/mosaic/dialect/tpu/tpu_ops.cc:778-801]()

#### VectorStoreIdxOp

Stores with per-element index vectors (scatter operation):

- Takes one index vector per memref dimension
- Value to store must be rank-1
- All index vectors must match the value shape

Sources: [jaxlib/mosaic/dialect/tpu/tpu_ops.cc:803-830]()

### Matmul Operation

```mermaid
graph TB
    MatmulOp["tpu.matmul"]
    
    Inputs["Inputs"]
    Inputs --> LHS["lhs: Vector"]
    Inputs --> RHS["rhs: Vector"]
    Inputs --> ACC["acc: Vector<br/>(accumulator)"]
    
    Attrs["Attributes"]
    Attrs --> DimNumbers["dimension_numbers<br/>DotDimensionNumbersAttr"]
    Attrs --> Precision["precision<br/>ContractPrecision"]
    Attrs --> TransposeLHS["transpose_lhs: bool"]
    Attrs --> TransposeRHS["transpose_rhs: bool"]
    
    MatmulOp --> Result["result: Vector"]
    
    Inputs --> MatmulOp
    Attrs --> MatmulOp
```

`DotDimensionNumbersAttr` specifies:
- `lhs_contracting_dims` - Reduction dimensions in LHS
- `rhs_contracting_dims` - Reduction dimensions in RHS  
- `lhs_non_contracting_dims` - Batch/output dimensions in LHS
- `rhs_non_contracting_dims` - Batch/output dimensions in RHS
- `output_dim_order` - Dimension ordering in output
- `lhs_batch_dims`, `rhs_batch_dims` - Batch dimensions

Sources: [jaxlib/mosaic/dialect/tpu/tpu.td:41-61](), [jaxlib/mosaic/dialect/tpu/tpu_ops.cc:960-1147]()

## Memory Reference Operations

### MemRefSliceOp

Creates a slice view of a memref with optional dynamic dimensions:

```mermaid
graph LR
    MemRefSliceOp["tpu.memref_slice"]
    
    Input["memref: MemRef"]
    BaseIdx["base_idx: Index[]"]
    DynSizes["dynamic_sizes: Value[]"]
    
    Input --> MemRefSliceOp
    BaseIdx --> MemRefSliceOp
    DynSizes --> MemRefSliceOp
    
    MemRefSliceOp --> Output["result: MemRef<br/>(slice view)"]
    
    MemRefSliceOp --> Canon["Canonicalization"]
    Canon --> FoldConst["Fold constant dynamic sizes"]
    Canon --> PropLayout["Propagate through EraseLayoutOp"]
```

Canonicalization patterns:
- `MemRefSliceFoldConstantDynamicDim` - Converts constant dynamic sizes to static
- `MemRefSliceEraseLayout` - Pushes layout erasure through slicing

Sources: [jaxlib/mosaic/dialect/tpu/tpu_ops.cc:147-270]()

### MemRefSqueezeOp

Removes singleton dimensions from a memref:

Verification ensures:
- Element types match between source and target
- Memory spaces match
- Tiled dimensions being squeezed have size 1

Sources: [jaxlib/mosaic/dialect/tpu/tpu_ops.cc:272-403]()

### MemRefReshapeOp

Reshapes a memref while preserving total element count:

Constraints:
- Both source and target must be ≥2D
- Total element count must match
- For tiled layouts: tiles must match, minormost dimension unchanged unless aligned

Sources: [jaxlib/mosaic/dialect/tpu/tpu_ops.cc:436-557]()

### MemRefBitcastOp

Bitcasts between different element types:

- Rank must match
- Total bits in 2nd minormost dimension must match
- For tiled layouts: tile sizes adjusted based on bitwidth ratio

Sources: [jaxlib/mosaic/dialect/tpu/tpu_ops.cc:559-652]()

## Transformation Passes

### Layout Inference Pass

The `createInferMemRefLayoutPass` infers memory layouts for memrefs:

```mermaid
graph TB
    Pass["InferMemRefLayoutPass"]
    
    Params["Parameters"]
    Params --> HWGen["hardware_generation: int"]
    Params --> TargetShape["target_shape: Span&lt;int64_t&gt;"]
    Params --> TilingFlags["TpuTilingFlags"]
    
    TilingFlags --> X16["use_x16_large_second_minor"]
    TilingFlags --> X8["use_x8_large_second_minor"]
    TilingFlags --> X4["use_x4_large_second_minor"]
    
    Pass --> Infer["Layout Inference"]
    Infer --> Analyze["Analyze memref usage"]
    Infer --> Assign["Assign TiledLayoutAttr"]
    Infer --> Propagate["Propagate through ops"]
```

Target shape can be:
- 1D `[lane_count]` for SparseCore
- 2D `[sublane_count, lane_count]` for TensorCore

Sources: [jaxlib/mosaic/dialect/tpu/tpu_dialect.h:60-75]()

### Linalg Vectorization Pass

The `LinalgVectorizationPass` converts Linalg operations to vector operations:

```mermaid
graph TB
    LinalgOps["Linalg Operations"]
    
    LinalgOps --> Vectorize["Vectorize"]
    Vectorize --> VectorOps["Vector Operations"]
    
    VectorOps --> TransformRead["Transform transfer_read"]
    TransformRead --> ReadExpand["of expand_shape"]
    TransformRead --> ReadCollapse["of collapse_shape"]
    TransformRead --> ReadConst["of constant"]
    TransformRead --> ReadSelect["of select"]
    TransformRead --> ReadCmp["of cmpi"]
    TransformRead --> ReadSplat["of splat"]
    
    VectorOps --> BitwidthConvert["Bitwidth Conversion"]
    BitwidthConvert --> BF16ToF32["bf16 → f32 (if needed)"]
    BitwidthConvert --> F32ToBF16["f32 → bf16 (truncate)"]
```

Pass options:
- `supports_bf16_alu_instructions` - Whether target supports native bf16 ALU ops
- `supports_bf16_matmul` - Whether target supports native bf16 matmul

When bf16 is not natively supported, operations are promoted to f32.

Sources: [jaxlib/mosaic/dialect/tpu/transforms/linalg_vectorization.h:28-90](), [jaxlib/mosaic/dialect/tpu/transforms/linalg_vectorization.cc:54-289]()

### Canonicalization Patterns

The TPU dialect defines canonicalization patterns:

| Pattern | Purpose |
|---------|---------|
| `PropagateTiledLayoutToConsumer` | Pushes `EraseLayoutOp` through memref consumers |
| `MemRefCastEraseLayout` | Pushes `EraseLayoutOp` through `memref.cast` |
| `MemRefDimOfSlice` | Simplifies `memref.dim` of `memref_slice` |
| `MemRefDimOfSqueeze` | Simplifies `memref.dim` of `memref_squeeze` |

Sources: [jaxlib/mosaic/dialect/tpu/tpu_dialect.cc:69-239]()

## Utility Functions

### Layout Validation

```mermaid
graph TB
    Utils["Layout Utilities"]
    
    Utils --> Valid["layoutIsValidForValue"]
    Valid --> CheckNull["Layout non-null iff vector"]
    Valid --> CheckBitwidth["Bitwidth matches"]
    Valid --> CheckRank["Layout rank ≤ vector rank"]
    
    Utils --> MemRef["canReinterpretToUntiledMemref"]
    MemRef --> CheckTiled["Has TiledLayoutAttr"]
    MemRef --> CheckDims["2+ dimensions"]
    MemRef --> CheckAlign["Alignment checks"]
    
    Utils --> Contiguous["isContiguousMemref"]
    Contiguous --> CompareStrides["Compare with default strides"]
```

Sources: [jaxlib/mosaic/dialect/tpu/util.cc:139-219]()

### Tile Stride Computation

`ComputeTileStrides` calculates strides for tiled layouts:

```cpp
// For shape [8, 128] with tiling [2, 64]:
// tile_strides = [2, 1]
// - Stride of 2 for 2nd minor (moving between tile rows)
// - Stride of 1 for minor (moving between tile columns)
```

Sources: [jaxlib/mosaic/dialect/tpu/util.cc:55-71](), [jaxlib/mosaic/dialect/tpu/util.h:217-225]()

### Type Bitwidth Helpers

```cpp
// Get element bitwidth
getElementTypeBitwidth<adjust_bool>(Type ty)
// - Returns bitwidth (8, 16, 32)
// - If adjust_bool=true: i1 returns 32 (vreg stores 1 i1 per slot)
// - If adjust_bool=false: i1 returns 1 (logical bitwidth)
```

Sources: [jaxlib/mosaic/dialect/tpu/util.h:164-194]()

## Build System Integration

The TPU dialect is built using Bazel with TableGen code generation:

```mermaid
graph TB
    TDFiles["TableGen Files"]
    TDFiles --> BaseTD["tpu.td<br/>Base definitions"]
    TDFiles --> OpsTD["tpu_ops.td<br/>Operation definitions"]
    
    OpsTD --> TblGen["mlir-tblgen"]
    
    TblGen --> GenOps["tpu_ops.h.inc<br/>tpu_ops.cc.inc"]
    TblGen --> GenDialect["tpu_dialect.h.inc<br/>tpu_dialect.cc.inc"]
    TblGen --> GenEnums["tpu_enums.h.inc<br/>tpu_enums.cc.inc"]
    TblGen --> GenAttrs["tpu_attr_defs.h.inc<br/>tpu_attr_defs.cc.inc"]
    TblGen --> GenTypes["tpu_type_defs.h.inc<br/>tpu_type_defs.cc.inc"]
    TblGen --> GenPasses["tpu_passes.h.inc"]
    
    GenAll["Generated Headers"]
    GenOps --> GenAll
    GenDialect --> GenAll
    GenEnums --> GenAll
    GenAttrs --> GenAll
    GenTypes --> GenAll
    GenPasses --> GenAll
    
    GenAll --> Compile["Compile"]
    Compile --> LibTPUDialect["libtpu_dialect.a"]
```

Key build targets:
- `tpu_dialect` - Core dialect library
- `tpu_inc_gen` - Generated headers from TableGen
- `tpu_serde_pass` - Serialization/deserialization pass
- `tpu_linalg_vectorization_pass` - Vectorization transformations
- `tpu_dialect_capi` - C API for Python bindings

Sources: [jaxlib/mosaic/BUILD:40-293]()

---

# Page: Interoperability

# Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/experimental/jax2tf/README.md](jax/experimental/jax2tf/README.md)
- [jax/experimental/jax2tf/call_tf.py](jax/experimental/jax2tf/call_tf.py)
- [jax/experimental/jax2tf/g3doc/jax_primitives_coverage.md](jax/experimental/jax2tf/g3doc/jax_primitives_coverage.md)
- [jax/experimental/jax2tf/g3doc/jax_primitives_coverage.md.template](jax/experimental/jax2tf/g3doc/jax_primitives_coverage.md.template)
- [jax/experimental/jax2tf/jax2tf.py](jax/experimental/jax2tf/jax2tf.py)
- [jax/experimental/jax2tf/tests/call_tf_test.py](jax/experimental/jax2tf/tests/call_tf_test.py)
- [jax/experimental/jax2tf/tests/jax2tf_limitations.py](jax/experimental/jax2tf/tests/jax2tf_limitations.py)
- [jax/experimental/jax2tf/tests/jax2tf_test.py](jax/experimental/jax2tf/tests/jax2tf_test.py)
- [jax/experimental/jax2tf/tests/jax_primitives_coverage_test.py](jax/experimental/jax2tf/tests/jax_primitives_coverage_test.py)
- [jax/experimental/jax2tf/tests/primitives_test.py](jax/experimental/jax2tf/tests/primitives_test.py)
- [jax/experimental/jax2tf/tests/shape_poly_test.py](jax/experimental/jax2tf/tests/shape_poly_test.py)
- [jax/experimental/jax2tf/tests/sharding_test.py](jax/experimental/jax2tf/tests/sharding_test.py)
- [jax/experimental/jax2tf/tests/tf_test_util.py](jax/experimental/jax2tf/tests/tf_test_util.py)

</details>



## Purpose and Scope

This document describes JAX's interoperability capabilities, focusing on how JAX programs can exchange data and execution with other frameworks. The primary interoperability mechanism is bidirectional integration with TensorFlow through the `jax2tf` module.

**Scope of this document:**
- Converting JAX functions to TensorFlow with `jax2tf.convert`
- Calling TensorFlow functions from JAX with `jax2tf.call_tf`
- Serialization strategies (native and graph-based)
- Shape polymorphism for flexible input shapes
- Testing infrastructure for interoperability

**Related pages:**
- For detailed JAX-TensorFlow interoperability examples and SavedModel export, see [JAX-TensorFlow Interoperability](#7.1)
- For JAX's compilation pipeline, see [Compilation Pipeline](#2.3)
- For XLA integration details, see [XLA Compiler Integration](#2.4)

## Interoperability Architecture

The JAX interoperability system provides bidirectional conversion between JAX and TensorFlow, enabling JAX functions to run in TensorFlow contexts and vice versa.

```mermaid
graph TB
    subgraph "JAX World"
        JF["JAX Function"]
        JA["JAX Arrays"]
        JP["JAX Primitives"]
        JG["JAX Gradients (jax.grad)"]
    end
    
    subgraph "Conversion Layer"
        J2T["jax2tf.convert"]
        CT["call_tf"]
        SHM["StableHLO Module"]
        XCM["XlaCallModule Op"]
    end
    
    subgraph "TensorFlow World"
        TF["TensorFlow Function"]
        TT["tf.Tensor"]
        TO["TensorFlow Ops"]
        TG["tf.GradientTape"]
        SM["SavedModel"]
    end
    
    JF -->|"convert()"| J2T
    J2T --> SHM
    SHM --> XCM
    XCM --> TF
    TF --> SM
    
    TF -->|"call_tf()"| CT
    CT --> JF
    
    JA -->|"to TF"| TT
    TT -->|"to JAX"| JA
    
    JG -.->|"custom_gradient"| J2T
    TG -.->|"vjp"| CT
    
    style J2T fill:#e1f5ff
    style CT fill:#ffe1e1
    style SHM fill:#fff4e1
    style XCM fill:#e1ffe1
```

**Diagram: Bidirectional JAX-TensorFlow Interoperability**

Sources: [jax/experimental/jax2tf/README.md:1-110](), [jax/experimental/jax2tf/jax2tf.py:14-89]()

## JAX to TensorFlow Conversion

The `jax2tf.convert` function transforms JAX functions into TensorFlow callables that can be executed in TensorFlow contexts, saved to SavedModel, or used with TensorFlow tooling.

### Conversion Flow

```mermaid
graph LR
    subgraph "Input"
        JF["JAX Function<br/>fun_jax"]
        JA["JAX Args"]
    end
    
    subgraph "jax2tf.convert"
        CVT["convert() entry"]
        NSI["NativeSerializationImpl"]
        EXP["export._export_internal"]
        MOD["MLIR Module<br/>Serialized"]
    end
    
    subgraph "TensorFlow Execution"
        CTF["converted_fun_tf"]
        XCM["XlaCallModule<br/>TF Op"]
        RES["TF Results"]
    end
    
    JF -->|"convert(fun_jax)"| CVT
    CVT --> NSI
    NSI -->|"export"| EXP
    EXP --> MOD
    
    JA --> CTF
    CTF -->|"contains"| XCM
    XCM -->|"executes"| MOD
    XCM --> RES
    
    style CVT fill:#e1f5ff
    style NSI fill:#ffe1e1
    style XCM fill:#e1ffe1
```

**Diagram: jax2tf.convert Execution Flow**

The conversion process involves:

1. **Entry Point**: `jax2tf.convert(fun_jax, ...)` wraps the JAX function
2. **Native Serialization**: `NativeSerializationImpl` handles the serialization strategy
3. **Export to StableHLO**: Uses `jax.export` to lower JAX to StableHLO MLIR
4. **XlaCallModule Wrapper**: Embeds the serialized module in a TensorFlow op

Sources: [jax/experimental/jax2tf/jax2tf.py:141-327](), [jax/experimental/jax2tf/jax2tf.py:330-392]()

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `convert()` | [jax/experimental/jax2tf/jax2tf.py:141-150]() | Main API function for JAX→TF conversion |
| `NativeSerializationImpl` | [jax/experimental/jax2tf/jax2tf.py:330-350]() | Manages native serialization via StableHLO |
| `converted_fun_tf` | [jax/experimental/jax2tf/jax2tf.py:244-325]() | Returned TensorFlow-callable function |
| `_run_exported_as_tf` | [jax/experimental/jax2tf/jax2tf.py:573-688]() | Executes exported StableHLO as XlaCallModule |

### Native Serialization Mode

Native serialization (the default mode since JAX 0.4.14) lowers JAX functions to StableHLO and executes them through the `XlaCallModule` TensorFlow op:

```mermaid
graph TD
    JF["JAX Function"]
    JIT["jax.jit wrapper"]
    EXP["jax.export"]
    SHLO["StableHLO MLIR"]
    SER["Serialized Module<br/>mlir_module_serialized"]
    
    XCM["XlaCallModule Op<br/>(TensorFlow)"]
    XLAC["XLA Compiler"]
    EXEC["Device Execution"]
    
    JF --> JIT
    JIT --> EXP
    EXP --> SHLO
    SHLO --> SER
    
    SER -->|"embedded in"| XCM
    XCM --> XLAC
    XLAC --> EXEC
    
    style SHLO fill:#fff4e1
    style XCM fill:#e1ffe1
```

**Diagram: Native Serialization Through StableHLO**

Key attributes of `XlaCallModule`:

- `module`: Serialized StableHLO bytes
- `version`: Calling convention version
- `Tout`: Output TensorFlow dtypes
- `Sout`: Output shapes (with None for dynamic dimensions)
- `platforms`: Target platforms (CPU, GPU, TPU)

Sources: [jax/experimental/jax2tf/jax2tf.py:573-688](), [jax/experimental/jax2tf/README.md:22-57]()

### Gradient Support

When `with_gradient=True` (default), `jax2tf.convert` adds a `tf.custom_gradient` that ensures TensorFlow autodiff delegates to JAX's VJP computation:

```mermaid
graph TB
    subgraph "Forward Pass"
        TFI["TF Input"]
        CVT["Converted JAX Function"]
        TFO["TF Output"]
    end
    
    subgraph "Custom Gradient"
        CG["tf.custom_gradient"]
        VJP["JAX vjp computation"]
        GFN["grad_fn_tf"]
    end
    
    subgraph "Backward Pass"
        TFCT["TF Cotangents"]
        CVTG["Converted Gradient"]
        TFGR["TF Gradients"]
    end
    
    TFI --> CVT
    CVT --> TFO
    CVT -.->|"wrapped with"| CG
    
    CG --> VJP
    VJP --> GFN
    
    TFCT --> GFN
    GFN --> CVTG
    CVTG --> TFGR
    
    style CG fill:#ffe1e1
    style VJP fill:#fff4e1
```

**Diagram: Gradient Computation via Custom Gradient**

The gradient function is created lazily when differentiation is requested:

1. Forward pass runs the converted JAX function
2. Residuals (primal inputs) are saved
3. On backward pass, `_make_custom_gradient_fn_tf` invokes `jax.vjp`
4. The JAX gradient is converted to TensorFlow and executed

Sources: [jax/experimental/jax2tf/jax2tf.py:512-570](), [jax/experimental/jax2tf/jax2tf.py:296-309]()

## TensorFlow to JAX Calling

The `jax2tf.call_tf` function enables JAX programs to invoke TensorFlow functions, with support for autodiff and multiple execution modes.

### Call TF Architecture

```mermaid
graph TB
    subgraph "JAX Context"
        JC["JAX Function<br/>with call_tf"]
        JARG["JAX Arrays"]
        VJP["JAX VJP"]
    end
    
    subgraph "call_tf Implementation"
        MC["make_call<br/>(custom_vjp)"]
        CTP["call_tf_p primitive"]
        IMPL["_call_tf_impl<br/>(op-by-op)"]
        LOWER["_call_tf_lowering<br/>(compiled)"]
    end
    
    subgraph "TensorFlow Context"
        TFF["TF Function<br/>callable_tf"]
        TFT["tf.Tensor"]
        TGT["tf.GradientTape<br/>(for VJP)"]
    end
    
    JC --> MC
    MC --> CTP
    CTP --> IMPL
    CTP --> LOWER
    
    IMPL -->|"eager mode"| TFF
    LOWER -->|"compiled"| TFF
    
    TFF --> TFT
    
    VJP --> TGT
    TGT --> TFF
    
    JARG -.->|"dlpack/convert"| TFT
    TFT -.->|"dlpack/convert"| JARG
    
    style MC fill:#e1f5ff
    style CTP fill:#ffe1e1
    style TGT fill:#fff4e1
```

**Diagram: call_tf Execution Modes**

Sources: [jax/experimental/jax2tf/call_tf.py:69-285](), [jax/experimental/jax2tf/call_tf.py:337-370]()

### Execution Modes

`call_tf` adapts to different JAX execution contexts:

| Context | Implementation | TF Execution Mode |
|---------|---------------|-------------------|
| Op-by-op (outside `jax.jit`) | `_call_tf_impl` [jax/experimental/jax2tf/call_tf.py:341-370]() | TensorFlow eager mode |
| JIT compiled | `_call_tf_lowering` [jax/experimental/jax2tf/call_tf.py:372-487]() | Compiled via `tf.function(jit_compile=True)` |
| Inside transformations | `_call_tf_abstract_eval` + lowering | Compiled StableHLO |

### Data Transfer

On GPU, `call_tf` uses DLPack to avoid data copying between JAX and TensorFlow:

```python
# From _call_tf_impl
if (isinstance(arg_jax, jax.Array) and
    list(arg_jax.devices())[0].platform in _DLPACK_PLATFORMS and
    dlpack.is_supported_dtype(arg_jax.dtype)):
  return tf.experimental.dlpack.from_dlpack(arg_jax.__dlpack__())
```

Sources: [jax/experimental/jax2tf/call_tf.py:343-354](), [jax/experimental/jax2tf/call_tf.py:64]()

### VJP Support

The `call_tf` primitive implements custom VJP by invoking TensorFlow's `tf.GradientTape`:

```mermaid
graph LR
    subgraph "Forward"
        JA["JAX Args"]
        FWD["make_call_vjp_fwd"]
        RES["Results"]
        RESID["Residuals<br/>(args)"]
    end
    
    subgraph "Backward"
        CT["Cotangents"]
        BWD["make_call_vjp_bwd"]
        TFVJP["tf_vjp_fun<br/>(tf.GradientTape)"]
        GRAD["Gradients"]
    end
    
    JA --> FWD
    FWD --> RES
    FWD --> RESID
    
    CT --> BWD
    RESID --> BWD
    BWD --> TFVJP
    TFVJP -->|"recursive call_tf"| GRAD
    
    style FWD fill:#e1f5ff
    style BWD fill:#ffe1e1
    style TFVJP fill:#fff4e1
```

**Diagram: call_tf Custom VJP Implementation**

The backward pass uses `call_tf` recursively to execute the TensorFlow VJP function, ensuring gradients respect TensorFlow's custom gradient definitions.

Sources: [jax/experimental/jax2tf/call_tf.py:218-282]()

## Shape Polymorphism

Shape polymorphism allows `jax2tf.convert` to produce TensorFlow functions that accept inputs with variable dimensions, useful for batch-size-agnostic models.

### Polymorphic Shape Specification

```mermaid
graph TB
    subgraph "Input Specification"
        PS["polymorphic_shapes<br/>'(b, 28, 28)'"]
        TS["tf.TensorSpec<br/>[None, 28, 28]"]
    end
    
    subgraph "Dimension Variables"
        DIMB["Dimension 'b'<br/>(batch size)"]
        DIM28A["Dimension 28<br/>(height)"]
        DIM28B["Dimension 28<br/>(width)"]
    end
    
    subgraph "JAX Tracing"
        AVAL["Abstract Values<br/>ShapedArray(b, 28, 28)"]
        JAXPR["Jaxpr with<br/>symbolic shapes"]
    end
    
    subgraph "TensorFlow Output"
        TFOUT["TF Function<br/>output shape: [None, ...]"]
    end
    
    PS --> DIMB
    PS --> DIM28A
    PS --> DIM28B
    TS --> DIMB
    
    DIMB --> AVAL
    DIM28A --> AVAL
    DIM28B --> AVAL
    
    AVAL --> JAXPR
    JAXPR --> TFOUT
    
    style PS fill:#e1f5ff
    style AVAL fill:#fff4e1
    style JAXPR fill:#ffe1e1
```

**Diagram: Shape Polymorphism Flow**

### Dimension Variable Syntax

Dimension specifications in `polymorphic_shapes` use:

- **String variables** (e.g., `"b"`, `"height"`): Symbolic dimensions ≥1
- **Integer constants** (e.g., `28`): Fixed dimensions
- **Underscore `_`**: Monomorphic dimension from `tf.TensorSpec`
- **Ellipsis `...`**: Series of underscores for remaining dimensions

Example from tests:
```python
# Function takes f32[batch, 28, 28] images
f_tf = jax2tf.convert(
    f_jax,
    polymorphic_shapes=["(b, 28, 28)"]
)
f_tf = tf.function(f_tf, autograph=False)
f_tf.get_concrete_function(tf.TensorSpec([None, 28, 28], tf.float32))
```

Sources: [jax/experimental/jax2tf/README.md:356-450](), [jax/experimental/jax2tf/tests/shape_poly_test.py:238-267]()

### Shape Constraints

For complex shape relationships, `polymorphic_constraints` enforces inequalities:

```python
# Ensure dimension 'a' is at least 8
jax2tf.convert(
    f_jax,
    polymorphic_shapes=["a"],
    polymorphic_constraints=["a >= 8"]
)
```

Sources: [jax/experimental/jax2tf/tests/shape_poly_test.py:323-329](), [jax/experimental/jax2tf/jax2tf.py:199-201]()

## Testing Infrastructure

JAX maintains comprehensive testing infrastructure to validate interoperability across primitives, dtypes, and devices.

### Test Harness System

```mermaid
graph TB
    subgraph "Test Definition"
        TH["test_harnesses.Harness"]
        GRP["group_name<br/>(primitive name)"]
        ARGS["arg_descriptors<br/>(test inputs)"]
        DTYPE["dtype"]
    end
    
    subgraph "Limitations"
        LIM["Jax2TfLimitation"]
        DEV["devices filter"]
        DTFILTER["dtypes filter"]
        MODE["modes<br/>(eager/graph/compiled)"]
    end
    
    subgraph "Test Execution"
        CONV["ConvertAndCompare"]
        JAX["JAX execution"]
        TF["TF execution"]
        CMP["Result comparison"]
    end
    
    TH --> GRP
    TH --> ARGS
    TH --> DTYPE
    
    TH --> LIM
    LIM --> DEV
    LIM --> DTFILTER
    LIM --> MODE
    
    TH --> CONV
    CONV --> JAX
    CONV --> TF
    JAX --> CMP
    TF --> CMP
    
    style TH fill:#e1f5ff
    style LIM fill:#ffe1e1
    style CONV fill:#fff4e1
```

**Diagram: Test Harness Architecture**

### Test Components

| Component | File | Purpose |
|-----------|------|---------|
| Harness definitions | [jax/_src/internal_test_util/test_harnesses.py]() | Define test cases for each primitive |
| Limitations | [jax/experimental/jax2tf/tests/jax2tf_limitations.py:28-98]() | Specify known issues by device/dtype |
| Primitive tests | [jax/experimental/jax2tf/tests/primitives_test.py:85-142]() | Parameterized tests for all primitives |
| Shape poly tests | [jax/experimental/jax2tf/tests/shape_poly_test.py:58-232]() | Test shape polymorphism |
| Call TF tests | [jax/experimental/jax2tf/tests/call_tf_test.py:71-520]() | Test TF→JAX calling |

### Limitation Tracking

The `Jax2TfLimitation` class tracks known issues:

```python
class Jax2TfLimitation:
    description: str           # What's limited
    devices: Sequence[str]     # Which devices
    dtypes: Sequence[DType]    # Which dtypes
    modes: Sequence[str]       # eager/graph/compiled
    expect_tf_error: bool      # Expected to fail
    custom_assert: Callable    # Custom comparison
    tol: float                 # Numerical tolerance
```

Example limitation:
```python
custom_numeric(
    dtypes=[np.float32],
    devices="cpu",
    modes=("eager", "graph", "compiled"),
    tol=1e-4
)
```

Sources: [jax/experimental/jax2tf/tests/jax2tf_limitations.py:28-83](), [jax/experimental/jax2tf/tests/primitives_test.py:100-141]()

## Serialization and Version Management

The interoperability system manages compatibility through versioned calling conventions and serialization formats.

### Calling Convention Version

```mermaid
graph LR
    subgraph "JAX Side"
        JEXP["jax.export<br/>calling_convention_version"]
        MAXJ["maximum_supported:<br/>current + N months"]
        MINJ["minimum_supported:<br/>current - 3 weeks"]
    end
    
    subgraph "TensorFlow Side"
        TFXLA["tfxla.call_module"]
        MAXT["maximum_supported_version()"]
    end
    
    subgraph "Compatibility"
        VER["Actual version used:<br/>min(JAX_max, TF_max)"]
        CHK["Version checking<br/>in _run_exported_as_tf"]
    end
    
    JEXP --> MAXJ
    JEXP --> MINJ
    TFXLA --> MAXT
    
    MAXJ --> VER
    MAXT --> VER
    VER --> CHK
    
    style VER fill:#e1f5ff
    style CHK fill:#ffe1e1
```

**Diagram: Version Compatibility Management**

Version checking ensures the serialized module can be loaded:

```python
# From _run_exported_as_tf
version = exported.calling_convention_version
max_supported_version = tfxla.call_module_maximum_supported_version()

if version > max_supported_version:
    raise NotImplementedError(
        f"XlaCallModule supports up to version {max_supported_version} "
        f"but module needs version {version}. "
        "You should upgrade TensorFlow."
    )
```

Sources: [jax/experimental/jax2tf/jax2tf.py:605-623](), [jax/experimental/jax2tf/tests/tf_test_util.py:183-195]()

### Backward and Forward Compatibility

| Time Window | Guarantee |
|-------------|-----------|
| **Backward (6 months)** | Code serialized today works with tooling built up to 6 months in the future |
| **Forward (3 weeks)** | Code serialized today works with tooling built up to 3 weeks in the past |

This is achieved through:
- StableHLO version compatibility guarantees
- XlaCallModule version negotiation
- Safety checks that can be disabled via `DisabledSafetyCheck`

Sources: [jax/experimental/jax2tf/README.md:154-160](), [jax/experimental/jax2tf/jax2tf.py:640-651]()

---

# Page: JAX-TensorFlow Interoperability

# JAX-TensorFlow Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/experimental/jax2tf/README.md](jax/experimental/jax2tf/README.md)
- [jax/experimental/jax2tf/call_tf.py](jax/experimental/jax2tf/call_tf.py)
- [jax/experimental/jax2tf/g3doc/jax_primitives_coverage.md](jax/experimental/jax2tf/g3doc/jax_primitives_coverage.md)
- [jax/experimental/jax2tf/g3doc/jax_primitives_coverage.md.template](jax/experimental/jax2tf/g3doc/jax_primitives_coverage.md.template)
- [jax/experimental/jax2tf/jax2tf.py](jax/experimental/jax2tf/jax2tf.py)
- [jax/experimental/jax2tf/tests/call_tf_test.py](jax/experimental/jax2tf/tests/call_tf_test.py)
- [jax/experimental/jax2tf/tests/jax2tf_limitations.py](jax/experimental/jax2tf/tests/jax2tf_limitations.py)
- [jax/experimental/jax2tf/tests/jax2tf_test.py](jax/experimental/jax2tf/tests/jax2tf_test.py)
- [jax/experimental/jax2tf/tests/jax_primitives_coverage_test.py](jax/experimental/jax2tf/tests/jax_primitives_coverage_test.py)
- [jax/experimental/jax2tf/tests/primitives_test.py](jax/experimental/jax2tf/tests/primitives_test.py)
- [jax/experimental/jax2tf/tests/shape_poly_test.py](jax/experimental/jax2tf/tests/shape_poly_test.py)
- [jax/experimental/jax2tf/tests/sharding_test.py](jax/experimental/jax2tf/tests/sharding_test.py)
- [jax/experimental/jax2tf/tests/tf_test_util.py](jax/experimental/jax2tf/tests/tf_test_util.py)

</details>



## Purpose and Scope

This document describes JAX's interoperability with TensorFlow through the `jax.experimental.jax2tf` module. This module provides two main capabilities:

1. **`jax2tf.convert`**: Convert JAX functions to TensorFlow functions that can be executed in TensorFlow contexts (eager, graph, or compiled mode) and saved as SavedModels
2. **`jax2tf.call_tf`**: Call TensorFlow functions from within JAX code with support for automatic differentiation

Both directions use **native serialization** via StableHLO by default, ensuring faithful semantics and broad primitive coverage. The module enables JAX models to be deployed using TensorFlow's serving infrastructure and allows JAX code to leverage existing TensorFlow libraries.

For information about JAX's native export functionality without TensorFlow, see [Export System](#).

Sources: [jax/experimental/jax2tf/README.md:1-110](), [jax/experimental/jax2tf/jax2tf.py:14-15]()

---

## Architecture Overview

The jax2tf system operates in two modes: **native serialization** (default) and **graph serialization** (legacy). Native serialization converts JAX code to StableHLO and wraps it in TensorFlow's `XlaCallModule` op, while graph serialization lowers each JAX primitive to individual TensorFlow ops.

```mermaid
graph TB
    subgraph "JAX to TensorFlow (jax2tf.convert)"
        A["JAX Function<br/>(Python)"]
        B["jax2tf.convert()"]
        C["NativeSerializationImpl"]
        D["export.Exported"]
        E["StableHLO Module"]
        F["XlaCallModule Op"]
        G["TensorFlow Function"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
    end
    
    subgraph "TensorFlow to JAX (jax2tf.call_tf)"
        H["TensorFlow Function"]
        I["jax2tf.call_tf()"]
        J["call_tf_p primitive"]
        K["_call_tf_impl"]
        L["JAX Function"]
        
        H --> I
        I --> J
        J --> K
        K --> L
    end
    
    subgraph "Execution Contexts"
        M["TF Eager Mode"]
        N["tf.function Graph"]
        O["tf.function JIT Compiled"]
        P["SavedModel"]
        
        G -.-> M
        G -.-> N
        G -.-> O
        G -.-> P
    end
    
    style C fill:#f9f9f9
    style J fill:#f9f9f9
```

**Diagram: High-level jax2tf architecture showing both conversion directions**

Sources: [jax/experimental/jax2tf/jax2tf.py:86-88](), [jax/experimental/jax2tf/README.md:21-63](), [jax/experimental/jax2tf/call_tf.py:69-75]()

---

## JAX to TensorFlow Conversion

### Core Conversion Function

The `jax2tf.convert()` function transforms a JAX function into a TensorFlow-compatible function. The converted function accepts TensorFlow tensors and returns TensorFlow tensors while preserving JAX semantics.

```mermaid
graph LR
    subgraph "convert Function Flow"
        A["jax2tf.convert(fun_jax)"]
        B["converted_fun_tf"]
        C["NativeSerializationImpl"]
        D["export._export_internal()"]
        E["_run_exported_as_tf()"]
        F["tfxla.call_module()"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
    
    subgraph "Key Parameters"
        G["polymorphic_shapes"]
        H["with_gradient"]
        I["native_serialization_platforms"]
        J["native_serialization_disabled_checks"]
    end
    
    G -.-> A
    H -.-> A
    I -.-> A
    J -.-> A
    
    style C fill:#f9f9f9
```

**Diagram: convert() function internal flow with key configuration parameters**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `fun_jax` | Callable | JAX function to convert |
| `polymorphic_shapes` | str \| PolyShape \| Sequence | Shape specifications for polymorphic conversion |
| `polymorphic_constraints` | Sequence[str] | Symbolic dimension constraints |
| `with_gradient` | bool | Include custom gradient support (default: True) |
| `native_serialization_platforms` | Sequence[str] | Target platforms: 'cpu', 'cuda', 'rocm', 'tpu' |
| `native_serialization_disabled_checks` | Sequence[DisabledSafetyCheck] | Safety checks to disable |

Sources: [jax/experimental/jax2tf/jax2tf.py:140-217](), [jax/experimental/jax2tf/jax2tf.py:330-392]()

### Native Serialization Implementation

The `NativeSerializationImpl` class handles the conversion process using JAX's native export infrastructure:

```mermaid
graph TB
    subgraph "NativeSerializationImpl Workflow"
        A["__init__()<br/>Store fun_jax and params"]
        B["before_conversion()<br/>Call _export_internal()"]
        C["exported: export.Exported<br/>Contains StableHLO + metadata"]
        D["run_fun_tf()<br/>Execute via _run_exported_as_tf()"]
        E["get_vjp_fun()<br/>Generate VJP function"]
        F["after_conversion()<br/>Cleanup"]
        
        A --> B
        B --> C
        C --> D
        C --> E
        D --> F
    end
    
    subgraph "Exported Structure"
        G["mlir_module_serialized"]
        H["in_avals / out_avals"]
        I["in_shardings_hlo / out_shardings_hlo"]
        J["platforms"]
        K["calling_convention_version"]
        
        C --> G
        C --> H
        C --> I
        C --> J
        C --> K
    end
    
    style C fill:#f9f9f9
```

**Diagram: NativeSerializationImpl class lifecycle and Exported structure**

Sources: [jax/experimental/jax2tf/jax2tf.py:330-392](), [jax/experimental/jax2tf/jax2tf.py:573-688]()

### XlaCallModule Execution

The converted function executes via TensorFlow's `XlaCallModule` op, which deserializes and compiles the embedded StableHLO:

```python
# Key attributes passed to XlaCallModule
call_module_attrs = dict(
    version=exported.calling_convention_version,
    Tout=out_types,
    Sout=out_shapes_tf,
    module=exported.mlir_module_serialized,
    platforms=tuple(p.upper() for p in exported.platforms),
    disabled_checks=tuple(str(dc) for dc in exported.disabled_safety_checks),
    function_list=[...],  # For call_tf callbacks
)
```

Sources: [jax/experimental/jax2tf/jax2tf.py:625-674]()

---

## TensorFlow to JAX Calling

### call_tf Function

The `jax2tf.call_tf()` function allows JAX code to invoke TensorFlow functions. It wraps the TensorFlow function with a custom JAX primitive that handles both forward and backward passes.

```mermaid
graph TB
    subgraph "call_tf Implementation"
        A["call_tf(callable_tf)"]
        B["make_call wrapper<br/>with custom_vjp"]
        C["call_tf_p.bind()"]
        D{"Execution Context"}
        E["_call_tf_impl<br/>(eager mode)"]
        F["_call_tf_abstract_eval"]
        G["_call_tf_lowering<br/>(compiled mode)"]
        
        A --> B
        B --> C
        C --> D
        D -->|"op-by-op"| E
        D -->|"abstract"| F
        D -->|"jit/pmap"| G
    end
    
    subgraph "VJP Support"
        H["make_call_vjp_fwd<br/>Save primal args"]
        I["make_call_vjp_bwd<br/>Call tf.GradientTape"]
        J["tf_vjp_fun<br/>TensorFlow gradient"]
        
        B --> H
        H --> I
        I --> J
    end
    
    subgraph "Key Parameters"
        K["has_side_effects"]
        L["ordered"]
        M["output_shape_dtype"]
        N["call_tf_graph"]
    end
    
    K -.-> A
    L -.-> A
    M -.-> A
    N -.-> A
    
    style C fill:#f9f9f9
```

**Diagram: call_tf function architecture with execution paths and VJP support**

Sources: [jax/experimental/jax2tf/call_tf.py:69-285](), [jax/experimental/jax2tf/call_tf.py:337-339]()

### Primitive Implementation

The `call_tf_p` primitive has implementations for different execution modes:

| Mode | Implementation | Purpose |
|------|----------------|---------|
| Op-by-op | `_call_tf_impl` | Eager TensorFlow execution via DLPack |
| Abstract evaluation | `_call_tf_abstract_eval` | Shape/dtype inference using `tf.function.get_concrete_function` |
| Lowering (JIT) | `_call_tf_lowering` | Embed TensorFlow graph as StableHLO via `tf.function(jit_compile=True)` |

Sources: [jax/experimental/jax2tf/call_tf.py:341-533]()

---

## Shape Polymorphism

Shape polymorphism enables converting JAX functions with symbolic dimensions, allowing a single converted function to handle multiple concrete shapes.

### Specification Syntax

Shape specifications use dimension variables that represent unknown dimensions:

```python
# Batch-polymorphic conversion
f_tf = jax2tf.convert(f_jax, polymorphic_shapes=["(b, 28, 28)"])

# Multiple dimension variables with constraints
f_tf = jax2tf.convert(f_jax, 
                     polymorphic_shapes=["(b, d, d)"],  # square images
                     polymorphic_constraints=["d >= 8"])  # minimum size
```

```mermaid
graph LR
    subgraph "Shape Polymorphism Pipeline"
        A["polymorphic_shapes<br/>String spec"]
        B["export.symbolic_args_specs()"]
        C["DimVar instances<br/>b, d, etc."]
        D["Shape constraint solving"]
        E["Abstract evaluation<br/>with symbolic shapes"]
        F["StableHLO with<br/>dynamic dimensions"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
    
    subgraph "TensorSpec Interaction"
        G["tf.TensorSpec([None, 28, 28])"]
        H["Concrete shape checking"]
        I["Runtime dimension<br/>variable binding"]
        
        F --> G
        G --> H
        H --> I
    end
```

**Diagram: Shape polymorphism processing from specification to runtime**

Sources: [jax/experimental/jax2tf/jax2tf.py:271-273](), [jax/experimental/jax2tf/README.md:356-444]()

### Dimension Variables and Constraints

Dimension variables are symbolically tracked through the computation:

| Syntax Element | Meaning | Example |
|----------------|---------|---------|
| `"b"` | Named dimension variable | `"(b, 28, 28)"` |
| `"_"` | Infer from TensorSpec | `"(b, _, _)"` |
| `"..."` | Multiple trailing underscores | `"(b, ...)"` |
| `"2*b"` | Linear expression | `"(2*b, b)"` |
| Constraint | Inequality on expressions | `"b >= 8"`, `"b <= d"` |

Sources: [jax/experimental/jax2tf/README.md:373-430](), [jax/experimental/jax2tf/tests/shape_poly_test.py:323-329]()

---

## Gradient Support

### Custom Gradient Mechanism

When `with_gradient=True` (default), the converted function includes a `tf.custom_gradient` that delegates to JAX's VJP computation:

```mermaid
graph TB
    subgraph "Forward Pass"
        A["TF Input Tensors"]
        B["converted_fun_flat_with_custom_gradient_tf"]
        C["impl.run_fun_tf()<br/>Execute JAX via XlaCallModule"]
        D["TF Output Tensors + Residuals"]
    end
    
    subgraph "Backward Pass (tf.GradientTape)"
        E["Output Cotangents"]
        F["grad_fn_tf"]
        G["impl.get_vjp_fun()<br/>Generate JAX VJP"]
        H["jax2tf.convert(vjp_fun)<br/>Recursive conversion"]
        I["Input Cotangents"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    
    D -.->|"residuals"| F
    
    style B fill:#f9f9f9
    style H fill:#f9f9f9
```

**Diagram: Custom gradient flow using recursive jax2tf conversion for VJP**

The gradient function is created lazily:

```python
def _make_custom_gradient_fn_tf(...):
    def grad_fn_tf(*out_cts_flat_tf, variables=None):
        # Fix cotangents for integer/bool outputs (becomes float0)
        out_cts_fixed = tuple(map(fix_out_ct, out_cts_flat_tf, outs_avals, outs_tf))
        
        # Get JAX VJP function and convert it to TF
        fun_vjp_jax, vjp_in_avals = impl.get_vjp_fun()
        vjp_polymorphic_shapes = tuple(str(a.shape) for a in vjp_in_avals)
        
        # Recursive call to jax2tf.convert for the VJP
        in_cts_flat = convert(fun_vjp_jax,
                             polymorphic_shapes=vjp_polymorphic_shapes,
                             **impl.convert_kwargs)(vjp_args_flat_tf)
        return in_cts_flat
```

Sources: [jax/experimental/jax2tf/jax2tf.py:295-309](), [jax/experimental/jax2tf/jax2tf.py:512-570](), [jax/experimental/jax2tf/README.md:253-301]()

### Float0 Handling

JAX uses `float0` type for cotangents of integer/bool values. The conversion layer translates these to TensorFlow:

```python
# Float0 is represented as bool in TensorFlow
_tf_np_dtype_for_float0 = np.bool_

def fix_out_ct(out_ct_tf, out_ct_aval, out_tf):
    if out_ct_tf is not None:
        return out_ct_tf
    # Integer/bool output: cotangent should be float0
    assert core.primal_dtype_to_tangent_dtype(out_ct_aval.dtype) == dtypes.float0
    return tf.zeros_like(out_tf, dtype=_tf_np_dtype_for_float0)
```

Sources: [jax/experimental/jax2tf/jax2tf.py:719-550]()

---

## SavedModel Export

### Basic Export Pattern

Converting to SavedModel enables deployment with TensorFlow Serving and other TF ecosystem tools:

```python
# Create TF module
my_model = tf.Module()

# Wrap JAX function with tf.function
my_model.f = tf.function(
    jax2tf.convert(f_jax),
    autograph=False,
    input_signature=[tf.TensorSpec([None, 28, 28], tf.float32)]
)

# Save with gradient support
tf.saved_model.save(
    my_model, '/path/to/model',
    options=tf.saved_model.SaveOptions(experimental_custom_gradients=True)
)
```

Sources: [jax/experimental/jax2tf/README.md:152-176]()

### Handling Model Parameters

To avoid embedding parameters as constants in the graph (which has a 2GB GraphDef limit), pass them as function arguments wrapped in `tf.Variable`:

```mermaid
graph LR
    subgraph "Parameter Handling Pattern"
        A["JAX Parameters<br/>(NumPy arrays)"]
        B["tf.nest.map_structure(tf.Variable, params)"]
        C["params_vars<br/>(TF Variables)"]
        D["lambda: jax2tf.convert(model)(params_vars, inputs)"]
        E["tf.Module._variables"]
        F["SavedModel<br/>variables/ directory"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
    
    subgraph "Incorrect Pattern (Embedded)"
        G["Direct closure over params"]
        H["Parameters in GraphDef"]
        I["2GB limit / Cannot fine-tune"]
        
        G --> H
        H --> I
    end
    
    style C fill:#f9f9f9
    style F fill:#f9f9f9
```

**Diagram: Correct vs incorrect parameter handling for SavedModel export**

Sources: [jax/experimental/jax2tf/README.md:195-251]()

---

## Sharding and Partitioning Support

### Sharding Annotation Flow

jax2tf preserves sharding information from `jax.jit` and `pjit` through XLA sharding annotations:

```mermaid
graph TB
    subgraph "JAX Sharding Input"
        A["pjit.pjit(f_jax,<br/>in_shardings=P('x', None),<br/>out_shardings=P(None, 'x'))"]
        B["Mesh context"]
        C["JAX Array with<br/>NamedSharding"]
    end
    
    subgraph "Export to StableHLO"
        D["export.Exported"]
        E["in_shardings_hlo:<br/>Sequence[xla_client.HloSharding]"]
        F["out_shardings_hlo:<br/>Sequence[xla_client.HloSharding]"]
    end
    
    subgraph "TensorFlow Sharding"
        G["_shard_value()<br/>Apply xla_sharding.Sharding"]
        H["XlaSharding ops<br/>in TF graph"]
        I["XlaCallModule with<br/>sharded StableHLO"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
    H --> I
    
    style D fill:#f9f9f9
    style I fill:#f9f9f9
```

**Diagram: Sharding information flow from JAX through export to TensorFlow**

The `_shard_value()` function wraps tensors with TensorFlow's XLA sharding ops:

```python
def _shard_value(val: TfVal, sd: xla_client.HloSharding | None, *,
                 skip_replicated_sharding: bool) -> TfVal:
    if sd is None or (skip_replicated_sharding and is_replicated(sd)):
        return val
    
    # Convert to XLA OpSharding proto
    sharding_proto = sd.to_proto()
    xla_sharding_proto = xla_data_pb2.OpSharding(...)
    
    # Apply sharding using TF's xla_sharding module
    return xla_sharding.Sharding(proto=xla_sharding_proto).apply_to_tensor(
        val, use_sharding_op=True
    )
```

Sources: [jax/experimental/jax2tf/jax2tf.py:836-897](), [jax/experimental/jax2tf/README.md:316-354]()

### Sharding Limitations

| Limitation | Details | Workaround |
|------------|---------|------------|
| Eager mode | `XlaSharding` ops fail outside `tf.function` | Always use within `tf.function` context |
| Single-host only | Multi-host meshes not supported | Use single-host device meshes |
| CPU/GPU serving | XLA SPMD not fully integrated in TF serving | TPU has full support |
| Top-level pjit required | Nested pjit without top-level wrapper fails | Wrap with `pjit` at conversion boundary |

Sources: [jax/experimental/jax2tf/jax2tf.py:884-887](), [jax/experimental/jax2tf/README.md:342-350]()

---

## Implementation Details

### Type Conversion

JAX and TensorFlow have different type systems, especially for 64-bit types and extended dtypes:

```mermaid
graph LR
    subgraph "JAX to TensorFlow Type Mapping"
        A["JAX dtype"]
        B["_jax_physical_dtype()"]
        C["Physical dtype"]
        D["_to_tf_dtype()"]
        E["TF dtype"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
    
    subgraph "Special Cases"
        F["dtypes.float0 → tf.bool"]
        G["dtypes.bfloat16 → tf.bfloat16"]
        H["np.float64 → tf.float32<br/>(if JAX_ENABLE_X64=0)"]
        I["Extended dtypes → Physical"]
        
        F -.-> E
        G -.-> E
        H -.-> E
        I -.-> C
    end
```

**Diagram: Type conversion pipeline with special case handling**

Sources: [jax/experimental/jax2tf/jax2tf.py:719-744](), [jax/experimental/jax2tf/jax2tf.py:691-710]()

### Constant Handling and Memoization

Constants are memoized to avoid redundant conversions, with special handling for large arrays:

```python
def _tfval_to_tensor_jax_dtype(val: TfVal, jax_dtype: DType | None = None,
                               memoize_constants=False):
    # For TF tensors, just cast if needed
    if isinstance(val, (tf.Tensor, tf.Variable)):
        conversion_dtype = _to_tf_dtype(jax_dtype)
        if conversion_dtype != val.dtype:
            return tf.cast(val, conversion_dtype), jax_dtype
        return val, jax_dtype
    
    # For Python constants, memoize large arrays
    do_memoize = (memoize_constants and np.size(val) > 1 and 
                  _thread_local_state.constant_cache is not None)
    
    const_key = (id(val), jax_dtype)
    if do_memoize:
        _, tf_val = _thread_local_state.constant_cache.get(const_key, (None, None))
        if tf_val is not None:
            return tf_val, jax_dtype
    
    # Create TF constant
    tf_val = tf.convert_to_tensor(val, dtype=_to_tf_dtype(jax_dtype))
    if do_memoize:
        _thread_local_state.constant_cache[const_key] = (val, tf_val)
    
    return tf_val, jax_dtype
```

Sources: [jax/experimental/jax2tf/jax2tf.py:747-802]()

### Thread-Local State

The conversion process maintains thread-local state for context management:

```python
class _ThreadLocalState(threading.local):
    def __init__(self):
        # Inside call_tf flag to disable safety checks
        self.inside_call_tf = False
        
        # Shape environment for non-native lowering
        self.shape_env: Sequence[tuple[str, TfVal]] = ()
        
        # Collected tf.functions for native serialization
        self.call_tf_concrete_function_list: list[Any] | None = None
```

Sources: [jax/experimental/jax2tf/jax2tf.py:107-121]()

### Calling Convention Versioning

The `XlaCallModule` op uses versioned calling conventions to ensure compatibility:

```python
# Check version compatibility
version = exported.calling_convention_version
max_supported = tfxla.call_module_maximum_supported_version()

if version > max_supported_version:
    raise NotImplementedError(
        f"XlaCallModule supports up to version {max_supported_version} "
        f"but serialized module needs version {version}. "
        "Upgrade TensorFlow."
    )

# Version-specific attributes
call_module_attrs = dict(version=version, ...)
if version >= 6:
    call_module_attrs["disabled_checks"] = tuple(str(dc) ...)
if version >= 10:
    call_module_attrs["use_shardy_partitioner"] = config.use_shardy_partitioner.value
```

Sources: [jax/experimental/jax2tf/jax2tf.py:605-652]()

---

## Testing Infrastructure

### Test Organization

The jax2tf test suite is organized by functionality:

| Test File | Focus | Key Test Classes |
|-----------|-------|------------------|
| `primitives_test.py` | JAX primitive coverage | `JaxPrimitiveTest.test_prim` (~3500 harnesses) |
| `jax2tf_test.py` | Conversion features | `Jax2TfTest` (gradients, SavedModel, etc.) |
| `call_tf_test.py` | TF-to-JAX calling | `CallTfTest` (op-by-op, JIT, gradients) |
| `shape_poly_test.py` | Shape polymorphism | `ShapePolyTest.check_shape_poly` |
| `sharding_test.py` | Partitioning support | `ShardingTest` (HLO inspection) |

Sources: [jax/experimental/jax2tf/tests/primitives_test.py:14-48](), [jax/experimental/jax2tf/tests/jax2tf_test.py:14-16]()

### Test Harness System

Tests use the `test_harnesses.Harness` framework for systematic coverage:

```mermaid
graph TB
    subgraph "Test Harness Workflow"
        A["Harness definition<br/>(group, name, fun, args)"]
        B["Jax2TfLimitation.limitations_for_harness()"]
        C["Filter by device/dtype"]
        D["ConvertAndCompare()"]
        E["Run in eager/graph/compiled"]
        F["Check results vs JAX"]
    end
    
    subgraph "Limitation System"
        G["Jax2TfLimitation class"]
        H["expect_tf_error"]
        I["custom_assert"]
        J["tol (tolerance)"]
        K["modes filter"]
        
        G --> H
        G --> I
        G --> J
        G --> K
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    B --> G
    
    style D fill:#f9f9f9
```

**Diagram: Test harness system with limitation filtering**

Sources: [jax/experimental/jax2tf/tests/jax2tf_limitations.py:28-98](), [jax/experimental/jax2tf/tests/tf_test_util.py:213-295]()

### Primitive Coverage Tracking

The test suite tracks which JAX primitives are supported at which dtypes:

```python
# Generate coverage documentation
def test_generate_primitives_coverage_doc(self):
    harnesses = test_harnesses.all_harnesses
    
    # Group by primitive name
    harness_groups: dict[str, Sequence[Harness]] = defaultdict(list)
    for h in harnesses:
        harness_groups[h.group_name].append(h)
    
    # Identify unique limitations
    unique_limitations = {}
    for h in harnesses:
        for l in h.jax_unimplemented:
            if l.enabled:
                unique_limitations[hash((h.group_name, l.description, ...))] = (h, l)
    
    # Generate markdown tables
    # - Primitive coverage (supported dtypes)
    # - Partially implemented dtypes
```

Sources: [jax/experimental/jax2tf/tests/jax_primitives_coverage_test.py:92-155]()

---

# Page: System Infrastructure

# System Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [CHANGELOG.md](CHANGELOG.md)
- [MODULE.bazel](MODULE.bazel)
- [WORKSPACE](WORKSPACE)
- [benchmarks/mosaic/BUILD](benchmarks/mosaic/BUILD)
- [benchmarks/mosaic/matmul_bench.py](benchmarks/mosaic/matmul_bench.py)
- [build_wheel.py](build_wheel.py)
- [docs/jax.rst](docs/jax.rst)
- [jax/BUILD](jax/BUILD)
- [jax/__init__.py](jax/__init__.py)
- [jax/_src/config.py](jax/_src/config.py)
- [jax/experimental/jax2tf/tests/BUILD](jax/experimental/jax2tf/tests/BUILD)
- [jax/experimental/mosaic/gpu/examples/BUILD](jax/experimental/mosaic/gpu/examples/BUILD)
- [jax/tools/colab_tpu.py](jax/tools/colab_tpu.py)
- [jax/version.py](jax/version.py)
- [jaxlib/jax.bzl](jaxlib/jax.bzl)
- [jaxlib/jax_python_wheel.bzl](jaxlib/jax_python_wheel.bzl)
- [jaxlib/tools/BUILD.bazel](jaxlib/tools/BUILD.bazel)
- [jaxlib/tools/build_gpu_kernels_wheel.py](jaxlib/tools/build_gpu_kernels_wheel.py)
- [jaxlib/tools/build_gpu_plugin_wheel.py](jaxlib/tools/build_gpu_plugin_wheel.py)
- [jaxlib/tools/build_utils.py](jaxlib/tools/build_utils.py)
- [setup.py](setup.py)
- [tests/BUILD](tests/BUILD)
- [tests/mosaic/BUILD](tests/mosaic/BUILD)
- [tests/pallas/BUILD](tests/pallas/BUILD)
- [tests/version_test.py](tests/version_test.py)
- [third_party/external_deps/BUILD.bazel](third_party/external_deps/BUILD.bazel)
- [third_party/external_deps/external_deps.bzl.tpl](third_party/external_deps/external_deps.bzl.tpl)
- [third_party/external_deps/workspace.bzl](third_party/external_deps/workspace.bzl)
- [third_party/xla/revision.bzl](third_party/xla/revision.bzl)
- [third_party/xla/workspace.bzl](third_party/xla/workspace.bzl)

</details>



## Purpose and Scope

This document covers JAX's system infrastructure, including the build system (Bazel), runtime configuration management, version management, package distribution, testing framework, and dependency management. For information about the compilation pipeline and XLA integration details, see [XLA Compiler Integration](#2.4). For testing utilities and test harnesses, see [Testing Framework](#8.3).

---

## Build System Architecture

JAX uses Bazel as its primary build system, with a modular dependency structure that integrates XLA, Python dependencies, and hardware-specific backends.

### Bazel Workspace Structure

```mermaid
graph TB
    subgraph "Root Configuration"
        WORKSPACE["WORKSPACE<br/>(legacy)"]
        MODULE["MODULE.bazel<br/>(bzlmod)"]
    end
    
    subgraph "Third-Party Dependencies"
        XLA_WS["third_party/xla/workspace.bzl"]
        XLA_REV["third_party/xla/revision.bzl<br/>XLA_COMMIT, XLA_SHA256"]
        FLATBUF["third_party/flatbuffers"]
        EXT_DEPS["third_party/external_deps"]
    end
    
    subgraph "Build Rules & Macros"
        JAX_BZL["jaxlib/jax.bzl<br/>jax_multiplatform_test<br/>jax_wheel<br/>py_deps"]
        BUILD_TOOLS["jaxlib/tools/BUILD.bazel<br/>build_wheel_tool<br/>jaxlib_wheel<br/>jax_cuda_plugin_wheel"]
    end
    
    subgraph "Package Targets"
        JAX_BUILD["jax/BUILD<br/>:jax library"]
        ROOT_BUILD["BUILD.bazel<br/>:jax_wheel<br/>:jax_sources"]
        JAXLIB_BUILD["jaxlib/BUILD<br/>:jaxlib binaries"]
    end
    
    MODULE --> XLA_WS
    MODULE --> XLA_REV
    WORKSPACE --> XLA_WS
    XLA_WS --> XLA_REV
    
    JAX_BZL --> BUILD_TOOLS
    BUILD_TOOLS --> ROOT_BUILD
    BUILD_TOOLS --> JAX_BUILD
    BUILD_TOOLS --> JAXLIB_BUILD
    
    style XLA_REV fill:#f9f9f9
    style JAX_BZL fill:#f9f9f9
```

**Diagram: Bazel Build System Organization**

The build system uses both legacy `WORKSPACE` and modern `MODULE.bazel` (bzlmod) approaches. Key integration point is XLA version pinning through `third_party/xla/revision.bzl`.

Sources: [WORKSPACE:1-202](), [MODULE.bazel:1-169](), [third_party/xla/workspace.bzl:1-39](), [third_party/xla/revision.bzl:1-26]()

### XLA Version Pinning

JAX pins a specific XLA commit to ensure reproducible builds:

```mermaid
graph LR
    subgraph "Version Control"
        REV["revision.bzl<br/>XLA_COMMIT=11991b81<br/>XLA_SHA256=6bc16cf1"]
        WS["workspace.bzl<br/>tf_http_archive()"]
    end
    
    subgraph "Downloaded XLA"
        ARCHIVE["xla-{commit}.tar.gz"]
        XLA_SRC["@xla repository"]
    end
    
    subgraph "JAX Integration"
        JAX_COMPILE["JAX compilation<br/>uses XLA"]
        JAXLIB["jaxlib binaries<br/>link XLA"]
    end
    
    REV --> WS
    WS --> ARCHIVE
    ARCHIVE --> XLA_SRC
    XLA_SRC --> JAX_COMPILE
    XLA_SRC --> JAXLIB
    
    style REV fill:#f9f9f9
```

**Diagram: XLA Version Pinning Mechanism**

The `XLA_COMMIT` and `XLA_SHA256` constants in [third_party/xla/revision.bzl:24-25]() specify the exact XLA version. This is fetched via `tf_http_archive` in [third_party/xla/workspace.bzl:20-25]().

Sources: [third_party/xla/revision.bzl:17-26](), [third_party/xla/workspace.bzl:19-25]()

### Build Configuration Flags

```mermaid
graph TB
    subgraph "JAX Build Flags"
        BUILD_JAX["//jax:build_jax<br/>values: true/false/wheel"]
        BUILD_JAXLIB["//jax:build_jaxlib<br/>values: true/false/wheel"]
    end
    
    subgraph "Configuration Paths"
        TRUE["build_jax=true<br/>Build from source"]
        FALSE["build_jax=false<br/>Use PyPI wheel"]
        WHEEL["build_jax=wheel<br/>Use local wheel"]
    end
    
    subgraph "Test Dependencies"
        CPU_DEPS["_cpu_test_deps()<br/>jaxlib or py_import"]
        GPU_DEPS["_gpu_test_deps()<br/>cuda plugin deps"]
        TEST_TARGETS["jax_multiplatform_test"]
    end
    
    BUILD_JAX --> TRUE
    BUILD_JAX --> FALSE
    BUILD_JAX --> WHEEL
    
    TRUE --> CPU_DEPS
    FALSE --> CPU_DEPS
    WHEEL --> CPU_DEPS
    
    CPU_DEPS --> TEST_TARGETS
    GPU_DEPS --> TEST_TARGETS
    
    style BUILD_JAX fill:#f9f9f9
```

**Diagram: Build Configuration System**

The flags `build_jax` and `build_jaxlib` control whether JAX/jaxlib are built from source or used as pre-built wheels. This is implemented in [jax/BUILD:36-108]() and used by test infrastructure in [jaxlib/jax.bzl:186-242]().

Sources: [jax/BUILD:36-108](), [jaxlib/jax.bzl:186-242]()

---

## Configuration Management System

JAX provides a comprehensive runtime configuration system through `jax.config`, supporting both global settings and thread-local contexts.

### Configuration State Architecture

```mermaid
graph TB
    subgraph "User API"
        CONFIG["jax.config<br/>Config instance"]
        GETATTR["config.jax_enable_x64<br/>property access"]
        CONTEXT["enable_x64(True)<br/>context manager"]
    end
    
    subgraph "State Management"
        STATE["State[T]<br/>config_ext.Config"]
        GLOBAL["global value<br/>set_global()"]
        LOCAL["thread-local value<br/>swap_local()"]
    end
    
    subgraph "Hook System"
        GLOBAL_HOOK["update_global_hook<br/>Callable[[T], None]"]
        LOCAL_HOOK["update_thread_local_hook<br/>Callable[[T | None], None]"]
    end
    
    subgraph "Backend Integration"
        XLA_CLIENT["xla_client._xla.config<br/>C++ config system"]
        JIT_KEY["include_in_jit_key<br/>compilation cache"]
        TRACE_CTX["include_in_trace_context<br/>trace tracking"]
    end
    
    CONFIG --> GETATTR
    CONFIG --> CONTEXT
    GETATTR --> STATE
    CONTEXT --> STATE
    
    STATE --> GLOBAL
    STATE --> LOCAL
    
    STATE --> GLOBAL_HOOK
    STATE --> LOCAL_HOOK
    
    STATE --> XLA_CLIENT
    STATE --> JIT_KEY
    STATE --> TRACE_CTX
    
    style STATE fill:#f9f9f9
    style XLA_CLIENT fill:#f9f9f9
```

**Diagram: Configuration State Architecture**

The configuration system uses `State` objects [jax/_src/config.py:239-298]() that wrap C++ config storage [jax/_src/config.py:35]() and support both global and thread-local values with optional hooks.

Sources: [jax/_src/config.py:103-158](), [jax/_src/config.py:239-298](), [jax/_src/config.py:300-333]()

### Configuration Option Types

| Function | Type | Default Handling | Example |
|----------|------|------------------|---------|
| `bool_state()` | Boolean | Environment variable `JAX_*` | `jax_enable_x64` |
| `enum_state()` | String enum | Environment variable | `jax_default_prng_impl` |
| `optional_enum_state()` | String or None | Environment variable | `jax_platforms` |
| `enum_class_state()` | Enum class | Environment variable | `EffortLevel` |

Sources: [jax/_src/config.py:344-436](), [jax/_src/config.py:438-505](), [jax/_src/config.py:507-563](), [jax/_src/config.py:565-632]()

### Configuration Creation Pattern

```python
# Example from config.py
jax_enable_x64 = bool_state(
    name='jax_enable_x64',
    default=False,
    help='Enable 64-bit types...',
    update_global_hook=_update_x64_global,
    update_thread_local_hook=_update_x64_thread_local,
    include_in_jit_key=True,
)
```

Each configuration option is created via helper functions that:
1. Parse environment variables using `bool_env()` or `os.getenv()` [jax/_src/config.py:65-88]()
2. Create a `State` instance with hooks [jax/_src/config.py:239-273]()
3. Register with the `Config` singleton [jax/_src/config.py:134-138]()
4. Expose as a property [jax/_src/config.py:434]()

Sources: [jax/_src/config.py:344-436](), [jax/_src/config.py:65-88]()

### Absl Flags Integration

```mermaid
graph LR
    subgraph "JAX Config"
        JAX_STATE["State instances<br/>in config._value_holders"]
        META["config.meta<br/>type and help info"]
    end
    
    subgraph "Absl Integration"
        CONFIG_WITH_ABSL["config.config_with_absl()<br/>called at startup"]
        DEFINE["absl_flags.DEFINE_bool/enum<br/>creates flags"]
        PARSE["FLAGS parsing<br/>argv processing"]
    end
    
    subgraph "Flag Updates"
        COMPLETE["complete_absl_config()<br/>after flag parsing"]
        UPDATE["holder._set(flag.value)<br/>if flag.present"]
    end
    
    JAX_STATE --> CONFIG_WITH_ABSL
    META --> CONFIG_WITH_ABSL
    CONFIG_WITH_ABSL --> DEFINE
    DEFINE --> PARSE
    PARSE --> COMPLETE
    COMPLETE --> UPDATE
    UPDATE --> JAX_STATE
    
    style CONFIG_WITH_ABSL fill:#f9f9f9
```

**Diagram: Absl Flags Integration Flow**

The `config_with_absl()` method [jax/_src/config.py:140-179]() registers JAX config options as absl flags, allowing command-line configuration via `--jax_enable_x64=true` style arguments.

Sources: [jax/_src/config.py:140-179](), [jax/_src/config.py:181-196]()

---

## Version Management and Release Process

JAX uses a sophisticated version string generation system that adapts to different build contexts (development, nightly, release).

### Version String Construction

```mermaid
graph TB
    subgraph "Version Sources"
        BASE["_version = '0.9.1'<br/>jax/version.py:24"]
        RELEASE["_release_version<br/>None or set by build"]
        GIT["_git_hash<br/>None or set by build"]
    end
    
    subgraph "Environment Variables"
        ENV_SUFFIX["WHEEL_VERSION_SUFFIX"]
        ENV_RELEASE["JAX_RELEASE/JAXLIB_RELEASE"]
        ENV_NIGHTLY["JAX_NIGHTLY/JAXLIB_NIGHTLY"]
        ENV_CUSTOM["JAX_CUSTOM_VERSION_SUFFIX"]
    end
    
    subgraph "Version Calculation"
        CHECK_RELEASE{"_release_version set?"}
        CHECK_SUFFIX{"WHEEL_VERSION_SUFFIX?"}
        CHECK_ENV{"JAX_RELEASE?"}
        CHECK_NIGHTLY{"JAX_NIGHTLY?"}
        GIT_VER["_version_from_git_tree()<br/>dev{date}+{hash}"]
        DATE_VER["_version_from_todays_date()<br/>dev{date}"]
    end
    
    subgraph "Output"
        FINAL["__version__<br/>0.9.1.dev20250120+ge58560f"]
    end
    
    BASE --> CHECK_RELEASE
    RELEASE --> CHECK_RELEASE
    
    CHECK_RELEASE -->|Yes| FINAL
    CHECK_RELEASE -->|No| CHECK_SUFFIX
    
    ENV_SUFFIX --> CHECK_SUFFIX
    CHECK_SUFFIX -->|Yes| FINAL
    CHECK_SUFFIX -->|No| CHECK_ENV
    
    ENV_RELEASE --> CHECK_ENV
    CHECK_ENV -->|Yes| FINAL
    CHECK_ENV -->|No| CHECK_NIGHTLY
    
    ENV_NIGHTLY --> CHECK_NIGHTLY
    CHECK_NIGHTLY -->|Yes| DATE_VER
    CHECK_NIGHTLY -->|No| GIT_VER
    
    DATE_VER --> FINAL
    GIT_VER --> FINAL
    ENV_CUSTOM --> GIT_VER
    
    style CHECK_RELEASE fill:#f9f9f9
    style FINAL fill:#f9f9f9
```

**Diagram: Version String Construction Logic**

The version calculation in `_get_version_string()` [jax/version.py:33-40]() follows a priority chain: release version → environment suffix → release flag → nightly flag → git tree → today's date.

Sources: [jax/version.py:24-69](), [jax/version.py:33-40](), [jax/version.py:48-69](), [jax/version.py:72-93]()

### Jaxlib Compatibility

JAX maintains compatibility requirements with jaxlib versions:

```python
# From version.py
_minimum_jaxlib_version = '0.9.0'

# From setup.py
install_requires=[
    f'jaxlib >={_minimum_jaxlib_version}, <={_jax_version}',
    # ... other deps
]
```

The version bounds are defined in [jax/version.py:159]() and used in [setup.py:64]() to ensure compatible jaxlib versions. For pre-release builds, "rc0" suffix is appended [setup.py:44-46]().

Sources: [jax/version.py:159](), [setup.py:22-46](), [setup.py:63-69]()

### Build-Time Version Injection

```mermaid
graph LR
    subgraph "Setup Process"
        SETUP["setup.py<br/>_build_py/_sdist"]
        VERSION_MODULE["load_version_module()"]
        CMDCLASS["_get_cmdclass()"]
    end
    
    subgraph "Version Writing"
        GET_VER["_get_version_for_build()"]
        WRITE["_write_version(fname)<br/>replace _release_version"]
        BUILD_DIR["build tree<br/>version.py modified"]
    end
    
    subgraph "Environment Context"
        ENV_BUILD["JAX_RELEASE=1<br/>JAX_NIGHTLY=1<br/>WHEEL_VERSION_SUFFIX"]
        GIT_HASH["JAX_GIT_HASH"]
    end
    
    SETUP --> VERSION_MODULE
    VERSION_MODULE --> CMDCLASS
    CMDCLASS --> GET_VER
    ENV_BUILD --> GET_VER
    GET_VER --> WRITE
    GIT_HASH --> WRITE
    WRITE --> BUILD_DIR
    
    style GET_VER fill:#f9f9f9
    style WRITE fill:#f9f9f9
```

**Diagram: Build-Time Version Injection Process**

During wheel building, `setup.py` loads the version module [setup.py:28-33](), calculates the build version [jax/version.py:72-93](), and writes it into the source tree [jax/version.py:102-122]() via custom build commands [jax/version.py:124-155]().

Sources: [setup.py:28-38](), [jax/version.py:72-93](), [jax/version.py:102-122](), [jax/version.py:124-155]()

---

## Package and Distribution System

JAX is distributed as multiple wheel packages: `jax` (Python code), `jaxlib` (compiled binaries), and platform-specific plugin wheels (CUDA, ROCm).

### Wheel Package Architecture

```mermaid
graph TB
    subgraph "Core Packages"
        JAX_WHL["jax wheel<br/>Pure Python<br/>jax/*.py"]
        JAXLIB_WHL["jaxlib wheel<br/>Platform-specific<br/>_jax.so, libjax_common.so"]
    end
    
    subgraph "Plugin Packages"
        CUDA12["jax-cuda12-plugin<br/>CUDA 12.x support<br/>_cuda12_plugin.so"]
        CUDA13["jax-cuda13-plugin<br/>CUDA 13.x support<br/>_cuda13_plugin.so"]
        ROCM["jax-rocm7-plugin<br/>ROCm 7.x support<br/>_rocm_plugin.so"]
    end
    
    subgraph "Optional Extras"
        WITH_CUDA["[with-cuda]<br/>CUDA redistributions<br/>libcudart, libcublas, etc"]
        LOCAL["[cuda12-local]<br/>Use system CUDA"]
    end
    
    subgraph "Dependencies"
        ML_DTYPES["ml_dtypes>=0.5.0"]
        NUMPY["numpy>=2.0"]
        SCIPY["scipy>=1.13"]
        OPT_EINSUM["opt_einsum"]
    end
    
    JAX_WHL -->|requires| JAXLIB_WHL
    JAX_WHL -->|requires| ML_DTYPES
    JAX_WHL -->|requires| NUMPY
    JAX_WHL -->|requires| SCIPY
    JAX_WHL -->|requires| OPT_EINSUM
    
    CUDA12 -->|optional| WITH_CUDA
    CUDA12 -->|optional| LOCAL
    
    style JAX_WHL fill:#f9f9f9
    style JAXLIB_WHL fill:#f9f9f9
```

**Diagram: JAX Package Distribution Structure**

The package architecture separates Python code (`jax`) from compiled binaries (`jaxlib`) and hardware-specific plugins. Dependencies are specified in [setup.py:63-69]() and extras in [setup.py:70-131]().

Sources: [setup.py:51-143](), [setup.py:63-69](), [setup.py:89-102]()

### Wheel Build Targets

| Target | Purpose | Output | Platform-Specific |
|--------|---------|--------|-------------------|
| `:jax_wheel` | JAX Python package | `jax-{version}-py3-none-any.whl` | No |
| `:jaxlib_wheel` | Core binaries | `jaxlib-{version}-{platform}.whl` | Yes |
| `:jax_cuda12_plugin_wheel` | CUDA 12 support | `jax_cuda12_plugin-{version}.whl` | Yes |
| `:jax_cuda12_pjrt_wheel` | CUDA 12 PJRT | `jax_cuda12_pjrt-{version}.whl` | Yes |
| `:jax_rocm_plugin_wheel` | ROCm support | `jax_rocm7_plugin-{version}.whl` | Yes |

Sources: [BUILD.bazel:27-117](), [jaxlib/tools/BUILD.bazel:138-182](), [jaxlib/tools/BUILD.bazel:283-349]()

### Build Process

```mermaid
graph TB
    subgraph "Source Collection"
        WHEEL_SRC["wheel_sources()<br/>py_srcs, data_srcs, static_srcs"]
        JAX_SRC["jax_sources target<br/>collects //jax tree"]
        JAXLIB_SRC["jaxlib_sources target<br/>collects //jaxlib binaries"]
    end
    
    subgraph "Wheel Building"
        BUILD_TOOL["build_wheel_tool<br/>py_binary"]
        BUILD_SCRIPT["build_wheel.py<br/>uses setuptools"]
        SETUP_PY["setup.py<br/>package metadata"]
    end
    
    subgraph "Wheel Assembly"
        JAX_WHEEL["jax_wheel rule<br/>bazel macro"]
        PLATFORM_TAG["platform_tags.py<br/>manylinux_2_27_x86_64"]
        VERSION_INJECT["_write_version()<br/>inject build version"]
    end
    
    subgraph "Output"
        DIST["dist/ directory<br/>.whl files"]
    end
    
    WHEEL_SRC --> JAX_SRC
    WHEEL_SRC --> JAXLIB_SRC
    
    JAX_SRC --> JAX_WHEEL
    JAXLIB_SRC --> JAX_WHEEL
    
    BUILD_TOOL --> BUILD_SCRIPT
    BUILD_SCRIPT --> SETUP_PY
    SETUP_PY --> VERSION_INJECT
    
    JAX_WHEEL --> BUILD_TOOL
    JAX_WHEEL --> PLATFORM_TAG
    
    JAX_WHEEL --> DIST
    
    style JAX_WHEEL fill:#f9f9f9
```

**Diagram: Wheel Build Process Flow**

The build process uses the `wheel_sources` macro [BUILD.bazel:28-93]() to collect files, then `jax_wheel` macro [jaxlib/jax.bzl:2267-2342]() to build wheels via `build_wheel.py` [jaxlib/tools/BUILD.bazel:139-150]().

Sources: [BUILD.bazel:28-93](), [jaxlib/tools/BUILD.bazel:138-150](), [jaxlib/tools/build_wheel.py:1-19]()

### GPU Plugin Wheel Build

GPU plugins have specialized build scripts:

```mermaid
graph TB
    subgraph "Plugin Components"
        PLUGIN_SO["_cuda12_plugin.so<br/>GPU runtime library"]
        PJRT_SO["_pjrt_cuda.so<br/>PJRT plugin"]
        KERNELS["GPU kernels<br/>compiled PTX/CUBIN"]
    end
    
    subgraph "Build Scripts"
        GPU_PLUGIN["build_gpu_plugin_wheel.py<br/>plugin package builder"]
        GPU_KERNELS["build_gpu_kernels_wheel.py<br/>kernels package builder"]
        BUILD_UTILS["build_utils.py<br/>shared utilities"]
    end
    
    subgraph "Dependencies"
        NVIDIA_DEPS["nvidia-requirements.txt<br/>CUDA redistributions"]
        VERSION_DATA["nvidia_wheel_versions_data<br/>version mapping"]
        SETUP_UTIL["setup_py_nvidia_dependencies_util<br/>from XLA"]
    end
    
    subgraph "Output Packages"
        PLUGIN_WHL["jax-cuda12-plugin wheel<br/>with [with-cuda] extra"]
        KERNELS_WHL["jax-cuda12-kernels wheel<br/>kernel binaries"]
    end
    
    PLUGIN_SO --> GPU_PLUGIN
    PJRT_SO --> GPU_PLUGIN
    KERNELS --> GPU_KERNELS
    
    GPU_PLUGIN --> BUILD_UTILS
    GPU_KERNELS --> BUILD_UTILS
    
    NVIDIA_DEPS --> VERSION_DATA
    VERSION_DATA --> SETUP_UTIL
    SETUP_UTIL --> GPU_PLUGIN
    
    GPU_PLUGIN --> PLUGIN_WHL
    GPU_KERNELS --> KERNELS_WHL
    
    style GPU_PLUGIN fill:#f9f9f9
    style GPU_KERNELS fill:#f9f9f9
```

**Diagram: GPU Plugin Wheel Build System**

GPU plugins are built with specialized scripts [jaxlib/tools/build_gpu_plugin_wheel.py:1-80]() and [jaxlib/tools/build_gpu_kernels_wheel.py:1-50]() that handle CUDA/ROCm-specific dependencies and version management.

Sources: [jaxlib/tools/build_gpu_plugin_wheel.py:1-152](), [jaxlib/tools/build_gpu_kernels_wheel.py:1-143](), [jaxlib/tools/build_utils.py:1-30]()

---

## Testing Framework

JAX uses a multi-backend testing infrastructure that runs tests across CPU, GPU, and TPU platforms with backend-specific configurations.

### Test Macro System

```mermaid
graph TB
    subgraph "Test Definition"
        USER_TEST["test file<br/>foo_test.py"]
        TEST_MACRO["jax_multiplatform_test<br/>name, srcs, deps"]
    end
    
    subgraph "Backend Configuration"
        ENABLE_BACKENDS["enable_backends<br/>['cpu', 'gpu', 'tpu']"]
        ENABLE_CONFIGS["enable_configs<br/>['gpu_h100', 'tpu_v5e']"]
        DISABLE_CONFIGS["disable_configs<br/>exclude specific configs"]
    end
    
    subgraph "Test Variants"
        CPU_TEST["foo_test_cpu"]
        GPU_TEST["foo_test_gpu"]
        TPU_TEST["foo_test_tpu"]
        GPU_H100["foo_test_gpu_h100"]
    end
    
    subgraph "Dependencies"
        CPU_DEPS["_cpu_test_deps()<br/>jaxlib"]
        GPU_DEPS["_gpu_test_deps()<br/>cuda plugins"]
        JAX_DEPS["_get_jax_test_deps()<br/>jax package"]
    end
    
    subgraph "Execution"
        BACKEND_SUITE["backend test suites<br/>:cpu_tests, :gpu_tests"]
        SHARD_COUNT["shard_count<br/>parallel execution"]
    end
    
    USER_TEST --> TEST_MACRO
    TEST_MACRO --> ENABLE_BACKENDS
    TEST_MACRO --> ENABLE_CONFIGS
    TEST_MACRO --> DISABLE_CONFIGS
    
    ENABLE_BACKENDS --> CPU_TEST
    ENABLE_BACKENDS --> GPU_TEST
    ENABLE_BACKENDS --> TPU_TEST
    ENABLE_CONFIGS --> GPU_H100
    
    CPU_TEST --> CPU_DEPS
    GPU_TEST --> GPU_DEPS
    TPU_TEST --> CPU_DEPS
    
    CPU_DEPS --> JAX_DEPS
    GPU_DEPS --> JAX_DEPS
    
    CPU_TEST --> BACKEND_SUITE
    GPU_TEST --> BACKEND_SUITE
    TPU_TEST --> BACKEND_SUITE
    
    TEST_MACRO --> SHARD_COUNT
    
    style TEST_MACRO fill:#f9f9f9
    style BACKEND_SUITE fill:#f9f9f9
```

**Diagram: Multi-Backend Test Infrastructure**

The `jax_multiplatform_test` macro [jaxlib/jax.bzl:245-449]() generates multiple test variants for different backends and configurations, with appropriate dependencies and sharding.

Sources: [jaxlib/jax.bzl:245-449](), [jaxlib/jax.bzl:186-210](), [jaxlib/jax.bzl:212-242]()

### Test Suite Generation

```mermaid
graph LR
    subgraph "Generator Macro"
        GEN["jax_generate_backend_suites()<br/>automatic suite creation"]
    end
    
    subgraph "Generated Suites"
        CPU_SUITE[":cpu_tests<br/>tags=['cpu']"]
        GPU_SUITE[":gpu_tests<br/>tags=['gpu']"]
        TPU_SUITE[":tpu_tests<br/>tags=['tpu']"]
        ALL["test suite aggregation"]
    end
    
    subgraph "Test Discovery"
        TAGS["test tags<br/>from test definitions"]
        BACKENDS["ALL_BACKENDS<br/>['cpu', 'gpu', 'tpu']"]
    end
    
    GEN --> TAGS
    GEN --> BACKENDS
    
    TAGS --> CPU_SUITE
    TAGS --> GPU_SUITE
    TAGS --> TPU_SUITE
    
    CPU_SUITE --> ALL
    GPU_SUITE --> ALL
    TPU_SUITE --> ALL
    
    style GEN fill:#f9f9f9
```

**Diagram: Test Suite Generation**

The `jax_generate_backend_suites` macro [jaxlib/jax.bzl:451-464]() automatically creates test suites for each backend by collecting tests with appropriate tags. Used in [tests/BUILD:32]().

Sources: [jaxlib/jax.bzl:451-464](), [tests/BUILD:32]()

### Backend-Specific Test Configuration

Example test configuration from `tests/BUILD`:

```python
jax_multiplatform_test(
    name = "api_test",
    srcs = ["api_test.py"],
    enable_configs = ["tpu_v3_x4"],
    shard_count = {
        "cpu": 5,
        "gpu": 5,
        "tpu": 5,
    },
    deps = py_deps(["absl/testing", "numpy"]),
)
```

Configuration options:
- `enable_backends`: Explicit backend list [jaxlib/jax.bzl:254]()
- `enable_configs`: Specific hardware configs [jaxlib/jax.bzl:258]()
- `disable_configs`: Exclude configs [jaxlib/jax.bzl:257]()
- `shard_count`: Parallel test shards [jaxlib/jax.bzl:252]()
- `backend_tags`: Backend-specific tags [jaxlib/jax.bzl:256]()

Sources: [tests/BUILD:34-50](), [jaxlib/jax.bzl:245-260]()

### Test Dependencies Management

```mermaid
graph TB
    subgraph "Dependency Resolution"
        GET_DEPS["_get_jax_test_deps(deps)<br/>resolve jax deps"]
        BUILD_JAX_FLAG["--//jax:build_jax flag"]
    end
    
    subgraph "JAX Source Path"
        BUILD_TRUE["build_jax=true<br/>use source deps"]
        SOURCE_DEPS["//jax build targets<br/>+ pypi transitive deps"]
    end
    
    subgraph "JAX Wheel Path"
        BUILD_FALSE["build_jax=false<br/>use PyPI wheel"]
        BUILD_WHEEL["build_jax=wheel<br/>use local wheel"]
        JAX_WHEEL_DEP["//:jax_wheel_with_internal_test_util"]
        JAX_PY_IMPORT["//:jax_py_import"]
    end
    
    subgraph "Common Transitive"
        TRANSITIVE["ml_dtypes, scipy<br/>opt_einsum, flatbuffers<br/>+ test-specific deps"]
    end
    
    GET_DEPS --> BUILD_JAX_FLAG
    BUILD_JAX_FLAG --> BUILD_TRUE
    BUILD_JAX_FLAG --> BUILD_FALSE
    BUILD_JAX_FLAG --> BUILD_WHEEL
    
    BUILD_TRUE --> SOURCE_DEPS
    BUILD_FALSE --> JAX_WHEEL_DEP
    BUILD_WHEEL --> JAX_PY_IMPORT
    
    SOURCE_DEPS --> TRANSITIVE
    JAX_WHEEL_DEP --> TRANSITIVE
    JAX_PY_IMPORT --> TRANSITIVE
    
    style GET_DEPS fill:#f9f9f9
```

**Diagram: Test Dependency Resolution**

Test dependencies are resolved based on the `build_jax` flag, either using source targets or wheel imports, with transitive dependencies added [jaxlib/jax.bzl:212-242]().

Sources: [jaxlib/jax.bzl:212-242](), [jaxlib/jax.bzl:166-184]()

---

## Dependency Management

JAX manages dependencies through multiple mechanisms: Python package dependencies, XLA version pinning, and hardware-specific plugin dependencies.

### Python Dependency Mapping

```mermaid
graph TB
    subgraph "Dependency Registry"
        PY_DEPS["_py_deps dict<br/>package -> bazel targets"]
    end
    
    subgraph "Core Dependencies"
        NUMPY["numpy -> @pypi//numpy"]
        ML_DTYPES["ml_dtypes -> @pypi//ml_dtypes"]
        SCIPY["scipy -> @pypi//scipy"]
        OPT_EINSUM["opt_einsum -> @pypi//opt_einsum"]
    end
    
    subgraph "Optional Dependencies"
        TENSORFLOW["tensorflow -> @pypi//tensorflow<br/>excluded in 3.13-ft, 3.14*"]
        TENSORSTORE["tensorstore -> @pypi//tensorstore"]
        CLOUDPICKLE["cloudpickle -> @pypi//cloudpickle"]
        ZSTANDARD["zstandard<br/>excluded in 3.13+, 3.14*"]
    end
    
    subgraph "Test Dependencies"
        ABSL["absl/* -> @pypi//absl_py"]
        HYPOTHESIS["hypothesis -> @pypi//hypothesis"]
        PORTPICKER["portpicker -> @pypi//portpicker"]
    end
    
    subgraph "Helper Functions"
        GET_OPTIONAL["get_optional_dep()<br/>check Python version"]
        PY_DEPS_FN["py_deps(package)<br/>return targets"]
    end
    
    PY_DEPS --> NUMPY
    PY_DEPS --> ML_DTYPES
    PY_DEPS --> SCIPY
    PY_DEPS --> OPT_EINSUM
    
    PY_DEPS --> TENSORFLOW
    PY_DEPS --> TENSORSTORE
    PY_DEPS --> CLOUDPICKLE
    PY_DEPS --> ZSTANDARD
    
    PY_DEPS --> ABSL
    PY_DEPS --> HYPOTHESIS
    PY_DEPS --> PORTPICKER
    
    GET_OPTIONAL --> TENSORFLOW
    GET_OPTIONAL --> ZSTANDARD
    
    PY_DEPS_FN --> PY_DEPS
    
    style PY_DEPS fill:#f9f9f9
    style PY_DEPS_FN fill:#f9f9f9
```

**Diagram: Python Dependency Resolution System**

The `py_deps()` function [jaxlib/jax.bzl:116-127]() maps package names to Bazel targets using the `_py_deps` dictionary [jaxlib/jax.bzl:80-108](), with version-specific handling via `get_optional_dep()` [jaxlib/jax.bzl:72-78]().

Sources: [jaxlib/jax.bzl:72-127](), [jaxlib/jax.bzl:80-108]()

### Requirements Lock Files

JAX maintains separate requirements lock files for each Python version:

| File | Python Version | Purpose |
|------|---------------|---------|
| `requirements_lock_3_11.txt` | 3.11 | Standard dependencies |
| `requirements_lock_3_12.txt` | 3.12 | Standard dependencies |
| `requirements_lock_3_13.txt` | 3.13 | Standard dependencies |
| `requirements_lock_3_14.txt` | 3.14 | Standard dependencies |
| `requirements_lock_3_13_ft.txt` | 3.13 free-threaded | Free-threading build |
| `requirements_lock_3_14_ft.txt` | 3.14 free-threaded | Free-threading build |

These are referenced in [WORKSPACE:66-72]() and [MODULE.bazel:110-125]() for hermetic Python builds.

Sources: [WORKSPACE:50-73](), [MODULE.bazel:96-128]()

### XLA Dependency Integration

```mermaid
graph TB
    subgraph "XLA Source Control"
        XLA_COMMIT["XLA_COMMIT<br/>11991b81799e9f54"]
        XLA_SHA256["XLA_SHA256<br/>6bc16cf102ea9666"]
        REV_FILE["third_party/xla/revision.bzl"]
    end
    
    subgraph "Repository Setup"
        WS_FUNC["repo() in workspace.bzl<br/>tf_http_archive()"]
        ARCHIVE_URL["github.com/openxla/xla<br/>/archive/{commit}.tar.gz"]
        XLA_REPO["@xla repository<br/>extracted source"]
    end
    
    subgraph "XLA Workspace Files"
        XLA_WS0["@xla//:workspace0.bzl"]
        XLA_WS1["@xla//:workspace1.bzl"]
        XLA_WS2["@xla//:workspace2.bzl"]
        XLA_WS3["@xla//:workspace3.bzl"]
        XLA_WS4["@xla//:workspace4.bzl"]
    end
    
    subgraph "JAX Integration"
        JAXLIB_DEPS["//jaxlib dependencies<br/>link XLA libraries"]
        COMPILE_TARGETS["JAX compilation<br/>uses XLA compiler"]
    end
    
    XLA_COMMIT --> REV_FILE
    XLA_SHA256 --> REV_FILE
    REV_FILE --> WS_FUNC
    
    WS_FUNC --> ARCHIVE_URL
    ARCHIVE_URL --> XLA_REPO
    
    XLA_REPO --> XLA_WS0
    XLA_REPO --> XLA_WS1
    XLA_REPO --> XLA_WS2
    XLA_REPO --> XLA_WS3
    XLA_REPO --> XLA_WS4
    
    XLA_WS0 --> JAXLIB_DEPS
    XLA_WS0 --> COMPILE_TARGETS
    
    style REV_FILE fill:#f9f9f9
    style XLA_REPO fill:#f9f9f9
```

**Diagram: XLA Dependency Integration**

XLA is pinned via commit hash and checksum [third_party/xla/revision.bzl:24-25](), downloaded via `tf_http_archive` [third_party/xla/workspace.bzl:20-25](), and its workspace files are loaded sequentially [WORKSPACE:8-96]().

Sources: [third_party/xla/revision.bzl:17-26](), [third_party/xla/workspace.bzl:16-38](), [WORKSPACE:1-202]()

### GPU Plugin Dependencies

GPU plugins have complex dependency chains including CUDA redistributions:

```mermaid
graph TB
    subgraph "Plugin Package"
        PLUGIN["jax-cuda12-plugin"]
        WITH_CUDA["[with-cuda] extra"]
        LOCAL["[cuda12-local] extra"]
    end
    
    subgraph "CUDA Redistributions"
        NVIDIA_REQ["nvidia-requirements.txt<br/>version specifications"]
        NVIDIA_VERS["@nvidia_wheel_versions<br/>version repository"]
        CUDA_DEPS["cuda-cudart<br/>cuda-cublas<br/>cuda-cufft<br/>cuda-cusolver, etc"]
    end
    
    subgraph "Plugin Binaries"
        PLUGIN_SO["_cuda12_plugin.so<br/>runtime library"]
        PJRT_SO["_pjrt_cuda.so<br/>PJRT plugin"]
    end
    
    subgraph "Dependency Resolution"
        SETUP_UTIL["setup_py_nvidia_dependencies_util<br/>from XLA"]
        GET_DEPS["get_nvidia_dependencies()<br/>runtime resolution"]
    end
    
    PLUGIN --> WITH_CUDA
    PLUGIN --> LOCAL
    
    WITH_CUDA --> CUDA_DEPS
    
    NVIDIA_REQ --> NVIDIA_VERS
    NVIDIA_VERS --> SETUP_UTIL
    SETUP_UTIL --> GET_DEPS
    GET_DEPS --> CUDA_DEPS
    
    PLUGIN_SO --> PLUGIN
    PJRT_SO --> PLUGIN
    
    style PLUGIN fill:#f9f9f9
    style SETUP_UTIL fill:#f9f9f9
```

**Diagram: GPU Plugin Dependency System**

GPU plugins use `nvidia-requirements.txt` to specify CUDA redistribution versions, which are resolved via `setup_py_nvidia_dependencies_util` [jaxlib/tools/build_utils.py:29]() and included in the `[with-cuda]` extra.

Sources: [jaxlib/tools/build_gpu_plugin_wheel.py:20-80](), [WORKSPACE:127-134]()

### External Test Dependencies

For ROCm testing, external dependencies are managed via repository rules:

```python
# From workspace.bzl
external_deps_repository(name = "rocm_external_test_deps")
```

This generates a `.bzl` file with `EXTERNAL_DEPS` list [third_party/external_deps/workspace.bzl:29-62](), used in test targets [tests/pallas/BUILD:25]().

Sources: [third_party/external_deps/workspace.bzl:29-62](), [WORKSPACE:105](), [tests/pallas/BUILD:25]()

---

## Summary

JAX's system infrastructure integrates multiple components:

1. **Bazel Build System**: Modular build using `MODULE.bazel` with XLA pinned to specific commits via `third_party/xla/revision.bzl`

2. **Configuration Management**: Thread-safe `State[T]` objects with global/local values, hooks, and absl flags integration via `jax.config`

3. **Version Management**: Dynamic version string generation adapting to development/nightly/release contexts, with jaxlib compatibility constraints

4. **Package Distribution**: Multiple wheel types (jax, jaxlib, GPU plugins) with platform-specific builds and optional CUDA redistributions

5. **Testing Framework**: Multi-backend test infrastructure using `jax_multiplatform_test` macro with automatic suite generation and dependency resolution

6. **Dependency Management**: Hermetic Python dependencies via lock files, XLA version pinning, and hardware-specific plugin dependencies

The infrastructure supports reproducible builds, multi-platform testing, and flexible deployment options across different hardware backends.

---

# Page: Configuration and Version Management

# Configuration and Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [WORKSPACE](WORKSPACE)
- [docs/jax.rst](docs/jax.rst)
- [jax/__init__.py](jax/__init__.py)
- [jax/_src/config.py](jax/_src/config.py)
- [jax/tools/colab_tpu.py](jax/tools/colab_tpu.py)
- [jax/version.py](jax/version.py)
- [jaxlib/jax_python_wheel.bzl](jaxlib/jax_python_wheel.bzl)
- [setup.py](setup.py)
- [tests/version_test.py](tests/version_test.py)

</details>



This document covers JAX's configuration system (`jax.config`) and version management (`jax.version`), which together control runtime behavior, feature flags, and package versioning. The configuration system provides a unified interface for controlling behavior through environment variables, command-line flags, and programmatic APIs with support for both global and thread-local state. The version system handles JAX's effort-based versioning and compatibility management with jaxlib.

For information about the build system architecture, see page 9.2. For package structure, see page 10.1.

## Configuration System Architecture

JAX's configuration system is built around a centralized `Config` class ([jax/_src/config.py:103-232]()) that manages typed configuration options with support for environment variables, ABSL flags, and thread-local state. The system is accessed through the global `config` object exported from `jax.config`.

### Core Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        A["Environment Variables<br/>JAX_ENABLE_X64"]
        B["Command Line Flags<br/>--jax_enable_x64"]
        C["Programmatic API<br/>config.update()"]
    end
    
    subgraph "Core Configuration System"
        D["Config class"]
        E["State[T] objects"]
        F["StateContextManager"]
        G["ABSL Integration"]
    end
    
    subgraph "Configuration Factories"
        H["bool_state()"]
        I["enum_state()"]
        J["int_state()"]
        K["float_state()"]
        L["string_state()"]
    end
    
    subgraph "Runtime Usage"
        M["config.jax_enable_x64<br/>Global State"]
        N["Thread-Local State"]
        O["with enable_x64():<br/>Context Managers"]
        P["trace_context()<br/>Cache Keys"]
    end
    
    A --> D
    B --> G
    C --> D
    G --> D
    
    D --> E
    E --> F
    
    H --> E
    I --> E
    J --> E
    K --> E
    L --> E
    
    E --> M
    E --> N
    F --> O
    E --> P
```

Sources: [jax/_src/config.py:103-232](), [jax/_src/config.py:239-273]()

The configuration system provides a three-layer architecture where configuration sources feed into the core system through typed factory functions, creating `State` objects that manage both global and thread-local values accessible via properties and context managers.

### Configuration State Management

```mermaid
graph TB
    subgraph "State Management Classes"
        A["Config"]
        B["State[T]"]
        C["StateContextManager"]
        D["ValueHolder Protocol"]
    end
    
    subgraph "State Operations"
        E["Global State"]
        F["Thread-Local State"]
        G["Context Changes"]
        H["Validation"]
    end
    
    subgraph "Integration Points"
        I["trace_context()"]
        J["ABSL Flags"]
        K["Environment Variables"]
        L["Hook Functions"]
    end
    
    A --> B
    B --> C
    B --> D
    
    B --> E
    B --> F
    C --> G
    B --> H
    
    E --> I
    F --> I
    B --> J
    B --> K
    B --> L
```

Sources: [jax/_src/config.py:267-324](), [jax/_src/config.py:326-358]()

## Commonly Used Configuration Options

JAX exposes numerous configuration options that control compilation, execution, and debugging behavior. These are accessed via `jax.config` properties and context managers.

### Compilation and Execution Options

| Configuration Name | Type | Default | Description | Environment Variable |
|-------------------|------|---------|-------------|---------------------|
| `jax_enable_x64` | bool | False | Enable 64-bit precision | `JAX_ENABLE_X64` |
| `jax_disable_jit` | bool | False | Disable JIT compilation | `JAX_DISABLE_JIT` |
| `jax_platforms` | str | "" | Comma-separated list of platforms | `JAX_PLATFORMS` |
| `jax_default_device` | Device | None | Default device for computations | - |
| `jax_default_matmul_precision` | str | "default" | Matmul precision (default/high/highest) | `JAX_DEFAULT_MATMUL_PRECISION` |

Sources: [jax/_src/config.py](), [jax/__init__.py:47-76]()

### Debugging and Validation Options

| Configuration Name | Type | Default | Description | Environment Variable |
|-------------------|------|---------|-------------|---------------------|
| `jax_debug_nans` | bool | False | Check for NaN values | `JAX_DEBUG_NANS` |
| `jax_debug_infs` | bool | False | Check for Inf values | `JAX_DEBUG_INFS` |
| `jax_log_compiles` | bool | False | Log JIT compilations | `JAX_LOG_COMPILES` |
| `jax_check_tracer_leaks` | bool | False | Check for leaked tracers | `JAX_CHECK_TRACER_LEAKS` |
| `jax_explain_cache_misses` | bool | False | Explain JIT cache misses | `JAX_EXPLAIN_CACHE_MISSES` |

Sources: [jax/_src/config.py](), [jax/__init__.py:47-76]()

### PRNG and Random Number Generation

| Configuration Name | Type | Default | Description | Environment Variable |
|-------------------|------|---------|-------------|---------------------|
| `jax_default_prng_impl` | str | "threefry2x32" | Default PRNG implementation | `JAX_DEFAULT_PRNG_IMPL` |
| `jax_threefry_partitionable` | bool | True | Use partitionable Threefry PRNG | `JAX_THREEFRY_PARTITIONABLE` |
| `jax_enable_custom_prng` | bool | False | Enable custom PRNG keys | `JAX_ENABLE_CUSTOM_PRNG` |

Sources: [jax/_src/config.py](), [CHANGELOG.md:467-476]()

### Sharding and Distribution Options

| Configuration Name | Type | Default | Description | Environment Variable |
|-------------------|------|---------|-------------|---------------------|
| `jax_use_shardy_partitioner` | bool | True | Use Shardy instead of GSPMD | `JAX_USE_SHARDY_PARTITIONER` |
| `jax_pmap_no_rank_reduction` | bool | True | Disable rank reduction in pmap | `JAX_PMAP_NO_RANK_REDUCTION` |

Sources: [jax/_src/config.py](), [CHANGELOG.md:210-216]()

## Configuration Option Types

JAX provides factory functions for creating different types of configuration options, each with specific validation and conversion logic.

| Function | Type | Environment Support | Validation |
|----------|------|-------------------|------------|
| `bool_state` | `bool` | Yes (via `bool_env`) | Type checking |
| `enum_state` | `str` | Yes | Enum value validation |
| `int_state` | `int` | Yes | Type and custom validation |
| `float_state` | `float` | Yes | Type checking |
| `string_state` | `str` | Yes | Type checking |

Sources: [jax/_src/config.py:344-790]()

### Boolean Configuration Options

```mermaid
graph LR
    A["Environment Variable"] --> B["bool_env()"]
    B --> C["bool_state()"]
    C --> D["State[bool]"]
    D --> E["Context Manager"]
    D --> F["Global Property"]
    
    G["JAX_ENABLE_X64"] --> B
    H["jax_enable_x64"] --> C
    I["enable_x64"] --> D
```

Sources: [jax/_src/config.py:369-448](), [jax/_src/config.py:62-81]()

Boolean configuration options support environment variables with flexible truth value parsing and automatic context manager creation.

## Environment Variable Integration

JAX configuration options automatically read from environment variables using a consistent naming convention.

### Environment Variable Resolution

```mermaid
flowchart TD
    A["Configuration Name<br/>jax_enable_x64"] --> B["Uppercase Conversion<br/>JAX_ENABLE_X64"]
    B --> C["os.getenv()"]
    C --> D{"Variable Set?"}
    D -->|Yes| E["Parse Value"]
    D -->|No| F["Use Default"]
    E --> G["Validate"]
    F --> G
    G --> H["Store in State"]
    
    I["bool_env()"] --> E
    J["int_env()"] --> E
```

Sources: [jax/_src/config.py:62-84](), [jax/_src/config.py:433-434]()

The system converts lowercase configuration names to uppercase environment variable names and provides type-specific parsing functions.

## Thread-Local State and Context Managers

JAX's configuration system supports both global and thread-local state with context managers for temporary configuration changes.

### State Context Management

```mermaid
graph TB
    subgraph "Context Manager Lifecycle"
        A["StateContextManager.__init__"]
        B["StateContextManager.__enter__"]
        C["State.swap_local()"]
        D["Hook Execution"]
        E["StateContextManager.__exit__"]
        F["State.set_local()"]
    end
    
    subgraph "State Storage"
        G["Global State"]
        H["Thread-Local State"]
        I["Previous Value"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> H
    E --> F
    F --> G
    
    C --> I
    F --> I
```

Sources: [jax/_src/config.py:326-358]()

Context managers allow temporary configuration changes that are automatically reverted when the context exits.

## ABSL Flag Integration

The configuration system integrates with ABSL flags for command-line argument processing.

### ABSL Integration Flow

```mermaid
flowchart TD
    A["config_with_absl()"] --> B["Register ABSL Flags"]
    B --> C["Flag Definitions"]
    C --> D["Command Line Parsing"]
    D --> E["complete_absl_config()"]
    E --> F["Update State Values"]
    
    G["parse_flags_with_absl()"] --> H["Extract JAX Flags"]
    H --> I["Parse Known Flags"]
    I --> E
    
    J["app.call_after_init()"] --> E
```

Sources: [jax/_src/config.py:137-174](), [jax/_src/config.py:191-216]()

ABSL integration allows JAX configuration options to be controlled via command-line flags with automatic parsing and validation.

## Trace Context Integration

Configuration values that affect compilation and tracing are collected in a trace context for cache key generation.

### Trace-Affecting Configuration

```mermaid
graph TB
    subgraph "Trace Context Values"
        A["enable_x64"]
        B["numpy_rank_promotion"]
        C["default_matmul_precision"]
        D["dynamic_shapes"]
        E["disable_jit"]
        F["threefry_partitionable"]
        G["use_shardy_partitioner"]
    end
    
    subgraph "Cache Key Generation"
        H["trace_context()"]
        I["linear_util.cache"]
        J["Compilation Cache"]
    end
    
    A --> H
    B --> H
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I
    I --> J
```

Sources: [jax/_src/config.py:218-253]()

The `trace_context()` function collects configuration values that affect program transformation and compilation, ensuring cache invalidation when relevant settings change.

## Version Management

JAX uses effort-based versioning as described in the CHANGELOG. The version system supports multiple build modes and manages compatibility between JAX and jaxlib packages.

### Version System Components

JAX's version is defined in `jax/version.py` with several key components:

| Variable | Purpose | Example |
|----------|---------|---------|
| `_version` | Base version string | `"0.8.1"` |
| `_release_version` | Overwritten in distributions | `None` (dev) or `"0.8.1"` (release) |
| `_git_hash` | Git commit hash | `None` or `"abc123"` |
| `__version__` | Public version string | `"0.8.1.dev20250115+gabc123"` |
| `_minimum_jaxlib_version` | Minimum required jaxlib | `"0.8.0"` |

Sources: [jax/version.py:1-162]()

### Version String Construction

```mermaid
flowchart TD
    A["_get_version_string()"] --> B{"_release_version set?"}
    B -->|Yes| C["Return _release_version"]
    B -->|No| D{"WHEEL_VERSION_SUFFIX<br/>env var?"}
    D -->|Yes| E["_version + suffix"]
    D -->|No| F["_version_from_git_tree()"]
    F --> G{"Git available?"}
    G -->|Yes| H["base.dev{date}+{hash}"]
    G -->|No| I["_version_from_todays_date()"]
    I --> J["base.dev{date}"]
    
    K["JAX_RELEASE env"] --> L["_get_version_for_build()"]
    M["JAX_NIGHTLY env"] --> L
    N["WHEEL_VERSION_SUFFIX env"] --> L
    O["JAX_CUSTOM_VERSION_SUFFIX env"] --> H
    
    L --> B
```

Sources: [jax/version.py:33-70](), [jax/version.py:72-94]()

The version string changes based on build mode:
- **Release builds**: Use `_version` directly (e.g., `"0.8.1"`)
- **Nightly builds**: Append `.dev{date}` (e.g., `"0.8.1.dev20250115"`)
- **Development builds**: Append `.dev{date}+{githash}` (e.g., `"0.8.1.dev20250115+g1c0f1076"`)
- **Pre-release builds**: Append `rc{n}` (e.g., `"0.8.1rc0"`)

### JAX-JAXlib Version Compatibility

JAX enforces strict version compatibility with jaxlib through `_minimum_jaxlib_version`:

```mermaid
graph TB
    A["jax/version.py"] --> B["_minimum_jaxlib_version = '0.8.0'"]
    C["setup.py"] --> D["jaxlib >={min}, <={jax}"]
    
    B --> E["check_jaxlib_version()"]
    D --> E
    
    E --> F{"jaxlib version >= min?"}
    F -->|No| G["RuntimeError"]
    F -->|Yes| H{"jaxlib version <= jax?"}
    H -->|No| I["RuntimeError"]
    H -->|Yes| J["Import succeeds"]
    
    K["_version_as_tuple()"] --> E
```

Sources: [jax/version.py:155-162](), [setup.py:22-47](), [jax/_src/lib/__init__.py]()

The compatibility check happens at import time via `check_jaxlib_version()`, ensuring:
1. jaxlib version is at least `_minimum_jaxlib_version`
2. jaxlib version is not newer than the JAX version

This prevents version mismatches that could cause runtime errors or undefined behavior.

### Build-Time Version Management

During package building, version information is written into the source tree:

```mermaid
flowchart LR
    A["setup.py"] --> B["_get_version_for_build()"]
    B --> C["_write_version()"]
    C --> D["Modify jax/version.py"]
    D --> E["_release_version = '0.8.1'"]
    
    F["JAX_GIT_HASH env"] --> C
    C --> G["_git_hash = 'abc123'"]
    
    H["_get_cmdclass()"] --> I["build_py command"]
    I --> C
    
    J["sdist command"] --> C
```

Sources: [jax/version.py:102-151](), [setup.py:28-38]()

The build system modifies `jax/version.py` to embed the release version and git hash, ensuring distributed packages have fixed version strings rather than dynamically computed ones.

### Version Build Environment Variables

| Environment Variable | Purpose | Effect |
|---------------------|---------|--------|
| `JAX_RELEASE=1` | Mark as release build | Version is `_version` exactly |
| `JAX_NIGHTLY=1` | Mark as nightly build | Version is `_version.dev{date}` |
| `WHEEL_VERSION_SUFFIX` | Custom version suffix | Appended to `_version` |
| `JAX_CUSTOM_VERSION_SUFFIX` | Additional suffix | Appended after git hash |
| `JAX_GIT_HASH` | Embed git hash | Written to `_git_hash` |

Sources: [jax/version.py:72-94](), [tests/version_test.py:111-204]()

## Configuration Validation and Hooks

The system provides validation and hook mechanisms for configuration changes.

### Validation and Hook System

```mermaid
graph LR
    A["New Value"] --> B["Validator Function"]
    B --> C{"Valid?"}
    C -->|Yes| D["Update State"]
    C -->|No| E["Raise Error"]
    
    D --> F["Global Hook"]
    D --> G["Thread-Local Hook"]
    
    F --> H["Backend Updates"]
    G --> I["Thread Context"]
```

Sources: [jax/_src/config.py:307-323](), [jax/_src/config.py:317-324]()

Validators ensure configuration values meet requirements, while hooks allow the system to respond to configuration changes by updating backends or other system components.

---

# Page: Build System Architecture

# Build System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [MODULE.bazel](MODULE.bazel)
- [benchmarks/mosaic/BUILD](benchmarks/mosaic/BUILD)
- [benchmarks/mosaic/matmul_bench.py](benchmarks/mosaic/matmul_bench.py)
- [build_wheel.py](build_wheel.py)
- [jax/BUILD](jax/BUILD)
- [jax/experimental/jax2tf/tests/BUILD](jax/experimental/jax2tf/tests/BUILD)
- [jax/experimental/mosaic/gpu/examples/BUILD](jax/experimental/mosaic/gpu/examples/BUILD)
- [jaxlib/jax.bzl](jaxlib/jax.bzl)
- [jaxlib/tools/BUILD.bazel](jaxlib/tools/BUILD.bazel)
- [jaxlib/tools/build_gpu_kernels_wheel.py](jaxlib/tools/build_gpu_kernels_wheel.py)
- [jaxlib/tools/build_gpu_plugin_wheel.py](jaxlib/tools/build_gpu_plugin_wheel.py)
- [jaxlib/tools/build_utils.py](jaxlib/tools/build_utils.py)
- [tests/BUILD](tests/BUILD)
- [tests/mosaic/BUILD](tests/mosaic/BUILD)
- [tests/pallas/BUILD](tests/pallas/BUILD)
- [third_party/external_deps/BUILD.bazel](third_party/external_deps/BUILD.bazel)
- [third_party/external_deps/external_deps.bzl.tpl](third_party/external_deps/external_deps.bzl.tpl)
- [third_party/external_deps/workspace.bzl](third_party/external_deps/workspace.bzl)
- [third_party/xla/revision.bzl](third_party/xla/revision.bzl)
- [third_party/xla/workspace.bzl](third_party/xla/workspace.bzl)

</details>



## Purpose and Scope

This document describes JAX's build system architecture, including the Bazel build configuration, wheel packaging infrastructure, XLA compiler integration, multi-backend support, and testing framework. The build system is responsible for compiling JAX's Python packages, C++ extensions, GPU/TPU plugins, and managing dependencies across multiple hardware backends.

For information about runtime configuration and version management, see [Configuration and Version Management](#8.1). For package distribution and deployment, see [Package Structure and Deployment](#9).

## Overview

JAX uses **Bazel** as its primary build system to manage compilation, dependency resolution, and packaging. The build system produces multiple wheel packages:

- **`jax`**: Pure Python package with NumPy-compatible APIs and transformations
- **`jaxlib`**: Native extensions and XLA integration
- **`jax-cuda{12,13}-plugin`**: GPU-specific kernels and CUDA operations
- **`jax-cuda{12,13}-pjrt`**: PJRT runtime plugin for CUDA
- **`jax-rocm60-plugin`** / **`jax-rocm60-pjrt`**: ROCm equivalents for AMD GPUs

The system supports hermetic builds with pinned dependencies, cross-compilation for multiple platforms, and flexible deployment configurations.

Sources: [MODULE.bazel:1-235](), [jaxlib/jax.bzl:1-522](), [BUILD.bazel:1-195]()

## Bazel Module System

### Module Dependencies

JAX uses Bazel's modern module system (MODULE.bazel) to declare dependencies on external libraries and toolchains:

```mermaid
graph TB
    subgraph "JAX Module System"
        JAX["jax<br/>(MODULE.bazel)"]
    end
    
    subgraph "Core Dependencies"
        ABSL["abseil-cpp@20250814.1"]
        FLATBUF["flatbuffers@25.2.10"]
        PYBIND["pybind11_bazel@2.13.6"]
        SKYLIB["bazel_skylib@1.8.1"]
        RULES_CC["rules_cc@0.2.8"]
        RULES_PY["rules_python@1.6.1"]
    end
    
    subgraph "XLA Integration"
        XLA["xla<br/>(pinned commit)"]
        TSL["tsl<br/>(via xla)"]
        LLVM["llvm-project<br/>(via xla)"]
        STABLEHLO["stablehlo<br/>(via xla)"]
    end
    
    subgraph "Hardware Backends"
        ML_TOOLCHAIN["rules_ml_toolchain"]
        CUDA_CONFIGURE["cuda_configure_ext"]
        CUDA_REDIST["cuda_redist_init_ext"]
        ROCM["rocm_configure_ext"]
    end
    
    subgraph "Python Ecosystem"
        PYTHON["python toolchains<br/>3.11, 3.12, 3.13, 3.14"]
        PYPI["pypi<br/>(requirements_lock_*.txt)"]
    end
    
    JAX --> ABSL
    JAX --> FLATBUF
    JAX --> PYBIND
    JAX --> SKYLIB
    JAX --> RULES_CC
    JAX --> RULES_PY
    
    JAX --> XLA
    XLA --> TSL
    XLA --> LLVM
    XLA --> STABLEHLO
    
    JAX --> ML_TOOLCHAIN
    ML_TOOLCHAIN --> CUDA_CONFIGURE
    ML_TOOLCHAIN --> CUDA_REDIST
    ML_TOOLCHAIN --> ROCM
    
    JAX --> PYTHON
    JAX --> PYPI
```

**Key Components:**

- **XLA Pinning**: [third_party/xla/revision.bzl:24-25]() defines `XLA_COMMIT` and `XLA_SHA256` for reproducible builds
- **Module Overrides**: [MODULE.bazel:27-32]() pins XLA to specific commit hash
- **Python Versions**: [MODULE.bazel:102-105]() registers hermetic Python 3.11-3.14 toolchains
- **CUDA Dependencies**: [MODULE.bazel:154-173]() imports CUDA redistributables (cublas, cudnn, cusolver, etc.)

Sources: [MODULE.bazel:1-235](), [third_party/xla/revision.bzl:1-26](), [third_party/xla/workspace.bzl:1-39]()

### XLA Version Management

XLA is JAX's primary compiler backend, and its version is carefully managed:

```mermaid
graph LR
    subgraph "Version Control"
        REVISION["third_party/xla/revision.bzl<br/>XLA_COMMIT<br/>XLA_SHA256"]
        WORKSPACE["third_party/xla/workspace.bzl<br/>tf_http_archive()"]
        MODULE["MODULE.bazel<br/>archive_override"]
    end
    
    subgraph "Build Process"
        FETCH["Fetch XLA tarball<br/>from GitHub"]
        VERIFY["Verify SHA256"]
        EXTRACT["Extract to @xla"]
    end
    
    subgraph "Developer Workflow"
        LOCAL["Local Development<br/>local_repository()"]
        FLAG["--local_xla_path flag"]
    end
    
    REVISION --> MODULE
    REVISION --> WORKSPACE
    MODULE --> FETCH
    FETCH --> VERIFY
    VERIFY --> EXTRACT
    
    FLAG --> LOCAL
    LOCAL -.override.-> EXTRACT
```

**Update Process:**

1. Update `XLA_COMMIT` to new git hash in [third_party/xla/revision.bzl:24]()
2. Compute SHA256: `curl -L https://github.com/openxla/xla/archive/{hash}.tar.gz | sha256sum`
3. Update `XLA_SHA256` in [third_party/xla/revision.bzl:25]()
4. The commit is referenced in both [third_party/xla/workspace.bzl:23-24]() and [MODULE.bazel:30-31]()

**Local Development Override:**

Developers can override XLA with a local checkout via:
- Command line: `python build/build.py --local_xla_path=/path/to/xla`
- Or uncomment local_repository in [third_party/xla/workspace.bzl:35-38]()

Sources: [third_party/xla/revision.bzl:1-26](), [third_party/xla/workspace.bzl:15-39](), [MODULE.bazel:26-32]()

## Wheel Building Pipeline

### Build Targets and Packages

JAX's build system produces multiple wheel packages through a modular architecture:

```mermaid
graph TB
    subgraph "Source Collections"
        JAX_SRC["wheel_sources<br/>name=jax_sources<br/>//jax, //jax/experimental, //jax/_src"]
        JAXLIB_SRC["wheel_sources<br/>name=jaxlib_sources<br/>//jaxlib, //jaxlib:jaxlib_binaries"]
        PLUGIN_SRC["wheel_sources<br/>name=jax_plugin_sources<br/>//jaxlib/cuda, //jaxlib/rocm"]
        PJRT_SRC["wheel_sources<br/>name=jax_pjrt_sources<br/>//jax_plugins/cuda, //jax_plugins/rocm"]
    end
    
    subgraph "Build Tools"
        JAX_BUILDER["build_wheel.py<br/>Platform-independent"]
        JAXLIB_BUILDER["build_wheel_tool<br/>Platform-specific"]
        PLUGIN_BUILDER["build_gpu_kernels_wheel_tool<br/>GPU kernels"]
        PJRT_BUILDER["build_gpu_plugin_wheel_tool<br/>PJRT plugins"]
    end
    
    subgraph "Output Wheels"
        JAX_WHL["jax-{version}-py3-none-any.whl"]
        JAXLIB_WHL["jaxlib-{version}-cp{py}-manylinux_x86_64.whl"]
        CUDA12_PLUGIN["jax_cuda12_plugin-{version}.whl"]
        CUDA13_PLUGIN["jax_cuda13_plugin-{version}.whl"]
        CUDA12_PJRT["jax_cuda12_pjrt-{version}-py3-none-any.whl"]
        CUDA13_PJRT["jax_cuda13_pjrt-{version}-py3-none-any.whl"]
        ROCM_PLUGIN["jax_rocm60_plugin-{version}.whl"]
        ROCM_PJRT["jax_rocm60_pjrt-{version}-py3-none-any.whl"]
    end
    
    JAX_SRC --> JAX_BUILDER
    JAX_BUILDER --> JAX_WHL
    
    JAXLIB_SRC --> JAXLIB_BUILDER
    JAXLIB_BUILDER --> JAXLIB_WHL
    
    PLUGIN_SRC --> PLUGIN_BUILDER
    PLUGIN_BUILDER --> CUDA12_PLUGIN
    PLUGIN_BUILDER --> CUDA13_PLUGIN
    PLUGIN_BUILDER --> ROCM_PLUGIN
    
    PJRT_SRC --> PJRT_BUILDER
    PJRT_BUILDER --> CUDA12_PJRT
    PJRT_BUILDER --> CUDA13_PJRT
    PJRT_BUILDER --> ROCM_PJRT
```

**Package Purposes:**

| Package | Purpose | Platform Tag | ABI Tag |
|---------|---------|--------------|---------|
| `jax` | Pure Python APIs, transformations | `any` | `none` |
| `jaxlib` | XLA integration, C++ extensions | `manylinux_2_27` | `cp{version}` |
| `jax-cuda{12,13}-plugin` | CUDA kernels (_solver, _linalg, _prng, etc.) | `manylinux_2_27` | Platform-specific |
| `jax-cuda{12,13}-pjrt` | PJRT runtime plugin | `any` | `none` |
| `jax-rocm60-plugin` | ROCm kernels | `manylinux_2_27` | Platform-specific |
| `jax-rocm60-pjrt` | ROCm PJRT plugin | `any` | `none` |

Sources: [BUILD.bazel:28-138](), [jaxlib/tools/BUILD.bazel:152-411](), [jaxlib/jax.bzl:522-564]()

### Wheel Building Rules

The `jax_wheel` macro in [jaxlib/jax.bzl:522-564]() is the primary interface for creating wheels:

```mermaid
graph TB
    subgraph "_jax_wheel Rule Implementation"
        RULE["_jax_wheel_impl<br/>[jaxlib/jax.bzl:387-489]"]
        
        CONFIG["Configuration<br/>- wheel_name<br/>- platform_version<br/>- enable_cuda/enable_rocm"]
        VERSION["Version Calculation<br/>WHEEL_VERSION + WHEEL_VERSION_SUFFIX"]
        FILENAME["Wheel Name Generation<br/>_get_full_wheel_name()"]
        
        subgraph "Source Preparation"
            COLLECT["Collect source files<br/>from wheel_sources"]
            MAP["Create runfiles mapping<br/>via runfiles.Create()"]
        end
        
        subgraph "Build Execution"
            ARGS["Prepare args file<br/>--output_path, --cpu, --srcs"]
            ENV["Set environment<br/>WHEEL_VERSION_SUFFIX<br/>JAX_RELEASE"]
            RUN["Execute wheel_binary<br/>with sources"]
        end
        
        OUTPUT["Declare output<br/>wheel file or directory"]
    end
    
    RULE --> CONFIG
    CONFIG --> VERSION
    VERSION --> FILENAME
    
    RULE --> COLLECT
    COLLECT --> MAP
    MAP --> ARGS
    
    RULE --> ENV
    ENV --> RUN
    ARGS --> RUN
    
    RUN --> OUTPUT
```

**Key Parameters:**

- `wheel_name` [jaxlib/jax.bzl:498](): Package name (e.g., "jax", "jaxlib")
- `source_files` [jaxlib/jax.bzl:532](): Target(s) with `wheel_sources` rule
- `wheel_binary` [jaxlib/jax.bzl:524](): Build script (build_wheel.py, etc.)
- `platform_independent` [jaxlib/jax.bzl:527](): For pure Python packages
- `enable_cuda`/`enable_rocm` [jaxlib/jax.bzl:529-530](): Backend selection
- `platform_version` [jaxlib/jax.bzl:531](): CUDA/ROCm version (12, 13, 60)

**Build Flags:**

- `--//jax:build_jax={true|false|wheel}` [jax/BUILD:36-50](): Control JAX building
- `--//jax:build_jaxlib={true|false|wheel}` [jax/BUILD:73-87](): Control jaxlib building
- `--@local_config_cuda//cuda:enable_cuda=true`: Enable CUDA support
- `--@local_config_rocm//rocm:enable_rocm=true`: Enable ROCm support

Sources: [jaxlib/jax.bzl:387-564](), [jaxlib/tools/BUILD.bazel:126-182](), [BUILD.bazel:116-138]()

### GPU Plugin Wheel Building

GPU plugins follow a specialized build process to handle CUDA/ROCm kernels and dependencies:

```mermaid
graph TB
    subgraph "build_gpu_kernels_wheel.py"
        PARSER["Argument Parser<br/>--enable-cuda/--enable-rocm<br/>--platform_version<br/>--nvidia_wheel_versions_data"]
        
        PREPARE_CUDA["prepare_wheel_cuda()<br/>[build_gpu_kernels_wheel.py:93-150]"]
        PREPARE_ROCM["prepare_wheel_rocm()<br/>[build_gpu_kernels_wheel.py:152-199]"]
        
        subgraph "CUDA Wheel Assembly"
            CUDA_SETUP["Update setup.py<br/>with CUDA version<br/>and NVIDIA wheel deps"]
            CUDA_COPY["Copy kernels<br/>_solver.so, _linalg.so<br/>_prng.so, _sparse.so<br/>_triton.so, _hybrid.so<br/>mosaic_gpu_ext.so"]
            CUDA_CFG["Write setup.cfg<br/>with platform tag"]
        end
        
        subgraph "ROCm Wheel Assembly"
            ROCM_SETUP["Update setup.py<br/>with ROCm version"]
            ROCM_COPY["Copy kernels<br/>_linalg.so, _prng.so<br/>_solver.so, _sparse.so<br/>_hybrid.so, _rnn.so<br/>_triton.so"]
            ROCM_CFG["Write setup.cfg<br/>with platform tag"]
        end
        
        BUILD["build_utils.build_wheel()<br/>Run 'python -m build'"]
    end
    
    PARSER --> PREPARE_CUDA
    PARSER --> PREPARE_ROCM
    
    PREPARE_CUDA --> CUDA_SETUP
    CUDA_SETUP --> CUDA_COPY
    CUDA_COPY --> CUDA_CFG
    CUDA_CFG --> BUILD
    
    PREPARE_ROCM --> ROCM_SETUP
    ROCM_SETUP --> ROCM_COPY
    ROCM_COPY --> ROCM_CFG
    ROCM_CFG --> BUILD
```

**CUDA Plugin Contents** [jaxlib/tools/build_gpu_kernels_wheel.py:132-149]():

- `jax_cuda{12,13}_plugin/_solver.so`: Linear algebra solvers (CUSOLVER)
- `jax_cuda{12,13}_plugin/_linalg.so`: BLAS operations (CUBLAS)
- `jax_cuda{12,13}_plugin/_prng.so`: Random number generation (CURAND)
- `jax_cuda{12,13}_plugin/_sparse.so`: Sparse operations (CUSPARSE)
- `jax_cuda{12,13}_plugin/_triton.so`: Triton kernel integration
- `jax_cuda{12,13}_plugin/_hybrid.so`: Hybrid CPU/GPU operations
- `jax_cuda{12,13}_plugin/_mosaic_gpu_ext.so`: Mosaic GPU DSL compiler

**NVIDIA Wheel Dependencies:**

The build system injects NVIDIA wheel dependencies based on CUDA version [jaxlib/tools/build_utils.py:173-184]():

```python
# From nvidia-requirements.txt via NVIDIA_WHEEL_VERSIONS
dependencies = [
    f"nvidia-cublas-cu{cuda_version}",
    f"nvidia-cuda-cupti-cu{cuda_version}",
    f"nvidia-cuda-nvcc-cu{cuda_version}",
    f"nvidia-cuda-runtime-cu{cuda_version}",
    f"nvidia-cudnn-cu{cuda_version}",
    # ... etc
]
```

Sources: [jaxlib/tools/build_gpu_kernels_wheel.py:1-237](), [jaxlib/tools/build_gpu_plugin_wheel.py:1-223](), [jaxlib/tools/build_utils.py:173-194]()

## Multi-Backend Build Support

### Backend Configuration System

JAX supports CPU, GPU (CUDA/ROCm), and TPU backends through a flexible configuration system:

```mermaid
graph TB
    subgraph "Backend Selection Macros"
        IF_CUDA["if_cuda_is_configured()<br/>[jaxlib/jax.bzl:40]"]
        IF_ROCM["if_rocm_is_configured()<br/>[jaxlib/jax.bzl:41]"]
        
        SELECT_JAXLIB["select()<br/>--//jax:build_jaxlib=<br/>{true|false|wheel}"]
    end
    
    subgraph "Platform Detection"
        LINUX_X86["linux_x86_64<br/>[jaxlib/tools/BUILD.bazel:109-114]"]
        LINUX_ARM["linux_aarch64<br/>[jaxlib/tools/BUILD.bazel:117-122]"]
        MACOS_X86["macos_x86_64<br/>[jaxlib/tools/BUILD.bazel:93-98]"]
        MACOS_ARM["macos_arm64<br/>[jaxlib/tools/BUILD.bazel:85-90]"]
        WIN_AMD["win_amd64<br/>[jaxlib/tools/BUILD.bazel:101-106]"]
    end
    
    subgraph "CUDA Configuration"
        LOCAL_CUDA["@local_config_cuda//cuda<br/>CUDA detection"]
        CUDA_LIBS["CUDA redistributables<br/>cublas, cudnn, cusolver"]
        CUDA_VERSION["cuda_major_version<br/>[jaxlib/tools/BUILD.bazel:19]"]
    end
    
    subgraph "ROCm Configuration"
        LOCAL_ROCM["@local_config_rocm//rocm<br/>ROCm detection"]
        EXTERNAL_DEPS["@rocm_external_test_deps<br/>Test dependencies"]
    end
    
    subgraph "Build Outputs"
        CPU_BUILD["CPU-only build<br/>jaxlib"]
        GPU_CUDA["CUDA build<br/>jaxlib + cuda{12,13}_plugin"]
        GPU_ROCM["ROCm build<br/>jaxlib + rocm60_plugin"]
        TPU_BUILD["TPU build<br/>jaxlib + @pypi//libtpu"]
    end
    
    IF_CUDA --> LOCAL_CUDA
    IF_ROCM --> LOCAL_ROCM
    
    LOCAL_CUDA --> CUDA_LIBS
    CUDA_LIBS --> CUDA_VERSION
    
    LOCAL_ROCM --> EXTERNAL_DEPS
    
    SELECT_JAXLIB --> CPU_BUILD
    SELECT_JAXLIB --> GPU_CUDA
    SELECT_JAXLIB --> GPU_ROCM
    SELECT_JAXLIB --> TPU_BUILD
    
    LINUX_X86 -.platform.-> CPU_BUILD
    LINUX_ARM -.platform.-> CPU_BUILD
```

**Backend-Specific Dependencies:**

Test targets use different dependency sets based on backend [jaxlib/jax.bzl:186-210]():

```python
def _cpu_test_deps():
    return select({
        "//jax:config_build_jaxlib_true": [],
        "//jax:config_build_jaxlib_false": ["@pypi//jaxlib"],
        "//jax:config_build_jaxlib_wheel": ["//jaxlib/tools:jaxlib_py_import"],
    })

def _gpu_test_deps():
    return select({
        "//jax:config_build_jaxlib_true": [
            "//jaxlib/cuda:gpu_only_test_deps",
            "//jaxlib/rocm:gpu_only_test_deps",
        ],
        "//jax:config_build_jaxlib_false": if_cuda_is_configured([
            "//jaxlib/tools:pypi_jax_cuda_plugin_with_cuda_deps",
        ]) + if_rocm_is_configured(EXTERNAL_DEPS),
        # ...
    })
```

Sources: [jaxlib/jax.bzl:40-42](), [jaxlib/jax.bzl:186-210](), [jaxlib/tools/BUILD.bazel:68-122](), [MODULE.bazel:146-183]()

### Plugin Architecture

GPU functionality is separated into PJRT plugins and kernel extensions:

```mermaid
graph LR
    subgraph "Core JAX"
        JAX_PKG["jax package<br/>Pure Python"]
        JAXLIB["jaxlib<br/>XLA + core C++"]
    end
    
    subgraph "CUDA Plugin System"
        CUDA_PJRT["jax_cuda{12,13}_pjrt<br/>pjrt_c_api_gpu_plugin.so<br/>Runtime interface"]
        CUDA_PLUGIN["jax_cuda{12,13}_plugin<br/>Kernel implementations<br/>_solver, _linalg, _prng"]
        MOSAIC["mosaic_gpu<br/>Kernel DSL compiler"]
    end
    
    subgraph "ROCm Plugin System"
        ROCM_PJRT["jax_rocm60_pjrt<br/>pjrt_c_api_gpu_plugin.so<br/>Runtime interface"]
        ROCM_PLUGIN["jax_rocm60_plugin<br/>Kernel implementations<br/>HIP equivalents"]
    end
    
    subgraph "NVIDIA Dependencies"
        NVWHEELS["NVIDIA wheels<br/>cublas, cudnn, cusolver<br/>nccl, nvshmem"]
    end
    
    JAX_PKG -.uses.-> JAXLIB
    JAXLIB -.loads.-> CUDA_PJRT
    JAXLIB -.loads.-> ROCM_PJRT
    
    CUDA_PJRT -.runtime.-> CUDA_PLUGIN
    CUDA_PLUGIN -.compiles.-> MOSAIC
    CUDA_PLUGIN --> NVWHEELS
    
    ROCM_PJRT -.runtime.-> ROCM_PLUGIN
```

**PJRT Plugins** [jaxlib/tools/BUILD.bazel:349-411]():

- Provide device registration and memory management
- Implement PJRT C API (`pjrt_c_api_gpu_plugin.so`)
- No-ABI wheels (pure binary, any Python version)
- Located in `jax_plugins/xla_cuda{version}/xla_cuda_plugin.so`

**Kernel Plugins** [jaxlib/tools/BUILD.bazel:240-302]():

- Python extensions (.so files) with GPU kernel implementations
- Require matching Python ABI (cp311, cp312, etc.)
- Automatically installed based on detected CUDA version
- Link against NVIDIA wheels for runtime dependencies

Sources: [jaxlib/tools/BUILD.bazel:240-411](), [jaxlib/tools/build_gpu_plugin_wheel.py:99-180](), [jaxlib/tools/build_gpu_kernels_wheel.py:93-199]()

## Test Infrastructure

### Multi-Platform Testing

The `jax_multiplatform_test` macro [jaxlib/jax.bzl:245-316]() generates test targets for all backends:

```mermaid
graph TB
    subgraph "Test Macro Invocation"
        TEST_DEF["jax_multiplatform_test(<br/>name='foo_test',<br/>enable_backends=['cpu', 'gpu'],<br/>enable_configs=['tpu_v3_x4']<br/>)"]
    end
    
    subgraph "Generated Test Targets"
        CPU["foo_test_cpu<br/>--jax_test_dut=cpu<br/>--jax_platform_name=cpu"]
        GPU["foo_test_gpu<br/>--jax_test_dut=gpu<br/>+ GPU deps<br/>+ tf_cuda_tests_tags()"]
        TPU["foo_test_tpu<br/>--jax_test_dut=tpu<br/>+ @pypi//libtpu"]
    end
    
    subgraph "Test Suites"
        CPU_SUITE["cpu_tests<br/>tags=['jax_test_cpu']"]
        GPU_SUITE["gpu_tests<br/>tags=['jax_test_gpu']"]
        TPU_SUITE["tpu_tests<br/>tags=['jax_test_tpu']"]
    end
    
    subgraph "Backend Dependencies"
        CPU_DEPS["_cpu_test_deps()<br/>jaxlib"]
        GPU_DEPS["_gpu_test_deps()<br/>jaxlib + cuda_plugin<br/>+ cuda_pjrt"]
        JAX_DEPS["_get_jax_test_deps()<br/>jax + test_util"]
    end
    
    TEST_DEF --> CPU
    TEST_DEF --> GPU
    TEST_DEF --> TPU
    
    CPU --> CPU_SUITE
    GPU --> GPU_SUITE
    TPU --> TPU_SUITE
    
    CPU --> CPU_DEPS
    GPU --> GPU_DEPS
    CPU --> JAX_DEPS
    GPU --> JAX_DEPS
    TPU --> JAX_DEPS
```

**Test Generation Logic** [jaxlib/jax.bzl:280-316]():

For each backend (cpu, gpu, tpu):
1. Create test target `{name}_{backend}`
2. Add args: `--jax_test_dut={backend}`, `--jax_platform_name={backend}`
3. Add backend-specific tags: `jax_test_{backend}`
4. Configure shard_count for parallelization
5. Add backend-specific dependencies (GPU requires CUDA plugins, TPU requires libtpu)
6. Mark as "manual" if backend not in `enable_backends` or `enable_configs`

**Test Suite Generation** [jaxlib/jax.bzl:337-355]():

The `jax_generate_backend_suites()` macro creates test suites:
- `cpu_tests`: All tests tagged `jax_test_cpu`
- `gpu_tests`: All tests tagged `jax_test_gpu`
- `tpu_tests`: All tests tagged `jax_test_tpu`
- `backend_independent_tests`: Tests without backend tags

Sources: [jaxlib/jax.bzl:245-355](), [tests/BUILD:15-32](), [tests/pallas/BUILD:15-33]()

### Test Configuration and Sharding

Tests can be configured for specific hardware configs and shard counts:

```mermaid
graph TB
    subgraph "Configuration Parameters"
        ENABLE["enable_configs<br/>['gpu_h100', 'tpu_v3_x4']<br/>Specific hardware"]
        DISABLE["disable_configs<br/>['gpu_v100']<br/>Exclude hardware"]
        SHARDS["shard_count<br/>{'{cpu: 10, gpu: 20}'}"]
        MIN_SHARDS["minimal_shard_count<br/>{'{tpu: 8}'}"]
        BACKEND_ARGS["backend_variant_args<br/>{'{gpu: [--flag]}'}"]
        TAGS["backend_tags<br/>{'{tpu: ['noasan']}'}"]
    end
    
    subgraph "Test Execution"
        APPLY_ORDER["Application Order:<br/>1. enable_backends<br/>2. disable_configs<br/>3. enable_configs"]
        SELECT_SHARDS["Select shard_count<br/>Use minimal_shard_count<br/>if USE_MINIMAL_SHARD_COUNT"]
        GEN_TARGETS["Generate test targets<br/>with specific configs"]
    end
    
    subgraph "Examples"
        EX1["pallas_test<br/>enable_configs=['gpu_a100', 'gpu_h100']<br/>shard_count={'{cpu: 8, gpu: 4}'}"]
        EX2["mosaic_gpu_test<br/>enable_configs=['gpu_h100_x32']<br/>tags=['mosaic_gpu_test']"]
        EX3["tpu_ops_test<br/>enable_backends=['tpu']<br/>shard_count=8"]
    end
    
    ENABLE --> APPLY_ORDER
    DISABLE --> APPLY_ORDER
    SHARDS --> SELECT_SHARDS
    MIN_SHARDS --> SELECT_SHARDS
    
    APPLY_ORDER --> GEN_TARGETS
    SELECT_SHARDS --> GEN_TARGETS
    BACKEND_ARGS --> GEN_TARGETS
    TAGS --> GEN_TARGETS
    
    GEN_TARGETS --> EX1
    GEN_TARGETS --> EX2
    GEN_TARGETS --> EX3
```

**Common Test Patterns:**

| Pattern | Example | Purpose |
|---------|---------|---------|
| Pallas tests | [tests/pallas/BUILD:49-80]() | Shard count: cpu=8, gpu=4, tpu=4 |
| Mosaic GPU tests | [tests/mosaic/BUILD:38-63]() | GPU H100/B200 only, shard_count=8 |
| Multi-device tests | [tests/BUILD:419-446]() | enable_configs, tags=["multiaccelerator"] |
| JAX2TF tests | [jax/experimental/jax2tf/tests/BUILD:74-93]() | CPU/GPU env: XLA_PYTHON_CLIENT_ALLOCATOR=platform |

**Shard Count Management:**

- `USE_MINIMAL_SHARD_COUNT` flag [test_shard_count.bzl (referenced in jaxlib/jax.bzl:28)]() controls whether to use minimal or full shard counts
- Reduces CI time for quick validation runs
- Full shard counts used for thorough testing before release

Sources: [jaxlib/jax.bzl:245-316](), [tests/pallas/BUILD:39-80](), [tests/mosaic/BUILD:31-63](), [tests/BUILD:400-446]()

## Dependency Management

### Python Dependencies

JAX manages Python dependencies through requirements lock files and pypi integration:

```mermaid
graph TB
    subgraph "Python Version Selection"
        ENV_VAR["HERMETIC_PYTHON_VERSION<br/>env variable"]
        DEFAULT["Default: 3.11"]
        TOOLCHAINS["Python toolchains<br/>3.11, 3.12, 3.13, 3.14"]
    end
    
    subgraph "Requirements Management"
        REQ_IN["build/requirements.in<br/>Direct dependencies"]
        LOCK_311["build/requirements_lock_3_11.txt"]
        LOCK_312["build/requirements_lock_3_12.txt"]
        LOCK_313["build/requirements_lock_3_13.txt"]
        LOCK_314["build/requirements_lock_3_14.txt"]
    end
    
    subgraph "Pypi Hub"
        PYPI["@jax_pypi//@pypi"]
        NUMPY["@pypi//numpy<br/>+ numpy_headers"]
        SCIPY["@pypi//scipy"]
        ML_DTYPES["@pypi//ml_dtypes"]
        OPT_EINSUM["@pypi//opt_einsum"]
        ABSL["@pypi//absl_py"]
    end
    
    subgraph "GPU Dependencies"
        NVIDIA_CUBLAS["@pypi_nvidia_cublas_cu12"]
        NVIDIA_CUDNN["@pypi_nvidia_cudnn_cu12"]
        NVIDIA_NCCL["@pypi_nvidia_nccl_cu12"]
        NVIDIA_NVSHMEM["@pypi_nvidia_nvshmem_cu12"]
    end
    
    ENV_VAR -.override.-> DEFAULT
    DEFAULT --> TOOLCHAINS
    
    REQ_IN --> LOCK_311
    REQ_IN --> LOCK_312
    REQ_IN --> LOCK_313
    REQ_IN --> LOCK_314
    
    LOCK_311 --> PYPI
    LOCK_312 --> PYPI
    LOCK_313 --> PYPI
    LOCK_314 --> PYPI
    
    PYPI --> NUMPY
    PYPI --> SCIPY
    PYPI --> ML_DTYPES
    PYPI --> OPT_EINSUM
    PYPI --> ABSL
    
    PYPI -.cuda.-> NVIDIA_CUBLAS
    PYPI -.cuda.-> NVIDIA_CUDNN
    PYPI -.cuda.-> NVIDIA_NCCL
    PYPI -.cuda.-> NVIDIA_NVSHMEM
```

**Dependency Mapping** [jaxlib/jax.bzl:80-108]():

The `py_deps()` function maps package names to Bazel targets:

```python
_py_deps = {
    "numpy": ["@pypi//numpy"],
    "scipy": ["@pypi//scipy"],
    "ml_dtypes": ["@pypi//ml_dtypes"],
    "opt_einsum": ["@pypi//opt_einsum"],
    "absl/testing": ["@pypi//absl_py"],
    # Conditional dependencies:
    "cloudpickle": get_optional_dep("@pypi//cloudpickle"),
    "tensorflow": get_optional_dep("@pypi//tensorflow", ["3.13-ft", "3.14", "3.14-ft"]),
    "zstandard": get_optional_dep("@pypi//zstandard", ["3.13", "3.13-ft", "3.14", "3.14-ft"]),
}
```

**Optional Dependencies** [jaxlib/jax.bzl:72-78]():

Some packages are excluded for specific Python versions (e.g., TensorFlow not available for 3.14, zstandard build issues on 3.13+).

Sources: [MODULE.bazel:92-134](), [jaxlib/jax.bzl:72-127](), [build/nvidia-requirements.txt (referenced in MODULE.bazel:195)]()

### CUDA Dependencies via rules_ml_toolchain

CUDA dependencies are managed through rules_ml_toolchain with hermetic redistributables:

```mermaid
graph TB
    subgraph "CUDA Configuration"
        DETECT["cuda_configure_ext<br/>Auto-detect local CUDA"]
        JSON["cuda_json_ext<br/>Parse CUDA metadata"]
        INIT["cuda_redist_init_ext<br/>Initialize redistributables"]
    end
    
    subgraph "CUDA Redistributables"
        CUBLAS["@cuda_cublas<br/>Linear algebra"]
        CUDNN["@cuda_cudnn<br/>Deep learning"]
        CUFFT["@cuda_cufft<br/>FFT operations"]
        CUSOLVER["@cuda_cusolver<br/>Linear solvers"]
        CUSPARSE["@cuda_cusparse<br/>Sparse operations"]
        NVCC["@cuda_nvcc<br/>Compiler"]
        NVVM["@cuda_nvvm<br/>LLVM IR"]
        CCCL["@cuda_cccl<br/>C++ templates"]
    end
    
    subgraph "Plugin Integration"
        CUDA_LIBS["if_cuda_is_configured([<br/>  '@cuda_cublas',<br/>  '@cuda_cudnn',<br/>  ...<br/>])"]
        PLUGIN_WHEEL["jax_cuda{12,13}_plugin<br/>Links against redists"]
    end
    
    subgraph "Toolchains"
        LINUX_CUDA["@rules_ml_toolchain//cc<br/>linux_x86_64_linux_x86_64_cuda"]
        LINUX_ARM_CUDA["@rules_ml_toolchain//cc<br/>linux_aarch64_linux_aarch64_cuda"]
    end
    
    DETECT --> JSON
    JSON --> INIT
    
    INIT --> CUBLAS
    INIT --> CUDNN
    INIT --> CUFFT
    INIT --> CUSOLVER
    INIT --> CUSPARSE
    INIT --> NVCC
    INIT --> NVVM
    INIT --> CCCL
    
    CUBLAS --> CUDA_LIBS
    CUDNN --> CUDA_LIBS
    CUFFT --> CUDA_LIBS
    
    CUDA_LIBS --> PLUGIN_WHEEL
    
    DETECT --> LINUX_CUDA
    DETECT --> LINUX_ARM_CUDA
```

**Repository Structure:**

- `@local_config_cuda//cuda`: Auto-detected CUDA installation
- `@cuda_*`: Hermetic CUDA redistributables from NVIDIA (12.x, 13.x)
- Toolchains registered in [MODULE.bazel:178-182]() for cross-compilation

**CUDA Version Handling:**

1. Detect local CUDA: `cuda_major_version` from `@cuda_cudart//:version.bzl` [jaxlib/tools/BUILD.bazel:19]()
2. Select wheel suffix: `_cu12` vs `_cu13` based on major version [jaxlib/tools/BUILD.bazel:414]()
3. Build appropriate plugin wheels for both CUDA 12 and 13 [jaxlib/tools/BUILD.bazel:240-282]()

Sources: [MODULE.bazel:146-183](), [jaxlib/tools/BUILD.bazel:19](), [jaxlib/tools/BUILD.bazel:414-435]()

### External Dependency Configuration

JAX provides a repository rule for configuring external test dependencies:

```mermaid
graph LR
    subgraph "Repository Rule"
        RULE["external_deps_repository<br/>[workspace.bzl:50-62]"]
        ATTRS["Attributes:<br/>deps: string_list<br/>_build_tpl: template"]
        IMPL["Implementation:<br/>Generate external_deps.bzl"]
    end
    
    subgraph "Generated Output"
        BZL_FILE["external_deps.bzl<br/>EXTERNAL_DEPS = [...]"]
    end
    
    subgraph "Usage Example"
        ROCM_DEPS["external_deps_repository(<br/>  name='rocm_external_test_deps',<br/>  deps=[...]<br/>)"]
        LOAD["load('@rocm_external_test_deps//:external_deps.bzl',<br/>     'EXTERNAL_DEPS')"]
    end
    
    RULE --> ATTRS
    ATTRS --> IMPL
    IMPL --> BZL_FILE
    
    ROCM_DEPS --> BZL_FILE
    BZL_FILE --> LOAD
```

**Purpose:**

Allows conditional test dependencies for backends like ROCm where additional wheels are needed. The repository rule:
1. Accepts list of dependency targets [third_party/external_deps/workspace.bzl:53-56]()
2. Generates `external_deps.bzl` with `EXTERNAL_DEPS` variable [third_party/external_deps/workspace.bzl:40-46]()
3. Tests can import this variable to get backend-specific deps [jaxlib/jax.bzl:205]()

This pattern keeps backend-specific dependencies isolated and configurable.

Sources: [third_party/external_deps/workspace.bzl:1-63](), [third_party/external_deps/external_deps.bzl.tpl:1-21](), [MODULE.bazel:227-234]()

## Build Utilities and Tooling

### Source File Collection

The `wheel_sources` rule collects files for wheel packaging:

```mermaid
graph TB
    subgraph "wheel_sources Rule"
        RULE["wheel_sources<br/>[jaxlib/jax.bzl]"]
        
        PY_SRCS["py_srcs<br/>Python modules<br/>//jax, //jax/_src"]
        DATA_SRCS["data_srcs<br/>Binary extensions<br/>.so, .pyd files"]
        HDR_SRCS["hdr_srcs<br/>C++ headers<br/>@xla//xla/ffi/api"]
        STATIC_SRCS["static_srcs<br/>Non-built files<br/>LICENSE, setup.py"]
        SYMLINK["symlink_data_srcs<br/>Symlinked data"]
    end
    
    subgraph "Source Processing"
        COLLECT["collect_data_files()<br/>Gather all sources"]
        MAP["transitive_py_deps()<br/>Resolve dependencies"]
        PREFIX["Get source prefix<br/>Handle external repos"]
    end
    
    subgraph "Output"
        PROVIDER["Provider<br/>files, imports_info"]
        USAGE["Used by jax_wheel<br/>source_files=[':jax_sources']"]
    end
    
    PY_SRCS --> COLLECT
    DATA_SRCS --> COLLECT
    HDR_SRCS --> COLLECT
    STATIC_SRCS --> COLLECT
    SYMLINK --> COLLECT
    
    COLLECT --> MAP
    MAP --> PREFIX
    PREFIX --> PROVIDER
    PROVIDER --> USAGE
```

**Source Path Handling** [jaxlib/tools/build_utils.py:38-67]():

The `create_wheel_sources_map()` function normalizes paths:
- Main repo: `jax/foo.py` → `jax/foo.py`
- External: `external/xla/xla/ffi/api/c_api.h` → `xla/ffi/api/c_api.h`
- Generated: `bazel-out/k8-opt/bin/jaxlib/version.py` → `jaxlib/version.py`

**Example: JAX Wheel Sources** [BUILD.bazel:28-103]():

```python
wheel_sources(
    name = "jax_sources",
    py_srcs = [
        "//jax",
        "//jax/experimental:pallas_tpu_ops",
        "//jax/_src:test_util",
        # ... 40+ packages
    ],
    static_srcs = [
        "//jax:py.typed",
        "LICENSE",
        "setup.py",
    ],
)
```

Sources: [jaxlib/tools/build_utils.py:38-106](), [BUILD.bazel:28-103](), [jaxlib/tools/BUILD.bazel:152-174]()

### Platform Tag Generation

Platform-specific wheel naming follows PEP 425:

```mermaid
graph LR
    subgraph "Platform Detection"
        SYS["platform.system()"]
        CPU["CPU architecture"]
        DICT["PLATFORM_TAGS_DICT<br/>{(Linux, x86_64): (manylinux_2_27, x86_64)}"]
    end
    
    subgraph "Tag Mapping"
        LINUX_X86["(Linux, x86_64)<br/>→ manylinux_2_27_x86_64"]
        LINUX_ARM["(Linux, aarch64)<br/>→ manylinux_2_27_aarch64"]
        MAC_X86["(Darwin, x86_64)<br/>→ macosx_11_0_x86_64"]
        MAC_ARM["(Darwin, arm64)<br/>→ macosx_11_0_arm64"]
        WIN["(Windows, AMD64)<br/>→ win_amd64"]
    end
    
    subgraph "Wheel Naming"
        NO_ABI["Pure binary<br/>-py3-none-{platform}"]
        WITH_ABI["Python extensions<br/>-cp{version}-cp{version}-{platform}"]
        ANY["Platform independent<br/>-py3-none-any"]
    end
    
    SYS --> DICT
    CPU --> DICT
    
    DICT --> LINUX_X86
    DICT --> LINUX_ARM
    DICT --> MAC_X86
    DICT --> MAC_ARM
    DICT --> WIN
    
    LINUX_X86 --> NO_ABI
    LINUX_X86 --> WITH_ABI
    MAC_X86 --> ANY
```

**Platform Tags** [jaxlib/jax.bzl:63-70]():

```python
PLATFORM_TAGS_DICT = {
    ("Linux", "x86_64"): ("manylinux_2_27", "x86_64"),
    ("Linux", "aarch64"): ("manylinux_2_27", "aarch64"),
    ("Darwin", "x86_64"): ("macosx_11_0", "x86_64"),
    ("Darwin", "arm64"): ("macosx_11_0", "arm64"),
    ("Windows", "AMD64"): ("win", "amd64"),
}
```

**Wheel Filename Generation** [jaxlib/jax.bzl:357-379]():

- `jax-{version}-py3-none-any.whl` (platform independent)
- `jaxlib-{version}-cp312-cp312-manylinux_2_27_x86_64.whl` (Python 3.12, Linux x86_64)
- `jax_cuda12_plugin-{version}-cp312-cp312-manylinux_2_27_x86_64.whl` (CUDA 12 plugin)

Sources: [jaxlib/jax.bzl:63-70](), [jaxlib/jax.bzl:357-385](), [jaxlib/tools/build_utils.py:108-112]()

### Build Scripts and Utilities

The build system includes several Python scripts for wheel assembly:

| Script | Purpose | Key Functions |
|--------|---------|---------------|
| `build_wheel.py` [build_wheel.py:1-130]() | JAX pure Python wheel | `prepare_srcs()`, filter sources |
| `build_utils.py` [jaxlib/tools/build_utils.py:1-195]() | Common utilities | `copy_file()`, `build_wheel()`, `platform_tag()` |
| `build_gpu_plugin_wheel.py` [jaxlib/tools/build_gpu_plugin_wheel.py:1-223]() | PJRT plugin wheels | `prepare_cuda_plugin_wheel()` |
| `build_gpu_kernels_wheel.py` [jaxlib/tools/build_gpu_kernels_wheel.py:1-237]() | GPU kernel wheels | `prepare_wheel_cuda()`, update setup.py |

**Common Build Workflow:**

1. **Source Collection**: Copy files from Bazel runfiles to staging directory
2. **Setup Generation**: Create `setup.py`, `setup.cfg`, `pyproject.toml`
3. **Version Injection**: Set `WHEEL_VERSION`, `JAX_RELEASE`, `JAX_GIT_HASH` env vars
4. **Build Execution**: Run `python -m build` to create wheel
5. **Output**: Place wheel in specified output directory

**Editable Installs** [jaxlib/tools/build_utils.py:162-170]():

For development, wheels can be built in editable mode:
```python
def build_editable(sources_path, output_path, package_name):
    # Copy sources to output_path for direct editing
    shutil.copytree(sources_path, output_path)
    # Install with: pip install -e {output_path}
```

Sources: [build_wheel.py:72-104](), [jaxlib/tools/build_utils.py:115-195](), [jaxlib/tools/build_gpu_plugin_wheel.py:85-179](), [jaxlib/tools/build_gpu_kernels_wheel.py:82-199]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [benchmarks/mosaic/BUILD](benchmarks/mosaic/BUILD)
- [benchmarks/mosaic/matmul_bench.py](benchmarks/mosaic/matmul_bench.py)
- [build_wheel.py](build_wheel.py)
- [jax/BUILD](jax/BUILD)
- [jax/experimental/jax2tf/tests/BUILD](jax/experimental/jax2tf/tests/BUILD)
- [jax/experimental/mosaic/gpu/examples/BUILD](jax/experimental/mosaic/gpu/examples/BUILD)
- [jaxlib/jax.bzl](jaxlib/jax.bzl)
- [jaxlib/tools/BUILD.bazel](jaxlib/tools/BUILD.bazel)
- [jaxlib/tools/build_gpu_kernels_wheel.py](jaxlib/tools/build_gpu_kernels_wheel.py)
- [jaxlib/tools/build_gpu_plugin_wheel.py](jaxlib/tools/build_gpu_plugin_wheel.py)
- [jaxlib/tools/build_utils.py](jaxlib/tools/build_utils.py)
- [tests/BUILD](tests/BUILD)
- [tests/mosaic/BUILD](tests/mosaic/BUILD)
- [tests/pallas/BUILD](tests/pallas/BUILD)

</details>



## Purpose and Scope

This document describes JAX's testing infrastructure, which provides a comprehensive framework for running tests across multiple hardware backends (CPU, GPU, TPU). The testing framework is implemented using Bazel build rules and custom macros that enable platform-independent test definitions with backend-specific configurations.

For information about the build system architecture, see [Build System Architecture](#8.2). For configuration management, see [Configuration and Version Management](#8.1).

## Core Test Infrastructure

### jax_multiplatform_test Macro

The central component of JAX's testing framework is the `jax_multiplatform_test` macro, which automatically generates backend-specific test targets from a single test definition.

```mermaid
graph TB
    subgraph "Test Definition"
        A["jax_multiplatform_test<br/>name='foo_test'"]
    end
    
    subgraph "Generated Targets"
        B["foo_test_cpu<br/>py_test target"]
        C["foo_test_gpu<br/>py_test target"]
        D["foo_test_tpu<br/>py_test target"]
    end
    
    subgraph "Backend Configuration"
        E["enable_backends<br/>List of enabled backends"]
        F["enable_configs<br/>Specific config overrides"]
        G["disable_configs<br/>Excluded configurations"]
    end
    
    subgraph "Test Execution"
        H["--jax_test_dut=cpu/gpu/tpu<br/>Backend flag"]
        I["Shard distribution<br/>Parallel execution"]
        J["Backend-specific tags<br/>jax_test_cpu, etc."]
    end
    
    A --> B
    A --> C
    A --> D
    
    E --> A
    F --> A
    G --> A
    
    B --> H
    C --> H
    D --> H
    
    B --> I
    C --> I
    D --> I
    
    B --> J
    C --> J
    D --> J
    
    style A fill:#e1f5ff
    style E fill:#fff4e1
    style H fill:#e1ffe1
```

The macro is defined in [jaxlib/jax.bzl:245-316]() and generates separate test targets for each backend:

**Key Parameters:**
- `name`: Base name for the test
- `srcs`: Python source files
- `enable_backends`: List of backends to enable (defaults to all if `None`)
- `enable_configs`: Specific backend configurations to enable (e.g., `"tpu_v3_x4"`, `"gpu_h100"`)
- `disable_configs`: Configurations to explicitly disable
- `backend_tags`: Backend-specific tags (e.g., `{"gpu": ["noasan"]}`)
- `shard_count`: Number of parallel test shards per backend

Sources: [jaxlib/jax.bzl:245-316](), [tests/BUILD:34-50]()

### Backend Test Dependencies

The testing framework automatically injects appropriate dependencies based on the target backend:

```mermaid
graph LR
    subgraph "Test Dependencies"
        A["_cpu_test_deps"]
        B["_gpu_test_deps"]
        C["TPU deps"]
    end
    
    subgraph "CPU Backend"
        D["jaxlib wheel or<br/>build sources"]
        E["//jax:__pkg__<br/>JAX source"]
        F["//jax/_src:test_util"]
    end
    
    subgraph "GPU Backend"
        G["CUDA/ROCm plugins"]
        H["//jaxlib/cuda:gpu_only_test_deps"]
        I["//jaxlib/rocm:gpu_only_test_deps"]
        J["NVIDIA wheel deps"]
    end
    
    subgraph "TPU Backend"
        K["@pypi//libtpu"]
    end
    
    A --> D
    A --> E
    A --> F
    
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    
    C --> D
    C --> E
    C --> F
    C --> K
    
    style A fill:#e1f5ff
    style B fill:#ffe1e1
    style C fill:#fff4e1
```

Dependencies are resolved through helper functions:
- `_cpu_test_deps()` - Returns basic JAX and jaxlib dependencies [jaxlib/jax.bzl:186-192]()
- `_gpu_test_deps()` - Adds GPU-specific plugins and libraries [jaxlib/jax.bzl:194-210]()
- `_get_jax_test_deps()` - Manages JAX wheel vs source dependencies [jaxlib/jax.bzl:212-242]()

Sources: [jaxlib/jax.bzl:186-242](), [jaxlib/jax.bzl:294-302]()

## Test Organization and Suites

### Backend Test Suites

The `jax_generate_backend_suites` macro creates test suite targets for each backend, enabling easy execution of all tests for a specific platform:

```mermaid
graph TB
    subgraph "Suite Generation"
        A["jax_generate_backend_suites"]
    end
    
    subgraph "Generated Suites"
        B["cpu_tests<br/>test_suite"]
        C["gpu_tests<br/>test_suite"]
        D["tpu_tests<br/>test_suite"]
        E["backend_independent_tests<br/>test_suite"]
    end
    
    subgraph "Test Tags"
        F["jax_test_cpu"]
        G["jax_test_gpu"]
        H["jax_test_tpu"]
        I["No backend tags"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    C --> G
    D --> H
    E --> I
    
    style A fill:#e1f5ff
    style E fill:#fff4e1
```

The macro is invoked in test directories:
- [tests/BUILD:32]() - Main test directory
- [tests/pallas/BUILD:32]() - Pallas tests
- [tests/mosaic/BUILD:36]() - Mosaic GPU tests

**Usage example:**
```python
jax_generate_backend_suites()  # Creates cpu_tests, gpu_tests, tpu_tests
```

Sources: [jaxlib/jax.bzl:337-355](), [tests/BUILD:32]()

### Test Tag System

Tests are tagged to control execution and filtering:

| Tag Pattern | Purpose | Example |
|------------|---------|---------|
| `jax_test_{backend}` | Backend-specific execution | `jax_test_cpu`, `jax_test_gpu`, `jax_test_tpu` |
| `manual` | Requires explicit execution | Tests with disabled backends |
| `multiaccelerator` | Requires multiple devices | Multi-GPU/TPU tests |
| `noasan`/`nomsan`/`notsan` | Skip sanitizer builds | Memory-intensive tests |
| `config-cuda-only` | CUDA-specific tests | GPU plugin tests |
| `mosaic_gpu_test` | Mosaic GPU framework | Custom kernel tests |

Sources: [tests/BUILD:38-50](), [jaxlib/jax.bzl:291-293]()

## Test Sharding and Parallelization

### Shard Count Configuration

Large test suites are divided into shards for parallel execution:

```mermaid
graph LR
    subgraph "Shard Configuration"
        A["shard_count parameter"]
        B["minimal_shard_count<br/>Reduced for faster CI"]
        C["USE_MINIMAL_SHARD_COUNT<br/>Build flag"]
    end
    
    subgraph "Backend-Specific Shards"
        D["cpu: 5 shards"]
        E["gpu: 5 shards"]
        F["tpu: 5 shards"]
    end
    
    subgraph "Conditional Sharding"
        G["select on<br/>tsan_freethreading_rbe"]
        H["Different counts<br/>per config"]
    end
    
    A --> D
    A --> E
    A --> F
    
    B --> C
    C --> A
    
    A --> G
    G --> H
    
    style A fill:#e1f5ff
    style C fill:#fff4e1
```

**Example from api_test:**
```python
jax_multiplatform_test(
    name = "api_test",
    shard_count = {
        "cpu": select({
            "//tests/config:tsan_freethreading_rbe": 10,
            "//conditions:default": 5,
        }),
        "gpu": 5,
        "tpu": 5,
    },
)
```

Sources: [tests/BUILD:38-50](), [jaxlib/jax.bzl:280-285]()

## Test Utilities and Helpers

### Internal Test Infrastructure

JAX provides several internal test utility modules:

```mermaid
graph TB
    subgraph "Test Utilities"
        A["//jax/_src:test_util<br/>Base test utilities"]
        B["//jax/_src:internal_test_util<br/>Internal helpers"]
        C["//jax/_src:internal_test_harnesses<br/>Test case generators"]
        D["//jax/_src/pallas:pallas_test_util<br/>Pallas-specific utils"]
    end
    
    subgraph "Test Support"
        E["device_under_test()<br/>Get current backend"]
        F["jtu.check_grads()<br/>Gradient testing"]
        G["Test case parametrization"]
        H["Platform-specific skips"]
    end
    
    subgraph "Multi-Process Testing"
        I["//jax/_src:test_multiprocess<br/>Distributed test support"]
    end
    
    A --> E
    A --> F
    B --> G
    C --> G
    
    A --> H
    B --> H
    
    I --> A
    
    style A fill:#e1f5ff
    style C fill:#fff4e1
    style I fill:#ffe1e1
```

**Key utility locations:**
- [jax/_src/test_util.py]() - Core testing utilities
- [jax/_src/internal_test_util.py]() - Internal test helpers
- [jax/_src/internal_test_harnesses.py]() - Parameterized test generators
- [jax/_src/pallas/pallas_test_util.py]() - Pallas kernel testing

Sources: [jax/BUILD:229](), [BUILD.bazel:144-157]()

### Test Helper Patterns

Common test helper usage:

| Helper | Purpose | Location |
|--------|---------|----------|
| `jtu.test_device_matches()` | Check if test runs on target device | `test_util.py` |
| `jtu.skip_on_devices()` | Skip test on specific backends | `test_util.py` |
| `jtu.with_config()` | Temporarily set config values | `test_util.py` |
| `check_grads()` | Verify gradient correctness | `test_util.py` |

Sources: [jax/BUILD:229](), [tests/BUILD:294-297]()

## Backend-Specific Test Configurations

### CPU Tests

CPU tests are the baseline and run on all configurations:

```python
jax_multiplatform_test(
    name = "core_test",
    srcs = ["core_test.py"],
    backend_tags = {
        "tpu": ["noasan"],  # TPU times out under ASAN
    },
    shard_count = 2,
)
```

Sources: [tests/BUILD:196-207]()

### GPU Tests

GPU tests require additional configuration for CUDA/ROCm:

```mermaid
graph TB
    subgraph "GPU Test Configuration"
        A["enable_backends=['gpu']"]
        B["enable_configs<br/>Specific GPU types"]
    end
    
    subgraph "GPU Variants"
        C["gpu_v100<br/>Older generation"]
        D["gpu_a100<br/>Ampere architecture"]
        E["gpu_h100<br/>Hopper architecture"]
        F["gpu_b200<br/>Blackwell architecture"]
    end
    
    subgraph "GPU-Specific Tags"
        G["config-cuda-only<br/>NVIDIA only"]
        H["noasan<br/>Skip address sanitizer"]
        I["multiaccelerator<br/>Multi-GPU"]
    end
    
    subgraph "GPU Dependencies"
        J["//jaxlib/cuda:gpu_only_test_deps"]
        K["jax_cuda_plugin"]
        L["jax_cuda_pjrt"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> G
    D --> G
    E --> G
    
    C --> J
    D --> K
    E --> L
    
    style A fill:#e1f5ff
    style G fill:#fff4e1
    style J fill:#ffe1e1
```

**Example GPU test with multi-accelerator support:**
```python
jax_multiplatform_test(
    name = "pjit_test",
    enable_configs = [
        "tpu_v3_x4",
        "gpu_h100x2",
    ],
    tags = ["multiaccelerator"],
    backend_tags = {
        "gpu": ["noasan"],  # Memory leaks in NCCL
    },
)
```

Sources: [tests/BUILD:419-446](), [jaxlib/jax.bzl:194-210]()

### TPU Tests

TPU tests use specific TPU slice configurations:

```python
jax_multiplatform_test(
    name = "api_test",
    enable_configs = ["tpu_v3_x4"],  # 2x2 TPU slice
    backend_tags = {
        "tpu": ["requires-mem:16g"],  # Higher memory limit
    },
)
```

**Common TPU configurations:**
- `tpu_v3_x4` - TPU v3 2x2 slice
- `tpu_v5e` - TPU v5 lite-slice
- `tpu_v5e_x8` - TPU v5 lite 2x2 slice
- `tpu_v5p` - TPU v5 performance slice

Sources: [tests/BUILD:37](), [tests/pallas/BUILD:407-428]()

### Pallas and Mosaic Tests

Custom kernel tests have specialized configurations:

```mermaid
graph TB
    subgraph "Pallas Tests"
        A["tests/pallas/BUILD"]
        B["pallas_test<br/>Multi-backend kernels"]
        C["tpu_pallas_test<br/>TPU-specific"]
        D["ops_test<br/>Primitive operations"]
    end
    
    subgraph "Mosaic GPU Tests"
        E["tests/mosaic/BUILD"]
        F["gpu_test<br/>Mosaic GPU kernels"]
        G["matmul_test<br/>Matrix multiplication"]
        H["flash_attention_test"]
    end
    
    subgraph "Backend Enablement"
        I["enable_configs only<br/>No enable_backends"]
        J["gpu_h100, gpu_b200"]
        K["tpu_v5e_x8, tpu_v5p"]
    end
    
    subgraph "Environment Flags"
        L["JAX_PALLAS_USE_MOSAIC_GPU=1"]
        M["XLA_FLAGS"]
    end
    
    A --> B
    A --> C
    A --> D
    
    E --> F
    E --> G
    E --> H
    
    B --> I
    C --> K
    
    F --> J
    F --> L
    G --> M
    
    style A fill:#e1f5ff
    style E fill:#fff4e1
    style L fill:#ffe1e1
```

**Mosaic GPU test example:**
```python
jax_multiplatform_test(
    name = "mosaic_gpu_test",
    enable_backends = [],  # No default backends
    enable_configs = [
        "gpu_h100_x32",
        "gpu_h100",
        "gpu_b200",
    ],
    tags = ["mosaic_gpu_test"],
    env = {"JAX_PALLAS_USE_MOSAIC_GPU": "1"},
)
```

Sources: [tests/pallas/BUILD:39-80](), [tests/mosaic/BUILD:38-63]()

## Test Execution and CI Integration

### Build Configurations

Tests can be built with different jaxlib modes:

```mermaid
graph LR
    subgraph "Build Modes"
        A["--//jax:build_jaxlib=true<br/>Build from source"]
        B["--//jax:build_jaxlib=false<br/>Use PyPI wheel"]
        C["--//jax:build_jaxlib=wheel<br/>Use local wheel"]
    end
    
    subgraph "JAX Build Modes"
        D["--//jax:build_jax=true<br/>Build from source"]
        E["--//jax:build_jax=false<br/>Use PyPI wheel"]
        F["--//jax:build_jax=wheel<br/>Use local wheel"]
    end
    
    subgraph "Test Dependencies"
        G["Source targets"]
        H["@pypi//jaxlib"]
        I["//jaxlib/tools:jaxlib_py_import"]
    end
    
    A --> G
    B --> H
    C --> I
    
    D --> G
    E --> H
    F --> I
    
    style A fill:#e1f5ff
    style D fill:#fff4e1
```

Build flags are defined in:
- [jax/BUILD:36-71]() - JAX build configuration
- [jaxlib/jax.bzl:167-184]() - `if_building_jaxlib()` helper

Sources: [jax/BUILD:36-71](), [jaxlib/jax.bzl:167-184]()

### Environment Variables

Common environment variables used in tests:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `PYTHONWARNINGS` | Control Python warnings | `"error"` (treat warnings as errors) |
| `JAX_PALLAS_USE_MOSAIC_GPU` | Enable Mosaic GPU backend | `"1"` |
| `XLA_FLAGS` | XLA compiler flags | `"--xla_gpu_autotune_level=0"` |
| `XLA_PYTHON_CLIENT_ALLOCATOR` | Memory allocator | `"platform"` |
| `XLA_PYTHON_CLIENT_PREALLOCATE` | GPU memory preallocation | `"0"` or `"1"` |

**Example environment configuration:**
```python
jax_multiplatform_test(
    name = "gpu_memory_flags_test",
    enable_backends = ["gpu"],
    env = {
        "XLA_PYTHON_CLIENT_PREALLOCATE": "1",
    },
)
```

Sources: [tests/BUILD:326-344](), [jaxlib/jax.bzl:277-278]()

### Test Execution Commands

**Run all CPU tests:**
```bash
bazel test //tests:cpu_tests
```

**Run specific test on GPU:**
```bash
bazel test //tests:api_test_gpu
```

**Run with specific configuration:**
```bash
bazel test //tests:api_test_gpu --config=gpu_h100
```

Sources: [jaxlib/jax.bzl:337-355]()

## Special Test Categories

### Multi-Accelerator Tests

Tests requiring multiple devices use the `multiaccelerator` tag:

```python
jax_multiplatform_test(
    name = "array_test",
    enable_configs = ["tpu_v3_x4"],  # 4 TPUs
    tags = ["multiaccelerator"],
)
```

Sources: [tests/BUILD:527-544]()

### Export and Compatibility Tests

Tests for cross-version compatibility:

```python
jax_multiplatform_test(
    name = "export_back_compat_pallas_test",
    deps = [
        "//jax/_src:internal_export_back_compat_test_data",
        "//jax/_src:internal_export_back_compat_test_util",
    ],
)
```

Sources: [tests/pallas/BUILD:264-282]()

### JAX2TF Tests

TensorFlow interoperability tests have special requirements:

```python
jax_multiplatform_test(
    name = "jax2tf_test",
    env = {
        "XLA_PYTHON_CLIENT_ALLOCATOR": "platform",  # Avoid OOM
    },
    tags = ["jax2tf"],
)
```

Sources: [jax/experimental/jax2tf/tests/BUILD:74-93]()

## Test Dependencies and Wheel Building

### Wheel Test Infrastructure

The testing framework supports testing against both built wheels and source:

```mermaid
graph TB
    subgraph "Wheel Building"
        A["jax_wheel"]
        B["jaxlib_wheel"]
        C["jax_cuda_plugin_wheel"]
    end
    
    subgraph "Wheel Import"
        D["py_import<br/>jax_py_import"]
        E["py_import<br/>jaxlib_py_import"]
        F["wheel_additives.zip<br/>Test utilities"]
    end
    
    subgraph "Test Dependencies"
        G["jax_wheel_with_internal_test_util"]
        H["//jax/_src:test_util"]
        I["//jax/_src:internal_test_harnesses"]
    end
    
    A --> D
    B --> E
    
    D --> G
    F --> G
    
    G --> H
    G --> I
    
    style A fill:#e1f5ff
    style D fill:#fff4e1
    style G fill:#ffe1e1
```

**Wheel test utilities are bundled via:**
```python
genrule(
    name = "wheel_additives",
    srcs = [
        "//jax/_src:internal_test_util",
        "//jax/_src:internal_test_harnesses",
        "//jax/_src/pallas:pallas_test_util",
    ],
    outs = ["wheel_additives.zip"],
)
```

Sources: [BUILD.bazel:140-169](), [jaxlib/jax.bzl:212-242]()

### Test Size Validation

Wheel size tests ensure package size remains reasonable:

```python
pytype_test(
    name = "jax_wheel_size_test",
    args = [
        "--wheel-path=$(location :jax_wheel)",
        "--max-size-mib=5",
    ],
    tags = ["manual"],
)
```

Sources: [BUILD.bazel:181-194](), [jaxlib/tools/BUILD.bazel:579-607]()

---

# Page: Package Structure and Deployment

# Package Structure and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [CHANGELOG.md](CHANGELOG.md)
- [WORKSPACE](WORKSPACE)
- [benchmarks/mosaic/BUILD](benchmarks/mosaic/BUILD)
- [benchmarks/mosaic/matmul_bench.py](benchmarks/mosaic/matmul_bench.py)
- [build_wheel.py](build_wheel.py)
- [docs/jax.rst](docs/jax.rst)
- [jax/BUILD](jax/BUILD)
- [jax/__init__.py](jax/__init__.py)
- [jax/_src/config.py](jax/_src/config.py)
- [jax/experimental/jax2tf/tests/BUILD](jax/experimental/jax2tf/tests/BUILD)
- [jax/experimental/mosaic/gpu/examples/BUILD](jax/experimental/mosaic/gpu/examples/BUILD)
- [jax/tools/colab_tpu.py](jax/tools/colab_tpu.py)
- [jax/version.py](jax/version.py)
- [jaxlib/jax.bzl](jaxlib/jax.bzl)
- [jaxlib/jax_python_wheel.bzl](jaxlib/jax_python_wheel.bzl)
- [jaxlib/tools/BUILD.bazel](jaxlib/tools/BUILD.bazel)
- [jaxlib/tools/build_gpu_kernels_wheel.py](jaxlib/tools/build_gpu_kernels_wheel.py)
- [jaxlib/tools/build_gpu_plugin_wheel.py](jaxlib/tools/build_gpu_plugin_wheel.py)
- [jaxlib/tools/build_utils.py](jaxlib/tools/build_utils.py)
- [setup.py](setup.py)
- [tests/BUILD](tests/BUILD)
- [tests/mosaic/BUILD](tests/mosaic/BUILD)
- [tests/pallas/BUILD](tests/pallas/BUILD)
- [tests/version_test.py](tests/version_test.py)

</details>



## Purpose and Scope

This document describes JAX's package organization, public vs private APIs, wheel distribution strategy, and installation options. It covers:

- The separation between the pure Python `jax` package and platform-specific `jaxlib` package
- Public API surface exposed through `jax.*` vs internal `jax._src.*` modules
- Hardware acceleration plugin architecture for CUDA and ROCm
- Version management and compatibility constraints
- Installation extras and dependency configurations

For build system infrastructure details, see [Build System Architecture](#8.2). For version management implementation, see [Configuration and Version Management](#8.1).

---

## Package Architecture Overview

JAX's distribution architecture separates concerns between portable Python code and platform-specific compiled code through a multi-package design.

### Core Package Structure

JAX's distribution consists of three package types:

```mermaid
graph TB
    subgraph "User Installation"
        JaxPackage["jax<br/>Pure Python Package"]
        JaxlibPackage["jaxlib<br/>Platform-specific Package"]
        PluginPackages["Hardware Plugins<br/>jax-cuda12-plugin<br/>jax-cuda13-plugin<br/>jax-rocm7-plugin"]
    end
    
    subgraph "jax Package Contents"
        PublicAPI["Public API<br/>jax/__init__.py exports"]
        JaxNumpy["jax.numpy"]
        JaxRandom["jax.random"]
        JaxLax["jax.lax"]
        JaxSrc["Private Implementation<br/>jax._src/*"]
        JaxExperimental["jax.experimental/*"]
        JaxExtend["jax.extend/*"]
    end
    
    subgraph "jaxlib Package Contents"
        JaxlibCore["_jax.so<br/>XLA Integration"]
        JaxlibMLIR["MLIR Bindings"]
        JaxlibVersion["version.py"]
    end
    
    subgraph "Plugin Package Contents"
        PluginPJRT["PJRT plugins<br/>xla_*_plugin.so"]
        PluginKernels["GPU kernels<br/>_cuda*_kernels.so"]
        MosaicGPU["Mosaic GPU"]
    end
    
    JaxPackage --> PublicAPI
    PublicAPI --> JaxNumpy
    PublicAPI --> JaxRandom
    PublicAPI --> JaxLax
    JaxPackage --> JaxSrc
    JaxPackage --> JaxExperimental
    JaxPackage --> JaxExtend
    
    JaxlibPackage --> JaxlibCore
    JaxlibPackage --> JaxlibMLIR
    JaxlibPackage --> JaxlibVersion
    
    PluginPackages --> PluginPJRT
    PluginPackages --> PluginKernels
    PluginPackages --> MosaicGPU
    
    PublicAPI -.->|"imports"| JaxlibCore
    JaxSrc -.->|"uses"| JaxlibCore
```

**Sources:** [setup.py:51-143](), [jax/BUILD:136-252](), [jax/__init__.py:1-235](), [jaxlib/tools/BUILD.bazel:150-188]()

The `jax` package is platform-independent Python code containing the public API surface and implementation. The `jaxlib` package contains compiled C++ extensions for XLA integration. Hardware-specific plugins provide PJRT interfaces and optimized kernels for GPUs.

---

## Version Management System

JAX maintains strict version compatibility between packages to ensure correct operation across the distributed system.

### Version Calculation Logic

The `_get_version_string()` function in [jax/version.py:33-70]() determines the package version:

```mermaid
graph TD
    Start["_get_version_string()"]
    
    CheckRelease{{"_release_version<br/>is set?"}}
    
    CheckRelease -->|"Yes"| ReturnRelease["Return _release_version<br/>(e.g., '0.9.1')"]
    CheckRelease -->|"No"| CheckEnvSuffix{{"WHEEL_VERSION_SUFFIX<br/>env var set?"}}
    
    CheckEnvSuffix -->|"Yes"| EnvVersion["_version +<br/>WHEEL_VERSION_SUFFIX"]
    CheckEnvSuffix -->|"No"| TryGit["_version_from_git_tree()"]
    
    TryGit --> GitAvailable{{"Git available<br/>and succeeds?"}}
    GitAvailable -->|"Yes"| GitVersion["'{_version}.dev{date}+{hash}'"]
    GitAvailable -->|"No"| DateFallback["_version_from_todays_date()"]
    
    DateFallback --> DateVersion["'{_version}.dev{date}'"]
    
    ReturnRelease --> Output["__version__"]
    EnvVersion --> Output
    GitVersion --> Output
    DateVersion --> Output
```

**Sources:** [jax/version.py:33-70](), [jax/version.py:42-69]()

Version determination follows this priority:
1. **Release builds**: `_release_version` written by build system
2. **Custom suffix**: `_version` + `WHEEL_VERSION_SUFFIX` environment variable
3. **Git-based**: Format `{_version}.dev{date}+{hash}` from git metadata
4. **Date fallback**: Format `{_version}.dev{date}` using current date

### Version Compatibility Requirements

JAX enforces strict version compatibility between packages:

| Package | Current Version | Requirement |
|---------|----------------|-------------|
| `jax` | 0.9.1 ([jax/version.py:24]()) | Base version |
| `jaxlib` | Must match | `>= 0.9.0, <= 0.9.1` |
| CUDA plugins | Must match | `>= 0.9.0, <= 0.9.1` |
| `libtpu` | 0.0.34.* | Exact match required |

**Sources:** [setup.py:22-46](), [jax/version.py:24](), [jax/version.py:159]()

The version constraints from [setup.py:63-69]():
```python
install_requires=[
    f'jaxlib >={_minimum_jaxlib_version}, <={_jax_version}',
    'ml_dtypes>=0.5.0',
    'numpy>=2.0',
    'opt_einsum',
    'scipy>=1.13',
]
```

This ensures:
- `jaxlib` is compatible with `jax` APIs (within same minor version)
- GPU plugins match the `jaxlib` they're designed for
- Core dependencies meet minimum required versions

Mismatched versions cause runtime errors because the Python layer depends on specific C++ API signatures in `jaxlib`.

---

## Wheel Building Infrastructure

JAX uses Bazel with custom macros to build Python wheels for multiple platforms.

### Build Targets and Wheel Types

The build system defines multiple wheel targets:

```mermaid
graph LR
    subgraph "Source Collections"
        JaxSources["jax_sources<br/>(wheel_sources)"]
        JaxlibSources["jaxlib_sources<br/>(wheel_sources)"]
        PluginSources["jax_plugin_sources<br/>(wheel_sources)"]
    end
    
    subgraph "Build Tools"
        BuildWheelTool["build_wheel_tool"]
        BuildGPUKernelsTool["build_gpu_kernels_wheel_tool"]
        BuildGPUPluginTool["build_gpu_plugin_wheel_tool"]
    end
    
    subgraph "Wheel Outputs"
        JaxWheel["jax_wheel<br/>Platform-independent"]
        JaxlibWheel["jaxlib_wheel<br/>Platform-specific"]
        Cuda12PluginWheel["jax_cuda12_plugin_wheel"]
        Cuda12KernelsWheel["jax_cuda12_kernels_wheel"]
        Cuda13Wheels["jax_cuda13_* wheels"]
        RocmWheels["jax_rocm7_* wheels"]
    end
    
    JaxSources --> BuildWheelTool
    BuildWheelTool --> JaxWheel
    
    JaxlibSources --> BuildWheelTool
    BuildWheelTool --> JaxlibWheel
    
    PluginSources --> BuildGPUPluginTool
    BuildGPUPluginTool --> Cuda12PluginWheel
    
    PluginSources --> BuildGPUKernelsTool
    BuildGPUKernelsTool --> Cuda12KernelsWheel
    
    PluginSources --> BuildGPUPluginTool
    BuildGPUPluginTool --> Cuda13Wheels
    
    PluginSources --> BuildGPUPluginTool
    BuildGPUPluginTool --> RocmWheels
```

**Sources:** [BUILD.bazel:28-138](), [jaxlib/tools/BUILD.bazel:138-290](), [build_wheel.py:1-130]()

### Wheel Configuration Flags

The build system supports configuration through Bazel flags:

| Flag | Values | Purpose |
|------|--------|---------|
| `--//jax:build_jax` | `true`, `false`, `wheel` | Controls jax package building |
| `--//jax:build_jaxlib` | `true`, `false`, `wheel` | Controls jaxlib package building |
| `--//jaxlib/tools:output_path` | path string | Output directory for wheels |
| `--//jaxlib/tools:jaxlib_git_hash` | hash string | Git commit identifier |

**Sources:** [jax/BUILD:37-109](), [jaxlib/tools/BUILD.bazel:124-132]()

### Platform-Specific Wheel Tags

```mermaid
graph TB
    subgraph "Platform Detection"
        PlatformCheck{{"platform.system()<br/>+ platform.machine()"}}
    end
    
    subgraph "Linux"
        LinuxX64["Linux x86_64<br/>manylinux_2_27_x86_64"]
        LinuxARM["Linux aarch64<br/>manylinux_2_27_aarch64"]
    end
    
    subgraph "macOS"
        MacX64["macOS x86_64<br/>macosx_11_0_x86_64"]
        MacARM["macOS arm64<br/>macosx_11_0_arm64"]
    end
    
    subgraph "Windows"
        WinAMD64["Windows AMD64<br/>win_amd64"]
    end
    
    PlatformCheck --> LinuxX64
    PlatformCheck --> LinuxARM
    PlatformCheck --> MacX64
    PlatformCheck --> MacARM
    PlatformCheck --> WinAMD64
```

**Sources:** [jaxlib/jax.bzl:62-69](), [jaxlib/tools/build_utils.py:34-35]()

The `PLATFORM_TAGS_DICT` mapping in [jaxlib/jax.bzl:62-69]() defines the wheel platform tags for each OS/architecture combination, ensuring compatibility with Python's wheel installation system.

---

## Public vs Private API Structure

JAX maintains a clear separation between public and private APIs to provide stability guarantees.

### Public API Surface

The public API is explicitly exported through [jax/__init__.py:40-235](). Key modules:

```mermaid
graph TB
    subgraph "jax Package Exports"
        Core["Core Functions<br/>jit, grad, vmap, pmap"]
        ArrayAPI["Array API<br/>Array, ShapeDtypeStruct"]
        Config["Configuration<br/>config, enable_x64"]
        TreeUtil["Tree Utilities<br/>tree, tree_util"]
    end
    
    subgraph "Subpackages"
        NumPy["jax.numpy<br/>NumPy-compatible API"]
        Random["jax.random<br/>PRNG & distributions"]
        Lax["jax.lax<br/>Low-level operations"]
        NN["jax.nn<br/>Neural network ops"]
        SciPy["jax.scipy<br/>SciPy functions"]
        Sharding["jax.sharding<br/>Distribution APIs"]
        Extend["jax.extend<br/>Extension APIs"]
    end
    
    subgraph "Private Implementation"
        JaxSrc["jax._src/*<br/>Internal modules"]
    end
    
    Core -.->|"implemented by"| JaxSrc
    ArrayAPI -.->|"implemented by"| JaxSrc
    NumPy -.->|"implemented by"| JaxSrc
    Random -.->|"implemented by"| JaxSrc
```

**Sources:** [jax/__init__.py:43-190](), [jax/BUILD:136-252]()

### Private Implementation Modules

Internal implementation resides in `jax/_src/`:

| Module | Purpose | Public Access |
|--------|---------|---------------|
| `jax._src.api` | Core transformations | Via `jax.jit`, `jax.grad`, etc. |
| `jax._src.numpy` | NumPy reimplementation | Via `jax.numpy` |
| `jax._src.lax` | LAX primitives | Via `jax.lax` |
| `jax._src.random` | PRNG implementation | Via `jax.random` |
| `jax._src.sharding` | Sharding internals | Via `jax.sharding` |
| `jax._src.config` | Configuration system | Via `jax.config` |

**Sources:** [jax/BUILD:166-246]()

Users should only import from the public `jax.*` namespace. Direct imports from `jax._src` are unsupported and may break between versions.

## Package Dependencies and Extras

The `setup.py` defines required and optional dependencies.

### Core Dependencies

Required packages from [setup.py:63-69]():

```python
install_requires=[
    f'jaxlib >={_minimum_jaxlib_version}, <={_jax_version}',
    'ml_dtypes>=0.5.0',
    'numpy>=2.0',
    'opt_einsum',
    'scipy>=1.13',
]
```

### Installation Extras

Hardware-specific extras bundle additional packages:

| Extra | Packages | Use Case |
|-------|----------|----------|
| `cpu` | None | CPU-only (default) |
| `cuda12` | `jaxlib`, `jax-cuda12-plugin[with-cuda]` | CUDA 12 with bundled libraries |
| `cuda12-local` | `jaxlib`, `jax-cuda12-plugin` | CUDA 12 with system libraries |
| `cuda13` | `jaxlib`, `jax-cuda13-plugin[with-cuda]` | CUDA 13 with bundled libraries |
| `tpu` | `jaxlib`, `libtpu==0.0.34.*`, `requests` | Cloud TPU |
| `rocm` | `jaxlib`, `jax-rocm7-plugin` | AMD ROCm |

**Sources:** [setup.py:70-131]()

The `[with-cuda]` sub-extra includes NVIDIA redistributable CUDA libraries, while `-local` variants expect system-installed CUDA.

### Installation Extra Definitions

The extras provide convenient installation targets:

```python
extras_require = {
    'cpu': [],  # No additional dependencies
    'cuda12': [
        f"jaxlib>={_current_jaxlib_version},<={_jax_version}",
        f"jax-cuda12-plugin[with-cuda]>={_current_jaxlib_version},<={_jax_version}",
    ],
    'cuda12-local': [  # For pre-installed CUDA
        f"jaxlib>={_current_jaxlib_version},<={_jax_version}",
        f"jax-cuda12-plugin>={_current_jaxlib_version},<={_jax_version}",
    ],
    'tpu': [
        f'jaxlib>={_current_jaxlib_version},<={_jax_version}',
        f'libtpu=={_libtpu_version}',
        'requests',
    ],
    # ... additional extras
}
```

**Sources:** [setup.py:70-131]()

The `[with-cuda]` sub-extra on CUDA plugins includes NVIDIA redistributable CUDA libraries, while the `-local` variants assume CUDA is already installed on the system.

---

## Source File Organization

The `wheel_sources` Bazel rule collects files for packaging.

### JAX Wheel Contents

The `jax_sources` target in [BUILD.bazel:28-103]() organizes files:

```mermaid
graph TB
    WheelSources["wheel_sources(name='jax_sources')"]
    
    subgraph "py_srcs (Python Libraries)"
        JaxCore["//jax"]
        Experimental["//jax/experimental:*"]
        Extend["//jax/extend:*"]
        ExampleLibs["//jax/example_libraries:*"]
        Tools["//jax/tools:*"]
        TestUtils["//jax/_src:test_util<br/>//jax/_src:internal_test_*"]
    end
    
    subgraph "data_srcs (Data Files)"
        JaxData["//jax<br/>(py.typed, etc.)"]
    end
    
    subgraph "static_srcs (Metadata)"
        Setup["setup.py"]
        PyProject["pyproject.toml"]
        License["LICENSE"]
        Readme["README.md"]
        PyTyped["py.typed"]
    end
    
    WheelSources --> JaxCore
    WheelSources --> Experimental
    WheelSources --> Extend
    WheelSources --> ExampleLibs
    WheelSources --> Tools
    WheelSources --> TestUtils
    WheelSources --> JaxData
    WheelSources --> Setup
    WheelSources --> PyProject
    WheelSources --> License
    WheelSources --> Readme
    WheelSources --> PyTyped
```

**Sources:** [BUILD.bazel:28-103]()

The `py_srcs` field references `py_library` targets whose sources get included. Test utilities are included to support JAX's public testing infrastructure.

### Jaxlib Wheel Contents

The `jaxlib_sources` target in [jaxlib/tools/BUILD.bazel:152-174]() collects platform-specific files:

```mermaid
graph TB
    JaxlibSources["wheel_sources(name='jaxlib_sources')"]
    
    subgraph "py_srcs (Python)"
        JaxlibPy["//jaxlib"]
    end
    
    subgraph "data_srcs (Binaries)"
        JaxlibBinaries["//jaxlib:jaxlib_binaries"]
        CoreExtension["//jaxlib:_jax<br/>(_jax.so)"]
    end
    
    subgraph "hdr_srcs (Headers)"
        FFIHeaders["@xla//xla/ffi/api:ffi"]
    end
    
    subgraph "static_srcs (Metadata)"
        JaxlibSetup["//jaxlib:setup.py"]
        JaxlibReadme["//jaxlib:README.md"]
        JaxlibLicense["LICENSE.txt"]
        XLAClientPy["//jaxlib:xla_client.py"]
    end
    
    JaxlibSources --> JaxlibPy
    JaxlibSources --> JaxlibBinaries
    JaxlibSources --> CoreExtension
    JaxlibSources --> FFIHeaders
    JaxlibSources --> JaxlibSetup
    JaxlibSources --> JaxlibReadme
    JaxlibSources --> JaxlibLicense
    JaxlibSources --> XLAClientPy
```

**Sources:** [jaxlib/tools/BUILD.bazel:152-174]()

Key components:
- **Python modules**: `//jaxlib` target provides Python API wrappers
- **Binary extensions**: `_jax.so` contains XLA integration
- **FFI headers**: Public headers for JAX FFI from XLA repository
- **Metadata files**: Setup configuration and documentation

---

## Hardware Plugin Architecture

JAX uses a plugin system for hardware acceleration, separating PJRT plugins from kernel libraries.

### Plugin Package Types

JAX distributes two types of GPU plugins:

```mermaid
graph TB
    subgraph "PJRT Plugin Packages"
        Cuda12Plugin["jax-cuda12-plugin<br/>(PJRT interface)"]
        Cuda13Plugin["jax-cuda13-plugin<br/>(PJRT interface)"]
        RocmPlugin["jax-rocm7-plugin<br/>(PJRT interface)"]
    end
    
    subgraph "Kernel Plugin Packages"
        Cuda12Kernels["jax-cuda12-kernels<br/>(Optimized kernels)"]
        Cuda13Kernels["jax-cuda13-kernels<br/>(Optimized kernels)"]
    end
    
    subgraph "PJRT Plugin Contents"
        PJRTPlugin["xla_cuda_plugin.so or<br/>xla_rocm_plugin.so"]
        PluginInit["jax_plugins/xla_cuda*/"]
        PluginVersion["version.py"]
    end
    
    subgraph "Kernel Plugin Contents"
        KernelLib["_cuda*_kernels.so"]
        MosaicGPU["jaxlib/mosaic/gpu"]
        CudaKernels["jaxlib/cuda/*"]
        KernelInit["__init__.py"]
    end
    
    Cuda12Plugin --> PJRTPlugin
    Cuda12Plugin --> PluginInit
    Cuda12Plugin --> PluginVersion
    
    Cuda12Kernels --> KernelLib
    Cuda12Kernels --> MosaicGPU
    Cuda12Kernels --> CudaKernels
    Cuda12Kernels --> KernelInit
```

**Sources:** [jaxlib/tools/BUILD.bazel:211-238](), [jaxlib/tools/build_gpu_plugin_wheel.py:99-174](), [jaxlib/tools/build_gpu_kernels_wheel.py:79-150]()

### Plugin Build Configuration

PJRT plugin wheels are built via [jaxlib/tools/build_gpu_plugin_wheel.py:1-174]():

```python
def prepare_cuda_plugin_wheel(wheel_sources_path, *, cpu, cuda_version, ...):
    """Assembles PJRT plugin wheel sources"""
    plugin_dir = wheel_sources_path / "jax_plugins" / f"xla_cuda{cuda_version}"
    # Copy plugin .so file
    # Write setup.py with CUDA dependencies
    # Configure platform-specific tags
```

Kernel plugin wheels are built via [jaxlib/tools/build_gpu_kernels_wheel.py:1-190]():

```python
def prepare_cuda_kernels_wheel(wheel_sources_path, *, cuda_version, ...):
    """Assembles kernel plugin wheel sources"""
    # Copy kernel .so files
    # Include Mosaic GPU Python code
    # Configure CUDA dependencies
```

**Sources:** [jaxlib/tools/build_gpu_plugin_wheel.py:99-150](), [jaxlib/tools/build_gpu_kernels_wheel.py:79-150]()

### Plugin Build Process

The GPU plugin wheel building process:

1. **Collect sources**: [jaxlib/tools/BUILD.bazel:209-236]() defines `jax_plugin_sources`
2. **Build wheel**: [jaxlib/tools/BUILD.bazel:238-280]() creates platform-specific wheels
3. **Setup configuration**: [jaxlib/tools/build_gpu_kernels_wheel.py:79-87]() writes `setup.cfg` with platform tags

The CUDA plugin setup is updated with NVIDIA dependency information:
```python
build_utils.update_setup_with_cuda_and_nvidia_wheel_versions(
    wheel_sources_path, cuda_version, nvidia_wheel_versions_data
)
```

**Sources:** [jaxlib/tools/build_gpu_kernels_wheel.py:125-127]()

---

## Version Compatibility Enforcement

JAX enforces version compatibility at import time to prevent mismatched packages from causing runtime errors.

### Version Check Implementation

```mermaid
graph TD
    ImportJax["import jax"]
    
    CheckVersion["check_jaxlib_version()<br/>in jax._src.lib"]
    
    GetVersions["Get jaxlib.__version__<br/>Get jax.__version__"]
    
    CompareMin{{"jaxlib_version >=<br/>_minimum_jaxlib_version?"}}
    
    CompareMax{{"jaxlib_version <=<br/>jax_version?"}}
    
    Success["Import succeeds"]
    ErrorMin["Raise RuntimeError:<br/>jaxlib too old"]
    ErrorMax["Raise RuntimeError:<br/>jaxlib too new"]
    
    ImportJax --> CheckVersion
    CheckVersion --> GetVersions
    GetVersions --> CompareMin
    
    CompareMin -->|No| ErrorMin
    CompareMin -->|Yes| CompareMax
    
    CompareMax -->|No| ErrorMax
    CompareMax -->|Yes| Success
```

**Sources:** [tests/version_test.py:1-162]()

The version check logic ensures:
- **Minimum version**: `jaxlib_version >= _minimum_jaxlib_version` from [jax/version.py:155]()
- **Maximum version**: `jaxlib_version <= jax_version` to prevent API mismatches

This is critical because jaxlib exposes C++ APIs that the `jax` Python package depends on, and breaking changes can occur between versions.

---

## Build System Integration

The build configuration coordinates multiple components to produce distributable packages.

### Top-Level Build Targets

| Target | Type | Output | Purpose |
|--------|------|--------|---------|
| `jax_wheel` | `jax_wheel` rule | `jax-*.whl` | Python package wheel |
| `jax_wheel_editable` | `jax_wheel` rule | Editable install | Development mode |
| `jaxlib_wheel` | `jax_wheel` rule | `jaxlib-*.whl` | Platform-specific wheel |
| `jax_cuda12_plugin_wheel` | `jax_wheel` rule | `jax-cuda12-plugin-*.whl` | CUDA 12 plugin |
| `jax_py_import` | `py_import` rule | Unpacked wheel | Bazel test dependency |

**Sources:** [BUILD.bazel:115-161](), [jaxlib/tools/BUILD.bazel:174-290]()

### Wheel Generation Flow

```mermaid
graph LR
    subgraph "Source Collection"
        WheelSources["wheel_sources rule<br/>Collects py_srcs, data, static"]
    end
    
    subgraph "Wheel Building"
        WheelBinary["Wheel builder<br/>py_binary"]
        BuildScript["build_wheel.py or<br/>build_gpu_kernels_wheel.py"]
    end
    
    subgraph "Output"
        WheelFile[".whl file<br/>in output_path"]
        PyImport["py_import<br/>(for testing)"]
    end
    
    WheelSources --> WheelBinary
    BuildScript --> WheelBinary
    WheelBinary --> WheelFile
    WheelFile --> PyImport
```

**Sources:** [jaxlib/jax.bzl:1-600](), [build_wheel.py:1-130]()

The `jax_wheel` macro in [jaxlib/jax.bzl]() orchestrates:
1. Source collection via `wheel_sources`
2. Invocation of wheel builder binary
3. Platform tag determination
4. Output file generation

---

## Distribution and Installation

JAX is distributed through PyPI as multiple packages.

### Installation Commands

Common installation patterns:

| Command | Installed Packages | Use Case |
|---------|-------------------|----------|
| `pip install jax` | `jax`, `jaxlib` | CPU-only usage |
| `pip install jax[cuda12]` | + `jax-cuda12-plugin[with-cuda]` | NVIDIA GPU with bundled CUDA 12 |
| `pip install jax[cuda12-local]` | + `jax-cuda12-plugin` | NVIDIA GPU with system CUDA 12 |
| `pip install jax[cuda13]` | + `jax-cuda13-plugin[with-cuda]` | NVIDIA GPU with bundled CUDA 13 |
| `pip install jax[tpu]` | + `libtpu==0.0.34.*`, `requests` | Google Cloud TPU |
| `pip install jax[rocm]` | + `jax-rocm7-plugin` | AMD GPUs with ROCm 7 |

**Sources:** [setup.py:70-131]()

### Installation with System CUDA

The `-local` extras install plugin packages without bundled CUDA libraries:

```bash
# Requires CUDA 12 installed on system
pip install jax[cuda12-local]
```

This is useful when CUDA is pre-installed or when using conda environments with CUDA packages.

### PyPI Package Relationships

JAX's multi-package structure on PyPI:

```mermaid
graph TB
    subgraph "Base Installation"
        JaxPyPI["jax<br/>(platform-independent)"]
        JaxlibPyPI["jaxlib<br/>(platform-specific)"]
    end
    
    subgraph "CUDA 12 Ecosystem"
        Cuda12PJRT["jax-cuda12-plugin<br/>(PJRT)"]
        Cuda12Kernels["jax-cuda12-kernels<br/>(optimized kernels)"]
        NvidiaDeps["NVIDIA wheels<br/>(cuda-runtime, etc.)"]
    end
    
    subgraph "CUDA 13 Ecosystem"
        Cuda13PJRT["jax-cuda13-plugin"]
        Cuda13Kernels["jax-cuda13-kernels"]
    end
    
    subgraph "Other Backends"
        RocmPlugin["jax-rocm7-plugin"]
        LibTPU["libtpu<br/>(exact version)"]
    end
    
    JaxPyPI -->|"requires"| JaxlibPyPI
    JaxPyPI -.->|"extras[cuda12]"| Cuda12PJRT
    JaxPyPI -.->|"extras[cuda12]"| Cuda12Kernels
    Cuda12PJRT -.->|"[with-cuda]"| NvidiaDeps
    
    JaxPyPI -.->|"extras[cuda13]"| Cuda13PJRT
    JaxPyPI -.->|"extras[rocm]"| RocmPlugin
    JaxPyPI -.->|"extras[tpu]"| LibTPU
```

**Sources:** [setup.py:63-131]()

Version constraints ensure compatibility:
- `jaxlib` version must be `>= 0.9.0` and `<= 0.9.1` for JAX 0.9.1
- Plugin versions must match `jaxlib` version
- `libtpu` requires exact match `0.0.34.*` for Cloud TPU support

---

## Testing Package Builds

The build system includes infrastructure to test both source builds and wheel installations.

### Test Dependency Configuration

```mermaid
graph TB
    subgraph "Test Modes"
        SourceTest["Source Build Test<br/>--//jax:build_jax=true"]
        PyPITest["PyPI Wheel Test<br/>--//jax:build_jax=false"]
        WheelTest["Local Wheel Test<br/>--//jax:build_jax=wheel"]
    end
    
    subgraph "Dependencies"
        JaxSource["//jax (source)"]
        JaxWheel["@pypi_jax//:whl"]
        JaxImport["//jax_py_import"]
        Jaxlib["jaxlib package"]
    end
    
    SourceTest --> JaxSource
    SourceTest --> Jaxlib
    
    PyPITest --> JaxWheel
    PyPITest --> Jaxlib
    
    WheelTest --> JaxImport
    WheelTest --> Jaxlib
```

**Sources:** [jaxlib/jax.bzl:209-239](), [BUILD.bazel:157-170]()

The `_get_jax_test_deps` function in [jaxlib/jax.bzl:209-239]() selects test dependencies based on build configuration:
- **Source build**: Direct dependency on `//jax` package
- **PyPI mode**: Uses wheel from `@pypi_jax`
- **Wheel mode**: Uses locally-built wheel via `py_import`

### Wheel Size Validation

```python
pytype_test(
    name = "jax_wheel_size_test",
    args = [
        "--wheel-path=$(location :jax_wheel)",
        "--max-size-mib=5",
    ],
)
```

**Sources:** [BUILD.bazel:172-185]()

This test ensures the pure Python `jax` wheel remains small (< 5 MiB), preventing accidental inclusion of large files.