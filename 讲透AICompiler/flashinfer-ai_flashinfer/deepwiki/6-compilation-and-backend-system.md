<!-- source: DeepWiki mcp.deepwiki.com · repo flashinfer-ai/flashinfer · page 6 Compilation and Backend System · fetched 2026-11-17 -->

# Compilation and Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_mm_bf16_fp8.py](benchmarks/bench_mm_bf16_fp8.py)
- [docs/api/gemm.rst](docs/api/gemm.rst)
- [flashinfer/__init__.py](flashinfer/__init__.py)
- [flashinfer/aot.py](flashinfer/aot.py)
- [flashinfer/comm/nvshmem.py](flashinfer/comm/nvshmem.py)
- [flashinfer/comm/nvshmem_allreduce.py](flashinfer/comm/nvshmem_allreduce.py)
- [flashinfer/gemm/__init__.py](flashinfer/gemm/__init__.py)
- [flashinfer/gemm/gemm_bf16_fp8.py](flashinfer/gemm/gemm_bf16_fp8.py)
- [flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm100.py](flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm100.py)
- [flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm100_utils.py](flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm100_utils.py)
- [flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm90.py](flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm90.py)
- [flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_splitk_reduce.py](flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_splitk_reduce.py)
- [flashinfer/gemm/w8a16_fp8_dispatch.py](flashinfer/gemm/w8a16_fp8_dispatch.py)
- [flashinfer/jit/__init__.py](flashinfer/jit/__init__.py)
- [flashinfer/jit/attention/__init__.py](flashinfer/jit/attention/__init__.py)
- [flashinfer/jit/core.py](flashinfer/jit/core.py)
- [flashinfer/jit/cpp_ext.py](flashinfer/jit/cpp_ext.py)
- [flashinfer/jit/env.py](flashinfer/jit/env.py)
- [flashinfer/jit/fused_moe.py](flashinfer/jit/fused_moe.py)
- [flashinfer/jit/gemm/__init__.py](flashinfer/jit/gemm/__init__.py)
- [flashinfer/jit/gemm/core.py](flashinfer/jit/gemm/core.py)
- [flashinfer/jit/moe_utils.py](flashinfer/jit/moe_utils.py)
- [flashinfer/trace/templates/gemm.py](flashinfer/trace/templates/gemm.py)
- [tests/trace/example.py](tests/trace/example.py)

</details>



## Purpose and Scope

This page describes FlashInfer's **dual JIT/AOT compilation strategy**, backend selection heuristics, and module loading infrastructure. This system delivers a flexible and extensible compilation environment while supporting efficient pre-compiled deployments.

- The **JIT path** enables runtime module compilation using dynamically generated build scripts (`gen_jit_spec()` → `JitSpec.build()` → Ninja → `.so` loading) [flashinfer/jit/core.py:1-54](), [flashinfer/jit/cpp_ext.py:207-345]().
- The **AOT path** provides pre-compiled modules packaged in `flashinfer-jit-cache` for fast loading without compilation [flashinfer/jit/env.py:138-192](), [flashinfer/aot.py:1-50]().
- **TensorRT-LLM kernels** and specialized backends leverage a separate cubin management system for artifact download, verification, and runtime loading [flashinfer/jit/env.py:42-136](), [flashinfer/jit/cubin_loader.py:48-243]().
- The **CAKE generated kernel system** (`cake-build/1`) provides manifest-driven architecture-specific hashed kernel and binding pairs [flashinfer/aot.py:51-118](), [flashinfer/__init__.py:55-70]().

Backend selection is governed by decorators such as `@backend_requirement()` and `@supported_compute_capability()`, with automatic backend choice based on heuristics.

