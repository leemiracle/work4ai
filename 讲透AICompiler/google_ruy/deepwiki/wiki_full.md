# Page: Overview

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

# Page: Getting Started & Usage Examples

# Getting Started & Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/bazel_to_cmake.py](cmake/bazel_to_cmake.py)
- [cmake/ruy_cc_binary.cmake](cmake/ruy_cc_binary.cmake)
- [cmake/ruy_cc_library.cmake](cmake/ruy_cc_library.cmake)
- [cmake/ruy_cc_test.cmake](cmake/ruy_cc_test.cmake)
- [ruy/CMakeLists.txt](ruy/CMakeLists.txt)
- [ruy/apply_multiplier.h](ruy/apply_multiplier.h)
- [ruy/frontend.cc](ruy/frontend.cc)
- [ruy/frontend.h](ruy/frontend.h)
- [ruy/prepare_packed_matrices.h](ruy/prepare_packed_matrices.h)
- [ruy/profiler/CMakeLists.txt](ruy/profiler/CMakeLists.txt)
- [ruy/ruy.h](ruy/ruy.h)
- [ruy/trmul.h](ruy/trmul.h)
- [ruy/validate.h](ruy/validate.h)

</details>



This page provides a technical guide on integrating ruy into your project and utilizing the `ruy::Mul` API. It covers the basic usage patterns, parameter configuration for various data types (float, quantized integer), and the internal data flow from the public API to the execution dispatch.

## Integration

### Build System Support
Ruy supports both **Bazel** and **CMake** build systems. It is designed to be easily embedded as a subdirectory in larger projects.

*   **CMake**: Ruy provides a standard CMake interface. When used as a subproject, it defaults to a "minimal build" (`RUY_MINIMAL_BUILD=ON`), which disables tests and examples to speed up compilation `[CMakeLists.txt:23-31]()`. It automatically manages its dependency on `cpuinfo` `[CMakeLists.txt:49-83]()`.
*   **Bazel to CMake**: Ruy uses a custom Python-based converter (`bazel_to_cmake.py`) to maintain parity between Bazel `BUILD` files and CMake configurations. This tool handles `select()` statements by generating CMake `if()...elseif()` chains based on platform detection `[cmake/bazel_to_cmake.py:68-112]()`.

### Basic Setup
To use ruy, include the main header:
```cpp
#include "ruy/ruy.h"
```
The core of ruy's state management resides in the `ruy::Context` object. While a context can be created locally for a single call, it is highly recommended to persist it to reuse resources like the thread pool and heap allocations `[ruy/ruy.h:63-78]()`.

## The ruy::Mul API

The primary entry point is the `ruy::Mul` function. It is a templatized function that accepts the left-hand side (LHS), right-hand side (RHS), multiplication parameters, a context, and a destination matrix.

### Function Signature
[ruy/ruy.h:96-102]()
```cpp
template <typename LhsScalar, typename RhsScalar, typename AccumScalar, typename DstScalar>
void Mul(const Matrix<LhsScalar>& lhs, 
         const Matrix<RhsScalar>& rhs,
         const MulParams<AccumScalar, DstScalar>& mul_params, 
         Context* context,
         Matrix<DstScalar>* dst);
```

### API to Internal Data Flow
The following diagram illustrates how the public `ruy::Matrix` and `ruy::Mul` call are transformed into internal `ruy::Mat` and `ruy::TrMulParams` entities.

**Diagram: Front-End Data Transformation**
```mermaid
graph TD
    subgraph "Public API Space"
        A["ruy::Matrix&lt;T&gt;"]
        B["ruy::MulParams&lt;Acc, Dst&gt;"]
        C["ruy::Context"]
    end

    subgraph "Front-End Logic (ruy/frontend.h)"
        D["ToInternal()"]
        E["Validate()"]
        F["CreateTrMulParams&lt;Path&gt;"]
    end

    subgraph "Internal Entity Space"
        G["ruy::Mat&lt;T&gt;"]
        H["ruy::TrMulParams"]
        I["ruy::Ctx"]
    end

    A --> D
    D --> G
    G --> E
    B --> F
    C -->|"get_ctx()"| I
    F --> H
    H --> J["TrMul(ctx, params)"]
    
    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
```
Sources: `[ruy/ruy.h:36-48]()`, `[ruy/frontend.h:45-71]()`, `[ruy/frontend.cc:25-35]()`

## Usage Examples

### 1. Floating Point (float)
For standard floating-point multiplication, the `AccumScalar` and `DstScalar` are both `float`. Zero points must be zero `[ruy/validate.h:33-38]()`.

```cpp
ruy::Matrix<float> lhs, rhs, dst;
// ... Initialize layouts and data ...
ruy::MulParams<float, float> mul_params;
ruy::Context context;
ruy::Mul(lhs, rhs, mul_params, &context, &dst);
```

### 2. Quantized Integer (int8/uint8)
Ruy implements the asymmetric quantization model. For 8-bit integer multiplication, the accumulator is typically `int32_t`.

**Key Components:**
*   **Zero Points**: Offsets for LHS, RHS, and Destination `[ruy/validate.h:40-45]()`.
*   **Multiplier**: A fixed-point value and an exponent used to rescale the `int32` accumulator back to the `DstScalar` range `[ruy/apply_multiplier.h:68-79]()`.

**Diagram: Quantized Rescaling Flow**
```mermaid
graph LR
    subgraph "Kernel Execution"
        ACC["Accumulator (int32)"]
    end
    
    subgraph "ApplyMultiplier (ruy/apply_multiplier.h)"
        M["multiplier_fixedpoint"]
        E["multiplier_exponent"]
        RM["MultiplyByQuantizedMultiplier"]
    end
    
    ACC --> RM
    M --> RM
    E --> RM
    RM --> DST["Destination (int8/uint8)"]
```
Sources: `[ruy/apply_multiplier.h:45-81]()`

### 3. Per-Channel Quantization
In neural networks, weights (RHS) often have different quantization scales for each output channel. Ruy supports this via `multiplier_fixedpoint_perchannel()` and `multiplier_exponent_perchannel()` in `MulParams` `[ruy/apply_multiplier.h:71-77]()`.

### 4. Raw Accumulator Output
If the user requires the raw `int32` results of the integer multiplication without rescaling, they can set `DstScalar` to `int32_t`. In this case, `ApplyMultiplier` becomes a no-op `[ruy/apply_multiplier.h:55-65]()`.

## Technical Implementation Details

### Parameter Validation
Before any computation, `ruy::MulFrontEnd` calls `Validate` `[ruy/frontend.h:62]()`. This ensures:
1.  Floating-point types have zero points equal to 0 `[ruy/validate.h:35-38]()`.
2.  Symmetric quantization for `int16` (zero points must be 0) `[ruy/validate.h:51-57]()`.
3.  Prevention of specific NEON overflow cases (e.g., both LHS and RHS zero points at their lowest limits) `[ruy/validate.h:59-75]()`.

### The "TrMul" Pivot
Ruy internally treats all multiplications as `TrMul` (Transposed-LHS Matrix Multiplication). The front-end performs a logical transposition of the LHS matrix using `Transpose(lhs)` when creating `TrMulParams` `[ruy/frontend.h:69-70]()`. This allows the middle-end and back-end kernels to assume a specific memory traversal pattern (typically column-major) regardless of the original input layouts.

### Context and Threading
Ruy defaults to single-threaded execution. Multi-threading is enabled by calling `context->set_max_num_threads(n)`. The `ruy::Context` also manages the `MainAllocator`, which is cleared at the end of every `Mul` call to reclaim temporary buffers used for packing `[ruy/frontend.cc:34]()`.

Sources: `[ruy/ruy.h:87-95]()`, `[ruy/frontend.h:16-25]()`, `[ruy/validate.h:79-84]()`, `[ruy/apply_multiplier.h:31-43]()`

---

# Page: Build System & Configuration

# Build System & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [CMakeLists.txt](CMakeLists.txt)
- [WORKSPACE](WORKSPACE)
- [cmake/bazel_to_cmake.py](cmake/bazel_to_cmake.py)
- [cmake/bazel_to_cmake.sh](cmake/bazel_to_cmake.sh)
- [cmake/run_android_test.sh](cmake/run_android_test.sh)
- [cmake/ruy_add_all_subdirs.cmake](cmake/ruy_add_all_subdirs.cmake)
- [cmake/ruy_cc_binary.cmake](cmake/ruy_cc_binary.cmake)
- [cmake/ruy_cc_library.cmake](cmake/ruy_cc_library.cmake)
- [cmake/ruy_cc_test.cmake](cmake/ruy_cc_test.cmake)
- [cmake/ruy_include_directories.cmake](cmake/ruy_include_directories.cmake)
- [example/CMakeLists.txt](example/CMakeLists.txt)
- [ruy/CMakeLists.txt](ruy/CMakeLists.txt)
- [ruy/build_defs.bzl](ruy/build_defs.bzl)
- [ruy/build_defs.oss.bzl](ruy/build_defs.oss.bzl)
- [ruy/have_built_path_for.h](ruy/have_built_path_for.h)
- [ruy/path.h](ruy/path.h)
- [ruy/platform.h](ruy/platform.h)
- [ruy/profiler/CMakeLists.txt](ruy/profiler/CMakeLists.txt)
- [ruy/ruy_test_ext.oss.bzl](ruy/ruy_test_ext.oss.bzl)
- [third_party/cpuinfo.BUILD](third_party/cpuinfo.BUILD)

</details>



Ruy is designed to be a highly portable, high-performance GEMM library that supports multiple build systems and target architectures. It primarily uses **Bazel** as its native build system but provides first-class support for **CMake** through an automated conversion process. A key feature of ruy's build configuration is its ability to compile multiple SIMD paths (e.g., AVX2 and AVX-512) into the same binary while maintaining C++ One Definition Rule (ODR) compliance.

## Build Systems

Ruy supports two main build orchestrators. The source of truth for build rules resides in Bazel `BUILD` files and Starlark (`.bzl`) macros, which are then mirrored to CMake.

### Bazel
The Bazel build is defined in the root [BUILD:1-16]() and [ruy/build_defs.bzl:1-74](). It uses standard `cc_library` and `cc_test` rules, augmented by custom macros to handle platform-specific compiler options.

### CMake
The CMake build system is intended for users who integrate ruy into non-Bazel projects. The root [CMakeLists.txt:1-118]() sets up the project, detects dependencies like `cpuinfo`, and includes generated sub-directory files.
*   **Minimal Build:** Users can set `RUY_MINIMAL_BUILD` to `ON` to skip building examples and tests [CMakeLists.txt:31-34]().
*   **Dependency Management:** Ruy can either find an existing `cpuinfo` installation or build it from `third_party/cpuinfo` [CMakeLists.txt:45-83]().

### bazel_to_cmake Conversion
To keep the build systems in sync, ruy uses a custom Python-based tooling suite.
*   **Tool:** `cmake/bazel_to_cmake.py` [cmake/bazel_to_cmake.py:1-31]().
*   **Mechanism:** It executes Bazel `BUILD` files as Python scripts, mocking out Bazel-specific functions (like `select()`) and translating them into CMake `if()`/`else()` blocks [cmake/bazel_to_cmake.py:68-112]().
*   **Wrappers:** CMake functions like `ruy_cc_library` [cmake/ruy_cc_library.cmake:23-96]() are used to mimic Bazel's behavior, such as handling `INTERFACE` libraries for header-only targets [cmake/ruy_cc_library.cmake:47-64]().

**Data Flow: Build Specification**
| Step | Action | Entity |
| :--- | :--- | :--- |
| 1 | Define Build Rules | `ruy/BUILD` |
| 2 | Define Logic Macros | `ruy/build_defs.bzl` |
| 3 | Run Conversion | `cmake/bazel_to_cmake.sh` |
| 4 | Generate CMake | `ruy/CMakeLists.txt` |

**Sources:** [CMakeLists.txt:1-118](), [ruy/CMakeLists.txt:1-258](), [cmake/bazel_to_cmake.py:1-213](), [cmake/ruy_cc_library.cmake:23-96]().

---

## Compiler Configuration Macros

Ruy manages compiler flags through centralized Starlark functions in `ruy/build_defs.bzl`. These ensure consistent optimization levels and warning suppressions across different toolchains.

### Base Optimization and Warnings
*   **`ruy_copts()`**: The primary macro for all ruy targets. It aggregates warnings, NEON flags, and optimization levels [ruy/build_defs.bzl:51-52]().
*   **Optimization:** Ruy defaults to `-O3` even in standard builds, as it is a performance-critical library [ruy/build_defs.bzl:39-48]().
*   **Warnings:** Enables `-Wall`, `-Wextra`, and `-Wundef` [ruy/build_defs.bzl:5-23](). The `-Wundef` flag is critical because it catches typos in platform detection macros [ruy/platform.h:17-19]().

### SIMD-Specific Flags
Ruy requires specific flags to enable certain instruction sets for its optimized paths. Because ruy uses a template-dispatch system, these flags are applied to specific libraries that contain the SIMD code.

| Macro | Flags (Non-MSVC) | Purpose |
| :--- | :--- | :--- |
| `ruy_copts_avx()` | `-mavx` | Enables AVX kernels [ruy/build_defs.bzl:54-58]() |
| `ruy_copts_avx2_fma()` | `-mavx2`, `-mfma` | Enables AVX2 and FMA3 kernels [ruy/build_defs.bzl:60-64]() |
| `ruy_copts_avx512()` | `-mavx512f`, `-mavx512vl`, etc. | Enables AVX-512 kernels [ruy/build_defs.bzl:66-73]() |

**Sources:** [ruy/build_defs.bzl:5-74](), [ruy/platform.h:17-19]().

---

## Platform Detection

The header `ruy/platform.h` is the central authority for compile-time architecture and feature detection. It defines `RUY_PLATFORM_*` macros that are used to gate SIMD code and dispatch logic.

### Architecture Detection
Ruy detects the underlying CPU architecture using standard preprocessor defines:
*   **X86:** `RUY_PLATFORM_X86` is set if `__x86_64__` or `_M_X64` etc. are defined [ruy/platform.h:57-63]().
*   **ARM:** `RUY_PLATFORM_ARM_32` and `RUY_PLATFORM_ARM_64` distinguish between 32-bit and 64-bit ARM [ruy/platform.h:65-77]().

### Feature Capabilities
Ruy also determines if specific SIMD enhancements can be compiled based on the compiler version and target environment:
*   **`RUY_PLATFORM_X86_ENHANCEMENTS`**: A master gate for x86 SIMD. It is disabled for Emscripten and older compilers [ruy/platform.h:101-130]().
*   **SIMD Levels:** Macros like `RUY_PLATFORM_AVX512` are only true if both the architecture supports it and the compiler has the necessary feature flags enabled (e.g., `__AVX512F__`) [ruy/platform.h:134-140]().

**Logic Flow: Platform Macro Definition**
```mermaid
graph TD
    A["Compiler Defines (__aarch64__, __x86_64__, etc)"] --> B{"ruy/platform.h"}
    B --> C["RUY_PLATFORM_ARM"]
    B --> D["RUY_PLATFORM_X86"]
    D --> E{"Compiler Version / Environment Check"}
    E --> F["RUY_PLATFORM_X86_ENHANCEMENTS"]
    F --> G["RUY_PLATFORM_AVX2_FMA"]
    F --> H["RUY_PLATFORM_AVX512"]
    C --> I["RUY_PLATFORM_NEON"]
```

**Sources:** [ruy/platform.h:29-160]().

---

## Path System Configuration

The `ruy::Path` enum translates build-time configuration into a runtime-selectable dispatch mechanism.

### Path Definition
The `Path` enum defines bits for each supported SIMD extension [ruy/path.h:55-90](). 
*   **`kStandardCpp`**: Always available fallback [ruy/path.h:62]().
*   **ARM Paths**: `kNeon`, `kNeonDotprod` [ruy/path.h:71-77]().
*   **X86 Paths**: `kAvx`, `kAvx2Fma`, `kAvx512` [ruy/path.h:79-89]().

### Default Path Aggregates
Ruy defines sets of paths that are compiled by default for each architecture. This is controlled by `kDefaultArchPaths` [ruy/path.h:144-156](). For example, on x86, ruy attempts to compile AVX, AVX2, and AVX-512 paths into the same library [ruy/path.h:151]().

### ODR Safety
Ruy achieves ODR safety by templatizing all path-dependent functions on the `ruy::Path` enum. This ensures that a `Kernel` function for `Path::kAvx2Fma` has a different symbol name than the same function for `Path::kAvx512`, even if they exist in the same translation unit [ruy/path.h:47-54]().

**Mapping: Build Configuration to Path Entities**
```mermaid
graph LR
    subgraph "Build Config Space"
        B1["ruy_copts_avx512"]
        B2["RUY_PLATFORM_X86"]
    end

    subgraph "Code Entity Space"
        E1["ruy::Path::kAvx512"]
        E2["ruy::kDefaultArchPaths"]
        E3["ruy::GetMostSignificantPath()"]
    end

    B1 -.->|Enables| E1
    B2 -.->|Populates| E2
    E1 -.->|Member of| E2
    E2 -.->|Input to| E3
```

**Sources:** [ruy/path.h:26-156](), [ruy/platform.h:71-90]().

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/apply_multiplier.h](ruy/apply_multiplier.h)
- [ruy/create_trmul_params.h](ruy/create_trmul_params.h)
- [ruy/frontend.cc](ruy/frontend.cc)
- [ruy/frontend.h](ruy/frontend.h)
- [ruy/kernel.h](ruy/kernel.h)
- [ruy/kernel_common.h](ruy/kernel_common.h)
- [ruy/mat.h](ruy/mat.h)
- [ruy/matrix.h](ruy/matrix.h)
- [ruy/matrix_test.cc](ruy/matrix_test.cc)
- [ruy/prepare_packed_matrices.h](ruy/prepare_packed_matrices.h)
- [ruy/ruy.h](ruy/ruy.h)
- [ruy/trmul.h](ruy/trmul.h)
- [ruy/trmul_params.h](ruy/trmul_params.h)
- [ruy/validate.h](ruy/validate.h)

</details>



Ruy is structured as a three-layer pipeline designed to balance high-performance template dispatch with a non-templated, maintainable "middle-end." The architecture moves from user-facing templated types to internal type-erased structures, and finally back to optimized, type-specific hardware kernels.

### High-Level Pipeline

The execution of a `ruy::Mul` call flows through the following stages:

1.  **Front-End**: Validates inputs, transposes the Left-Hand Side (LHS) matrix to convert the operation from a Matrix Multiplication (`Mul`) to a Transposed Matrix Multiplication (`TrMul`), and performs type-erasure.
2.  **Middle-End**: Manages complex logic that does not depend on specific scalar types, such as multi-threading orchestration, work-stealing, and cache-friendly tiling (Block Maps).
3.  **Back-End**: Executes the actual data-shuffling (Packing) and compute-intensive inner loops (Kernels).

### The Three-Layer Pipeline

The following diagram illustrates the flow from the public API through the architectural layers and the transition between templated and type-erased code.

**Ruy Execution Flow**
```mermaid
graph TD
    subgraph "Front-End (Templated)"
        A["ruy::Mul"] --> B["MulFrontEnd"]
        B --> C["Validate"]
        C --> D["CreateTrMulParams"]
    end

    subgraph "Middle-End (Type-Erased)"
        D --> E["TrMul"]
        E --> F["TrMulTask (Thread Pool)"]
    end

    subgraph "Back-End (Type-Specific)"
        F --> G["RunPack (Packing)"]
        F --> H["RunKernel (Compute)"]
    end

    style D stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
Sources: [ruy/mat.h:50-73](), [ruy/frontend.h:16-25]()

---

### Type-Erasure Strategy

Ruy uses type-erasure to minimize code bloat in the middle-end. While the entry point `ruy::Mul` is heavily templated to support various scalar types (e.g., `float`, `int8_t`, `uint8_t`), the middle-end (`trmul.cc`) operates on type-erased structures.

| Layer | Matrix Type | Description |
| :--- | :--- | :--- |
| **Public API** | `Matrix<T>` | Simple, user-facing class. Does not own data. [ruy/matrix.h:132-133]() |
| **Front-End** | `Mat<T>` | Internal templated counterpart to `Matrix`. [ruy/mat.h:124-130]() |
| **Middle-End** | `EMat`, `PEMat` | "E" for Erased. Stores `void*` and a runtime `Type` enum. [ruy/mat.h:26-39]() |
| **Back-End** | `PMat<T>` | "P" for Packed. Templated for kernel/packer consumption. [ruy/mat.h:37-38]() |

The transition occurs in `CreateTrMulParams`, which packages the templated information into `TrMulParams` using function pointers (`RunPackFn*`, `RunKernelFn*`) to "un-erase" the types when the back-end is reached.

Sources: [ruy/mat.h:16-88](), [ruy/trmul_params.h:61-90]()

---

### Layer Overview

#### 1. Public API & Data Types
The user interacts with `ruy::Matrix<T>` and `ruy::MulParams`. Ruy matrices are essentially wrappers around raw pointers with layout information. `ruy::MulParams` carries neural-network-specific metadata like bias vectors and quantization multipliers.
*   For details, see [Public API & Data Types](#2.1).

#### 2. Front-End: Parameter Validation & TrMulParams Creation
The front-end performs early validation via `Validate` [ruy/validate.h:80-83](). It then calls `CreateTrMulParams`, which selects the optimal hardware `Path` (e.g., NEON, AVX-512) and populates the `TrMulParams` structure with the correct function pointers for packing and kernels [ruy/create_trmul_params.h:122-144]().
*   For details, see [Front-End: Parameter Validation & TrMulParams Creation](#2.2).

#### 3. Middle-End: TrMul Scheduling & Block Map
The `TrMul` function orchestrates the multi-threaded execution. It divides the output matrix into a grid of blocks. Each block is processed by a `TrMulTask`, which handles the "just-in-time" packing of the LHS and RHS tiles before invoking the compute kernel [ruy/trmul_params.h:64-70]().
*   For details, see [Middle-End: TrMul Scheduling & Block Map](#2.3).

#### 4. Context & Runtime State Management
The `ruy::Context` object (and its internal `Ctx` implementation) holds persistent resources like the thread pool, allocators, and hardware detection results. It is essential for performance as it allows ruy to reuse resources across multiple `Mul` calls.
*   For details, see [Context & Runtime State Management](#2.4).

---

### Data Flow: From Entry Point to Kernel

The following diagram maps specific code entities to the flow of data during a matrix multiplication.

**Entity Mapping and Data Flow**
```mermaid
graph LR
    User["Matrix&lt;T&gt;"] -- "ToInternal()" --> MatT["Mat&lt;Scalar&gt;"]
    MatT -- "CreateTrMulParams" --> TrMulP["TrMulParams"]
    
    subgraph "TrMulParams Entity [ruy/trmul_params.h]"
        TrMulP --> EMat["EMat (src/dst)"]
        TrMulP --> PEMat["PEMat (packed)"]
        TrMulP --> RunK["run_kernel (Fn Pointer)"]
        TrMulP --> RunP["run_pack (Fn Pointer)"]
    end
    
    RunP -- "Un-erases to" --> PackT["RunPack&lt;Path, ...&gt;"]
    RunK -- "Un-erases to" --> KernelT["RunKernel&lt;KernelType&gt;::Run"]
```
Sources: [ruy/ruy.h:36-48](), [ruy/create_trmul_params.h:122-144](), [ruy/kernel.h:59-70]()

### Quantization Logic
For integer operations, Ruy applies multipliers and shifts within the kernel. The reference logic is defined in `ApplyMultiplier` [ruy/apply_multiplier.h:41-43](), which handles fixed-point rescaling for quantized values. This logic is typically baked into the assembly kernels for performance.

Sources: [ruy/kernel_common.h:132-197](), [ruy/apply_multiplier.h:68-79]()

---

# Page: Public API & Data Types

# Public API & Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/apply_multiplier.cc](ruy/apply_multiplier.cc)
- [ruy/apply_multiplier.h](ruy/apply_multiplier.h)
- [ruy/apply_multiplier_test.cc](ruy/apply_multiplier_test.cc)
- [ruy/context.cc](ruy/context.cc)
- [ruy/context.h](ruy/context.h)
- [ruy/context_test.cc](ruy/context_test.cc)
- [ruy/ctx.cc](ruy/ctx.cc)
- [ruy/ctx.h](ruy/ctx.h)
- [ruy/ctx_impl.h](ruy/ctx_impl.h)
- [ruy/ctx_test.cc](ruy/ctx_test.cc)
- [ruy/frontend.cc](ruy/frontend.cc)
- [ruy/frontend.h](ruy/frontend.h)
- [ruy/mat.h](ruy/mat.h)
- [ruy/matrix.h](ruy/matrix.h)
- [ruy/matrix_test.cc](ruy/matrix_test.cc)
- [ruy/mul_params.h](ruy/mul_params.h)
- [ruy/mul_params_test.cc](ruy/mul_params_test.cc)
- [ruy/prepare_packed_matrices.h](ruy/prepare_packed_matrices.h)
- [ruy/reference_mul.h](ruy/reference_mul.h)
- [ruy/ruy.h](ruy/ruy.h)
- [ruy/strategy_controls.h](ruy/strategy_controls.h)
- [ruy/trmul.h](ruy/trmul.h)
- [ruy/validate.h](ruy/validate.h)

</details>



This page provides a detailed technical reference for the user-facing API of the ruy library. It covers the primary data structures used to define matrices, multiplication parameters, and the execution context, as well as the main entry point for performing matrix multiplication.

## The ruy::Mul Entry Point

The `ruy::Mul` function is the primary entry point for the library. It is designed to be highly flexible, supporting various scalar types (float, int8, uint8, int16, int32) and quantization schemes.

Ruy provides two main overloads for `Mul`:
1.  **Standard Overload**: Uses `kDefaultPaths` for architecture-specific dispatch [ruy/ruy.h:96-102]().
2.  **Explicit Path Overload**: Allows users to specify a bitmask of `ruy::Path` values to compile and consider at runtime [ruy/ruy.h:36-48]().

### Data Flow and Type Erasure
When `ruy::Mul` is called, it immediately converts the user-facing `ruy::Matrix<T>` types into internal `ruy::Mat<T>` types using `ToInternal` [ruy/ruy.h:43-45](). It then invokes `MulFrontEnd`, which performs parameter validation and "type-erases" the call into a `TrMulParams` structure to be handled by the non-templated middle-end [ruy/frontend.h:45-71]().

**Natural Language to Code Entity Mapping: Multiplication Flow**
```mermaid
graph TD
    User["User Code"] -- "calls" --> Mul["ruy::Mul<br/>(ruy/ruy.h)"]
    Mul -- "wraps data in" --> Mat["ruy::Mat<br/>(ruy/mat.h)"]
    Mul -- "invokes" --> MFE["MulFrontEnd<br/>(ruy/frontend.h)"]
    MFE -- "validates" --> Val["Validate<br/>(ruy/validate.h)"]
    MFE -- "erases types into" --> TMP["TrMulParams<br/>(ruy/trmul_params.h)"]
    TMP -- "dispatches to" --> TrMul["TrMul<br/>(ruy/trmul.h)"]
```
Sources: [ruy/ruy.h:36-102](), [ruy/frontend.h:15-95](), [ruy/mat.h:16-89]()

---

## Matrix Representation: ruy::Matrix<T>

`ruy::Matrix<T>` is the user-facing class for matrix data. It does not own the underlying buffer; it merely wraps a pointer and metadata [ruy/matrix.h:124-131]().

### Key Fields
*   **Data Pointer**: Managed via `detail::ConstCheckingPtr<T>`, which uses debug-only assertions to ensure const-correctness without requiring `Matrix<const T>` [ruy/matrix.h:54-113]().
*   **Layout**: Defines dimensions, memory order, and stride [ruy/matrix.h:32-50]().
*   **Zero Point**: The scalar value representing zero in quantized arithmetic. For floating-point types, this must be `0` [ruy/matrix.h:159-160]().
*   **Cache Policy**: A `ruy::CachePolicy` enum (`kNeverCache`, `kAlwaysCache`, etc.) that tells ruy whether it can cache the packed version of this matrix [ruy/matrix.h:117-122]().

### ruy::Layout and ruy::Order
`ruy::Order` specifies memory traversal:
*   `kColMajor`: Each column is contiguous in memory [ruy/matrix.h:28-29]().
*   `kRowMajor`: Each row is contiguous in memory [ruy/matrix.h:29-29]().

`ruy::Layout` stores `rows`, `cols`, and `stride`. The `stride` is the offset between adjacent elements in the non-contiguous direction [ruy/matrix.h:46-48]().

Sources: [ruy/matrix.h:19-174](), [ruy/mat.h:90-140]()

---

## Multiplication Parameters: ruy::MulParams

`ruy::MulParams<AccumScalar, DstScalar>` defines the operation's behavior beyond the raw matrix data, such as biases, clamping, and quantization scaling [ruy/mul_params.h:43-63]().

### Quantization and Scaling
Ruy supports both per-tensor and per-channel quantization:
*   **Per-tensor**: Uses `multiplier_fixedpoint` and `multiplier_exponent` [ruy/mul_params.h:109-124]().
*   **Per-channel**: Enabled by providing buffers to `set_multiplier_fixedpoint_perchannel` and `set_multiplier_exponent_perchannel`. The `ChannelDimension` enum determines if channels correspond to rows or columns of the destination [ruy/mul_params.h:31-36](), [ruy/mul_params.h:125-150]().

### Clamping and Bias
*   **Bias**: A vector of `AccumScalar` added to the result before scaling and clamping [ruy/mul_params.h:103-105]().
*   **Clamp**: `clamp_min` and `clamp_max` define the activation range (e.g., for ReLU6) [ruy/mul_params.h:151-155]().

**Natural Language to Code Entity Mapping: MulParams Structure**
```mermaid
graph LR
    subgraph MulParams["ruy::MulParams<AccumScalar, DstScalar>"]
        B["bias: const AccumScalar*"]
        C["clamp_min/max: DstScalar"]
        subgraph Scaling["Quantization Scaling"]
            PT["Per-Tensor: multiplier_fixedpoint/exponent"]
            PC["Per-Channel: multiplier_fixedpoint/exponent_perchannel"]
        end
    end
    Scaling -- "applied by" --> AM["ruy::ApplyMultiplier<br/>(ruy/apply_multiplier.h)"]
