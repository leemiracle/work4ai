<!-- source: DeepWiki mcp.deepwiki.com · repo google/highway · page 6 Utility Libraries · fetched 2026-11-17 -->

# Utility Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [CMakeLists.txt](CMakeLists.txt)
- [hwy/contrib/math/fast_math-inl.h](hwy/contrib/math/fast_math-inl.h)
- [hwy/contrib/math/math-inl.h](hwy/contrib/math/math-inl.h)
- [hwy/contrib/math/math_hyper_test.cc](hwy/contrib/math/math_hyper_test.cc)
- [hwy/contrib/math/math_test.cc](hwy/contrib/math/math_test.cc)
- [hwy/contrib/math/math_trig_test.cc](hwy/contrib/math/math_trig_test.cc)
- [hwy/contrib/sort/BUILD](hwy/contrib/sort/BUILD)
- [hwy/contrib/sort/sort_test.cc](hwy/contrib/sort/sort_test.cc)
- [hwy/contrib/sort/vqsort-inl.h](hwy/contrib/sort/vqsort-inl.h)

</details>



Highway provides a set of high-performance libraries and contrib modules built on top of its core SIMD abstraction. These utilities enable developers to leverage SIMD acceleration for complex algorithms—such as sorting, transcendental math, and parallel task distribution—without implementing architecture-specific logic from scratch.

## Relationship to Core Highway

Highway's utility libraries sit above the core SIMD layer. While the core focuses on providing a unified API for vector operations (e.g., `Add`, `Mul`, `TableLookup`), the utility libraries apply these operations to solve higher-level computational problems. Many of these utilities are located in the `hwy/contrib/` directory and are conditionally included based on build configuration.

Sources: [CMakeLists.txt:215-224](), [BUILD:140-198]()

## Highway Utility Library Architecture

The following diagram illustrates how the utility libraries bridge the gap between low-level SIMD intrinsics and high-level application logic.

**Utility Library Component Hierarchy**
```mermaid
flowchart TB
    subgraph "Application Layer"
        APP["User Application"]
    end

    subgraph "Utility & Contrib Layer"
        VQSORT["VQSort Library<br/>(hwy/contrib/sort)"]
        MATH["SIMD Math<br/>(hwy/contrib/math)"]
        TPOOL["ThreadPool<br/>(hwy/contrib/thread_pool)"]
        ALGO["Contrib Algorithms<br/>(hwy/contrib/algo)"]
    end

    subgraph "Highway Core SIMD Layer"
        HWY_OPS["Vector Operations API<br/>(hwy/ops/*)"]
        HWY_DISPATCH["Dispatch Mechanism<br/>(HWY_DYNAMIC_DISPATCH)"]
        HWY_MEM["Memory Management<br/>(AlignedAllocator)"]
    end

    APP --> VQSORT & MATH & TPOOL & ALGO
    VQSORT --> HWY_OPS & HWY_DISPATCH
    MATH --> HWY_OPS
    TPOOL --> HWY_MEM
    ALGO --> HWY_OPS
```
Sources: [hwy/contrib/sort/vqsort-inl.h:100-106](), [hwy/contrib/math/math-inl.h:28-32](), [hwy/contrib/sort/sort_test.cc:27-43]()

## Core Utility Libraries

### [Vectorized QuickSort (VQSort)](#6.1)
VQSort is a high-performance sorting library that uses SIMD partitioning and sorting networks. It supports various data types including 16-bit to 128-bit integers and floats, as well as Key-Value pairs. It combines a vectorized quicksort with a heap-sort fallback for worst-case O(n log n) performance.

**Key Code Entities:**
- `hwy::VQSort`: Main entry point for sorting.
- `hwy::detail::BaseCase`: Uses sorting networks for small sub-arrays [hwy/contrib/sort/vqsort-inl.h:102-105]().
- `hwy::detail::HeapSort`: Fallback algorithm for guaranteed complexity [hwy/contrib/sort/vqsort-inl.h:161-189]().

