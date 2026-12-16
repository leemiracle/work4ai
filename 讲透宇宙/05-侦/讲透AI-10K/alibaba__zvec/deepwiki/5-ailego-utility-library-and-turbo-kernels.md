<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/zvec · page 5 ailego Utility Library and Turbo Kernels · fetched 2026-11-19 -->

# ailego Utility Library and Turbo Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/include/zvec/ailego/internal/platform.h](src/include/zvec/ailego/internal/platform.h)
- [src/turbo/CMakeLists.txt](src/turbo/CMakeLists.txt)
- [src/turbo/turbo.cc](src/turbo/turbo.cc)
- [tests/core/metric/euclidean_metric_test.cc](tests/core/metric/euclidean_metric_test.cc)
- [tests/turbo/turbo_fp16_quantizer_test.cc](tests/turbo/turbo_fp16_quantizer_test.cc)

</details>



The `ailego` utility library forms the foundational internal utility and acceleration layer of the `zvec` codebase. It provides a broad suite of platform abstractions, SIMD-optimized math kernels, turbo-accelerated distance and quantization routines, as well as essential concurrency, buffer, and I/O utilities. Together, these components enable efficient and portable execution of vector computations and system-level operations that are critical for high-throughput approximate nearest neighbor (ANN) search and vector database workloads.

This page gives a concise high-level overview of the main `ailego` subsystems and their roles within `zvec`. For detailed technical descriptions and implementations, please refer to the child pages linked below.

---

## Platform Abstractions

The `ailego` platform layer encapsulates cross-architecture and cross-OS differences, exposing consistent APIs that simplify hardware feature detection, memory alignment, threading, and file operations.

- **CPU Feature Detection:**
  The class `CpuFeatures` performs runtime and compile-time detection of CPU capabilities including SSE, AVX, AVX2, AVX512 variants (VNNI, FP16), and ARM NEON support. It uses the CPUID instruction on x86 and auxiliary vector queries on ARM Linux to establish available SIMD instruction sets for dynamic dispatch [src/ailego/internal/cpu_features.cc:1-78]().

- **Bit Manipulation Macros:**
  Compiler intrinsics for operations such as count-leading-zeros (`clz`), count-trailing-zeros (`ctz`), population count, and byte-swapping are defined portably across MSVC and GCC/Clang to maximize performance on 32/64-bit values [src/include/zvec/ailego/internal/platform.h:170-247]().

- **Memory Alignment:**
  Functions for aligned allocation and deallocation (`ailego_aligned_malloc`, `ailego_aligned_free`) abstract platform differences ensuring SIMD-friendly memory layouts on Windows and POSIX systems [src/include/zvec/ailego/internal/platform.h:230-266]().

- **Thread Yielding and Concurrency Primitives:**
  Low-level thread primitives like `ailego_yield()` provide efficient thread yielding by using CPU instructions or schedulers appropriate for the target architecture [src/include/zvec/ailego/internal/platform.h:207-219]().

- **File and OS Helpers:**
  The library offers cross-platform file handling utilities, directory operations, process locking (e.g., PID files, file locks), and executable path retrieval, foundational for concurrency-safe I/O and daemonization [src/ailego/utility/file_helper.cc:229-267]().

### Platform Abstraction and Code Entities
```mermaid
graph TD
    subgraph "Platform_Abstraction"
        CpuFeatures["CpuFeatures"] --> CPUFlags["CPU_Flags"]
        MemoryAlign["Memory_Alignment"] --> AlignedMalloc["ailego_aligned_malloc"]
        BitOps["Bit_Manipulation"] --> BitIntrinsics["ailego_ctz32"]
        ThreadYield["Thread_Yielding"] --> YieldCall["ailego_yield"]
        FileHelpers["File_Helpers"] --> FileAPIs["File_APIs"]
    end

    subgraph "Runtime_Hardware_Detection"
        CPUFlags -- "runtime flags" --> SimdDispatch["SimdDispatch"]
    end
```

Sources:
- [src/include/zvec/ailego/internal/platform.h:1-576]()
- [src/ailego/internal/cpu_features.cc:1-78]()
- [src/ailego/utility/file_helper.cc:229-267]()

---

## SIMD Math Kernels

The math kernel layer implements core routines for vector and distance computations, carefully optimized across SIMD instruction sets and data types.

