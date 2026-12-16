<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 11 Debugging and Diagnostics · fetched 2026-11-19 -->

# Debugging and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/check_cpu.c](llamafile/check_cpu.c)
- [llamafile/fa_helpers_amd_avx512f.cpp](llamafile/fa_helpers_amd_avx512f.cpp)
- [llamafile/fa_helpers_unsupported.cpp](llamafile/fa_helpers_unsupported.cpp)
- [llamafile/fa_simd_gemm_amd_avx512f.cpp](llamafile/fa_simd_gemm_amd_avx512f.cpp)
- [tests/fa_helpers_test.cpp](tests/fa_helpers_test.cpp)

</details>



## Purpose and Scope

This document describes llamafile's debugging and diagnostic infrastructure for detecting, diagnosing, and recovering from runtime errors during model inference. The system provides floating-point exception trapping, computation graph dumping, backtrace generation, and thermal throttling prevention for benchmarking workloads. It also includes early-stage CPU feature verification to prevent illegal instruction crashes and a runtime dispatcher for optimized kernels, including specialized AVX-512F helpers for Flash-Attention.

For details on specific subsystems, see:
- [Floating-Point Exception Debugging](#11.1) — FPE trap handling, SIGFPE recovery, and graph dumping.
- [Performance Monitoring](#11.2) — CPU temperature monitoring and core management.

---

## Overview

Llamafile implements a comprehensive debugging infrastructure focused on three primary concerns:

1.  **Numerical Stability**: Detecting and recovering from floating-point exceptions (overflow, underflow, divide-by-zero, invalid operations) during matrix operations.
2.  **System Performance**: Monitoring CPU temperature and managing core allocation to prevent thermal throttling during benchmarks.
3.  **Hardware Compatibility**: Ensuring the host CPU supports the microarchitecture features (AVX, FMA, etc.) required by the binary at load time, and selecting the most efficient math kernels.

**Key Components:**

| Component | File | Purpose |
| :--- | :--- | :--- |
| `llamafile_actually_check_cpu()` | [llamafile/check_cpu.c:50-78]() | Early CPU feature verification |
| `GemmFuncs` | [llamafile/sgemm.cpp:47-139]() | Runtime dispatcher for optimized CPU kernels |
| `llamafile_fa_simd_gemm_amd_avx512f` | [llamafile/fa_simd_gemm_amd_avx512f.cpp:24-33]() | AVX-512F Flash-Attention GEMM helper |
| `on_sigfpe()` | [llamafile/debug.cpp:124-194]() | SIGFPE signal handler with graph dumping |
| `llamafile_trapping_enabled()` | [llamafile/debug.cpp:207-220]() | Enable/disable FP exception trapping |
| `CoreManager` | [llamafile/core_manager.cpp]() | CPU core acquisition and release |
| `llamafile_govern()` | [llamafile/govern.cpp:71-85]() | Temperature-based throttling |

---

## Early Hardware Diagnostics

Before inference begins, llamafile performs a mandatory check of CPU capabilities. This is implemented as a high-priority constructor `llamafile_actually_check_cpu` with priority 101 [llamafile/check_cpu.c:50]().

### CPU Feature Verification

The system checks for features required at build time (e.g., `__AVX2__`) and compares them against runtime detection macros like `X86_CHECK(AVX2)` [llamafile/check_cpu.c:60-62](). If a required feature is missing, the process prints a fatal error and exits immediately [llamafile/check_cpu.c:34-45](). It specifically checks for modern extensions like `AVX512F`, `AVX512VBMI`, and `AVX512_VNNI` if the binary was compiled to require them [llamafile/check_cpu.c:69-77]().

```mermaid
graph TD
    START["Process Startup"] --> CONSTR["__constructor__(101)<br/>llamafile_actually_check_cpu"]
    CONSTR --> CHECK{"X86_NEED(feat) &&<br/>!X86_CHECK(feat)?"}
    CHECK -->|"Feature Missing"| ERR["on_missing_feature()"]
    CHECK -->|"All OK"| RUN["Continue to main()"]
    ERR --> PRINT["tinyprint(stderr, error)"]
    PRINT --> EXIT["_Exit(1)"]
```
**CPU Feature Verification Flow**

Sources: [llamafile/check_cpu.c:30-78]()

### Runtime Kernel Selection and Optimization

Llamafile uses a dispatcher mechanism in `sgemm.cpp` to select the most efficient math kernels based on detected CPU features [llamafile/sgemm.cpp:54-139](). This includes selecting optimized implementations for `sgemm`, `mixmul`, and Flash-Attention (FA) helpers [llamafile/sgemm.h:89-98](). 

For x86_64 systems with AVX-512F, llamafile provides specialized helpers such as `llamafile_fa_simd_gemm_amd_avx512f` which uses 16-lane ZMM registers to achieve roughly 2.7x peak FMA throughput compared to AVX2 [llamafile/fa_simd_gemm_amd_avx512f.cpp:4-17](). If the CPU lacks these features, the system falls back to `llamafile_fa_simd_gemm_unsupported` which returns `false`, directing the engine to use upstream reference implementations [llamafile/fa_helpers_unsupported.cpp:26-29]().

```mermaid
graph TD
    subgraph "Kernel Dispatcher"
        D["GemmFuncs struct"]
        S["sgemm_func_t"]
        M["llamafile_mixmul"]
        F["fa_simd_gemm_func_t"]
    end

    subgraph "Optimized Implementations"
        AVX512["llamafile_fa_simd_gemm_amd_avx512f"]
        STUB["llamafile_fa_simd_gemm_unsupported"]
    end

    D -->|detects| X86["x86_64 (AVX512F)"]
    X86 -->|assigns| AVX512
    D -->|fallback| STUB
    AVX512 -->|uses| SIMD["simd_gemm template"]
```
**Mapping Kernel Dispatcher to Architecture Detection**

Sources: [llamafile/sgemm.cpp:47-139](), [llamafile/fa_simd_gemm_amd_avx512f.cpp:24-33](), [llamafile/fa_helpers_unsupported.cpp:4-29]()

---

## Floating-Point Exception Handling

The debugging system traps critical floating-point exceptions: `FE_INVALID`, `FE_DIVBYZERO`, and `FE_OVERFLOW` [llamafile/debug.cpp:34](). When an exception occurs, the `on_sigfpe()` handler captures the state and, if a `ggml_cgraph` is active, dumps the failing operation to `/tmp/cgraph.txt` [llamafile/debug.cpp:168-188]().

To ensure these optimized kernels are numerically sound, llamafile includes a test suite `tests/fa_helpers_test.cpp` that compares the AVX-512-optimized helpers against reference `ggml-cpu` implementations, validating they are within ULP (Unit in the Last Place) tolerance [tests/fa_helpers_test.cpp:18-26]().

```mermaid
flowchart LR
    subgraph "Code Entities"
        F_TRAP["llamafile_trapping_enabled()"]
        F_TEST["tests/fa_helpers_test.cpp"]
        H_SIGFPE["on_sigfpe()"]
        V_GRAPH["llamafile_debug_graph"]
    end

    subgraph "Natural Language Concepts"
        TRAPPING["Exception Trapping"]
        VALIDATION["Numerical Validation"]
        DIAG["Graph Diagnostics"]
    end

    TRAPPING --- F_TRAP
    VALIDATION --- F_TEST
    DIAG --- V_GRAPH
    DIAG --- H_SIGFPE
```
**Mapping Debugging Concepts to Code Entities**

Sources: [llamafile/debug.cpp:34-43](), [tests/fa_helpers_test.cpp:18-31]()

---

## Performance Monitoring and Governance

Llamafile includes tools to maintain deterministic performance, particularly during benchmarks.

### Core Management
The `CoreManager` class [llamafile/core_manager.cpp]() provides thread-safe CPU core allocation. It uses a two-phase acquisition strategy: blocking until a minimum number of cores are available (`need`), then optionally taking more if idle (`greed`) [llamafile/core_manager.cpp:38-70]().

### Thermal Governance
The `llamafile_govern()` function [llamafile/govern.cpp:71-85]() implements a temperature-based pause loop. It reads from a system thermal file (e.g., `/sys/class/hwmon/...`) and pauses execution with exponential backoff if the temperature exceeds `LLAMAFILE_TEMPERATURE_MAX` [llamafile/govern.cpp:42-69]().

For details on core allocation logic and thermal monitoring setup, see [Performance Monitoring](#11.2).

Sources: [llamafile/core_manager.cpp:38-84](), [llamafile/govern.cpp:71-85]()

---

## Underflow Visual Warnings

Underflow exceptions (`FE_UNDERFLOW`) are treated as non-fatal but noteworthy. If the process is running in a terminal, llamafile displays a transient "UNDERFLOW" warning in the top-left corner using ANSI escape sequences [llamafile/debug.cpp:35-37](). This warning is automatically cleared by `llamafile_trapping_restore()` after a 2-second delay [llamafile/debug.cpp:222-236]().

Sources: [llamafile/debug.cpp:35-37](), [llamafile/debug.cpp:131-140](), [llamafile/debug.cpp:222-236]()

---