For detailed mechanisms, see the child pages:
- [JIT Compilation Infrastructure](#6.1)
- [Backend Selection and Optimization](#6.2)
- [Artifact and Cubin Management](#6.3)
- [AOT Compilation and Packaging](#6.4)
- [CAKE Generated Kernel System](#6.5)

Sources: [flashinfer/jit/core.py:1-54](), [flashinfer/jit/cpp_ext.py:48-154](), [flashinfer/jit/env.py:42-136](), [flashinfer/aot.py:1-118](), [flashinfer/__init__.py:55-70]()

## System Architecture

The compilation and backend system in FlashInfer is modular and layered, integrating user API calls, JIT specification registry, Ninja compilation, cubin artifact loading, and CAKE generated kernel manifests.

```mermaid
graph TB
    subgraph "User_API_Layer"
        UserCall["User API Functions<br/>e.g., mm_bf16(), batch_prefill()"]
    end
    
    subgraph "Module_Generation_and_Caching"
        GenSpec["gen_jit_spec()<br/>flashinfer/jit/core.py<br/>Returns JitSpec"]
        JitSpec["JitSpec dataclass<br/>flashinfer/jit/core.py<br/>Compile & load info"]
        Cache["@functools.cache<br/>Kernel module caching"]
        Registry["jit_spec_registry<br/>JitSpecRegistry class<br/>flashinfer/jit/core.py"]
    end
    
    subgraph "Compilation_Decision"
        CheckAOT{"spec.is_aot && aot_path exists"}
        CheckJIT{"spec.is_compiled && jit_library_path exists"}
        GenNinja["spec.write_ninja()<br/>generate_ninja_build_for_op()"]
        RunNinja["run_ninja(workdir, ninja_path)"]
        LoadModule["spec.load(so_path)<br/>tvm_ffi.load_module()"]
    end
    
    subgraph "Cubin_Artifact_System"
        CubinReq["TensorRT-LLM / CAKE Kernels"]
        GetCubin["get_artifact(filename, sha256)<br/>flashinfer/jit/cubin_loader.py"]
        Download["download_file(source, destination)"]
        LoadCubin["load_cubin(path, sha256)"]
    end

    UserCall --> Cache
    Cache --> GenSpec
    GenSpec --> JitSpec
    GenSpec --> Registry
    JitSpec --> CheckAOT
    CheckAOT -->|true| LoadModule
    CheckAOT -->|false| CheckJIT
    CheckJIT -->|true| LoadModule
    CheckJIT -->|false| GenNinja
    GenNinja --> RunNinja
    RunNinja --> LoadModule
    CubinReq --> GetCubin
    GetCubin --> LoadCubin
    GetCubin -.->|cache miss| Download
```

Sources: [flashinfer/jit/core.py:1-54](), [flashinfer/jit/cpp_ext.py:48-154](), [flashinfer/jit/env.py:42-136](), [flashinfer/jit/cubin_loader.py:48-243]()

## Compilation Tiers

FlashInfer offers multiple complementary ways to build and load kernel code:

| Tier        | Description                             | Use Case                         | Key Components                          |
|-------------|-------------------------------------|---------------------------------|---------------------------------------|
| **JIT**     | Just-in-time compilation for flexible on-demand builds | Development, debugging, custom configurations | `gen_jit_spec()`, `JitSpec.build()`, Ninja build system [flashinfer/jit/core.py:1-54](), [flashinfer/jit/cpp_ext.py:94-154]() |
| **AOT**     | Ahead-of-time pre-compiled binaries for fast load and consistent performance | Production deployment, pre-built packages | `flashinfer-jit-cache` package, `flashinfer/aot.py` build scripts [flashinfer/aot.py:1-50](), [flashinfer/jit/env.py:138-192]() |
| **Cubin**   | Verified binary artifacts for specialized kernels | Specialized TRT-LLM backends, safe artifact distribution | `flashinfer-cubin` package, `cubin_loader` runtime [flashinfer/jit/env.py:42-136](), [flashinfer/jit/cubin_loader.py:48-243]() |
| **CAKE**    | Manifest-driven generated kernel architecture | Specialized high-performance operator variants | `build.json` manifests, `cake_jit.py` loaders, `arg_plan` [flashinfer/aot.py:51-118](), [flashinfer/__init__.py:55-70]() |

Sources: [flashinfer/aot.py:1-118](), [flashinfer/jit/core.py:1-54](), [flashinfer/jit/env.py:42-192](), [flashinfer/__init__.py:55-70]()

## Core Abstractions

The compilation system relies on core abstractions to track module specifications and compilation targets:

- **`JitSpec`**: Aggregates source files, compile flags, target identities, and build/load handlers [flashinfer/jit/core.py:1-54]().
- **`CompilationContext`**: Probes visible CUDA devices and maintains target architecture lists (`TARGET_CUDA_ARCHS`) [flashinfer/jit/core.py:141-176]().
- **`JitSpecRegistry`**: Central registry tracking active JIT specifications across modules [flashinfer/jit/__init__.py:60-70]().

For details, see [JIT Compilation Infrastructure](#6.1).

Sources: [flashinfer/jit/core.py:1-176](), [flashinfer/jit/__init__.py:60-70]()

## Ninja Build System

The JIT infrastructure delegates compilation to Ninja build files dynamically generated via `generate_ninja_build_for_op()` [flashinfer/jit/core.py:30-31](). It configures include paths for CUTLASS, CCCL, TVM FFI, and PyTorch, and applies architecture-specific `-gencode` flags [flashinfer/jit/cpp_ext.py:131-202]().

For details, see [JIT Compilation Infrastructure](#6.1).

Sources: [flashinfer/jit/core.py:25-35](), [flashinfer/jit/cpp_ext.py:131-202]()

## Backend Selection and Optimization

Backend selection heuristics match problem sizes, data types, and hardware architectures to the optimal implementation (e.g., FA2, FA3, cuDNN, CUTLASS, or CuTe DSL kernels). Decorators like `@backend_requirement` and `@supported_compute_capability` enforce constraints at dispatch time.

For details, see [Backend Selection and Optimization](#6.2).

Sources: [flashinfer/__init__.py:38-42]()

## Artifact and Cubin Management

Specialized pre-compiled binaries (such as TensorRT-LLM and certain CAKE kernels) are managed via `cubin_loader` and the `flashinfer-cubin` package [flashinfer/jit/env.py:42-136](). Artifacts undergo SHA256 checksum verification before runtime loading.

For details, see [Artifact and Cubin Management](#6.3).

Sources: [flashinfer/jit/env.py:42-136](), [flashinfer/jit/cubin_loader.py:48-243]()

## AOT Compilation and Packaging

Ahead-of-time compilation scripts (`flashinfer/aot.py`) compile predefined sets of kernel variants into distributable Python wheels (`flashinfer-jit-cache`), ensuring reproducible performance without runtime compilation overhead [flashinfer/aot.py:1-50](), [flashinfer/jit/env.py:138-192]().

For details, see [AOT Compilation and Packaging](#6.4).

Sources: [flashinfer/aot.py:1-50](), [flashinfer/jit/env.py:138-192]()

## CAKE Generated Kernel System

The `cake-build/1` architecture provides generated kernels and binding pairs driven by `build.json` manifests, structured argument plans (`arg_plan`), and dynamic loaders like `cake_jit.py` [flashinfer/aot.py:51-118](), [flashinfer/__init__.py:55-70]().

For details, see [CAKE Generated Kernel System](#6.5).

Sources: [flashinfer/aot.py:51-118](), [flashinfer/__init__.py:55-70]()

---

For implementation details and usage examples, please refer to the child pages:
- [JIT Compilation Infrastructure](#6.1)
- [Backend Selection and Optimization](#6.2)
- [Artifact and Cubin Management](#6.3)
- [AOT Compilation and Packaging](#6.4)
- [CAKE Generated Kernel System](#6.5)

Sources: [flashinfer/jit/core.py:1-54](), [flashinfer/jit/cpp_ext.py:48-154](), [flashinfer/jit/env.py:42-136](), [flashinfer/aot.py:1-118](), [flashinfer/__init__.py:55-70]()

---

