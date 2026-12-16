<!-- source: DeepWiki mcp.deepwiki.com · repo tile-ai/tilelang · page 9 Performance Optimization and Analysis · fetched 2026-11-17 -->

# Performance Optimization and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [testing/python/profiler/test_tilelang_profiler_backends.py](testing/python/profiler/test_tilelang_profiler_backends.py)
- [testing/python/profiler/test_tilelang_profiler_event.py](testing/python/profiler/test_tilelang_profiler_event.py)
- [testing/python/profiler/test_tilelang_profiler_wall.py](testing/python/profiler/test_tilelang_profiler_wall.py)
- [testing/python/utils/test_device_utils.py](testing/python/utils/test_device_utils.py)
- [tilelang/profiler/__init__.py](tilelang/profiler/__init__.py)
- [tilelang/profiler/bench.py](tilelang/profiler/bench.py)
- [tilelang/profiler/torch_bench.py](tilelang/profiler/torch_bench.py)
- [tilelang/profiler/wall.py](tilelang/profiler/wall.py)
- [tilelang/utils/device.py](tilelang/utils/device.py)

</details>



This section covers the tools provided by TileLang for measuring kernel performance, validating correctness, and discovering optimal configurations through automated search. It spans the `tilelang.profiler`, `tilelang.autotuner`, and performance modeling tools.

For the JIT compilation system that produces the kernels being profiled, see [JIT Compilation System](#4). For the compilation passes that generate optimized code, see [Compilation Pipeline and IR Transformations](#5). For caching internals, see [Kernel Caching System](#4.2).

For details on specific topics, refer to the child pages:
- [Kernel Profiling and Benchmarking](#9.1) — Document `Profiler` class, `do_bench` utility, and various timing backends (CUDA events, CUPTI, graphs). Covers `benchmark/` directory scripts for `matmul`, `matmul_fp8`, `mamba2`, and `blocksparse_attention` benchmarks.
- [Correctness Validation](#9.2) — Explain `assert_allclose`, reference program comparison, and custom validation strategies. Covers `maint/host_checks/` scripts and `maint/precision/` numerical precision comparisons, plus performance regression harnesses.
- [Auto-tuning System](#9.3) — Document `@autotune` decorator, configuration search, BitBLAS/Carver roller integration, and result caching.
- [Developer Tools](#9.4) — Document the suite of developer tools for debugging, inspecting, and reducing TileLang programs: AutoDD, IKET, Performance Analyzer, Layout Visualization, IR Lower Trace, and Pass Diff. References `docs/tools/` and `tilelang/tools/`.

---

## 9.1. Kernel Profiling and Benchmarking

TileLang provides robust profiling primitives centered around the `Profiler` dataclass defined in `[tilelang/profiler/__init__.py:44-59]()` and the `do_bench` utility defined in `[tilelang/profiler/bench.py:31-76]()`. These tools handle accelerator device synchronization, L2 cache flushing, dynamic symbolic shape substitution, and multi-backend timing execution.

Timing backends include CUDA events (`[tilelang/profiler/torch_bench.py:63-97]()`), CUPTI tracing (`[tilelang/profiler/torch_bench.py:99-142]()`), CUDA graph replay (`[tilelang/profiler/torch_bench.py:144-192]()`), and host wall-clock measurements (`[tilelang/profiler/wall.py:11-50]()`).

For detailed documentation on benchmarking scripts, timing backends, and profiling workflows, see [Kernel Profiling and Benchmarking](#9.1).

Sources: `[tilelang/profiler/__init__.py:44-59]`, `[tilelang/profiler/bench.py:31-76]`, `[tilelang/profiler/torch_bench.py:63-192]`, `[tilelang/profiler/wall.py:11-50]`

---

## 9.2. Correctness Validation

Correctness validation ensures that compiled TileLang kernels match reference implementations (such as PyTorch reference programs) within acceptable numerical tolerances. The validation system supports absolute/relative tolerances, tolerance overrides for lower-precision formats like `float8`, and custom validation functions.

These validation strategies are backed by test utilities in `[tilelang/profiler/__init__.py:127-143]()`, host checking utilities in `maint/host_checks/`, and numerical precision comparisons in `maint/precision/`.

For complete details on validation helpers and regression harnesses, see [Correctness Validation](#9.2).

Sources: `[tilelang/profiler/__init__.py:127-143]`, `[tilelang/utils/tensor.py:12]`

---

## 9.3. Auto-tuning System

The auto-tuning system automates the search for optimal kernel configurations (such as tile sizes, thread allocations, and pipeline stages) using the `@autotune` decorator and `AutoTuner` class. It integrates with BitBLAS and Carver roller modules to supply architecture-aware configuration spaces.

Execution and tuning outcomes are managed via multi-level result caching (`[tilelang/jit/adapter/kernel_cache.py:6]()`) to eliminate redundant compilation overhead across runs.

For comprehensive details on configuration search spaces and roller integration, see [Auto-tuning System](#9.3).

Sources: `[tilelang/autotuner/tuner.py]`, `[tilelang/autotuner/__init__.py]`, `[tilelang/jit/adapter/kernel_cache.py:6]`

---

## 9.4. Developer Tools

TileLang provides a specialized suite of developer tools in `tilelang/tools/` and documented under `docs/tools/`. These include automated program reducers (`AutoDD`), interactive inspection utilities (`IKET`), performance analyzers, layout visualizers, IR lower trace collectors, and pass diff utilities.

These tools allow developers to debug compilation failures, inspect fragment layouts, analyze hardware roofline utilization, and trace IR modifications across compiler passes.

For usage guidelines and tool internals, see [Developer Tools](#9.4).

Sources: `[tilelang/tools/]`, `[docs/tools/]`

---

## Architecture and Mapping Diagrams

### Diagram: Natural Language Space to Code Entity Space (Profiling & Validation)

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Profiler Management"]
        B["Benchmark Execution"]
        C["Correctness Check"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["Profiler [tilelang/profiler/__init__.py:44]"]
        E["do_bench [tilelang/profiler/bench.py:31]"]
        F["assert_allclose [tilelang/profiler/__init__.py:127]"]
        G["bench_with_cuda_events [tilelang/profiler/torch_bench.py:63]"]
        H["bench_with_wall [tilelang/profiler/wall.py:11]"]
    end

    A --> D
    B --> E
    C --> F
    E --> G
    E --> H
```

Sources: `[tilelang/profiler/__init__.py:44-127]`, `[tilelang/profiler/bench.py:31]`, `[tilelang/profiler/torch_bench.py:63]`, `[tilelang/profiler/wall.py:11]`

### Diagram: Natural Language Space to Code Entity Space (Auto-Tuning & Tools)

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Auto-tuning"]
        B["Kernel Caching"]
        C["Developer Tools"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["AutoTuner [tilelang/autotuner/tuner.py]"]
        E["TVMFFIKernelCache [tilelang/jit/adapter/kernel_cache.py:6]"]
        F["AutoDD / IKET [tilelang/tools/]"]
    end

    A --> D
    B --> E
    C --> F
```

Sources: `[tilelang/autotuner/tuner.py]`, `[tilelang/jit/adapter/kernel_cache.py:6]`, `[tilelang/tools/]`

---

