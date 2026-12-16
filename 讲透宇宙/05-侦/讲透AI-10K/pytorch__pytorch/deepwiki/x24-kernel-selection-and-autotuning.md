<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Kernel Selection and Autotuning · fetched 2026-11-19 -->

# Kernel Selection and Autotuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/inductor/test_autows_utils.py](test/inductor/test_autows_utils.py)
- [test/inductor/test_benchmarking.py](test/inductor/test_benchmarking.py)
- [test/inductor/test_codegen_heuristics_registry_lazy_imports.py](test/inductor/test_codegen_heuristics_registry_lazy_imports.py)
- [test/inductor/test_compile_worker.py](test/inductor/test_compile_worker.py)
- [test/inductor/test_flydsl_template.py](test/inductor/test_flydsl_template.py)
- [test/inductor/test_max_autotune.py](test/inductor/test_max_autotune.py)
- [test/inductor/test_max_autotune_blackwell.py](test/inductor/test_max_autotune_blackwell.py)
- [test/inductor/test_online_softmax.py](test/inductor/test_online_softmax.py)
- [test/inductor/test_select_algorithm.py](test/inductor/test_select_algorithm.py)
- [test/inductor/test_template_heuristics_registry.py](test/inductor/test_template_heuristics_registry.py)
- [test/inductor/test_thread_pool.py](test/inductor/test_thread_pool.py)
- [torch/_inductor/autotune_process.py](torch/_inductor/autotune_process.py)
- [torch/_inductor/autows_utils.py](torch/_inductor/autows_utils.py)
- [torch/_inductor/compile_fx_async.py](torch/_inductor/compile_fx_async.py)
- [torch/_inductor/compile_fx_ext.py](torch/_inductor/compile_fx_ext.py)
- [torch/_inductor/compile_fx_subproc.py](torch/_inductor/compile_fx_subproc.py)
- [torch/_inductor/compile_worker/subproc_pool.py](torch/_inductor/compile_worker/subproc_pool.py)
- [torch/_inductor/compile_worker/utils.py](torch/_inductor/compile_worker/utils.py)
- [torch/_inductor/compile_worker/watchdog.py](torch/_inductor/compile_worker/watchdog.py)
- [torch/_inductor/heuristics/registry.py](torch/_inductor/heuristics/registry.py)
- [torch/_inductor/heuristics/template/__init__.py](torch/_inductor/heuristics/template/__init__.py)
- [torch/_inductor/heuristics/template/aten.py](torch/_inductor/heuristics/template/aten.py)
- [torch/_inductor/heuristics/template/contiguous_mm.py](torch/_inductor/heuristics/template/contiguous_mm.py)
- [torch/_inductor/heuristics/template/decompose_k.py](torch/_inductor/heuristics/template/decompose_k.py)
- [torch/_inductor/heuristics/template/flydsl.py](torch/_inductor/heuristics/template/flydsl.py)
- [torch/_inductor/heuristics/template/registry.py](torch/_inductor/heuristics/template/registry.py)
- [torch/_inductor/heuristics/template/triton.py](torch/_inductor/heuristics/template/triton.py)
- [torch/_inductor/heuristics/triton_codegen/__init__.py](torch/_inductor/heuristics/triton_codegen/__init__.py)
- [torch/_inductor/heuristics/triton_codegen/pointwise.py](torch/_inductor/heuristics/triton_codegen/pointwise.py)
- [torch/_inductor/heuristics/triton_codegen/reduction.py](torch/_inductor/heuristics/triton_codegen/reduction.py)
- [torch/_inductor/kernel/bmm.py](torch/_inductor/kernel/bmm.py)
- [torch/_inductor/kernel/mm.py](torch/_inductor/kernel/mm.py)
- [torch/_inductor/kernel/mm_common.py](torch/_inductor/kernel/mm_common.py)
- [torch/_inductor/kernel/mm_plus_mm.py](torch/_inductor/kernel/mm_plus_mm.py)
- [torch/_inductor/kernel/templates/flydsl_grouped_mm.py.jinja](torch/_inductor/kernel/templates/flydsl_grouped_mm.py.jinja)
- [torch/_inductor/kernel/templates/flydsl_mm.py.jinja](torch/_inductor/kernel/templates/flydsl_mm.py.jinja)
- [torch/_inductor/kernel/templates/triton_blackwell_ws_persistent_tma_mm.py.jinja](torch/_inductor/kernel/templates/triton_blackwell_ws_persistent_tma_mm.py.jinja)
- [torch/_inductor/kernel/templates/triton_bmm.py.jinja](torch/_inductor/kernel/templates/triton_bmm.py.jinja)
- [torch/_inductor/kernel/templates/triton_bmm_shared_a.py.jinja](torch/_inductor/kernel/templates/triton_bmm_shared_a.py.jinja)
- [torch/_inductor/kernel/templates/triton_mm_plus_mm.py.jinja](torch/_inductor/kernel/templates/triton_mm_plus_mm.py.jinja)
- [torch/_inductor/kernel/vendored_templates/flydsl/kernels/__init__.py](torch/_inductor/kernel/vendored_templates/flydsl/kernels/__init__.py)
- [torch/_inductor/kernel/vendored_templates/flydsl/kernels/gemm_gfx950.py](torch/_inductor/kernel/vendored_templates/flydsl/kernels/gemm_gfx950.py)
- [torch/_inductor/kernel/vendored_templates/flydsl/kernels/grouped_gemm_gfx950.py](torch/_inductor/kernel/vendored_templates/flydsl/kernels/grouped_gemm_gfx950.py)
- [torch/_inductor/kernel/vendored_templates/flydsl/kernels/grouped_gemm_gfx950_config.py](torch/_inductor/kernel/vendored_templates/flydsl/kernels/grouped_gemm_gfx950_config.py)
- [torch/_inductor/runtime/benchmarking.py](torch/_inductor/runtime/benchmarking.py)
- [torch/_inductor/runtime/compile_tasks.py](torch/_inductor/runtime/compile_tasks.py)
- [torch/_inductor/runtime/flydsl_cache.py](torch/_inductor/runtime/flydsl_cache.py)
- [torch/_inductor/select_algorithm.py](torch/_inductor/select_algorithm.py)

