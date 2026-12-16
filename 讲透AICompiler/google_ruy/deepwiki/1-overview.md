<!-- source: DeepWiki mcp.deepwiki.com · repo google/ruy · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/depgraph.sh](doc/depgraph.sh)
- [doc/depgraph.svg](doc/depgraph.svg)
- [ruy/BUILD](ruy/BUILD)
- [ruy/apply_multiplier.h](ruy/apply_multiplier.h)
- [ruy/frontend.cc](ruy/frontend.cc)
- [ruy/frontend.h](ruy/frontend.h)
- [ruy/prepare_packed_matrices.h](ruy/prepare_packed_matrices.h)
- [ruy/ruy.h](ruy/ruy.h)
- [ruy/test.h](ruy/test.h)
- [ruy/trmul.h](ruy/trmul.h)
- [ruy/validate.h](ruy/validate.h)

</details>



`ruy` is a high-performance matrix multiplication library designed specifically for the needs of neural network inference engines [README.md:1-7](). It is the default GEMM (General Matrix Multiplication) engine for **TensorFlow Lite** on ARM CPU architectures [README.md:7-8]().

Unlike traditional BLAS libraries that focus on extremely large matrices, `ruy` is optimized for the varied shapes and smaller sizes (e.g., 50x50 to 100x100) frequently encountered in mobile and edge inference [README.md:11-19](). It provides a unified API for both floating-point and 8-bit integer quantized matrices [README.md:9-10]().

## Design Philosophy

*   **Not a BLAS**: `ruy` does not aim for BLAS compatibility. It uses a custom API (`ruy::Mul`) that incorporates neural-network-specific features like bias addition, activation clamping, and per-channel quantization [ruy/ruy.h:1-1, 50-58]().
*   **Symmetric Design**: Internally, `ruy` operates on a "Transpose-and-Multiply" (`TrMul`) model. By treating the operation as $Dst = Transpose(LHS) \times RHS$, the implementation can treat both Left-Hand Side (LHS) and Right-Hand Side (RHS) matrices symmetrically as column-major data [ruy/trmul.h:16-24]().
*   **Path-Based Dispatch**: Hardware-specific optimizations (NEON, AVX, etc.) are encapsulated into "Paths". The library selects the best available path at runtime based on CPU detection while allowing compile-time overrides [ruy/ruy.h:32-35]().
*   **Memory Efficiency**: `ruy` uses a custom bump-pointer allocator to minimize heap fragmentation and overhead during execution [ruy/frontend.cc:34-35](), [ruy/allocator.h:271-277]().

## System Architecture

The following diagram illustrates how the high-level `ruy::Mul` call translates into internal code entities and flows through the library's major subsystems.

### Logical Flow to Code Entities
Title: Ruy Execution Pipeline
```mermaid
graph TD
    subgraph "Front-End (Templatized)"
        API["ruy::Mul"] -- "1. Validate" --> VAL["ruy::Validate"]
        VAL -- "2. De-templatize" --> CTMP["ruy::CreateTrMulParams"]
    end

    subgraph "Middle-End (Type-Erased)"
        CTMP -- "3. Setup" --> TRM["ruy::TrMul"]
        TRM -- "4. Cache/Pack" --> PPM["ruy::PreparePackedMatrices"]
        PPM -- "5. Schedule" --> BM["ruy::BlockMap"]
        BM -- "6. Execute" --> TP["ruy::ThreadPool"]
    end

    subgraph "Back-End (Hardware Specific)"
        TP -- "7. Pack" --> PK["ruy::Pack8bitColMajor..."]
        TP -- "8. Compute" --> KERN["ruy::Kernel8bitNeon..."]
    end

    API -->|Uses| CTX["ruy::Context"]
    CTX -->|Owns| AL["ruy::Allocator"]
```
Sources: [ruy/ruy.h:36-48](), [ruy/frontend.h:16-25, 78-95](), [ruy/frontend.cc:25-35](), [ruy/trmul.h:16-35]()

## Major Subsystems

### 1. Front-End
The front-end handles the transition from the user's C++ types to `ruy`'s internal representation. It performs parameter validation and hardware path selection [ruy/frontend.h:19-22]().
*   **Entry Point**: `ruy::Mul` is the primary interface [ruy/ruy.h:96-102]().
*   **Validation**: Ensures matrix dimensions and quantization parameters (like zero-points) are valid for the selected kernels [ruy/validate.h:79-84]().
*   **De-templatization**: `CreateTrMulParams` converts template arguments into function pointers for packing and kernel execution, stored in `TrMulParams` [ruy/frontend.h:45-71]().

For details, see [Public API & Data Types (#2.1)]() and [Front-End (#2.2)]().

### 2. Middle-End & Scheduling
The middle-end manages the execution of the `TrMul` operation. It is responsible for multi-threading and cache-aware tiling [ruy/trmul.h:35]().
*   **BlockMap**: Determines how to divide the output matrix into tiles (blocks) for parallel processing [ruy/block_map.h:303-309]().
*   **ThreadPool**: A custom 1:1 task-to-thread model that executes `TrMulTask` work units [ruy/thread_pool.h:352-358]().
*   **Context**: Holds the long-lived state, including the thread pool, allocators, and hardware tuning information [ruy/context.h:21-28]().

For details, see [Middle-End (#2.3)]() and [Threading Model (#6)]().

### 3. Back-End (Packing & Kernels)
The back-end contains the performance-critical SIMD code.
*   **Packing**: Source matrices are reordered into a layout optimized for the specific kernel's register usage [ruy/pack_common.h:47]().
*   **Kernels**: Hand-written assembly or intrinsic-heavy C++ that performs the inner-loop dot products and post-processing (bias, quantization, clamping) [ruy/apply_multiplier.h:37-40]().

For details, see [Back-End: Packing & Kernels (#4)]().

### 4. Hardware Abstraction
`ruy` uses a `Path` system to dispatch to different instruction sets.

Title: Path Selection and Hardware Mapping
```mermaid
graph LR
    subgraph "Path Enum"
        P1["ruy::Path::kNeon"]
        P2["ruy::Path::kNeonDotprod"]
        P3["ruy::Path::kAvx2Fma"]
        P4["ruy::Path::kStandardCpp"]
    end

    subgraph "Detection Logic"
        CPU["ruy::TuningResolver"]
        INF["cpuinfo library"]
    end

    CPU --> INF
    INF --> P1
    INF --> P2
    INF --> P3
    P4 -->|"Fallback"| API["ruy::Mul"]
```
Sources: [ruy/path.h:27](), [ruy/test.h:94-117](), [ruy/tune.h:197-212]()

For details, see [Path System & Hardware Detection (#3)]().

## Integration and Build
`ruy` supports both **Bazel** and **CMake** build systems [ruy/BUILD:3-10](). It relies on the `cpuinfo` library for runtime feature detection [ruy/BUILD:207]().

For details, see [Getting Started & Usage Examples (#1.1)]() and [Build System & Configuration (#1.2)]().

## Additional Resources
*   [Memory Management (#5)](): Details on the internal `ruy::Allocator` and pre-packed matrix caching.
*   [Quantization Mathematics (#9)](): The fixed-point arithmetic used for 8-bit inference [ruy/apply_multiplier.h:45-58]().
*   [Profiler (#8)](): Built-in sampling profiler for identifying bottlenecks [ruy/frontend.h:32]().

Sources: [ruy/ruy.h:18-106](), [ruy/frontend.h:16-99](), [ruy/frontend.cc:16-38](), [ruy/trmul.h:16-40](), [ruy/validate.h:18-87](), [README.md:1-25](), [ruy/BUILD:1-114]().

---