```
Sources: [ruy/mul_params.h:15-160](), [ruy/apply_multiplier.h:1-30]()

---

## Execution Context: ruy::Context

`ruy::Context` manages runtime resources and state. It follows a Pimpl-like pattern where `ruy::Context` is the public interface and `ruy::CtxImpl` (derived from `ruy::Ctx`) holds the actual data [ruy/ctx.h:37-43](), [ruy/ctx_impl.h:57-83]().

### Threading and Performance
*   **Thread Pool**: Manages worker threads for parallel execution. Ruy defaults to 1 thread; multi-threading is opt-in via `set_max_num_threads` [ruy/context.h:68-73]().
*   **NumThreadsStrategy**: Controls how ruy decides the number of threads for a specific `Mul` call [ruy/context.h:75-77]().
*   **Performance Advisory**: A bitmask of hints (e.g., `kFastPathNotTaken`) that the user can query after a `Mul` call to diagnose performance issues [ruy/context.h:79-81]().

### Hardware Path Selection
The context tracks which hardware paths are enabled at runtime. It performs auto-detection using `cpuinfo` on the first call, but users can override this via `set_runtime_enabled_paths` [ruy/ctx.cc:150-173](), [ruy/context.h:96-99]().

| Method | Description |
| :--- | :--- |
| `last_used_path()` | Returns the `ruy::Path` used by the most recent `Mul` call [ruy/context.h:45](). |
| `set_explicit_tuning()` | Overrides auto-detection for in-order vs out-of-order CPU tuning [ruy/context.h:51-52](). |
| `ClearPrepackedCache()` | Flushes the internal cache of packed matrices [ruy/context.h:83-85](). |

Sources: [ruy/context.h:16-112](), [ruy/ctx.h:16-90](), [ruy/ctx.cc:35-79](), [ruy/ctx_impl.h:39-86]()

---

## The ruy::Path Enum

`ruy::Path` is a bitmask representing specific hardware instruction sets and kernel implementations.

| Path Value | Architecture | Description |
| :--- | :--- | :--- |
| `kStandardCpp` | All | Portable C++ implementation [ruy/path.h](). |
| `kNeon` | ARM | Standard NEON SIMD [ruy/ctx.cc:118](). |
| `kNeonDotprod` | ARM | NEON with Dot Product instructions [ruy/ctx.cc:125](). |
| `kAvx2Fma` | x86 | AVX2 with Fused Multiply-Add [ruy/ctx.cc:131](). |
| `kAvx512` | x86 | AVX-512 instructions [ruy/ctx.cc:133](). |

Sources: [ruy/path.h:1-50](), [ruy/ctx.cc:94-146]()

---

# Page: Front-End: Parameter Validation & TrMulParams Creation

# Front-End: Parameter Validation & TrMulParams Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/apply_multiplier.h](ruy/apply_multiplier.h)
- [ruy/create_trmul_params.h](ruy/create_trmul_params.h)
- [ruy/frontend.cc](ruy/frontend.cc)
- [ruy/frontend.h](ruy/frontend.h)
- [ruy/kernel.h](ruy/kernel.h)
- [ruy/kernel_common.h](ruy/kernel_common.h)
- [ruy/prepare_packed_matrices.cc](ruy/prepare_packed_matrices.cc)
- [ruy/prepare_packed_matrices.h](ruy/prepare_packed_matrices.h)
- [ruy/ruy.h](ruy/ruy.h)
- [ruy/side_pair.h](ruy/side_pair.h)
- [ruy/trmul.cc](ruy/trmul.cc)
- [ruy/trmul.h](ruy/trmul.h)
- [ruy/trmul_params.h](ruy/trmul_params.h)
- [ruy/validate.h](ruy/validate.h)

</details>



The front-end is the entry point of the ruy pipeline. Its primary responsibility is to transform a high-level `ruy::Mul` call into a type-erased `TrMulParams` structure that the middle-end and back-end can process without needing the original template types. This involves validating input dimensions and zero-points, transposing the Left-Hand Side (LHS) matrix to convert the operation from a Matrix Multiplication (`Mul`) to a Transposed Matrix Multiplication (`TrMul`), and selecting the optimal hardware execution path.

## Overview of the Front-End Flow

The front-end logic is primarily contained within `ruy/frontend.h` and is orchestrated by the `MulFrontEnd` function. The process is split into two halves:

1.  **Templatized Phase**: Handles validation and the creation of `TrMulParams`. This phase must be templatized to access the specific `Scalar` types of the input matrices [ruy/frontend.h:45-71]().
2.  **Type-Erased Phase**: Handles buffer allocation, pre-packing cache lookups, and the transition to the middle-end (`TrMul`) [ruy/frontend.cc:25-35]().

### Data Flow: From Mul to TrMul

The following diagram illustrates how the user's `Matrix` objects and `MulParams` are transformed into the internal `TrMulParams` structure.

**Diagram: Front-End Data Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMatrix["User Matrices (LHS, RHS, DST)"]
        UserParams["User MulParams"]
    end

    subgraph "Code Entity Space: ruy/frontend.h"
        MulFrontEnd["MulFrontEnd&lt;CompiledPaths&gt;"]
        Validate["Validate()"]
        Transpose["Transpose(lhs)"]
        CreateTrMulParams["CreateTrMulParams&lt;CompiledPaths&gt;"]
    end

    subgraph "Code Entity Space: ruy/trmul_params.h"
        TrMulParams["struct TrMulParams"]
    end

    UserMatrix --> MulFrontEnd
    UserParams --> MulFrontEnd
    MulFrontEnd --> Validate
    Validate -- "Checks Dimensions/ZeroPoints" --> Transpose
    Transpose -- "LHS Rows becomes Cols" --> CreateTrMulParams
    CreateTrMulParams -- "Type Erasure" --> TrMulParams
```
Sources: [ruy/frontend.h:39-95](), [ruy/trmul_params.h:61-90](), [ruy/validate.h:79-84]()

## Parameter Validation

Before any computation or memory allocation occurs, ruy performs strict validation on the input matrices. This is handled by `Validate` in `ruy/validate.h`.

*   **Dimension Consistency**: Ensures that matrix dimensions are compatible for multiplication.
*   **Zero-Point Validation**: 
    *   Floating-point types must have a zero-point of `0` [ruy/validate.h:34-38]().
    *   16-bit integer types must be symmetric (zero-point of `0`) [ruy/validate.h:51-57]().
    *   For 8-bit types, it prevents a specific "bad case" where both LHS and RHS zero-points are at their minimum representable value (e.g., -128), which could cause overflow in certain NEON SIMD optimizations [ruy/validate.h:70-74]().

Sources: [ruy/validate.h:1-87]()

## TrMulParams Creation & Type Erasure

The core of the front-end is `CreateTrMulParams`. This function populates the `TrMulParams` struct, which serves as the "contract" between the front-end and the rest of the library.

### Key Components of TrMulParams
| Field | Purpose |
| :--- | :--- |
| `path` | The selected hardware execution path (e.g., `kNeon`, `kAvx2Fma`) [ruy/trmul_params.h:74](). |
| `run_pack` | Function pointers to the packing routines for LHS and RHS [ruy/trmul_params.h:77](). |
| `run_kernel` | Function pointer to the architecture-specific inner loop [ruy/trmul_params.h:78](). |
| `src`/`dst` | Type-erased `EMat` wrappers for the source and destination matrices [ruy/trmul_params.h:81-82](). |
| `mul_params_bytes` | A `char` buffer storing the original `MulParams` (bias, clamp, etc.) [ruy/trmul_params.h:89](). |

### Path Selection and Dispatch
Ruy uses a recursive template search (`PathSearchCountdown`) to match the runtime-detected hardware path with the set of `CompiledPaths` provided at compile-time [ruy/create_trmul_params.h:152-166](). Once a match is found, `PopulateTrMulParams` is called to set the function pointers.

**Diagram: Dispatch to Kernel and Pack Functions**
```mermaid
graph LR
    subgraph "ruy/create_trmul_params.h"
        Populate["PopulateTrMulParams&lt;ThePath&gt;"]
    end

    subgraph "Back-End Implementations"
        RunPack["RunPack&lt;ThePath, ...&gt;"]
        RunKernel["RunKernel&lt;Kernel&lt;ThePath, ...&gt;&gt;::Run"]
    end

    subgraph "ruy/trmul_params.h"
        TrMulParams["TrMulParams"]
    end

    Populate --> RunPack
    Populate --> RunKernel
    RunPack -- "Stored as ptr" --> TrMulParams
    RunKernel -- "Stored as ptr" --> TrMulParams
```
Sources: [ruy/create_trmul_params.h:120-144](), [ruy/trmul_params.h:29-33](), [ruy/kernel.h:56-70]()

## Preparation of Packed Matrices

Once `TrMulParams` is created, the code enters `MulFrontEndFromTrMulParams`. This calls `PreparePackedMatrices`, which manages the memory for the packed versions of the LHS and RHS matrices.

1.  **Caching Logic**: Based on the `CachePolicy` and the matrix dimensions (e.g., if one side is a vector), ruy decides whether to cache the packed matrix in the `PrepackedCache` [ruy/prepare_packed_matrices.cc:38-66]().
2.  **Allocation**: If not using the cache, ruy uses the `Context` allocator to provide temporary buffers for the packed data and the "sums" (used for quantized compensation) [ruy/prepare_packed_matrices.cc:87-93]().
3.  **Alignment**: Allocations use `AllocateBytesAvoidingAliasingWith` to minimize cache aliasing between the source and packed buffers [ruy/prepare_packed_matrices.cc:88-89]().

Sources: [ruy/prepare_packed_matrices.cc:70-95](), [ruy/frontend.cc:25-35]()

---

# Page: Middle-End: TrMul Scheduling & Block Map

# Middle-End: TrMul Scheduling & Block Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/BUILD](example/BUILD)
- [example/README.md](example/README.md)
- [example/example.cc](example/example.cc)
- [example/parametrized_example.cc](example/parametrized_example.cc)
- [ruy/block_map.cc](ruy/block_map.cc)
- [ruy/block_map.h](ruy/block_map.h)
- [ruy/blocking_counter.cc](ruy/blocking_counter.cc)
- [ruy/blocking_counter.h](ruy/blocking_counter.h)
- [ruy/denormal.cc](ruy/denormal.cc)
- [ruy/denormal.h](ruy/denormal.h)
- [ruy/pmu.cc](ruy/pmu.cc)
- [ruy/pmu.h](ruy/pmu.h)
- [ruy/prepare_packed_matrices.cc](ruy/prepare_packed_matrices.cc)
- [ruy/profiler/BUILD](ruy/profiler/BUILD)
- [ruy/ruy_test.bzl](ruy/ruy_test.bzl)
- [ruy/side_pair.h](ruy/side_pair.h)
- [ruy/thread_pool.cc](ruy/thread_pool.cc)
- [ruy/thread_pool.h](ruy/thread_pool.h)
- [ruy/time.h](ruy/time.h)
- [ruy/trace.h](ruy/trace.h)
- [ruy/trmul.cc](ruy/trmul.cc)
- [ruy/wait.cc](ruy/wait.cc)
- [ruy/wait.h](ruy/wait.h)

</details>



The middle-end of ruy is responsible for orchestrating the execution of a matrix multiplication across multiple threads. It transforms the logical operation defined by the front-end into a set of parallelizable work units. This involves calculating a tiling strategy (the **BlockMap**), managing a cooperative work-stealing loop (**TrMulTask**), and ensuring that data is packed exactly once before being consumed by the computational kernels.

## The TrMul Entry Point

The `TrMul` function is the primary entry point for the middle-end. It receives `TrMulParams` from the front-end and coordinates the high-level execution flow:

1.  **Packing Preparation**: It calls `PreparePackedMatrices` to allocate memory for packed buffers or retrieve them from the `PrepackedCache` [ruy/prepare_packed_matrices.cc:70-95]().
2.  **Scheduling**: it creates a `BlockMap` to define how the output matrix is tiled [ruy/trmul.cc:1233-1240]().
3.  **Thread Dispatch**: It calculates the number of threads to use and dispatches `TrMulTask` instances to the `ThreadPool` [ruy/trmul.cc:1242-1270]().

### Data Flow: Front-End to Middle-End

```mermaid
graph TD
    subgraph "Front-End"
        A["ruy::Mul"] --> B["CreateTrMulParams"]
    end
    subgraph "Middle-End (trmul.cc)"
        B --> C["PreparePackedMatrices"]
        C --> D["MakeBlockMap"]
        D --> E["ThreadPool::Execute<TrMulTask>"]
    end
    subgraph "Back-End"
        E --> F["RunPack"]
        E --> G["RunKernel"]
    end
```
Sources: [ruy/trmul.cc:1210-1280](), [ruy/prepare_packed_matrices.cc:70-95]()

## BlockMap: Tiling and Traversal

The `BlockMap` structure defines how the destination matrix is divided into "blocks" (tiles) for parallel execution. Tiling is critical for cache locality, ensuring that the working set of a single block fits into the CPU's local caches.

### Tiling Logic
The `MakeBlockMap` function determines the optimal block size based on the matrix dimensions and the hardware's cache parameters [ruy/block_map.cc:133-155](). It calculates:
*   **Rectangularness**: Adjusts the tiling to account for high aspect ratio matrices (e.g., GEMV) [ruy/block_map.cc:172-184]().
*   **Kernel Amortization**: Ensures blocks are large enough to keep the back-end kernels efficient [ruy/block_map.cc:178-183]().

### Traversal Orders
Ruy supports several traversal orders to maximize cache reuse across blocks. The choice is determined by the `GetTraversalOrder` function [ruy/block_map.cc:133-155]().

| Order | Implementation | Use Case |
| :--- | :--- | :--- |
| **Linear** | `DecodeTraversalLinear` | Small matrices where working set fits in cache [ruy/block_map.cc:38-42](). |
| **Fractal Z** | `DecodeTraversalFractalZ` | General-purpose cache-oblivious tiling [ruy/block_map.cc:44-57](). |
| **Fractal U** | `DecodeTraversalFractalU` | Variation of Z-order for specific cache layouts [ruy/block_map.cc:59-64](). |
| **Fractal Hilbert** | `DecodeTraversalFractalHilbert` | Maximizes locality; used when working set exceeds LLC [ruy/block_map.cc:70-89](). |

Sources: [ruy/block_map.cc:38-129](), [ruy/block_map.h:23-60]()

## TrMulTask: The Work-Stealing Loop

`TrMulTask` is the implementation of the `ruy::Task` interface that runs on each thread [ruy/trmul.cc:59-75](). Unlike a simple static partitioning, `TrMulTask` uses an atomic counter to implement a global work-stealing loop.

### Execution Lifecycle
1.  **Local Setup**: Each thread allocates a local `bool` array (`local_already_packed_`) to track which blocks it has already packed [ruy/trmul.cc:81-88]().
2.  **The Loop**: Threads compete to increment an `atomic_block_id`. The resulting ID is mapped to matrix coordinates using `GetBlockByIndex` [ruy/trmul.cc:95-116]().
3.  **Cooperative Packing**: Before running a kernel on a block, the thread ensures the required LHS and RHS tiles are packed.
4.  **Kernel Execution**: Once packing is guaranteed, the thread calls `params_->RunKernel` [ruy/trmul.cc:112]().

### Packing Status Tracking
To prevent redundant work, ruy uses an array of `std::atomic<PackingStatus>` for each side (LHS/RHS).

```mermaid
stateDiagram-v2
    [*] --> kNotStarted: Initial State
    kNotStarted --> kInProgress: compare_exchange_strong
    kInProgress --> kFinished: Packing Complete
    kInProgress --> kInProgress: Other thread waits
    kFinished --> [*]: Ready for Kernel
```

`PackingStatus` values [ruy/trmul.cc:52-56]():
*   `kNotStarted`: No thread has claimed this tile.
*   `kInProgress`: A thread is currently packing this tile. Other threads needing this tile will either wait or look for other work [ruy/trmul.cc:126-160]().
*   `kFinished`: The tile is ready for use by any kernel.

Sources: [ruy/trmul.cc:50-120](), [ruy/trmul.cc:126-160]()

## Threading and Synchronization

Ruy's `ThreadPool` uses a 1:1 mapping of `Task` to threads for a single `Execute` call [ruy/thread_pool.h:55-71]().

### Interaction with BlockingCounter
The main thread uses a `BlockingCounter` to wait for all worker threads to complete their `TrMulTask` [ruy/thread_pool.cc:69-85](). Worker threads signal completion by calling `DecrementCount()` [ruy/thread_pool.cc:85]().

### Denormal Handling
To ensure performance consistency in floating-point math, each worker thread instantiates `ScopedSuppressDenormals` at the start of its loop [ruy/thread_pool.cc:146](). This sets the CPU's CSR (Control/Status Register) to "Flush-to-Zero" and "Denormals-are-Zero" modes [ruy/denormal.cc:115-118]().

### System Mapping Diagram

This diagram bridges the scheduling concepts to the specific code entities in the `ruy` namespace.

```mermaid
graph LR
    subgraph "Scheduling Logic"
        TM["TrMul (trmul.cc)"] -- "owns" --> BM["BlockMap (block_map.h)"]
        TM -- "dispatches" --> TASK["TrMulTask (trmul.cc)"]
    end

    subgraph "Execution Logic"
        TASK -- "atomically fetches" --> ID["atomic_block_id"]
        TASK -- "calls" --> RK["TrMulParams::RunKernel"]
        TASK -- "calls" --> EP["EnsurePacked"]
        EP -- "updates" --> PS["PackingStatus (atomic)"]
    end

    subgraph "Concurrency"
        TP["ThreadPool (thread_pool.h)"] -- "manages" --> TH["Thread (thread_pool.cc)"]
        TH -- "executes" --> TASK
        BC["BlockingCounter"] -- "syncs" --> TM
    end
```
Sources: [ruy/trmul.cc:58-119](), [ruy/thread_pool.h:55-78](), [ruy/block_map.h:23-50]()

## Implementation Details: `EnsurePacked`

The `EnsurePacked` function is the most complex part of the middle-end [ruy/trmul.cc:200-240](). It implements the following logic:
1.  **Check Local Cache**: First check the thread-local `local_already_packed_` bitset. If true, the tile is definitely ready [ruy/trmul.cc:130]().
2.  **Try Pack**: If not in local cache, attempt to transition the global `PackingStatus` from `kNotStarted` to `kInProgress` using `compare_exchange_strong` [ruy/trmul.cc:131-160]().
3.  **Execute Pack**: If the transition succeeds, the thread executes `params_->RunPack` and then sets the status to `kFinished` [ruy/trmul.cc:220-235]().
4.  **Wait/Work-Steal**: If the status is `kInProgress` (another thread is packing), the current thread does not simply block. It attempts to find other tiles it can pack for its *future* needs to hide latency [ruy/trmul.cc:250-280]().

Sources: [ruy/trmul.cc:126-280](), [ruy/side_pair.h:26-31]()

---

# Page: Context & Runtime State Management

# Context & Runtime State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/context.cc](ruy/context.cc)
- [ruy/context.h](ruy/context.h)
- [ruy/context_test.cc](ruy/context_test.cc)
- [ruy/cpuinfo.cc](ruy/cpuinfo.cc)
- [ruy/cpuinfo.h](ruy/cpuinfo.h)
- [ruy/ctx.cc](ruy/ctx.cc)
- [ruy/ctx.h](ruy/ctx.h)
- [ruy/ctx_impl.h](ruy/ctx_impl.h)
- [ruy/ctx_test.cc](ruy/ctx_test.cc)
- [ruy/gtest_wrapper.h](ruy/gtest_wrapper.h)
- [ruy/have_built_path_for_avx.cc](ruy/have_built_path_for_avx.cc)
- [ruy/profiler/instrumentation.h](ruy/profiler/instrumentation.h)
- [ruy/strategy_controls.h](ruy/strategy_controls.h)
- [ruy/tune.cc](ruy/tune.cc)
- [ruy/tune.h](ruy/tune.h)
- [ruy/tune_test.cc](ruy/tune_test.cc)
- [third_party/BUILD](third_party/BUILD)

</details>



Ruy manages its runtime state through a layered architecture that separates the user-facing API from internal implementation details. This system handles hardware feature detection, code path selection, multi-threading strategies, and per-thread resource allocation (such as bump-pointer allocators and microarchitecture tuning resolvers).

## Context Architecture (Pimpl Layering)

Ruy uses a variant of the "pimpl" (pointer to implementation) idiom to manage state while keeping public headers lightweight. The state is distributed across three primary classes:

1.  **`ruy::Context`**: The public, user-facing class defined in `ruy/context.h`. it contains a pointer to the internal implementation. [ruy/context.h:38-112]()
2.  **`ruy::Ctx`**: The internal interface class used by most of Ruy's code. It provides the functional API for internal components but does not define data members. [ruy/ctx.h:44-90]()
3.  **`ruy::CtxImpl`**: The actual implementation class that inherits from `ruy::Ctx` and contains all data members (e.g., `ThreadPool`, `CpuInfo`, `PrepackedCache`). [ruy/ctx_impl.h:57-82]()

### Context Entity Relationship
The following diagram illustrates how the public `Context` maps to the internal `CtxImpl` and its managed resources.

```mermaid
graph TD
    subgraph "Public API Space"
        Context["class Context"]
    end

    subgraph "Internal Code Space (Ctx / CtxImpl)"
        CtxImpl["class CtxImpl : public Ctx"]
        ThreadPool["class ThreadPool"]
        CpuInfo["class CpuInfo"]
        PrepackedCache["class PrepackedCache"]
        TSR["struct ThreadSpecificResource"]
        
        CtxImpl --> ThreadPool
        CtxImpl --> CpuInfo
        CtxImpl --> PrepackedCache
        CtxImpl --> TSR
    end

    Context -- "impl_ pointer" --> CtxImpl
    TSR -- "contains" --> Allocator["class Allocator"]
    TSR -- "contains" --> TuningResolver["class TuningResolver"]
```
Sources: [ruy/context.h:102-102](), [ruy/ctx.h:44-44](), [ruy/ctx_impl.h:39-82]()

## Path Selection Logic

Ruy selects the optimal execution path (SIMD instruction set) by intersecting three sets of information:
1.  **Compiled Paths**: The set of paths enabled at compile-time via macros (e.g., `RUY_PLATFORM_AVX2`).
2.  **Runtime Detection**: Hardware features detected at runtime via the `cpuinfo` library. [ruy/cpuinfo.cc:109-132]()
3.  **Environment Overrides**: User-defined overrides via the `RUY_PATHS` environment variable (hex bitfield). [ruy/ctx.cc:82-88]()

The final path is determined in `Ctx::SelectPath` using `GetMostSignificantPath`. [ruy/ctx.cc:175-178]()

### Path Detection Flow
```mermaid
sequenceDiagram
    participant M as ruy::Mul
    participant C as Ctx::GetRuntimeEnabledPaths
    participant E as EnvVar (RUY_PATHS)
    participant D as DetectRuntimeSupportedPaths
    participant CI as CpuInfo

    M->>C: Request Enabled Paths
    alt paths already cached
        C-->>M: Return cached Path bitfield
    else RUY_PATHS env var set
        C->>E: getenv("RUY_PATHS")
        E-->>C: Return hex bitfield
    else Default Detection
        C->>D: Detect hardware
        D->>CI: NeonDotprod() / Avx2Fma() / etc.
        CI-->>D: Feature Support (bool)
        D-->>C: Path bitfield
    end
    C-->>M: Return final bitfield
```
Sources: [ruy/ctx.cc:150-173](), [ruy/cpuinfo.cc:109-132](), [ruy/ctx.cc:94-146]()

## Per-Thread Resource Management

To minimize contention in multi-threaded execution, `CtxImpl` maintains a vector of `ThreadSpecificResource` objects. [ruy/ctx_impl.h:79-81]()

### ThreadSpecificResource
Each worker thread (and the main thread) has its own:
*   **`ruy::Allocator`**: A local bump-pointer allocator used for temporary buffers during packing. This avoids global heap contention. [ruy/ctx_impl.h:45-45]()
*   **`ruy::TuningResolver`**: Manages microarchitecture-specific tuning (e.g., `kA55ish` vs `kGeneric`). Since mobile CPUs often have heterogeneous cores (big.LITTLE), tuning is resolved per-thread. [ruy/ctx_impl.h:43-43]()

The context ensures these resources are allocated via `Ctx::EnsureThreadSpecificResources(int thread_count)`. [ruy/ctx.cc:180-186]()

Sources: [ruy/ctx_impl.h:39-46](), [ruy/ctx.cc:180-186]()

## Tuning and CPU Detection

Tuning is distinct from the "Path" system. While a Path dictates the data layout and instruction set, a **Tuning** is a micro-optimization within a path (e.g., specific loop unrolling or load sizes). [ruy/tune.h:18-25]()

| Tuning Value | Description |
| :--- | :--- |
| `kAuto` | Default. Triggers auto-detection via `TuningResolver`. |
| `kGeneric` | Optimized for out-of-order cores. |
| `kA55ish` | Optimized for in-order cores (Cortex-A53, A55). Focuses on 64-bit loads to maximize dual-issuing. |
| `kX1` | Optimized for Cortex-X1; avoids manual unrolling in dotprod kernels. |

The `TuningResolver` caches the resolved tuning for a short duration (`expiry_duration_`) to avoid the overhead of repeated CPU ID queries. [ruy/tune.h:115-118]()

Sources: [ruy/tune.h:52-79](), [ruy/tune.h:90-119](), [ruy/cpuinfo.cc:134-167]()

## Strategy Controls & Performance Advisory

The context also manages high-level execution strategies:

### NumThreadsStrategy
Controls how Ruy decides the number of threads for a given operation:
*   `kDefault`: Standard heuristic based on problem size.
*   `kForceMaxNumThreads`: Forces the use of all available threads in the pool regardless of task size. [ruy/context_test.cc:37-41]()

### PerformanceAdvisory
A bitfield updated by `ruy::Mul` to communicate performance bottlenecks back to the user. [ruy/ctx.cc:52-59]()
*   `kNone`: No issues detected.
*   The advisories are reset at the start of every `ruy::Mul` call via `clear_performance_advisories()`. [ruy/ctx.cc:49-51]()

Sources: [ruy/ctx.h:54-58](), [ruy/context.h:72-81](), [ruy/strategy_controls.h]()

---

# Page: Path System & Hardware Detection

# Path System & Hardware Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/build_defs.bzl](ruy/build_defs.bzl)
- [ruy/build_defs.oss.bzl](ruy/build_defs.oss.bzl)
- [ruy/cpuinfo.cc](ruy/cpuinfo.cc)
- [ruy/cpuinfo.h](ruy/cpuinfo.h)
- [ruy/have_built_path_for.h](ruy/have_built_path_for.h)
- [ruy/have_built_path_for_avx.cc](ruy/have_built_path_for_avx.cc)
- [ruy/path.h](ruy/path.h)
- [ruy/platform.h](ruy/platform.h)
- [ruy/profiler/instrumentation.h](ruy/profiler/instrumentation.h)
- [ruy/tune.cc](ruy/tune.cc)
- [ruy/tune.h](ruy/tune.h)
- [ruy/tune_test.cc](ruy/tune_test.cc)

</details>



Ruy uses a sophisticated multi-tiered system to abstract hardware capabilities, allowing a single binary to target multiple instruction set architectures (ISAs) efficiently. This is centered around the `ruy::Path` enum, which represents specific SIMD implementations (e.g., NEON, AVX-512).

The system ensures **ODR-safety** (One Definition Rule) by using template dispatch. Instead of compiling different files with different global compiler flags, ruy defines paths as template parameters. This allows code for multiple ISAs to coexist in the same binary without symbol collisions or undefined behavior [ruy/path.h:47-54]().

### Hardware Abstraction: The Path Enum

The `ruy::Path` enum is a bitmask where each bit represents a specific hardware implementation path [ruy/path.h:55-90]().