</details>



## Purpose and Scope

This page documents the kernel selection and autotuning framework within PyTorch's TorchInductor backend. The process enables automatic selection and optimization of kernel implementations for fused operations during lowering and scheduling, choosing among various backends such as Triton, CUTLASS, ATen, and others.

Specifically, this page covers:

- The algorithm selection architecture based on `ChoiceCaller` abstractions [torch/_inductor/select_algorithm.py:84]().
- Configuration space generation and template heuristics guiding candidate selection [torch/_inductor/heuristics/template/triton.py:1-55]().
- The autotuning flow including benchmarking in isolated subprocesses [torch/_inductor/autotune_process.py:135-229]().
- Persistent caching of autotuning results to avoid repeated tuning [torch/_inductor/codecache.py:57-58]().
- Subgraph and custom operator autotuning [torch/_inductor/codegen/subgraph.py:67]().
- How backend selection among Triton, CUTLASS, ATen, and CPU templates is integrated [torch/_inductor/kernel/mm.py:25-67]().

Sources:  
[torch/_inductor/select_algorithm.py:84](), [torch/_inductor/heuristics/template/triton.py:1-55](), [torch/_inductor/autotune_process.py:135-229](), [torch/_inductor/codecache.py:57-58](), [torch/_inductor/codegen/subgraph.py:67](), [torch/_inductor/kernel/mm.py:25-67]()

---

## Overview: From Scheduled Nodes to Optimized Kernels

At a high level, the kernel selection and autotuning flow starts from scheduled nodes (produced by the scheduler), and picks the optimal kernel implementation. Multiple candidate kernel templates are generated and benchmarked to select the best-performing variant. This process is cached persistently for future reuse by shape.

The flow is:

```mermaid
graph TB
    ScheduledNode["ScheduledNode<br/>(from Scheduler)"]
    ChoiceSelection["autotune_select_algorithm<br/>torch/_inductor/select_algorithm.py"]
    TemplateGen["KernelTemplate<br/>ExternKernelChoice"]
    ConfigGen["BaseConfigHeuristic<br/>torch/_inductor/heuristics/template/triton.py"]
    CacheCheck["PersistentCache<br/>torch/_inductor/codecache.py"]
    CacheHit["Cached Best Config"]
    Autotuning["CachingAutotuner<br/>torch/_inductor/runtime/triton_heuristics.py"]
    Benchmark["AutotuneProcessPool & TuningProcess<br/>torch/_inductor/autotune_process.py"]
    BestConfig["Select Best Benchmark Result"]
    CodeGen["Code Generation and Launch"]

    ScheduledNode --> ChoiceSelection
    ChoiceSelection --> TemplateGen
    TemplateGen --> ConfigGen
    ConfigGen --> CacheCheck
    CacheCheck -->|Cache Hit| CacheHit
    CacheCheck -->|Cache Miss| Autotuning
    Autotuning --> Benchmark
    Benchmark --> BestConfig
    BestConfig --> CodeGen
```

