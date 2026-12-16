<!-- source: DeepWiki mcp.deepwiki.com · repo tile-ai/tilelang · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmake/load_tvm.cmake](cmake/load_tvm.cmake)
- [docs/.gitignore](docs/.gitignore)
- [docs/Makefile](docs/Makefile)
- [docs/README.md](docs/README.md)
- [docs/_static/img/logo-row.svg](docs/_static/img/logo-row.svg)
- [docs/conf.py](docs/conf.py)
- [docs/get_started/Installation.md](docs/get_started/Installation.md)
- [docs/index.md](docs/index.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/tutorials/logging.md](docs/tutorials/logging.md)
- [examples/quickstart.py](examples/quickstart.py)
- [images/mha_performance_h100.png](images/mha_performance_h100.png)
- [images/op_benchmark_consistent_gemm_fp16.png](images/op_benchmark_consistent_gemm_fp16.png)
- [maint/scripts/build_docs.sh](maint/scripts/build_docs.sh)

</details>



Tile Language (**tilelang**) is a concise domain-specific language (DSL) designed to streamline the development of high-performance GPU, CPU, and NPU kernels, including operations such as GEMM, Dequant GEMM, FlashAttention, and LinearAttention [README.md:5-20](). TileLang is embedded in Python and built atop the Apache TVM compiler infrastructure, enabling developers to write kernels in a high-level, Pythonic DSL while achieving state-of-the-art performance through advanced compiler optimizations and multi-backend support [README.md:20]().

Sources: [README.md:5-20]()

## Purpose and Scope

TileLang is designed to provide a unified and expressive DSL for kernel development targeting heterogeneous hardware platforms, including NVIDIA CUDA, AMD ROCm/HIP, Apple Metal, Huawei Ascend NPUs, and CPU via LLVM [README.md:20-28, 50](). Its core objectives include:

- **Expressiveness**: Allow concise, Pythonic kernel descriptions using constructs like `T.Kernel`, `T.prim_func`, and tensor declarations [examples/quickstart.py:8-18]().
- **Performance**: Leverage hardware-specific optimizations such as Warp Specialization, Tensor Memory Accelerator (TMA), software pipelining, and specialized tensor core instructions to produce kernels competitive with hand-tuned implementations [README.md:20]().
- **Portability**: Abstract hardware targets through pluggable backends that include NVIDIA CUDA, AMD ROCm/HIP, Apple Metal, CPU via LLVM, and Huawei Ascend NPU [README.md:26-30]().
- **Productivity**: Support rapid iteration via just-in-time (JIT) compilation, multi-level kernel caching, autotuning, and developer tooling [examples/quickstart.py:8-59]().

Sources: [README.md:20-50](), [examples/quickstart.py:8-18]()

## High-Level System Architecture

TileLang transforms high-level DSL code into target-specific executable kernels through a layered compiler and runtime stack:

1. **User Layer**  
   - Python scripts defining kernels using the TileLang DSL and the `@tilelang.jit` decorator [examples/quickstart.py:8-18]().

2. **Frontend Layer**  
   - Implements DSL grid and kernel abstractions (`tilelang.language.T`), wrapping user functions into `JITKernel` objects that manage compilation and execution [README.md:20]().

3. **Compiler Layer**  
   - Orchestrates multi-stage IR transformations via `PassContext` and `PassConfigKey`, lowering high-level IR to TVM TIRX, layout inference, warp specialization, and software pipelining [README.md:20, 43-46]().

4. **Backend Layer**  
   - Target-specific backends (`tilelang.backend.module`) generate device code (CUDA, HIP, Metal, LLVM, Ascend) and coordinate native toolchains (NVCC, hipcc, etc.) [README.md:26-50]().

5. **Execution Layer**  
   - Kernel artifact caching (`tilelang.cache.kernel_cache`), autotuning (`tilelang.autotuner`), and runtime invocation/profiling [examples/quickstart.py:83-86]().

### Architecture Diagram (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "User_Layer"
        UserCode["PythonUserCode<br/>@tilelang.jit<br/>matmul()"]
    end
    
    subgraph "Frontend_Layer"
        JITKernel["JITKernel<br/>tilelang.jit.kernel"]
        DSL["TileLangDSL<br/>tilelang.language.T"]
    end
    
    subgraph "Compiler_Layer"
        PassContext["PassContext<br/>tilelang.transform.pass_config"]
        Lowering["LowerToHostDeviceIR<br/>tilelang.engine.lower"]
    end
    
    subgraph "Backend_Layer"
        BackendCtx["BackendContext<br/>tilelang.backend.module"]
        LibGen["LibraryGenerator<br/>tilelang.jit.adapter.libgen"]
    end
    
    subgraph "Execution_Layer"
        Cache["KernelCache<br/>tilelang.cache.kernel_cache"]
        Autotuner["AutoTuner<br/>tilelang.autotuner"]
    end
    
    UserCode --> JITKernel
    UserCode --> DSL
    JITKernel --> PassContext
    PassContext --> Lowering
    Lowering --> BackendCtx
    BackendCtx --> LibGen
    LibGen --> Cache
    Autotuner --> JITKernel
