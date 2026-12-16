<!-- source: DeepWiki mcp.deepwiki.com · repo tile-ai/tilelang · page 12 API Reference · fetched 2026-11-17 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gemm/example_gemm_autotune_early_stop.py](examples/gemm/example_gemm_autotune_early_stop.py)
- [tilelang/__init__.py](tilelang/__init__.py)
- [tilelang/autotuner/param.py](tilelang/autotuner/param.py)
- [tilelang/autotuner/tuner.py](tilelang/autotuner/tuner.py)
- [tilelang/cache/__init__.py](tilelang/cache/__init__.py)
- [tilelang/cache/kernel_cache.py](tilelang/cache/kernel_cache.py)
- [tilelang/env.py](tilelang/env.py)
- [tilelang/jit/__init__.py](tilelang/jit/__init__.py)
- [tilelang/jit/kernel.py](tilelang/jit/kernel.py)

</details>



## Purpose and Scope

This section provides comprehensive reference documentation for all public TileLang modules and their APIs. It covers the Python interfaces that users interact with when writing, compiling, and optimizing GPU/CPU kernels. TileLang employs a Pythonic syntax with an underlying compiler infrastructure built on top of TVM [docs/index.md:5-8]().

As a PARENT page, this document outlines the high-level architecture and links to child pages for each module:
- **[tilelang.language API](#12.1)**: Complete reference for `T.*` language constructs and functions [tilelang/language/__init__.py:1-14]().
- **[tilelang.jit API](#12.2)**: Reference for JIT compilation functions and `JITKernel` class [tilelang/jit/__init__.py:1-179]().
- **[tilelang.autotuner API](#12.3)**: Reference for auto-tuning decorator and `AutoTuner` class [tilelang/autotuner/tuner.py:1-186]().
- **[tilelang.transform API](#12.4)**: Reference for transformation passes and pass configuration [tilelang/transform/__init__.py:1-60]().
- **[tilelang.cache API](#12.5)**: Reference for kernel caching system and configuration [tilelang/cache/kernel_cache.py:1-173]().
- **[tilelang.layout API](#12.6)**: Reference for `Layout` and `Fragment` classes and factory functions [tilelang/layout/layout.py:1-10]().

Sources: [docs/index.md:5-8](), [tilelang/language/__init__.py:1-14](), [tilelang/jit/__init__.py:1-179](), [tilelang/autotuner/tuner.py:1-186](), [tilelang/transform/__init__.py:1-60](), [tilelang/cache/kernel_cache.py:1-173](), [tilelang/layout/layout.py:1-10]()

## Module Architecture

The following diagrams bridge the high-level system concepts to the specific code entities found in the TileLang repository, highlighting key classes and functions backing major system components.

### TileLang Functional Components to Code Entities

```mermaid
graph TB
    subgraph "DSL_Language_Space"
        T_PrimFunc["PrimFunc (tilelang/language/eager/builder.py)"]
        T_Kernel["Kernel (tilelang/language/kernel.py)"]
        T_GEMM["gemm (tilelang/language/gemm_op.py)"]
        T_Layout["Layout (tilelang/layout/layout.py)"]
        T_Builtin["Builtins (tilelang/language/builtin.py)"]
    end
    
    subgraph "JIT_Execution_Space"
        JITKernel["JITKernel (tilelang/jit/kernel.py)"]
        CompileFunc["compile() (tilelang/jit/__init__.py:94-173)"]
        BaseAdapter["BaseKernelAdapter (tilelang/jit/adapter/base.py)"]
        TVMFFIAdapter["TVMFFIKernelAdapter (tilelang/jit/adapter/tvm_ffi.py)"]
        CythonAdapter["CythonKernelAdapter (tilelang/jit/adapter/cython/adapter.py)"]
        CuTeDSLAdapter["CuTeDSLKernelAdapter (tilelang/jit/adapter/cutedsl/kernel_cache.py)"]
    end
    
    subgraph "Optimization_Space"
        AutoTuner["AutoTuner (tilelang/autotuner/tuner.py:135-154)"]
        AutotuneResult["AutotuneResult (tilelang/autotuner/param.py:155-172)"]
        CompileArgs["CompileArgs (tilelang/autotuner/param.py:48-66)"]
        ProfileArgs["ProfileArgs (tilelang/autotuner/param.py:98-135)"]
        KernelParam["KernelParam (tilelang/engine/param.py)"]
    end
    
    subgraph "Persistence_Space"
        KCache["KernelCache (tilelang/cache/kernel_cache.py:35-58)"]
        CachedDecorator["cached() (tilelang/cache/__init__.py:76-99)"]
    end
    
    T_PrimFunc --> CompileFunc
    CompileFunc --> CachedDecorator
    CachedDecorator --> KCache
    CompileFunc --> JITKernel
    JITKernel --> BaseAdapter
    BaseAdapter --> TVMFFIAdapter
    BaseAdapter --> CythonAdapter
    BaseAdapter --> CuTeDSLAdapter
    AutoTuner --> CompileFunc
    AutoTuner --> AutotuneResult
    AutotuneResult --> KernelParam
    CompileArgs --> CompileFunc
    ProfileArgs --> AutoTuner
    T_Builtin --> T_PrimFunc
```

Sources: [tilelang/jit/__init__.py:92-171](), [tilelang/jit/kernel.py:40-59](), [tilelang/cache/kernel_cache.py:35-58](), [tilelang/engine/param.py:1-16](), [tilelang/language/builtin.py:49-160](), [tilelang/autotuner/tuner.py:105-186](), [tilelang/autotuner/param.py:48-172](), [tilelang/cache/__init__.py:76-99]()

---

### From Natural Language Space to TileLang Code Entities

This diagram maps user-facing terms and concepts to the underlying codebase classes and functions, bridging natural language with TileLang internals.

```mermaid
graph LR
    User["UserDescription"]
    DSL["DSLConstructs"]
    JIT["JITCompilation"]
    Cache["KernelCache"]
    Autotuner["AutoTuning"]

    User --> DSL
    User --> JIT
    User --> Cache
    User --> Autotuner

    DSL --> T_PrimFunc["PrimFunc (tilelang/language/eager/builder.py)"]
    DSL --> T_Kernel["Kernel (tilelang/language/kernel.py)"]
    DSL --> T_Builtin["Builtins (tilelang/language/builtin.py)"]

    JIT --> CompileFunc["compile() (tilelang/jit/__init__.py:94-173)"]
    CompileFunc --> JITKernel["JITKernel (tilelang/jit/kernel.py:41-150)"]

    Cache --> KCache["KernelCache (tilelang/cache/kernel_cache.py:35-173)"]
    Cache --> CachedDecorator["cached() (tilelang/cache/__init__.py:76-99)"]

    Autotuner --> AutoTuner["AutoTuner (tilelang/autotuner/tuner.py:135-154)"]
    AutoTuner --> AutotuneResult["AutotuneResult (tilelang/autotuner/param.py:155-172)"]
```

Sources: [tilelang/language/eager/builder.py:1-50](), [tilelang/language/kernel.py:1-10](), [tilelang/jit/__init__.py:90-174](), [tilelang/cache/kernel_cache.py:35-173](), [tilelang/autotuner/tuner.py:100-186](), [tilelang/jit/kernel.py:41-150](), [tilelang/cache/__init__.py:76-99](), [tilelang/autotuner/param.py:155-172]()

---

## Core Module Overview

### tilelang (Top-level Module)

The top-level `tilelang` module provides the primary entry points for kernel compilation and configuration, managing logging, environment setup, and lazy loading of native libraries.

| Symbol | Type | Description |
|--------|------|-------------|
| `tilelang.compile()` | Function | Compile a `PrimFunc` into a `JITKernel`. Supports multiple compilation targets and execution backends with pass configuration overrides [tilelang/jit/__init__.py:94-173](). |
| `tilelang.par_compile()` | Function | Compile multiple `PrimFunc` objects in parallel with an execution backend option [tilelang/jit/__init__.py:176-179](). |
| `tilelang.env` | Module | Environment configuration utilities handling paths, versions, and platform specifics [tilelang/env.py:1-160](). |
| `tilelang.Profiler` | Class | Profiling and benchmarking utilities for kernel execution [tilelang/jit/kernel.py:21-30](). |

Sources: [tilelang/jit/__init__.py:1-179](), [tilelang/env.py:1-160](), [tilelang/jit/kernel.py:21-30]()

---

### tilelang.language (T.*)

The `tilelang.language` module is the user-facing DSL containing key language constructs for kernel programming.

- **Core primitives**: `T.prim_func` for declaring kernel functions; `T.Kernel` to launch CUDA/CPU kernels with thread/block configurations [tilelang/language/kernel.py:1-14]().
- **Operations**: `T.gemm`, `T.copy`, `T.reduce_sum`, and other computational primitives [tilelang/language/gemm_op.py:1-30]().
- **Intrinsics**: Low-level hardware intrinsic operations such as `T.__ldg` for memory load, `T.__ffs` for bit operations, and `T.access_ptr` for memory pointer manipulation [tilelang/language/builtin.py:49-160]().
- **Builtin Op Registry**: Backend-neutral intrinsic ops registered in the C++ layer for hardware acceleration [src/op/builtin.h:51-129]().

For details, see [tilelang.language API](#12.1).

Sources: [tilelang/language/__init__.py:1-14](), [tilelang/language/kernel.py:1-14](), [tilelang/language/builtin.py:49-160](), [src/op/builtin.h:51-129]()

---

### tilelang.jit

The `tilelang.jit` module offers APIs for compiling and running TileLang kernel functions with various execution backends.

- **`JITKernel`** class: Encapsulates a compiled TileLang function, integrates the compiled artifact, backend adapter, and callable interface [tilelang/jit/kernel.py:41-150]().
- Supports multiple backends: TVM FFI, Cython, NVRTC, CuTeDSL, Metal, and PTO [tilelang/jit/kernel.py:13-20]().
- **`compile()` function**: Compile a `PrimFunc` to a `JITKernel` using environment variables, pass configs, and backend choices [tilelang/jit/__init__.py:94-173]().

For details, see [tilelang.jit API](#12.2).

Sources: [tilelang/jit/kernel.py:40-150](), [tilelang/jit/__init__.py:90-174](), [tilelang/jit/kernel.py:13-20]()

---

### tilelang.autotuner

The `tilelang.autotuner` module automates performance tuning by searching kernel configurations and compiling candidates.

- **`AutoTuner`** class manages the tuning lifecycle: compiling kernels, benchmarking, and storing best configurations [tilelang/autotuner/tuner.py:135-154]().
- Uses typed configuration containers `CompileArgs` and `ProfileArgs` for compilation and benchmarking parameters [tilelang/autotuner/param.py:48-151]().
- The `AutotuneResult` class stores best known latency, config, and compiled kernel [tilelang/autotuner/param.py:155-172]().
- Supports integration with the `@autotune` decorator for ease of use in user code [examples/gemm/example_gemm_autotune_early_stop.py:100-106]().

For details, see [tilelang.autotuner API](#12.3).

Sources: [tilelang/autotuner/tuner.py:105-186](), [tilelang/autotuner/param.py:48-172](), [examples/gemm/example_gemm_autotune_early_stop.py:100-106]()

---

### tilelang.transform

The `tilelang.transform` module provides compiler passes that transform and optimize TileLang IR.

- **PassConfigKey**: Enumerates flags to enable or disable specific compiler passes and features such as fast math, async copy, debugging line directives [tilelang/transform/pass_config.py:10-160]().
- Passes include **LayoutInference** (infers tensor layouts), **LowerTileOp** (lowers TileLang operators), and **InjectSoftwarePipeline** (inserts software pipeline stages) [tilelang/transform/__init__.py:30-60]().
- Users can customize compilation via the PassConfigKey and PassContext interfaces.

For details, see [tilelang.transform API](#12.4).

Sources: [tilelang/transform/pass_config.py:10-160](), [tilelang/transform/__init__.py:30-60]()

---

### tilelang.cache

The `tilelang.cache` module implements kernel caching to avoid redundant compilations.

- **`KernelCache`**: Centralized cache managing on-disk and in-memory key-value pairs for compiled kernel sources, libraries, parameters, and manifests [tilelang/cache/kernel_cache.py:35-173]().
- Supports multiple execution backends with backend-specific cache implementations [tilelang/cache/__init__.py:1-99]().
- Provides the `cached()` decorator/function which wraps compilation requests with caching logic [tilelang/cache/__init__.py:76-99]().
- Cache keys incorporate TileLang version, platform, and backend to avoid stale hits [tilelang/cache/kernel_cache.py:139-150]().

For details, see [tilelang.cache API](#12.5).

Sources: [tilelang/cache/kernel_cache.py:35-173](), [tilelang/cache/__init__.py:10-99]()

---

### tilelang.layout

The `tilelang.layout` module defines `Layout` and `Fragment` abstractions.

- `Layout` classes represent tensor memory layouts with forward and inverse mappings, including swizzling and replication for hardware efficiency [tilelang/layout/layout.py:1-10]().
- `Fragment` classes encapsulate hardware-specific data fragments for tensor cores and matrix instructions.
- Factory functions exist for architecture-specific layout creation, supporting NVIDIA Ampere, Hopper, AMD CDNA, and more.

For details, see [tilelang.layout API](#12.6).

Sources: [tilelang/layout/layout.py:1-10](), [tilelang/layout/fragment.py:1-10]()

---

## Typical Compilation Workflow

The following sequence diagram shows how TileLang compiles a user-defined kernel from DSL description to executable with caching and backends.

### Kernel Compilation and Execution Flow

```mermaid
sequenceDiagram
    participant User as "User (Python DSL)"
    participant JIT as "tilelang.jit: compile()"
    participant Cache as "tilelang.cache: KernelCache"
    participant Transform as "tilelang.transform: Passes"
    participant Backend as "tilelang.backend (C++/TVM)"

    User->>JIT: Call compile(prim_func)
    JIT->>Cache: Check cached compiled kernel
    alt Cache Hit
        Cache-->>JIT: Return cached JITKernel
    else Cache Miss
        JIT->>Transform: Run passes (LayoutInference, LowerTileOp, etc.)
        Transform->>Backend: Generate source and compile (CUDA, LLVM, etc.)
        Backend-->>JIT: CompiledArtifact
        JIT->>Cache: Store compiled kernel artifact
        Cache-->>JIT: Return new JITKernel
    end
    JIT-->>User: Return callable kernel (JITKernel.torch_function)
```

Sources: [tilelang/jit/__init__.py:92-171](), [tilelang/jit/kernel.py:130-150](), [tilelang/cache/kernel_cache.py:35-56](), [tilelang/transform/__init__.py:30-60]()

---

## API Entry Point Summary

| Task | Module | Primary Symbols & Classes |
|---|---|---|
| Writing Kernels (DSL) | `tilelang.language` | `prim_func`, `Kernel`, `gemm`, `access_ptr` |
| JIT Compilation & Execution | `tilelang.jit` | `compile()`, `par_compile()`, `JITKernel` |
| Auto-tuning & Performance | `tilelang.autotuner` | `AutoTuner`, `CompileArgs`, `ProfileArgs`, `AutotuneResult` |
| Compilation Passes | `tilelang.transform` | `PassConfigKey`, `PassContext`, `LayoutInference`, `LowerTileOp` |
| Kernel Caching | `tilelang.cache` | `KernelCache`, `cached()` decorator |
| Memory Layout & Fragments | `tilelang.layout` | `Layout`, `Fragment`, layout factories |

Sources: [tilelang/jit/__init__.py:90-173](), [tilelang/autotuner/tuner.py:135-154](), [tilelang/autotuner/param.py:48-172](), [tilelang/transform/__init__.py:30-60](), [tilelang/cache/__init__.py:76-99](), [tilelang/language/builtin.py:49-160](), [tilelang/layout/layout.py:1-10]()

---

## Next Steps

For detailed documentation of each module:

- **Language constructs**: See [tilelang.language API](#12.1)
- **JIT compilation**: See [tilelang.jit API](#12.2)
- **Auto-tuning**: See [tilelang.autotuner API](#12.3)
- **Transformations**: See [tilelang.transform API](#12.4)
- **Caching**: See [tilelang.cache API](#12.5)
- **Layouts**: See [tilelang.layout API](#12.6)

---

This concludes the API Reference parent page for TileLang.

---