This process optimizes kernel choices such as GEMM implementations, pointwise operators, and fused subgraphs.

Sources:  
[torch/_inductor/select_algorithm.py:48-70]()  
[torch/_inductor/autotune_process.py:31-180]()  
[torch/_inductor/heuristics/template/triton.py:141-197]()  
[torch/_inductor/runtime/triton_heuristics.py:63-65]()  
[torch/_inductor/codecache.py:57-58]()

---

## Template System and ChoiceCaller

### Template Types and Backends

Inductor manages multiple kernel template abstractions, each representing a backend or kernel generation strategy. The key types are:

| Template Type             | Description                                              | Primary Use                                   | Source & Lines          |
|---------------------------|----------------------------------------------------------|-----------------------------------------------|------------------------|
| `TritonTemplate`          | Jinja2 templates for Triton GPU kernels                   | GPU matrix multiplications, reductions        | [torch/_inductor/select_algorithm.py:75](), [torch/_inductor/kernel/mm.py:108-119]()    |
| `ExternKernelChoice`      | Wrappers for ATen/cuBLAS/cuDNN external kernels           | Stable fallback implementations                | [torch/_inductor/kernel/mm.py:170-198]()    |
| `CUTLASS2xGemmTemplate`  | CUTLASS 2.x library based GEMM templates for CUDA         | CUDA GEMM kernels                              | [torch/_inductor/kernel/mm.py:25]()                |
| `CKGemmTemplate`          | AMD Composable Kernel (CK) templates for ROCm             | ROCm GEMM kernels                              | [torch/_inductor/kernel/mm.py:28]()                |
| `CppGemmTemplate`         | C++ based gemm templates for CPU                           | CPU GEMM kernels                               | [torch/_inductor/kernel/mm.py:16]()                |
| `SubgraphTemplate`        | Autotuned arbitrary FX GraphModules                        | Complex fused subgraphs                         | [torch/_inductor/codegen/subgraph.py:29]()     |

These template classes provide a uniform interface for kernel rendering, launching, and benchmarking.

Sources:  
[torch/_inductor/select_algorithm.py:75](), [torch/_inductor/kernel/mm.py:16-198](), [torch/_inductor/codegen/subgraph.py:29]()

### ChoiceCaller Hierarchy

Kernel selection is built atop the abstract base class `ChoiceCaller` defined in the selection algorithm and IR systems [torch/_inductor/select_algorithm.py:84](). It defines the interface to:

- Benchmark candidate kernels.
- Obtain IR nodes to emit a kernel invocation.

Below is the `ChoiceCaller` subclass hierarchy used for various template types:

```mermaid
graph TB
    ChoiceCaller["ChoiceCaller<br/>torch/_inductor/select_algorithm.py"]
    TritonTemplateCaller["TritonTemplateCaller<br/>torch/_inductor/select_algorithm.py"]
    ExternKernelCaller["ExternKernelCaller<br/>torch/_inductor/select_algorithm.py"]
    SubgraphCaller["SubgraphChoiceCaller<br/>torch/_inductor/codegen/subgraph.py"]
    
    ChoiceCaller --> TritonTemplateCaller
    ChoiceCaller --> ExternKernelCaller
    ChoiceCaller --> SubgraphCaller
    
    TritonTemplateCaller --> |"benchmark()"|TritonBench["TritonBenchmarkRequest<br/>torch/_inductor/autotune_process.py"]
    ExternKernelCaller --> |"benchmark()"|ExternBench["ExternKernelBenchmarkRequest<br/>torch/_inductor/autotune_process.py"]
    SubgraphCaller --> |"benchmark()"|SubgraphBench["SubgraphGPUBenchmarkRequest<br/>torch/_inductor/autotune_process.py"]
```