| Path | Description | Platform |
| :--- | :--- | :--- |
| `kStandardCpp` | Portable, non-SIMD fallback implementation. | All |
| `kNeon` | Standard ARM NEON (32-bit and 64-bit). | ARM |
| `kNeonDotprod` | ARM NEON with `dotprod` instructions. | ARM |
| `kAvx` | x86 Advanced Vector Extensions. | x86 |
| `kAvx2Fma` | x86 AVX2 with Fused Multiply-Add. | x86 |
| `kAvx512` | x86 AVX-512 (F, VL, CD, BW, DQ). | x86 |

For details on specific values and platform macros, see [Path Enum, Platform Macros & Build Flags](#3.1).

### The Detection Pipeline

Ruy combines compile-time detection (via preprocessor macros) with runtime detection (via the `cpuinfo` library) to select the best possible execution path.

**Path Resolution Logic:**
1.  **Compile-time:** Macros in `ruy/platform.h` detect the host architecture and compiler capabilities [ruy/platform.h:52-81]().
2.  **Runtime:** The `ruy::CpuInfo` class queries the hardware for specific features like `NeonDotprod` or `Avx512` [ruy/cpuinfo.cc:109-128]().
3.  **Dispatch:** Ruy selects the "most significant" path that is both compiled into the binary and supported by the current CPU [ruy/path.h:115-117]().

#### System Entity Mapping: Hardware to Code
The following diagram shows how high-level hardware features map to internal ruy entities.

**Hardware Feature to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Hardware Features"
        HW_NEON["ARM NEON"]
        HW_DOT["Dot Product"]
        HW_AVX512["AVX-512"]
    end

    subgraph "ruy/platform.h (Compile-Time)"
        M_NEON["RUY_PLATFORM_NEON"]
        M_ARM64["RUY_PLATFORM_ARM_64"]
        M_X86["RUY_PLATFORM_X86"]
    end

    subgraph "ruy/path.h (Logic)"
        P_NEON["Path::kNeon"]
        P_DOT["Path::kNeonDotprod"]
        P_AVX512["Path::kAvx512"]
    end

    HW_NEON --> M_NEON
    M_NEON --> P_NEON
    HW_DOT --> P_DOT
    HW_AVX512 --> M_X86
    M_X86 --> P_AVX512
```
**Sources:** [ruy/platform.h:87-100](), [ruy/path.h:71-89]()

### Microarchitecture Tuning

Beyond the ISA-level `Path`, ruy implements "Tuning" to optimize for specific microarchitectural behaviors (e.g., in-order vs. out-of-order execution). Unlike `Path`, which changes data layouts, `Tuning` provides drop-in assembly variations that share the same layout [ruy/tune.h:18-25]().

*   **`kA55ish`**: Optimized for in-order cores like Cortex-A53 and A55 [ruy/tune.h:60-72]().
*   **`kX1`**: Optimized for high-performance Cortex-X1 cores [ruy/tune.h:73-78]().
*   **`kGeneric`**: Default for out-of-order cores [ruy/tune.h:57-59]().

For details on runtime detection and tuning, see [CPU Detection: cpuinfo, Tuning & TuningResolver](#3.2).

### Runtime Detection Architecture
This diagram illustrates the relationship between the `CpuInfo` wrapper and the external `cpuinfo` library.

**Runtime Detection Flow**
```mermaid
sequenceDiagram
    participant Ctx as ruy::Context
    participant TR as ruy::TuningResolver
    participant CI as ruy::CpuInfo
    participant Lib as cpuinfo library

    Ctx->>TR: Resolve(cpuinfo)
    TR->>CI: CurrentCpuIsA55ish()
    CI->>CI: EnsureInitialized()
    CI->>Lib: cpuinfo_initialize()
    CI->>Lib: cpuinfo_get_uarch()
    Lib-->>CI: cpuinfo_uarch_cortex_a55
    CI-->>TR: true
    TR-->>Ctx: Tuning::kA55ish
```
**Sources:** [ruy/tune.cc:25-33](), [ruy/cpuinfo.cc:134-152](), [ruy/cpuinfo.h:24-58]()

### Summary of Child Pages

#### [Path Enum, Platform Macros & Build Flags](#3.1)
Covers the `ruy::Path` bitmask, architecture-specific constants (`kDefaultArchPaths`), and the `RUY_PLATFORM_*` macros used to gate SIMD code. Explains how Bazel/CMake flags interact with these macros.

#### [CPU Detection: cpuinfo, Tuning & TuningResolver](#3.2)
Deep dive into runtime feature detection. Explains how `ruy::CpuInfo` caches results, how `TuningResolver` handles time-based cache expiry (250ms) for core-migration scenarios, and how `CpuCacheParams` are used for tiling decisions.

**Sources:**
- [ruy/path.h:26-54]() (Design philosophy)
- [ruy/platform.h:16-162]() (Platform macros)
- [ruy/cpuinfo.h:21-61]() (CpuInfo class)
- [ruy/tune.h:52-79]() (Tuning enum)
- [ruy/tune.cc:38-50]() (TuningResolver logic)

---

# Page: Path Enum, Platform Macros & Build Flags

# Path Enum, Platform Macros & Build Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/build_defs.bzl](ruy/build_defs.bzl)
- [ruy/build_defs.oss.bzl](ruy/build_defs.oss.bzl)
- [ruy/have_built_path_for.h](ruy/have_built_path_for.h)
- [ruy/have_built_path_for_avx2_fma.cc](ruy/have_built_path_for_avx2_fma.cc)
- [ruy/have_built_path_for_avx512.cc](ruy/have_built_path_for_avx512.cc)
- [ruy/path.h](ruy/path.h)
- [ruy/platform.h](ruy/platform.h)

</details>



This page provides a detailed reference for ruy's hardware abstraction layer. Ruy uses a combination of compile-time preprocessor macros and a runtime `Path` enumeration to manage SIMD instruction set dispatch. This system ensures that ruy can support multiple architectures (ARM, x86) and multiple instruction set extensions (NEON, AVX-512, etc.) within the same binary while remaining compliant with the C++ One Definition Rule (ODR).

## Platform Detection Macros

Ruy defines a set of `RUY_PLATFORM_*` macros in [ruy/platform.h]() to detect the target architecture, operating system, and compiler capabilities. These macros are mutually exclusive for primary architectures.

### Architecture Detection
| Macro | Description | Implementation |
| :--- | :--- | :--- |
| `RUY_PLATFORM_X86` | Targets x86 or x86_64 architectures. | [ruy/platform.h:57-63]() |
| `RUY_PLATFORM_ARM_32` | Targets 32-bit ARM (AArch32). | [ruy/platform.h:66-70]() |
| `RUY_PLATFORM_ARM_64` | Targets 64-bit ARM (AArch64). | [ruy/platform.h:73-77]() |
| `RUY_PLATFORM_ARM` | Logic OR of `ARM_32` and `ARM_64`. | [ruy/platform.h:80-80]() |

### Feature Detection
Ruy also detects specific SIMD extensions. These are often gated by `RUY_PLATFORM_X86_ENHANCEMENTS`, which ensures the compiler and toolchain (e.g., Android NDK version, Clang/GCC version) are modern enough to support the required intrinsics [ruy/platform.h:103-130]().

*   **ARM NEON**: Enabled via `RUY_PLATFORM_NEON` if `__ARM_NEON` is defined and the platform is not x86 (to avoid emulation layers) [ruy/platform.h:87-91]().
*   **x86 SIMD**:
    *   `RUY_PLATFORM_AVX`: Requires `__AVX__` [ruy/platform.h:149-153]().
    *   `RUY_PLATFORM_AVX2_FMA`: Requires `__AVX2__` and (`__FMA__` or MSVC) [ruy/platform.h:142-147]().
    *   `RUY_PLATFORM_AVX512`: Requires `__AVX512F__`, `DQ`, `CD`, `BW`, and `VL` [ruy/platform.h:134-140]().

### Platform to Macro Mapping
The following diagram illustrates how system-level preprocessor symbols are mapped to `RUY_PLATFORM` entities.

**Diagram: Platform Macro Mapping**
```mermaid
graph TD
    subgraph "System Preprocessor Space"
        A1["__aarch64__"]
        A2["__arm__"]
        X1["__x86_64__"]
        X2["_M_X64"]
        S1["__AVX512F__"]
        S2["__AVX2__"]
    end

    subgraph "Code Entity Space (ruy/platform.h)"
        M1["RUY_PLATFORM_ARM_64"]
        M2["RUY_PLATFORM_ARM_32"]
        M3["RUY_PLATFORM_X86"]
        M4["RUY_PLATFORM_AVX512"]
        M5["RUY_PLATFORM_AVX2_FMA"]
    end

    A1 --> M1
    A2 --> M2
    X1 --> M3
    X2 --> M3
    S1 --> M4
    S2 --> M5
    M1 --> M_ARM["RUY_PLATFORM_ARM"]
    M2 --> M_ARM
```
Sources: [ruy/platform.h:57-153]()

---

## The Path Enum

The `ruy::Path` enum represents a specific hardware implementation path. It is defined as a bitmask, allowing multiple paths to be combined into a "set of paths" [ruy/path.h:55-90]().

### Path Values
*   `kStandardCpp`: The portable fallback implementation [ruy/path.h:62]().
*   `kNeon`: Standard ARM NEON [ruy/path.h:73]().
*   `kNeonDotprod`: ARM NEON with dot-product instructions [ruy/path.h:76]().
*   `kAvx`, `kAvx2Fma`, `kAvx512`: x86 SIMD tiers [ruy/path.h:82-88]().

### Path Aggregates
Ruy defines standard sets of paths to simplify dispatch:
*   `kNonArchPaths`: Contains only `kStandardCpp` [ruy/path.h:127]().
*   `kDefaultArchPaths`: The recommended SIMD paths for the current architecture (e.g., `kAvx | kAvx2Fma | kAvx512` on x86) [ruy/path.h:144-156]().
*   `kDefaultPaths`: The union of `kNonArchPaths` and `kDefaultArchPaths` [ruy/path.h:173]().

### Utility Functions
*   **`GetMostSignificantPath(path_mask)`**: Returns the highest-performance single path within a bitmask by finding the most significant bit set [ruy/path.h:115-117]().
*   **Bitwise Operators**: `Path` supports `|`, `&`, `^`, and `~` for mask manipulation [ruy/path.h:92-109]().

**Diagram: Path Dispatch Flow**
```mermaid
graph LR
    subgraph "User Input"
        U["ruy::Mul (Path template param)"]
    end

    subgraph "Logic (ruy/path.h)"
        P1["kDefaultPaths"]
        P2["kAllPaths"]
    end

    subgraph "Runtime Selection"
        G["GetMostSignificantPath"]
        H["Context::SelectPath"]
    end

    U --> P1
    P1 --> G
    G --> H
```
Sources: [ruy/path.h:115-117](), [ruy/path.h:173-176]()

---

## Build Flags (Bazel & CMAKE)

Ruy uses specific compiler flags to enable SIMD features for different paths. In Bazel, these are managed via `ruy_copts` and specialized functions in `ruy/build_defs.bzl`.

### Optimization and Warning Flags
*   **`ruy_copts()`**: Combines warnings, NEON flags, and optimization levels [ruy/build_defs.bzl:51-52]().
*   **Optimization**: Defaults to `-O3` unless `do_not_want_O3` is specified [ruy/build_defs.bzl:39-48]().
*   **Warnings**: Includes `-Wall`, `-Wextra`, and `-Wundef`. The latter is critical for catching typos in platform macros [ruy/build_defs.bzl:14-22]().

### SIMD-Specific Flags
| Function | Flags Added | Condition |
| :--- | :--- | :--- |
| `ruy_copts_avx()` | `-mavx` | x86_64 and not MSVC [ruy/build_defs.bzl:54-58]() |
| `ruy_copts_avx2_fma()` | `-mavx2`, `-mfma` | x86_64 and not MSVC [ruy/build_defs.bzl:60-64]() |
| `ruy_copts_avx512()` | `-mavx512f`, `-mavx512vl`, etc. | x86_64 and not MSVC [ruy/build_defs.bzl:66-73]() |

*Note: For AVX-512, ruy adds `$(STACK_FRAME_UNLIMITED)` to handle large stack frames (>50k) caused by register spillage in unoptimized builds [ruy/build_defs.bzl:67-71]().*

Sources: [ruy/build_defs.bzl:1-74]()

---

## Runtime Build Checks

Because ruy can be compiled with support for multiple paths, it provides runtime checks to verify which paths were actually included in the binary (based on the `RUY_OPT(ASM)` and platform macros at compile-time).

### `HaveBuiltPathFor*` Functions
These functions return `true` if the specific path's kernels and packing routines were compiled into the library.

*   `HaveBuiltPathForAvx()`
*   `HaveBuiltPathForAvx2Fma()`
*   `HaveBuiltPathForAvx512()`

These are declared in [ruy/have_built_path_for.h:23-27]() and implemented in individual `.cc` files (e.g., [ruy/have_built_path_for_avx2_fma.cc]()). They typically check if the corresponding `RUY_PLATFORM_*` macro and `RUY_OPT(ASM)` were active during compilation [ruy/have_built_path_for_avx2_fma.cc:24-32]().

Sources: [ruy/have_built_path_for.h:1-32](), [ruy/have_built_path_for_avx2_fma.cc:1-36](), [ruy/have_built_path_for_avx512.cc:1-36]()

---

# Page: CPU Detection: cpuinfo, Tuning & TuningResolver

# CPU Detection: cpuinfo, Tuning & TuningResolver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [ruy/cpuinfo.cc](ruy/cpuinfo.cc)
- [ruy/cpuinfo.h](ruy/cpuinfo.h)
- [ruy/have_built_path_for_avx.cc](ruy/have_built_path_for_avx.cc)
- [ruy/profiler/instrumentation.h](ruy/profiler/instrumentation.h)
- [ruy/tune.cc](ruy/tune.cc)
- [ruy/tune.h](ruy/tune.h)
- [ruy/tune_test.cc](ruy/tune_test.cc)
- [third_party/BUILD](third_party/BUILD)

</details>



Ruy employs a multi-layered approach to hardware detection. While the `Path` system (e.g., `kNeon`, `kAvx2Fma`) determines the high-level instruction set and data layout, **Tuning** identifies microarchitectural variations within those paths. This allows ruy to use specialized assembly kernels for specific CPU cores (like Cortex-A55) while falling back to generic implementations for others.

### 1. The `CpuInfo` Wrapper and `cpuinfo` Library

Ruy relies on the external `cpuinfo` library (located in `third_party/cpuinfo`) to query hardware capabilities at runtime [ .gitmodules:4-7](). The `ruy::CpuInfo` class wraps this library to provide a simplified interface for checking SIMD support and cache topologies [ruy/cpuinfo.h:24-58]().

#### Feature Detection
`CpuInfo` provides boolean checks for various instruction sets by calling underlying `cpuinfo_has_*` functions. These checks are used during the path resolution process:
*   **ARM**: `NeonDotprod()` [ruy/cpuinfo.cc:109-111]().
*   **x86**: `Sse42()`, `Avx()`, `Avx2Fma()`, `Avx512()`, and `AvxVnni()` [ruy/cpuinfo.cc:113-132]().

#### Cache Topology Detection
Ruy queries the CPU's cache hierarchy via `QueryCacheParams` to inform the `BlockMap` tiling strategy [ruy/cpuinfo.cc:42-93]().
*   It iterates through all processors and their L1D, L2, and L3 caches [ruy/cpuinfo.cc:47-54]().
*   It identifies the "local" cache (typically L1 or L2, private to a core) and the "last-level" cache (typically L3, shared among cores) [ruy/cpuinfo.cc:71-76]().
*   If detection fails or is running in a sandboxed environment (e.g., a browser renderer), it falls back to `MakeDummyCacheParams` (32KB local, 512KB LLC) [ruy/cpuinfo.cc:17-22]().

#### Entity Mapping: Hardware to Code
The following diagram illustrates how physical CPU features are mapped into the `ruy::CpuInfo` class.

**Hardware Feature to `ruy::CpuInfo` Mapping**
```mermaid
graph TD
    subgraph "Physical Hardware"
        A["ARM Cortex-A55/A53"]
        B["ARM Dot Product"]
        C["x86 AVX-512 Units"]
        D["L1/L2/L3 Caches"]
    end

    subgraph "ruy::CpuInfo"
        A1["CurrentCpuIsA55ish()"]
        B1["NeonDotprod()"]
        C1["Avx512()"]
        D1["CacheParams()"]
    end

    subgraph "External: cpuinfo library"
        E["cpuinfo_has_arm_neon_dot()"]
        F["cpuinfo_get_uarch()"]
        G["cpuinfo_get_processors_count()"]
    end

    A --> F
    F --> A1
    B --> E
    E --> B1
    C --> C1
    D --> G
    G --> D1
```
Sources: [ruy/cpuinfo.h:24-58](), [ruy/cpuinfo.cc:42-152]()

---

### 2. The `Tuning` Enum

The `Tuning` enum represents microarchitectural optimizations that do not change the data layout but do change the assembly implementation [ruy/tune.h:20-25]().

| Tuning Value | Description |
| :--- | :--- |
| `kAuto` | Default value; triggers runtime auto-detection via `TuningResolver` [ruy/tune.h:52-55](). |
| `kGeneric` | Optimized for out-of-order CPUs which are less sensitive to specific instruction scheduling [ruy/tune.h:59-60](). |
| `kA55ish` | Optimized for in-order cores (Cortex-A53, A55). Focuses on 64-bit loads to maximize dual-issue slots [ruy/tune.h:61-72](). |
| `kX1` | Optimized for Cortex-X1. Focuses on performance by avoiding manual loop unrolling in dotprod kernels [ruy/tune.h:73-78](). |

Sources: [ruy/tune.h:52-79]()

---

### 3. `TuningResolver`: Runtime Resolution

`TuningResolver` is responsible for converting `Tuning::kAuto` into a concrete `kGeneric`, `kA55ish`, or `kX1` value. Because querying the CPU microarchitecture (especially on mobile) can be expensive, `TuningResolver` caches the result [ruy/tune.h:81-89]().

#### Resolution Logic
The resolution flows through `ResolveNow`, which uses `CpuInfo` to identify the specific core:
1.  **Check for User Override**: If the user has called `SetTuning` with something other than `kAuto`, that value is returned immediately [ruy/tune.cc:39-41]().
2.  **Cache Validation**: It checks if the `last_resolved_tuning_` has expired. The default expiry is **250 milliseconds** [ruy/tune.cc:35-36](), [ruy/tune.cc:43-46]().
3.  **Microarchitecture Detection**: If expired, it calls `ResolveNow(cpuinfo)` [ruy/tune.cc:48]().
    *   `CurrentCpuIsA55ish()` checks for `cpuinfo_uarch_cortex_a53`, `a55r0`, or `a55` [ruy/cpuinfo.cc:144-148]().
    *   `CurrentCpuIsX1()` checks for `cpuinfo_uarch_cortex_x1` [ruy/cpuinfo.cc:163-165]().

**Tuning Resolution Data Flow**
```mermaid
sequenceDiagram
    participant Ctx as ruy::Context
    participant TR as ruy::TuningResolver
    participant CI as ruy::CpuInfo
    participant Lib as cpuinfo (External)

    Ctx->>TR: Resolve(cpuinfo)
    TR->>TR: Check expiry (250ms)
    alt is_expired OR first_run
        TR->>CI: CurrentCpuIsA55ish()
        CI->>Lib: cpuinfo_get_current_uarch_index()
        Lib-->>CI: uarch_index
        CI-->>TR: bool (is_A55)
        TR->>TR: last_resolved_tuning_ = kA55ish
    else not_expired
        TR-->>Ctx: last_resolved_tuning_
    end
    TR-->>Ctx: Tuning
```
Sources: [ruy/tune.cc:25-50](), [ruy/cpuinfo.cc:134-167]()

---

### 4. Diagnostic Tools and Testing

Ruy includes infrastructure to verify that tuning detection works correctly across different environments.

*   **`tune_test.cc`**: Exercises the `TuningResolver` by forcing cache invalidation (via `sleep_for`) and ensuring that the resolver correctly identifies the CPU or respects the user's manual `SetTuning` overrides [ruy/tune_test.cc:27-47]().
*   **Path/Tuning Interaction**: While `Path` selection is usually handled in the front-end, the `HaveBuiltPathFor*` functions (e.g., `HaveBuiltPathForAvx`) ensure that ruy doesn't attempt to dispatch to a path that was disabled at compile-time via `RUY_OPT(ASM)` or platform macros [ruy/have_built_path_for_avx.cc:24-32]().

Sources: [ruy/tune_test.cc:27-47](), [ruy/have_built_path_for_avx.cc:21-34]()

---

# Page: Back-End: Packing & Kernels

# Back-End: Packing & Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/kernel_common.h](ruy/kernel_common.h)
- [ruy/pack.h](ruy/pack.h)
- [ruy/pack_arm.h](ruy/pack_arm.h)
- [ruy/pack_common.h](ruy/pack_common.h)
- [ruy/pack_x86.h](ruy/pack_x86.h)
- [ruy/trmul_params.h](ruy/trmul_params.h)

</details>



The ruy back-end is responsible for the heavy lifting of matrix multiplication. It follows a two-phase execution model: **Packing**, where source matrices are reordered into cache-friendly and SIMD-optimized layouts, and **Kernel Execution**, where the actual multiply-accumulate operations occur. This architecture allows ruy to abstract away hardware-specific details while maintaining high performance across different CPU architectures.

## Overview of the Back-End Pipeline

The back-end operates on type-erased matrices (`EMat`, `PEMat`) and is dispatched via function pointers stored in `TrMulParams` [ruy/trmul_params.h:61-90]().

### The Two-Phase Execution
1.  **Packing Phase**: Reorders data from the source matrix (`src`) into a packed matrix (`packed_matrix`). This phase also handles quantization-related tasks like computing row/column sums [ruy/pack.h:16-27]().
2.  **Kernel Phase**: Consumes the packed buffers to produce the destination matrix (`dst`). The kernel is the innermost loop of the GEMM, typically implemented in hand-optimized assembly or SIMD intrinsics [ruy/kernel_common.h:38-40]().

### Relationship between Entities
The following diagram illustrates how the core back-end types interact during a `ruy::Mul` execution.

**Back-End Data Flow and Entities**
```mermaid
graph TD
    subgraph "Source Space"
        EMat["EMat (Type-Erased Source)"]
    end

    subgraph "Packing Phase"
        RunPackFn["RunPackFn (Function Pointer)"]
        PackImpl["PackImpl&lt;Path, Layout, ...&gt;"]
        PEMat["PEMat (Type-Erased Packed)"]
        Sums["Sums (Quantization Offsets)"]
    end

    subgraph "Kernel Phase"
        RunKernelFn["RunKernelFn (Function Pointer)"]
        KernelParams["KernelParams (Arch-Specific)"]
        Dst["EMat (Destination)"]
    end

    EMat --> RunPackFn
    RunPackFn --> PackImpl
    PackImpl --> PEMat
    PackImpl --> Sums
    PEMat --> RunKernelFn
    Sums --> RunKernelFn
    RunKernelFn --> KernelParams
    KernelParams --> Dst
```
**Sources:** [ruy/trmul_params.h:29-32](), [ruy/pack.h:105-132](), [ruy/kernel_common.h:95-130]()

---

## Packing: Data Reordering & Sums

Packing is the process of transforming a matrix into a layout that maximizes SIMD efficiency. While it adds $O(N^2)$ overhead, it is amortized by the $O(N^3)$ work of the kernel [ruy/pack.h:29-41]().

### Key Functions and Types
-   **`RunPack`**: The main entry point that dispatches to specific `PackImpl` specializations based on the `Path` and matrix `Order` [ruy/pack.h:135-151]().
-   **`PackImpl`**: A template struct specialized for different hardware paths. It handles both `kColMajor` and `kRowMajor` sources [ruy/pack.h:105-107]().
-   **`Sums`**: During packing, ruy calculates the sum of elements along the depth dimension, which is required for non-symmetric quantization [ruy/pack.h:26-27]().

For detailed information on layout types (`PMatLayout`), shared utilities, and on-the-fly transposition, see **[Packing: Layouts, Common Logic & Pack Headers](#4.1)**.

**Sources:** [ruy/pack.h:16-81](), [ruy/pack_common.h:60-62]()

---

## Kernels: The Inner Loop

The kernel is the performance-critical core of ruy. It reads from the packed buffers (LHS and RHS) and writes to the destination matrix.

### Kernel Abstraction
Ruy uses a unified `KernelParams` structure (e.g., `KernelParams8bit`) to pass all necessary data to the kernel, including base pointers, strides, quantization parameters (zero points, multipliers), and clamping ranges [ruy/kernel_common.h:95-130]().

### Kernel Dispatch Logic
```mermaid
graph LR
    TrMulParams["TrMulParams"] -- "Calls" --> RunKernelFn["RunKernelFn"]
    RunKernelFn -- "Instantiates" --> KernelParams["KernelParams8bit/Float"]
    KernelParams -- "Passed to" --> ArchKernel["Architecture-Specific Kernel"]

    subgraph "Implementations"
        ArchKernel --> Neon["ARM Neon Assembly"]
        ArchKernel --> Avx["x86 AVX/AVX-512"]
        ArchKernel --> Cpp["Standard C++ Fallback"]
    end
```
**Sources:** [ruy/trmul_params.h:67-70](), [ruy/kernel_common.h:42-50](), [ruy/kernel_common.h:132-138]()

### Platform-Specific Implementations

#### ARM (NEON & Dotprod)
Ruy provides highly optimized assembly kernels for ARMv7 and ARMv8. These include specializations for different microarchitectures (like "A55-ish" cores) and support for the `dotprod` instruction which significantly accelerates 8-bit integer multiplication.
For details, see **[ARM Kernels & Packing (NEON / Dotprod)](#4.2)**.

#### x86 (AVX, AVX2, AVX-512)
On x86, ruy leverages SIMD intrinsics and specialized templates to target AVX, AVX2-FMA, and AVX-512 instruction sets. It includes a sophisticated "polyfill" layer for consistent behavior across compiler versions.
For details, see **[x86 Kernels & Packing (AVX / AVX2-FMA / AVX-512)](#4.3)**.

---

## Shared Back-End Utilities

The back-end relies on several shared templates and macros to maintain ODR (One Definition Rule) safety and code reuse:
-   **`RUY_INHERIT_PACK`**: Allows a hardware path to inherit packing logic from a more general path (e.g., `kAvx2Fma` inheriting from `kAvx`) [ruy/pack_x86.h:37-39]().
-   **`RUY_INHERIT_KERNEL`**: Similar to packing, allows kernel inheritance across paths [ruy/kernel_common.h:42-50]().
-   **`SymmetricZeroPoint`**: A utility to determine the zero point for different data types during packing [ruy/pack_common.h:37-45]().

**Sources:** [ruy/pack_common.h:64-69](), [ruy/pack_x86.h:37-39](), [ruy/kernel_common.h:42-50]()

---

# Page: Packing: Layouts, Common Logic & Pack Headers

# Packing: Layouts, Common Logic & Pack Headers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/mat.h](ruy/mat.h)
- [ruy/matrix.h](ruy/matrix.h)
- [ruy/matrix_test.cc](ruy/matrix_test.cc)
- [ruy/pack.h](ruy/pack.h)
- [ruy/pack_arm.h](ruy/pack_arm.h)
- [ruy/pack_common.h](ruy/pack_common.h)
- [ruy/pack_x86.h](ruy/pack_x86.h)
- [ruy/prepare_packed_matrices.cc](ruy/prepare_packed_matrices.cc)
- [ruy/side_pair.h](ruy/side_pair.h)
- [ruy/trmul.cc](ruy/trmul.cc)

</details>



In ruy, **packing** is the critical data transformation phase that occurs before the GEMM kernels execute. It rearranges input matrices into a layout optimized for SIMD consumption and calculates auxiliary data like row/column sums for quantization.

### Purpose of Packing
The packing process serves two primary goals:
1.  **Data Locality & SIMD Alignment**: Rearranging data into small-scale blocks (tiles) that match the register widths and cache line sizes of the target architecture. This ensures that the inner kernel can perform contiguous memory accesses [ruy/pack.h:20-25]().
2.  **Quantization Support**: Computing the sums of elements along the "depth" dimension. These sums are required when handling asymmetric zero points in quantized matrix multiplication [ruy/pack.h:26-27]().

While packing is $O(N^2)$ and typically dwarfed by the $O(N^3)$ kernel work, its cost becomes significant in "GEMV-like" cases where one dimension is small (e.g., inference with batch size 1) [ruy/pack.h:45-58]().

### Internal Matrix Types
Ruy uses a specific naming convention for its internal matrix representations to distinguish between type-erased, templated, and packed matrices.

| Prefix | Meaning | Description |
| :--- | :--- | :--- |
| **Mat** | Templated | Internal counterpart to `ruy::Matrix<T>`, stores `Scalar*`. [ruy/mat.h:125-130]() |
| **EMat** | Type-Erased | Stores `void*` and a runtime enum for the scalar type. Used in the middle-end. [ruy/mat.h:27-29]() |
| **PMat** | Packed | Output of the packing code; contains the blocked data and sums. [ruy/mat.h:30-31]() |
| **PEMat** | Packed & Erased | Type-erased version of `PMat`, used to pass data through the middle-end. [ruy/mat.h:38-39]() |

#### Layout Entities
The small-scale block structure is defined by `KernelLayout`. For example, a packed matrix might be logically column-major but physically laid out as a 4D array of shape `[cols/kcols, rows/krows, kcols, krows]` [ruy/mat.h:152-165]().

**Diagram: Matrix Type Flow**
```mermaid
graph TD
    subgraph "Front-End (Templated)"
        A["Matrix&lt;T&gt; (User API)"] --> B["Mat&lt;Scalar&gt;"]
    end

    subgraph "Middle-End (Type-Erased)"
        B --> C["EMat (void*)"]
        C --> D["PEMat (void*)"]
    end

    subgraph "Back-End (Back to Templated)"
        D --> E["PMat&lt;PackedScalar&gt;"]
        E --> F["Kernel Execution"]
    end

    style A stroke-dasharray: 5 5
```
Sources: [ruy/mat.h:16-89](), [ruy/mat.h:125-130](), [ruy/mat.h:142-150]()

---

### Shared Utilities (`pack_common.h`)
`pack_common.h` provides the foundational logic for all architecture-specific packing routines.

*   **Symmetric Zero Point**: The `SymmetricZeroPoint<Scalar>()` function calculates the appropriate zero-point value for different types (0 for floats/signed ints, midpoint for unsigned ints) [ruy/pack_common.h:36-45]().
*   **Packing Logic**: The `Pack<PackedScalar>(Scalar x)` function performs the actual value conversion, adjusting for zero-point shifts [ruy/pack_common.h:55-58]().
*   **Inheritance Macro**: `RUY_INHERIT_PACK(PARENT, CHILD)` allows SIMD paths to inherit packing implementations from more general paths (e.g., `kAvx2Fma` inheriting from `kAvx`) [ruy/pack_common.h:64-69]().
*   **Memcpy Optimization**: For floating-point matrices where the source is row-major, `MemcpyRowMajorFloatPackImpl` provides a fast path using `memcpy` for blocks of `KernelCols`, avoiding element-wise processing [ruy/pack_common.h:100-133]().

Sources: [ruy/pack_common.h:36-140]()

---

### Dispatch Interface (`pack.h`)
The `RunPack` function serves as the entry point for the back-end packing phase. It un-erases the `EMat` and `PEMat` types back into templated `Mat` and `PMat` types and dispatches to the correct `PackImpl` based on the storage order [ruy/pack.h:135-151]().

**Diagram: Pack Dispatch Logic**
```mermaid
flowchart TD
    subgraph "pack.h: RunPack"
        Entry["RunPack&lt;Path, KernelLayout, Scalar, PackedScalar&gt;"]
        Unerase["UneraseType&lt;Scalar&gt;(src_matrix)"]
        CheckOrder{"src.layout.order?"}
    end

    subgraph "Architecture Specializations"
        ColMajor["PackImpl&lt;...Order::kColMajor&gt;::Run"]
        RowMajor["PackImpl&lt;...Order::kRowMajor&gt;::Run"]
    end

    Entry --> Unerase
    Unerase --> CheckOrder
    CheckOrder -- "kColMajor" --> ColMajor
    CheckOrder -- "kRowMajor" --> RowMajor
    
    ColMajor --> SIMD["Architecture SIMD (e.g. Pack8bitColMajorForNeon)"]
    RowMajor --> SIMD
```
Sources: [ruy/pack.h:105-132](), [ruy/pack.h:135-151]()

---

### Handling Row-Major vs Column-Major
Ruy internally implements a **TrMul** (Transposed Multiplication). This means it expects to accumulate along the columns of both the LHS and RHS matrices [ruy/pack.h:75-81]().

1.  **Column-Major Sources**: If the source is already column-major, packing simply involves re-tiling the data.
2.  **Row-Major Sources**: If the source is row-major, ruy performs an **on-the-fly transposition** during packing. This is efficient because the data must be read and rewritten anyway to satisfy the `KernelLayout` requirements [ruy/pack.h:76-81]().

For floating-point row-major sources, ruy uses `RUY_USE_MEMCPY_ROWMAJOR_FLOAT_PACK` to optimize the transfer by treating the row-major source as a sequence of contiguous segments [ruy/pack_common.h:135-139]().

### Prepacking & Caching
If a matrix is marked as constant via `CachePolicy`, ruy can avoid redundant packing operations. The `PreparePackedMatrices` function checks the policy and either retrieves a packed version from the `PrepackedCache` or allocates temporary space on the `Allocator` [ruy/prepare_packed_matrices.cc:70-95]().

| Policy | Logic |
| :--- | :--- |
| `kNeverCache` | Always pack into temporary workspace. |
| `kAlwaysCache` | Always look up in `PrepackedCache`. |
| `kCacheIfLargeSpeedup` | Cache if the other side's width is $\le$ kernel width (GEMV-like). [ruy/prepare_packed_matrices.cc:51-56]() |

Sources: [ruy/prepare_packed_matrices.cc:38-66](), [ruy/prepare_packed_matrices.cc:70-95]()

---

# Page: ARM Kernels & Packing (NEON / Dotprod)

# ARM Kernels & Packing (NEON / Dotprod)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/kernel_arm.h](ruy/kernel_arm.h)
- [ruy/kernel_arm32.cc](ruy/kernel_arm32.cc)
- [ruy/kernel_arm64.cc](ruy/kernel_arm64.cc)
- [ruy/pack_arm.cc](ruy/pack_arm.cc)

</details>



The ARM back-end in ruy provides highly optimized assembly kernels and packing routines for ARM64 (AArch64) and ARM32 (AArch32) architectures. It leverages NEON SIMD instructions and the newer `dotprod` (Dot Product) extension to achieve high-performance matrix multiplication. This layer is responsible for the final execution phase of the ruy pipeline, handling data reordering (packing) and the inner GEMM loop (kernels).

## ARM Kernel Architecture

Ruy's ARM kernels are primarily written in inline assembly to maintain precise control over register allocation, instruction scheduling, and microarchitecture-specific tuning.

### Register Allocation Strategy
The kernels use a systematic approach to register usage to maximize throughput:
*   **Accumulators:** A block of NEON registers is dedicated to holding intermediate `int32` or `float32` results. For example, in `Kernel8bitNeon` (ARM64), registers `v16` through `v31` are used as accumulators for a 4x4 block [ruy/kernel_arm64.cc:113-132]().
*   **LHS/RHS Buffers:** Registers are used to load chunks of the packed Left-Hand Side (LHS) and Right-Hand Side (RHS) matrices.
*   **Parameters:** General-purpose registers (e.g., `x5`-`x12` in ARM64) hold pointers, strides, and loop counters [ruy/kernel_arm64.cc:142-150]().

### Microarchitecture Tuning
Ruy supports specific tuning paths for different ARM cores, managed via the `Tuning` enum [ruy/kernel_arm.h:32]().
*   **kA55ish:** Optimized for "little" cores like Cortex-A55, which are in-order and sensitive to instruction scheduling [ruy/kernel_arm.h:73-77]().
*   **kGeneric:** A balanced schedule for out-of-order cores like Cortex-A73/A75 [ruy/kernel_arm64.cc:97-98]().
*   **kX1:** Specialized tuning for high-performance cores like Cortex-X1 [ruy/kernel_arm.h:126-127]().

### Kernel Specializations

| Kernel Class/Function | Path | Data Type | Architecture | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `Kernel8bitNeon` | `kNeon` | `int8` | ARM64/32 | Uses "fast-int8-trick" to accumulate two products within 16 bits before widening [ruy/kernel_arm64.cc:93-95](). |
| `Kernel8bitNeonDotprod` | `kNeonDotprod` | `int8` | ARM64 | Uses `SDOT` instructions for 4-way accumulation in a single cycle [ruy/kernel_arm.h:108-113](). |
| `KernelFloat32Neon` | `kNeon` | `float` | ARM32 | Accumulates in an 8x4 block using 16 128-bit registers [ruy/kernel_arm32.cc:77-109](). |
| `KernelFloatNeon` | `kNeon` | `float` | ARM64 | Optimized float GEMM using 8x8 accumulation [ruy/kernel_arm.h:142-148](). |

**Sources:** [ruy/kernel_arm64.cc:93-166](), [ruy/kernel_arm32.cc:77-126](), [ruy/kernel_arm.h:41-165]().

---

## Data Flow: From Parameters to Registers

The following diagram illustrates how the `Kernel` template dispatches to assembly routines and how `KernelParams` map to hardware registers.

### Kernel Dispatch and Parameter Mapping
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["ruy::Kernel::Run"] --> B["MakeKernelParams8bit"]
        B --> C["Kernel8bitNeon(params)"]
        C --> D["ASM Block"]
    end

    subgraph "Hardware Register Mapping (ARM64)"
        D --> R1["v16-v31: Accumulators (4x4)"]
        D --> R2["v0-v3: LHS Data"]
        D --> R3["v4-v7: RHS Data"]
        D --> R4["x5: LHS Base Ptr"]
        D --> R5["w12: Depth"]
    end

    subgraph "Logic Flow"
        L1["Quantization Params"] -- "Offset Mapping" --> R4
        L2["Matrix Data"] -- "Load Instructions" --> R2
    end
```
**Sources:** [ruy/kernel_arm64.cc:113-150](), [ruy/kernel_arm.h:62-79]().

---

## Packing Routines

Packing is critical for ARM performance to ensure that data is laid out in a memory-linear fashion that matches the kernel's SIMD access patterns.

### `Pack8bitColMajorForNeon`
This routine reorders column-major source data into a format suitable for the `kNeon` path.
*   **XOR Transformation:** Performs `uint8` to `int8` conversion by XORing with `0x80` if necessary [ruy/pack_arm.cc:43-45]().
*   **Summation:** Computes row/column sums on-the-fly, which are required for the quantized multiplication mathematical model [ruy/pack_arm.cc:48-52]().
*   **Interleaving:** Processes blocks of 16 rows, interleaving loads, XORs, and stores to hide latency [ruy/pack_arm.cc:73-97]().

### `PackFloatColMajorForNeon`
Similar to the 8-bit version, this handles `float` data, ensuring the kernel can perform wide vector loads without alignment penalties or cache-line splits.

**Sources:** [ruy/pack_arm.cc:34-124](), [ruy/pack_arm.h:25-45]().

---

## Quantization & Post-Processing

After the main accumulation loop, the ARM kernels perform several post-processing steps directly in assembly to avoid the overhead of a separate pass:

1.  **Bias Addition:** Loads bias values (often `int32`) and adds them to the accumulators [ruy/kernel_arm64.cc:79]().
2.  **Quantized Rescaling:** Applies the fixed-point multiplier and exponent. This involves:
    *   `sqrdmulh` (Signed Saturating Rounding Doubling Multiply High) for the fixed-point part.
    *   Rounding right shifts for the exponent part.
3.  **Zero Point Offset:** Adds the destination zero point to the rescaled values [ruy/kernel_arm64.cc:67]().
4.  **Clamping:** Uses `smax` and `smin` (or `fmax`/`fmin` for floats) to apply activation functions like ReLU or ReLU6 [ruy/kernel_arm64.cc:77-78]().
5.  **Store:** Casts the final `int32` accumulators back to the destination type (`int8`, `uint8`, etc.) and stores them to memory [ruy/kernel_arm64.cc:29-33]().

### Post-Processing Pipeline
```mermaid
graph LR
    ACC["Accumulators (int32)"] --> BIAS["Add Bias"]
    BIAS --> MULT["Fixed-point Multiplier (sqrdmulh)"]
    MULT --> SHIFT["Rounding Right Shift"]
    SHIFT --> ZP["Add Dst Zero Point"]
    ZP --> CLAMP["Clamp (Min/Max)"]
    CLAMP --> STORE["Store (int8/uint8)"]
```
**Sources:** [ruy/kernel_arm64.cc:35-59](), [ruy/kernel_arm.h:65-72]().

## Summary of Files
*   **`ruy/kernel_arm64.cc`**: Implementation of ARM64 NEON and Dotprod assembly kernels [ruy/kernel_arm64.cc:1]().
*   **`ruy/kernel_arm32.cc`**: Implementation of ARM32 NEON assembly kernels [ruy/kernel_arm32.cc:1]().
*   **`ruy/kernel_arm.h`**: Header defining the `Kernel` template specializations and dispatch logic for ARM [ruy/kernel_arm.h:1]().
*   **`ruy/pack_arm.cc`**: Assembly-optimized packing routines for ARM [ruy/pack_arm.cc:1]().
*   **`ruy/pack_arm.h`**: Declarations for ARM-specific packing functions [ruy/pack_arm.h:1]().

---

# Page: x86 Kernels & Packing (AVX / AVX2-FMA / AVX-512)

# x86 Kernels & Packing (AVX / AVX2-FMA / AVX-512)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/kernel_avx.cc](ruy/kernel_avx.cc)
- [ruy/kernel_avx2_fma.cc](ruy/kernel_avx2_fma.cc)
- [ruy/kernel_avx512.cc](ruy/kernel_avx512.cc)
- [ruy/kernel_x86.h](ruy/kernel_x86.h)
- [ruy/pack_avx.cc](ruy/pack_avx.cc)
- [ruy/pack_avx2_fma.cc](ruy/pack_avx2_fma.cc)
- [ruy/pack_avx512.cc](ruy/pack_avx512.cc)

</details>



This page details the implementation of x86-specific back-end components in ruy, covering SIMD kernels for AVX, AVX2-FMA, and AVX-512 architectures, along with their corresponding packing routines and the utility layers that abstract instruction differences.

## Overview of x86 Back-End Structure

The x86 back-end is organized into specialized templates and assembly-like intrinsic implementations. It follows a hierarchy where higher-level SIMD paths inherit properties from lower-level ones where applicable, while providing optimized specializations for specific instruction set extensions.

### Path Inheritance and Specialization
Ruy uses a template-based dispatch system where `ruy::Path` determines the kernel selection. On x86, the paths are structured as follows:
*   `Path::kAvx`: Basic 256-bit SIMD support.
*   `Path::kAvx2Fma`: Adds Fused Multiply-Add (FMA) and enhanced integer instructions.
*   `Path::kAvx512`: Utilizes 512-bit registers and mask registers for predicated execution.

Inheritance is defined in `ruy/kernel_x86.h` to allow fallback mechanisms:
[ruy/kernel_x86.h:34-36]()

### Data Flow: From Packing to Kernel
The data flow for x86 involves reordering source matrices into a "packed" format that aligns with the SIMD register width and the specific accumulation strategy of the kernel.

Title: x86 Back-End Data Flow and Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Source Matrix"]
        B["SIMD Packing"]
        C["Accumulation Strategy"]
        D["Quantized Rescaling"]
    end

    subgraph "Code Entity Space"
        A1["ruy::Mat"]
        B1["ruy::PackImpl"]
        B2["Pack8bitColMajorForAvx512"]
        C1["Kernel8bitAvx512"]
        C2["KernelFloatAvxCommon"]
        D1["intrin_utils::ApplyMultiplier"]
    end

    A --> A1
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    D --> D1
    
    A1 -- "Input to" --> B1
    B1 -- "Generates" --> C1
    C1 -- "Uses" --> D1
```
Sources: [ruy/kernel_x86.h:42-61](), [ruy/pack_avx512.cc:62-67](), [ruy/kernel_avx512.cc:55-113]()

---

## Kernels Implementation

### 8-bit Integer Kernels
The 8-bit kernels (supporting `int8_t` and `uint8_t`) utilize a specific accumulation strategy to prevent overflow while maintaining high throughput.

#### AVX-512 Strategy
The AVX-512 kernel (`Kernel8bitAvx512`) processes 16x16 blocks. It handles LHS and RHS sums for zero-point compensation and utilizes `_mm512_mullo_epi32` for initial offset calculations.
*   **Initial Accumulation**: Computes terms identical across columns (bias + product zero point depth - LHS sums). [ruy/kernel_avx512.cc:118-139]()
*   **Inner Loop**: Iterates over the depth dimension, loading 512-bit chunks and performing dot products. [ruy/kernel_avx512.cc:190-210]()

#### AVX2-FMA and AVX Strategy
These kernels process 8x8 blocks. Because AVX (non-VEX) lacks certain integer instructions, ruy provides a polyfill layer in `intrin_utils` to emulate `_mm256_shuffle_epi8` and other operations using 128-bit extracts and shuffles.
[ruy/kernel_avx.cc:64-81](), [ruy/kernel_avx2_fma.cc:63-67]()

### Floating Point Kernels
Floating point kernels are often shared via the `KernelFloatAvxCommon` template (instantiated in `kernel_avx.cc` and `kernel_avx2_fma.cc`). This template uses `intrin_utils::MulAdd` to abstract between `_mm256_add_ps(_mm256_mul_ps(...))` for AVX and `_mm256_fmadd_ps` for AVX2-FMA.
[ruy/kernel_avx2_fma.cc:71-75](), [ruy/kernel_avx.cc:205-210]()

---

## Packing Routines (`pack_avx*.cc`)

Packing is the process of reordering matrix data into a layout optimized for SIMD loads (e.g., `FixedKernelLayout<Order::kColMajor, 4, 16>` for AVX-512).

### AVX-512 Packing
The `Pack8bitColMajorForAvx512` routine handles the transformation of 8-bit source data. It specifically manages cases where the source rows are not a multiple of the kernel's inner block size (4) by using `ZeroHalfAvx512`.
[ruy/pack_avx512.cc:72-90]()

Key functions include:
*   `LoaduTwo`: Loads two 256-bit vectors and combines them into one 512-bit vector. [ruy/pack_avx512.cc:93-99]()
*   `MaskLoaduTwo`: Performs predicated loads for trailing rows/columns using AVX-512 masks. [ruy/pack_avx512.cc:101-109]()

### AVX2 & AVX Packing
For AVX2, the packing logic reorders data into 8-column blocks. The routine `Pack8bitColMajorForAvx2Packer` uses a series of `_mm256_unpacklo_epi32` and `_mm256_unpackhi_epi32` operations to transpose 4x4 sub-tiles within the 8-column block.
[ruy/pack_avx2_fma.cc:171-187]()

Title: Packing Logic and Layout Entities
```mermaid
classDiagram
    class PackImpl8bitAvx512 {
        +Layout: FixedKernelLayout~ColMajor, 4, 16~
        +Run()
    }
    class PackImpl8bitAvx2 {
        +Layout: FixedKernelLayout~ColMajor, 4, 8~
        +Run()
    }
    class intrin_utils {
        +mm256_shuffle_epi8()
        +MulAdd()
        +mm256_extracti128_si256()
    }
    PackImpl8bitAvx512 ..> intrin_utils : uses polyfills
    PackImpl8bitAvx2 ..> intrin_utils : uses polyfills
```
Sources: [ruy/pack_avx512.cc:62-64](), [ruy/pack_avx2_fma.cc:57-59](), [ruy/kernel_avx.cc:61-65]()

---

## The `intrin_utils` Polyfill Layer

Because AVX and AVX2 have significant gaps in their integer instruction sets (specifically around 256-bit wide integer operations), ruy implements a "polyfill" layer. This allows the same kernel logic to be compiled for different paths by providing specialized versions of common operations.

| Function | AVX Implementation | AVX2-FMA Implementation |
| :--- | :--- | :--- |
| `mm256_shuffle_epi8` | Extracts two 128-bit lanes, shuffles via SSE, recombines. [ruy/kernel_avx.cc:64-73]() | Direct `_mm256_shuffle_epi8`. [ruy/kernel_avx2_fma.cc:63-67]() |
| `MulAdd` | `_mm256_add_ps` + `_mm256_mul_ps`. [ruy/kernel_avx.cc:205-210]() | Direct `_mm256_fmadd_ps`. [ruy/kernel_avx2_fma.cc:71-75]() |
| `mm256_extracti128_si256` | Uses `_mm256_extractf128_si256`. [ruy/kernel_avx.cc:76-87]() | Direct `_mm256_extracti128_si256`. [ruy/kernel_avx2_fma.cc:78-89]() |

---

## Quantized Rescaling and Post-Processing

After the inner accumulation loop, the kernels perform rescaling for quantized matrices. This involves:
1.  **Bias Addition**: Adding the bias vector to the 32-bit accumulators. [ruy/kernel_avx512.cc:124-131]()
2.  **Multiplier Application**: Applying the fixed-point multiplier and exponent. This is implemented using `_mm512_mul_epi32` or equivalent emulations in lower SIMD paths.
3.  **Clamping and Casting**: Clamping the results to the destination range (e.g., [-128, 127]) and casting back to the destination scalar type (`DstScalar`). [ruy/kernel_avx512.cc:59-68]()

Sources: [ruy/kernel_x86.h:38-61](), [ruy/kernel_avx512.cc:1-113](), [ruy/kernel_avx2_fma.cc:1-103](), [ruy/kernel_avx.cc:1-165](), [ruy/pack_avx512.cc:1-120](), [ruy/pack_avx2_fma.cc:1-131](), [ruy/pack_avx.cc:1-115]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/allocator.cc](ruy/allocator.cc)
- [ruy/allocator.h](ruy/allocator.h)
- [ruy/prepacked_cache.cc](ruy/prepacked_cache.cc)
- [ruy/prepacked_cache.h](ruy/prepacked_cache.h)
- [ruy/prepacked_cache_test.cc](ruy/prepacked_cache_test.cc)
- [ruy/system_aligned_alloc.cc](ruy/system_aligned_alloc.cc)
- [ruy/system_aligned_alloc.h](ruy/system_aligned_alloc.h)

</details>



Ruy employs specialized memory management strategies designed to minimize allocation overhead during matrix multiplication and to optimize CPU cache utilization. The system is built around a fast bump-pointer allocator for transient data and an LRU (Least Recently Used) cache for prepacked matrices to avoid redundant packing operations.

### Memory System Architecture

The following diagram illustrates the relationship between the high-level memory components and the underlying system allocation.

**Memory Subsystem Overview**
```mermaid
graph TD
    subgraph "High-Level Management"
        PC["ruy::PrepackedCache"]
        A["ruy::Allocator"]
    end

    subgraph "System Interface"
        SAA["ruy::detail::SystemAlignedAlloc"]
        SAF["ruy::detail::SystemAlignedFree"]
    end

    subgraph "Storage"
        B["Bump-pointer Buffer (ptr_)"]
        FB["Fallback Blocks (fallback_blocks_)"]
        CM["Cache Map (unordered_map)"]
    end

    A -- "Uses for initial/fallback" --> SAA
    PC -- "Allocates PEMat buffers" --> SAA
    A -- "Manages" --> B
    A -- "Stores overflow" --> FB
    PC -- "Tracks entries" --> CM
```
Sources: [ruy/allocator.h:44-58](), [ruy/prepacked_cache.h:133-136](), [ruy/system_aligned_alloc.h:44-47]()

---

## Allocator & System-Aligned Allocation

The `ruy::Allocator` is a specialized bump-pointer allocator designed to converge to a steady state where all allocations are serviced from a single pre-allocated buffer [ruy/allocator.h:26-27](). It is primarily used for transient memory needs during a `ruy::Mul` call, such as temporary buffers for packing.

### Key Characteristics:
*   **Bump-Pointer Mechanism**: Uses `ptr_`, `current_`, and `size_` to perform O(1) allocations [ruy/allocator.h:46-46]().
*   **Fallback Strategy**: If the main buffer is exhausted, it allocates "fallback blocks" from the system [ruy/allocator.cc:38-46]().
*   **Steady-State Convergence**: During `FreeAll()`, if fallback blocks were used, the allocator reallocates its main buffer to the total required size to prevent future fallbacks [ruy/allocator.cc:126-129]().
*   **Cache-Aliasing Avoidance**: Provides `AllocateBytesAvoidingAliasingWith` to prevent L1D cache conflicts between source and packed data [ruy/allocator.cc:60-104]().
*   **Alignment**: All allocations are aligned to `kMinimumBlockAlignment` (64 bytes), which satisfies SIMD requirements and ARM exclusive reservation granules [ruy/system_aligned_alloc.h:42-42]().

For details, see [Allocator & System-Aligned Allocation](#5.1).

**Sources**: [ruy/allocator.h:59-96](), [ruy/allocator.cc:24-58](), [ruy/system_aligned_alloc.h:25-42]()

---

## Prepacked Matrix Cache

The `ruy::PrepackedCache` provides a mechanism to store and reuse matrices that have already been transformed into the back-end's preferred SIMD layout [ruy/prepacked_cache.h:27-28](). This is critical for performance in scenarios like RNNs or inference where the same weight matrix is reused across multiple calls.

### Key Characteristics:
*   **LRU Eviction**: When `max_buffers_bytes_` is exceeded, the cache ejects the least recently used entry based on a simple integer `Timestamp` [ruy/prepacked_cache.h:86-91](), [ruy/prepacked_cache.cc:112-127]().
*   **Cache Key**: Entries are identified by a `Key` consisting of the source data pointer, the `PMatLayout` (which includes kernel-specific tiling info), and the `zero_point` [ruy/prepacked_cache.h:68-75]().
*   **Buffer Management**: It manages `PEMat` (Pre-Emerged Matrix) structures, allocating and freeing both the `data` (reordered elements) and `sums` (row/column sums for quantization) buffers [ruy/prepacked_cache.cc:29-39]().
*   **Ownership**: Each `ruy::Context` typically owns a `PrepackedCache` instance [ruy/prepacked_cache.h:38-38]().

For details, see [Prepacked Matrix Cache](#5.2).

**Sources**: [ruy/prepacked_cache.h:41-137](), [ruy/prepacked_cache.cc:79-110](), [ruy/prepacked_cache_test.cc:54-78]()

---

## Data Structures and Entities

The following diagram maps the logical memory concepts to the specific C++ entities used in the implementation.

**Memory Entity Mapping**
```mermaid
classDiagram
    class Allocator {
        +AllocateBytes(num_bytes)
        +FreeAll()
        -void* ptr_
        -vector~void*~ fallback_blocks_
    }
    class PrepackedCache {
        +Get(src_data, packed_matrix)
        -EjectOne()
        -unordered_map~Key, Entry~ cache_
    }
    class PEMat {
        +void* data
        +void* sums
        +PMatLayout layout
    }
    class SystemAligned {
        +SystemAlignedAlloc(bytes)
        +SystemAlignedFree(ptr)
    }

    Allocator ..> SystemAligned : calls
    PrepackedCache ..> SystemAligned : calls
    PrepackedCache "1" *-- "many" PEMat : manages
    PEMat "1" -- "1" PMatLayout : contains
```
Sources: [ruy/allocator.h:59-96](), [ruy/prepacked_cache.h:41-137](), [ruy/system_aligned_alloc.h:44-47](), [ruy/mat.h:1-100]()

---

## Child Pages

*   [Allocator & System-Aligned Allocation](#5.1): Deep dive into the bump-pointer implementation, memory alignment logic, and cache-aliasing mitigation strategies.
*   [Prepacked Matrix Cache](#5.2): Detailed explanation of the LRU policy, cache key hashing, and the API for explicit prepacking of constant matrices.

---

# Page: Allocator & System-Aligned Allocation

# Allocator & System-Aligned Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/allocator.cc](ruy/allocator.cc)
- [ruy/allocator.h](ruy/allocator.h)
- [ruy/context.cc](ruy/context.cc)
- [ruy/context.h](ruy/context.h)
- [ruy/context_test.cc](ruy/context_test.cc)
- [ruy/ctx.cc](ruy/ctx.cc)
- [ruy/ctx.h](ruy/ctx.h)
- [ruy/ctx_impl.h](ruy/ctx_impl.h)
- [ruy/ctx_test.cc](ruy/ctx_test.cc)
- [ruy/prepacked_cache.cc](ruy/prepacked_cache.cc)
- [ruy/prepacked_cache.h](ruy/prepacked_cache.h)
- [ruy/prepacked_cache_test.cc](ruy/prepacked_cache_test.cc)
- [ruy/strategy_controls.h](ruy/strategy_controls.h)
- [ruy/system_aligned_alloc.cc](ruy/system_aligned_alloc.cc)
- [ruy/system_aligned_alloc.h](ruy/system_aligned_alloc.h)

</details>



Ruy employs a specialized memory management strategy designed to minimize allocation overhead during matrix multiplication and avoid performance degradation caused by CPU cache effects. The primary component is a bump-pointer `ruy::Allocator` that converges to a steady state, supplemented by system-level aligned allocation wrappers and a cache-aliasing avoidance mechanism.

## ruy::Allocator

The `ruy::Allocator` is a specialized allocator designed for the high-performance requirements of GEMM operations. It is optimized to converge to a "steady-state" where all necessary memory is pre-allocated in a single contiguous buffer, allowing subsequent allocations to be simple pointer increments (bump-pointer) [ruy/allocator.h:26-34]().

### Design & Lifecycle
The allocator only supports two primary operations: `AllocateBytes` and `FreeAll` [ruy/allocator.h:31-34]().

1.  **Fast Path (Bump-Pointer):** When `AllocateBytes` is called, the allocator first attempts to service the request from its internal buffer `ptr_` by incrementing the `current_` offset [ruy/allocator.cc:29-36]().
2.  **Slow Path (Fallback Blocks):** If the internal buffer is insufficient, the allocator performs a "slow" allocation using `ruy::detail::SystemAlignedAlloc`. These blocks are tracked in a `fallback_blocks_` vector [ruy/allocator.cc:38-46]().
3.  **Consolidation (FreeAll):** When `FreeAll` is called, it resets the `current_` pointer to 0. If any fallback blocks were used, it frees the original buffer and all fallback blocks, then reallocates a single new buffer large enough to accommodate the total peak memory usage seen in the previous cycle [ruy/allocator.cc:106-132]().

### Allocator State Transitions
The following diagram illustrates how the `ruy::Allocator` manages its internal buffers to reach a steady state.

**Diagram: ruy::Allocator Buffer Management**
```mermaid
graph TD
    subgraph "Allocation Phase"
    Start["AllocateBytes(num_bytes)"] --> Check["current_ + num_bytes <= size_?"]
    Check -- "Yes (Fast Path)" --> Bump["AllocateFast: Return ptr_ + current_"]
    Check -- "No (Slow Path)" --> System["AllocateSlow: SystemAlignedAlloc"]
    System --> Track["Add to fallback_blocks_"]
    end

    subgraph "Reset Phase"
    FreeAll["FreeAll()"] --> HasFallback{"fallback_blocks_ empty?"}
    HasFallback -- "Yes" --> ResetPtr["Set current_ = 0"]
    HasFallback -- "No" --> Consolidate["Free all blocks & Reallocate single large ptr_"]
    Consolidate --> UpdateSize["Update size_ to peak total"]
    UpdateSize --> ResetPtr
    end
```
Sources: [ruy/allocator.h:44-58](), [ruy/allocator.cc:29-58](), [ruy/allocator.cc:106-132]()

## System-Aligned Allocation

Ruy requires memory to be aligned to specific boundaries (e.g., for SIMD instructions or cache line alignment). This is handled by a set of internal wrappers around platform-specific allocation functions.

| Function | Description | Implementation Detail |
| :--- | :--- | :--- |
| `detail::SystemAlignedAlloc` | Allocates memory aligned to `kMinimumBlockAlignment`. | Uses `posix_memalign` on Unix or `_aligned_malloc` on Windows. |
| `detail::SystemAlignedFree` | Frees memory allocated via `SystemAlignedAlloc`. | Uses `free` or `_aligned_free`. |
| `kMinimumBlockAlignment` | The default alignment used by the allocator. | Typically 64 bytes to match common cache line sizes. |

Sources: [ruy/allocator.cc:20-27](), [ruy/allocator.cc:39-44](), [ruy/allocator.cc:114-117]()

## Per-Thread Allocator Instances

To avoid lock contention in multi-threaded execution, `ruy::Ctx` maintains separate allocator instances for each thread.

*   **Main Allocator:** Managed by `CtxImpl::main_allocator_`, used for work on the main thread before the thread pool is invoked [ruy/ctx_impl.h:68-72]().
*   **Thread-Specific Allocators:** Each worker thread in the `ThreadPool` has a `ThreadSpecificResource` which contains its own `ruy::Allocator` [ruy/ctx_impl.h:39-46]().
*   **Access:** Internal code retrieves these via `GetThreadSpecificAllocator(thread_index)` or `GetMainAllocator()` [ruy/ctx.h:80-81]().

**Diagram: Context Memory Architecture**
```mermaid
classDiagram
    class Context {
        -CtxImpl* impl_
    }
    class CtxImpl {
        -unique_ptr~Allocator~ main_allocator_
        -vector~unique_ptr~ThreadSpecificResource~~ thread_specific_resources_
    }
    class ThreadSpecificResource {
        +Allocator allocator
        +TuningResolver tuning_resolver
    }
    class Allocator {
        -void* ptr_
        -ptrdiff_t current_
        -ptrdiff_t size_
        +AllocateBytes(num_bytes)
        +FreeAll()
    }

    Context *-- CtxImpl
    CtxImpl *-- Allocator : main_allocator_
    CtxImpl *-- ThreadSpecificResource : 1..N
    ThreadSpecificResource *-- Allocator : per-thread
```
Sources: [ruy/ctx_impl.h:39-81](), [ruy/ctx.h:78-81](), [ruy/context.h:102]()

## Cache-Aliasing Avoidance

A critical performance optimization in `ruy::Allocator` is the `AllocateBytesAvoidingAliasingWith` method. This is used during the packing phase to prevent L1 Data Cache (L1D) aliasing between the source matrix and the newly packed destination matrix [ruy/allocator.cc:60-61]().

### Implementation Logic
When `RUY_OPT(AVOID_ALIASING)` is enabled:
1.  The allocator allocates an additional `kMinPeriod` (1024 bytes) of padding [ruy/allocator.cc:79-81]().
2.  It calculates the relative offset (modulus 1024) between the source pointer (`to_avoid`) and the new allocation pointer [ruy/allocator.cc:89-90]().
3.  If the pointers are "too close" in terms of cache set mapping (i.e., the difference is in the first or last quarter of the 1024-byte period), it shifts the returned pointer by `kMinPeriod / 2` (512 bytes) [ruy/allocator.cc:97-99]().
4.  This shift ensures that the source and destination buffers map to different sets in the L1D cache, preventing mutual eviction during the packing loop [ruy/allocator.cc:75-78]().

Sources: [ruy/allocator.cc:60-104](), [ruy/opt_set.h]()

## Prepacked Cache Buffer Allocation

While the `ruy::Allocator` handles temporary buffers for a single `ruy::Mul` call, the `ruy::PrepackedCache` handles long-lived buffers for constant matrices (like weights).

*   **Allocation:** The cache uses `detail::SystemAlignedAlloc` directly rather than the bump-pointer allocator, as these buffers must persist across multiple `ruy::Mul` calls [ruy/prepacked_cache.cc:29-31]().
*   **Management:** It tracks `buffers_bytes_` and performs Least Recently Used (LRU) ejection via `EjectUntilRoomFor` when the `max_buffers_bytes_` threshold is exceeded [ruy/prepacked_cache.cc:97-102]().
*   **Cleanup:** The cache is owned by the `Context` and is cleared via `Context::ClearPrepackedCache()` or upon context destruction [ruy/context.cc:55](), [ruy/prepacked_cache.cc:73-77]().

Sources: [ruy/prepacked_cache.h:41-45](), [ruy/prepacked_cache.cc:29-39](), [ruy/prepacked_cache.cc:104-110]()

---

# Page: Prepacked Matrix Cache

# Prepacked Matrix Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/allocator.cc](ruy/allocator.cc)
- [ruy/allocator.h](ruy/allocator.h)
- [ruy/prepacked_cache.cc](ruy/prepacked_cache.cc)
- [ruy/prepacked_cache.h](ruy/prepacked_cache.h)
- [ruy/prepacked_cache_test.cc](ruy/prepacked_cache_test.cc)
- [ruy/system_aligned_alloc.cc](ruy/system_aligned_alloc.cc)
- [ruy/system_aligned_alloc.h](ruy/system_aligned_alloc.h)

</details>



The `PrepackedCache` is a specialized Least Recently Used (LRU) mechanism designed to store and reuse prepacked matrices. In matrix multiplication, the "packing" step—reordering source data into a SIMD-friendly layout—is often a significant overhead. For constant matrices (such as weights in a neural network), `ruy` can cache the result of this packing operation to avoid redundant work in subsequent `ruy::Mul` calls.

### Overview and Purpose

The `PrepackedCache` is owned by a `ruy::Context` and is not thread-safe; it assumes that only one thread accesses a given context instance at a time `[ruy/prepacked_cache.h:38-40]`. It is particularly optimized for scenarios like Recurrent Neural Networks (RNNs) or GEMV operations where memory constraints are tight and the number of entries is relatively small `[ruy/prepacked_cache.h:33-36]`.

#### Cache Key Structure
The cache uses a `PrepackedCache::Key` to identify interchangeable packed matrices. The key consists of:
*   `src_data`: The pointer to the original source matrix data `[ruy/prepacked_cache.h:70-70]`.
*   `packed_layout`: A `PMatLayout` structure describing the specific packed format, including kernel block dimensions (rows/cols) and strides `[ruy/prepacked_cache.h:72-72]`.
*   `zero_point`: The quantization offset (for integer matrices) `[ruy/prepacked_cache.h:74-74]`.

Data types are omitted from the key under the "strict aliasing" assumption that a single memory location contains only one type of data `[ruy/prepacked_cache.h:64-67]`.

**Sources:** `[ruy/prepacked_cache.h:41-75]`, `[ruy/prepacked_cache.cc:49-71]()`

---

### The Get() Method Lifecycle

The `Get()` method is the primary interface for interacting with the cache. It performs a lookup and, if necessary, triggers allocation and ejection.

#### Data Flow of Get()
1.  **Key Construction**: A `Key` is created using the provided `src_data` and the layout/zero_point from the `PEMat` `[ruy/prepacked_cache.cc:82-85]`.
2.  **Lookup**: The `unordered_map` is searched.
3.  **Hit**: If found, the entry's `timestamp` is updated to the current global `timestamp_` (implementing LRU), and the `PEMat` pointers (`data` and `sums`) are copied to the output `[ruy/prepacked_cache.cc:88-93]`.
4.  **Miss**: 
    *   `AllocateBuffers` is called to create new `data` and (for integer) `sums` buffers using `SystemAlignedAlloc` `[ruy/prepacked_cache.cc:96-96]`, `[ruy/prepacked_cache.cc:29-39]`.
    *   `EjectUntilRoomFor` is invoked to ensure the cache does not exceed `max_buffers_bytes_` `[ruy/prepacked_cache.cc:97-97]`.
    *   A new `Entry` is inserted with the current timestamp `[ruy/prepacked_cache.cc:98-101]`.

#### Entity Interaction Diagram
The following diagram shows how `PrepackedCache` interacts with internal ruy types and system allocation.

```mermaid
graph TD
    subgraph "ruy::PrepackedCache"
        PC_Get["Get(src_data, PEMat*)"]
        PC_Key["struct Key"]
        PC_Map["std::unordered_map<Key, Entry>"]
        PC_Eject["EjectUntilRoomFor()"]
    end

    subgraph "Memory Management"
        SAA["detail::SystemAlignedAlloc"]
        PEMat["struct PEMat"]
    end

    PC_Get --> PC_Key
    PC_Key --> PC_Map
    PC_Map -- "Miss" --> PC_Eject
    PC_Eject -- "Free Buffers" --> SAF["detail::SystemAlignedFree"]
    PC_Get -- "Allocate" --> SAA
    SAA -- "Assign Pointers" --> PEMat
    PC_Map -- "Hit" --> PEMat
```
**Sources:** `[ruy/prepacked_cache.cc:79-102]`, `[ruy/prepacked_cache.h:109-127]()`

---

### LRU Eviction Policy

The eviction policy is described as "low effort" to minimize storage overhead. Instead of maintaining a complex linked list for LRU ordering, `ruy` performs a linear search for the oldest timestamp when memory is needed `[ruy/prepacked_cache.h:27-36]`.

*   **Threshold**: Controlled by `max_buffers_bytes_`. The default is 256 MiB (`1 << 28`) `[ruy/prepacked_cache.h:45-45]`.
*   **Ejection Loop**: If adding a new matrix would exceed the threshold, `EjectOne()` is called repeatedly until enough space is cleared `[ruy/prepacked_cache.cc:104-110]`.
*   **EjectOne()**: Linearly scans the entire `cache_` map to find the entry with the minimum `timestamp`, subtracts its size from `buffers_bytes_`, frees its pointers, and erases the map entry `[ruy/prepacked_cache.cc:112-127]`.

#### Cache Management Logic
| Component | Implementation Detail |
| :--- | :--- |
| **Timestamp** | A simple `uint64_t` counter incremented on every `Get()` call `[ruy/prepacked_cache.h:91-91]`. |
| **Search Complexity** | $O(N)$ where $N$ is the number of cached matrices `[ruy/prepacked_cache.h:35-36]`. |
| **Memory Tracking** | `buffers_bytes_` tracks the sum of `DataBytes()` and `SumsBytes()` for all cached matrices `[ruy/prepacked_cache.cc:100-100]`. |

**Sources:** `[ruy/prepacked_cache.h:86-96]`, `[ruy/prepacked_cache.cc:104-127]()`

---

### Buffer Allocation and Alignment

The cache relies on `SystemAlignedAlloc` to ensure that packed data and row/column sums are aligned to `kMinimumBlockAlignment` (64 bytes). This alignment is critical for SIMD performance and avoiding cache side effects `[ruy/system_aligned_alloc.h:42-42]`.

#### Implementation of Buffer Allocation
```mermaid
sequenceDiagram
    participant PC as PrepackedCache
    participant SAA as detail::SystemAlignedAlloc
    participant PEMat as PEMat

    PC->>PC: Calculate DataBytes(packed_matrix)
    PC->>SAA: SystemAlignedAlloc(data_bytes)
    SAA-->>PEMat: Assign .data pointer
    Note over PC, PEMat: If Integer Quantized
    PC->>PC: Calculate SumsBytes(packed_matrix)
    PC->>SAA: SystemAlignedAlloc(sums_bytes)
    SAA-->>PEMat: Assign .sums pointer
```
**Sources:** `[ruy/prepacked_cache.cc:29-39]`, `[ruy/system_aligned_alloc.cc:29-39]()`

---

### Advanced Usage: Explicit Prepacking

While the `PrepackedCache` handles automatic caching within a `ruy::Context`, users can explicitly manage prepacked matrices using the advanced API in `ruy_advanced.h` and `prepack.h`.

1.  **Setup**: Define a `ruy::Matrix` for the constant weights.
2.  **Prepack**: Use the `ruy::Prepack` function (often via `ruy::Mul` with specific flags) to transform the source matrix into a `PEMat`.
3.  **Execution**: Pass the `PEMat` directly to subsequent `ruy::Mul` calls. This bypasses the cache lookup and the packing phase entirely, providing the lowest possible latency for inference.

The cache effectively automates this process by using the `src_data` pointer as a proxy for the identity of the constant matrix.

**Sources:** `[ruy/prepacked_cache.h:51-58]`, `[ruy/prepacked_cache_test.cc:54-78]()`

---

# Page: Threading Model

# Threading Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/blocking_counter.cc](ruy/blocking_counter.cc)
- [ruy/blocking_counter.h](ruy/blocking_counter.h)
- [ruy/context.cc](ruy/context.cc)
- [ruy/context.h](ruy/context.h)
- [ruy/context_test.cc](ruy/context_test.cc)
- [ruy/ctx.cc](ruy/ctx.cc)
- [ruy/ctx.h](ruy/ctx.h)
- [ruy/ctx_impl.h](ruy/ctx_impl.h)
- [ruy/ctx_test.cc](ruy/ctx_test.cc)
- [ruy/denormal.cc](ruy/denormal.cc)
- [ruy/denormal.h](ruy/denormal.h)
- [ruy/pmu.cc](ruy/pmu.cc)
- [ruy/pmu.h](ruy/pmu.h)
- [ruy/strategy_controls.h](ruy/strategy_controls.h)
- [ruy/thread_pool.cc](ruy/thread_pool.cc)
- [ruy/thread_pool.h](ruy/thread_pool.h)
- [ruy/time.h](ruy/time.h)
- [ruy/wait.cc](ruy/wait.cc)
- [ruy/wait.h](ruy/wait.h)

</details>



Ruy implements a multi-threading model designed specifically for the constraints of mobile platforms, where hardware concurrency is often heterogeneous (e.g., ARM big.LITTLE). Parallelization is strictly opt-in and centers around a lightweight `ThreadPool` that executes a 1:1 mapping of tasks to threads.

The threading architecture is managed through the `ruy::Context`, which holds the `ThreadPool` and manages thread-specific resources like allocators and tuning resolvers [ruy/ctx_impl.h:39-46]().

### Threading System Overview

The following diagram illustrates the relationship between the high-level `ruy::Context` and the internal threading entities.

**Threading Entity Mapping**
```mermaid
graph TD
    subgraph "Public API"
        Context["ruy::Context"]
    end

    subgraph "Internal State (CtxImpl)"
        ThreadPool["ruy::ThreadPool"]
        Strategy["NumThreadsStrategy"]
        Resources["vector<ThreadSpecificResource>"]
    end

    subgraph "Worker Layer"
        Thread["ruy::Thread"]
        Task["ruy::Task"]
        Counter["ruy::BlockingCounter"]
    end

    Context -->|pimpl| ThreadPool
    Context -->|config| Strategy
    ThreadPool -->|manages| Thread
    ThreadPool -->|synchronizes| Counter
    Thread -->|executes| Task
    Resources -->|per-thread| Thread
```
Sources: [ruy/context.h:38-112](), [ruy/ctx_impl.h:57-82](), [ruy/thread_pool.h:55-123]()

---

## ThreadPool & BlockingCounter
The `ruy::ThreadPool` is a low-level synchronization wrapper that manages a set of persistent worker threads [ruy/thread_pool.h:55-60]().

*   **1:1 Execution**: When `ThreadPool::Execute` is called, it distributes exactly $N$ tasks to $N$ threads (including the main thread) [ruy/thread_pool.h:61-71]().
*   **BlockingCounter**: This primitive is used to synchronize the main thread with workers. The main thread decrements the counter after its own task and then waits for it to reach zero [ruy/thread_pool.cc:84-85]().
*   **Wait Strategy**: Ruy employs a hybrid spin-wait strategy. Worker threads will spin-wait for a configurable duration (defaulting to 2ms) before falling back to a passive wait via condition variables to save power [ruy/thread_pool.h:108-122]().

For details on thread lifecycle and synchronization tuning, see **[ThreadPool & BlockingCounter](#6.1)**.

Sources: [ruy/thread_pool.h:75-87](), [ruy/thread_pool.cc:129-138](), [ruy/thread_pool.cc:191-220]()

---

## Multi-Threaded TrMul Execution
While the `ThreadPool` is 1:1, ruy's matrix multiplication (`TrMul`) uses a higher-level task decomposition.

*   **TrMulTask**: This `Task` subclass uses a work-stealing-like loop. Multiple threads concurrently increment atomic counters to claim blocks of the matrix to process [ruy/thread_pool.h:48-54]().
*   **Cooperative Packing**: Threads coordinate to pack the LHS and RHS matrices. Ruy uses a `PackingStatus` state machine to ensure each block is packed exactly once, potentially by a thread that did not eventually compute the kernel for that block [ruy/ctx_impl.h:39-43]().
*   **NumThreadsStrategy**: Ruy does not auto-detect CPU cores. Instead, it relies on `max_num_threads` (defaulting to 1) and a strategy heuristic to decide how many threads to actually spawn for a given problem size [ruy/context.h:68-73]().
*   **Denormal Handling**: Worker threads automatically suppress denormal floating-point values during execution to maintain performance [ruy/thread_pool.cc:145-146]().

**TrMul Work Distribution**
```mermaid
sequenceDiagram
    participant M as Main Thread
    participant W as Worker Thread
    participant BC as BlockingCounter

    M->>BC: Reset(num_threads)
    M->>W: StartWork(TrMulTask)
    Note over M,W: Both threads call TrMulTask::Run()
    M->>M: Work-stealing Loop (Atomic)
    W->>W: Work-stealing Loop (Atomic)
    W->>BC: DecrementCount()
    M->>BC: Wait()
    Note over M: Execution Finished
```
Sources: [ruy/thread_pool.cc:69-85](), [ruy/denormal.cc:115-121](), [ruy/ctx.cc:60-65]()

For details on the work-stealing loop and thread heuristics, see **[Multi-Threaded TrMul Execution](#6.2)**.

---

## Context Management
The threading state is encapsulated in `ruy::Context` (and its internal implementation `ruy::CtxImpl`).

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Thread Count** | `set_max_num_threads` | Sets the upper bound for parallelization [ruy/context.h:72-73](). |
| **Strategy** | `NumThreadsStrategy` | Controls the heuristic for thread selection [ruy/context.h:76-77](). |
| **Resources** | `ThreadSpecificResource` | Holds per-thread `Allocator` and `TuningResolver` [ruy/ctx_impl.h:39-46](). |
| **Spinning** | `set_spin_milliseconds` | Tunes how long threads stay active before sleeping [ruy/thread_pool.h:80-82](). |

Sources: [ruy/ctx.cc:43-48](), [ruy/ctx.h:78-83](), [ruy/context.h:54-61]()

---

# Page: ThreadPool & BlockingCounter

# ThreadPool & BlockingCounter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/blocking_counter.cc](ruy/blocking_counter.cc)
- [ruy/blocking_counter.h](ruy/blocking_counter.h)
- [ruy/thread_pool.h](ruy/thread_pool.h)
- [ruy/time.h](ruy/time.h)
- [ruy/wait.cc](ruy/wait.cc)
- [ruy/wait.h](ruy/wait.h)

</details>



The `ruy` threading model is designed for low-latency parallelization of matrix multiplication tasks. It utilizes a custom `ThreadPool` that follows a strict 1:1 task-to-thread mapping, synchronized via a `BlockingCounter` primitive. This system is optimized for short-lived workloads by employing a hybrid spin-wait and passive-wait strategy.

## ThreadPool Implementation

The `ThreadPool` class manages a set of persistent worker threads used to execute parallel workloads. Unlike general-purpose thread pools that handle $N$ tasks with $M$ threads via queues, `ruy::ThreadPool` expects exactly as many tasks as there are participating threads [ruy/thread_pool.h:45-52]().

### Task Execution Model
When `ThreadPool::Execute` is called:
1.  **Main Thread Participation**: The thread calling `Execute` (the "main thread") immediately runs the 0-th task [ruy/thread_pool.h:63-65]().
2.  **Worker Dispatch**: The remaining $N-1$ tasks are distributed to worker threads [ruy/thread_pool.h:39-43]().
3.  **Synchronization**: The main thread waits for all worker threads to signal completion via a `BlockingCounter` before returning [ruy/thread_pool.h:64-66]().

### Thread Lifecycle
Worker threads are owned by the `ThreadPool` instance and are created lazily via `CreateThreads` if the requested `task_count` exceeds the current pool size [ruy/thread_pool.h:89-92](). They persist until the `ThreadPool` is destroyed [ruy/thread_pool.h:101-103]().

### Code Entity Map: ThreadPool Dispatch
The following diagram illustrates the relationship between the `ThreadPool` and the execution of `Task` objects.

```mermaid
graph TD
    subgraph "Public API"
        A["ThreadPool::Execute<TaskType>(task_count, tasks)"] 
    end

    subgraph "Internal Execution"
        B["ThreadPool::ExecuteImpl"]
        C["ThreadPool::CreateThreads"]
        D["Main Thread: tasks[0].Run()"]
        E["Worker Thread 1..N: tasks[i].Run()"]
    end

    subgraph "Synchronization"
        F["BlockingCounter::Reset(task_count - 1)"]
        G["BlockingCounter::Wait(spin_duration_)"]
        H["BlockingCounter::DecrementCount()"]
    end

    A --> B
    B --> C
    B --> F
    B --> D
    B --> G
    C -.-> E
    E --> H
    H -.-> G
```
Sources: [ruy/thread_pool.h:55-123](), [ruy/thread_pool.h:29-33]()

## BlockingCounter

`BlockingCounter` is a synchronization primitive that allows one thread to wait for $N$ events to occur [ruy/blocking_counter.h:27-29](). In `ruy`, it is specifically used by the main thread to wait for worker threads to finish their assigned GEMM sub-tasks [ruy/blocking_counter.h:32-34]().

### Key Mechanisms
*   **Reset**: Initializes the atomic counter with the number of expected events [ruy/blocking_counter.cc:23-28]().
*   **DecrementCount**: Atomically decrements the counter. If the count reaches zero, it triggers a `condition_variable` notification to wake any passively waiting threads [ruy/blocking_counter.cc:30-40]().
*   **Wait**: Blocks the caller until the counter reaches zero. It utilizes a hybrid wait strategy (spin then passive) [ruy/blocking_counter.cc:42-47]().

Sources: [ruy/blocking_counter.h:35-62](), [ruy/blocking_counter.cc:23-47]()

## Hybrid Wait Strategy

To minimize the latency overhead of OS thread scheduling, `ruy` implements a hybrid waiting mechanism in `ruy::Wait`. This is critical for small GEMMs where the cost of putting a thread to sleep and waking it up can exceed the computation time.

### Wait Phases
1.  **Immediate Check**: The condition is checked immediately. If true, the function returns [ruy/wait.cc:25-27]().
2.  **Spin-Wait**: If `spin_duration` is greater than zero, the thread enters a busy-loop, checking the condition repeatedly until the duration expires [ruy/wait.cc:30-37]().
3.  **Passive-Wait**: If the condition is still false, the thread falls back to a standard `std::condition_variable::wait`, which allows the OS to deschedule the thread [ruy/wait.cc:40-42]().

### Tuning Spin Duration
The default spin duration is **2 milliseconds** [ruy/thread_pool.h:122](). This duration is intended to cover the time it takes to pick up new work within the same GEMM or shortly after. Users can tune this via `ThreadPool::set_spin_milliseconds` [ruy/thread_pool.h:80-82]().

### Synchronization Data Flow
The following diagram maps the synchronization logic from `BlockingCounter` to the underlying `Wait` utility.

```mermaid
sequenceDiagram
    participant M as Main Thread
    participant BC as BlockingCounter
    participant W as ruy::Wait
    participant WT as Worker Thread

    M->>BC: Reset(N)
    Note over WT: Executing Task...
    M->>BC: Wait(spin_duration)
    BC->>W: Wait(condition: count == 0)
    
    rect rgb(240, 240, 240)
    Note over W: Phase 1: Spin-looping
    W->>W: Check condition()
    end

    WT->>BC: DecrementCount()
    BC->>BC: fetch_sub(1)
    
    alt count reaches 0
        BC->>BC: notify_all()
        W->>M: Return (Condition Met)
    else count > 0
        Note over W: Phase 2: Passive wait (condvar)
    end
```
Sources: [ruy/wait.h:63-64](), [ruy/wait.cc:22-43](), [ruy/blocking_counter.cc:30-47]()

## Time Utilities

`ruy` uses a custom abstraction over `std::chrono` to handle durations and clock sources consistently across platforms.

| Entity | Description |
| :--- | :--- |
| `TimePoint` | Alias for `std::chrono::steady_clock::time_point` [ruy/time.h:34](). |
| `Duration` | Alias for `std::chrono::steady_clock::duration` [ruy/time.h:35](). |
| `Now()` | Returns the current time using the steady clock [ruy/time.h:72](). |
| `CoarseNow()` | On Linux, uses `CLOCK_MONOTONIC_COARSE` for lower-overhead time stamps [ruy/time.h:74-83](). |

Sources: [ruy/time.h:30-85]()

---

# Page: Multi-Threaded TrMul Execution

# Multi-Threaded TrMul Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/context.cc](ruy/context.cc)
- [ruy/context.h](ruy/context.h)
- [ruy/context_test.cc](ruy/context_test.cc)
- [ruy/ctx.cc](ruy/ctx.cc)
- [ruy/ctx.h](ruy/ctx.h)
- [ruy/ctx_impl.h](ruy/ctx_impl.h)
- [ruy/ctx_test.cc](ruy/ctx_test.cc)
- [ruy/denormal.cc](ruy/denormal.cc)
- [ruy/denormal.h](ruy/denormal.h)
- [ruy/pmu.cc](ruy/pmu.cc)
- [ruy/pmu.h](ruy/pmu.h)
- [ruy/prepare_packed_matrices.cc](ruy/prepare_packed_matrices.cc)
- [ruy/side_pair.h](ruy/side_pair.h)
- [ruy/strategy_controls.h](ruy/strategy_controls.h)
- [ruy/thread_pool.cc](ruy/thread_pool.cc)
- [ruy/trmul.cc](ruy/trmul.cc)

</details>



The multi-threaded execution of matrix multiplication in ruy is centered around the `TrMulTask` class, which implements a work-stealing loop to distribute blocks of the destination matrix across available threads. This process involves cooperative packing of input matrices, atomic synchronization for task distribution, and hardware-specific optimizations like denormal flushing.

## TrMulTask: The Execution Loop

The `TrMulTask` is the primary unit of work dispatched to the `ThreadPool`. Each thread in the pool (including the main thread) executes an instance of `TrMulTask::Run` [ruy/trmul.cc:78-119]().

### Work Distribution via Atomic Counters
Ruy uses a centralized atomic counter, `atomic_block_id`, to distribute work. Instead of pre-assigning blocks to threads, each thread "claims" the next available block by atomically incrementing this counter [ruy/trmul.cc:100-101]().

1.  **Initial Reservation**: Each thread starts by attempting to process the block corresponding to its `thread_id` [ruy/trmul.cc:95]().
2.  **Atomic Fetch-and-Add**: In the main loop, threads call `fetch_add(1)` on the shared counter to determine the *next* block they will handle, effectively hiding the latency of the atomic operation while they work on the current block [ruy/trmul.cc:100-101]().
3.  **Coordinate Mapping**: The linear `block_id` is converted into matrix coordinates (start/end rows and columns) using the `BlockMap` [ruy/trmul.cc:103-107]().

### Cooperative Packing and PackingStatus
Packing (reordering source matrices for SIMD efficiency) is performed just-in-time and can be shared between threads. This is managed via the `PackingStatus` state machine [ruy/trmul.cc:52-56]():

| Status | Description |
| :--- | :--- |
| `kNotStarted` | No thread has attempted to pack this block yet. |
| `kInProgress` | A thread is currently packing this block; others must wait or skip. |
| `kFinished` | The block is packed and ready for the kernel. |

Threads use `compare_exchange_strong` on atomic status bytes to transition a block from `kNotStarted` to `kInProgress` [ruy/trmul.cc:131-144](). If a thread finds a block is `kInProgress` by another thread, it will `Wait` until the status becomes `kFinished` before proceeding to the kernel [ruy/trmul.cc:202-212]().

### Diagram: TrMulTask Data Flow
This diagram illustrates how a `TrMulTask` interacts with the `BlockMap` and `TrMulParams` to execute the multiplication.

```mermaid
graph TD
    subgraph "TrMulTask::Run [ruy/trmul.cc]"
        A["Atomic Block ID [atomic_block_id_]"] --> B["GetBlockByIndex [block_map_]"]
        B --> C["GetBlockMatrixCoords"]
        C --> D{"EnsurePacked [trmul.cc:110]"}
        D --> E["RunKernel [trmul.cc:112]"]
    end

    subgraph "Cooperative Packing"
        D --> F{"TryPack [trmul.cc:126]"}
        F -- "kNotStarted" --> G["RunPack [trmul.cc:178]"]
        F -- "kInProgress" --> H["Wait [ruy/wait.h]"]
        G --> I["Update PackingStatus [kFinished]"]
    end

    subgraph "Context Resources"
        J["TuningResolver [ruy/ctx_impl.h]"] --> D
        K["Allocator [ruy/allocator.h]"] --> G
    end
```
**Sources:** [ruy/trmul.cc:58-215](), [ruy/ctx_impl.h:39-46](), [ruy/side_pair.h:40-64]()

---

## Performance Controls and Strategy

Ruy provides several mechanisms to control how many threads are utilized and how they behave.

### NumThreadsStrategy
The `NumThreadsStrategy` enum determines the heuristic for thread allocation [ruy/strategy_controls.h]():
*   **`kDefault`**: Ruy uses a heuristic to decide the number of threads based on the workload size.
*   **`kForceMaxNumThreads`**: Forces ruy to use the value set by `Context::set_max_num_threads`. This is useful for benchmarking or strict resource environments [ruy/ctx.cc:60-65]().

### Thread Management in Context
The `Context` (and its internal `CtxImpl`) manages the lifecycle of the `ThreadPool` and per-thread resources [ruy/ctx_impl.h:57-82]().
*   **`max_num_threads`**: Set via `Context::set_max_num_threads(int)`. Ruy defaults to 1 (single-threaded) and requires explicit opt-in for multi-threading [ruy/context.h:72-73]().
*   **`ThreadSpecificResource`**: Each thread maintains its own `Allocator` and `TuningResolver` to avoid contention and handle heterogeneous CPU architectures (e.g., ARM big.LITTLE) [ruy/ctx_impl.h:39-46]().

### Diagram: Threading Control Logic
This diagram bridges the user-facing `Context` API to the internal execution structures.

```mermaid
graph LR
    User["User Code"] -- "set_max_num_threads()" --> Context["ruy::Context [ruy/context.h]"]
    Context --> CtxImpl["ruy::CtxImpl [ruy/ctx_impl.h]"]
    
    subgraph "Execution Orchestration"
        CtxImpl -- "owns" --> TP["ThreadPool [ruy/thread_pool.h]"]
        CtxImpl -- "defines" --> NTS["NumThreadsStrategy [ruy/strategy_controls.h]"]
    end

    TP -- "spawns" --> T["ruy::Thread [ruy/thread_pool.cc]"]
    T -- "executes" --> TMT["TrMulTask [ruy/trmul.cc]"]
    
    NTS -- "influences" --> TMT
```
**Sources:** [ruy/context.h:38-112](), [ruy/ctx.cc:45-65](), [ruy/thread_pool.cc:35-155]()

---

## Floating-Point Denormals

To ensure computational efficiency, ruy flushes denormal numbers to zero during matrix multiplication.

### ScopedSuppressDenormals
The `ScopedSuppressDenormals` class [ruy/denormal.h]() is used to modify the CPU's floating-point control register (e.g., `MXCSR` on x86 or `FPCR` on ARM) [ruy/denormal.cc:36-53]().
*   **Constructor**: Saves the current FPU state and sets the "flush-to-zero" and "denormals-are-zero" bits [ruy/denormal.cc:115-118]().
*   **Destructor**: Restores the original FPU state [ruy/denormal.cc:120]().

This suppression is applied automatically within the `ruy::Thread` loop before any tasks are executed [ruy/thread_pool.cc:146]().

**Sources:** [ruy/denormal.cc:1-121](), [ruy/thread_pool.cc:141-155]()

---

## Multi-Threaded Execution Summary Table

| Component | Responsibility | Key Code Entity |
| :--- | :--- | :--- |
| **Task Distribution** | Linear block-to-thread mapping | `atomic_block_id_` [ruy/trmul.cc:68]() |
| **Tiling Strategy** | Spatial coordinates and traversal order | `BlockMap` [ruy/block_map.h]() |
| **Cooperation** | Atomic state tracking for shared packing | `PackingStatus` [ruy/trmul.cc:52]() |
| **Synchronization** | Waiting for other threads to finish packing | `ruy::Wait` [ruy/wait.h]() |
| **Optimization** | Flushing denormals to zero | `ScopedSuppressDenormals` [ruy/denormal.h]() |
| **Resources** | Per-thread allocators and tuning | `ThreadSpecificResource` [ruy/ctx_impl.h:39]() |

**Sources:** [ruy/trmul.cc:58-119](), [ruy/ctx_impl.h:39-82](), [ruy/denormal.cc:115-121]()

---

# Page: Testing & Benchmarking

# Testing & Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/BUILD](ruy/BUILD)
- [ruy/benchmark.cc](ruy/benchmark.cc)
- [ruy/size_util.h](ruy/size_util.h)
- [ruy/test.h](ruy/test.h)
- [ruy/test_fast.cc](ruy/test_fast.cc)
- [ruy/test_slow.cc](ruy/test_slow.cc)

</details>



Ruy employs a comprehensive testing and benchmarking infrastructure designed to ensure both numerical correctness across diverse hardware paths and high-performance execution. The framework supports automated comparison against reference implementations and external libraries, while providing deep visibility into hardware performance via PMU counters.

### Test Infrastructure Overview

The primary testing mechanism in ruy is centered around the `ruy::TestSet` class template. This class encapsulates the entire lifecycle of a matrix multiplication test case, from data generation to verification.

#### The TestSet Lifecycle
The `TestSet::Run` method orchestrates a sequence of operations to validate a specific `ruy::Mul` configuration:
1.  **Initialization**: Sets up matrix dimensions and layouts [ruy/test.h:2076-2090]().
2.  **MakeZeroPoints**: Generates random or specified zero points for quantized matrices [ruy/test.h:2104-2115]().
3.  **MakeLhsRhs**: Populates the Left-Hand Side (LHS) and Right-Hand Side (RHS) matrices with test data [ruy/test.h:2117-2121]().
4.  **MakeMulParams**: Configures `MulParams`, including bias vectors and quantization multipliers [ruy/test.h:2123-2143]().
5.  **Eval**: Executes the multiplication across all enabled `ruy::Path` implementations (e.g., `kNeon`, `kAvx2Fma`, `kStandardCpp`) [ruy/test.h:2149-2157]().
6.  **Verify**: Compares the results of each path against a reference implementation to ensure bit-exact or epsilon-proximate correctness [ruy/test.h:2163-2175]().

#### External Path Comparisons
To ensure ruy remains competitive and correct, the infrastructure supports optional comparison against external libraries. When `RUY_TEST_EXTERNAL_PATHS` is defined, ruy can validate its output against:
*   **Eigen** (Core and Tensor modules) [ruy/test.h:60-61]()
*   **gemmlowp** [ruy/test.h:63]()
*   **OpenBLAS** [ruy/test.h:86]()

For details on the testing lifecycle and advanced verification techniques like `SeparateMappingAllocator`, see [Test Infrastructure](#7.1).

### Benchmarking & Performance Measurement

Ruy's benchmarking tools are designed to measure real-world performance across various matrix shapes and threading configurations. The main benchmark entry point is `ruy/benchmark.cc`, which utilizes the same `TestSet` infrastructure but focuses on timing and hardware metrics.

#### Key Benchmarking Features
*   **Shape Sweeps**: Supports "cubic" benchmarking where rows, columns, and depth are scaled together, or explicit dimension overrides via environment variables (`ROWS`, `COLS`, `DEPTH`) [ruy/benchmark.cc:122-155]().
*   **PMU Integration**: On supported Linux platforms, ruy can interface with the Performance Monitoring Unit (PMU) to report low-level hardware events such as L1/L2/L3 cache refills and branch mispredictions [ruy/benchmark.cc:184-188]().
*   **Path Comparison**: Benchmarks typically run the same operation across multiple internal paths to visualize the speedup provided by SIMD-optimized kernels [ruy/benchmark.cc:178-182]().

The following diagram illustrates the relationship between the test/benchmark entities and the ruy core:

**Test & Benchmark Entity Relationship**
```mermaid
graph TD
    subgraph "Test Space"
        A["ruy::TestSet"] -- "evaluates" --> B["ruy::Path"]
        A -- "verifies with" --> C["ruy::ReferenceMul"]
        A -- "compares to" --> D["ExternalPath (Eigen/BLAS)"]
    end

    subgraph "Code Entities"
        B --> E["ruy::Mul"]
        F["ruy/benchmark.cc"] -- "uses" --> A
        G["ruy/test_fast.cc"] -- "instantiates" --> A
        H["ruy/test_slow.cc"] -- "instantiates" --> A
    end

    subgraph "Hardware Metrics"
        F -- "collects" --> I["ruy::PmuEvent"]
    end
```
Sources: [ruy/test.h:80-87](), [ruy/test.h:2038-2045](), [ruy/benchmark.cc:28-41](), [ruy/benchmark.cc:184-188]()

### Build System Macros

Ruy provides specialized Bazel macros to simplify the creation of test and benchmark binaries across different scalar type combinations:
*   `ruy_test`: Generates test suites for specific `LhsScalar`, `RhsScalar`, `AccumScalar`, and `DstScalar` types [ruy/ruy_test.bzl:1-10]().
*   `ruy_benchmark`: Generates performance measurement binaries with similar type parametrization [ruy/ruy_test.bzl:1-10]().

For details on the benchmark binary usage and PMU counter configuration, see [Benchmarking & PMU Counters](#7.2).

### Summary of Testing Modules

| Module | Purpose | Key Files |
| :--- | :--- | :--- |
| **Fast Tests** | Quick validation of square, narrow, and shallow matrices. | [ruy/test_fast.cc:31-107]() |
| **Slow Tests** | Exhaustive validation of large matrices and overflow edge cases. | [ruy/test_slow.cc:29-68]() |
| **Benchmark** | Performance measurement and PMU data collection. | [ruy/benchmark.cc:105-200]() |
| **Utilities** | Size calculation and power-of-two helpers for tiling tests. | [ruy/size_util.h:29-103]() |

Sources: [ruy/test_fast.cc:1-110](), [ruy/test_slow.cc:1-71](), [ruy/benchmark.cc:1-200](), [ruy/size_util.h:1-106]()

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/BUILD](ruy/BUILD)
- [ruy/allocator_test.cc](ruy/allocator_test.cc)
- [ruy/block_map_test.cc](ruy/block_map_test.cc)
- [ruy/check_macros_test.cc](ruy/check_macros_test.cc)
- [ruy/perchannel_buffers_reallocation_test.cc](ruy/perchannel_buffers_reallocation_test.cc)
- [ruy/profiler/test.cc](ruy/profiler/test.cc)
- [ruy/size_util_test.cc](ruy/size_util_test.cc)
- [ruy/test.h](ruy/test.h)
- [ruy/test_overflow_dst_zero_point.cc](ruy/test_overflow_dst_zero_point.cc)
- [ruy/wait_test.cc](ruy/wait_test.cc)

</details>



Ruy's test infrastructure is designed to ensure numerical correctness across a vast matrix of configurations, including different hardware paths (NEON, AVX, etc.), data types (float, quantized int8), and threading scenarios. The core of this infrastructure is the `ruy::TestSet` lifecycle, which automates the generation, execution, and verification of matrix multiplications against reference implementations and external libraries.

## The ruy::TestSet Lifecycle

The `ruy::TestSet` class template in `ruy/test.h` [ruy/test.h:1225-1226]() manages a single test case's lifecycle. It follows a rigid sequence of steps to ensure that every `ruy::Mul` execution is compared against a ground-truth reference.

### Data Flow and Execution Steps

1.  **MakeZeroPoints**: Generates random or specific zero-points for LHS, RHS, and Destination matrices [ruy/test.h:1346-1355]().
2.  **MakeLhsRhs**: Populates the source matrices with random data based on the `RandomRange` specified [ruy/test.h:1357-1365]().
3.  **MakeMulParams**: Configures quantization parameters, including multipliers and exponents (per-tensor or per-channel), and bias vectors [ruy/test.h:1367-1405]().
4.  **MakeResultPaths**: Initializes the destination buffers for both ruy and the reference paths [ruy/test.h:1407-1422]().
5.  **Eval**: Executes the multiplication. This includes the `ruy::Mul` call and any enabled `ExternalPath` (e.g., Eigen, gemmlowp) [ruy/test.h:1424-1456]().
6.  **Verify**: Compares the results. For integer types, it requires bit-exact matches with the reference; for floating-point, it allows for a small epsilon tolerance [ruy/test.h:1458-1510]().

### Test Infrastructure Entity Map

This diagram maps the logical test phases to the internal code entities and classes that implement them.

```mermaid
graph TD
    subgraph "Test Configuration"
        TS["ruy::TestSet<LhsScalar, RhsScalar, AccumScalar, DstScalar>"]
        RR["ruy::RandomRange"]
    end

    subgraph "Lifecycle Methods (ruy/test.h)"
        MZP["MakeZeroPoints()"]
        MLR["MakeLhsRhs()"]
        MMP["MakeMulParams()"]
        MRP["MakeResultPaths()"]
        EV["Eval()"]
        VF["Verify()"]
    end

    subgraph "Execution Paths"
        RM["ruy::ReferenceMul"]
        EP["ruy::ExternalPath"]
        RUY["ruy::Mul"]
    end

    TS --> MZP
    MZP --> MLR
    MLR --> MMP
    MMP --> MRP
    MRP --> EV
    EV --> RUY
    EV --> RM
    EV --> EP
    RUY --> VF
    RM --> VF
    EP --> VF
```
**Sources:** [ruy/test.h:80-87](), [ruy/test.h:233-240](), [ruy/test.h:1225-1510]()

## Memory Safety: SeparateMappingAllocator

To detect buffer overruns at the page boundary, the test suite utilizes a specialized allocator on Linux systems.

The `SeparateMappingAllocator` [ruy/test.h:601-602]() uses `mmap` to allocate memory such that the end of the allocated buffer aligns exactly with the end of a memory page [ruy/test.h:628-636](). The subsequent page is left unmapped or protected. Any read/write past the buffer boundary results in an immediate `SIGSEGV`, allowing the test infrastructure to catch off-by-one errors in kernels or packing routines that might otherwise go unnoticed.

**Sources:** [ruy/test.h:601-648]()

## External Path Comparisons

Ruy validates its performance and correctness by optionally linking against other BLAS and GEMM libraries. These are controlled by the `ExternalPath` enum [ruy/test.h:80-87]():

| Path | Library / Implementation | Description |
| :--- | :--- | :--- |
| `kReference` | `ruy::ReferenceMul` | Ruy's internal slow-but-correct reference implementation. |
| `kGemmlowp` | `gemmlowp` | Used for validating 8-bit quantized logic. |
| `kEigen` | `Eigen::Matrix` | Validates standard float GEMM. |
| `kEigenTensor` | `Eigen::Tensor` | Validates tensor-contraction logic. |
| `kOpenBlas` | `OpenBLAS` | Validates against a standard system BLAS. |

These paths are conditionally compiled based on the `RUY_TEST_EXTERNAL_PATHS` macro [ruy/test.h:55-65]().

**Sources:** [ruy/test.h:80-87](), [ruy/test.h:55-65]()

## Build System Macros (ruy_test.bzl)

The Bazel build system uses specific macros to generate test targets across different hardware configurations:

*   **ruy_test**: A macro that generates multiple test targets for a single source file, testing different instruction sets (e.g., SSE4.2 vs AVX2) on the same hardware.
*   **ruy_benchmark**: Similar to `ruy_test`, but optimized for performance measurement, often linking against PMU counters.

**Sources:** [ruy/BUILD:9-10]()

## Special Test Cases

### Overflow Handling
The test `OverflowingAdditionOfDestinationZeroPoint` [ruy/test_overflow_dst_zero_point.cc:106]() specifically targets a known edge case: when the addition of a destination zero-point to a rescaled accumulator exceeds the limits of `int16`. Ruy kernels are required to saturate these values correctly to the `DstScalar` range rather than allowing them to wrap around [ruy/test_overflow_dst_zero_point.cc:16-28]().

### Per-Channel Reallocation
Ruy provides a `PerformanceAdvisory::kReallocatedPerChannelBuffer` [ruy/perchannel_buffers_reallocation_test.cc:77]() to warn if internal buffers for per-channel quantization parameters (bias, multipliers) had to be reallocated due to insufficient alignment or padding required by a specific kernel [ruy/perchannel_buffers_reallocation_test.cc:13-28](). The `PerChannelBuffersReallocationTest` verifies that the `capacity_rounding` parameter in `MulParams` correctly prevents these reallocations when set to match the kernel's SIMD width [ruy/perchannel_buffers_reallocation_test.cc:81-97]().

### Logical Map of Test Utilities

This diagram shows how various utility headers support the testing infrastructure.

```mermaid
graph LR
    subgraph "Test Utilities"
        SU["size_util.h"]
        CM["check_macros.h"]
        TM["time.h"]
        WT["wait.h"]
    end

    subgraph "Tests"
        SUT["size_util_test.cc"]
        CMT["check_macros_test.cc"]
        WTT["wait_test.cc"]
    end

    SU -- "Tested by" --> SUT
    CM -- "Tested by" --> CMT
    WT -- "Tested by" --> WTT
    
    SUT -- "Uses" --> GWRAP["gtest_wrapper.h"]
    CMT -- "Uses" --> GWRAP
    WTT -- "Uses" --> GWRAP
```
**Sources:** [ruy/BUILD:136-194](), [ruy/size_util_test.cc:16](), [ruy/check_macros_test.cc:16](), [ruy/wait_test.cc:16]()

---

# Page: Benchmarking & PMU Counters

# Benchmarking & PMU Counters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/benchmark.cc](ruy/benchmark.cc)
- [ruy/denormal.cc](ruy/denormal.cc)
- [ruy/denormal.h](ruy/denormal.h)
- [ruy/pmu.cc](ruy/pmu.cc)
- [ruy/pmu.h](ruy/pmu.h)
- [ruy/size_util.h](ruy/size_util.h)
- [ruy/test_fast.cc](ruy/test_fast.cc)
- [ruy/test_slow.cc](ruy/test_slow.cc)
- [ruy/thread_pool.cc](ruy/thread_pool.cc)

</details>



Ruy provides a comprehensive benchmarking suite designed to measure performance across various matrix shapes, data types, and hardware configurations. Beyond simple timing, ruy integrates with Linux's Performance Monitoring Unit (PMU) subsystem to provide deep architectural insights, such as cache refills and branch mispredictions, which are critical for tuning GEMM kernels.

## The Benchmark Binary

The primary benchmarking tool is a standalone binary built from `ruy/benchmark.cc`. It utilizes the `ruy::TestSet` infrastructure to execute matrix multiplications and report throughput in Giga-operations per second (Gop/s) [ruy/benchmark.cc:28-41]().

### Configuration via Environment Variables
The benchmark behavior is heavily driven by environment variables to allow for rapid iteration without recompilation:

| Variable | Description | Default |
| :--- | :--- | :--- |
| `ROWS`, `COLS`, `DEPTH` | Explicit dimensions for a single benchmark run [ruy/benchmark.cc:122-124](). | Required (if not cubic) |
| `ORDERS` | 3-letter string (e.g., "RCC") for LHS, RHS, and Dst storage orders [ruy/benchmark.cc:46-66](). | "RCC" |
| `CACHE_LHS`, `CACHE_RHS` | Enables pre-packing and caching of the respective side [ruy/benchmark.cc:84-85](). | False |
| `SYMM_LHS`, `SYMM_RHS` | Forces symmetric quantization (zero_point = 0) [ruy/benchmark.cc:116-119](). | False |
| `PERCHANNEL` | Enables per-channel quantization [ruy/benchmark.cc:77](). | False |
| `RUY_BENCHMARK_PMU` | Enables hardware counter collection [ruy/benchmark.cc:184](). | False |

### Cubic Benchmark Pattern
When `RUY_BENCHMARK_CUBIC` is enabled, the tool iterates through a range of square matrix sizes (typically powers of two and their 1.5x multiples) to visualize performance scaling [ruy/benchmark.cc:137-144](). Users can also provide a specific list of sizes via `RUY_BENCHMARK_CUBIC_LIST` [ruy/benchmark.cc:130-132]().

Sources: [ruy/benchmark.cc:15-170]()

---

## PMU Hardware Counter Integration

Ruy implements a Linux-specific abstraction for hardware performance counters using the `perf_event_open` system call [ruy/pmu.cc:51](). This allows ruy to measure the microarchitectural impact of different tiling strategies or kernel implementations.

### Performance Event Data Flow
The `PmuEvents` class manages a collection of `PerfEvent` objects. On Linux, these translate to file descriptors that the kernel uses to aggregate hardware events [ruy/pmu.cc:39-94]().

**PMU Entity Relationship**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["PmuEvents"] -- "manages" --> B["PmuEventsPrivate"]
        B -- "contains" --> C["PerfEvent (L1D_Refill)"]
        B -- "contains" --> D["PerfEvent (BR_Mispred)"]
        B -- "contains" --> E["PerfEvent (Stalls)"]
    end

    subgraph "Linux Kernel Space"
        F["perf_event_open()"] -- "returns" --> G["File Descriptor"]
        H["ioctl(PERF_EVENT_IOC_ENABLE)"]
    end

    A -- "StartRecording()" --> H
    C -- "syscall" --> F
```
Sources: [ruy/pmu.h:23-42](), [ruy/pmu.cc:39-57]()

### Supported Counters
The implementation specifically targets ARM PMUv3 event numbers but uses the standard Linux `PERF_TYPE_RAW` interface [ruy/pmu.cc:108-110](). Key counters measured include:
* **Cache Refills:** L1D, L2D, L3D, and LL (Last Level) cache misses [ruy/pmu.cc:118-165]().
* **TLB Refills:** L1D and L2D Translation Lookaside Buffer misses [ruy/pmu.cc:120-160]().
* **Pipeline Stalls:** Frontend and Backend stalls [ruy/pmu.cc:150-151]().
* **Branching:** Branch mispredictions [ruy/pmu.cc:131]().

Sources: [ruy/pmu.cc:115-184](), [ruy/pmu.h:29-38]()

---

## Denormal Handling in Benchmarks

Floating-point performance can be severely degraded by "denormal" (subnormal) numbers, which often trigger slow microcode paths in CPUs. Ruy ensures consistent benchmarking by suppressing denormals during execution.

### ScopedSuppressDenormals
The `ScopedSuppressDenormals` class is used within the thread pool's worker loop [ruy/thread_pool.cc:146](). It captures the current FPU state (e.g., `MXCSR` on x86, `FPCR` on ARM) and sets the "Flush-to-Zero" (FTZ) and "Denormals-are-Zero" (DAZ) flags [ruy/denormal.cc:73-112]().

**Denormal Suppression Logic**
```mermaid
sequenceDiagram
    participant W as Worker Thread
    participant S as ScopedSuppressDenormals
    participant F as FPU Hardware

    W->>S: Instantiate
    S->>F: get_fpu_state()
    S->>F: disable_fpu_denormals() (Set FTZ/DAZ bits)
    Note over W: Execute Kernel Tasks
    W->>S: Destruct
    S->>F: set_fpu_state(restore_)
```
Sources: [ruy/denormal.h:40-50](), [ruy/denormal.cc:115-120](), [ruy/thread_pool.cc:141-151]()

---

## Parametrized Example Pattern

While the `benchmark` binary is the primary tool, ruy uses a "parametrized example" pattern in its test suite (`ruy/test_fast.cc`, `ruy/test_slow.cc`) to ensure performance does not regress across a wide variety of shapes.

### Test Sets and Shapes
* **Square Matrices:** Tests sizes from 1x1 up to 65x65, including power-of-two and "POT +/- 1" boundaries to catch edge cases in tiling [ruy/test_fast.cc:31-62]().
* **Narrow/Shallow Shapes:** Focuses on GEMV-like operations (one dimension is very small) to test the efficiency of the "GEMV" specialized paths [ruy/test_fast.cc:83-97]().
* **Large Power-of-Two Depth:** Specifically tests `RUY_AVOID_ALIASING` logic, which introduces padding to prevent cache-line aliasing when matrix depths are large powers of two [ruy/test_slow.cc:50-60]().

Sources: [ruy/test_fast.cc:31-107](), [ruy/test_slow.cc:29-68]()

---

# Page: Profiler

# Profiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/BUILD](example/BUILD)
- [example/README.md](example/README.md)
- [example/example.cc](example/example.cc)
- [example/parametrized_example.cc](example/parametrized_example.cc)
- [ruy/block_map.cc](ruy/block_map.cc)
- [ruy/block_map.h](ruy/block_map.h)
- [ruy/cpuinfo.cc](ruy/cpuinfo.cc)
- [ruy/cpuinfo.h](ruy/cpuinfo.h)
- [ruy/have_built_path_for_avx.cc](ruy/have_built_path_for_avx.cc)
- [ruy/profiler/BUILD](ruy/profiler/BUILD)
- [ruy/profiler/README.md](ruy/profiler/README.md)
- [ruy/profiler/instrumentation.cc](ruy/profiler/instrumentation.cc)
- [ruy/profiler/instrumentation.h](ruy/profiler/instrumentation.h)
- [ruy/profiler/profiler.h](ruy/profiler/profiler.h)
- [ruy/profiler/treeview.cc](ruy/profiler/treeview.cc)
- [ruy/profiler/treeview.h](ruy/profiler/treeview.h)
- [ruy/ruy_test.bzl](ruy/ruy_test.bzl)
- [ruy/trace.h](ruy/trace.h)
- [ruy/tune.cc](ruy/tune.cc)
- [ruy/tune.h](ruy/tune.h)
- [ruy/tune_test.cc](ruy/tune_test.cc)

</details>



ruy includes a minimalistic, built-in sampling profiler designed to provide visibility into the library's internal execution flow with minimal overhead. It uses a "pseudo-stack" approach where code is manually instrumented with labels, which are then sampled by a dedicated background thread.

### System Overview

The profiler architecture consists of three main components:
1.  **Instrumentation**: Macros and RAII classes used to annotate the codebase.
2.  **Thread-Local Storage**: Each thread maintains a `ThreadStack` of active labels.
3.  **Sampling Engine**: A background thread that periodically inspects all registered `ThreadStack` instances and aggregates the data into a call-tree.

The following diagram illustrates the relationship between the instrumentation API and the underlying data structures:

#### Profiler Entity Mapping
```mermaid
graph TD
    subgraph "Instrumentation API"
        SL["profiler::ScopeLabel"]
        L["profiler::Label"]
    end

    subgraph "Code Entity Space"
        TS["detail::ThreadStack"]
        S["detail::Stack"]
        GL["detail::GlobalAllThreadStacks()"]
    end

    SL -- "pushes/pops" --> TS
    TS -- "contains" --> S
    S -- "holds array of" --> L
    GL -- "tracks all" --> TS
```
Sources: [ruy/profiler/instrumentation.h:36-187](), [ruy/profiler/instrumentation.h:85-91]()

### Enabling the Profiler

The profiler is disabled by default to ensure zero overhead in production builds. To enable it, the `RUY_PROFILER` macro must be defined during compilation. In Bazel, this is typically done via the `--define ruy_profiler=true` flag.

*   **Profiling Build**: When `RUY_PROFILER` is defined, `ScopeLabel` and `Label` are fully functional classes that perform mutex-guarded stack operations [ruy/profiler/instrumentation.h:31-188]().
*   **Non-Profiling Build**: When not defined, `ScopeLabel` becomes a no-op stub with an empty constructor and destructor, allowing the compiler to optimize away the instrumentation [ruy/profiler/instrumentation.h:191-201]().

Sources: [ruy/profiler/BUILD:12-35](), [ruy/profiler/instrumentation.h:19-31]()

### Key Components

#### Instrumentation API
The primary way to instrument code is through `ruy::profiler::ScopeLabel`. It uses RAII to push a `Label` onto the current thread's pseudo-stack upon construction and pop it upon destruction. Labels can include a format string and up to 4 integer arguments for dynamic context (e.g., matrix dimensions or block indices).

For details, see [Profiler Instrumentation API](#8.1).

#### Sampling and Serialization
The `Profiler` thread periodically iterates through all `ThreadStack` objects registered in `GlobalAllThreadStacks()`. To ensure thread safety without heavy contention, each `ThreadStack` is protected by its own `std::mutex`. The sampler uses `CopyToBuffer` to serialize the current state of a pseudo-stack into a sample buffer.

The following diagram shows the data flow from sampling to output:

#### Sampling Data Flow
```mermaid
sequenceDiagram
    participant PT as Profiler Thread
    participant TS as ThreadStack (Worker)
    participant TV as TreeView

    PT->>TS: Lock Mutex
    PT->>TS: detail::CopyToBuffer()
    TS-->>PT: Byte Buffer (Sample)
    PT->>TS: Unlock Mutex
    PT->>TV: detail::ReadFromBuffer()
    PT->>TV: Aggregate into Tree
```
Sources: [ruy/profiler/instrumentation.h:103-170](), [ruy/profiler/instrumentation.h:144-165]()

#### TreeView Output
Once samples are collected, they are processed into a `TreeView`. This format aggregates identical stacks and represents them as a weighted call-tree, providing a clear visualization of where time is spent in the library (e.g., in `GetBlockByIndex` or specific kernel paths).

For details, see [Profiler Sampling & TreeView Output](#8.2).

### Usage Example in Code

Ruy uses this profiler internally to track critical paths. For example, in the `BlockMap` logic:

```cpp
void GetBlockByIndex(const BlockMap& block_map, int index, SidePair<int>* block) {
  profiler::ScopeLabel label("GetBlockByIndex");
  // ... logic ...
}
```
Sources: [ruy/block_map.cc:93-95]()

---

## Sub-pages
- [Profiler Instrumentation API](#8.1) — Detailed mechanics of `ScopeLabel`, `Label` formatting, and the `ThreadStack` pseudo-stack.
- [Profiler Sampling & TreeView Output](#8.2) — Technical details on the background sampling thread, buffer serialization, and `TreeView` rendering.

---

# Page: Profiler Instrumentation API

# Profiler Instrumentation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/profiler/README.md](ruy/profiler/README.md)
- [ruy/profiler/instrumentation.cc](ruy/profiler/instrumentation.cc)
- [ruy/profiler/profiler.h](ruy/profiler/profiler.h)
- [ruy/profiler/test_instrumented_library.h](ruy/profiler/test_instrumented_library.h)
- [ruy/profiler/treeview.cc](ruy/profiler/treeview.cc)

</details>



The Profiler Instrumentation API provides a lightweight, portable mechanism for manual code annotation within ruy. Unlike traditional profilers that sample real call stacks via signals or hardware counters, ruy uses "pseudo-stacks" constructed through RAII-based instrumentation [ruy/profiler/README.md:8-12](). This approach ensures portability across operating systems and build environments by relying solely on C++11 standard library features [ruy/profiler/README.md:13-17]().

## Overview of Instrumentation

Code is instrumented by placing `profiler::ScopeLabel` objects at the start of functions or logical blocks. These objects push a label onto a thread-local stack upon construction and pop it upon destruction [ruy/profiler/README.md:26-30]().

### Key Components

| Component | Role |
| :--- | :--- |
| `Label` | Encapsulates a format string and up to 4 integer arguments [ruy/profiler/instrumentation.h:46-48](). |
| `ScopeLabel` | RAII helper that manages the lifecycle of a `Label` on the `ThreadStack` [ruy/profiler/instrumentation.h:139-145](). |
| `ThreadStack` | A thread-local container storing the current sequence of active `Label` objects [ruy/profiler/instrumentation.cc:85-87](). |
| `RUY_PROFILER` | A compile-time guard. If not defined, all instrumentation resolves to no-op stubs [ruy/profiler/instrumentation.h:178-185](). |

### Data Flow: Instrumentation to Pseudo-Stack

The following diagram illustrates how a `ScopeLabel` interacts with the underlying `ThreadStack` and how the global profiler state tracks these stacks.

**Instrumentation Architecture**
```mermaid
graph TD
    subgraph "Thread Local Space"
        A["ScopeLabel(format, args...)"] -- "Constructs" --> B["Label"]
        A -- "Calls Push()" --> C["ThreadStack"]
        C -- "Stores" --> D["detail::Stack"]
    end

    subgraph "Global Space"
        E["GlobalAllThreadStacks()"]
        C -- "Registers on Creation" --> E
    end

    subgraph "Profiler Thread"
        F["Profiler::Sample()"] -- "Reads" --> E
        F -- "Copies" --> G["samples_buf_"]
    end

    A -- "Destruct (RAII)" --> H["Calls Pop()"]
    H -- "Removes from" --> C
```
Sources: [ruy/profiler/instrumentation.h:139-165](), [ruy/profiler/instrumentation.cc:85-95](), [ruy/profiler/profiler.h:55-68]()

## The Label Class

The `Label` class is the core data unit of the profiler. It supports static literal strings and dynamic strings formatted with up to 4 integer arguments using `printf`-style syntax [ruy/profiler/README.md:56-64]().

*   **Format String**: Must be a literal string pointer (`const char*`) that remains valid for the duration of the profile [ruy/profiler/README.md:52-54]().
*   **Arguments**: Only `int` types are supported to minimize overhead and avoid complex serialization [ruy/profiler/instrumentation.h:50-55]().
*   **Formatting**: The `Formatted()` method performs the actual `snprintf` lazily or during tree-view generation [ruy/profiler/instrumentation.cc:48-66]().

Sources: [ruy/profiler/instrumentation.h:46-75](), [ruy/profiler/instrumentation.cc:25-66]()

## ThreadStack Mechanics

Each thread maintains its own `ThreadStack` instance, which is stored as a `thread_local static` variable [ruy/profiler/instrumentation.cc:85-87](). 

### Push/Pop Lifecycle
1.  **Registration**: When a `ThreadStack` is first accessed on a new thread, its constructor registers the stack pointer in a global vector `GlobalAllThreadStacks()` [ruy/profiler/instrumentation.cc:90-95]().
2.  **Push**: `ThreadStack::Push` increments the internal `Stack::size` and copies the `Label` into the `labels` array [ruy/profiler/instrumentation.h:118-122]().
3.  **Pop**: `ThreadStack::Pop` simply decrements the `Stack::size` [ruy/profiler/instrumentation.h:124-127]().
4.  **Serialization**: The profiler thread uses `CopyToBuffer` to perform a `memcpy` of the stack's current state into a central buffer for later analysis [ruy/profiler/instrumentation.cc:112-118]().

**Stack Entity Relationship**
```mermaid
classDiagram
    class ThreadStack {
        -Stack stack_
        +Push(Label)
        +Pop()
    }
    class Stack {
        +int id
        +int size
        +Label labels[kMaxStackSize]
    }
    class Label {
        -char* format_
        -int args_count_
        -int args_[4]
        +Formatted() string
    }
    ThreadStack *-- Stack : contains
    Stack *-- Label : array of
```
Sources: [ruy/profiler/instrumentation.h:80-128](), [ruy/profiler/instrumentation.cc:112-118]()

## Compile-Time Guards and No-op Stubs

To ensure zero performance impact in production builds, the instrumentation is wrapped in the `RUY_PROFILER` macro.

### Enabled Build (`#ifdef RUY_PROFILER`)
`ScopeLabel` is a full class that manages stack state [ruy/profiler/instrumentation.h:139-165]().

### Disabled Build (`#else`)
When `RUY_PROFILER` is not defined:
*   `ScopeLabel` is defined as a no-op struct with a constructor that accepts any arguments but performs no action [ruy/profiler/instrumentation.h:178-185]().
*   The `ScopeProfile` class (used to start/stop the profiler) becomes a stub [ruy/profiler/profiler.h:86-101]().
*   All `ThreadStack` and `Label` logic is omitted from the binary [ruy/profiler/instrumentation.cc:18]().

Sources: [ruy/profiler/instrumentation.h:170-188](), [ruy/profiler/profiler.h:84-101]()

## Usage Example

```cpp
#include "ruy/profiler/instrumentation.h"

void PackMatrix(int rows, int cols) {
  // Simple label
  ruy::profiler::ScopeLabel label("PackMatrix");
  
  for (int i = 0; i < rows; ++i) {
    // Formatted label with arguments
    ruy::profiler::ScopeLabel row_label("Processing Row %d", i);
    // ... work ...
  }
}
```
Sources: [ruy/profiler/README.md:37-41](), [ruy/profiler/README.md:60-63]()

---

# Page: Profiler Sampling & TreeView Output

# Profiler Sampling & TreeView Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/profiler/treeview.h](ruy/profiler/treeview.h)

</details>



The ruy profiler is a sampling profiler designed to provide a hierarchical view of execution time across multiple threads. It operates by periodically sampling the "pseudo-stacks" maintained by instrumented threads, serializing this data into a buffer, and subsequently aggregating it into a call-tree structure known as a `TreeView`.

### Profiler Lifecycle and Sampling Thread

The `Profiler` class manages the lifecycle of the profiling process. When active, it spawns a dedicated sampling thread that wakes up at regular intervals to capture the state of all registered threads.

#### The Sampling Mechanism
The sampling thread iterates through all `ThreadStack` instances that have been registered via the instrumentation API. For each thread, it performs the following steps:
1.  **Capture**: It reads the current stack of `Label` objects from the `ThreadStack`.
2.  **Serialization**: It uses `CopyToBuffer` to write the thread's ID and its current stack of labels into a global `samples_buf_` [ruy/profiler/treeview.h:40-40]().
3.  **Storage**: The data is stored in a raw byte format to minimize overhead during the sampling phase.

### Data Serialization: CopyToBuffer and ReadFromBuffer

To ensure thread safety and efficiency, the profiler uses a simple serialization scheme to move data from the live `ThreadStack` objects into the analysis phase.

| Operation | Purpose | Key Function |
| :--- | :--- | :--- |
| **Serialization** | Converts `Label` objects and thread metadata into a byte stream. | `CopyToBuffer` |
| **Deserialization** | Reconstructs the stack frames from the byte stream for tree construction. | `ReadFromBuffer` |

The `samples_buf_` acts as a linear record of snapshots. Each snapshot contains:
*   A timestamp or sequence marker.
*   The thread ID (uint32_t) [ruy/profiler/treeview.h:45-45]().
*   The sequence of `Label` objects currently on that thread's stack.

**Sources:** [ruy/profiler/treeview.h:31-52](), [ruy/profiler/instrumentation.h:26-26]()

### TreeView Aggregation

The `TreeView` class is responsible for transforming the raw, linear sample buffer into a structured call tree. This process is handled by the `Populate` method [ruy/profiler/treeview.h:40-40]().

#### Node Structure
The tree is composed of `Node` objects [ruy/profiler/treeview.h:34-38]():
*   **`label`**: The `Label` (format string and arguments) associated with this point in the execution [ruy/profiler/treeview.h:36-36]().
*   **`weight`**: An integer representing the number of times this specific call path was sampled [ruy/profiler/treeview.h:37-37]().
*   **`children`**: A vector of unique pointers to sub-nodes, representing nested `ScopeLabel` blocks [ruy/profiler/treeview.h:35-35]().

#### Aggregation Logic
As `Populate` reads samples from the buffer:
1.  It identifies the thread root in the `thread_roots_` map using the thread ID [ruy/profiler/treeview.h:45-51]().
2.  For each `Label` in a sample's stack, it traverses down from the root.
3.  If a child node with a matching `Label` exists, it increments that node's `weight`.
4.  If no matching child exists, a new `Node` is created.

### Entity Relationship: Sampling to Tree Construction

This diagram illustrates how the code entities involved in sampling relate to the final tree representation.

**Profiler Data Flow**
```mermaid
graph TD
    subgraph "Sampling Phase (Runtime)"
        A["ThreadStack (instrumentation.h)"] -- "Captured by" --> B["Profiler Thread"]
        B -- "calls CopyToBuffer" --> C["samples_buf_ (vector<char>)"]
    end

    subgraph "Analysis Phase (Post-Processing)"
        C -- "passed to" --> D["TreeView::Populate (treeview.cc)"]
        D -- "iterates with" --> E["ReadFromBuffer"]
        E -- "updates" --> F["TreeView::Node (treeview.h)"]
        F -- "stored in" --> G["ThreadRootsMap (std::map)"]
    end

    subgraph "Output Phase"
        G -- "rendered by" --> H["Print / PrintTreeBelow"]
    end
```
**Sources:** [ruy/profiler/treeview.h:32-52](), [ruy/profiler/treeview.h:56-60]()

### Rendering and Manipulation

The `treeview.h` and `treeview.cc` files provide several utilities for rendering the tree to `stdout` and manipulating its structure for better readability.

#### Printing Functions
*   **`Print(const TreeView&)`**: Iterates through the `ThreadRootsMap` and prints the entire tree for every thread [ruy/profiler/treeview.h:57-57]().
*   **`PrintTreeBelow(const TreeView::Node&)`**: Recursively prints a specific subtree, typically indenting based on depth [ruy/profiler/treeview.h:60-60]().

#### Tree Transformation and Filtering
To handle complex profiles, the API allows for "collapsing" nodes to aggregate information:

| Function | Description |
| :--- | :--- |
| `WeightBelowNodeMatchingUnformatted` | Sums weights of nodes matching a raw format string, ignoring specific parameter values [ruy/profiler/treeview.h:74-75](). |
| `CollapseNode` | Clamps tree depth at a certain point, merging all deeper subtrees into a single summary node [ruy/profiler/treeview.h:91-92](). |
| `CollapseNodesMatchingFunction` | Aggregates nodes across the entire tree based on a custom predicate [ruy/profiler/treeview.h:108-111](). |

### Logical Flow of Tree Population

The following diagram maps the logical steps of the `Populate` function to the internal state of the `TreeView` class.

**TreeView Population Logic**
```mermaid
flowchart TD
    Start["TreeView::Populate(samples_buf_)"] --> ReadSample["Read ThreadID & StackDepth from Buffer"]
    ReadSample --> GetRoot["Lookup/Create Node in thread_roots_ [Line 45]"]
    GetRoot --> LoopStack["For each Label in Sample Stack"]
    LoopStack --> MatchChild{"Does Child Node with Label exist?"}
    MatchChild -- "Yes" --> IncWeight["Increment Node::weight [Line 37]"]
    MatchChild -- "No" --> CreateNode["Create new Node [Line 35]"]
    CreateNode --> IncWeight
    IncWeight --> LastLabel{"Last Label in Stack?"}
    LastLabel -- "No" --> LoopStack
    LastLabel -- "Yes" --> MoreSamples{"More data in Buffer?"}
    MoreSamples -- "Yes" --> ReadSample
    MoreSamples -- "No" --> End["Populate Complete"]
```
**Sources:** [ruy/profiler/treeview.h:32-52](), [ruy/profiler/treeview.h:40-40]()

---

# Page: Quantization Mathematics

# Quantization Mathematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/apply_multiplier.cc](ruy/apply_multiplier.cc)
- [ruy/apply_multiplier_test.cc](ruy/apply_multiplier_test.cc)
- [ruy/create_trmul_params.h](ruy/create_trmul_params.h)
- [ruy/kernel.h](ruy/kernel.h)
- [ruy/kernel_arm.h](ruy/kernel_arm.h)
- [ruy/kernel_arm32.cc](ruy/kernel_arm32.cc)
- [ruy/kernel_arm64.cc](ruy/kernel_arm64.cc)
- [ruy/kernel_avx.cc](ruy/kernel_avx.cc)
- [ruy/kernel_avx2_fma.cc](ruy/kernel_avx2_fma.cc)
- [ruy/kernel_avx512.cc](ruy/kernel_avx512.cc)
- [ruy/kernel_x86.h](ruy/kernel_x86.h)
- [ruy/mul_params.h](ruy/mul_params.h)
- [ruy/mul_params_test.cc](ruy/mul_params_test.cc)
- [ruy/pack_arm.cc](ruy/pack_arm.cc)

</details>



Ruy implements an integer quantization model designed to map high-precision dot-product results into lower-precision destination types. This model is primarily used for `int8` or `uint8` matrix multiplication, where 32-bit accumulators are rescaled using fixed-point multipliers and exponents before being clamped to the destination range.

## Overview of the Quantization Model

Ruy's quantization arithmetic follows the "asymmetric" model where a real value $r$ is represented by a quantized value $q$ as:
$r = S(q - Z)$
where $S$ is the scale (float) and $Z$ is the zero-point (integer).

In a matrix multiplication $C = A \times B$, the accumulation of $A_{ik} \times B_{kj}$ results in a 32-bit signed integer (`int32`). Ruy then applies a transformation to these accumulators to produce the final `DstScalar` values.

### The Transformation Pipeline
1.  **Dot Product**: Compute raw `int32` sum of products.
2.  **Zero-point Adjustment**: Subtract terms involving $Z_{lhs}$ and $Z_{rhs}$ (handled during packing or in the kernel).
3.  **Bias Addition**: Add a 32-bit bias vector.
4.  **Rescaling**: Multiply by a fixed-point multiplier and shift by an exponent.
5.  **Clamping**: Restrict the result to the range $[clamp\_min, clamp\_max]$.
6.  **Cast**: Convert to the final `DstScalar` type (e.g., `int8`).

### Quantization vs. Natural Language
The following diagram bridges the mathematical concepts to the specific code entities in ruy.

**Diagram: Quantization Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Math"
        M_Scale["Scale (S1 * S2 / S3)"]
        M_ZP["Zero Point (Z)"]
        M_Bias["Bias Vector"]
        M_Clamp["Activation Range"]
    end

    subgraph "Code Entity Space (ruy::MulParams)"
        C_Fixed["multiplier_fixedpoint()"]
        C_Exp["multiplier_exponent()"]
        C_ZP["ruy::Matrix::zero_point"]
        C_Bias["bias()"]
        C_Min["clamp_min()"]
        C_Max["clamp_max()"]
    end

    M_Scale --> C_Fixed
    M_Scale --> C_Exp
    M_ZP --> C_ZP
    M_Bias --> C_Bias
    M_Clamp --> C_Min
    M_Clamp --> C_Max
```
Sources: [ruy/mul_params.h:98-156](), [ruy/mat.h:26-50]()

## Key Components

### MulParams & Quantization Parameters
The `ruy::MulParams` class is the central repository for quantization metadata. It defines how the `int32` accumulators are transformed. It supports two main modes:
*   **Per-tensor**: A single multiplier and exponent for the entire operation.
*   **Per-channel**: Separate multipliers and exponents for each "channel" (either row or column of the destination).

For details, see [MulParams & Quantization Parameters](#9.1).

### Fixed-Point Rescaling
Instead of using floating-point multiplication, ruy uses a fixed-point approach to ensure deterministic behavior across different hardware. This involves a `multiplier_fixedpoint` (representing a mantissa in the range $[ApplyMultiplier & Fixed-Point Rescaling](#9.2).

## Implementation Flow

The quantization logic is distributed between the **Packing** stage and the **Kernel** stage.

**Diagram: Quantization Data Flow**
```mermaid
graph LR
    subgraph "Packing Phase"
        P_LHS["Pack8bitColMajor"]
        P_Sums["Compute sums of rows/cols"]
    end

    subgraph "Kernel Phase (e.g., Kernel8bitAvx512)"
        K_Acc["Accumulate Prod"]
        K_ZP["Apply Zero Points"]
        K_Bias["Add Bias"]
        K_Scale["Apply Multiplier"]
        K_Clamp["Clamp & Cast"]
    end

    P_Sums --> K_ZP
    K_Acc --> K_ZP
    K_ZP --> K_Bias
    K_Bias --> K_Scale
    K_Scale --> K_Clamp
```

### Zero-Point Arithmetic in Kernels
Kernels must account for non-zero `zero_point` values in the source matrices. The expanded form of $(A_i - Z_a)(B_j - Z_b)$ results in four terms:
1.  $\sum A_i B_j$ (The core dot product)
2.  $-Z_b \sum A_i$ (LHS sums)
3.  $-Z_a \sum B_j$ (RHS sums)
4.  $Depth \times Z_a \times Z_b$

Ruy's packing routines compute the "sums" terms (LHS/RHS sums) ahead of time so the kernel only needs to perform a few additions per result.

Sources: [ruy/kernel_avx512.cc:77-140](), [ruy/pack_arm.cc:34-121](), [ruy/create_trmul_params.h:57-72]()

## Normative Status
Ruy's CPU backends (x86 and ARM) conform bit-exactly to the reference fixed-point rescaling. However, the documentation notes that strict bit-exactness can hinder performance on certain architectures (like Cortex-M or specific hardware accelerators) that might prefer different rounding modes or internal precision (e.g., `bfloat16` or `float16`).

Sources: [ruy/mul_params.h:65-97]()

---

# Page: MulParams & Quantization Parameters

# MulParams & Quantization Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/apply_multiplier.cc](ruy/apply_multiplier.cc)
- [ruy/apply_multiplier_test.cc](ruy/apply_multiplier_test.cc)
- [ruy/mul_params.h](ruy/mul_params.h)
- [ruy/mul_params_test.cc](ruy/mul_params_test.cc)

</details>



This page provides a technical reference for `ruy::MulParams`, the primary structure used to define post-multiplication operations such as biasing, quantization rescaling, and clamping. It covers the data flow from raw accumulators to the final destination scalars and the mathematical model for fixed-point rescaling.

## Overview

`ruy::MulParams` encapsulates all parameters of a matrix multiplication that are not part of the input (LHS/RHS) or output matrices [ruy/mul_params.h:43-47](). It is a template class parameterized by `AccumScalar` (the internal high-precision type) and `DstScalar` (the final output type) [ruy/mul_params.h:97-98]().

### Data Flow and Type Constraints

The behavior of `ruy::Mul` depends on the relationship between `AccumScalar` and `DstScalar`:

| DstScalar Type | AccumScalar Type | Behavior |
| :--- | :--- | :--- |
| **Floating-point** | Must be Floating-point | Direct cast/clamping after bias addition [ruy/mul_params.h:55-55](). |
| **int32_t** | Must be int32_t | **Raw Accumulator Mode**: Returns unscaled sums [ruy/mul_params.h:58-59](). |
| **Integral (narrower)** | Must be int32_t | **Quantized Mode**: Applies fixed-point rescaling [ruy/mul_params.h:60-63](). |

Sources: [ruy/mul_params.h:39-64]()

## Field Reference

### Bias Vector
The `bias` is a vector of `AccumScalar` values added to the product of the dot-product before any scaling or clamping [ruy/mul_params.h:103-105](). Its length must match the number of channels in the destination matrix, as defined by `ChannelDimension`.

### Quantization Multipliers
In quantized modes, the accumulator is scaled by a multiplier represented as $M = multiplier\_fixedpoint \times 2^{multiplier\_exponent}$.

*   **multiplier_fixedpoint**: The mantissa of the multiplier. Usually represented as a 31-bit fixed-point value [ruy/mul_params.h:106-115]().
*   **multiplier_exponent**: The exponent (shift) part of the multiplier [ruy/mul_params.h:118-124]().

### Per-Channel Variants
Ruy supports per-channel quantization, where each row or column (depending on `ChannelDimension`) has its own multiplier and exponent [ruy/mul_params.h:125-150]().
*   `multiplier_fixedpoint_perchannel()`
*   `multiplier_exponent_perchannel()`

### Clamping
*   **clamp_min / clamp_max**: These fields define the activation range. Any value outside this range is saturated to the boundary [ruy/mul_params.h:151-157](). For `int8_t`, these default to -128 and 127 [ruy/mul_params_test.cc:38-39]().

### Channel Dimension
The `ChannelDimension` enum specifies which dimension of the destination matrix corresponds to "channels" for bias and per-channel quantization [ruy/mul_params.h:31-36]().
*   `kRow`: Per-channel means per row of the destination matrix [ruy/mul_params.h:33-33]().
*   `kCol`: Per-channel means per column of the destination matrix [ruy/mul_params.h:35-35]().

Sources: [ruy/mul_params.h:31-164](), [ruy/mul_params_test.cc:26-71]()

## Mapping Logic to Code Entities

The following diagram illustrates how the logical parameters in `MulParams` map to the internal storage and the execution functions.

### Entity Mapping: MulParams Structure
Title: MulParams Entity Mapping
```mermaid
graph TD
    subgraph "Public API (ruy::MulParams)"
        MP["MulParams&lt;AccumScalar, DstScalar&gt;"]
        MP --> SET_B["set_bias()"]
        MP --> SET_MF["set_multiplier_fixedpoint()"]
        MP --> SET_ME["set_multiplier_exponent()"]
        MP --> SET_CD["set_channel_dimension()"]
    end

    subgraph "Internal Storage (ruy::detail::MulParamsStorage)"
        MPS["MulParamsStorage"]
        MPS --> B["bias: const AccumScalar*"]
        MPS --> MF["multiplier_fixedpoint: AccumScalar"]
        MPS --> ME["multiplier_exponent: int"]
        MPS --> PC["perchannel: bool"]
    end

    subgraph "Execution Logic"
        AM["ApplyMultiplier()"]
        MBQM["MultiplyByQuantizedMultiplier()"]
    end

    SET_B -.-> B
    SET_MF -.-> MF
    SET_ME -.-> ME
    MF -.-> AM
    ME -.-> AM
    AM --> MBQM
```
Sources: [ruy/mul_params.h:38-164](), [ruy/apply_multiplier.h:1-30]()

## Quantization Mathematics: ApplyMultiplier

The core of ruy's quantization is the `MultiplyByQuantizedMultiplier` function. It implements a rounding right shift that is designed to be hardware-friendly, particularly for ARM NEON and x86 SIMD [ruy/apply_multiplier.cc:39-44]().

### Mathematical Implementation
The operation is defined as:
$$result = (x \times multiplier\_fixedpoint + round) \gg (31 - multiplier\_exponent)$$
where $round = 1 \ll (31 - multiplier\_exponent - 1)$ [ruy/apply_multiplier.cc:53-59]().

### Implementation Reference
Title: Quantization Data Flow
```mermaid
graph LR
    ACC["Accumulator (int32)"] --> BIAS["Add Bias"]
    BIAS --> SCALE["MultiplyByQuantizedMultiplier"]
    
    subgraph "Scaling Details"
        SCALE --> FIX["FixedPoint Mul (64-bit)"]
        FIX --> RND["Rounding Add"]
        RND --> SHF["Right Shift (31 - exp)"]
    end
    
    SHF --> CLAMP["Clamp (min, max)"]
    CLAMP --> DST["Destination (int8/uint8)"]
```
Sources: [ruy/apply_multiplier.cc:48-65](), [ruy/apply_multiplier_test.cc:96-103]()

## Technical Details

### Rounding Behavior
Ruy uses "upward" tie-breaking (rounding half towards positive infinity). For example:
*   A value of `562.5` rounds to `563` [ruy/apply_multiplier_test.cc:49-49]().
*   A value of `-562.5` rounds to `-562` [ruy/apply_multiplier_test.cc:59-59]().

### Per-Channel Buffer Capacity
Ruy provides `perchannel_buffers_capacity_rounding` to assist with SIMD alignment. This allows the back-end to allocate slightly larger buffers for per-channel multipliers and biases so they can be loaded using vector instructions without overreading [ruy/mul_params.h:165-175]().

### Raw Accumulator Mode
If `DstScalar` is `int32_t`, ruy ignores the multiplier fields. This is used when the caller wants to perform their own post-processing or when ruy is used as a component in a larger integer pipeline where intermediate sums must be preserved [ruy/mul_params.h:58-59]().

Sources: [ruy/mul_params.h:51-64](), [ruy/apply_multiplier.cc:26-65](), [ruy/apply_multiplier_test.cc:39-61]()

---

# Page: ApplyMultiplier & Fixed-Point Rescaling

# ApplyMultiplier & Fixed-Point Rescaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/apply_multiplier.cc](ruy/apply_multiplier.cc)
- [ruy/apply_multiplier_test.cc](ruy/apply_multiplier_test.cc)
- [ruy/create_trmul_params.h](ruy/create_trmul_params.h)
- [ruy/kernel.h](ruy/kernel.h)
- [ruy/mul_params.h](ruy/mul_params.h)
- [ruy/mul_params_test.cc](ruy/mul_params_test.cc)
- [ruy/perchannel_buffers_reallocation_test.cc](ruy/perchannel_buffers_reallocation_test.cc)

</details>



This section describes the mathematical implementation of fixed-point rescaling in ruy. When performing quantized matrix multiplication, the results are accumulated in 32-bit integers (`AccumScalar`). These must be rescaled to the destination type (`DstScalar`) using a multiplier and an exponent before clamping.

## Overview

The rescaling process in ruy converts a 32-bit accumulator value into a lower-precision destination value (typically 8-bit). This involves:
1.  **Fixed-point multiplication**: Multiplying by a "mantissa" (`multiplier_fixedpoint`).
2.  **Rounding Right Shift**: Applying a shift (`multiplier_exponent`) with specific rounding behavior.
3.  **Bias addition**: Adding a per-channel or per-tensor bias.
4.  **Clamping**: Ensuring the result fits within the `DstScalar` range (e.g., -128 to 127 for `int8`).

Sources: [ruy/mul_params.h:50-63](), [ruy/apply_multiplier.cc:30-40]()

## Multiplier Application Logic

The core of the rescaling is the `MultiplyByQuantizedMultiplier` function. Unlike some reference implementations that use "double rounding" or "symmetric rounding," ruy uses a simplified rounding right shift to be more hardware-friendly, particularly for SIMD instructions like ARM NEON's `SQDMULH`.

### Implementation Detail
The function calculates the result using 64-bit intermediate precision to avoid overflow during the multiplication and rounding stages.

```cpp
// Simplified representation of ruy::detail::MultiplyByQuantizedMultiplier
std::int32_t MultiplyByQuantizedMultiplier(std::int32_t x, 
                                           std::int32_t quantized_multiplier, 
                                           int shift) {
  int total_shift = 31 - shift;
  std::int64_t round = (int64_t)1 << (total_shift - 1);
  std::int64_t result = (int64_t)x * quantized_multiplier + round;
  return static_cast<std::int32_t>(result >> total_shift);
}
```

### Rounding Behavior
*   **Tie-breaking**: The implementation breaks ties upward (e.g., `-62.5` rounds to `-62`).
*   **NEON Mapping**: This logic is designed to map efficiently to a `SQDMULH` (Saturating Doubling High Multiply) followed by a rounding shift.

Sources: [ruy/apply_multiplier.cc:48-65](), [ruy/apply_multiplier_test.cc:56-60](), [ruy/apply_multiplier_test.cc:76-79]()

## Data Flow: Accumulator to Destination

The following diagram illustrates how `MulParams` data is consumed by the kernel or reference implementation to transform raw accumulators.

### Rescaling Data Flow
Title: Quantized Rescaling Pipeline
```mermaid
graph TD
    subgraph "Input Space"
        ACC["Accumulator (int32)"]
        BIAS["Bias (int32)"]
    end

    subgraph "MulParams Entities"
        MFX["multiplier_fixedpoint"]
        MEXP["multiplier_exponent"]
        CMIN["clamp_min"]
        CMAX["clamp_max"]
    end

    ACC --> ADD_BIAS["Add Bias"]
    BIAS --> ADD_BIAS
    
    ADD_BIAS --> MUL_FIXED["MultiplyByQuantizedMultiplier"]
    MFX --> MUL_FIXED
    MEXP --> MUL_FIXED

    MUL_FIXED --> CLAMP["Clamp to [clamp_min, clamp_max]"]
    CMIN --> CLAMP
    CMAX --> CLAMP

    CLAMP --> DST["Destination (int8/uint8)"]
```
Sources: [ruy/mul_params.h:103-155](), [ruy/apply_multiplier.h:24-35]()

## Per-Channel Rescaling & Buffer Padding

Ruy supports per-channel quantization, where each row (or column) of the destination matrix has its own multiplier and exponent.

### Channel Dimension
The `ChannelDimension` enum determines how per-channel parameters are indexed:
*   `kRow`: Parameters correspond to rows of the destination matrix.
*   `kCol`: Parameters correspond to columns of the destination matrix.

### SIMD Padding & Reallocation
High-performance kernels process multiple channels simultaneously using SIMD vectors. If the user-provided per-channel buffers (bias, multipliers) are not aligned to the kernel's SIMD width, ruy may need to reallocate and pad these buffers internally.

*   **Capacity Rounding**: `MulParams::set_perchannel_buffers_capacity_rounding` allows users to specify the alignment of their buffers.
*   **Performance Advisory**: If ruy is forced to reallocate a buffer because the provided one is too small for the kernel's required padding, it sets the `kReallocatedPerChannelBuffer` advisory.

Sources: [ruy/mul_params.h:31-36](), [ruy/mul_params.h:173-188](), [ruy/perchannel_buffers_reallocation_test.cc:68-79]()

## Code Entity Map

The following diagram bridges the mathematical concepts to specific classes and functions in the ruy codebase.

### Entity Relationship Diagram
Title: Rescaling Code Entity Map
```mermaid
classDiagram
    class MulParams {
        +multiplier_fixedpoint()
        +multiplier_exponent()
        +multiplier_fixedpoint_perchannel()
        +bias()
        +clamp_min()
        +clamp_max()
    }
    class ApplyMultiplier {
        <<Function>>
        +ApplyMultiplier(MulParams, channel, accumulator_ptr)
    }
    class MultiplyByQuantizedMultiplier {
        <<Internal Function>>
        +MultiplyByQuantizedMultiplier(x, multiplier, shift)
    }
    class Kernel {
        <<Interface>>
        +Run(lhs, rhs, mul_params, ...)
    }

    MulParams ..> ApplyMultiplier : "Provides constants"
    ApplyMultiplier --> MultiplyByQuantizedMultiplier : "Calls for core math"
    Kernel ..> MulParams : "Consumes during post-processing"
```
Sources: [ruy/mul_params.h:97-155](), [ruy/apply_multiplier.h:24-35](), [ruy/apply_multiplier.cc:48-50](), [ruy/kernel.h:56-70]()

## Relationship to Quantization Standards

The implementation in `apply_multiplier.cc` is a **reference implementation**, not a bit-exact normative standard for all hardware.

| Aspect | Ruy Implementation | Notes |
| :--- | :--- | :--- |
| **Bit-Exactness** | Non-normative | Ruy kernels for x86/ARM conform to this, but other hardware (accelerators) may differ. |
| **Rounding** | Rounding Right Shift | Optimized for ARM `SQDMULH` + `SRSHL`. |
| **Intermediate Type** | `int64_t` | Used to prevent overflow during intermediate steps. |
| **Tie-Breaking** | Upward | `-0.5` becomes `0`, `-62.5` becomes `-62`. |

Sources: [ruy/mul_params.h:69-85](), [ruy/apply_multiplier.cc:26-44]()

---

# Page: Utilities & Support Libraries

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

# Page: Utility Headers: Macros, Size Utilities & Opt Set

# Utility Headers: Macros, Size Utilities & Opt Set

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/asm_helpers.h](ruy/asm_helpers.h)
- [ruy/check_macros.h](ruy/check_macros.h)
- [ruy/opt_set.h](ruy/opt_set.h)

</details>



Ruy utilizes a set of lightweight, internal utility headers to manage assertions, compile-time optimization flags, mathematical helpers, and tracing. These utilities are designed to be minimal, often avoiding heavy standard library dependencies to keep the library's footprint small and performance-focused.

## Assertion and Logging Macros

Ruy implements a self-contained set of macros for runtime checks and assertions in `ruy/check_macros.h`, providing functionality similar to `glog` without the external dependency [ruy/check_macros.h:16-19]().

### Core Macros
*   **`RUY_CHECK(condition)`**: Validates a condition at runtime in all build modes. If the condition is false, it prints the file, line, and failed expression to `stderr` and calls `abort()` [ruy/check_macros.h:71-78,110]().
*   **`RUY_DCHECK(condition)`**: A "Debug CHECK" that is only enabled when `NDEBUG` is not defined. In release builds, it is a no-op [ruy/check_macros.h:123-130]().
*   **Comparison Macros**: Ruy provides specialized comparison macros (e.g., `RUY_CHECK_EQ`, `RUY_CHECK_LT`, `RUY_DCHECK_NE`) which provide more detailed error messages by printing the actual values that caused the failure [ruy/check_macros.h:111-121]().

### Implementation Details
The comparison macros use a template-based `CheckImpl` function to handle different data types and provide string representations of values via the `ToString` helper struct [ruy/check_macros.h:31-69,80-100]().

| Macro Type | Variants | Description |
| :--- | :--- | :--- |
| **Basic** | `RUY_CHECK`, `RUY_DCHECK` | Evaluates a boolean expression. |
| **Equality** | `_EQ`, `_NE` | Checks `==` or `!=`. Prints values on failure. |
| **Relational** | `_GT`, `_GE`, `_LT`, `_LE` | Checks `>`, `>=`, `<`, `<=`. Prints values on failure. |

Sources: [ruy/check_macros.h:16-145]()

## Optimization Feature Flags (Opt Set)

The `ruy/opt_set.h` header defines a compile-time API for enabling or disabling specific optimizations. This is controlled primarily via the `RUY_OPT_SET` macro, which is a bitmask of various optimization bits [ruy/opt_set.h:19-23]().

### Available Optimization Bits
*   **`RUY_OPT_BIT_INTRINSICS` (0x1)**: Enables use of SIMD intrinsics [ruy/opt_set.h:24]().
*   **`RUY_OPT_BIT_ASM` (0x2)**: Enables use of hand-written assembly kernels [ruy/opt_set.h:25]().
*   **`RUY_OPT_BIT_TUNING` (0x4)**: Enables micro-architecture specific tuning (e.g., A55-specific paths) [ruy/opt_set.h:26]().
*   **`RUY_OPT_BIT_FAT_KERNEL` (0x8)**: Controls whether to use "fat" kernels that handle multiple cases [ruy/opt_set.h:27]().
*   **`RUY_OPT_BIT_FRACTAL_*`**: Controls the `BlockMap` traversal order (Z-order, U-order, or Hilbert curve) [ruy/opt_set.h:34-36]().
*   **`RUY_OPT_BIT_PREFETCH_*`**: Controls the insertion of prefetch instructions for loads and stores [ruy/opt_set.h:32-33]().

### Logic Flow for Optimization Selection

The following diagram illustrates how the `RUY_OPT(X)` macro determines if a feature is enabled based on the bitmask.

**Optimization Bitmask Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserDefine["User defines RUY_OPT_SET at compile time"]
        DefaultOpt["Default: All optimizations enabled (~0)"]
        BenchmarkOpt["Benchmark Mode: Disable PREFETCH_LOAD"]
    end

    subgraph "Code Entity Space"
        RUY_OPT_SET["RUY_OPT_SET (Bitmask)"]
        RUY_OPT_BIT_ASM["RUY_OPT_BIT_ASM (0x2)"]
        RUY_OPT_BIT_FAT_KERNEL["RUY_OPT_BIT_FAT_KERNEL (0x8)"]
        RUY_OPT_MACRO["RUY_OPT(X) macro"]
    end

    UserDefine --> RUY_OPT_SET
    DefaultOpt --> RUY_OPT_SET
    BenchmarkOpt --> RUY_OPT_SET
    RUY_OPT_SET --> RUY_OPT_MACRO
    RUY_OPT_BIT_ASM --> RUY_OPT_MACRO
    RUY_OPT_BIT_FAT_KERNEL --> RUY_OPT_MACRO
    RUY_OPT_MACRO -- "Returns True/False" --> KernelSelection["Kernel/Assembly Dispatch"]
```
Sources: [ruy/opt_set.h:19-51]()

## Inline Assembly Helpers

The `ruy/asm_helpers.h` header provides macros to make inline assembly more maintainable and integrated with the `RUY_OPT_SET` flags [ruy/asm_helpers.h:16-19]().

### Prefetch Control
Ruy provides specific wrappers for prefetch instructions. These allow the compiler to strip prefetch instructions entirely if the corresponding bit is not set in `RUY_OPT_SET`, which is useful for benchmarking where prefetching can sometimes mask performance regressions [ruy/asm_helpers.h:23-37]().

*   **`RUY_PREFETCH_LOAD(X)`**: Expands to `X` if `RUY_OPT(PREFETCH_LOAD)` is true; otherwise expands to nothing [ruy/asm_helpers.h:25-29]().
*   **`RUY_PREFETCH_STORE(X)`**: Expands to `X` if `RUY_OPT(PREFETCH_STORE)` is true; otherwise expands to nothing [ruy/asm_helpers.h:33-37]().

### Stringification
The header also includes standard stringification macros used when building assembly blocks:
*   `RUY_STR(s)`
*   `RUY_STR_UNEXPANDED(s)` [ruy/asm_helpers.h:40-41]()

Sources: [ruy/asm_helpers.h:16-43]()

## Size Utilities and Power-of-Two Helpers

While the file content for `size_util.h` was not fully provided in the source context, it is used throughout the library for power-of-two calculations, alignment checks, and rounding up to SIMD register widths.

## SidePair Container

The `SidePair<T>` template (found in `ruy/side_pair.h`) is a specialized container used to store values associated with the "LHS" (Left-Hand Side) and "RHS" (Right-Hand Side) of a matrix multiplication. This is a recurring pattern in Ruy's middle-end and back-end to handle symmetric operations on both input matrices.

**SidePair Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        MatrixInputs["Matrix Multiplication Inputs"]
        LHS_Logic["Left-Hand Side Logic"]
        RHS_Logic["Right-Hand Side Logic"]
    end

    subgraph "Code Entity Space"
        SidePair["SidePair&lt;T&gt;"]
        Side_kLhs["Side::kLhs"]
        Side_kRhs["Side::kRhs"]
        operator_index["operator[](Side side)"]
    end

    MatrixInputs --> SidePair
    LHS_Logic --> Side_kLhs
    RHS_Logic --> Side_kRhs
    Side_kLhs --> operator_index
    Side_kRhs --> operator_index
    operator_index --> SidePair
```

## Lightweight Tracing

Ruy includes a tracing system in `trace.h` and `trace.cc`. This is used for low-overhead debugging of the execution flow, particularly in multi-threaded scenarios where standard logging might significantly alter timing or cause deadlocks. It allows recording events into a circular buffer that can be inspected after a crash or at the end of a run.

---

# Page: CPU Cache Parameters & Denormal Handling

# CPU Cache Parameters & Denormal Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/cpu_cache_params.h](ruy/cpu_cache_params.h)
- [ruy/denormal.cc](ruy/denormal.cc)
- [ruy/denormal.h](ruy/denormal.h)
- [ruy/pmu.cc](ruy/pmu.cc)
- [ruy/pmu.h](ruy/pmu.h)
- [ruy/thread_pool.cc](ruy/thread_pool.cc)

</details>



This section details the mechanisms ruy uses to adapt to CPU memory hierarchies and manage floating-point state during execution. The `CpuCacheParams` structure provides the `BlockMap` with the necessary metrics to make tiling decisions that maximize cache locality. Simultaneously, the denormal handling logic ensures consistent performance by preventing the high latency associated with processing denormal (subnormal) floating-point numbers.

## CPU Cache Parameters

The `CpuCacheParams` structure encapsulates the memory hierarchy characteristics of the host CPU. These parameters are used by the middle-end (specifically the `BlockMap`) to determine optimal tile sizes for matrix multiplication, ensuring that data fits within specific cache levels to minimize DRAM traffic.

### Cache Level Definitions
Ruy distinguishes between two primary categories of cache:

1.  **Local Cache**: A cache level dedicated to a single CPU core (e.g., L1 or L2). In SMT (HyperThreading) scenarios, this may be shared between logical processors but is private to the physical core [ruy/cpu_cache_params.h:23-29]().
2.  **Last Level Cache (LLC)**: A higher-level cache typically shared among multiple CPU cores (e.g., L3). Ruy uses this terminology to avoid ambiguity across different SoC architectures where "shared" might have varying scopes [ruy/cpu_cache_params.h:31-44]().

### Handling Heterogeneous Architectures
On asymmetric systems (such as ARM big.LITTLE), different cores may have different cache sizes. Ruy adopts a conservative strategy by storing the **minimum** value across all cores [ruy/cpu_cache_params.h:53-60](). This prevents over-estimation if a thread is migrated from a "big" core to a "LITTLE" core during execution.

### Data Structure: CpuCacheParams
Defined in [ruy/cpu_cache_params.h:72-79](), the structure holds:

| Field | Type | Description |
| :--- | :--- | :--- |
| `local_cache_size` | `int` | Minimum size in bytes of the core-local cache (typically L2). |
| `last_level_cache_size` | `int` | Minimum size in bytes of the shared last-level cache (typically L3). |

### Code Entity Map: Cache Parameters
The following diagram shows how cache parameters flow from detection to the tiling logic.

**Figure 1: Cache Parameter Data Flow**
```mermaid
graph TD
    subgraph "Hardware Detection"
        A["cpuinfo library"] --> B["ruy::CtxImpl"]
    end

    subgraph "Parameter Storage"
        B --> C["ruy::CpuCacheParams"]
        C --> D["local_cache_size"]
        C --> E["last_level_cache_size"]
    end

    subgraph "Tiling Logic"
        D --> F["ruy::BlockMap"]
        E --> F
        F --> G["Tile Size Decisions"]
    end
```
Sources: [ruy/cpu_cache_params.h:19-81]().

---

## Denormal Handling

In floating-point arithmetic, "denormal" (or subnormal) numbers are values smaller than the smallest normal number. Many CPUs process these numbers using microcode or specialized exception handlers, which can be orders of magnitude slower than standard hardware floating-point paths.

Ruy provides `ScopedSuppressDenormals` to manage the Floating Point Unit (FPU) state, ensuring that denormals are "flushed to zero" (FTZ) and treated as zero (DAZ) during kernel execution to maintain high performance.

### Scoped Suppression
The `ScopedSuppressDenormals` class uses an RAII (Resource Acquisition Is Initialization) pattern:
*   **Constructor**: Saves the current FPU state and enables suppression bits [ruy/denormal.cc:115-118]().
*   **Destructor**: Restores the original FPU state to avoid side effects in the caller's environment [ruy/denormal.cc:120-120]().

### Platform-Specific Implementation
The implementation interacts directly with hardware registers or system intrinsics depending on the architecture:

| Architecture | Mechanism | Register / Bitmask |
| :--- | :--- | :--- |
| **x86 / x86_64** | `_mm_getcsr` / `_mm_setcsr` | `0x8040` (FTZ/DAZ) [ruy/denormal.cc:76-76]() |
| **ARM (32-bit)** | `VMRS` / `VMSR` | `fpscr` bit `0x1000000` [ruy/denormal.cc:99-99]() |
| **ARM64** | `MRS` / `MSR` | `fpcr` bits `0x1000000` and `0x80000` [ruy/denormal.cc:108-109]() |

### Integration in ThreadPool
Ruy ensures that every worker thread in the `ThreadPool` has denormals suppressed before it begins executing tasks. This is handled within the worker thread's entry point.

**Figure 2: Denormal Suppression in Worker Threads**
```mermaid
sequenceDiagram
    participant W as ruy::Thread
    participant S as ruy::ScopedSuppressDenormals
    participant F as Hardware FPU

    W->>W: ThreadFuncImpl()
    create participant S
    W->>S: Instantiate ScopedSuppressDenormals
    S->>F: get_fpu_state()
    S->>F: disable_fpu_denormals()
    
    loop While HasWork
        W->>W: task_->Run()
    end

    W->>S: Destroy (Out of Scope)
    S->>F: set_fpu_state(restore_)
```
Sources: [ruy/thread_pool.cc:141-151](), [ruy/denormal.cc:115-120]().

---

## Performance Monitoring Unit (PMU) Integration

Ruy includes utilities to interface with the Linux `perf_event` subsystem to measure the effectiveness of cache-aware tiling and identify bottlenecks.

### PmuEvents and PerfEvent
The `PmuEvents` class provides a high-level interface to record hardware counters [ruy/pmu.h:23-42](). On Linux, it utilizes the `perf_event_open` syscall to track raw ARM PMUv3 events [ruy/pmu.cc:51-51]().

Key metrics tracked include:
*   **Cache Refills**: `L1D_CACHE_REFILL`, `L2D_CACHE_REFILL`, `L3D_CACHE_REFILL` [ruy/pmu.cc:189-191]().
*   **Stalls**: `STALL_FRONTEND`, `STALL_BACKEND` [ruy/pmu.cc:195-196]().
*   **Branching**: `BR_MIS_PRED` [ruy/pmu.cc:197-197]().

These counters are instrumental in verifying that the parameters provided in `CpuCacheParams` lead to the expected reduction in cache misses.

Sources: [ruy/pmu.h:23-42](), [ruy/pmu.cc:39-94](), [ruy/pmu.cc:110-184]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/BUILD](ruy/BUILD)
- [ruy/apply_multiplier.cc](ruy/apply_multiplier.cc)
- [ruy/apply_multiplier_test.cc](ruy/apply_multiplier_test.cc)
- [ruy/build_defs.bzl](ruy/build_defs.bzl)
- [ruy/build_defs.oss.bzl](ruy/build_defs.oss.bzl)
- [ruy/context.cc](ruy/context.cc)
- [ruy/context.h](ruy/context.h)
- [ruy/context_test.cc](ruy/context_test.cc)
- [ruy/create_trmul_params.h](ruy/create_trmul_params.h)
- [ruy/ctx.cc](ruy/ctx.cc)
- [ruy/ctx.h](ruy/ctx.h)
- [ruy/ctx_impl.h](ruy/ctx_impl.h)
- [ruy/ctx_test.cc](ruy/ctx_test.cc)
- [ruy/have_built_path_for.h](ruy/have_built_path_for.h)
- [ruy/kernel.h](ruy/kernel.h)
- [ruy/kernel_arm.h](ruy/kernel_arm.h)
- [ruy/kernel_arm32.cc](ruy/kernel_arm32.cc)
- [ruy/kernel_arm64.cc](ruy/kernel_arm64.cc)
- [ruy/kernel_avx.cc](ruy/kernel_avx.cc)
- [ruy/kernel_avx2_fma.cc](ruy/kernel_avx2_fma.cc)
- [ruy/kernel_avx512.cc](ruy/kernel_avx512.cc)
- [ruy/kernel_x86.h](ruy/kernel_x86.h)
- [ruy/mat.h](ruy/mat.h)
- [ruy/matrix.h](ruy/matrix.h)
- [ruy/matrix_test.cc](ruy/matrix_test.cc)
- [ruy/mul_params.h](ruy/mul_params.h)
- [ruy/mul_params_test.cc](ruy/mul_params_test.cc)
- [ruy/pack_arm.cc](ruy/pack_arm.cc)
- [ruy/path.h](ruy/path.h)
- [ruy/platform.h](ruy/platform.h)
- [ruy/prepare_packed_matrices.cc](ruy/prepare_packed_matrices.cc)
- [ruy/side_pair.h](ruy/side_pair.h)
- [ruy/strategy_controls.h](ruy/strategy_controls.h)
- [ruy/test.h](ruy/test.h)
- [ruy/trmul.cc](ruy/trmul.cc)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the ruy library. It serves as a technical reference for engineers to map natural language concepts to specific code entities and implementation details.

## Core Architectural Terms

### Matrix Types (Mat, EMat, PMat, PEMat)
Ruy uses a specific naming convention for its internal matrix representations to distinguish between templated, type-erased, and packed states.

| Prefix | Meaning | Description |
| :--- | :--- | :--- |
| **Matrix** | User-facing | The public `ruy::Matrix<T>` type [ruy/matrix.h:30-35](). |
| **Mat** | Internal Templated | Internal counterpart to `Matrix<T>`, used in the front-end and back-end [ruy/mat.h:124-130](). |
| **EMat** | Type-Erased | "E" for Erased. Stores `void*` and a runtime type enum. Used in the middle-end [ruy/mat.h:26-29](). |
| **PMat** | Packed Templated | "P" for Packed. Represents a matrix reordered for SIMD efficiency [ruy/mat.h:30-31](). |
| **PEMat** | Packed Type-Erased | A type-erased version of a packed matrix [ruy/mat.h:38-38](). |

**Sources:** [ruy/mat.h:16-89]()

### Path
A `ruy::Path` is a bitfield enum representing a specific hardware instruction set or implementation strategy (e.g., `kNeon`, `kAvx512`, `kStandardCpp`). Ruy selects the "most significant" path at runtime based on both compiled-in support and CPU detection [ruy/ctx.cc:175-178]().

**Sources:** [ruy/path.h:21-45](), [ruy/ctx.cc:94-146]()

### Tuning
A `ruy::Tuning` enum (e.g., `kGeneric`, `kA55ish`) provides micro-architectural hints to kernels. Unlike `Path`, which dictates the instruction set, `Tuning` dictates how those instructions are scheduled or which specific kernel variant is executed for optimal performance on a specific CPU core [ruy/trmul.cc:90-91]().

**Sources:** [ruy/tune.h:24-35](), [ruy/trmul.cc:58-75]()

---

## System Mapping: Concept to Code

The following diagram bridges the natural language concepts of ruy's execution pipeline to the specific classes and functions defined in the codebase.

### Data Flow and Entity Mapping
```mermaid
graph TD
    subgraph "Front-End (Templated Space)"
        API["ruy::Mul"] -- "1. Validate & Type-Erase" --> FE["CreateTrMulParams"]
        FE -- "2. Select Path" --> Select["Ctx::SelectPath"]
    end

    subgraph "Middle-End (Type-Erased Space)"
        Select -- "3. Dispatch" --> TM["TrMul"]
        TM -- "4. Schedule" --> BM["BlockMap"]
        BM -- "5. Execute Task" --> TMT["TrMulTask::Run"]
    end

    subgraph "Back-End (SIMD Space)"
        TMT -- "6. Reorder Data" --> RP["RunPack"]
        TMT -- "7. Compute" --> RK["RunKernel"]
        RK -- "8. ISA Specific" --> K8["Kernel8bitNeon / Kernel8bitAvx512"]
    end

    API_Type["Matrix&lt;T&gt;"] -.-> API
    Params_Type["TrMulParams"] -.-> TM
    Task_Entity["Task"] -.-> TMT
```
**Sources:** [ruy/ruy.h:24-50](), [ruy/trmul.cc:58-119](), [ruy/create_trmul_params.h:120-144](), [ruy/mat.h:48-73]()

---

## Technical Glossary

### BlockMap
The `BlockMap` manages the tiling strategy for matrix multiplication. It divides the destination matrix into blocks (tiles) and determines the order in which these blocks are processed to maximize cache locality [ruy/trmul.cc:29-30](). It supports different traversal orders like linear or fractal.

**Sources:** [ruy/block_map.h:20-40](), [ruy/trmul.cc:91-104]()

### KernelLayout / FixedKernelLayout
Describes the small-scale block structure (tiling) required by a specific SIMD kernel. For example, an AVX-512 kernel might require data to be packed in $16 \times 16$ tiles to match its register width and unrolling factor [ruy/mat.h:152-170]().

**Sources:** [ruy/mat.h:152-170](), [ruy/kernel_x86.h:45-46]()

### Packing
The process of reordering source matrix data into a layout that matches the `KernelLayout`. This usually involves transposing small blocks and potentially converting data types (e.g., `uint8` to `int8`). Packing is performed by `RunPack` function pointers [ruy/create_trmul_params.h:137-140]().

**Sources:** [ruy/pack.h:25-40](), [ruy/trmul.cc:126-160]()

### SidePair
A utility container `SidePair<T>` that holds two instances of type `T`, one for the Left-Hand Side (LHS) and one for the Right-Hand Side (RHS) of the multiplication [ruy/side_pair.h:23-28]().

**Sources:** [ruy/side_pair.h:23-35]()

### TrMulParams
The central type-erased structure that carries all information needed by the middle-end (`TrMul`) to execute the operation. It includes pointers to the source matrices, destination matrix, packing functions, and the kernel function [ruy/trmul_params.h:30-60]().

**Sources:** [ruy/trmul_params.h:30-60](), [ruy/create_trmul_params.h:122-144]()

### Zero-Point
In quantized arithmetic, the `zero_point` is the value in the quantized domain that represents the real-world value $0$. Ruy handles `zero_point` offsets during packing and kernel execution to implement the affine quantization model [ruy/mul_params.h:60-75]().

**Sources:** [ruy/mul_params.h:60-80](), [ruy/kernel_avx512.cc:77-87]()

---

## Hardware Abstraction Mapping

This diagram illustrates how Ruy maps abstract hardware capabilities to concrete implementation files and macros.

```mermaid
graph LR
    subgraph "Logic"
        PD["Path Detection"]
        HB["HaveBuiltPathFor..."]
    end

    subgraph "ARM Support"
        NEON["Path::kNeon"] --> ARM_K["kernel_arm64.cc"]
        DOT["Path::kNeonDotprod"] --> ARM_K
        ARM_M["RUY_PLATFORM_NEON"]
    end

    subgraph "x86 Support"
        AVX2["Path::kAvx2Fma"] --> X86_K2["kernel_avx2_fma.cc"]
        AVX512["Path::kAvx512"] --> X86_K5["kernel_avx512.cc"]
        X86_M["RUY_PLATFORM_AVX512"]
    end

    PD --> NEON
    PD --> AVX2
    HB --> AVX512
```
**Sources:** [ruy/platform.h:87-153](), [ruy/ctx.cc:109-135](), [ruy/kernel_x86.h:32-40](), [ruy/kernel_arm.h:25-35]()