- **Distance Computations:**
  Multiple distance metric implementations support numeric formats including `float32`, `float16`, `int8`, and `int4`. These kernels exploit vector instructions on SSE, AVX2, AVX512 (including FP16 extensions), and ARM NEON to achieve high throughput for batched and single distance computations [src/ailego/math_batch/inner_product_distance_batch.h:24-90](), [src/ailego/math/fht_dispatch.cc:14-151](), [src/ailego/math/fht_avx512.cc:15-132]().

- **Fast Hadamard Transform (FHT):**
  FHT kernels perform fast orthonormal rotations for dimensionality reduction or distance transform computations. These are implemented with specialized SIMD paths including NEON for ARM64 (`fht_rotate_neon`), SSE, AVX2, AVX512 and scalar fallbacks [src/turbo/distance/neon/rotate/fht/fht.cc:15-169](), [src/ailego/math/fht_avx512.cc:15-132]().

- **Batch & Matrix Interfaces:**
  Batch distance matrices and inner product computations employ prefetching and aligned loads/stores to maximize data throughput and cache locality for ANN algorithms.

For comprehensive kernel details, see **[SIMD Math Kernels](#5.1)**.

### SIMD Math Kernels and Dispatch
```mermaid
graph TD
    subgraph "Math_Kernels"
        Euclidean["EuclideanDistanceMatrix"] --> SIMD["SimdIntrinsics"]
        InnerProduct["InnerProductMatrix"] --> SIMD
        MIPS["MipsEuclideanDistanceMatrix"] --> SIMD
        FHT["FastHadamardTransform"] --> SIMD
    end

    subgraph "SIMD_Backends"
        SIMD --> SSE["SseKernels"]
        SIMD --> AVX2["Avx2Kernels"]
        SIMD --> AVX512["Avx512Kernels"]
        SIMD --> NEON["ArmNeonKernels"]
    end

    subgraph "Supported_Data_Types"
        FP32["Float32"] --> SIMD
        FP16["Float16"] --> SIMD
        INT8["Int8"] --> SIMD
        INT4["Int4"] --> SIMD
    end
```

Sources:
- [src/ailego/math_batch/inner_product_distance_batch.h:24-90]()
- [src/ailego/math/fht_dispatch.cc:14-151]()
- [src/ailego/math/fht_avx512.cc:15-132]()
- [src/turbo/distance/neon/rotate/fht/fht.cc:15-169]()

---

## Turbo Acceleration Layer

On top of SIMD math kernels, the turbo layer (`zvec_turbo`) specializes in ultra-fast distance and quantization routines finely tuned for current generation CPU instruction sets:

- **ISA-Specific Turbo Kernels:**
  Implements highly optimized distance kernels for SSE2, AVX2, AVX512 (including VNNI and FP16), and NEON targeting various input types: `fp32`, `fp16`, `int8`, `int4`, and product quantization (PQ). The `zvec::turbo::DistanceFunc` and `zvec::turbo::BatchDistanceFunc` types define the interfaces for these kernels [src/include/zvec/turbo/turbo.h:46-50]().

- **Quantizer Implementations:**
  Supports quantization schemes including `kUint7`, `kUint4`, `kPQ`, and `kPQFast`. Preprocessing and reformer routines convert data and queries for accelerated approximate search [src/include/zvec/turbo/turbo.h:120-156](). The `zvec::turbo::UniformQuantizeFunc` and `zvec::turbo::UniformUint4QuantizeFunc` define the function pointers for these operations [src/include/zvec/turbo/turbo.h:56-64]().

- **Metadata Tail Layout:**
  Stores per-vector metadata such as scale factors and correction terms in tail sections enabling precise post-processing of quantized distances [src/core/quantizer/quantizer_params.h:123-126]().

- **Runtime Kernel Dispatch:**
  A flexible dispatch system selects optimal turbo kernels based on detected CPU features, query characteristics, and index configuration via functions like `turbo::get_distance_func` [src/core/metric/uniform_uint4_metric.cc:91-104]().

See **[Turbo Acceleration Layer](#5.2)** for an in-depth treatment.

Sources:
- [src/include/zvec/turbo/turbo.h:1-157]()
- [src/core/quantizer/quantizer_params.h:1-157]()
- [src/core/quantizer/uniform_uint7_reformer.cc:26-192]()
- [src/core/quantizer/uniform_uint7_converter.cc:1-180]()
- [src/core/quantizer/uniform_uint4_reformer.cc:53-178]()
- [src/core/quantizer/uniform_uint4_converter.cc:1-195]()
- [src/turbo/distance/avx512_vnni/uniform_uint4/quantize.cc:1-50]()
- [src/core/metric/uniform_uint4_metric.cc:91-104]()
- [src/core/metric/metric_params.h:1-50]()

---

## Concurrency, Buffers and I/O Utilities

`ailego` also provides robust infrastructure for concurrency control, memory management, and platform I/O abstraction:

- **Concurrency Primitives:**
  Includes `ThreadQueue` with priority scheduling, `ThreadPool` for thread management, and utilities like `ElapsedTime` for precise timing measurements [src/ailego/algorithm/lloyd_cluster.h:50-210]().

- **Buffer Management:**
  A sophisticated `BufferPool` manages memory with block eviction policies and vector page tables, backed by `BufferStorage` and `ConcurrentQueue` containers.

- **I/O and Logging:**
  Abstractions over file operations unify file/mmap support across platforms, including modern Linux `io_uring` backends and generic I/O dispatch. Facilities like `PidFile`, `FileLock`, and logging utilities ensure concurrency-safe process management and diagnostics [src/ailego/io/file.cc:130-196]().

Refer to **[Concurrency, Buffers and I/O Utilities](#5.3)** for details.

### Concurrency and Buffer Components
```mermaid
graph TD
    ThreadPool["ThreadPool"]
    ThreadQueue["ThreadQueue"]
    ElapsedTime["ElapsedTime"]
    BufferPool["BufferPool"]
    BufferStorage["BufferStorage"]
    ConcurrentQueue["ConcurrentQueue"]
    PidFile["PidFile"]
    FileLock["FileLock"]
    
    ThreadPool --> ThreadQueue
    BufferPool --> BufferStorage --> ConcurrentQueue
    PidFile --> FileLock
```

Sources:
- [src/ailego/algorithm/lloyd_cluster.h:50-210]()
- [src/ailego/io/file.cc:130-196]()

---

# Summary

The `ailego` utility library within `zvec` is a foundational subsystem combining:

- Portable **platform abstractions** for CPU architecture detection, aligned memory, threading, and systems interfaces.
- Highly optimized **SIMD math kernels** implementing fast vector distance and transform routines with broad instruction set support for FP32/FP16/INT8/INT4 data.
- A cutting-edge **turbo acceleration layer** (`zvec_turbo`) specializing in ISA-accelerated integer distance kernels and quantization.
- Core **concurrency and buffer management utilities** that handle multithreaded task scheduling, memory pooling, and safe I/O operations.

These layers work synergistically to enable efficient and scalable ANN search in `zvec`. For comprehensive technical details, please consult the respective child pages:

- **[SIMD Math Kernels](#5.1)**
- **[Turbo Acceleration Layer](#5.2)**
- **[Concurrency, Buffers and I/O Utilities](#5.3)**

---

**Sources:**

- [src/include/zvec/ailego/internal/platform.h:1-576]()
- [src/ailego/internal/cpu_features.cc:1-78]()
- [src/ailego/math_batch/inner_product_distance_batch.h:24-90]()
- [src/ailego/math/fht_dispatch.cc:14-151]()
- [src/ailego/math/fht_avx512.cc:15-132]()
- [src/turbo/distance/neon/rotate/fht/fht.cc:15-169]()
- [src/include/zvec/turbo/turbo.h:1-157]()
- [src/core/quantizer/quantizer_params.h:1-157]()
- [src/core/quantizer/uniform_uint7_reformer.cc:26-192]()
- [src/core/quantizer/uniform_uint7_converter.cc:1-180]()
- [src/core/quantizer/uniform_uint4_reformer.cc:53-178]()
- [src/core/quantizer/uniform_uint4_converter.cc:1-195]()
- [src/turbo/distance/avx512_vnni/uniform_uint4/quantize.cc:1-50]()
- [src/core/metric/uniform_uint4_metric.cc:91-104]()
- [src/core/metric/metric_params.h:1-50]()
- [src/ailego/algorithm/lloyd_cluster.h:50-210]()
- [src/ailego/io/file.cc:130-196]()

---