- `TritonTemplateCaller` benchmarks Triton-generated kernels [torch/_inductor/select_algorithm.py:76-77]().
- `ExternKernelCaller` benchmarks ATen and other external kernels as a baseline [torch/_inductor/select_algorithm.py:72]().
- `SubgraphChoiceCaller` benchmarks arbitrary FX subgraphs compiled into modules [torch/_inductor/codegen/subgraph.py:67]().

Sources:  
[torch/_inductor/select_algorithm.py:72-84]()  
[torch/_inductor/codegen/subgraph.py:67-68]()

---

## Configuration Generation and Heuristics

### Configuration Spaces for Kernel Templates

Kernel templates are parameterized by configuration classes that specify properties such as block sizes, number of warps, and pipeline stages. These configurations define the search space for autotuning.

Typical config dataclasses include:

| Config Class             | Description                                               | Additional Fields                                    | Source & Lines             |
|-------------------------|-----------------------------------------------------------|-----------------------------------------------------|---------------------------|
| `BaseConfig` / `GemmConfig` | Base GEMM tiling and scheduling parameters                 | `block_m`, `block_n`, `block_k`, `num_stages`, `num_warps` | [torch/_inductor/heuristics/template/triton.py:54]()  |
| `BlackwellGPUGemmConfig` | NVIDIA Blackwell GPU GEMM with persistent TMA specifics   | `epilogue_subtile`, `warp_specialize`, `flatten`, and meta-WS knobs | [torch/_inductor/heuristics/template/triton.py:47-51]() |

These configs define optimization parameters that heuristics prune or prioritize.

Sources:  
[torch/_inductor/heuristics/template/triton.py:47-58]()

### Heuristic Classes

Heuristic classes generate candidate configurations for a given template, device type, and operator:

- CUDA: `CUDAConfigHeuristic` [torch/_inductor/heuristics/template/triton.py:49]()
- ROCm: `ROCmConfigHeuristic` [torch/_inductor/heuristics/template/triton.py:56]()
- XPU: `XPUConfigHeuristic` [torch/_inductor/heuristics/template/triton.py:57]()
- CPU: `CPUConfigHeuristic` [torch/_inductor/heuristics/template/triton.py:22]()

Heuristics encapsulate logic on allowed parameter combinations, device properties, and degraded fallback choices.

The registry system allows registering and retrieving heuristics via decorators like `register_template_heuristic` and `register_codegen_heuristic` [torch/_inductor/heuristics/registry.py:73-164]().

Sources:  
[torch/_inductor/heuristics/template/triton.py:21-58]()  
[torch/_inductor/heuristics/registry.py:73-164]()

---

## Autotuning Process

### CachingAutotuner and autotune_select_algorithm

The `CachingAutotuner` class manages autotuning lifecycle [torch/_inductor/runtime/triton_heuristics.py:63]():

- Checks `PersistentCache` for previously benchmarked best configs [torch/_inductor/select_algorithm.py:57]().
- If cache miss, launches precompilation and benchmarking of candidates.
- Selects the fastest choice and stores the result persistently.

The key entrypoint is `autotune_select_algorithm` [torch/_inductor/select_algorithm.py:69]():

1. Generates choice candidates from template heuristics.
2. Normalizes inputs for benchmarking via `AutotuneArgs` [torch/_inductor/select_algorithm.py:149-176]().
3. Checks persistent cache keyed by code hash and shapes.
4. If cached, returns best cached choice.
5. If not, asynchronously benchmarks candidates with `AutotuneProcessPool` [torch/_inductor/autotune_process.py:34]().
6. Returns the winning choice for codegen.

The autotuning is essential to achieve high performance by exploring diverse kernel configurations and backend implementations.

Sources:  
[torch/_inductor/select_algorithm.py:57-176]()  
[torch/_inductor/autotune_process.py:34]()  
[torch/_inductor/runtime/triton_heuristics.py:63]()

### Multi-Process Autotuning Infrastructure

To isolate benchmarking overhead and ensure stable measurements, tuning is performed in separate subprocesses managed by:

- `TuningProcess`: A single benchmark subprocess managing jobs via IPC pipes [torch/_inductor/autotune_process.py:135-182]().
- `AutotuneProcessPool`: A pool of `TuningProcess` instances distributing benchmarking requests asynchronously [torch/_inductor/autotune_process.py:34]().
- `TritonBenchmarkRequest` / `ExternKernelBenchmarkRequest`: Typed requests encapsulating kernel and input details to benchmark [torch/_inductor/autotune_process.py:35-38]().

