<!-- source: DeepWiki mcp.deepwiki.com · repo google/ruy · page 10 Utilities & Support Libraries · fetched 2026-11-17 -->

# Utilities & Support Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/check_macros.h](ruy/check_macros.h)
- [ruy/opt_set.h](ruy/opt_set.h)

</details>



Ruy contains a variety of internal utility headers and support libraries that provide common functionality used across the front-end, middle-end, and back-end. These range from diagnostic macros and performance-related feature flags to specialized containers and hardware-specific helpers.

The utilities are designed to be lightweight and often self-contained to minimize dependencies within the library. They handle critical tasks such as assertion checking, power-of-two arithmetic, CPU cache modeling, and floating-point denormal management.

### System Architecture Overview

The following diagram illustrates how these utility components support the primary execution flow of ruy.

**Utility Integration Map**
```mermaid
graph TD
    subgraph "Execution Control"
        [RUY_CHECK/DCHECK] -- "Validates" --> [MulFrontEnd]
        [RUY_OPT] -- "Configures" --> [KernelSelection]
        [Trace] -- "Instruments" --> [TrMul]
    end

    subgraph "Hardware Support"
        [CpuCacheParams] -- "Informs" --> [BlockMap]
        [Denormal] -- "Manages" --> [KernelExecution]
        [AsmHelpers] -- "Assists" --> [AssemblyKernels]
    end

    subgraph "Data Structures"
        [SidePair] -- "Used by" --> [TrMulParams]
        [SizeUtil] -- "Used by" --> [Packing/Tiling]
    end

    [check_macros.h] --> [RUY_CHECK/DCHECK]
    [opt_set.h] --> [RUY_OPT]
    [trace.h] --> [Trace]
    [cpu_cache_params.h] --> [CpuCacheParams]
    [denormal.h] --> [Denormal]
    [asm_helpers.h] --> [AsmHelpers]
    [side_pair.h] --> [SidePair]
    [size_util.h] --> [SizeUtil]
```
Sources: [ruy/check_macros.h:16-19](), [ruy/opt_set.h:19-23](), [ruy/cpu_cache_params.h:1-20](), [ruy/denormal.h:1-20]()

---

## Utility Headers: Macros, Size Utilities & Opt Set {#10.1}

This section covers the foundational macros and small utility classes used for library-wide configuration and correctness.

*   **Assertion Macros**: ruy implements its own lightweight version of `CHECK` and `DCHECK` macros in `check_macros.h`. These are used to validate invariants without depending on heavy external logging libraries like `glog`. They include specialized operators like `RUY_CHECK_EQ`, `RUY_CHECK_NE`, and `RUY_CHECK_LT` which provide formatted error messages including the actual values that caused the failure [ruy/check_macros.h:102-121]().
*   **Optimization Feature Flags**: The `RUY_OPT` macro system in `opt_set.h` allows for fine-grained, compile-time control over specific optimizations. This includes toggling assembly kernels, tuning parameters, fractal tiling paths (Z, U, or Hilbert), and prefetching behaviors [ruy/opt_set.h:24-37]().
*   **Data Containers**: `SidePair<T>` is a simple container used to hold a pair of values, typically representing parameters for the LHS (Left-Hand Side) and RHS (Right-Hand Side) matrices [ruy/side_pair.h:1-30]().
*   **Tracing**: A lightweight tracing system (`trace.h`) allows for recording the execution flow and timing of matrix multiplications for performance analysis.

For details, see [Utility Headers: Macros, Size Utilities & Opt Set](#10.1).

**Code Entity Mapping: Diagnostics & Config**
```mermaid
graph LR
    subgraph "check_macros.h"
        direction TB
        A["RUY_CHECK(cond)"]
        B["RUY_DCHECK(cond)"]
        C["ToString&lt;T&gt;::Run"]
    end

    subgraph "opt_set.h"
        direction TB
        D["RUY_OPT_BIT_ASM"]
        E["RUY_OPT_BIT_FRACTAL_Z"]
        F["RUY_OPT(X)"]
    end

    A --> C
    B --> A
    F -- "Checks bit" --> D
    F -- "Checks bit" --> E
```
Sources: [ruy/check_macros.h:31-70](), [ruy/check_macros.h:129-130](), [ruy/opt_set.h:49-49]()

---

## CPU Cache Parameters & Denormal Handling {#10.2}

Performance in ruy is heavily dependent on making cache-aware decisions and ensuring consistent floating-point behavior across different hardware.

*   **Cache Modeling**: ruy uses structures defined in `cpu_cache_params.h` and `cpu_cache_size.h` to store information about L1, L2, and L3 cache sizes. This data is consumed by the `BlockMap` to determine the optimal tiling strategy for a given matrix size, ensuring that the working sets for packing and kernel execution fit within the targeted cache levels.
*   **Denormal Management**: Floating-point performance can degrade significantly when encountering denormal numbers (subnormals). The `denormal.h` utility provides a scoped mechanism to enable "Flush-to-Zero" (FTZ) and "Denormals-Are-Zero" (DAZ) modes during the execution of ruy kernels, ensuring predictable performance [ruy/denormal.h:1-30]().

For details, see [CPU Cache Parameters & Denormal Handling](#10.2).

### Summary of Key Utility Files

| File | Purpose | Key Entities |
| :--- | :--- | :--- |
| `check_macros.h` | Assertion and logging macros | `RUY_CHECK`, `RUY_DCHECK` |
| `opt_set.h` | Compile-time optimization flags | `RUY_OPT`, `RUY_OPT_BIT_FAT_KERNEL` |
| `size_util.h` | Power-of-two and alignment helpers | `IsP2`, `RoundUpToPowerOfTwo` |
| `side_pair.h` | Two-element container for LHS/RHS | `SidePair<T>` |
| `denormal.h` | Floating-point environment control | `ScopedFlushDenormals` |
| `cpu_cache_params.h` | Cache architecture descriptions | `CpuCacheParams` |

Sources: [ruy/check_macros.h:16-19](), [ruy/opt_set.h:19-23](), [ruy/side_pair.h:1-25](), [ruy/denormal.h:1-25]()

---

