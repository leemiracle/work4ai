<!-- source: DeepWiki mcp.deepwiki.com · repo tile-ai/tilelang · page 4 JIT Compilation System · fetched 2026-11-17 -->

# JIT Compilation System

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

The JIT Compilation System transforms TileLang Python DSL programs into executable GPU kernels through a coordinated sequence of compilation, caching, and backend execution management. This system forms the critical bridge from high-level TileLang source code to hardware-specific machine code, handling kernel function decoration, cache reuse, compiling with target-specific passes, and runtime invocation.

This page provides a high-level overview of the JIT infrastructure, including decorators and execution modes, kernel caching, backend adapter selection, source wrapping for host-device interaction, and runtime validation for dynamic shapes. For further details on each subsystem, please refer to the linked child pages.

See also the IR transformation pipeline in [Compilation Pipeline and IR Transformations](#5) and the TileLang DSL syntax in [TileLang Language Reference](#3).

Child pages covering each subsystem:
- [JIT Decorators and Execution Modes](#4.1) — `@tilelang.jit` decorator, lazy vs eager modes, and compilation APIs
- [Kernel Caching System](#4.2) — Multi-level caching (memory and disk), cache keying, and invalidation
- [Execution Backend Adapters](#4.3) — Execution backends: Cython, TVM FFI, NVRTC, CuTeDSL, PTO DSL
- [Source Wrapper and Host Code Generation](#4.4) — Host-side kernel wrappers, error handling, initialization code
- [Dynamic Shapes and Runtime Validation](#4.5) — Symbolic shapes support, runtime resolution, and input validation

Sources: [tilelang/jit/__init__.py:92-171](), [tilelang/cache/kernel_cache.py:36-60]()

## System Architecture

The TileLang JIT compilation system is modular and layered, orchestrating kernel compilation, caching, and runtime execution with clear boundaries:

Diagram: JIT System Architecture and Component Relationships
```mermaid
graph TB
    User["UserCode: @tilelang.jit def kernel(...)"]
    
    subgraph "tilelang/jit/__init__.py"
        jit["jit() [tilelang/jit/__init__.py:92-171]"]
        compile["compile() [tilelang/jit/__init__.py:92-171]"]
        par_compile["par_compile() [tilelang/jit/__init__.py:176-179]"]
    end
    
    subgraph "tilelang/jit/kernel.py"
        JITKernel["JITKernel class [tilelang/jit/kernel.py:41-78]"]
        compile_adapter["_compile_and_create_adapter() [tilelang/jit/kernel.py:140-149]"]
        from_database["from_database() [tilelang/jit/kernel.py:152-166]"]
    end
    
    subgraph "tilelang/cache/kernel_cache.py"
        cached["cached() [tilelang/cache/__init__.py:76-90]"]
        KernelCache["KernelCache class [tilelang/cache/kernel_cache.py:35-60]"]
        memory_cache["_memory_cache [tilelang/cache/kernel_cache.py:47]"]
    end
    
    subgraph "tilelang/backend/module.py"
        BackendContext["BackendContext class [tilelang/backend/module.py:23-23]"]
    end
    
    subgraph "tilelang/jit/adapter/"
        CythonAdapter["CythonKernelAdapter [tilelang/jit/kernel.py:16]"]
        TVMFFIAdapter["TVMFFIKernelAdapter [tilelang/jit/kernel.py:18]"]
        CuTeDSLAdapter["CuTeDSLKernelAdapter [tilelang/jit/kernel.py:17]"]
        MetalAdapter["MetalKernelAdapter [tilelang/jit/kernel.py:19]"]
    end
    
    User --> jit
    User --> compile
    User --> par_compile
    
    compile --> cached
    par_compile --> compile
    
    cached --> KernelCache
    
    memory_cache -.->|"Cache Hit"| JITKernel
    
    from_database --> JITKernel
    JITKernel --> compile_adapter
    
    compile_adapter --> TVMFFIAdapter
    compile_adapter --> CythonAdapter
```

This flow highlights:
- **Entry Points**: User code decorated with `@tilelang.jit` calls into `compile` or `jit` APIs to initiate compilation [tilelang/jit/__init__.py:92-171]().
- **Caching Layer**: The `cached` function orchestrates kernel caching via the `KernelCache` singleton, preventing redundant compilation [tilelang/cache/__init__.py:76-90](), [tilelang/cache/kernel_cache.py:35-60]().
- **JITKernel**: The core wrapper class managing compilation, adapter creation, and invocation of compiled kernels [tilelang/jit/kernel.py:41-78]().
- **Backend Context**: Target and backend resolution contexts are passed down to determine execution environments [tilelang/backend/module.py:23-23]().
- **Execution Backend Adapters**: Multiple adapter implementations translate compiled kernels to runtime callable functions [tilelang/jit/kernel.py:16-20]().

Sources: [tilelang/jit/__init__.py:92-179](), [tilelang/cache/kernel_cache.py:35-60](), [tilelang/jit/kernel.py:41-166](), [tilelang/cache/__init__.py:76-90]()

## JIT Decorators and Execution Modes

The main entry for JIT compilation is the `@tilelang.jit` decorator, which wraps TileLang DSL kernels and manages their compilation and execution lifecycle. Users may specify:

- **Execution Backend**: Options such as `"tvm_ffi"`, `"cython"`, `"nvrtc"`, `"torch"`, or `"cutedsl"` control how the compiled kernel is executed [tilelang/jit/__init__.py:93-97]().
- **Compilation Targets**: Target hardware architectures and device types via string names, dictionaries, or TVM target objects [tilelang/jit/__init__.py:98-100]().
- **Lazy vs Eager Modes**: Compile on demand (lazy) or upfront (eager) kernel compilation strategies.
- **Pass Configurations**: Custom compiler pass arguments influencing optimizations and code generation [tilelang/jit/__init__.py:101-102]().

The compilation interface (`compile()`) supports fine-grained control over the JIT process, integrating pass configuration and output indexing for multi-output kernels [tilelang/jit/__init__.py:94-103]().

For comprehensive technical details, see [JIT Decorators and Execution Modes](#4.1).

Sources: [tilelang/jit/__init__.py:92-171](), [tilelang/cache/__init__.py:67-90]()

## Kernel Caching System

TileLang adopts a sophisticated multi-level kernel caching infrastructure encapsulated by the `KernelCache` class. Features include:

- **In-Memory Cache**: To speed up repeated re-invocations in a single process [tilelang/cache/kernel_cache.py:47]().
- **Disk Persistence**: Kernels are cached on disk in organized namespace directories following semantic versioning and machine architecture [tilelang/cache/kernel_cache.py:35-59]().
- **Cache Keying**: Incorporates TileLang version, platform, compilation flags, compiler pass configurations, and a content-based build stamp of native libraries to ensure cache correctness [tilelang/cache/kernel_cache.py:86-150]().
- **Cache File Artifacts**: Store source files (`kernel.cu`, `wrapped_kernel.cu`), compiled objects (`kernel_lib.so`), parameters (`params.json`), and metadata (`manifest.json`) [tilelang/cache/kernel_cache.py:38-56]().
- **Thread Safety**: Locks around caching operations for concurrent compilation scenarios [tilelang/cache/kernel_cache.py:46]().
  
Cache invalidation automatically triggers on changes to dependencies or compilation parameters to avoid stale kernel usage.

For deep technical coverage, see [Kernel Caching System](#4.2).

Sources: [tilelang/cache/kernel_cache.py:35-150]()

## Execution Backend Adapters

Execution adapters abstract how compiled kernels are exposed as callable functions to the host runtime. TileLang supports multiple backends, selectable based on target platform and user preference:

| Execution Backend | Adapter Class | Implementation Details |
|-------------------|---------------|------------------------|
| `"tvm_ffi"`       | `TVMFFIKernelAdapter` | Direct invocation of TVM PackedFuncs with PyTorch tensor interop [tilelang/jit/kernel.py:18]() |
| `"cython"`        | `CythonKernelAdapter` | Compiled C++ wrappers generated via Cython for performance [tilelang/jit/kernel.py:16]() |
| `"nvrtc"`         | `NVRTCKernelAdapter` | Runtime compilation with NVIDIA NVRTC and CUDA driver APIs |
| `"cutedsl"`       | `CuTeDSLKernelAdapter` | CuTeDSL-generated kernels, Python integrated host/device code [tilelang/jit/kernel.py:17]() |
| `"metal"`         | `MetalKernelAdapter` | Apple Metal GPU execution support [tilelang/jit/kernel.py:19]() |

Backend selection is resolved through `_resolve_cache_dispatch()` considering the target arch and environment, enabling uniform API usage [tilelang/cache/__init__.py:39-74]().

For in-depth backend adapter descriptions and trade-offs, see [Execution Backend Adapters](#4.3).

Sources: [tilelang/jit/kernel.py:16-20](), [tilelang/cache/__init__.py:39-74]()

## Source Wrapper and Host Code Generation

The source wrapper subsystem encapsulates low-level device kernel source code with host-side launching wrappers. Responsibilities include:

- Marshalling inputs and outputs between Python and device kernels.
- Generating error checking code to catch and report runtime failures.
- Initializing device contexts, resource allocation, and synchronization primitives.
- Supporting host-device code co-compilation when applicable.

This wrapping ensures robust kernel execution and debugging across diverse hardware targets.

See [Source Wrapper and Host Code Generation](#4.4) for detailed explanation of wrapper classes, error handling strategies, and device initialization.

Sources: [tilelang/jit/kernel.py:55-125](), [tilelang/jit/abi.py:24]()

## Dynamic Shapes and Runtime Validation

TileLang kernels support **dynamic symbolic shapes** represented in TVM TIR as `Var` nodes, allowing kernels to adapt to various input sizes at runtime. 

Key features:

- **Runtime Shape Resolution**: Upon kernel invocation, the JIT system queries input tensor dimensions, matches symbolic variables, and resolves concrete shape values.
- **Tensor Validation**: Host-side checks verify tensor device placement, data types, and shape compatibility before launching kernels.
- **Safe Execution**: Ensures kernels are launched only when all dynamic constraints are satisfied, reducing runtime errors.

The runtime validation integrates with host-side tensor checks implemented under `maint/host_checks/` and documented in `tensor_checks.md`.

For extensive details, see [Dynamic Shapes and Runtime Validation](#4.5).

Sources: [tilelang/jit/kernel.py:41-150]()

---

This concludes the top-level overview of TileLang's JIT Compilation System. Please consult the child pages linked above for each subsystem’s full implementation and usage details.

---