The pool supports environment variable isolation (e.g., `CUDA_VISIBLE_DEVICES`) and cache synchronization [torch/_inductor/autotune_process.py:75-124]().

Sources:  
[torch/_inductor/autotune_process.py:34-226]()

---

## Matrix Multiplication (MM) Selection

Inductor's MM kernel selection covers different backends and heuristics. It attempts candidate kernels from:

- Triton templates [torch/_inductor/kernel/mm.py:108-166]()  
- External ATen/cuBLAS kernels [torch/_inductor/kernel/mm.py:175-200]()  
- CUTLASS templates (NVIDIA CUDA) [torch/_inductor/kernel/mm.py:25]()  
- CK templates (AMD ROCm) [torch/_inductor/kernel/mm.py:27-28]()  
- CPU-specific templates (e.g. C++ GEMM) [torch/_inductor/kernel/mm.py:16]()  

The main dispatching and autotune calls occur in `torch/_inductor/kernel/mm.py` with utilities like `autotune_select_algorithm` [torch/_inductor/kernel/mm.py:51-52]().

```mermaid
graph TB
    MMOp["aten.mm / aten.bmm Lowering"]
    
    subgraph Candidates["Candidate Kernel Choices"]
        ATen["aten_mm / aten_bmm<br/>(ExternKernelChoice)"]
        Triton["mm_template / bmm_template<br/>(TritonTemplate)"]
        CUTLASS["CUTLASS2xGemmTemplate<br/>cutlass gemm"]
        CK["CKGemmTemplate<br/>rocm/ck universal gemm"]
    end
    
    MMOp --> Candidates
    
    Candidates --> |"use_aten_gemm_kernels()"| AutoTune["autotune_select_algorithm<br/>(autotuning & selection)"]
    Candidates --> |"use_triton_template()"| AutoTune
    Candidates --> |"use_cutlass_template()"| AutoTune
    Candidates --> |"use_ck_gemm_template()"| AutoTune
    
    AutoTune --> BestChoice["Chosen Fastest Kernel for CodeGen"]
```

This allows leveraging hardware-specific backends with autotuning to fine-tune block sizes and launch parameters.

Sources:  
[torch/_inductor/kernel/mm.py:16-200]()  

---

## Subgraph and Custom Op Autotuning

Inductor supports autotuning for:

- **Arbitrary fused subgraphs:** Using `SubgraphChoiceCaller` which compiles FX GraphModules and compares runtime performance [torch/_inductor/codegen/subgraph.py:67]().
- **Custom operators:** Allowing Inductor to benchmark and select the best performing variant among multiple implementations [torch/_inductor/select_algorithm.py:68-77]().

This flexibility widens the autotuning capability beyond fixed kernels to arbitrary compositions and user-defined ops.

Sources:
[torch/_inductor/codegen/subgraph.py:67-68]()
[torch/_inductor/select_algorithm.py:68-77]()

---

## Key Classes and Functions Reference

| Symbol                      | Location                                   | Description                                         |
|-----------------------------|--------------------------------------------|-----------------------------------------------------|
| `autotune_select_algorithm` | [torch/_inductor/select_algorithm.py:69]() | Main kernel selection and autotuning routine       |
| `TritonTemplate`            | [torch/_inductor/select_algorithm.py:75]() | Triton kernel template wrapper                      |
| `ChoiceCaller`              | [torch/_inductor/select_algorithm.py:84]() | Abstract base class for kernel choice benchmarking  |
| `CachingAutotuner`          | [torch/_inductor/runtime/triton_heuristics.py:63]() | Caches best kernel configs, manages tuning        |
| `AutotuneProcessPool`       | [torch/_inductor/autotune_process.py:34]() | Manages parallel autotuning subprocesses           |
| `BenchmarkTensors`          | [torch/_inductor/select_algorithm.py:138]() | Holds input/output tensors used during benchmarking|
| `SubgraphChoiceCaller`      | [torch/_inductor/codegen/subgraph.py:67]() | Autotunes complex subgraph kernels                  |

Sources:  
[torch/_inductor/select_algorithm.py:69-138]()  
[torch/_inductor/autotune_process.py:34]()  
[torch/_inductor/runtime/triton_heuristics.py:63]()  
[torch/_inductor/codegen/subgraph.py:67]()

---