For details, see [Vectorized QuickSort (VQSort)](#6.1).

### [SIMD Math Functions](#6.2)
This library provides vectorized versions of standard transcendental functions. It includes both high-accuracy implementations (typically < 2-4 ULP) and fast approximations.

**Key Code Entities:**
- `hwy::HWY_NAMESPACE::Exp`, `Log`, `Sin`, `Cos`: Vectorized math operations [hwy/contrib/math/math-inl.h:160-232]().
- `hwy::HWY_NAMESPACE::FastLogRangeReduction`: Internal helper for fast approximations [hwy/contrib/math/fast_math-inl.h:64-109]().

For details, see [SIMD Math Functions](#6.2).

### [Thread Pool](#6.3)
The `ThreadPool` utility provides a work-stealing parallel execution framework. It is designed to minimize synchronization overhead when distributing SIMD workloads across multiple CPU cores.

**Key Code Entities:**
- `hwy::ThreadPool`: Manages worker threads and task distribution.
- `hwy::ThreadPool::Run`: Parallel-for equivalent that executes closures across the pool.

For details, see [Thread Pool](#6.3).

### [Memory Management](#6.4)
Highway provides utilities for managing SIMD-aligned memory, which is critical for performance on many architectures.

**Key Code Entities:**
- `hwy::AlignedAllocator`: STL-compatible allocator that ensures `HWY_ALIGNMENT` [hwy/aligned_allocator.h:27-40]().
- `hwy::AllocateAligned`: Function for manual aligned allocations.

For details, see [Memory Management](#6.4).

### [Loop Unrolling Framework](#6.5)
The `Unroller` system provides a structured way to write vectorized loops that handle tail processing and masking automatically, reducing boilerplate in performance-critical code.

For details, see [Loop Unrolling Framework](#6.5).

### [Environment Detection](#6.6)
Utilities for detecting the compiler, OS, and hardware features (like CPUID on x86) to enable target-specific optimizations.

**Key Code Entities:**
- `hwy::SupportedTargets`: Returns the bitmask of targets supported by the current CPU.
- `hwy::x86_cpuid.h`: Low-level x86 feature detection [hwy/x86_cpuid.h:1-20]().

For details, see [Environment Detection](#6.6).

### [Additional Contrib Algorithms](#6.7)
A collection of miscellaneous vectorized algorithms including bit packing, dot products, and image processing helpers.

**Key Modules:**
- `hwy/contrib/bit_pack`: SIMD-accelerated bit packing/unpacking [CMakeLists.txt:220]().
- `hwy/contrib/dot`: Vectorized dot product implementations [CMakeLists.txt:221]().
- `hwy/contrib/image`: SIMD-optimized image buffers and conversions [CMakeLists.txt:222]().

For details, see [Additional Contrib Algorithms](#6.7).

## Component Association Diagram

This diagram maps high-level utility concepts to specific code files and entities.

**Conceptual to Code Mapping**
```mermaid
graph LR
    subgraph "Utility Concept"
        SORT["Vectorized Sorting"]
        TRIG["Trigonometry"]
        ALLOC["Aligned Memory"]
        PAR["Parallelism"]
    end

    subgraph "Code Entity"
        VQS["vqsort-inl.h<br/>VQSort()"]
        MATH_INL["math-inl.h<br/>Sin(), Cos()"]
        AL_ALOC["aligned_allocator.h<br/>AlignedAllocator"]
        TP_H["thread_pool.h<br/>ThreadPool"]
    end

    SORT --- VQS
    TRIG --- MATH_INL
    ALLOC --- AL_ALOC
    PAR --- TP_H
```
Sources: [hwy/contrib/sort/vqsort-inl.h:19-50](), [hwy/contrib/math/math-inl.h:160-172](), [hwy/aligned_allocator.h:27-35](), [hwy/contrib/sort/sort_test.cc:27-31]()

## Feature Support Matrix

| Utility | SIMD Required | Dynamic Dispatch | Contrib Module |
| :--- | :---: | :---: | :---: |
| **VQSort** | Yes | Yes | Yes |
| **Math Functions** | Yes | Yes | Yes |
| **ThreadPool** | No | No | Yes |
| **AlignedAllocator** | Recommended | No | No (Core) |
| **Bit Packing** | Yes | Yes | Yes |

Sources: [CMakeLists.txt:215-230](), [BUILD:140-207]()

---