```

Sources: [README.md:20-50](), [examples/quickstart.py:8-18]()

## Compilation Flow

Compilation in TileLang follows a structured pipeline controlled by compiler passes, pass configurations, and target-specific lowering stages:

- **Kernel Definition:** Developer writes a TileLang kernel specifying tensor types, thread bindings, and shared memory structures [examples/quickstart.py:8-30]().
- **JIT Compilation:** `JITKernel.compile()` invokes the compilation pipeline, translating DSL code into executable artifacts [examples/quickstart.py:58-59]().
- **Pass Configuration:** Controls optimization levels, line directives, and target flags via `PassConfigKey` and `PassContext`.
- **IR Lowering:** High-level IR is lowered to TIRX with layout inference, warp specialization, and asynchronous copy handling [README.md:43-46]().
- **Backend Codegen:** Generates target-specific device source code or binaries alongside host wrapper code [README.md:49]().
- **Kernel Caching:** Compiled artifacts are cached on disk and memory across sessions [README.md:45]().
- **Execution:** Runtime dispatch handles tensor data movement and benchmarking [examples/quickstart.py:83-86]().

### Compilation Sequence Diagram (Natural Language to Code Entity Space)

```mermaid
graph TD
    UserDef["UserKernelDefinition<br/>Python @tilelang.jit"]
    
    JITCompile["JITCompile<br/>JITKernel.compile()"]
    
    PassConfig["PassConfig<br/>tilelang.transform.pass_config"]
    
    LowerIR["LowerIR<br/>tilelang.engine.lower"]
    
    BackendGen["BackendCodegen<br/>tilelang.backend.module"]
    
    Cache["KernelCacheStore<br/>tilelang.cache.kernel_cache"]
    
    Execute["KernelInvocation<br/>JITKernel.__call__"]
    
    UserDef --> JITCompile
    JITCompile --> PassConfig
    PassConfig --> LowerIR
    LowerIR --> BackendGen
    BackendGen --> Cache
    Cache --> Execute
```

Sources: [examples/quickstart.py:58-86](), [README.md:43-49]()

## Core Components and Code Mapping

### Language Frontend and DSL

| Component                  | Code Entity                                     | Description                                                                                      |
|----------------------------|------------------------------------------------|--------------------------------------------------------------------------------------------------|
| Kernel decorator           | `@tilelang.jit`                                | Python decorator initiating JIT compilation for TileLang kernels [examples/quickstart.py:8-9]() |
| TileLang DSL namespace     | `tilelang.language.T`                          | DSL primitives for tensor declaration, kernel definition, loops, and math ops [examples/quickstart.py:10-45]() |
| Kernel context             | `T.Kernel`                                     | Defines thread/block launch configurations and bindings [examples/quickstart.py:18]() |
| Memory allocation          | `T.alloc_shared`, `T.alloc_fragment`           | Allocates shared memory and register fragments [examples/quickstart.py:19-21]() |
| Built-in operations        | `T.copy`, `T.gemm`, `T.Parallel`, `T.Pipelined`| High-level operations for data movement, GEMM, loops, and pipelining [examples/quickstart.py:29-43]() |

Sources: [examples/quickstart.py:8-48]()

### Compilation and Runtime Infrastructure

- **JITKernel**: Manages compilation and runtime execution [examples/quickstart.py:58-59]().
- **PassConfigKey / PassContext**: Governs compiler passes and configuration settings.
- **Lowering Engine**: Translates TileLang IR to target device/host code.
- **BackendContext**: Encapsulates backend-specific codegen and runtime entrypoints [README.md:49]().
- **Kernel Cache**: Caches intermediate and compiled libraries [README.md:45]().

Sources: [README.md:45-49](), [examples/quickstart.py:58-59]()

### Performance and Debugging Tools

- **Profiler**: Measures kernel latency and benchmarks execution [examples/quickstart.py:83-86]().
- **AutoTuner**: Automates optimization via configuration search [README.md:60]().

Sources: [README.md:60](), [examples/quickstart.py:83-86]()

---

This overview serves as an entry point into TileLang's documentation. Users can explore subsequent sections for installation, language reference, JIT internals, and performance tuning.

Sources: [README.md:5-62]()

---

