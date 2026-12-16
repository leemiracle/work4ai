<!-- source: DeepWiki mcp.deepwiki.com · repo jax-ml/jax · page 1 Overview · fetched 2026-11-19 -->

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

