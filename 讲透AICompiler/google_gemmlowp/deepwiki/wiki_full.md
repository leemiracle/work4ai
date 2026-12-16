# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eight_bit_int_gemm/eight_bit_int_gemm.cc](eight_bit_int_gemm/eight_bit_int_gemm.cc)
- [internal/block_params.h](internal/block_params.h)
- [internal/common.h](internal/common.h)
- [internal/compute.h](internal/compute.h)
- [internal/multi_thread_gemm.h](internal/multi_thread_gemm.h)
- [internal/single_thread_gemm.h](internal/single_thread_gemm.h)
- [meta/multi_thread_gemm.h](meta/multi_thread_gemm.h)
- [public/gemmlowp.h](public/gemmlowp.h)
- [scripts/ci-test.sh](scripts/ci-test.sh)
- [test/benchmark.cc](test/benchmark.cc)
- [test/correctness_meta_gemm.cc](test/correctness_meta_gemm.cc)

</details>



## Purpose and Scope

gemmlowp is a low-precision General Matrix Multiply (GEMM) library specifically designed for mobile and embedded devices. It specializes in efficient 8-bit integer matrix multiplication operations with extensive platform-specific optimizations for ARM NEON, Intel SSE, and MIPS MSA architectures. The library provides both single-threaded and multi-threaded execution engines with cache-aware blocking strategies to maximize performance on resource-constrained hardware.

For detailed information about building and installation, see [Getting Started](#2). For in-depth coverage of the execution pipeline, see [Data Processing Pipeline](#4). For platform-specific kernel optimizations, see [Kernel System](#6).

Sources: [public/gemmlowp.h:1-87](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:1-50](), [internal/common.h:15-40]()

## High-Level System Architecture

The gemmlowp library is organized around a modular architecture with distinct layers for public APIs, core execution engines, and platform-specific optimizations:

```mermaid
graph TB
    subgraph "Public Interface Layer"
        PUB["public/gemmlowp.h<br/>GemmWithOutputPipeline"]
        EBI["eight_bit_int_gemm.cc<br/>EightBitIntGemm"]
    end
    
    subgraph "Core Execution Engines"
        CTX["GemmContext<br/>Thread Management"]
        STG["SingleThreadGemm<br/>Basic Execution"]
        MTG["MultiThreadGemm<br/>Parallel Execution"]
    end
    
    subgraph "Data Processing Pipeline"
        PACK["PackLhs/PackRhs<br/>Data Layout Optimization"]
        COMP["Compute<br/>Kernel Orchestration"] 
        UNPACK["UnpackResult<br/>Output Processing"]
        OUTPUT["OutputPipeline<br/>Quantization & Transforms"]
    end
    
    subgraph "Platform Optimizations"
        KERN["KernelBase<br/>Abstract Interface"]
        NEON["NEON Kernels<br/>ARM Optimization"]
        SSE["SSE Kernels<br/>x86 Optimization"] 
        MSA["MSA Kernels<br/>MIPS Optimization"]
    end
    
    subgraph "Mathematical Foundation"
        FP["FixedPoint<br/>SIMD Math Operations"]
        BLOCK["BlockParams<br/>Cache-Aware Blocking"]
    end
    
    PUB --> CTX
    EBI --> CTX
    CTX --> STG
    CTX --> MTG
    
    STG --> PACK
    MTG --> PACK
    PACK --> COMP
    COMP --> UNPACK
    UNPACK --> OUTPUT
    
    COMP --> KERN
    KERN --> NEON
    KERN --> SSE  
    KERN --> MSA
    
    NEON --> FP
    SSE --> FP
    MSA --> FP
    
    STG --> BLOCK
    MTG --> BLOCK
```

Sources: [public/gemmlowp.h:26-85](), [internal/multi_thread_gemm.h:542-575](), [internal/single_thread_gemm.h:41-60]()

## GEMM Execution Flow

The library implements a sophisticated execution pipeline that processes matrix multiplication through four distinct stages:

```mermaid
flowchart TD
    START["Matrix Multiplication Request"] --> DISPATCH["DispatchGemmShape<br/>Shape Analysis & Routing"]
    
    DISPATCH --> THREAD{{"HowManyThreads<br/>Threading Decision"}}
    THREAD -->|"Single Thread"| STG["SingleThreadGemm<br/>internal/single_thread_gemm.h"]
    THREAD -->|"Multi Thread"| MTG["MultiThreadGemm<br/>internal/multi_thread_gemm.h"]
    
    subgraph "Core Processing Pipeline"
        P1["PackLhs/PackRhs<br/>Data Layout Optimization"]
        P2["Compute<br/>Cache-Friendly Kernel Execution"]
        P3["UnpackResult<br/>Accumulator Processing"]
        P4["OutputPipeline<br/>Quantization & Activation"]
        
        P1 --> P2 --> P3 --> P4
    end
    
    STG --> P1
    MTG --> P1
    
    P2 --> KERNEL["KernelBase::Run<br/>Platform-Specific Execution"]
    
    KERNEL --> ARCH{{"Architecture Detection"}}
    ARCH -->|"ARM"| NEON["NEON Kernels<br/>64-bit Vector Operations"]
    ARCH -->|"x86"| SSE["SSE4 Kernels<br/>128-bit Vector Operations"]  
    ARCH -->|"MIPS"| MSA["MSA Kernels<br/>128-bit Vector Operations"]
    
    NEON --> SIMD["FixedPoint SIMD Math<br/>Low-Precision Arithmetic"]
    SSE --> SIMD
    MSA --> SIMD
    
    P4 --> RESULT["Output Matrix<br/>Final Result"]
```

Sources: [internal/single_thread_gemm.h:66-153](), [internal/multi_thread_gemm.h:636-717](), [internal/compute.h:51-114]()

## Multi-Threading Architecture

gemmlowp implements a sophisticated multi-threading system built around worker pools and task distribution:

| Component | Class/Function | File Location | Purpose |
|-----------|----------------|---------------|---------|
| Context Management | `GemmContext` | `public/gemmlowp.h:26` | Global configuration and thread pool access |
| Thread Pool | `WorkersPool` | `multi_thread_gemm.h:365-456` | Manages worker thread lifecycle |
| Synchronization | `BlockingCounter` | `multi_thread_gemm.h:147-210` | Coordinates task completion |
| Task Execution | `GemmWithPackedRhsTask` | `multi_thread_gemm.h:466-536` | Encapsulates per-thread GEMM work |
| Worker Management | `Worker` | `multi_thread_gemm.h:221-356` | Individual worker thread implementation |

The multi-threading system uses a hybrid busy-wait/passive-wait strategy through `WaitForVariableChange` [multi_thread_gemm.h:111-137]() to optimize for both low-latency task resumption and power efficiency.

Sources: [internal/multi_thread_gemm.h:365-575](), [public/gemmlowp.h:26]()

## Cache-Aware Blocking Strategy

The library implements a two-level cache hierarchy optimization through the `BlockParams` system:

```mermaid
graph TD
    INPUT["Matrix Dimensions<br/>rows × cols × depth"] --> ANALYSIS["BlockParams::Init<br/>Cache Analysis"]
    
    ANALYSIS --> L2["L2 Block Calculation<br/>FindL2BlockSizes"]
    ANALYSIS --> L1["L1 Block Calculation<br/>FindL1BlockSizes"]
    
    L2 --> L2PARAMS["L2 Parameters<br/>l2_rows, l2_cols, l2_depth"]
    L1 --> L1PARAMS["L1 Parameters<br/>l1_rows, l1_cols, l1_depth"]
    
    subgraph "Cache Configuration"
        CACHECONFIG["kDefaultL1CacheSize<br/>kDefaultL2CacheSize<br/>kDefaultL2RhsFactor"]
    end
    
    CACHECONFIG --> L2
    CACHECONFIG --> L1
    
    L2PARAMS --> EXEC["Execution Engine<br/>Cache-Friendly Processing"]
    L1PARAMS --> EXEC
```

The blocking strategy optimizes memory access patterns by:
- **L2 Blocking**: Large blocks sized to fit in last-level cache (typically 384KB-4MB)
- **L1 Blocking**: Small blocks sized to fit in L1 cache (typically 16KB-32KB) 
- **Register Blocking**: Kernel-level blocks sized to fit in SIMD registers

Sources: [internal/block_params.h:45-142](), [internal/common.h:58-100]()

## Key Programming Interfaces

The library provides two primary programming interfaces:

### Core GEMM Interface (`public/gemmlowp.h`)
- `GemmWithOutputPipeline`: Template-based interface with flexible output processing
- `Gemm`: Simplified interface for basic quantized operations
- `GemmContext`: Configuration and thread management

### Eight-bit Integer Interface (`eight_bit_int_gemm.cc`)
- `EightBitIntGemm`: C-style API for 8-bit integer operations with quantized outputs
- `SetMaxNumThreads`: Global thread configuration
- `FreePersistentResources`: Memory management

Both interfaces ultimately route through the same core execution engines but provide different levels of abstraction and type safety.

Sources: [public/gemmlowp.h:28-83](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:301-415]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [BUILD](BUILD)
- [Makefile.travis](Makefile.travis)
- [WORKSPACE](WORKSPACE)
- [contrib/CMakeLists.txt](contrib/CMakeLists.txt)
- [flags.bzl](flags.bzl)

</details>



This page provides a practical guide to building, installing, and using the gemmlowp library. It covers the essential steps needed to integrate gemmlowp into your project and perform basic matrix multiplication operations.

For detailed information about the internal architecture and advanced features, see [Core Architecture](#3). For comprehensive API documentation, see [Public APIs](#7). For development and testing workflows, see [Development and Testing](#8).

## Prerequisites and System Requirements

Gemmlowp is designed to be a self-contained, header-only library with minimal dependencies. The library supports multiple build systems and cross-platform compilation.

**Build System Requirements:**
- Bazel (recommended) or CMake 3.7+
- C++11 compatible compiler
- POSIX-compliant threading library (pthread on most platforms)

**Platform Support:**
- Linux (x86, ARM, MIPS)
- Android (ARM, x86)
- Windows (x86, with some limitations)
- macOS (x86, ARM)

Sources: [BUILD:1-25](), [contrib/CMakeLists.txt:5-31]()

## Build System Overview

Gemmlowp provides two primary build systems with different target structures:

```mermaid
graph TB
    subgraph "Bazel Build Targets"
        BG["gemmlowp<br/>Header-only library"]
        BF["fixedpoint<br/>SIMD math library"]
        B8["eight_bit_int_gemm<br/>Compiled library"]
        BP["profiler<br/>Profiling utilities"]
        BT["test<br/>Unit tests"]
        BB["benchmark<br/>Performance tests"]
    end
    
    subgraph "CMake Build Targets"
        CG["gemmlowp::gemmlowp<br/>INTERFACE target"]
        C8["gemmlowp::eight_bit_int_gemm<br/>Compiled library"]
        CT["test_gemmlowp<br/>Unit tests"]
        CB["benchmark<br/>Performance tests"]
    end
    
    subgraph "Library Components"
        PUB["public/*.h<br/>Main GEMM API"]
        EBI["eight_bit_int_gemm/*.h<br/>8-bit specialized API"]
        FIX["fixedpoint/*.h<br/>SIMD mathematics"]
        INT["internal/*.h<br/>Implementation details"]
        META["meta/*.h<br/>Template metaprogramming"]
        PROF["profiling/*.h<br/>Performance tools"]
    end
    
    BG --> PUB
    BG --> META
    BF --> FIX
    B8 --> EBI
    B8 --> BG
    BP --> PROF
    
    CG --> PUB
    CG --> META
    C8 --> EBI
    C8 --> CG
    
    style B8 fill:#e1f5fe
    style C8 fill:#e1f5fe
    style PUB fill:#f3e5f5
    style EBI fill:#f3e5f5
```

Sources: [BUILD:102-149](), [contrib/CMakeLists.txt:53-84]()

## Building with Bazel

Bazel is the primary build system for gemmlowp. The build configuration defines several key targets:

### Core Library Targets

```bash
# Build the main header-only library
bazel build //:gemmlowp

# Build the compiled 8-bit integer GEMM library
bazel build //:eight_bit_int_gemm

# Build the fixed-point mathematics library
bazel build //:fixedpoint

# Build profiling utilities
bazel build //:profiler
```

### Running Tests and Benchmarks

```bash
# Run the main test suite
bazel test //:test

# Run specific component tests
bazel test //:test_math_helpers
bazel test //:test_blocking_counter
bazel test //:test_allocator
bazel test //:test_fixedpoint

# Build and run benchmarks
bazel build //:benchmark
bazel run //:benchmark

# Profile-enabled benchmark
bazel build //:benchmark_profile
```

### Platform-Specific Configuration

The build system automatically detects platform-specific optimizations through configuration settings defined in [BUILD:10-23]():

- `android`: Cross-compilation for Android targets
- `windows`: Windows-specific build configuration

Sources: [BUILD:102-233](), [flags.bzl:1-12]()

## Building with CMake

CMake provides an alternative build system with package manager integration support:

### Basic CMake Build

```bash
# Configure the build
cmake -S contrib -B build -DCMAKE_INSTALL_PREFIX=install

# Build the library
cmake --build build

# Install headers and libraries
cmake --build build --target install

# Run tests (if BUILD_TESTING is ON)
ctest --test-dir build --output-on-failure
```

### CMake Target Structure

The CMake build creates two main targets:

```mermaid
graph LR
    subgraph "CMake Targets"
        INTERFACE["gemmlowp::gemmlowp<br/>INTERFACE target"]
        COMPILED["gemmlowp::eight_bit_int_gemm<br/>Compiled library"]
    end
    
    subgraph "Installation Structure"
        IHEADERS["include/gemmlowp/<br/>Header files"]
        ILIB["lib/<br/>Compiled libraries"]
        ICMAKE["lib/cmake/gemmlowp/<br/>Package config"]
    end
    
    INTERFACE --> IHEADERS
    COMPILED --> ILIB
    COMPILED --> ICMAKE
    
    style INTERFACE fill:#e8f5e8
    style COMPILED fill:#e1f5fe
```

### Integration with find_package

```cmake
# In your CMakeLists.txt
find_package(gemmlowp CONFIG REQUIRED)

# Link against the header-only interface
target_link_libraries(your_target gemmlowp::gemmlowp)

# Or link against the compiled 8-bit library
target_link_libraries(your_target gemmlowp::eight_bit_int_gemm)
```

Sources: [contrib/CMakeLists.txt:1-125](), [.travis.yml:26-36]()

## Library Architecture Overview

Gemmlowp is organized into distinct functional layers:

```mermaid
graph TB
    subgraph "Public Interface Layer"
        PUBAPI["public/gemmlowp.h<br/>Main GEMM interface"]
        EBIAPI["eight_bit_int_gemm/<br/>Specialized 8-bit API"]
    end
    
    subgraph "Mathematical Foundation"
        FIXPOINT["fixedpoint/fixedpoint.h<br/>SIMD arithmetic"]
        MATH["fixedpoint/<br/>Mathematical functions"]
    end
    
    subgraph "Core Implementation"
        INTERNAL["internal/<br/>GEMM engine"]
        KERNELS["internal/<br/>Platform kernels"]
        BLOCKING["internal/<br/>Cache blocking"]
    end
    
    subgraph "Metaprogramming"
        META["meta/<br/>Template utilities"]
        TRAITS["meta/<br/>Type traits"]
    end
    
    subgraph "Development Tools"
        PROFILING["profiling/<br/>Performance analysis"]
        TESTING["test/<br/>Validation framework"]
    end
    
    PUBAPI --> INTERNAL
    EBIAPI --> INTERNAL
    INTERNAL --> FIXPOINT
    INTERNAL --> META
    KERNELS --> MATH
    
    style PUBAPI fill:#f3e5f5
    style EBIAPI fill:#f3e5f5
    style FIXPOINT fill:#e8f5e8
    style INTERNAL fill:#e1f5fe
```

Sources: [BUILD:26-101](), [contrib/CMakeLists.txt:33-74]()

## Basic Usage Patterns

### Using the Header-Only Interface

For most applications, the header-only interface provides sufficient functionality:

```cpp
#include "public/gemmlowp.h"

// The library provides template-based matrix multiplication
// See Public APIs documentation for detailed usage examples
```

### Using the Eight-Bit Integer GEMM

For optimized 8-bit integer operations, use the compiled library:

```cpp
#include "eight_bit_int_gemm/eight_bit_int_gemm.h"

// Specialized API for 8-bit quantized neural network operations
// Provides multiple output formats and optimized kernels
```

### Fixed-Point Mathematics

For custom SIMD operations:

```cpp
#include "fixedpoint/fixedpoint.h"

// SIMD-optimized fixed-point arithmetic operations
// Cross-platform abstraction over NEON, SSE, MSA
```

For detailed usage examples and API documentation, see [Basic Usage Examples](#2.3) and [Public APIs](#7).

Sources: [BUILD:55-83](), [BUILD:102-139]()

## Verification and Testing

### Running the Test Suite

Verify your build with the comprehensive test suite:

```bash
# Bazel
bazel test //:test

# CMake
ctest --test-dir build
```

### Performance Benchmarking

Evaluate performance on your target platform:

```bash
# Bazel
bazel run //:benchmark

# CMake  
./build/benchmark
```

The benchmark utility tests various matrix sizes and provides performance metrics for your specific hardware configuration.

Sources: [BUILD:151-232](), [contrib/CMakeLists.txt:86-124]()

## Next Steps

After successfully building gemmlowp:

1. **Learn the Core APIs**: Review [Public APIs](#7) for comprehensive interface documentation
2. **Understand the Architecture**: Read [Core Architecture](#3) for implementation details  
3. **Explore Advanced Features**: See [Mathematical Foundation](#5) for SIMD optimizations
4. **Platform-Specific Optimizations**: Check [Kernel System](#6) for hardware-specific implementations
5. **Development Workflow**: Reference [Development and Testing](#8) for contribution guidelines

For immediate hands-on experience, proceed to [Basic Usage Examples](#2.3) which demonstrates practical matrix multiplication scenarios.

---

# Page: Building with Bazel

# Building with Bazel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [WORKSPACE](WORKSPACE)
- [flags.bzl](flags.bzl)

</details>



This page provides comprehensive instructions for building gemmlowp using the Bazel build system. It covers the available build targets, platform-specific configurations, and dependency relationships within the build system. For alternative build methods using CMake, see [Building with CMake](#2.2).

## Prerequisites

To build gemmlowp with Bazel, you need:

- Bazel installed (version compatible with the repository)
- A C++ compiler supporting C++11 or later
- Platform-specific dependencies (pthread on Unix-like systems)

## Build Target Architecture

The gemmlowp Bazel build system is organized into several primary targets with specific purposes and dependencies.

### Target Hierarchy Overview

```mermaid
graph TB
    subgraph "Core Libraries"
        fixedpoint["fixedpoint<br/>Fixed-point arithmetic"]
        gemmlowp["gemmlowp<br/>Core GEMM library"]
        eight_bit["eight_bit_int_gemm<br/>8-bit integer GEMM"]
        profiler["profiler<br/>Profiling utilities"]
    end
    
    subgraph "File Groups"
        priv_headers["gemmlowp_private_headers<br/>Internal headers"]
        pub_headers["gemmlowp_public_headers<br/>Public API headers"]
        eight_headers["eight_bit_int_gemm_headers<br/>8-bit GEMM headers"]
        test_headers["gemmlowp_test_headers<br/>Test framework headers"]
    end
    
    subgraph "Executables"
        test["test<br/>Main unit tests"]
        benchmark["benchmark<br/>Performance benchmarks"]
        benchmark_profile["benchmark_profile<br/>Profiled benchmarks"]
        test_math["test_math_helpers<br/>Math utilities tests"]
        test_blocking["test_blocking_counter<br/>Threading tests"]
        test_alloc["test_allocator<br/>Memory tests"]
        test_fixed["test_fixedpoint<br/>Fixed-point tests"]
    end
    
    fixedpoint --> gemmlowp
    gemmlowp --> eight_bit
    
    priv_headers --> gemmlowp
    pub_headers --> gemmlowp
    eight_headers --> eight_bit
    test_headers --> test
    
    eight_bit --> test
    eight_bit --> benchmark
    eight_bit --> benchmark_profile
```

Sources: [BUILD:1-233]()

### Primary Build Targets

| Target | Purpose | Type |
|--------|---------|------|
| `fixedpoint` | Fixed-point arithmetic library | `cc_library` |
| `gemmlowp` | Core GEMM functionality | `cc_library` |
| `eight_bit_int_gemm` | 8-bit integer matrix multiplication | `cc_library` |
| `profiler` | Performance profiling utilities | `cc_library` |
| `test` | Comprehensive unit test suite | `cc_test` |
| `benchmark` | Performance benchmarking binary | `cc_binary` |

Sources: [BUILD:102-149](), [BUILD:152-232]()

## Basic Build Commands

### Building Core Libraries

To build the main gemmlowp library:
```bash
bazel build //:gemmlowp
```

To build the 8-bit integer GEMM library:
```bash
bazel build //:eight_bit_int_gemm
```

To build the fixed-point arithmetic library:
```bash
bazel build //:fixedpoint
```

### Running Tests

Execute the main test suite:
```bash
bazel test //:test
```

Run specific component tests:
```bash
bazel test //:test_fixedpoint
bazel test //:test_math_helpers
bazel test //:test_blocking_counter
bazel test //:test_allocator
```

### Building Benchmarks

Build the performance benchmark:
```bash
bazel build //:benchmark
```

Build the profiled benchmark version:
```bash
bazel build //:benchmark_profile
```

Sources: [BUILD:152-232]()

## Platform-Specific Configuration

The build system includes platform-specific configurations that are automatically applied based on the target platform.

### Platform Detection and Flags

```mermaid
graph LR
    build_request["Build Request"] --> platform_detect["Platform Detection"]
    
    platform_detect --> windows_check["windows config"]
    platform_detect --> android_check["android config"] 
    platform_detect --> default_check["default platform"]
    
    windows_check --> windows_flags["No pthread linking"]
    android_check --> android_flags["No pthread linking"]
    default_check --> default_flags["Link pthread"]
    
    windows_flags --> lib_linkopts["LIB_LINKOPTS"]
    android_flags --> lib_linkopts
    default_flags --> lib_linkopts
    
    lib_linkopts --> final_binary["Final Binary/Library"]
```

Sources: [BUILD:10-22](), [flags.bzl:1-12]()

### Platform-Specific Build Options

The build system automatically handles platform differences:

- **Windows** (`x64_windows`): No pthread linking required
- **Android**: Uses Android-specific crosstool, no pthread linking
- **Unix-like systems**: Links against pthread library

These configurations are defined in [BUILD:10-22]() and implemented through the flags system in [flags.bzl:4-10]().

## Build Configuration Files

### File Organization Strategy

```mermaid
graph TB
    subgraph "Header Organization"
        fixedpoint_h["fixedpoint/*.h<br/>Fixed-point headers"]
        internal_h["internal/*.h<br/>Internal implementation"]
        meta_h["meta/*.h<br/>Meta-programming"]
        public_h["public/*.h<br/>Public API"]
        profiling_h["profiling/*.h<br/>Profiling system"]
        eight_bit_h["eight_bit_int_gemm/*.h<br/>8-bit GEMM API"]
        test_h["test/*.h<br/>Test framework"]
    end
    
    subgraph "Source Organization"
        eight_bit_cc["eight_bit_int_gemm/*.cc<br/>Implementation sources"]
    end
    
    subgraph "Filegroups"
        private_group["gemmlowp_private_headers"]
        public_group["gemmlowp_public_headers"]
        eight_group["eight_bit_int_gemm_headers"]
        test_group["gemmlowp_test_headers"]
    end
    
    fixedpoint_h --> private_group
    internal_h --> private_group
    meta_h --> public_group
    public_h --> public_group
    profiling_h --> public_group
    eight_bit_h --> eight_group
    test_h --> test_group
    
    private_group --> gemmlowp_lib["gemmlowp library"]
    public_group --> gemmlowp_lib
    eight_group --> eight_bit_lib["eight_bit_int_gemm library"]
    eight_bit_cc --> eight_bit_lib
```

Sources: [BUILD:26-100]()

### Compiler and Linker Options

The build system applies specific compiler and linker options:

- **Library Compilation Options**: Defined in `LIB_COPTS` [flags.bzl:2]()
- **Library Linking Options**: Platform-conditional pthread linking [flags.bzl:4-8]()
- **Binary Linking Options**: Same as library options [flags.bzl:10]()
- **Optimization Flags**: `-O3` for benchmarks and specific tests [BUILD:160](), [BUILD:213-214]()

### Test Configuration

Tests are configured with specific attributes:

- **Size Classifications**: `small`, `medium` based on expected runtime [BUILD:154](), [BUILD:167]()
- **Optimization Levels**: Tests use `-O3` for performance validation [BUILD:160]()
- **Debug Flags**: Benchmarks include `-DNDEBUG` [BUILD:214]()
- **Profiling Support**: `benchmark_profile` includes `-DGEMMLOWP_TEST_PROFILE` [BUILD:229]()

Sources: [BUILD:152-232]()

## Dependency Management

The library dependencies are structured to minimize coupling and enable modular usage:

1. **`fixedpoint`**: Standalone library with no external dependencies
2. **`gemmlowp`**: Depends only on `fixedpoint`
3. **`eight_bit_int_gemm`**: Builds on `gemmlowp` foundation
4. **Tests and Benchmarks**: Depend on `eight_bit_int_gemm` for full functionality

This hierarchical dependency structure allows users to include only the components they need while maintaining clear separation of concerns between mathematical foundations, core GEMM operations, and specialized 8-bit functionality.

Sources: [BUILD:102-149]()

---

# Page: Building with CMake

# Building with CMake

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [Makefile.travis](Makefile.travis)
- [contrib/CMakeLists.txt](contrib/CMakeLists.txt)

</details>



This document covers building the gemmlowp library using CMake as an alternative to the primary Bazel build system. The CMake configuration provides a way to integrate gemmlowp into projects that use CMake as their build system and supports cross-platform compilation with customizable options.

For information about building with the primary Bazel build system, see [Building with Bazel](#2.1). For basic usage after building, see [Basic Usage Examples](#2.3).

## Prerequisites

The CMake build system requires:
- **CMake 3.7 or higher** - Minimum version specified in [contrib/CMakeLists.txt:5]()
- **C++11 compatible compiler** - Standard set in [contrib/CMakeLists.txt:14]()
- **Threading support** - Uses `find_package(Threads REQUIRED)` in [contrib/CMakeLists.txt:17]()

## Build Targets and Structure

The CMake configuration creates two primary targets that work together to provide the complete gemmlowp functionality:

### CMake Target Architecture

```mermaid
graph TB
    subgraph "CMake Targets"
        EBI["eight_bit_int_gemm<br/>(Static Library)"]
        GML["gemmlowp<br/>(Interface Library)"]
    end
    
    subgraph "Source Collections"
        EBI_SRC["eight_bit_int_gemm sources<br/>*.cc files from eight_bit_int_gemm/"]
        HDR_PUB["Public Headers<br/>meta/, public/, profiling/"]
        HDR_PRIV["Private Headers<br/>fixedpoint/, internal/"]
    end
    
    subgraph "Test Targets"
        TEST_GEMM["test_gemmlowp"]
        TEST_MATH["test_math_helpers"]
        TEST_BLOCK["test_blocking_counter"]
        TEST_ALLOC["test_allocator"]
        TEST_FP["test_fixedpoint"]
        BENCH["benchmark"]
        BENCH_ALL["benchmark_all_sizes"]
    end
    
    EBI_SRC --> EBI
    HDR_PUB --> EBI
    HDR_PRIV --> EBI
    
    EBI --> GML
    HDR_PUB --> GML
    
    EBI --> TEST_GEMM
    EBI --> BENCH
    EBI --> BENCH_ALL
    
    GML --> TEST_MATH
    GML --> TEST_BLOCK
    GML --> TEST_ALLOC
    GML --> TEST_FP
```

**Sources:** [contrib/CMakeLists.txt:53-62]()

### Target Details

**`eight_bit_int_gemm`** - The core static library containing:
- All source files from `eight_bit_int_gemm/*.cc` [contrib/CMakeLists.txt:40-45]()
- Compiled implementation of specialized 8-bit integer GEMM operations
- Threading support via `${EXTERNAL_LIBRARIES}` [contrib/CMakeLists.txt:55]()

**`gemmlowp`** - An interface library that:
- Provides header-only access to the complete gemmlowp API [contrib/CMakeLists.txt:58-62]()
- Automatically links against `eight_bit_int_gemm` [contrib/CMakeLists.txt:62]()
- Sets up proper include directories for consuming projects [contrib/CMakeLists.txt:59-61]()

## Configuration Options

### Platform-Specific Configuration

The CMake build automatically detects and configures platform-specific settings:

**Windows Configuration** [contrib/CMakeLists.txt:21-28]():
- Defines `NOMINMAX`, `WIN64`, `WIN32_LEAN_AND_MEAN`, `NOGDI`
- Sets MSVC-specific compiler flags: `/bigobj /nologo /EHsc /GF /MP /Gm-`
- Enables inline assembly for Clang on Windows via `GEMMLOWP_ALLOW_INLINE_ASM`

**Unix/Linux Configuration** [contrib/CMakeLists.txt:29-31]():
- Links against `Threads::Threads` for pthread support

### Testing Configuration

Testing is controlled by the `BUILD_TESTING` option (enabled by default via `include(CTest)` [contrib/CMakeLists.txt:10]()):

```cmake
cmake -DBUILD_TESTING=OFF  # Disable tests
```

## Building the Library

### Basic Build Process

```bash
# Configure the build
cmake -S contrib -B build_dir

# Build the library
cmake --build build_dir

# Run tests (if enabled)
ctest --test-dir build_dir
```

### Installation Build

```bash
# Configure with install prefix
cmake -S contrib -B build_dir -DCMAKE_INSTALL_PREFIX=/path/to/install

# Build and install
cmake --build build_dir --target install
```

**Sources:** [.travis.yml:32-35]()

## Testing Framework

When `BUILD_TESTING` is enabled, the following test executables are created:

### Test Target Configuration

```mermaid
graph TB
    subgraph "Test Categories"
        UNIT["Unit Tests"]
        BENCH_T["Benchmarks"]
        INTEGRATION["Integration Tests"]
    end
    
    subgraph "Unit Test Targets"
        TMH["test_math_helpers<br/>Mathematical utilities"]
        TBC["test_blocking_counter<br/>Threading primitives"]
        TA["test_allocator<br/>Memory management"]
        TFP["test_fixedpoint<br/>Fixed-point arithmetic"]
    end
    
    subgraph "Integration Test Targets"
        TG["test_gemmlowp<br/>Complete GEMM operations"]
    end
    
    subgraph "Benchmark Targets"
        B["benchmark<br/>Performance testing"]
        BAS["benchmark_all_sizes<br/>Comprehensive benchmarks"]
    end
    
    UNIT --> TMH
    UNIT --> TBC
    UNIT --> TA
    UNIT --> TFP
    
    INTEGRATION --> TG
    
    BENCH_T --> B
    BENCH_T --> BAS
```

**Sources:** [contrib/CMakeLists.txt:87-124]()

### Test Execution

All unit tests and integration tests are automatically registered with CTest [contrib/CMakeLists.txt:121-123]():

```bash
# Run all tests
ctest --test-dir build_dir

# Run specific test
ctest --test-dir build_dir -R test_gemmlowp
```

## Installation Layout

The installation process creates a structured layout for headers and libraries:

### Installation Directory Structure

```mermaid
graph TB
    subgraph "Install Root"
        INC["include/gemmlowp/"]
        LIB["lib/"]
        CMAKE["lib/cmake/gemmlowp/"]
    end
    
    subgraph "Header Organization"
        EBI_H["include/gemmlowp/eight_bit_int_gemm/<br/>8-bit GEMM API headers"]
        META_H["include/gemmlowp/meta/<br/>Meta-programming utilities"]
        PUB_H["include/gemmlowp/public/<br/>Main public API"]
        PROF_H["include/gemmlowp/profiling/<br/>Profiling utilities"]
        INT_H["include/gemmlowp/internal/<br/>Internal implementation"]
        FP_H["include/gemmlowp/fixedpoint/<br/>Fixed-point arithmetic"]
    end
    
    subgraph "Library Files"
        LIB_FILES["eight_bit_int_gemm library<br/>(static/shared)"]
    end
    
    subgraph "CMake Support"
        CONFIG["gemmlowp-config.cmake<br/>Package configuration"]
    end
    
    INC --> EBI_H
    INC --> META_H
    INC --> PUB_H
    INC --> PROF_H
    INC --> INT_H
    INC --> FP_H
    
    LIB --> LIB_FILES
    CMAKE --> CONFIG
```

**Sources:** [contrib/CMakeLists.txt:64-84]()

### CMake Package Integration

The installed package can be consumed by other CMake projects using:

```cmake
find_package(gemmlowp CONFIG REQUIRED)
target_link_libraries(your_target gemmlowp::gemmlowp)
```

This automatically provides:
- All necessary include directories
- Linkage to `gemmlowp::eight_bit_int_gemm` library
- Transitive dependencies (threading support)

**Sources:** [contrib/CMakeLists.txt:76-84]()

## Platform-Specific Considerations

### Compiler Detection and Optimization

The CMake configuration handles different compiler environments:

- **MSVC**: Uses Windows-specific compiler flags and definitions [contrib/CMakeLists.txt:22-24]()
- **Clang on Windows**: Enables inline assembly support [contrib/CMakeLists.txt:25-28]()
- **GCC/Clang on Unix**: Uses pthread threading [contrib/CMakeLists.txt:30]()

### SIMD Optimization

SIMD optimizations can be enabled through compiler flags:

```bash
# For Windows with MSVC
cmake -DCMAKE_CXX_FLAGS="/arch:AVX2" -S contrib -B build_dir

# For Unix with GCC/Clang
cmake -DCMAKE_CXX_FLAGS="-march=native" -S contrib -B build_dir
```

**Sources:** [contrib/CMakeLists.txt:22](), [Makefile.travis:16]()

---

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eight_bit_int_gemm/eight_bit_int_gemm.cc](eight_bit_int_gemm/eight_bit_int_gemm.cc)
- [internal/multi_thread_gemm.h](internal/multi_thread_gemm.h)
- [internal/single_thread_gemm.h](internal/single_thread_gemm.h)
- [meta/multi_thread_gemm.h](meta/multi_thread_gemm.h)
- [public/gemmlowp.h](public/gemmlowp.h)
- [scripts/ci-test.sh](scripts/ci-test.sh)
- [test/correctness_meta_gemm.cc](test/correctness_meta_gemm.cc)

</details>



This page provides simple code examples demonstrating how to perform matrix multiplication with gemmlowp. It covers the basic public APIs and common usage patterns for getting started with the library.

For advanced configuration of threading and cache parameters, see [Context Management and Threading](#3.2). For detailed information about the data processing pipeline, see [Data Processing Pipeline](#4).

## API Overview

Gemmlowp provides two main public interfaces for matrix multiplication:

### Core GEMM Interface

The primary interface is located in [public/gemmlowp.h:1-87]() and provides template-based functions for general matrix multiplication:

- `Gemm()` - Basic matrix multiplication with standard quantization parameters
- `GemmWithOutputPipeline()` - Matrix multiplication with custom output processing 
- `GemmWithOutputPipelinePC()` - Matrix multiplication with per-channel quantization support

### Specialized Eight-bit Interface  

The specialized interface in [eight_bit_int_gemm/eight_bit_int_gemm.cc:299-417]() provides optimized functions for 8-bit integer operations:

- `EightBitIntGemm()` - Overloaded functions for 8-bit matrix multiplication
- `SetMaxNumThreads()` - Global thread configuration
- `FreePersistentResources()` - Resource cleanup

## Basic Matrix Multiplication

### Simple GEMM Example

```mermaid
graph LR
    subgraph "User Code"
        UC["MatrixMap Creation<br/>Context Setup<br/>Gemm() Call"]
    end
    
    subgraph "Core API"
        GM["Gemm()<br/>public/gemmlowp.h:74"]
        GWOP["GemmWithOutputPipeline()<br/>public/gemmlowp.h:53"]
        DSP["DispatchGemmShape()<br/>internal/dispatch_gemm_shape.h"]
    end
    
    subgraph "Execution Engine"
        STG["SingleThreadGemm<br/>internal/single_thread_gemm.h:66"]
        MTG["MultiThreadGemm<br/>internal/multi_thread_gemm.h:636"]
    end
    
    UC --> GM
    GM --> GWOP
    GWOP --> DSP
    DSP --> STG
    DSP --> MTG
```

The basic pattern involves creating `MatrixMap` objects for input matrices and calling the appropriate GEMM function:

**Sources:** [public/gemmlowp.h:74-83](), [public/map.h]()

### Matrix Layout and Ordering

Gemmlowp supports different matrix memory layouts through the `MapOrder` enumeration:

| Layout | Description | Usage |
|--------|-------------|-------|
| `ColMajor` | Column-major (Fortran-style) | Default for many operations |
| `RowMajor` | Row-major (C-style) | Often used for result matrices |

**Sources:** [public/map.h](), [public/gemmlowp.h:82-86]()

### Context Management

```mermaid
graph TB
    subgraph "Context Hierarchy"
        GC["GemmContext<br/>public/gemmlowp.h:26"]
        MTGC["MultiThreadGemmContext<br/>internal/multi_thread_gemm.h:566"]
        STGC["SingleThreadGemmContext<br/>internal/single_thread_gemm.h:41"]
    end
    
    subgraph "Configuration"
        L1["L1 Cache Size<br/>set_l1_bytes_to_use()"]
        L2["L2 Cache Size<br/>set_l2_bytes_to_use()"]
        THR["Thread Count<br/>set_max_num_threads()"]
        WP["WorkersPool<br/>workers_pool()"]
    end
    
    GC --> MTGC
    MTGC --> STGC
    MTGC --> THR
    MTGC --> WP
    STGC --> L1
    STGC --> L2
```

The `GemmContext` class manages execution parameters and threading:

**Sources:** [public/gemmlowp.h:26](), [internal/multi_thread_gemm.h:566-575](), [internal/single_thread_gemm.h:41-60]()

## EightBitIntGemm Examples

### Basic 8-bit Matrix Multiplication

The `EightBitIntGemm` function provides a C-style interface optimized for 8-bit integer matrices:

```mermaid
graph LR
    subgraph "Function Parameters"
        TA["transpose_a<br/>bool"]
        TB["transpose_b<br/>bool"] 
        TC["transpose_c<br/>bool"]
        MNK["m, n, k<br/>dimensions"]
        ABC["a, b, c<br/>matrix pointers"]
        OFF["offsets<br/>quantization"]
        MS["mult_int, shift<br/>scaling"]
    end
    
    subgraph "Implementation"
        LOCK["ScopedLock<br/>GlobalMutexes::EightBitIntGemm()"]
        CTX["GetOrCreateGlobalContext()"]
        IMPL["EightBitIntGemmImpl<br/>template dispatch"]
    end
    
    TA --> LOCK
    TB --> LOCK
    TC --> LOCK
    MNK --> CTX
    ABC --> IMPL
    OFF --> IMPL
    MS --> IMPL
```

The function signature handles various transpose combinations and quantization parameters:

**Sources:** [eight_bit_int_gemm/eight_bit_int_gemm.cc:301-336](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:68-105]()

### Output Format Variants

The EightBitIntGemm API supports multiple output formats:

| Output Type | Function Signature | Use Case |
|-------------|-------------------|----------|
| `uint8_t*` | Standard quantized output | Most common case |
| `float*` | Float output with scaling | When float precision needed |
| `int32_t*` | Raw accumulator output | For custom post-processing |

**Sources:** [eight_bit_int_gemm/eight_bit_int_gemm.cc:338-402](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:107-141]()

### Threading Configuration

```mermaid
graph TB
    subgraph "Global State Management"
        GSL["GlobalMutexes::EightBitIntGemm()<br/>Thread Safety"]
        GC_GLOBAL["global_context<br/>GemmContext*"]
        GS["global_scratch<br/>Scratch*"]
    end
    
    subgraph "Thread Management"
        SMT["SetMaxNumThreads(n)<br/>eight_bit_int_gemm.cc:404"]
        HMT["HowManyThreads()<br/>multi_thread_gemm.h:580"]
        WP["WorkersPool<br/>multi_thread_gemm.h:365"]
    end
    
    subgraph "Resource Cleanup"
        FPR["FreePersistentResources()<br/>eight_bit_int_gemm.cc:410"]
        DGC["DestroyGlobalContext()"]
        DGS["DestroyGlobalScratch()"]
    end
    
    GSL --> GC_GLOBAL
    GSL --> GS
    SMT --> HMT
    HMT --> WP
    FPR --> DGC
    FPR --> DGS
```

Thread management in EightBitIntGemm uses a global context pattern:

**Sources:** [eight_bit_int_gemm/eight_bit_int_gemm.cc:404-414](), [internal/multi_thread_gemm.h:577-625]()

## Common Usage Patterns

### Bit Depth Configuration

Gemmlowp supports different bit depth combinations through the `BitDepthSetting` enumeration:

```mermaid
graph LR
    subgraph "Bit Depth Settings"
        A8B8["A8B8<br/>8-bit x 8-bit"]
        A5B7["A5B7<br/>5-bit x 7-bit"]
    end
    
    subgraph "Bit Depth Params"
        L8R8["DefaultL8R8BitDepthParams"]
        L7R5["DefaultL7R5BitDepthParams"]
    end
    
    subgraph "Template Dispatch"
        MACRO["GEMMLOWP_HANDLE_BIT_DEPTH<br/>Template Expansion"]
    end
    
    A8B8 --> L8R8
    A5B7 --> L7R5
    L8R8 --> MACRO
    L7R5 --> MACRO
```

The library automatically selects appropriate kernel implementations based on bit depth:

**Sources:** [eight_bit_int_gemm/eight_bit_int_gemm.cc:92-104](), [public/bit_depth.h]()

### Memory Management Patterns

The library uses custom memory allocation strategies:

| Component | Allocator Type | Scope |
|-----------|---------------|-------|
| `SingleThreadGemmContext` | `Allocator allocator_` | Per-context |
| `Worker` threads | `Allocator local_allocator_` | Per-thread |
| Main thread tasks | `main_thread_task_allocator_` | WorkersPool |
| Global scratch | `Scratch* global_scratch` | Global |

**Sources:** [internal/single_thread_gemm.h:54](), [internal/multi_thread_gemm.h:351](), [internal/multi_thread_gemm.h:455](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:143-185]()

### Error Handling and Validation

The library includes built-in validation and error handling:

```mermaid
graph TB
    subgraph "Input Validation"
        DIM_CHECK["assert(lhs.cols() == rhs.rows())<br/>Dimension compatibility"]
        SIZE_CHECK["assert(rows > 0 && cols > 0)<br/>Non-zero sizes"]
        ORDER_CHECK["assert(rows >= cols)<br/>Preferred orientation"]
    end
    
    subgraph "Thread Safety"
        LOCK["ScopedLock<br/>Mutex protection"]
        ATOMIC["std::atomic operations<br/>BlockingCounter"]
    end
    
    subgraph "Resource Management"
        COMMIT["allocator->Commit()"]
        DECOMMIT["allocator->Decommit()"]
    end
    
    DIM_CHECK --> LOCK
    SIZE_CHECK --> COMMIT
    ORDER_CHECK --> DECOMMIT
```

**Sources:** [internal/single_thread_gemm.h:75-87](), [internal/multi_thread_gemm.h:644-656](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:307]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/block_params.h](internal/block_params.h)
- [internal/common.h](internal/common.h)
- [internal/compute.h](internal/compute.h)
- [internal/multi_thread_gemm.h](internal/multi_thread_gemm.h)
- [internal/single_thread_gemm.h](internal/single_thread_gemm.h)
- [public/gemmlowp.h](public/gemmlowp.h)
- [test/benchmark.cc](test/benchmark.cc)

</details>



This document provides a comprehensive overview of gemmlowp's fundamental architecture, focusing on the core GEMM execution engine and its supporting infrastructure. It covers the context management system, execution engine selection, threading architecture, and the overall flow of matrix multiplication operations.

For detailed information about specific subsystems, see:
- GEMM execution internals: [GEMM Execution Engine](#3.1)
- Threading and synchronization: [Context Management and Threading](#3.2) 
- Cache optimization strategies: [Cache-Aware Blocking Strategy](#3.3)
- Memory allocation systems: [Memory Management](#3.4)
- Data processing pipeline: [Data Processing Pipeline](#4)
- Platform-specific optimizations: [Kernel System](#6)

## Architecture Overview

Gemmlowp's core architecture is built around a flexible context management system that coordinates between single-threaded and multi-threaded execution engines. The design emphasizes cache-friendly blocking strategies and efficient resource management.

### Core System Components

```mermaid
graph TB
    subgraph "Public Interface Layer"
        GemmAPI["Gemm()"]
        GemmWithOutputPipeline["GemmWithOutputPipeline()"]
        GemmWithOutputPipelinePC["GemmWithOutputPipelinePC()"]
        DispatchGemmShape["DispatchGemmShape()"]
    end
    
    subgraph "Context Management"
        GemmContext["GemmContext"]
        MultiThreadGemmContext["MultiThreadGemmContext"]
        SingleThreadGemmContext["SingleThreadGemmContext"]
    end
    
    subgraph "Execution Engines"
        SingleThreadGemm["SingleThreadGemm()"]
        MultiThreadGemm["MultiThreadGemm()"]
        HowManyThreads["HowManyThreads()"]
    end
    
    subgraph "Threading Infrastructure"
        WorkersPool["WorkersPool"]
        Worker["Worker"]
        BlockingCounter["BlockingCounter"]
        Task["Task"]
    end
    
    subgraph "Blocking Strategy"
        BlockParams["BlockParams"]
        FindL1BlockSizes["FindL1BlockSizes()"]
        FindL2BlockSizes["FindL2BlockSizes()"]
    end
    
    subgraph "Compute Core"
        Compute["Compute()"]
        ComputeImpl["ComputeImpl"]
    end
    
    GemmAPI --> DispatchGemmShape
    GemmWithOutputPipeline --> DispatchGemmShape
    GemmWithOutputPipelinePC --> DispatchGemmShape
    
    DispatchGemmShape --> HowManyThreads
    HowManyThreads --> SingleThreadGemm
    HowManyThreads --> MultiThreadGemm
    
    SingleThreadGemm --> SingleThreadGemmContext
    MultiThreadGemm --> MultiThreadGemmContext
    GemmContext --> MultiThreadGemmContext
    
    MultiThreadGemm --> WorkersPool
    WorkersPool --> Worker
    Worker --> Task
    Worker --> BlockingCounter
    
    SingleThreadGemm --> BlockParams
    MultiThreadGemm --> BlockParams
    BlockParams --> FindL1BlockSizes
    BlockParams --> FindL2BlockSizes
    
    SingleThreadGemm --> Compute
    MultiThreadGemm --> Compute
    Compute --> ComputeImpl
```

Sources: [public/gemmlowp.h:28-83](), [internal/single_thread_gemm.h:41-61](), [internal/multi_thread_gemm.h:542-575](), [internal/block_params.h:32-143](), [internal/compute.h:28-114]()

## Context Management System

The context management system provides configuration and resource coordination for GEMM operations. It follows a hierarchical design with specialization for single-threaded and multi-threaded scenarios.

### Context Hierarchy

| Component | Purpose | Key Responsibilities |
|-----------|---------|---------------------|
| `SingleThreadGemmContext` | Base context for single-threaded operations | Allocator management, cache configuration |
| `MultiThreadGemmContextBase` | Base for multi-threaded contexts | Thread count management, extends single-threaded context |
| `MultiThreadGemmContext` | Concrete multi-threaded implementation | Worker pool management |
| `GemmContext` | Public API alias | User-facing interface (aliases `MultiThreadGemmContext`) |

```mermaid
graph TD
    SingleThreadGemmContext["SingleThreadGemmContext"]
    MultiThreadGemmContextBase["MultiThreadGemmContextBase"]
    MultiThreadGemmContext["MultiThreadGemmContext"]
    GemmContext["GemmContext"]
    
    SingleThreadGemmContext --> MultiThreadGemmContextBase
    MultiThreadGemmContextBase --> MultiThreadGemmContext
    MultiThreadGemmContext --> GemmContext
    
    subgraph "Context Properties"
        Allocator["allocator_"]
        L1Config["l1_bytes_to_use_"]
        L2Config["l2_bytes_to_use_"]
        L2RhsFactor["l2_rhs_factor_"]
        MaxThreads["max_num_threads_"]
        WorkersPoolInstance["workers_pool_"]
    end
    
    SingleThreadGemmContext --> Allocator
    SingleThreadGemmContext --> L1Config
    SingleThreadGemmContext --> L2Config
    SingleThreadGemmContext --> L2RhsFactor
    MultiThreadGemmContextBase --> MaxThreads
    MultiThreadGemmContext --> WorkersPoolInstance
```

Sources: [internal/single_thread_gemm.h:41-60](), [internal/multi_thread_gemm.h:542-575](), [public/gemmlowp.h:26]()

## Execution Engine Selection

The architecture employs a dispatch mechanism that selects between single-threaded and multi-threaded execution based on problem size and system configuration.

### Thread Count Determination

The `HowManyThreads` function implements sophisticated logic to determine optimal thread usage:

| Factor | Consideration | Implementation |
|--------|---------------|----------------|
| Matrix dimensions | Minimum rows per thread | `AbsoluteMinRowsPerThread = 16` |
| Computational load | Minimum operations per thread | `min_cubic_size_per_thread = 64 * 1024` |
| Hardware limits | Available CPU cores | `GetHardwareConcurrency()` |
| Kernel constraints | Alignment requirements | `KernelFormat::kRows` |

```mermaid
graph TD
    Start["GEMM Request"] --> MaxThreadsCheck{"max_num_threads == 1?"}
    MaxThreadsCheck -->|Yes| SingleThread["Return 1"]
    MaxThreadsCheck -->|No| GetHardware["GetHardwareConcurrency()"]
    
    GetHardware --> RowsCheck["Calculate rows per thread"]
    RowsCheck --> ThreadCountCalc["min(max_count, rows/MinRowsPerThread)"]
    
    ThreadCountCalc --> CubicSizeCheck{"thread_count > 1?"}
    CubicSizeCheck -->|No| SingleThread
    CubicSizeCheck -->|Yes| CubicCalc["Calculate cubic_size = rows * cols * depth"]
    
    CubicCalc --> FinalCheck["min(thread_count, cubic_size/min_cubic_size_per_thread)"]
    FinalCheck --> ClampResult["Clamp to [1, max_count]"]
    
    ClampResult --> Result["Final thread count"]
    SingleThread --> Result
```

Sources: [internal/multi_thread_gemm.h:579-625]()

## Core Execution Flow

The execution flow varies between single-threaded and multi-threaded modes but follows a consistent four-stage pipeline: Pack, Compute, Unpack, and Output processing.

### Execution Path Selection

```mermaid
graph TD
    DispatchGemmShape["DispatchGemmShape()"] --> ThreadDecision{"HowManyThreads() == 1?"}
    
    ThreadDecision -->|Yes| STGemm["SingleThreadGemm()"]
    ThreadDecision -->|No| MTGemm["MultiThreadGemm()"]
    
    subgraph "Single-Threaded Path"
        STGemm --> STBlockParams["BlockParams.Init()"]
        STBlockParams --> STPackLhs["PackLhs()"]
        STPackLhs --> STPackRhs["PackRhs()"]
        STPackRhs --> STCompute["Compute()"]
        STCompute --> STUnpack["UnpackResult()"]
    end
    
    subgraph "Multi-Threaded Path"
        MTGemm --> MTBlockParams["BlockParams.Init()"]
        MTBlockParams --> MTPackRhs["PackRhs() (main thread)"]
        MTPackRhs --> CreateTasks["Create GemmWithPackedRhsTask[]"]
        CreateTasks --> WorkersExecute["WorkersPool.Execute()"]
        
        subgraph "Per-Worker Execution"
            WorkerTask["GemmWithPackedRhsTask.Run()"]
            WorkerPackLhs["PackLhs() (worker)"]
            WorkerCompute["Compute() (worker)"]
            WorkerUnpack["UnpackResult() (worker)"]
            
            WorkerTask --> WorkerPackLhs
            WorkerPackLhs --> WorkerCompute
            WorkerCompute --> WorkerUnpack
        end
        
        WorkersExecute --> WorkerTask
    end
```

Sources: [internal/single_thread_gemm.h:66-153](), [internal/multi_thread_gemm.h:636-717]()

## Threading Architecture

The multi-threaded execution relies on a sophisticated worker pool system with custom synchronization primitives designed for GEMM workloads.

### Worker Pool System

```mermaid
stateDiagram-v2
    [*] --> ThreadStartup
    ThreadStartup --> Ready : ChangeState(Ready)
    Ready --> HasWork : StartWork(task)
    HasWork --> Ready : Task completion
    Ready --> ExitAsSoonAsPossible : Shutdown
    ExitAsSoonAsPossible --> [*]
    
    note right of Ready
        Worker waits using
        WaitForVariableChange()
        with busy-wait + passive wait
    end note
    
    note right of HasWork
        Executes task.Run()
        then calls ChangeState(Ready)
    end note
```

### Synchronization Strategy

The threading system employs a hybrid synchronization approach:

| Component | Strategy | Purpose |
|-----------|----------|---------|
| `BlockingCounter` | Atomic operations + busy-wait | Minimize latency for short waits |
| `WaitForVariableChange` | Busy-wait → passive wait | Balance responsiveness vs power consumption |
| Worker state transitions | Mutex-protected state machine | Ensure safe worker lifecycle management |

Sources: [internal/multi_thread_gemm.h:110-456]()

## Memory and Resource Management

The architecture integrates with gemmlowp's custom allocator system and cache-aware blocking strategy to optimize memory usage patterns.

### Resource Coordination

```mermaid
graph TD
    subgraph "Context Layer"
        ContextAllocator["context.allocator()"]
        L1Config["l1_bytes_to_use()"]
        L2Config["l2_bytes_to_use()"]
        L2RhsFactor["l2_rhs_factor()"]
    end
    
    subgraph "Blocking Strategy"
        BlockParamsInit["BlockParams.Init()"]
        L1Blocking["FindL1BlockSizes()"]
        L2Blocking["FindL2BlockSizes()"]
    end
    
    subgraph "Memory Allocation"
        PackedLhs["PackedSideBlock<Lhs>"]
        PackedRhs["PackedSideBlock<Rhs>"]
        PackedResult["PackedResult"]
        AllocatorCommit["allocator.Commit()"]
    end
    
    subgraph "Worker Local Resources"
        LocalAllocator["Worker.local_allocator_"]
        MainThreadAllocator["main_thread_task_allocator_"]
    end
    
    ContextAllocator --> BlockParamsInit
    L1Config --> L1Blocking
    L2Config --> L2Blocking
    L2RhsFactor --> L2Blocking
    
    BlockParamsInit --> L1Blocking
    BlockParamsInit --> L2Blocking
    
    L1Blocking --> PackedLhs
    L2Blocking --> PackedRhs
    PackedLhs --> AllocatorCommit
    PackedRhs --> AllocatorCommit
    PackedResult --> AllocatorCommit
    
    ContextAllocator --> LocalAllocator
    ContextAllocator --> MainThreadAllocator
```

Sources: [internal/single_thread_gemm.h:54-60](), [internal/multi_thread_gemm.h:350-456](), [internal/block_params.h:45-143]()

## Integration Points

The core architecture connects with other major subsystems through well-defined interfaces:

| Subsystem | Integration Point | Key Components |
|-----------|------------------|----------------|
| **Data Processing Pipeline** | `PackLhs`, `PackRhs`, `Compute`, `UnpackResult` calls | Pack/Unpack functions, Compute engine |
| **Kernel System** | `KernelBase` interface in compute operations | Platform-specific kernel selection |
| **Mathematical Foundation** | `FixedPoint` operations in kernels | SIMD abstractions and math functions |
| **Public APIs** | `DispatchGemmShape` function | Eight-bit integer GEMM, Core GEMM interface |

The architecture maintains clean separation of concerns while enabling efficient data flow through the complete GEMM pipeline.

Sources: [internal/single_thread_gemm.h:22-29](), [internal/multi_thread_gemm.h:27](), [internal/dispatch_gemm_shape.h](), [public/gemmlowp.h:19-22]()

---

# Page: GEMM Execution Engine

# GEMM Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/multi_thread_gemm.h](internal/multi_thread_gemm.h)
- [internal/single_thread_gemm.h](internal/single_thread_gemm.h)
- [public/gemmlowp.h](public/gemmlowp.h)

</details>



This document covers the core execution engine that orchestrates General Matrix Multiply (GEMM) operations in gemmlowp. It explains how `SingleThreadGemm` and `MultiThreadGemm` coordinate the four-stage data processing pipeline and manage execution flow based on problem size and threading constraints.

For information about the underlying data processing stages (packing, compute, unpacking, output), see [Data Processing Pipeline](#4). For details about context management and threading infrastructure, see [Context Management and Threading](#3.2).

## Execution Engine Architecture

The GEMM execution engine consists of two primary execution paths that share a common pipeline architecture but differ in their parallelization strategy:

```mermaid
graph TB
    subgraph "Public Interface Layer"
        GEMM["Gemm()"]
        GWOP["GemmWithOutputPipeline()"]
        GWOPC["GemmWithOutputPipelinePC()"]
    end
    
    subgraph "Shape Dispatch"
        DISPATCH["DispatchGemmShape()"]
    end
    
    subgraph "Execution Decision"
        DECISION{"Thread Count Decision"}
        HOWMANY["HowManyThreads()"]
    end
    
    subgraph "Execution Engines"
        STG["SingleThreadGemm()"]
        MTG["MultiThreadGemm()"]
    end
    
    subgraph "Context Management"
        STGC["SingleThreadGemmContext"]
        MTGC["MultiThreadGemmContext"]
        GC["GemmContext"]
    end
    
    GEMM --> GWOP
    GWOP --> GWOPC
    GWOPC --> DISPATCH
    
    DISPATCH --> DECISION
    DECISION --> HOWMANY
    HOWMANY --> STG
    HOWMANY --> MTG
    
    STG --> STGC
    MTG --> MTGC
    MTGC --> STGC
    GC --> MTGC
```

**Sources:** [public/gemmlowp.h:26-83](), [internal/multi_thread_gemm.h:577-625](), [internal/single_thread_gemm.h:41-60]()

## Single-Threaded Execution

The `SingleThreadGemm` function implements the core GEMM algorithm using a cache-aware blocked approach. It processes the matrices in L2 and L1 cache-sized blocks to optimize memory access patterns.

### SingleThreadGemm Implementation

```mermaid
graph TB
    subgraph "SingleThreadGemm Execution Flow"
        START["SingleThreadGemm()"]
        PARAMS["BlockParams.Init()"]
        ALLOC["Allocator Setup"]
        
        subgraph "Memory Allocation"
            PLHS["PackedSideBlock<Lhs>"]
            PRHS["PackedSideBlock<Rhs>"]
            PRESULT["PackedResult"]
            COMMIT["allocator->Commit()"]
        end
        
        subgraph "RHS Strategy Decision"
            STRATEGY{"pack_rhs_once?"}
            PACKRHSONCE["PackRhs(packed_rhs, rhs)"]
        end
        
        subgraph "L2 Block Processing"
            L2RLOOP["for r in rows (L2 blocks)"]
            PACKLHS["PackLhs(packed_lhs, lhs_block)"]
            L2CLOOP["for c in cols (L2 blocks)"]
            PACKRHS["PackRhs(packed_rhs, rhs_block)"]
            COMPUTE["Compute(kernel, ...)"]
            UNPACK["UnpackResult()"]
        end
        
        DECOMMIT["allocator->Decommit()"]
    end
    
    START --> PARAMS
    PARAMS --> ALLOC
    ALLOC --> PLHS
    PLHS --> PRHS
    PRHS --> PRESULT
    PRESULT --> COMMIT
    
    COMMIT --> STRATEGY
    STRATEGY -->|"l2_cols >= cols"| PACKRHSONCE
    STRATEGY -->|"Otherwise"| L2RLOOP
    PACKRHSONCE --> L2RLOOP
    
    L2RLOOP --> PACKLHS
    PACKLHS --> L2CLOOP
    L2CLOOP --> PACKRHS
    PACKRHS --> COMPUTE
    COMPUTE --> UNPACK
    UNPACK --> L2CLOOP
    L2CLOOP --> L2RLOOP
    L2RLOOP --> DECOMMIT
```

**Sources:** [internal/single_thread_gemm.h:66-153]()

### Key Characteristics

| Aspect | Implementation |
|--------|----------------|
| **Context Type** | `SingleThreadGemmContext` |
| **Allocator** | Single `Allocator` instance |
| **Block Processing** | Sequential L2 row/column blocking |
| **RHS Optimization** | Pack once if `l2_cols >= cols` |
| **Cache Strategy** | L1/L2 hierarchy aware blocking |

**Sources:** [internal/single_thread_gemm.h:41-60](), [internal/single_thread_gemm.h:124-149]()

## Multi-Threaded Execution

The `MultiThreadGemm` function extends the single-threaded approach by parallelizing LHS packing and computation across worker threads while the master thread handles RHS packing.

### MultiThreadGemm Architecture

```mermaid
graph TB
    subgraph "MultiThreadGemm Coordination"
        MTGSTART["MultiThreadGemm()"]
        THREADCOUNT["HowManyThreads()"]
        FALLBACK{"thread_count == 1?"}
        STGCALL["SingleThreadGemm()"]
        
        subgraph "Master Thread Operations"
            MTGPARAMS["BlockParams.Init()"]
            MTGALLOC["Allocator Setup"]
            PACKRHSMASTER["PackRhs(packed_rhs, rhs_block)"]
        end
        
        subgraph "Task Distribution"
            TASKLOOP["for each RHS block"]
            CREATETASKS["Create GemmWithPackedRhsTask[]"]
            DISTRIBUTE["Distribute row ranges to tasks"]
        end
        
        subgraph "Worker Pool Execution"
            WORKERSPOOL["workers_pool->Execute(tasks)"]
            
            subgraph "Per-Task Execution"
                TASKRUN["Task.Run()"]
                PACKLHSTASK["PackLhs(packed_lhs, lhs_block)"]
                COMPUTETASK["Compute(kernel, ...)"]
                UNPACKTASK["UnpackResult()"]
            end
        end
    end
    
    MTGSTART --> THREADCOUNT
    THREADCOUNT --> FALLBACK
    FALLBACK -->|"Yes"| STGCALL
    FALLBACK -->|"No"| MTGPARAMS
    
    MTGPARAMS --> MTGALLOC
    MTGALLOC --> TASKLOOP
    TASKLOOP --> PACKRHSMASTER
    PACKRHSMASTER --> CREATETASKS
    CREATETASKS --> DISTRIBUTE
    DISTRIBUTE --> WORKERSPOOL
    
    WORKERSPOOL --> TASKRUN
    TASKRUN --> PACKLHSTASK
    PACKLHSTASK --> COMPUTETASK
    COMPUTETASK --> UNPACKTASK
```

**Sources:** [internal/multi_thread_gemm.h:627-717](), [internal/multi_thread_gemm.h:462-536]()

### Task-Based Parallelization

The multi-threaded execution uses `GemmWithPackedRhsTask` to encapsulate work units:

| Task Component | Responsibility |
|----------------|----------------|
| **RHS Pre-packed** | Master thread packs RHS blocks |
| **LHS Packing** | Each task packs its assigned LHS rows |
| **Local Allocator** | Per-task memory management |
| **Row Range** | Tasks process disjoint row ranges |
| **Synchronization** | `BlockingCounter` coordinates completion |

**Sources:** [internal/multi_thread_gemm.h:466-536](), [internal/multi_thread_gemm.h:692-713]()

## Threading Decision Logic

The `HowManyThreads` function determines optimal thread count based on problem size and hardware capabilities:

```mermaid
graph TB
    subgraph "HowManyThreads Decision Tree"
        START["HowManyThreads(max_num_threads, rows, cols, depth)"]
        MAXCHECK{"max_num_threads == 1?"}
        RETURN1["return 1"]
        
        HWCONCURRENCY["GetHardwareConcurrency(max_num_threads)"]
        
        subgraph "Row-Based Calculation"
            MINROWS["MinRowsPerThread = max(KernelRows, 16)"]
            ROWCOUNT["thread_count = min(max_count, rows/MinRowsPerThread)"]
        end
        
        subgraph "Cubic Size Validation"
            CUBICCHECK{"thread_count > 1?"}
            CUBICSIZE["cubic_size = rows * cols * depth"]
            MINCUBIC["min_cubic_size_per_thread = 64 * 1024"]
            CUBICCOUNT["thread_count = min(thread_count, cubic_size/min_cubic_size_per_thread)"]
            FINALCHECK{"thread_count < 1?"}
            SETONE["thread_count = 1"]
        end
        
        RETURNCOUNT["return thread_count"]
    end
    
    START --> MAXCHECK
    MAXCHECK -->|"Yes"| RETURN1
    MAXCHECK -->|"No"| HWCONCURRENCY
    
    HWCONCURRENCY --> MINROWS
    MINROWS --> ROWCOUNT
    ROWCOUNT --> CUBICCHECK
    
    CUBICCHECK -->|"Yes"| CUBICSIZE
    CUBICCHECK -->|"No"| RETURNCOUNT
    
    CUBICSIZE --> MINCUBIC
    MINCUBIC --> CUBICCOUNT
    CUBICCOUNT --> FINALCHECK
    FINALCHECK -->|"Yes"| SETONE
    FINALCHECK -->|"No"| RETURNCOUNT
    SETONE --> RETURNCOUNT
```

**Sources:** [internal/multi_thread_gemm.h:579-625]()

### Threading Constraints

| Constraint | Value | Purpose |
|------------|-------|---------|
| **Minimum Rows/Thread** | `max(KernelRows, 16)` | Avoid thread overhead for small blocks |
| **Minimum Cubic Size/Thread** | `64 * 1024` | Ensure sufficient work per thread |
| **Default Max Threads** | `1` | Conservative default for mobile devices |

**Sources:** [internal/multi_thread_gemm.h:597-609]()

## Execution Flow Integration

The execution engines coordinate with the broader gemmlowp pipeline through standardized interfaces:

```mermaid
graph LR
    subgraph "Pipeline Coordination"
        CTX["GemmContext"]
        EXEC["Execution Engine"]
        
        subgraph "Cache Configuration"
            L1["l1_bytes_to_use()"]
            L2["l2_bytes_to_use()"]
            RHS["l2_rhs_factor()"]
        end
        
        subgraph "Memory Management"
            ALLOC["allocator()"]
            COMMIT["Commit()"]
            DECOMMIT["Decommit()"]
        end
        
        subgraph "Threading Infrastructure"
            POOL["workers_pool()"]
            MAXTHREADS["max_num_threads()"]
        end
    end
    
    CTX --> L1
    CTX --> L2
    CTX --> RHS
    CTX --> ALLOC
    CTX --> POOL
    CTX --> MAXTHREADS
    
    EXEC --> L1
    EXEC --> L2
    EXEC --> RHS
    EXEC --> ALLOC
    EXEC --> COMMIT
    EXEC --> DECOMMIT
    EXEC --> POOL
```

**Sources:** [internal/single_thread_gemm.h:45-51](), [internal/multi_thread_gemm.h:544-546](), [internal/multi_thread_gemm.h:673-679]()

Both execution engines follow the same four-stage pipeline pattern but differ in their parallelization approach. The single-threaded version provides a simple, cache-optimized implementation suitable for small problems or single-core constraints, while the multi-threaded version scales to larger problems by distributing LHS processing across worker threads while maintaining the same algorithmic structure.

---

# Page: Context Management and Threading

# Context Management and Threading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/allocator.h](internal/allocator.h)
- [internal/multi_thread_gemm.h](internal/multi_thread_gemm.h)
- [internal/single_thread_gemm.h](internal/single_thread_gemm.h)
- [public/gemmlowp.h](public/gemmlowp.h)
- [public/map.h](public/map.h)
- [test/test.h](test/test.h)
- [test/test_blocking_counter.cc](test/test_blocking_counter.cc)

</details>



This document covers gemmlowp's threading architecture and context management system. The library provides both single-threaded and multi-threaded execution modes through a hierarchical context system that manages worker pools, task distribution, and synchronization primitives.

For information about the GEMM execution engine itself, see [GEMM Execution Engine](#3.1). For details about memory management within contexts, see [Memory Management](#3.4).

## Threading Architecture Overview

Gemmlowp uses a master-worker threading model where the main thread coordinates work distribution while worker threads execute parallel tasks. The threading system is built around context objects that encapsulate execution state and resource management.

### Context Hierarchy

```mermaid
classDiagram
    class SingleThreadGemmContext {
        +Allocator allocator_
        +int l1_bytes_to_use_
        +int l2_bytes_to_use_
        +float l2_rhs_factor_
        +allocator() Allocator*
        +set_l1_bytes_to_use(int)
        +set_l2_bytes_to_use(int)
    }
    
    class MultiThreadGemmContextBase {
        +int max_num_threads_
        +set_max_num_threads(int)
        +max_num_threads() int
    }
    
    class MultiThreadGemmContext {
        +WorkersPool workers_pool_
        +workers_pool() WorkersPool*
    }
    
    class GemmContext {
        
    }
    
    SingleThreadGemmContext <|-- MultiThreadGemmContextBase
    MultiThreadGemmContextBase <|-- MultiThreadGemmContext
    MultiThreadGemmContext <|-- GemmContext
```

**Sources:** [internal/single_thread_gemm.h:41-60](), [internal/multi_thread_gemm.h:542-575](), [public/gemmlowp.h:26]()

The context hierarchy provides progressive capability enhancement:
- `SingleThreadGemmContext` manages memory allocation and cache configuration
- `MultiThreadGemmContextBase` adds thread count management  
- `MultiThreadGemmContext` adds worker pool management
- `GemmContext` serves as the public API interface

## Worker Pool Architecture

### WorkersPool and Worker Components

```mermaid
graph TB
    subgraph "WorkersPool Management"
        WP["WorkersPool"] --> BC["BlockingCounter<br/>counter_to_decrement_when_ready_"]
        WP --> WORKERS["vector&lt;Worker*&gt;<br/>workers_"]
        WP --> MTA["Allocator<br/>main_thread_task_allocator_"]
    end
    
    subgraph "Worker Thread Lifecycle"
        W["Worker"] --> STATE["atomic&lt;State&gt;<br/>state_"]
        W --> TASK["Task*<br/>task_"]
        W --> THREAD["pthread_t<br/>thread_"]
        W --> COND["pthread_cond_t<br/>state_cond_"]
        W --> MUTEX["pthread_mutex_t<br/>state_mutex_"]
        W --> ALLOC["Allocator<br/>local_allocator_"]
    end
    
    subgraph "Worker States"
        TS["ThreadStartup"]
        RD["Ready"] 
        HW["HasWork"]
        EX["ExitAsSoonAsPossible"]
        
        TS --> RD
        RD --> HW
        RD --> EX
        HW --> RD
        HW --> EX
    end
    
    WP --> W
    BC --> W
```

**Sources:** [internal/multi_thread_gemm.h:365-456](), [internal/multi_thread_gemm.h:221-356]()

### Task Execution Flow

```mermaid
sequenceDiagram
    participant MT as "Main Thread"
    participant WP as "WorkersPool" 
    participant W1 as "Worker 1"
    participant W2 as "Worker 2"
    participant BC as "BlockingCounter"
    
    MT->>WP: Execute(tasks)
    WP->>BC: Reset(worker_count)
    
    WP->>W1: StartWork(task1)
    WP->>W2: StartWork(task2) 
    
    W1->>W1: ChangeState(HasWork)
    W2->>W2: ChangeState(HasWork)
    
    par Worker Execution
        W1->>W1: task1.Run()
        and
        W2->>W2: task2.Run()
        and  
        MT->>MT: task_last.Run()
    end
    
    W1->>W1: ChangeState(Ready)
    W2->>W2: ChangeState(Ready)
    
    W1->>BC: DecrementCount()
    W2->>BC: DecrementCount()
    
    BC->>MT: Wait() completes
```

**Sources:** [internal/multi_thread_gemm.h:377-394](), [internal/multi_thread_gemm.h:296-322]()

## Synchronization Primitives

### BlockingCounter Implementation

The `BlockingCounter` class provides the core synchronization mechanism for coordinating worker completion.

| Method | Purpose | Memory Ordering |
|--------|---------|----------------|
| `Reset(initial_count)` | Initialize counter for N workers | `memory_order_release` |
| `DecrementCount()` | Signal worker completion | `memory_order_acq_rel` |
| `Wait()` | Block until all workers complete | `memory_order_acquire` |

**Sources:** [internal/multi_thread_gemm.h:147-210]()

### Busy-Wait Strategy

The library employs a hybrid waiting strategy combining busy-waiting with passive waiting:

```mermaid
flowchart TD
    START["Wait Request"] --> CHECK{"Variable<br/>Changed?"}
    CHECK -->|Yes| RETURN["Return New Value"]
    CHECK -->|No| BUSY["Busy Wait<br/>DoSomeNOPs()"]
    
    BUSY --> COUNT{"nops &lt;<br/>kMaxBusyWaitNOPs?"}
    COUNT -->|Yes| RECHECK["Check Variable"]
    RECHECK --> BUSY
    COUNT -->|No| PASSIVE["Passive Wait<br/>pthread_cond_wait()"]
    
    PASSIVE --> FINAL["Check Variable"]
    FINAL --> RETURN
```

**Sources:** [internal/multi_thread_gemm.h:110-137](), [internal/multi_thread_gemm.h:51]()

The `kMaxBusyWaitNOPs` constant is set to 4 million cycles to balance responsiveness with power consumption on mobile devices.

## Task System

### Task Base Class and Implementation

```mermaid
classDiagram
    class Task {
        +Allocator* local_allocator
        +Run() virtual
    }
    
    class GemmWithPackedRhsTask {
        +GemmContextType* context
        +KernelBase kernel
        +MatrixMap lhs
        +PackedRhs packed_rhs
        +MatrixMap result
        +MatrixBlockBounds result_block
        +BlockParams block_params
        +Run() override
    }
    
    Task <|-- GemmWithPackedRhsTask
```

**Sources:** [internal/multi_thread_gemm.h:213-218](), [internal/multi_thread_gemm.h:462-536]()

Each task receives a `local_allocator` pointer allowing workers to allocate temporary buffers without contention. The main GEMM task `GemmWithPackedRhsTask` processes a pre-packed RHS block against multiple LHS blocks.

## Thread Count Determination

The `HowManyThreads` function determines optimal thread count based on problem size and hardware:

| Factor | Consideration | Implementation |
|--------|---------------|----------------|
| Hardware Limits | Max available cores | `GetHardwareConcurrency()` |
| Work Distribution | Minimum rows per thread | `AbsoluteMinRowsPerThread = 16` |
| Computational Load | Cubic size per thread | `min_cubic_size_per_thread = 64K` |

**Sources:** [internal/multi_thread_gemm.h:579-625]()

```mermaid
flowchart TD
    INPUT["Matrix Dimensions<br/>(rows, cols, depth)"] --> EARLY{"max_num_threads<br/>== 1?"}
    EARLY -->|Yes| SINGLE["Return 1"]
    
    EARLY -->|No| MAXCORES["max_count =<br/>GetHardwareConcurrency()"]
    MAXCORES --> ROWCHECK["thread_count =<br/>min(max_count, rows/MinRowsPerThread)"]
    
    ROWCHECK --> SIZECHECK{"thread_count > 1?"}
    SIZECHECK -->|No| RETURN["Return thread_count"]
    
    SIZECHECK -->|Yes| CUBIC["cubic_size =<br/>rows * cols * depth"]
    CUBIC --> CUBICLIMIT["thread_count =<br/>min(thread_count, cubic_size/64K)"]
    
    CUBICLIMIT --> BOUND["thread_count =<br/>max(1, thread_count)"]
    BOUND --> RETURN
```

**Sources:** [internal/multi_thread_gemm.h:579-625]()

## Multi-threaded GEMM Execution

The main `MultiThreadGemm` function orchestrates parallel execution:

1. **Initialization**: Determine thread count and create block parameters
2. **RHS Packing**: Master thread packs RHS blocks sequentially  
3. **Task Creation**: Create `GemmWithPackedRhsTask` instances for each worker
4. **Parallel Execution**: Workers pack LHS blocks and compute in parallel
5. **Synchronization**: `BlockingCounter` ensures completion before next RHS block

**Sources:** [internal/multi_thread_gemm.h:636-717]()

The parallelization scheme divides work by rows, with each worker responsible for packing LHS blocks and computing against the shared packed RHS block. This approach maximizes cache efficiency while minimizing synchronization overhead.

---

# Page: Cache-Aware Blocking Strategy

# Cache-Aware Blocking Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/block_params.h](internal/block_params.h)
- [internal/common.h](internal/common.h)
- [internal/compute.h](internal/compute.h)
- [test/benchmark.cc](test/benchmark.cc)

</details>



This document explains gemmlowp's cache-aware blocking strategy, which optimizes matrix multiplication performance by partitioning matrices into blocks that efficiently utilize the CPU cache hierarchy. The strategy involves two levels of blocking: L2 blocks designed to fit in last-level cache, and L1 blocks designed to fit in L1 cache.

For information about how these blocks are used during computation, see [Compute Stage](#4.2). For broader context on the GEMM execution engine, see [GEMM Execution Engine](#3.1).

## Block Parameters Architecture

The blocking strategy is implemented through the `BlockParams` struct, which contains a complete description of all block size parameters used by GEMM operations. The system uses a two-level hierarchy reflecting the CPU cache structure.

```mermaid
graph TB
    subgraph "Matrix Dimensions"
        MD[Matrix<br/>rows × depth × cols]
    end
    
    subgraph "L2 Cache Blocking"
        L2R["l2_rows"]
        L2C["l2_cols"] 
        L2D["l2_depth"]
    end
    
    subgraph "L1 Cache Blocking"
        L1R["l1_rows"]
        L1C["l1_cols"]
        L1D["l1_depth"]
    end
    
    subgraph "Kernel Format Constraints"
        KR["KernelFormat::kRows"]
        KC["KernelFormat::kCols"]
        KD["KernelFormat::kDepth"]
    end
    
    MD --> L2R
    MD --> L2C
    MD --> L2D
    
    L2R --> L1R
    L2C --> L1C
    L2D --> L1D
    
    KR -.-> L2R
    KC -.-> L2C
    KD -.-> L2D
    
    KR -.-> L1R
    KC -.-> L1C
    KD -.-> L1D
```

**Two-Level Cache-Aware Block Hierarchy**

The `BlockParams` struct contains six key parameters defining block dimensions at each cache level:

| Cache Level | Rows | Columns | Depth |
|-------------|------|---------|-------|
| L2 (Last-level cache) | `l2_rows` | `l2_cols` | `l2_depth` |
| L1 (First-level cache) | `l1_rows` | `l1_cols` | `l1_depth` |

*Sources: [internal/block_params.h:32-44]()*

## Cache Size Configuration

The system defines platform-specific default cache sizes that inform the blocking strategy. These constants provide reasonable defaults when runtime cache detection is not available.

```mermaid
graph TB
    subgraph "Platform Detection"
        ARM["GEMMLOWP_ARM"]
        X86_64["GEMMLOWP_X86_64"]
        X86_32["GEMMLOWP_X86_32"]
        MIPS["GEMMLOWP_MIPS"]
        APPLE["__APPLE__"]
    end
    
    subgraph "Cache Configurations"
        ARM_L1["16KB L1"]
        ARM_L2["384KB L2"]
        
        APPLE_L1["48KB L1"]
        APPLE_L2["2MB L2"]
        
        X64_L1["32KB L1"]
        X64_L2["4MB L2"]
        
        X32_L1["32KB L1"]
        X32_L2["2MB L2"]
        
        MIPS_L1["32KB L1"]
        MIPS_L2["1MB L2"]
    end
    
    ARM --> ARM_L1
    ARM --> ARM_L2
    
    APPLE --> APPLE_L1
    APPLE --> APPLE_L2
    
    X86_64 --> X64_L1
    X86_64 --> X64_L2
    
    X86_32 --> X32_L1
    X86_32 --> X32_L2
    
    MIPS --> MIPS_L1
    MIPS --> MIPS_L2
```

**Platform-Specific Cache Size Defaults**

The cache size constants are defined with platform-specific optimizations:

| Platform | L1 Cache Size | L2 Cache Size | Notes |
|----------|---------------|---------------|-------|
| ARM/Android | 16KB | 384KB | Conservative for mobile devices |
| iPhone/iPad | 48KB | 2MB | Optimized for Apple silicon |
| x86-64 | 32KB | 4MB | Desktop-class hardware |
| x86-32 | 32KB | 2MB | Similar to x86-64 but more conservative |
| MIPS | 32KB | 1MB | MIPS architecture defaults |

*Sources: [internal/common.h:41-88]()*

## L2 Blocking Strategy

The L2 blocking strategy determines how matrices are subdivided into large blocks that should fit in the last-level cache. The `FindL2BlockSizes` function implements this logic with special considerations for threading and RHS-focused blocking.

```mermaid
graph TB
    subgraph "Input Parameters"
        ROWS["rows"]
        COLS["cols"] 
        DEPTH["depth"]
        THREADS["num_threads"]
        L2_BYTES["l2_bytes_to_use"]
        RHS_FACTOR["l2_rhs_factor"]
    end
    
    subgraph "L2 Blocking Logic"
        THREAD_ROWS["per_thread_rows = max(1, RoundUp<KernelFormat::kRows>(rows) / num_threads)"]
        
        DEPTH_CALC["l2_depth = RoundUp<kRegisterSize>(depth)"]
        
        COLS_CALC["max_cache_friendly_l2_cols = l2_rhs_factor * (l2_bytes_to_use / l2_depth)"]
        
        RHS_CHECK{"l2_rhs_factor == 1.0f?"}
        
        ROWS_NO_BLOCK["l2_rows = RoundUp<KernelFormat::kRows>(per_thread_rows)"]
        
        ROWS_BLOCK["Complex row blocking calculation based on remaining cache"]
    end
    
    subgraph "Output"
        L2_ROWS["l2_rows"]
        L2_COLS["l2_cols"]
        L2_DEPTH["l2_depth"]
    end
    
    ROWS --> THREAD_ROWS
    THREADS --> THREAD_ROWS
    
    DEPTH --> DEPTH_CALC
    DEPTH_CALC --> L2_DEPTH
    
    L2_BYTES --> COLS_CALC
    RHS_FACTOR --> COLS_CALC
    COLS_CALC --> L2_COLS
    
    RHS_FACTOR --> RHS_CHECK
    RHS_CHECK -->|Yes| ROWS_NO_BLOCK
    RHS_CHECK -->|No| ROWS_BLOCK
    
    ROWS_NO_BLOCK --> L2_ROWS
    ROWS_BLOCK --> L2_ROWS
```

**L2 Block Size Calculation Flow**

### Depth Blocking Limitation

The L2 blocking strategy deliberately avoids blocking in the depth dimension to prevent accuracy loss from storing intermediate results in low precision. Instead, `l2_depth` is simply rounded up to the next multiple of register size:

```
l2_depth = RoundUp<kRegisterSize>(depth)
```

### RHS-Focused Blocking

The system uses `l2_rhs_factor` to control cache allocation between LHS and RHS matrices. On x86 platforms, this factor is set to 1.0, meaning the entire L2 cache is dedicated to RHS blocks, with no L2 blocking for LHS.

### Threading Considerations

L2 row blocking accounts for multi-threading by calculating `per_thread_rows` based on the total number of worker threads, ensuring each thread works with appropriately sized blocks.

*Sources: [internal/block_params.h:55-101](), [internal/common.h:94-100]()*

## L1 Blocking Strategy

The L1 blocking strategy operates on the L2 blocks to create smaller blocks that fit efficiently in L1 cache. The `FindL1BlockSizes` function implements cache-aware subdivision with column dimension optimizations.

```mermaid
graph TB
    subgraph "L1 Input"
        L2_ROWS["L2 block rows"]
        L2_COLS["L2 block cols"]
        L2_DEPTH["L2 block depth"]
        L1_BYTES["l1_bytes_to_use"]
    end
    
    subgraph "L1 Blocking Decisions"
        NO_COL_BLOCK["l1_cols = cols (no L1 column blocking)"]
        
        DEPTH_CALC["Calculate max_cache_friendly_l1_depth based on kernel dimensions"]
        
        ROWS_CALC["Calculate max_cache_friendly_l1_rows based on remaining cache"]
    end
    
    subgraph "L1 Cache Budget"
        KERNEL_OVERHEAD["4 * KernelFormat::kRows * KernelFormat::kCols"]
        REMAINING_CACHE["l1_bytes_to_use - kernel_overhead"]
    end
    
    subgraph "L1 Output"
        L1_ROWS["l1_rows"]
        L1_COLS["l1_cols"] 
        L1_DEPTH["l1_depth"]
    end
    
    L2_COLS --> NO_COL_BLOCK
    NO_COL_BLOCK --> L1_COLS
    
    L1_BYTES --> KERNEL_OVERHEAD
    KERNEL_OVERHEAD --> REMAINING_CACHE
    REMAINING_CACHE --> DEPTH_CALC
    REMAINING_CACHE --> ROWS_CALC
    
    L2_DEPTH --> DEPTH_CALC
    DEPTH_CALC --> L1_DEPTH
    
    L2_ROWS --> ROWS_CALC
    L1_DEPTH --> ROWS_CALC
    L1_COLS --> ROWS_CALC
    ROWS_CALC --> L1_ROWS
```

**L1 Block Size Calculation Strategy**

### Column Blocking Policy

The L1 strategy does not perform blocking in the columns dimension, following a design similar to Eigen. This means `l1_cols` is always set to the full L2 column size:

```
l1_cols = cols  // No L1 blocking in columns dimension
```

### Cache Budget Allocation

The L1 cache budget calculation accounts for kernel overhead and divides the remaining cache between depth and row dimensions using the formula:

```
max_cache_friendly_l1_depth = (l1_bytes_to_use - 4 * kRows * kCols) / (kRows + kCols)
```

### Block Size Constraints

All L1 block sizes must be multiples of the corresponding kernel format dimensions, and the algorithm ensures this through `RoundUp` operations aligned with `KernelFormat::kRows`, `KernelFormat::kCols`, and register size boundaries.

*Sources: [internal/block_params.h:103-142]()*

## Side-Specific Block Parameters

The `SideBlockParams` structure provides a unified interface for LHS and RHS matrices by abstracting rows/columns into a generic 'width' concept. This enables writing generic code that works with either matrix side.

```mermaid
graph TB
    subgraph "BlockParams"
        BP_L1R["l1_rows"]
        BP_L1C["l1_cols"]
        BP_L1D["l1_depth"]
        BP_L2R["l2_rows"]
        BP_L2C["l2_cols"]
        BP_L2D["l2_depth"]
    end
    
    subgraph "Side Enumeration"
        SIDE_LHS["Side::Lhs"]
        SIDE_RHS["Side::Rhs"]
    end
    
    subgraph "LHS SideBlockParams"
        LHS_L1W["l1_width = l1_rows"]
        LHS_L2W["l2_width = l2_rows"]
        LHS_L1D["l1_depth"]
        LHS_L2D["l2_depth"]
    end
    
    subgraph "RHS SideBlockParams"
        RHS_L1W["l1_width = l1_cols"]
        RHS_L2W["l2_width = l2_cols"]
        RHS_L1D["l1_depth"]
        RHS_L2D["l2_depth"]
    end
    
    BP_L1R --> LHS_L1W
    BP_L2R --> LHS_L2W
    BP_L1D --> LHS_L1D
    BP_L2D --> LHS_L2D
    
    BP_L1C --> RHS_L1W
    BP_L2C --> RHS_L2W
    BP_L1D --> RHS_L1D
    BP_L2D --> RHS_L2D
    
    SIDE_LHS -.-> LHS_L1W
    SIDE_RHS -.-> RHS_L1W
```

**Side-Specific Block Parameter Mapping**

The `GetSideBlockParams` function transforms the general `BlockParams` into side-specific parameters based on the `Side` enumeration:

| Side | Width Mapping | Depth Mapping |
|------|---------------|---------------|
| `Side::Lhs` | `l1_width = l1_rows`<br/>`l2_width = l2_rows` | Direct copy of depth parameters |
| `Side::Rhs` | `l1_width = l1_cols`<br/>`l2_width = l2_cols` | Direct copy of depth parameters |

This abstraction allows the packing and computation stages to use generic algorithms that work with either LHS or RHS matrices without duplicate code paths.

*Sources: [internal/block_params.h:145-173]()*

## Integration with Compute Pipeline

The cache-aware blocking strategy integrates directly with the compute pipeline through the `ComputeImpl` class, which uses the calculated block parameters to orchestrate cache-friendly computation patterns.

```mermaid
graph TB
    subgraph "BlockParams Usage"
        BP["BlockParams"]
        L2_LOOP["L2 Block Loop (depth)"]
        L1_LOOP["L1 Block Loop (rows × cols)"]
        KERNEL_EXEC["Kernel Execution"]
    end
    
    subgraph "Compute Flow"
        COMPUTE_START["Compute(depth)"]
        L2_DEPTH_ITER["for d in 0 to depth by l1_depth"]
        L1_ROWS_ITER["for r in 0 to l2_rows by l1_rows"]
        L1_EXEC["ComputeL1(r, rs, 0, l2_cols, d, ds)"]
        KERNEL_RUNS["Multiple ComputeRun() calls"]
    end
    
    subgraph "Cache Optimization"
        L1_FIT["L1 blocks fit in L1 cache"]
        L2_FIT["L2 blocks fit in L2 cache"]
        PREFETCH["Memory prefetching"]
    end
    
    BP --> COMPUTE_START
    COMPUTE_START --> L2_DEPTH_ITER
    L2_DEPTH_ITER --> L1_ROWS_ITER
    L1_ROWS_ITER --> L1_EXEC
    L1_EXEC --> KERNEL_RUNS
    
    L1_EXEC --> L1_FIT
    L2_DEPTH_ITER --> L2_FIT
    KERNEL_RUNS --> PREFETCH
```

**Block Parameter Integration in Compute Pipeline**

The `Compute` method in `ComputeImpl` implements a nested loop structure that respects the calculated block boundaries:

1. **L2 Depth Iteration**: Processes depth in `l1_depth` increments up to `l2_depth`
2. **L1 Row Iteration**: Processes rows in `l1_rows` increments up to `l2_rows`  
3. **L1 Computation**: Calls `ComputeL1` with full column width (`l2_cols`)

This structure ensures that:
- Working sets fit within cache boundaries
- Memory access patterns are cache-friendly
- Kernel execution operates on optimally-sized blocks

*Sources: [internal/compute.h:51-63](), [internal/compute.h:91-102]()*

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/allocator.h](internal/allocator.h)
- [internal/platform.h](internal/platform.h)
- [meta/multi_thread_common.h](meta/multi_thread_common.h)
- [public/map.h](public/map.h)
- [test/test.h](test/test.h)
- [test/test_blocking_counter.cc](test/test_blocking_counter.cc)

</details>



This page covers gemmlowp's custom memory management system, which is designed to minimize allocation overhead and optimize memory usage patterns for matrix operations. The system includes a custom allocator with reserve/commit patterns, platform-specific aligned memory allocation, and multi-threaded memory management strategies.

For information about the data processing pipeline that uses this memory system, see [Data Processing Pipeline](#4). For details about multi-threading coordination, see [Context Management and Threading](#3.2).

## Core Allocator System

The gemmlowp library implements a custom `Allocator` class that reduces memory allocation overhead through a reserve-commit-decommit pattern. This design is specifically optimized for Android platforms where frequent malloc/free operations can be expensive due to aggressive page unmapping.

### Allocator Architecture

```mermaid
flowchart TD
    subgraph "Allocator Lifecycle"
        INIT["Allocator()"]
        RESERVE["Reserve<T>(n)"]
        COMMIT["Commit()"]
        GETPTR["GetPointer<T>(handle)"]
        DECOMMIT["Decommit()"]
        DESTROY["~Allocator()"]
    end
    
    subgraph "Handle Management"
        HANDLE["Handle"]
        TYPEID["TypeId"]
        GEN["generation_t"]
    end
    
    subgraph "Storage Management"
        STORAGE["storage_"]
        OFFSETS["reserved_blocks_offsets_[]"]
        ALIGNMENT["kAlignment = kDefaultCacheLineSize"]
    end
    
    INIT --> RESERVE
    RESERVE --> HANDLE
    HANDLE --> TYPEID
    HANDLE --> GEN
    RESERVE --> COMMIT
    COMMIT --> STORAGE
    STORAGE --> ALIGNMENT
    STORAGE --> OFFSETS
    COMMIT --> GETPTR
    GETPTR --> HANDLE
    GETPTR --> DECOMMIT
    DECOMMIT --> RESERVE
    DECOMMIT --> DESTROY
    
    RESERVE -.-> OFFSETS
```

**Allocator Lifecycle and Handle Management**

Sources: [internal/allocator.h:72-197]()

The `Allocator` class follows a strict lifecycle pattern:

1. **Reserve Phase**: Users call `Reserve<T>(n)` to reserve space for `n` elements of type `T`, receiving a `Handle` object
2. **Commit Phase**: A single `Commit()` call allocates the entire storage buffer using platform-specific aligned allocation
3. **Access Phase**: `GetPointer<T>(handle)` returns typed pointers to reserved blocks
4. **Decommit Phase**: `Decommit()` releases the logical allocation while retaining physical storage for reuse

The system supports up to `kMaxBlocks = 5` simultaneous reservations and uses `kAlignment = kDefaultCacheLineSize` for optimal cache performance.

### Type Safety and Handle Validation

```mermaid
classDiagram
    class Allocator {
        +Reserve~T~(size_t n) Handle
        +GetPointer~T~(Handle h) T*
        +Commit() void
        +Decommit() void
        -generation_t generation_
        -reserved_blocks_offsets_[kMaxBlocks]
        -storage_size_ size_t
        -storage_ void*
    }
    
    class Handle {
        -index_ uint8_t
        -generation_ generation_t
        -type_ TypeId
    }
    
    class TypeId {
        <<enumeration>>
        Uint8
        Int8
        Uint16
        Int16
        Uint32
        Int32
    }
    
    Allocator --> Handle : creates
    Handle --> TypeId : validates
    Allocator --> TypeId : validates
```

**Type Safety Through Handle System**

Sources: [internal/allocator.h:46-71](), [internal/allocator.h:123-167]()

The `Handle` class provides type safety and lifecycle validation:
- `TypeId` enum ensures type consistency between `Reserve<T>()` and `GetPointer<T>()`
- `generation_` field prevents use of handles from previous commit cycles
- `index_` identifies the specific reserved block within the allocator

## Platform-Specific Memory Allocation

Gemmlowp abstracts platform-specific memory allocation through wrapper functions that provide aligned memory allocation across Windows, POSIX, and Android platforms.

### Aligned Memory Allocation

```mermaid
flowchart TD
    subgraph "Platform Detection"
        WIN32["_WIN32"]
        ANDROID["ANDROID"]
        POSIX["POSIX"]
    end
    
    subgraph "Windows Implementation"
        WIN_ALLOC["_aligned_malloc(size, alignment)"]
        WIN_FREE["_aligned_free(memptr)"]
    end
    
    subgraph "Android Implementation"
        AND_CHECK["__ANDROID_API__ < 18"]
        MEMALIGN["memalign(alignment, size)"]
        POSIX_MEMALIGN["posix_memalign(&memptr, alignment, size)"]
        STD_FREE["free(memptr)"]
    end
    
    subgraph "POSIX Implementation"
        POSIX_ALLOC["posix_memalign(&memptr, alignment, size)"]
        POSIX_FREE["free(memptr)"]
    end
    
    WIN32 --> WIN_ALLOC
    WIN32 --> WIN_FREE
    ANDROID --> AND_CHECK
    AND_CHECK -->|"API < 18"| MEMALIGN
    AND_CHECK -->|"API >= 18"| POSIX_MEMALIGN
    ANDROID --> STD_FREE
    POSIX --> POSIX_ALLOC
    POSIX --> POSIX_FREE
```

**Platform-Specific Aligned Allocation Strategy**

Sources: [internal/platform.h:56-115]()

The platform abstraction handles specific Android compatibility issues:
- Uses `memalign()` on Android API levels below 18
- Falls back to `memalign()` on Android API 18 x86 builds due to missing `posix_memalign`
- Provides consistent `aligned_alloc()` and `aligned_free()` interface across all platforms

## Multi-threaded Memory Management

In multi-threaded contexts, each worker thread maintains its own allocator instance to avoid contention while sharing the overall memory management strategy.

### Thread-Local Allocation Pattern

| Thread Type | Allocator Ownership | Memory Scope |
|-------------|-------------------|--------------|
| Main Thread | Owns primary allocator | Coordinates allocation |
| Worker Threads | Local allocator instances | Thread-local temporary data |
| Blocking Counter | N/A | Synchronization only |

Sources: [meta/multi_thread_common.h:38-51](), [test/test_blocking_counter.cc:26-93]()

The multi-threaded memory management follows these principles:
- Each worker thread receives its own allocator instance during task distribution
- The main thread coordinates memory allocation but doesn't centrally manage worker memory
- `BlockingCounter` provides synchronization without direct memory management involvement

## Matrix Memory Mapping

Gemmlowp uses a non-owning memory mapping approach where `MatrixMap` and `VectorMap` classes provide views into existing buffers without taking ownership.

### Memory Mapping Architecture

```mermaid
classDiagram
    class MatrixMap~tScalar, tOrder~ {
        -data_ tScalar*
        -rows_ int
        -cols_ int
        -stride_ int
        +data() tScalar*
        +data(row, col) tScalar*
        +block(start_row, start_col, block_rows, block_cols) MatrixMap
    }
    
    class VectorMap~tScalar, tShape~ {
        -data_ tScalar*
        -size_ int
        +data() tScalar*
        +data(index) tScalar*
        +block(start, len) VectorMap
    }
    
    class VectorDup~tScalar, tShape~ {
        -data_ tScalar
        -size_ int
        +operator()(index) tScalar&
        +block(start, len) VectorDup
    }
    
    class TestMatrix~tScalar, tOrder~ {
        -storage vector~tScalar~
        +Resize(rows, cols) void
        +map() MatrixMap&
        +const_map() MatrixMap
    }
    
    MatrixMap --|> TestMatrix : "maps to"
    VectorMap --|> MatrixMap : "extracts from"
    VectorDup --|> VectorMap : "duplicates"
```

**Matrix Memory Mapping Class Hierarchy**

Sources: [public/map.h:31-142](), [test/test.h:46-93]()

The mapping system provides:
- **Non-owning Views**: `MatrixMap` and `VectorMap` reference external memory without ownership
- **Test Infrastructure**: `Matrix` class in test framework owns storage while providing `MatrixMap` interface
- **Specialized Vectors**: `VectorDup` efficiently represents vectors with identical values

## Memory Optimization Strategies

Gemmlowp employs several memory optimization strategies specifically designed for GEMM workloads and mobile platforms.

### Allocation Patterns and Cache Optimization

| Strategy | Implementation | Benefit |
|----------|---------------|---------|
| Batch Allocation | Reserve multiple blocks, single commit | Reduces malloc/free overhead |
| Alignment | `kDefaultCacheLineSize` alignment | Optimizes cache line usage |
| Persistent Storage | Reuse storage across commits | Amortizes allocation cost |
| Power-of-2 Sizing | `RoundUpToPowerOfTwo()` for storage size | Reduces fragmentation |

Sources: [internal/allocator.h:95-106](), [internal/allocator.h:169-174]()

### Android-Specific Optimizations

The memory system includes specific optimizations for Android's Bionic allocator:

- **Reduced malloc/free frequency**: The reserve/commit pattern converts N allocations into 1
- **Stack allocation avoidance**: Custom allocator handles cases where `alloca()` is limited
- **Platform-specific alignment**: Uses appropriate alignment functions based on Android API level

Sources: [internal/allocator.h:22-27](), [internal/platform.h:33-47]()

The memory management system integrates tightly with gemmlowp's overall architecture, providing the foundation for efficient matrix operations while minimizing allocation overhead across diverse platform environments.

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/block_params.h](internal/block_params.h)
- [internal/common.h](internal/common.h)
- [internal/compute.h](internal/compute.h)
- [internal/output.h](internal/output.h)
- [internal/output_neon.h](internal/output_neon.h)
- [internal/pack.h](internal/pack.h)
- [internal/pack_neon.h](internal/pack_neon.h)
- [internal/unpack.h](internal/unpack.h)
- [public/output_stages.h](public/output_stages.h)
- [test/benchmark.cc](test/benchmark.cc)

</details>



This document provides a comprehensive overview of the four-stage data processing pipeline that forms the core of gemmlowp's GEMM execution engine. The pipeline transforms input matrices through optimized data layouts, performs cache-aware computation, and applies flexible post-processing to produce final results.

For information about the overall GEMM execution architecture, see [Core Architecture](#3). For details about platform-specific kernel implementations, see [Kernel System](#6).

## Pipeline Overview

The gemmlowp data processing pipeline consists of four sequential stages that work together to optimize matrix multiplication performance:

```mermaid
flowchart TD
    INPUT["Input Matrices<br/>(LHS & RHS)"] --> PACK["Pack Stage<br/>Data Layout Optimization"]
    PACK --> COMPUTE["Compute Stage<br/>Cache-Aware Kernel Execution"]
    COMPUTE --> UNPACK["Unpack Stage<br/>Result Processing"]
    UNPACK --> OUTPUT["Output Pipeline<br/>Post-Processing & Final Storage"]
    OUTPUT --> RESULT["Final Result Matrix"]
    
    PACK --> PLB["PackedSideBlock<br/>Optimized Data Layout"]
    COMPUTE --> PR["PackedResult<br/>Raw Computation Output"]
    UNPACK --> INT32["int32 Accumulator Values"]
    OUTPUT --> FINAL["Quantized Final Values"]
```

**Four-Stage Data Processing Pipeline**

Each stage is designed to maximize performance through different optimization strategies:

| Stage | Primary Optimization | Key Data Structure | Main Function |
|-------|---------------------|-------------------|---------------|
| Pack | Data layout and prefetching | `PackedSideBlock` | Cache-friendly memory access |
| Compute | Kernel execution and blocking | `PackedResult` | Arithmetic throughput |
| Unpack | Zero-point compensation | Raw `int32` arrays | Numerical accuracy |
| Output | Quantization and casting | Final data types | Memory efficiency |

Sources: [internal/pack.h:39-128](), [internal/compute.h:28-103](), [internal/unpack.h:30-56](), [internal/output.h:33-567]()

## Stage 1: Data Packing

The packing stage transforms input matrix blocks into memory layouts optimized for kernel consumption. This stage is implemented primarily through the `PackedSideBlock` template class and the `PackLhs`/`PackRhs` functions.

```mermaid
flowchart LR
    subgraph INPUT ["Input Matrix Blocks"]
        LHS["LHS Matrix Block<br/>MatrixMap"]
        RHS["RHS Matrix Block<br/>MatrixMap"]
    end
    
    subgraph PACK_PROCESS ["Packing Process"]
        SM["SideMap<br/>Width/Depth Addressing"]
        PRB["PackingRegisterBlock<br/>Small Block Processing"]
        PSI["PackSideBlockImpl<br/>Large-Scale Packing"]
    end
    
    subgraph PACKED ["Packed Data"]
        PSB_L["PackedSideBlock<br/>(LHS Format)"]
        PSB_R["PackedSideBlock<br/>(RHS Format)"]
        SUMS["sums_of_each_slice<br/>int32 arrays"]
    end
    
    LHS --> SM
    RHS --> SM
    SM --> PRB
    PRB --> PSI
    PSI --> PSB_L
    PSI --> PSB_R
    PSI --> SUMS
```

**Data Packing Architecture**

The `PackedSideBlock` class provides the core abstraction for packed data:

- **Memory Management**: Uses `Allocator::Handle` for buffer management
- **Sequential Access**: Position-based traversal optimized for computation order
- **Format Awareness**: Templated on `KernelSideFormat` for platform-specific layouts
- **Sum Computation**: Maintains `sums_of_each_slice` arrays for zero-point compensation

Key packing operations are performed by `PackingRegisterBlock`, which handles register-sized data blocks and can be specialized for SIMD architectures. The generic implementation in [internal/pack.h:207-290]() shows the two-step process: completing partial blocks through zero-extension, then packing complete blocks into the destination format.

Sources: [internal/pack.h:39-128](), [internal/pack.h:207-290](), [internal/pack.h:402-430]()

## Stage 2: Compute Stage

The compute stage orchestrates kernel execution using cache-aware blocking strategies. The `ComputeImpl` class manages the nested loop structure that processes packed data through multiple cache hierarchy levels.

```mermaid
flowchart TD
    subgraph INPUTS ["Compute Inputs"]
        PLB["PackedLhs<br/>Packed LHS Data"]
        PRB["PackedRhs<br/>Packed RHS Data"]
        KERNEL["KernelBase<br/>Platform Kernel"]
        BP["BlockParams<br/>Cache Parameters"]
    end
    
    subgraph COMPUTE_IMPL ["ComputeImpl Execution"]
        L2["L2 Cache Level<br/>Depth Iteration"]
        L1["L1 Cache Level<br/>Row/Col Iteration"]
        RUN["ComputeRun<br/>Kernel Invocation"]
    end
    
    subgraph OUTPUT ["Compute Output"]
        PR["PackedResult<br/>Raw int32 Results"]
        RESULT_BLOCK["MatrixMap Block<br/>Column-Major Layout"]
    end
    
    PLB --> COMPUTE_IMPL
    PRB --> COMPUTE_IMPL
    KERNEL --> RUN
    BP --> L2
    
    L2 --> L1
    L1 --> RUN
    RUN --> PR
    PR --> RESULT_BLOCK
```

**Compute Stage Architecture**

The compute stage implements a three-level nested loop structure:

1. **L2 Level**: Processes depth in `l1_depth` increments to fit in L1 cache
2. **L1 Level**: Processes rows and columns in kernel-sized blocks
3. **Run Level**: Invokes the actual kernel through `KernelBase::Run`

The `ComputeRun` method [internal/compute.h:79-89]() performs the critical kernel invocation, seeking to the correct positions in packed data and calling the platform-specific kernel with appropriate strides and data pointers.

Sources: [internal/compute.h:28-103](), [internal/compute.h:51-63](), [internal/compute.h:79-89]()

## Stage 3: Data Unpacking

The unpacking stage processes raw computation results, applying zero-point compensation and preparing data for the output pipeline. This stage handles the mathematical complexities of quantized arithmetic.

```mermaid
flowchart LR
    subgraph UNPACK_INPUT ["Unpacking Inputs"]
        PR["PackedResult<br/>int32 Matrix"]
        LHS_SUMS["lhs_sums_of_each_slice<br/>VectorMap"]
        RHS_SUMS["rhs_sums_of_each_slice<br/>VectorMap"]
        OFFSETS["LhsOffset & RhsOffset<br/>Zero-point Values"]
    end
    
    subgraph UNPACK_PROCESS ["UnpackResultBlock Process"]
        LOAD["Load<RegisterBlockType><br/>Load Raw Values"]
        COMPENSATE["Zero-point Compensation<br/>BroadcastMulAdd Operations"]
        PIPELINE["OutputPipelineExecutor<br/>Apply Transformations"]
    end
    
    subgraph UNPACK_OUTPUT ["Unpacking Output"]
        FINAL["Final Result Matrix<br/>Processed Values"]
    end
    
    PR --> LOAD
    LHS_SUMS --> COMPENSATE
    RHS_SUMS --> COMPENSATE
    OFFSETS --> COMPENSATE
    LOAD --> COMPENSATE
    COMPENSATE --> PIPELINE
    PIPELINE --> FINAL
```

**Data Unpacking Process**

The unpacking process implements the mathematical formula for converting raw accumulator values to properly offset results. The key operations in `UnpackResultBlock` [internal/unpack.h:89-127]() include:

1. **Loading**: Raw `int32` values from `PackedResult` into register blocks
2. **Compensation**: Zero-point arithmetic using `BroadcastMulAdd` operations
3. **Pipeline**: Applying the output pipeline for final transformations

The unpacking stage handles different register block sizes (1x1, 4x1, 8x1, 4x4, 8x4) to optimize for various matrix geometries and maintain efficient memory access patterns.

Sources: [internal/unpack.h:30-56](), [internal/unpack.h:89-127](), [internal/unpack.h:132-276]()

## Stage 4: Output Pipeline

The output pipeline provides a flexible framework for applying post-processing transformations to unpacked results. The pipeline is implemented as a compile-time sequence of output stages that can include quantization, clamping, bias addition, and type casting.

```mermaid
flowchart LR
    subgraph PIPELINE_STAGES ["Output Pipeline Stages"]
        QUANTIZE["OutputStageQuantizeDown<br/>Scale & Shift Operations"]
        BIAS["OutputStageBiasAddition<br/>Vector Broadcast"]
        CLAMP["OutputStageClamp<br/>Min/Max Bounds"]
        CAST["OutputStageSaturatingCast<br/>Type Conversion"]
    end
    
    subgraph EXECUTION ["Pipeline Execution"]
        EXECUTOR["OutputPipelineExecutor<br/>Recursive Evaluation"]
        EVAL["OutputStageEvalImpl<br/>Stage-specific Logic"]
        STORE["StoreFinalOutput<br/>Memory Storage"]
    end
    
    INT32_IN["int32 Input Values"] --> QUANTIZE
    QUANTIZE --> BIAS
    BIAS --> CLAMP
    CLAMP --> CAST
    CAST --> EXECUTOR
    EXECUTOR --> EVAL
    EVAL --> STORE
    STORE --> FINAL_OUT["Final Output Matrix"]
```

**Output Pipeline Architecture**

The output pipeline uses template metaprogramming to create efficient, compile-time unrolled processing chains. Key components include:

- **Stage Definitions**: Various `OutputStage*` structs defining transformations [public/output_stages.h:40-205]()
- **Evaluation System**: `OutputStageEvalImpl` templates for stage-specific processing [internal/output.h:44-63]()
- **Pipeline Execution**: `OutputPipelineExecutor` managing the complete transformation chain [internal/output.h:536-567]()

Platform-specific optimizations are provided through SIMD implementations, such as the NEON specializations in [internal/output_neon.h:26-693]() that implement efficient saturating casts and register block operations.

Common output pipeline configurations include:
- **Standard**: Quantization + Saturating cast to uint8
- **Bias Addition**: Quantization + Bias + Saturating cast
- **Activation**: Quantization + Clamp (ReLU) + Saturating cast

Sources: [internal/output.h:33-567](), [public/output_stages.h:40-205](), [internal/output_neon.h:26-693]()

## Pipeline Integration

The four stages work together through well-defined interfaces that maintain data flow and optimize memory access patterns. The complete pipeline flow is orchestrated by higher-level GEMM functions that manage block scheduling and threading.

```mermaid
flowchart TD
    subgraph INTEGRATION ["Pipeline Integration"]
        SINGLE["SingleThreadGemm<br/>Sequential Execution"]
        MULTI["MultiThreadGemm<br/>Parallel Execution"]
        DISPATCH["DispatchGemmShape<br/>Size-based Selection"]
    end
    
    subgraph MEMORY ["Memory Management"]
        ALLOCATOR["Allocator<br/>Handle-based Buffers"]
        BLOCKS["BlockParams<br/>Cache-aware Sizing"]
    end
    
    subgraph COORDINATION ["Stage Coordination"]
        PACK_COORD["Pack Coordination<br/>PackLhs + PackRhs"]
        COMPUTE_COORD["Compute Coordination<br/>ComputeImpl::Compute"]
        UNPACK_COORD["Unpack Coordination<br/>UnpackResult"]
        OUTPUT_COORD["Output Coordination<br/>OutputPipelineExecutor"]
    end
    
    SINGLE --> PACK_COORD
    MULTI --> PACK_COORD
    DISPATCH --> SINGLE
    DISPATCH --> MULTI
    
    ALLOCATOR --> PACK_COORD
    BLOCKS --> COMPUTE_COORD
    
    PACK_COORD --> COMPUTE_COORD
    COMPUTE_COORD --> UNPACK_COORD
    UNPACK_COORD --> OUTPUT_COORD
```

**Pipeline Integration and Coordination**

The pipeline stages are coordinated through the main GEMM execution functions, which handle:

- **Memory Allocation**: Using `Allocator` for efficient buffer management
- **Block Scheduling**: Applying `BlockParams` for cache-friendly data access
- **Stage Sequencing**: Ensuring proper data flow between pipeline stages
- **Error Handling**: Managing partial blocks and boundary conditions

The integration ensures that each stage receives appropriately formatted data while maintaining the performance optimizations that make gemmlowp efficient for low-precision matrix operations.

Sources: [internal/common.h:34-182](), [internal/block_params.h:32-143](), [test/benchmark.cc:70-136]()

---

# Page: Data Packing

# Data Packing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/pack.h](internal/pack.h)
- [internal/pack_neon.h](internal/pack_neon.h)

</details>



Data packing is the first stage of gemmlowp's processing pipeline that transforms input matrix blocks from their original memory layout into kernel-optimized packed formats. This transformation enables efficient cache-friendly access patterns during the subsequent compute stage.

For information about the overall processing pipeline, see [Data Processing Pipeline](#4). For details about kernel formats and their requirements, see [Kernel Architecture](#6.1). For the compute stage that consumes packed data, see [Compute Stage](#4.2).

## Purpose and Overview

The packing stage addresses the fundamental challenge that input matrices are typically stored in row-major or column-major order, but kernels require specific data layouts optimized for SIMD operations and cache efficiency. Data packing reorganizes matrix blocks into these kernel-specific formats while handling boundary conditions and computing auxiliary data needed for quantization.

## Data Flow Architecture

```mermaid
flowchart TD
    INPUT["Input Matrix Block<br/>(Row/Column Major)"] --> SIDEMAP["SideMap<br/>Width/Depth Addressing"]
    SIDEMAP --> IMPL["PackSideBlockImpl<br/>Main Packing Logic"]
    IMPL --> REGBLOCK["PackingRegisterBlock<br/>Small Block Processing"]
    REGBLOCK --> PACKED["PackedSideBlock<br/>Kernel-Ready Format"]
    
    PACKED --> KERNELDATA["Packed Data Buffer"]
    PACKED --> SUMS["Sums of Each Slice<br/>For Zero-Point Compensation"]
    
    subgraph "Entry Points"
        PACKLHS["PackLhs()"]
        PACKRHS["PackRhs()"]
    end
    
    PACKLHS --> SIDEMAP
    PACKRHS --> SIDEMAP
    
    subgraph "Memory Management"
        ALLOC["Allocator"]
        HANDLES["Memory Handles"]
    end
    
    PACKED --> ALLOC
    ALLOC --> HANDLES
```

Sources: [internal/pack.h:15-26](), [internal/pack.h:402-430]()

## Core Data Structures

### PackedSideBlock

The `PackedSideBlock` class represents a packed block of either LHS or RHS matrix data in kernel-optimized format.

| Component | Purpose | Type |
|-----------|---------|------|
| `data_handle_` | Packed matrix data buffer | `Allocator::Handle` |
| `sums_of_each_slice_handle_` | Auxiliary sums for quantization | `Allocator::Handle` |
| `params_` | Block size parameters (L1/L2) | `SideBlockParams` |
| `pos_` | Sequential access position | `int` |

Key methods:
- `seek_run()` / `seek_next_cell()` - Sequential data access
- `current_data()` - Access packed data buffer
- `sums_of_each_slice()` - Access auxiliary sums

Sources: [internal/pack.h:39-128]()

### SideMap

The `SideMap` class provides width/depth addressing for matrix blocks, abstracting away the row/column distinction between LHS and RHS matrices.

```mermaid
classDiagram
    class SideMap {
        +Scalar* data_
        +int width_
        +int depth_
        +int stride_
        +SideMapOrder kOrder
        +data(w, d) Scalar*
        +operator()(w, d) Scalar
        +block(start_w, start_d, w, d) SideMap
    }
    
    class SideMapOrder {
        <<enumeration>>
        WidthMajor
        DepthMajor
    }
    
    SideMap --> SideMapOrder
    
    note for SideMap "Width/Depth abstraction allows\nunified handling of LHS and RHS"
```

Sources: [internal/pack.h:130-189]()

## Packing Process Flow

### Hierarchical Packing Structure

The packing process operates at three hierarchical levels to optimize for different cache levels:

```mermaid
flowchart TD
    PACKL2["PackL2()<br/>L2 Cache Level<br/>Full Block Processing"] --> PACKL1["PackL1()<br/>L1 Cache Level<br/>Kernel Width Strips"]
    PACKL1 --> PACKRUN["PackRun()<br/>Register Level<br/>SIMD-Sized Chunks"]
    
    PACKRUN --> REGBLOCK["PackingRegisterBlock<br/>Fixed-Size Processing"]
    
    subgraph "Register Block Processing"
        COMPLETE["UseCompleteSrcInPlace()<br/>or<br/>MakeCompleteSrc()"]
        PACK["Pack()<br/>Core Transformation"]
    end
    
    REGBLOCK --> COMPLETE
    COMPLETE --> PACK
    
    subgraph "Boundary Handling"
        ALIGNED["Aligned Blocks<br/>Direct Processing"]
        UNALIGNED["Unaligned Blocks<br/>Copy + Zero-Extend"]
    end
    
    COMPLETE --> ALIGNED
    COMPLETE --> UNALIGNED
```

Sources: [internal/pack.h:318-336](), [internal/pack.h:340-346](), [internal/pack.h:365-392]()

### Register Block Processing

The `PackingRegisterBlockBase` handles the critical inner loop of packing:

1. **Complete Source Preparation**: Ensures a complete block of source data
   - `UseCompleteSrcInPlace()` for aligned boundaries
   - `MakeCompleteSrc()` for unaligned boundaries with zero-extension

2. **Core Packing**: Transforms complete source blocks into kernel format
   - Cell-by-cell processing according to `KernelSideFormat`
   - Zero-point adjustment and sum computation
   - Sequential writing to packed buffer

Sources: [internal/pack.h:195-290]()

## Architecture-Specific Optimizations

### NEON Optimizations

The NEON-optimized packing leverages ARM SIMD instructions for efficient data reorganization:

```mermaid
flowchart LR
    subgraph "Generic Packing"
        GENERIC["PackingRegisterBlockBase<br/>Scalar Implementation"]
    end
    
    subgraph "NEON Optimizations"
        DEPTH4x2["DepthMajorSideFormatNCells4x2<br/>NEON Specialization"]
        WIDTH4x2["WidthMajorSideFormatNCells4x2<br/>NEON Specialization"]
        INT8FAST["Int8FastKernelFormat<br/>Fast int8 Processing"]
    end
    
    GENERIC -.->|"Template Specialization"| DEPTH4x2
    GENERIC -.->|"Template Specialization"| WIDTH4x2
    GENERIC -.->|"Template Specialization"| INT8FAST
    
    subgraph "NEON Operations"
        VZIP["vzipq_u8()<br/>Data Interleaving"]
        VADDL["vaddl_u8()<br/>Sum Computation"]
        VPADDLQ["vpaddlq_u8()<br/>Pairwise Addition"]
    end
    
    DEPTH4x2 --> VZIP
    WIDTH4x2 --> VZIP
    INT8FAST --> VADDL
    
    WIDTH4x2 --> VPADDLQ
```

Key NEON optimizations:
- **Data Interleaving**: Uses `vzipq_u8()` for efficient 4x2 cell reordering
- **Vectorized Sums**: Computes sums using `vaddl_u8()` and `vpaddlq_u8()`
- **Sign Bit Manipulation**: Fast uint8→int8 conversion using XOR with `0x80`

Sources: [internal/pack_neon.h:32-130](), [internal/pack_neon.h:136-247](), [internal/pack_neon.h:257-319]()

## Entry Points and API

### PackLhs and PackRhs Functions

The main API functions provide template-based dispatch to appropriate packing implementations:

| Function | Purpose | Matrix Mapping |
|----------|---------|----------------|
| `PackLhs()` | Pack left-hand side matrix | `RowMajor → WidthMajor` or `ColMajor → DepthMajor` |
| `PackRhs()` | Pack right-hand side matrix | `ColMajor → WidthMajor` or `RowMajor → DepthMajor` |

The functions automatically:
- Convert between `MatrixMap` row/column addressing and `SideMap` width/depth addressing
- Select appropriate `SideMapOrder` based on input matrix order
- Instantiate the correct `PackSideBlockImpl` template specialization

Sources: [internal/pack.h:402-430]()

### Platform-Specific Dispatch

The header includes platform-specific optimizations through conditional compilation:

```cpp
#ifdef GEMMLOWP_NEON
#include "pack_neon.h"
#elif defined(GEMMLOWP_SSE4)
#include "pack_sse.h"
#elif defined(GEMMLOWP_AVX2)
#include "pack_avx.h"
#elif defined(GEMMLOWP_MSA)
#include "pack_msa.h"
#endif
```

This enables automatic selection of the most optimized packing implementation available for the target platform.

Sources: [internal/pack.h:434-442]()

---

# Page: Compute Stage

# Compute Stage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/block_params.h](internal/block_params.h)
- [internal/common.h](internal/common.h)
- [internal/compute.h](internal/compute.h)
- [test/benchmark.cc](test/benchmark.cc)

</details>



The Compute Stage is the core computation engine in gemmlowp's data processing pipeline that orchestrates kernel execution using cache-friendly blocking strategies. It operates on already-packed LHS and RHS matrix blocks and produces packed result blocks by calling optimized computational kernels.

This stage sits between the data packing stage (see [Data Packing](#4.1)) and the data unpacking stage (see [Data Unpacking](#4.3)). For information about the mathematical kernels that execute the actual computations, see [Kernel System](#6).

## Architecture Overview

The Compute Stage is implemented primarily through the `ComputeImpl` class and the `Compute` function, which coordinate the execution of matrix multiplication kernels using a hierarchical blocking strategy optimized for CPU cache performance.

```mermaid
flowchart TD
    subgraph "Compute Stage Entry Point"
        CF["Compute()"]
        CI["ComputeImpl"]
    end
    
    subgraph "Input Data"
        PLhs["PackedLhs"]
        PRhs["PackedRhs"] 
        BP["BlockParams"]
        KB["KernelBase"]
    end
    
    subgraph "Output Data"
        PR["PackedResult"]
    end
    
    subgraph "Cache-Aware Blocking"
        L2B["L2 Block Iteration"]
        L1B["L1 Block Iteration"] 
        KR["Kernel Run Execution"]
    end
    
    CF --> CI
    PLhs --> CI
    PRhs --> CI
    BP --> CI
    KB --> CI
    
    CI --> L2B
    L2B --> L1B
    L1B --> KR
    
    KR --> PR
    
    CI --> PR
```

**Sources:** [internal/compute.h:28-49](), [internal/compute.h:106-114]()

## Hierarchical Blocking Strategy

The Compute Stage implements a two-level hierarchical blocking approach that optimizes memory access patterns for modern CPU cache hierarchies. This strategy divides the computation into L2-sized blocks (fitting in last-level cache) and L1-sized blocks (fitting in L1 cache).

### L2 Cache Blocking

The outer loop iterates through L2-sized blocks, which are designed to maximize utilization of the processor's last-level cache (typically L2 or L3 cache depending on architecture).

```mermaid
flowchart TD
    subgraph "L2 Blocking Logic"
        D2["Depth Loop (l2_depth chunks)"]
        R2["Row Loop (l2_rows chunks)"]
        CL1["Call ComputeL1()"]
    end
    
    subgraph "BlockParams Structure"
        L2R["l2_rows"]
        L2C["l2_cols"] 
        L2D["l2_depth"]
        L1R["l1_rows"]
        L1C["l1_cols"]
        L1D["l1_depth"]
    end
    
    D2 --> R2
    R2 --> CL1
    
    L2R --> R2
    L2D --> D2
    L2C --> CL1
    
    L1R --> CL1
    L1C --> CL1
    L1D --> CL1
```

**Sources:** [internal/compute.h:54-62](), [internal/block_params.h:32-44]()

### L1 Cache Blocking

The inner loop operates on L1-sized blocks to ensure optimal L1 cache utilization during kernel execution. This level directly interfaces with the computational kernels.

| Block Level | Purpose | Cache Target | Typical Size |
|-------------|---------|--------------|--------------|
| L2 Blocks | Maximize last-level cache usage | L2/L3 Cache | Platform-dependent |
| L1 Blocks | Optimize kernel execution | L1 Cache | ~16KB-32KB |
| Kernel Blocks | SIMD register utilization | CPU Registers | 4x4 to 8x8 elements |

**Sources:** [internal/compute.h:91-102](), [internal/common.h:66-87]()

## Kernel Execution Coordination

The `ComputeRun` method coordinates the actual kernel execution by positioning the packed matrix data and invoking the kernel's `Run` method.

```mermaid
flowchart LR
    subgraph "ComputeRun Execution Flow"
        SR["seek_run() on PackedLhs"]
        SC["seek_run() on PackedRhs"]
        MB["Map result block"]
        KR["kernel.Run()"]
        MI["Mark memory initialized"]
    end
    
    subgraph "Kernel Interface"
        KD["kernel data pointers"]
        KS["stride information"]
        KP["depth parameters"]
    end
    
    SR --> SC
    SC --> MB
    MB --> KR
    KR --> MI
    
    KD --> KR
    KS --> KR
    KP --> KR
```

The kernel execution process involves:

1. **Data Positioning**: Using `seek_run()` to position the packed LHS and RHS data pointers to the correct block locations
2. **Result Block Mapping**: Creating a view into the packed result matrix for the current block
3. **Kernel Invocation**: Calling the kernel's `Run` method with appropriate data pointers and stride information
4. **Memory Management**: Marking the computed result block as initialized for debugging tools

**Sources:** [internal/compute.h:79-89]()

## Implementation Details

### ComputeImpl Class Structure

The `ComputeImpl` class template is parameterized by the packed matrix types and manages the computation state:

```mermaid
classDiagram
    class ComputeImpl {
        -KernelBase kernel_
        -BlockParams block_params_
        -PackedResult* packed_result_
        -PackedLhs packed_lhs_
        -PackedRhs packed_rhs_
        +Compute(int depth)
        -ComputeL1(int start_row, int rows, int start_col, int cols, int start_depth, int depth)
        -ComputeRun(int start_row, int start_col, int start_depth, int depth)
        -MarkPackedResultBlockAsInitialized()
    }
    
    class KernelFormat {
        +kRows
        +kCols  
        +kDepth
    }
    
    ComputeImpl --> KernelFormat : "derives format from packed types"
```

**Sources:** [internal/compute.h:28-49](), [internal/compute.h:30-32]()

### Cache-Aware Parameters

The computation relies on cache-aware parameters defined in `BlockParams`, which are computed based on platform-specific cache sizes and kernel format requirements:

| Parameter | Description | Source |
|-----------|-------------|---------|
| `kDefaultL1CacheSize` | Platform-specific L1 cache size | [internal/common.h:66-87]() |
| `kDefaultL2CacheSize` | Platform-specific L2 cache size | [internal/common.h:66-87]() |
| `kDefaultL2RhsFactor` | Proportion of L2 cache for RHS blocks | [internal/common.h:94-100]() |

### Profiling Integration

The Compute Stage integrates with gemmlowp's profiling system through scoped profiling labels, enabling performance analysis of the computation phase.

**Sources:** [internal/compute.h:109]()

## Performance Characteristics

The Compute Stage's performance depends on several key factors:

- **Block Size Selection**: Optimal block sizes balance cache utilization with computational overhead
- **Kernel Efficiency**: The underlying kernel implementation directly impacts compute throughput  
- **Memory Access Patterns**: The hierarchical blocking minimizes cache misses and memory bandwidth requirements
- **Data Layout**: The packed data format optimizes for sequential memory access during kernel execution

**Sources:** [internal/block_params.h:55-101](), [test/benchmark.cc:114-116]()

---

# Page: Data Unpacking

# Data Unpacking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/unpack.h](internal/unpack.h)

</details>



## Purpose and Scope

The Data Unpacking stage is the third phase of gemmlowp's four-stage processing pipeline, responsible for converting the raw 32-bit integer accumulator results from kernel computation into the final output format. This stage performs critical zero-point bias compensation and executes the configurable output pipeline for quantization, activation functions, and data type conversion.

For information about the preceding computation stage, see [Compute Stage](#4.2). For details on the subsequent output transformations, see [Output Pipeline](#4.4).

## Core Data Structures

The unpacking process centers around the `PackedResult` class, which holds the intermediate computation results and provides structured access to the accumulated values.

### PackedResult Class

The `PackedResult` class manages the memory allocation and access patterns for computed matrix blocks.

| Component | Type | Purpose |
|-----------|------|---------|
| `matrix_handle_` | `Allocator::Handle` | Memory handle for int32 accumulator data |
| `block_params_` | `const BlockParams&` | L2 cache blocking dimensions |
| `Map()` | `MatrixMap<std::int32_t, MapOrder::ColMajor>` | Provides column-major access to results |

### Matrix Block Bounds

The `MatrixBlockBounds` structure defines the spatial coordinates and dimensions for unpacking operations:

```cpp
struct MatrixBlockBounds {
  int start_row;    // Starting row in destination matrix
  int start_col;    // Starting column in destination matrix  
  int rows;         // Number of rows in this block
  int cols;         // Number of columns in this block
}
```

**Sources:** [internal/unpack.h:30-69]()

## Zero-Point Compensation Process

The core mathematical operation in data unpacking is zero-point bias compensation, which corrects for the quantization offsets introduced during low-precision computation.

```mermaid
flowchart TD
    ACC["Raw Accumulator Values<br/>Load<RegisterBlockType>(src, src_row, src_col)"] --> LOAD_SUMS["Load Sum Vectors<br/>lhs_sums_of_each_slice<br/>rhs_sums_of_each_slice"]
    
    LOAD_SUMS --> LOAD_OFFSETS["Load Zero-Point Offsets<br/>lhs_offset, rhs_offset"]
    
    LOAD_OFFSETS --> ADD_KERNEL_ZP["Add Kernel Zero Points<br/>AddConstant<KernelLhsZeroPointInput><br/>AddConstant<KernelRhsZeroPointInput>"]
    
    ADD_KERNEL_ZP --> BROADCAST_MUL1["BroadcastMulAdd<br/>lhs_sums × rhs_offset → acc"]
    
    BROADCAST_MUL1 --> SCALE_RHS["Scale RHS Offset by Depth<br/>rhs_offset × depth"]
    
    SCALE_RHS --> BROADCAST_MUL2["BroadcastMulAdd<br/>(rhs_sums + rhs_offset) × lhs_offset → acc"]
    
    BROADCAST_MUL2 --> EXECUTE["Execute Output Pipeline<br/>executor.Execute(acc, dst, ...)"]
```

### Mathematical Formula

The zero-point compensation implements the following correction:
```
corrected_result = raw_accumulator 
                 + lhs_sums_of_each_slice × (rhs_offset + KernelRhsZeroPoint)
                 + (rhs_sums_of_each_slice + rhs_offset × depth) × (lhs_offset + KernelLhsZeroPoint)
```

**Sources:** [internal/unpack.h:89-127]()

## Block-wise Unpacking Strategy

The `UnpackResult` function implements a hierarchical blocking strategy that processes matrix data in progressively smaller chunks to optimize cache utilization and SIMD instruction efficiency.

```mermaid
flowchart TD
    START["UnpackResult Entry Point"] --> ORDER_CHECK{"Result Block Order"}
    
    ORDER_CHECK -->|RowMajor| ROW_MAJOR["Row-Major Optimized Path<br/>8×8 blocks with transpose"]
    ORDER_CHECK -->|ColMajor| COL_MAJOR["Column-Major Direct Path"]
    
    ROW_MAJOR --> LOOP_8x8["Outer Loop: 8-column blocks<br/>c8 += 8"]
    COL_MAJOR --> LOOP_4xN["Process 4-column blocks<br/>c += 4"]
    
    LOOP_8x8 --> PREFETCH_8x8["PrefetchResultBlock<8,8>"]
    LOOP_4xN --> PREFETCH_4xN["PrefetchResultBlock<8,4>"]
    
    PREFETCH_8x8 --> INNER_8x8["Inner Loop: 8-row blocks<br/>UnpackResultBlock<Int32x8x4>"]
    PREFETCH_4xN --> INNER_8x4["Process 8-row blocks<br/>UnpackResultBlock<Int32x8x4>"]
    
    INNER_8x8 --> TRANSPOSE["StoreFinalOutput<br/>8×8 transpose buffer"]
    INNER_8x4 --> FALLBACK_4x4["4×4 blocks<br/>UnpackResultBlock<Int32x4x4>"]
    
    FALLBACK_4x4 --> FALLBACK_1x4["1×4 blocks<br/>UnpackResultBlock<Int32x1x4>"]
    
    LOOP_4xN --> REMAINDER_COLS["Remaining columns<br/>1-column blocks"]
    REMAINDER_COLS --> PROCESS_1xN["UnpackResultBlock<Int32x8x1><br/>Int32x4x1, Int32x1x1"]
```

### RegisterBlock Size Hierarchy

The unpacking process uses different RegisterBlock sizes for optimal SIMD utilization:

| RegisterBlock Type | Usage Context | SIMD Efficiency |
|-------------------|---------------|-----------------|
| `Int32x8x8` | Row-major 8×8 transpose buffer | Maximum vectorization |
| `Int32x8x4` | Primary 8-row × 4-column blocks | High efficiency |
| `Int32x4x4` | Medium 4×4 blocks | Moderate efficiency |
| `Int32x8x1` | Column processing | Column-wise vectorization |
| `Int32x4x1` | Small column blocks | Partial vectorization |
| `Int32x1x4` | Row processing | Row-wise vectorization |
| `Int32x1x1` | Scalar fallback | No vectorization |

**Sources:** [internal/unpack.h:132-276]()

## Performance Optimizations

### Cache-Aware Prefetching

The `PrefetchResultBlock` function implements strategic memory prefetching to minimize cache misses during the unpacking process.

```mermaid
flowchart LR
    PREFETCH_START["PrefetchResultBlock<Rows,Cols>"] --> LHS_PREFETCH["Prefetch LHS Sums<br/>4-element stride<br/>lhs_sums_data + r"]
    
    LHS_PREFETCH --> SRC_PREFETCH["Prefetch Source Data<br/>Column-wise iteration<br/>src_data + r + c × stride"]
    
    SRC_PREFETCH --> OPTIMAL_CACHE["Optimal Cache Line Usage<br/>4-element alignment"]
```

### Row-Major Optimization Strategy

For row-major destination matrices, the system employs a specialized optimization using a transpose buffer to maintain memory access efficiency:

1. **8×8 Block Processing**: Processes 8×8 blocks using column-major intermediate storage
2. **Transpose Buffer**: Uses `dst_colmajor_buf[64]` for efficient SIMD operations  
3. **Final Storage**: Applies `StoreFinalOutput` with `LoadContiguous<DstScalarx8x8>` for optimized writing

### Output Pipeline Integration

Each RegisterBlock size has a dedicated `OutputPipelineExecutor` instance for efficient template specialization:

```cpp
OutputPipelineExecutor<OutputPipelineType, Int32x8x4> output_pipeline_executor_8x4(output_pipeline);
OutputPipelineExecutor<OutputPipelineType, Int32x4x4> output_pipeline_executor_4x4(output_pipeline);
// ... additional executors for each block size
```

**Sources:** [internal/unpack.h:71-87](), [internal/unpack.h:160-171](), [internal/unpack.h:173-194]()

---

# Page: Output Pipeline

# Output Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/output.h](internal/output.h)
- [internal/output_neon.h](internal/output_neon.h)
- [public/output_stages.h](public/output_stages.h)

</details>



The Output Pipeline is the final stage of gemmlowp's data processing pipeline that transforms 32-bit accumulator values from the compute stage into the desired output format. This system provides a flexible, composable framework for applying quantization, activation functions, bias addition, and type conversions to produce the final result matrix.

For information about the preceding data unpacking stage, see [Data Unpacking](#4.3). For details on the overall data processing pipeline architecture, see [Data Processing Pipeline](#4).

## Architecture Overview

The Output Pipeline operates as a chain of transformation stages that process data in RegisterBlock format. Each stage takes input data, applies a specific transformation, and produces output data that becomes input for the next stage.

```mermaid
flowchart TD
    subgraph input ["Input from Unpack Stage"]
        INT32["RegisterBlock<int32_t>"]
    end
    
    subgraph stages ["Pipeline Stages"]
        QUANT["OutputStageQuantizeDown*<br/>Quantization"]
        BIAS["OutputStageBiasAddition<br/>Bias Addition"]
        CLAMP["OutputStageClamp<br/>Value Clamping"]
        TANH["OutputStageTanh<br/>Activation Function"]
        CAST["OutputStageSaturatingCast*<br/>Type Conversion"]
    end
    
    subgraph executor ["Pipeline Executor"]
        EVAL["OutputPipelineEvalImpl<br/>Recursive Evaluation"]
        STORE["StoreFinalOutputImpl<br/>Matrix Storage"]
    end
    
    subgraph output ["Final Output"]
        RESULT["Destination Matrix<br/>uint8/int8/int16/int32"]
    end
    
    INT32 --> QUANT
    QUANT --> BIAS
    BIAS --> CLAMP
    CLAMP --> TANH
    TANH --> CAST
    CAST --> EVAL
    EVAL --> STORE
    STORE --> RESULT
    
    style EVAL fill:#f9f9f9
    style STORE fill:#f9f9f9
```

**Sources:** [internal/output.h:15-18](), [internal/output.h:536-567](), [public/output_stages.h:15-21]()

## Code Entity Relationships

The output pipeline system is built around several key template classes that work together to provide compile-time pipeline composition and optimization.

```mermaid
classDiagram
    class OutputStageEvalBufferImpl {
        +OutputType Eval(InputType)
        +static_assert specializations
    }
    
    class OutputStageEvalImpl {
        +OutputType Eval(InputType, row, col)
        +BufferEvalImplType buffer_eval_impl
    }
    
    class OutputPipelineEvalImpl {
        +OutputType Eval(InputType, row, col)
        +OutputStageEvalImpl head_impl
        +OutputPipelineEvalImpl tail_impl
    }
    
    class OutputPipelineExecutor {
        +Execute(input, dst, rows, cols)
        +OutputPipelineEvalImpl output_pipeline_eval_impl_
    }
    
    class StoreFinalOutputImpl {
        +static Run(src, dst, row, col)
    }
    
    OutputStageEvalImpl --> OutputStageEvalBufferImpl
    OutputPipelineEvalImpl --> OutputStageEvalImpl
    OutputPipelineExecutor --> OutputPipelineEvalImpl
    OutputPipelineExecutor --> StoreFinalOutputImpl
    
    note for OutputStageEvalBufferImpl "Specialized per architecture<br/>NEON, SSE, MSA"
    note for OutputPipelineEvalImpl "Recursive template<br/>Compile-time unrolling"
```

**Sources:** [internal/output.h:33-63](), [internal/output.h:469-506](), [internal/output.h:536-567](), [internal/output.h:508-534]()

## Output Stages

### Quantization Stages

The quantization stages convert 32-bit accumulator values to the target numerical range, typically for 8-bit outputs.

| Stage Class | Purpose | Key Parameters |
|-------------|---------|----------------|
| `OutputStageQuantizeDownInt32ToUint8Scale` | Uniform quantization | `result_offset`, `result_mult_int`, `result_shift` |
| `OutputStageQuantizeDownInt32ToUint8ScalePC` | Per-channel quantization | `VectorMap<result_offset>`, `VectorMap<result_mult_int>` |
| `OutputStageQuantizeDownInt32ByFixedPoint` | Fixed-point quantization | `result_fixedpoint_multiplier`, `result_shift` |
| `OutputStageScaleInt32ByFixedPointAndExponent` | Extended range scaling | `result_fixedpoint_multiplier`, `result_exponent` |

The quantization formula for the basic stage is:
```
output = ((input + result_offset) * result_mult_int + rounding) >> result_shift
```

**Sources:** [public/output_stages.h:40-44](), [public/output_stages.h:61-66](), [public/output_stages.h:115-119](), [public/output_stages.h:135-139]()

### Type Conversion Stages

Type conversion stages handle the final casting to the destination data type with appropriate bounds checking.

| Stage Class | Input Type | Output Type | Behavior |
|-------------|------------|-------------|----------|
| `OutputStageSaturatingCastToUint8` | int32 | uint8 | Clamp to [0, 255] |
| `OutputStageSaturatingCastToInt8` | int32 | int8 | Clamp to [-128, 127] |
| `OutputStageSaturatingCastToInt16` | int32 | int16 | Clamp to [-32768, 32767] |
| `OutputStageTruncatingCastToUint8` | int32 | uint8 | Direct cast (no clamping) |

**Sources:** [public/output_stages.h:164-181](), [internal/output.h:224-312]()

### Mathematical Operation Stages

Additional stages provide common mathematical operations needed in neural network inference.

| Stage Class | Operation | Parameters |
|-------------|-----------|------------|
| `OutputStageBiasAddition` | Add bias vector | `VectorType bias_vector` |
| `OutputStageClamp` | Value clamping | `min`, `max` bounds |
| `OutputStageTanh` | Hyperbolic tangent | `real_zero_as_int32`, `real_amplitude_as_int32` |

The `OutputStageTanh` implementation uses fixed-point arithmetic with input range optimization and handles edge cases efficiently.

**Sources:** [public/output_stages.h:189-205](), [internal/output.h:314-438]()

## Pipeline Composition

Output pipelines are composed using `std::tuple` to chain multiple stages together. The system provides helper functions for common pipeline configurations.

```cpp
// Standard two-stage pipeline
auto pipeline = MakeStandardOutputPipeline(result_offset, result_mult_int, result_shift);
// Equivalent to: std::tuple<OutputStageQuantizeDownInt32ToUint8Scale, OutputStageSaturatingCastToUint8>

// Custom multi-stage pipeline
auto custom_pipeline = std::make_tuple(
    OutputStageQuantizeDownInt32ByFixedPoint{multiplier, shift, offset},
    OutputStageBiasAddition<VectorMap<const int32_t, VectorShape::Row>>{bias},
    OutputStageClamp{0, 255},
    OutputStageSaturatingCastToUint8{}
);
```

**Sources:** [public/output_stages.h:207-239]()

## Execution Engine

### Pipeline Evaluation

The pipeline evaluation uses recursive template instantiation to create optimized code paths at compile time.

```mermaid
flowchart TD
    subgraph recursive ["Recursive Template Evaluation"]
        EVAL0["OutputPipelineEvalImpl<Pipeline, 0, InputType>"]
        EVAL1["OutputPipelineEvalImpl<Pipeline, 1, Stage0OutputType>"]
        EVAL2["OutputPipelineEvalImpl<Pipeline, 2, Stage1OutputType>"]
        EVALN["OutputPipelineEvalImpl<Pipeline, N, StageN-1OutputType>"]
        
        EVAL0 --> EVAL1
        EVAL1 --> EVAL2
        EVAL2 --> EVALN
    end
    
    subgraph termination ["Recursion Termination"]
        TERM["OutputPipelineEvalImpl<Pipeline, N, InputType, true>"]
        TERM_EVAL["return input (identity)"]
        
        TERM --> TERM_EVAL
    end
    
    EVALN --> TERM
    
    subgraph type_computation ["Output Type Computation"]
        TYPE0["OutputPipelineOutputType<Pipeline, 0, InputType>"]
        TYPE1["OutputPipelineOutputType<Pipeline, 1, Stage0OutputType>"]
        FINAL_TYPE["Final Pipeline Output Type"]
        
        TYPE0 --> TYPE1
        TYPE1 --> FINAL_TYPE
    end
```

**Sources:** [internal/output.h:440-506](), [internal/output.h:469-506]()

### Storage Implementation

The final storage stage handles writing results to the destination matrix with optimizations for different data layouts and architectures.

```mermaid
flowchart LR
    subgraph input_data ["Register Block Data"]
        REGBLOCK["RegisterBlock<ScalarType, Rows, Cols>"]
    end
    
    subgraph storage_dispatch ["Storage Dispatch"]
        GENERIC["StoreFinalOutputImpl<br/>Generic Implementation"]
        NEON["StoreFinalOutputImpl<br/>NEON Specializations"]
        SSE["StoreFinalOutputImpl<br/>SSE Specializations"]
    end
    
    subgraph output_matrix ["Destination Matrix"]
        COLMAJOR["Column-Major Layout<br/>Direct Store"]
        ROWMAJOR["Row-Major Layout<br/>Transpose + Store"]
    end
    
    REGBLOCK --> GENERIC
    REGBLOCK --> NEON
    REGBLOCK --> SSE
    
    GENERIC --> COLMAJOR
    GENERIC --> ROWMAJOR
    NEON --> COLMAJOR
    NEON --> ROWMAJOR
    SSE --> COLMAJOR
    SSE --> ROWMAJOR
```

**Sources:** [internal/output.h:508-534](), [internal/output_neon.h:273-918]()

## Platform-Specific Optimizations

### NEON Optimizations

The NEON implementation provides optimized specializations for common register block sizes and data types. Key optimizations include:

- **Vectorized Type Conversion**: Uses `vqmovn_s32` and `vqmovun_s16` for efficient saturation
- **Transpose Operations**: Specialized transpose functions for 4×4, 8×8 register blocks
- **Memory Layout Handling**: Optimized storage for both column-major and row-major layouts

```mermaid
flowchart TD
    subgraph neon_casts ["NEON Type Conversion"]
        INT32_4["RegBufferInt32<4>"]
        INT32_8["RegBufferInt32<8>"]
        INT32_16["RegBufferInt32<16>"]
        INT32_32["RegBufferInt32<32>"]
        
        UINT8_4["RegBufferUint8<4>"]
        UINT8_8["RegBufferUint8<8>"]
        UINT8_16["RegBufferUint8<16>"]
        UINT8_32["RegBufferUint8<32>"]
    end
    
    subgraph neon_ops ["NEON Operations"]
        VQMOVN["vqmovn_s32<br/>32→16 saturate"]
        VQMOVUN["vqmovun_s16<br/>16→8 saturate"]
        VCOMBINE["vcombine_s16<br/>Combine lanes"]
    end
    
    INT32_4 --> VQMOVN
    INT32_8 --> VQMOVN
    VQMOVN --> VCOMBINE
    VCOMBINE --> VQMOVUN
    VQMOVUN --> UINT8_4
    VQMOVUN --> UINT8_8
```

**Sources:** [internal/output_neon.h:26-108](), [internal/output_neon.h:327-340](), [internal/output_neon.h:659-693]()

### Register Block Storage

The storage system handles various register block sizes with architecture-specific optimizations:

| Register Block Size | NEON Optimization | Storage Strategy |
|-------------------|------------------|------------------|
| 4×1, 1×4 | Lane extraction | `vst1_lane_*` instructions |
| 8×1, 8×4 | Vector store | `vst1_*` with stride handling |
| 4×4, 8×8 | Transpose + store | Specialized transpose algorithms |
| 8×4, 8×8 | Block decomposition | Split into 4×4 sub-blocks |

**Sources:** [internal/output_neon.h:273-525](), [internal/output_neon.h:563-918]()

---

# Page: Mathematical Foundation

# Mathematical Foundation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fixedpoint/fixedpoint.h](fixedpoint/fixedpoint.h)
- [fixedpoint/fixedpoint_msa.h](fixedpoint/fixedpoint_msa.h)
- [fixedpoint/fixedpoint_neon.h](fixedpoint/fixedpoint_neon.h)
- [fixedpoint/fixedpoint_sse.h](fixedpoint/fixedpoint_sse.h)
- [internal/simd_wrappers.h](internal/simd_wrappers.h)
- [internal/simd_wrappers_common_neon_sse.h](internal/simd_wrappers_common_neon_sse.h)
- [internal/simd_wrappers_neon.h](internal/simd_wrappers_neon.h)
- [internal/simd_wrappers_sse.h](internal/simd_wrappers_sse.h)
- [test/test_fixedpoint.cc](test/test_fixedpoint.cc)

</details>



## Purpose and Scope

The mathematical foundation of gemmlowp provides the core arithmetic primitives and abstractions necessary for efficient low-precision matrix multiplication. This system enables precise fixed-point computations with SIMD optimizations across multiple architectures while maintaining mathematical accuracy and performance.

This document covers the `FixedPoint` arithmetic system and cross-platform SIMD abstractions. For information about how these mathematical primitives integrate into the GEMM execution pipeline, see [Data Processing Pipeline](#4). For details on platform-specific kernel implementations that utilize these foundations, see [Kernel System](#6).

## Core Mathematical Architecture

The mathematical foundation consists of two primary layers: a generic fixed-point arithmetic system and platform-specific SIMD optimizations that accelerate these operations across different processor architectures.

```mermaid
graph TB
    subgraph "Mathematical Foundation"
        subgraph "Generic Layer"
            FP["FixedPoint&lt;tRawType, tIntegerBits&gt;<br/>Template Class"]
            PRIM["Low-level Primitives<br/>Add, Mul, ShiftLeft, etc."]
            MATH["Mathematical Functions<br/>exp, tanh, logistic"]
        end
        
        subgraph "SIMD Abstraction Layer"
            TRAITS["FixedPointRawTypeTraits<br/>Type System"]
            REGBLOCK["RegisterBlock<br/>SIMD Operations"]
            BROADCAST["Broadcasting Operations<br/>BroadcastAdd, BroadcastMul"]
        end
        
        subgraph "Platform Specializations"
            NEON["ARM NEON<br/>int32x4_t, int16x8_t"]
            SSE["Intel SSE4<br/>__m128i, int16x8_m128i"]
            MSA["MIPS MSA<br/>v4i32, v8i16"]
            AVX["Intel AVX2<br/>__m256i, int16x16_m256i"]
        end
    end
    
    FP --> TRAITS
    PRIM --> NEON
    PRIM --> SSE
    PRIM --> MSA
    PRIM --> AVX
    MATH --> FP
    REGBLOCK --> BROADCAST
    TRAITS --> REGBLOCK
```

Sources: [fixedpoint/fixedpoint.h:431-540](), [internal/simd_wrappers.h:27-73](), [fixedpoint/fixedpoint_neon.h:25-35]()

## Fixed-Point Number Representation

The `FixedPoint` class implements a Q-format fixed-point representation where numbers are stored as integers but interpreted as fractional values. The format is parameterized by the total bit width and the number of integer bits.

```mermaid
graph LR
    subgraph "Q Format: Qm.n"
        SIGN["Sign Bit"]
        INT["Integer Bits (m)"]
        FRAC["Fractional Bits (n)"]
    end
    
    subgraph "FixedPoint Template Parameters"
        RAWTYPE["tRawType<br/>(std::int32_t, int32x4_t, etc.)"]
        INTBITS["tIntegerBits<br/>(Range: [-2^m, 2^m))"]
    end
    
    subgraph "Bit Layout Example"
        B31["31"]
        B30["30-24"]
        B23["23-0"]
        B31 --> SIGN
        B30 --> INT
        B23 --> FRAC
    end
    
    RAWTYPE --> SIGN
    INTBITS --> INT
```

The relationship between real values and integer representation follows:
- `real_value = integer_value / 2^kFractionalBits`
- `kFractionalBits = kTotalBits - 1 - kIntegerBits`

Sources: [fixedpoint/fixedpoint.h:444-456](), [fixedpoint/fixedpoint.h:468-470]()

## Core Mathematical Primitives

The system provides a comprehensive set of mathematical primitives that operate on both scalar and SIMD types through template specialization.

| Operation | Function | Purpose |
|-----------|----------|---------|
| Basic Arithmetic | `Add`, `Sub`, `Mul`, `Neg` | Standard arithmetic operations |
| Bit Operations | `BitAnd`, `BitOr`, `BitXor`, `BitNot` | Bitwise logical operations |
| Shifts | `ShiftLeft`, `ShiftRight` | Bit shifting with overflow handling |
| Comparison | `MaskIfEqual`, `MaskIfGreaterThan`, etc. | Comparison operations returning masks |
| Rounding | `RoundingDivideByPOT`, `RoundingHalfSum` | Precision-preserving rounding operations |
| Saturation | `SaturatingRoundingDoublingHighMul` | Multiply with saturation and rounding |

```mermaid
graph TB
    subgraph "Mathematical Primitive Categories"
        ARITH["Arithmetic Primitives<br/>Add, Sub, Mul, Neg"]
        BIT["Bitwise Operations<br/>BitAnd, BitOr, BitXor, BitNot"]
        SHIFT["Shift Operations<br/>ShiftLeft, ShiftRight"]
        CMP["Comparison Operations<br/>MaskIfEqual, MaskIfGreaterThan"]
        ROUND["Rounding Operations<br/>RoundingDivideByPOT"]
        SAT["Saturating Operations<br/>SaturatingRoundingDoublingHighMul"]
    end
    
    subgraph "Implementation Strategy"
        SCALAR["Scalar Implementation<br/>Generic Templates"]
        SIMD["SIMD Specializations<br/>Platform-Specific"]
    end
    
    ARITH --> SCALAR
    BIT --> SCALAR
    SHIFT --> SCALAR
    CMP --> SCALAR
    ROUND --> SCALAR
    SAT --> SCALAR
    
    SCALAR --> SIMD
```

Sources: [fixedpoint/fixedpoint.h:92-253](), [fixedpoint/fixedpoint.h:302-363]()

## Advanced Mathematical Functions

Beyond basic primitives, the system implements complex mathematical functions using fixed-point arithmetic. These functions are essential for neural network activation functions and other machine learning operations.

```mermaid
graph TB
    subgraph "Mathematical Functions"
        EXP["exp_on_negative_values<br/>Exponential Function"]
        TANH["tanh<br/>Hyperbolic Tangent"]
        LOGISTIC["logistic<br/>Sigmoid Function"]
        
        subgraph "Helper Functions"
            EXP_INT["exp_on_interval_between_negative_one_quarter_and_0_excl"]
            ONE_MINUS["one_minus_x_over_one_plus_x_for_x_in_0_1"]
            ONE_OVER["one_over_one_plus_x_for_x_in_0_1"]
        end
    end
    
    subgraph "Implementation Techniques"
        TAYLOR["Taylor Series Expansion<br/>Around -1/8 for exp"]
        NEWTON["Newton-Raphson Division<br/>For 1/(1+x) computation"]
        BARREL["Barrel Shifter Technique<br/>For range reduction"]
    end
    
    EXP --> EXP_INT
    EXP --> BARREL
    TANH --> ONE_MINUS
    TANH --> EXP
    LOGISTIC --> ONE_OVER
    LOGISTIC --> EXP
    
    EXP_INT --> TAYLOR
    ONE_OVER --> NEWTON
    ONE_MINUS --> NEWTON
```

Sources: [fixedpoint/fixedpoint.h:730-801](), [fixedpoint/fixedpoint.h:830-848](), [fixedpoint/fixedpoint.h:876-898]()

## SIMD Abstraction Architecture

The SIMD abstraction layer provides a unified interface for operating on register blocks across different architectures while maintaining type safety and performance.

```mermaid
graph TB
    subgraph "SIMD Type System"
        REGTYPE["RegisterType&lt;ScalarType, ScalarCount&gt;<br/>Architecture Selection"]
        TRAITS["FixedPointRawTypeTraits&lt;T&gt;<br/>Type Metadata"]
        REGBUF["RegisterBuffer&lt;tScalarType, tScalarCount&gt;<br/>Storage Management"]
    end
    
    subgraph "Register Block Operations"
        REGBLOCK["RegisterBlock&lt;tScalarType, tRows, tCols&gt;<br/>Matrix Block Abstraction"]
        BROADCAST["Broadcasting Operations<br/>BroadcastAdd, BroadcastMul, etc."]
        LOAD["Load/Store Operations<br/>LoadContiguous, LoadForBroadcasting"]
    end
    
    subgraph "Platform Mappings"
        NEON_MAP["NEON: int32x4_t → 4 lanes<br/>int16x8_t → 8 lanes"]
        SSE_MAP["SSE: __m128i → 4/8 lanes<br/>int16x8_m128i wrapper"]
        MSA_MAP["MSA: v4i32 → 4 lanes<br/>v8i16 → 8 lanes"]
    end
    
    REGTYPE --> TRAITS
    TRAITS --> REGBUF
    REGBUF --> REGBLOCK
    REGBLOCK --> BROADCAST
    REGBLOCK --> LOAD
    
    TRAITS --> NEON_MAP
    TRAITS --> SSE_MAP
    TRAITS --> MSA_MAP
```

Sources: [internal/simd_wrappers.h:27-73](), [fixedpoint/fixedpoint_neon.h:25-35](), [fixedpoint/fixedpoint_sse.h:46-56]()

## Platform-Specific Optimizations

Each supported architecture provides optimized implementations of the mathematical primitives using native SIMD instructions.

### ARM NEON Optimizations

```mermaid
graph LR
    subgraph "NEON Primitive Mapping"
        ADD["Add → vaddq_s32/vaddq_s16"]
        MUL["SaturatingRoundingDoublingHighMul → vqrdmulhq_s32/vqrdmulhq_s16"]
        SHIFT["ShiftLeft → vshlq_s32/vshlq_s16"]
        CMP["MaskIfEqual → vceqq_s32/vceqq_s16"]
        ROUND["RoundingDivideByPOT → vrshlq_s32/vrshlq_s16"]
    end
    
    subgraph "NEON Types"
        INT32X4["int32x4_t<br/>4 × 32-bit integers"]
        INT16X8["int16x8_t<br/>8 × 16-bit integers"]
    end
    
    INT32X4 --> ADD
    INT16X8 --> ADD
    INT32X4 --> MUL
    INT16X8 --> MUL
```

Sources: [fixedpoint/fixedpoint_neon.h:78-85](), [fixedpoint/fixedpoint_neon.h:270-277](), [fixedpoint/fixedpoint_neon.h:280-293]()

### Intel SSE4 Optimizations

The SSE implementation includes a wrapper type `int16x8_m128i` to distinguish 16-bit operations from 32-bit operations on the same underlying `__m128i` type.

```mermaid
graph LR
    subgraph "SSE Primitive Mapping"
        ADD_SSE["Add → _mm_add_epi32/_mm_add_epi16"]
        MUL_SSE["SaturatingRoundingDoublingHighMul → _mm_mulhrs_epi16"]
        SHIFT_SSE["ShiftLeft → _mm_slli_epi32/_mm_slli_epi16"]
        CMP_SSE["MaskIfEqual → _mm_cmpeq_epi32/_mm_cmpeq_epi16"]
    end
    
    subgraph "SSE Types"
        M128I["__m128i<br/>Generic 128-bit register"]
        INT16X8_WRAP["int16x8_m128i<br/>Wrapper for 16-bit operations"]
    end
    
    M128I --> ADD_SSE
    INT16X8_WRAP --> ADD_SSE
```

Sources: [fixedpoint/fixedpoint_sse.h:34-44](), [fixedpoint/fixedpoint_sse.h:99-106](), [fixedpoint/fixedpoint_sse.h:358-367]()

## Integration with GEMM Pipeline

The mathematical foundation integrates seamlessly with the GEMM execution pipeline through standardized interfaces that abstract away platform differences.

```mermaid
graph TB
    subgraph "GEMM Pipeline Integration"
        KERNEL["Kernel Implementations"]
        PACK["Data Packing"]
        COMPUTE["Compute Stage"]
        UNPACK["Data Unpacking"]
        OUTPUT["Output Pipeline"]
    end
    
    subgraph "Mathematical Foundation Usage"
        FP_OPS["FixedPoint Operations<br/>Multiplication, Addition"]
        SIMD_OPS["SIMD Register Operations<br/>Broadcasting, Loading"]
        MATH_FUNCS["Mathematical Functions<br/>Activation Functions"]
    end
    
    KERNEL --> FP_OPS
    PACK --> SIMD_OPS
    COMPUTE --> FP_OPS
    COMPUTE --> SIMD_OPS
    UNPACK --> FP_OPS
    OUTPUT --> MATH_FUNCS
    OUTPUT --> FP_OPS
```

Sources: [internal/simd_wrappers.h:436-502](), [fixedpoint/fixedpoint.h:545-556]()

## Testing and Validation Framework

The mathematical foundation includes comprehensive testing that validates both correctness and consistency across platforms.

```mermaid
graph TB
    subgraph "Testing Architecture"
        TEST_FP["TestFixedPoint&lt;tSimdType&gt;<br/>Parameterized Test Suite"]
        UNARY_OP["UnaryOpBase<br/>Operation Test Framework"]
        REF_OPS["Reference Operations<br/>Double-precision validation"]
    end
    
    subgraph "Test Categories"
        ARITH_TEST["Arithmetic Tests<br/>Add, Mul, Div operations"]
        MATH_TEST["Mathematical Function Tests<br/>exp, tanh, logistic"]
        SIMD_TEST["SIMD Consistency Tests<br/>Scalar vs SIMD results"]
        CONVERT_TEST["Conversion Tests<br/>ToDouble, FromDouble"]
    end
    
    TEST_FP --> UNARY_OP
    UNARY_OP --> REF_OPS
    TEST_FP --> ARITH_TEST
    TEST_FP --> MATH_TEST
    TEST_FP --> SIMD_TEST
    TEST_FP --> CONVERT_TEST
```

The testing framework ensures that SIMD implementations produce identical results to scalar implementations, guaranteeing correctness across all supported platforms.

Sources: [test/test_fixedpoint.cc:121-166](), [test/test_fixedpoint.cc:323-367](), [test/test_fixedpoint.cc:478-575]()

---

# Page: FixedPoint Arithmetic

# FixedPoint Arithmetic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fixedpoint/fixedpoint.h](fixedpoint/fixedpoint.h)
- [fixedpoint/fixedpoint_msa.h](fixedpoint/fixedpoint_msa.h)
- [fixedpoint/fixedpoint_neon.h](fixedpoint/fixedpoint_neon.h)
- [fixedpoint/fixedpoint_sse.h](fixedpoint/fixedpoint_sse.h)
- [test/test_fixedpoint.cc](test/test_fixedpoint.cc)

</details>



## Purpose and Scope

This document covers the FixedPoint arithmetic system in gemmlowp, which provides efficient fixed-point number representation and mathematical operations optimized for low-precision matrix computations. The system includes a templated `FixedPoint` class, low-level arithmetic primitives, mathematical functions (exponential, hyperbolic tangent, logistic), and SIMD optimizations for multiple architectures.

For information about SIMD abstractions and RegisterBlock operations, see [SIMD Abstractions](#5.2). For details about platform-specific kernel optimizations that utilize these FixedPoint operations, see [ARM NEON Optimizations](#6.2) and [Intel SSE Optimizations](#6.3).

## Core Architecture

The FixedPoint system is built on a two-tier architecture: low-level arithmetic primitives that operate on raw integer types, and a high-level `FixedPoint` template class that provides type-safe fixed-point arithmetic.

### FixedPoint Class Design

```mermaid
classDiagram
    class FixedPoint {
        +RawType i_
        +static int kTotalBits
        +static int kIntegerBits  
        +static int kFractionalBits
        +FromRaw(RawType) FixedPoint
        +FromDouble(double) FixedPoint
        +raw() RawType
        +Zero() FixedPoint
        +One() FixedPoint
    }
    
    class FixedPointRawTypeTraits {
        +typedef ScalarRawType
        +static int kLanes
    }
    
    FixedPoint --> FixedPointRawTypeTraits : "uses traits for"
    
    note for FixedPoint "Template: FixedPoint<tRawType, tIntegerBits>\nRepresents range [-2^m, 2^m)\nwhere m = tIntegerBits"
```

**Sources:** [fixedpoint/fixedpoint.h:460-540]()

The `FixedPoint<tRawType, tIntegerBits>` class template represents fixed-point numbers where:
- `tRawType`: Underlying storage type (e.g., `std::int32_t`, `int32x4_t`)
- `tIntegerBits`: Number of integer bits, determining the representable range [-2^m, 2^m)
- Fractional bits are calculated as `kTotalBits - 1 - kIntegerBits`

### Raw Type Traits System

```mermaid
graph TB
    subgraph "Raw Type Traits"
        Traits["FixedPointRawTypeTraits"]
        
        subgraph "Scalar Types"
            Int32["std::int32_t<br/>kLanes: 1"]
            Int16["std::int16_t<br/>kLanes: 1"]
        end
        
        subgraph "SIMD Types"
            NEON32["int32x4_t<br/>kLanes: 4"]
            NEON16["int16x8_t<br/>kLanes: 8"]
            SSE32["__m128i<br/>kLanes: 4"]
            SSE16["int16x8_m128i<br/>kLanes: 8"]
            MSA32["v4i32<br/>kLanes: 4"]
            MSA16["v8i16<br/>kLanes: 8"]
        end
    end
    
    Traits --> Int32
    Traits --> Int16
    Traits --> NEON32
    Traits --> NEON16
    Traits --> SSE32
    Traits --> SSE16
    Traits --> MSA32
    Traits --> MSA16
```

**Sources:** [fixedpoint/fixedpoint.h:47-60](), [fixedpoint/fixedpoint_neon.h:25-35](), [fixedpoint/fixedpoint_sse.h:46-56](), [fixedpoint/fixedpoint_msa.h:25-35]()

## Low-Level Arithmetic Primitives

The FixedPoint system provides a comprehensive set of low-level arithmetic operations that work uniformly across scalar and SIMD types through template specialization.

### Core Arithmetic Operations

| Operation | Function | Description |
|-----------|----------|-------------|
| Addition | `Add(a, b)` | Integer addition (non-saturating) |
| Subtraction | `Sub(a, b)` | Integer subtraction (non-saturating) |
| Multiplication | `Mul(a, b)` | Integer multiplication (non-saturating) |
| Negation | `Neg(a)` | Unary negation (non-saturating) |
| Left Shift | `ShiftLeft(a, offset)` | Arithmetic left shift with saturation |
| Right Shift | `ShiftRight(a, offset)` | Arithmetic right shift |

**Sources:** [fixedpoint/fixedpoint.h:92-143]()

### Bitwise Operations

```mermaid
graph LR
    subgraph "Bitwise Primitives"
        BitAnd["BitAnd(a, b)"]
        BitOr["BitOr(a, b)"] 
        BitXor["BitXor(a, b)"]
        BitNot["BitNot(a)"]
        SelectUsingMask["SelectUsingMask(mask, then_val, else_val)"]
    end
    
    subgraph "Mask Generation"
        MaskIfZero["MaskIfZero(a)"]
        MaskIfEqual["MaskIfEqual(a, b)"]
        MaskIfGreaterThan["MaskIfGreaterThan(a, b)"]
        MaskIfLessThan["MaskIfLessThan(a, b)"]
    end
    
    SelectUsingMask --> BitAnd
    SelectUsingMask --> BitXor
    MaskIfZero --> SelectUsingMask
    MaskIfEqual --> SelectUsingMask
```

**Sources:** [fixedpoint/fixedpoint.h:68-209]()

### Specialized Arithmetic Functions

#### SaturatingRoundingDoublingHighMul

This is the core multiplication operation for fixed-point arithmetic, implementing the formula `(a * b) / 2^31` with rounding and saturation.

```mermaid
graph TD
    Input["a, b (int32_t)"] --> Check["Check overflow:<br/>a == b == INT_MIN"]
    Check -->|No overflow| Multiply["64-bit multiply:<br/>ab_64 = a_64 * b_64"]
    Check -->|Overflow| Saturate["Return INT_MAX"]
    Multiply --> Round["Add rounding nudge:<br/>nudge = ab_64 >= 0 ? 2^30 : (1 - 2^30)"]
    Round --> Shift["Divide by 2^31:<br/>(ab_64 + nudge) / 2^31"]
    Shift --> Result["Return int32_t result"]
```

**Sources:** [fixedpoint/fixedpoint.h:330-363]()

#### RoundingDivideByPOT

Implements correctly-rounded division by powers of two (arithmetic right shift with rounding).

**Sources:** [fixedpoint/fixedpoint.h:367-379]()

## Mathematical Functions Implementation

The FixedPoint system implements several transcendental functions using polynomial approximations and range reduction techniques.

### Exponential Function

```mermaid
graph TD
    Input["exp(x) for x < 0"] --> RangeReduce["Range reduction:<br/>x = (x mod 1/4) - 1/4"]
    RangeReduce --> TaylorBase["Taylor expansion around -1/8"]
    TaylorBase --> BarrelShift["Barrel shifter for<br/>powers of 1/4, 1/2, 1, 2, 4, 8, 16"]
    BarrelShift --> Clamp["Clamp very negative values to 0"]
    Clamp --> Result["Return FixedPoint<tRawType, 0>"]
    
    subgraph "Taylor Expansion"
        Constant["constant_term = exp(-1/8)"]
        X["x = a + 1/8"]
        Polynomial["x + x²/2 + x³/6 + x⁴/24"]
    end
```

**Sources:** [fixedpoint/fixedpoint.h:755-801]()

The exponential implementation uses:
- Taylor expansion around -1/8 for the interval [-1/4, 0)
- Barrel shifter technique for handling larger negative values
- Constants stored as pre-computed fixed-point values

### Hyperbolic Tangent

The `tanh` function is implemented using the identity: `tanh(x) = (1 - exp(-2x)) / (1 + exp(-2x))`

```mermaid
graph TD
    Input["tanh(x)"] --> CheckSign["Check sign of x"]
    CheckSign -->|x >= 0| UseNeg["Compute tanh(-|x|)"]
    CheckSign -->|x < 0| Direct["Compute tanh(x) directly"]
    UseNeg --> Negate["Negate result"]
    Direct --> ExpCompute["Compute exp(-2x)"]
    ExpCompute --> Rational["(1-t)/(1+t) where t=exp(-2x)"]
    Rational --> NewtonRaphson["Newton-Raphson division"]
    NewtonRaphson --> Result["Return result"]
    Negate --> Result
```

**Sources:** [fixedpoint/fixedpoint.h:830-848]()

### Logistic Function

The logistic function `1 / (1 + exp(-x))` is implemented with special handling for positive and negative inputs to maintain numerical stability.

**Sources:** [fixedpoint/fixedpoint.h:876-898]()

## SIMD Optimizations

The FixedPoint system provides specialized implementations for multiple SIMD architectures, enabling vectorized operations on multiple fixed-point values simultaneously.

### Architecture-Specific Implementations

```mermaid
graph TB
    subgraph "SIMD Specializations"
        Generic["Generic scalar<br/>implementation"]
        
        subgraph "ARM NEON"
            NEON32["int32x4_t<br/>4 x int32"]
            NEON16["int16x8_t<br/>8 x int16"]
            NEONOps["vqrdmulhq_s32<br/>vrhaddq_s32<br/>vqshlq_n_s32"]
        end
        
        subgraph "Intel SSE4"
            SSE32["__m128i<br/>4 x int32"]
            SSE16["int16x8_m128i<br/>8 x int16"]
            SSEOps["_mm_mulhrs_epi16<br/>_mm_avg_epu16<br/>_mm_slli_epi32"]
        end
        
        subgraph "MIPS MSA"
            MSA32["v4i32<br/>4 x int32"]
            MSA16["v8i16<br/>8 x int16"] 
            MSAOps["__builtin_msa_mulr_q_w<br/>__builtin_msa_aver_s_w<br/>__builtin_msa_slli_w"]
        end
    end
    
    Generic --> NEON32
    Generic --> SSE32
    Generic --> MSA32
    NEON32 --> NEONOps
    SSE32 --> SSEOps
    MSA32 --> MSAOps
```

**Sources:** [fixedpoint/fixedpoint_neon.h:270-277](), [fixedpoint/fixedpoint_sse.h:320-367](), [fixedpoint/fixedpoint_msa.h:264-271]()

### Key SIMD Operations

| Operation | NEON | SSE4 | MSA |
|-----------|------|------|-----|
| Saturating Rounding Doubling High Mul | `vqrdmulhq_s32` | Custom implementation | `__builtin_msa_mulr_q_w` |
| Rounding Half Sum | `vrhaddq_s32` | Custom with overflow handling | `__builtin_msa_aver_s_w` |
| Saturating Left Shift | `vqshlq_n_s32` | Emulated with saturation | `__builtin_msa_sat_s_w` |

**Sources:** [fixedpoint/fixedpoint_neon.h:270-314](), [fixedpoint/fixedpoint_sse.h:320-356](), [fixedpoint/fixedpoint_msa.h:273-298]()

## Testing and Validation

The FixedPoint system includes comprehensive testing that validates both scalar and SIMD implementations against floating-point reference implementations.

### Test Architecture

```mermaid
graph TD
    subgraph "Test Framework"
        TestFixedPoint["TestFixedPoint<tSimdType>"]
        UnaryOpBase["UnaryOpBase"]
        
        subgraph "Operation Tests"
            RoundingDivideByPOTOp["RoundingDivideByPOTOp"]
            ExpOp["ExpOnNegativeValuesOp"]
            TanhOp["TanhOp"]
            LogisticOp["LogisticOp"]
        end
        
        subgraph "Test Types"
            Scalar32["std::int32_t"]
            Scalar16["std::int16_t"]
            NEON["int32x4_t, int16x8_t"]
            SSE["__m128i, int16x8_m128i"]
            MSA["v4i32, v8i16"]
        end
    end
    
    TestFixedPoint --> UnaryOpBase
    UnaryOpBase --> RoundingDivideByPOTOp
    UnaryOpBase --> ExpOp
    UnaryOpBase --> TanhOp
    UnaryOpBase --> LogisticOp
    
    TestFixedPoint --> Scalar32
    TestFixedPoint --> NEON
    TestFixedPoint --> SSE
    TestFixedPoint --> MSA
```

**Sources:** [test/test_fixedpoint.cc:120-576]()

### Validation Strategy

The testing framework employs a dual validation approach:

1. **Accuracy Testing**: Compare against floating-point reference implementations with specified tolerances
2. **SIMD Consistency**: Ensure SIMD implementations produce identical results to scalar implementations

Key test tolerances:
- Exponential functions: 500 (32-bit) / 2 (16-bit) units in the last place
- Hyperbolic tangent: 310 (32-bit) / 12 (16-bit) units
- Logistic function: 155 (32-bit) / 6 (16-bit) units

**Sources:** [test/test_fixedpoint.cc:208-321]()

---

# Page: SIMD Abstractions

# SIMD Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/simd_wrappers.h](internal/simd_wrappers.h)
- [internal/simd_wrappers_common_neon_sse.h](internal/simd_wrappers_common_neon_sse.h)
- [internal/simd_wrappers_neon.h](internal/simd_wrappers_neon.h)
- [internal/simd_wrappers_sse.h](internal/simd_wrappers_sse.h)

</details>



This document covers the SIMD (Single Instruction, Multiple Data) abstraction layer that provides a unified interface for cross-platform vectorized operations in gemmlowp. The system enables efficient low-precision arithmetic by abstracting platform-specific SIMD intrinsics behind generic templates that can be specialized for ARM NEON, Intel SSE, and MIPS MSA architectures.

For information about the mathematical functions that use these SIMD abstractions, see [FixedPoint Arithmetic](#5.1). For details about how these abstractions are used in optimized kernels, see [Kernel System](#6).

## Core Data Structures

The SIMD abstraction system is built around three fundamental template structures that provide type-safe, compile-time-optimized SIMD operations.

### RegisterType Selection

The `RegisterType` template selects appropriate SIMD register types based on scalar type and element count:

```mermaid
graph TB
    ST["RegisterType&lt;ScalarType, ScalarCount&gt;"] --> COND{"ScalarCount >= threshold?"}
    COND -->|Yes| SIMD["SIMD Register Type<br/>(Int32x4, Int16x8, etc.)"]
    COND -->|No| SCALAR["Scalar Type<br/>(std::int32_t, etc.)"]
    
    subgraph "Platform Specific"
        NEON["NEON Types<br/>int32x4_t<br/>int16x8_t<br/>uint8x8_t"]
        SSE["SSE Types<br/>__m128i variants"]
        MSA["MSA Types<br/>MIPS SIMD"]
    end
    
    SIMD --> NEON
    SIMD --> SSE  
    SIMD --> MSA
```
*Sources: [internal/simd_wrappers.h:27-30](), [internal/simd_wrappers_neon.h:30-58](), [internal/simd_wrappers_sse.h:28-46]()*

### RegisterBuffer and RegisterBlock

The system uses two levels of abstraction for managing SIMD data:

```mermaid
graph TB
    RB["RegisterBuffer&lt;ScalarType, ScalarCount&gt;"] --> REG["RegisterType reg[kRegisterCount]"]
    
    RBLOCK["RegisterBlock&lt;ScalarType, Rows, Cols&gt;"] --> BUF["BufferType buf"]
    BUF --> RB
    
    subgraph "Compile-time Constants"
        KC["kScalarCount = Rows × Cols"]
        KRL["kRegisterLanes = sizeof(RegisterType) / sizeof(ScalarType)"]
        KRC["kRegisterCount = (kScalarCount × sizeof(ScalarType) + sizeof(RegisterType) - 1) / sizeof(RegisterType)"]
    end
    
    RB --> KC
    RB --> KRL
    RB --> KRC
```
*Sources: [internal/simd_wrappers.h:44-73]()*

## Data Movement Operations

The abstraction layer provides comprehensive data loading and storing capabilities with automatic format conversion and broadcasting support.

### Load Operations

```mermaid
graph TB
    LOAD["Load Operations"] --> GENERIC["LoadImpl&lt;RegisterBlockType, SrcObjectType&gt;"]
    
    GENERIC --> MAT["MatrixMap Loading<br/>Column-major data"]
    GENERIC --> VEC["VectorMap Loading<br/>Row/column vectors"]
    GENERIC --> DUP["VectorDup Loading<br/>Broadcast single value"]
    GENERIC --> CONT["LoadContiguous<br/>Sequential memory"]
    
    subgraph "Specialized Implementations"
        MAT --> MATIMPL["Load(src, row, col)<br/>Copy matrix block to registers"]
        VEC --> VECIMPL["Load(src, pos)<br/>Copy vector segment"]
        DUP --> DUPIMPL["Load(src, pos)<br/>Duplicate single value"]
        CONT --> CONTIMPL["LoadContiguous(src)<br/>Direct memory copy"]
    end
    
    subgraph "Broadcasting Support"
        BCAST["LoadForBroadcasting"] --> BSHAPE["LoadForBroadcastingShape<br/>Determine broadcast dimensions"]
        BCAST --> BREG["LoadForBroadcastingRegisterBlock<br/>Calculate result type"]
    end
```
*Sources: [internal/simd_wrappers.h:436-617](), [internal/simd_wrappers_common_neon_sse.h:24-192]()*

### Platform-Specific Load Optimizations

```mermaid
graph TB
    PLAT["Platform-Specific LoadContiguous"] --> NEON_LOAD["NEON Implementations"]
    PLAT --> SSE_LOAD["SSE Implementations"]
    
    NEON_LOAD --> N16["RegBlockInt16&lt;8,8&gt;<br/>vld1q_s16()"]
    NEON_LOAD --> N8["RegBlockUint8&lt;8,8&gt;<br/>vld1_u8()"]
    NEON_LOAD --> N32["RegBlockInt32&lt;8,8&gt;<br/>vld1q_s32()"]
    
    SSE_LOAD --> S16["RegBlockInt16&lt;8,8&gt;<br/>_mm_loadu_si128()"]
    SSE_LOAD --> S8["RegBlockUint8&lt;8,8&gt;<br/>LoadUint8x16()"]
    SSE_LOAD --> S32["RegBlockInt32&lt;8,8&gt;<br/>LoadInt32x4()"]
```
*Sources: [internal/simd_wrappers_neon.h:158-199](), [internal/simd_wrappers_sse.h:113-143]()*

## Broadcast Operations

The system provides extensive broadcasting capabilities for element-wise operations across register blocks with different dimensions.

### Broadcast Operation Types

```mermaid
graph TB
    BCAST["Broadcast Operations"] --> ADD["BroadcastAdd"]
    BCAST --> MUL["BroadcastMul"] 
    BCAST --> MULADD["BroadcastMulAdd"]
    BCAST --> SHIFT["BroadcastShiftLeft"]
    BCAST --> SRDM["BroadcastSaturatingRoundingDoublingHighMul"]
    BCAST --> RDPOT["BroadcastRoundingDivideByPOT"]
    
    subgraph "Shape Resolution"
        SHAPE["BroadcastBinaryOpShape<br/>Max(Lhs::kRows, Rhs::kRows)<br/>Max(Lhs::kCols, Rhs::kCols)"]
        REGBLOCK["BroadcastBinaryOpRegisterBlock<br/>Result type calculation"]
    end
    
    subgraph "Flip Optimization"
        FLIP["FlipLhsRhs<br/>Optimize operand order<br/>based on size"]
        SHOULD["ShouldFlipLhsRhs<br/>kScalarCount comparison"]
    end
    
    ADD --> SHAPE
    MUL --> FLIP
    SHIFT --> REGBLOCK
```
*Sources: [internal/simd_wrappers.h:134-434]()*

### Broadcasting Semantics

The broadcasting system supports the following dimension combinations:

| Operation | LHS Dimensions | RHS Dimensions | Result | Supported |
|-----------|----------------|----------------|---------|-----------|
| Add | 4×1 | 1×1 | 4×1 | ✓ |
| Add | 4×4 | 1×4 | 4×4 | ✓ |
| Add | 4×4 | 4×1 | 4×4 | ✓ |
| Add | 8×4 | 1×4 | 8×4 | ✓ |
| MulAdd | R×1 | 1×1 | R×C | ✓ |
| MulAdd | 1×4 | 1×1 | R×4 | ✓ |

*Sources: [internal/simd_wrappers_common_neon_sse.h:194-847]()*

## Platform-Specific Implementations

The abstraction layer includes specialized implementations for different SIMD instruction sets, with automatic selection based on compile-time macros.

### Architecture Selection

```mermaid
graph TB
    MAIN["simd_wrappers.h"] --> CHECK{"Platform Detection"}
    
    CHECK -->|GEMMLOWP_NEON| NEON["simd_wrappers_neon.h<br/>ARM NEON intrinsics"]
    CHECK -->|GEMMLOWP_SSE4| SSE["simd_wrappers_sse.h<br/>Intel SSE4 intrinsics"]  
    CHECK -->|GEMMLOWP_MSA| MSA["simd_wrappers_msa.h<br/>MIPS MSA intrinsics"]
    CHECK -->|Generic| SCALAR["Scalar fallback<br/>implementations"]
    
    subgraph "NEON Specializations"
        NEON --> NEON_TYPES["Int32x4 = int32x4_t<br/>Int16x8 = int16x8_t<br/>Uint8x8 = uint8x8_t"]
        NEON --> NEON_OPS["vld1q_s32(), vmulq_n_s32()<br/>vaddq_s32(), vqrdmulhq_n_s32()"]
    end
    
    subgraph "SSE Specializations"  
        SSE --> SSE_TYPES["Int32x4 = __m128i<br/>Int16x8 = __m128i<br/>Uint8x16 = __m128i"]
        SSE --> SSE_OPS["_mm_loadu_si128(), _mm_add_epi32()<br/>_mm_mullo_epi32(), _mm_shuffle_epi32()"]
    end
```
*Sources: [internal/simd_wrappers.h:661-667](), [internal/simd_wrappers_neon.h:20-28](), [internal/simd_wrappers_sse.h:20-27]()*

### NEON-Specific Optimizations

The NEON implementation provides extensive template specializations for common register block sizes:

```mermaid
graph TB
    NEON_OPT["NEON Optimizations"] --> BROADCAST_SHIFT["BroadcastShiftLeft Specializations"]
    NEON_OPT --> BROADCAST_DIV["BroadcastRoundingDivideByPOT Specializations"]
    
    BROADCAST_SHIFT --> S41["4×1 + 1×1<br/>ShiftLeft(lhs, Dup&lt;Int32x4&gt;(rhs))"]
    BROADCAST_SHIFT --> S44["4×4 + 1×4<br/>DupLane&lt;0..3&gt;(rhs) operations"]
    BROADCAST_SHIFT --> S84["8×4 + 8×1<br/>Complex lane indexing"]
    
    BROADCAST_DIV --> D41["4×1 + 1×1<br/>RoundingDivideByPOT optimization"]
    BROADCAST_DIV --> D84["8×4 + 1×4<br/>Lane-wise divide operations"]
    BROADCAST_DIV --> D18["1×8 + 1×1<br/>Parallel processing"]
```
*Sources: [internal/simd_wrappers_neon.h:202-545]()*

## Integration with FixedPoint System

The SIMD abstractions integrate closely with the FixedPoint arithmetic system to provide vectorized mathematical operations.

```mermaid
graph TB
    FIXED["FixedPoint&lt;tRawType, tIntegerBits&gt;"] --> SIMD_FUNCS["SIMD Mathematical Functions"]
    
    SIMD_FUNCS --> ADD_FUNC["Add(RegisterType, RegisterType)"]
    SIMD_FUNCS --> MUL_FUNC["Mul(RegisterType, ScalarType)"]  
    SIMD_FUNCS --> SHIFT_FUNC["ShiftLeft(RegisterType, RegisterType)"]
    SIMD_FUNCS --> SAT_FUNC["SaturatingRoundingDoublingHighMul()"]
    SIMD_FUNCS --> DIV_FUNC["RoundingDivideByPOT()"]
    
    subgraph "Type Aliases"
        ALIASES["RegBufferInt32&lt;N&gt;<br/>RegBufferInt16&lt;N&gt;<br/>RegBlockInt32&lt;R,C&gt;<br/>RegBlockInt16&lt;R,C&gt;"]
    end
    
    subgraph "Utility Functions"
        UTILS["AddConstant&lt;ConstantValue&gt;<br/>Min(a, b), Max(a, b)<br/>MulAdd(lhs, rhs, acc)"]
    end
    
    SIMD_FUNCS --> ALIASES
    SIMD_FUNCS --> UTILS
```
*Sources: [internal/simd_wrappers.h:32-657](), [internal/simd_wrappers_common_neon_sse.h:1-850]()*

---

# Page: Kernel System

# Kernel System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/dispatch_gemm_shape.h](internal/dispatch_gemm_shape.h)
- [internal/kernel.h](internal/kernel.h)
- [internal/kernel_default.h](internal/kernel_default.h)
- [internal/kernel_msa.h](internal/kernel_msa.h)
- [internal/kernel_neon.h](internal/kernel_neon.h)
- [internal/output_msa.h](internal/output_msa.h)
- [internal/pack_msa.h](internal/pack_msa.h)
- [internal/pack_sse.h](internal/pack_sse.h)
- [internal/simd_wrappers_msa.h](internal/simd_wrappers_msa.h)
- [public/bit_depth.h](public/bit_depth.h)
- [standalone/encode.py](standalone/encode.py)
- [standalone/neon-gemm-kernel-benchmark.cc](standalone/neon-gemm-kernel-benchmark.cc)

</details>



The Kernel System provides platform-specific optimized implementations for the core matrix multiplication operations in gemmlowp. This system automatically selects the most efficient kernel implementation based on the target architecture and operand characteristics, while providing a unified interface for the higher-level GEMM execution engine.

For information about the overall GEMM execution flow, see [Core Architecture](#3). For details about the mathematical foundations underlying these kernels, see [Mathematical Foundation](#5).

## Architecture Overview

The kernel system is built around a hierarchical selection mechanism that chooses optimal implementations based on platform capabilities and data characteristics.

**Kernel System Architecture**

```mermaid
graph TB
    subgraph "Kernel Selection Layer"
        DK["DefaultKernel&lt;BitDepthParams&gt;"] --> DKI["DefaultKernelImpl&lt;MaxProduct, IsUnsigned, LhsNonZero&gt;"]
        DKI --> "Platform Detection"
    end
    
    subgraph "Platform Implementations"
        NEON32["NEON_32_Kernel12x4Depth2"] 
        NEON64["NEON_64_Kernel12x8Depth2"]
        MSA["MSA_Kernel12x8Depth2"]
        SSE32["SSE4_32_Kernel4x4Depth2"]
        REF["ReferenceKernel"]
    end
    
    subgraph "Kernel Base Infrastructure"
        KB["KernelBase"] --> RUN["Run()"]
        KB --> NAME["Name()"]
        KF["KernelFormat&lt;Lhs, Rhs&gt;"] --> LHS["LhsFormat"]
        KF --> RHS["RhsFormat"]
    end
    
    subgraph "Data Layout Specifications"
        CF["CellFormat&lt;Width, Depth, Order&gt;"]
        KSF["KernelSideFormat&lt;CellFormat, Cells&gt;"]
        CO["CellOrder:DepthMajor|WidthMajor|Diagonal"]
    end
    
    DKI --> NEON32
    DKI --> NEON64  
    DKI --> MSA
    DKI --> SSE32
    DKI --> REF
    
    NEON32 --> KB
    NEON64 --> KB
    MSA --> KB
    SSE32 --> KB
    REF --> KB
    
    KB --> KF
    KF --> KSF
    KSF --> CF
    CF --> CO
```

Sources: [internal/kernel_default.h:1-112](), [internal/kernel.h:213-229](), [internal/kernel.h:121-179]()

## Kernel Selection System

The kernel selection mechanism uses template specialization to automatically choose the optimal implementation at compile time based on operand characteristics and platform capabilities.

**DefaultKernel Selection Logic**

```mermaid
graph TD
    BD["BitDepthParams"] --> DK["DefaultKernel&lt;BitDepthParams&gt;"]
    DK --> "MaxProduct &lt; 4096?"
    DK --> "IsUnsigned?"  
    DK --> "LhsNonZero?"
    
    subgraph "Template Specialization Chain"
        DKI1["DefaultKernelImpl&lt;false, true, false&gt;"]
        DKI2["DefaultKernelImpl&lt;true, true, false&gt;"]
        DKI3["DefaultKernelImpl&lt;false, true, true&gt;"]
        DKI4["DefaultKernelImpl&lt;false, false, true&gt;"]
    end
    
    DKI1 --> "GEMMLOWP_SET_DEFAULT_KERNEL"
    DKI2 --> "GEMMLOWP_SET_DEFAULT_KERNEL" 
    DKI3 --> "GEMMLOWP_SET_DEFAULT_KERNEL"
    DKI4 --> "GEMMLOWP_SET_DEFAULT_KERNEL"
    
    subgraph "Platform-Specific Macros"
        ARM32["#ifdef GEMMLOWP_NEON_32"]
        ARM64["#ifdef GEMMLOWP_NEON_64"] 
        MIPS["#ifdef GEMMLOWP_MSA"]
        X86["#ifdef GEMMLOWP_SSE4_32"]
    end
```

The selection process evaluates three key characteristics:

| Characteristic | Purpose | Impact |
|---|---|---|
| `MaxProductIsLessThan4096` | Enables optimizations for small operand values | Allows use of 16-bit intermediate accumulators |
| `IsUnsigned` | Determines if operands are unsigned integers | Affects arithmetic overflow handling |
| `LhsNonZero` | Indicates LHS operands exclude zero | Enables signed arithmetic optimizations |

Sources: [internal/kernel_default.h:28-54](), [internal/kernel_default.h:58-110](), [public/bit_depth.h:22-54]()

## Kernel Format and Data Layout

Kernels operate on small matrix blocks with specific data layouts optimized for SIMD operations. The format system describes how data is organized in memory for efficient kernel consumption.

**Kernel Format Hierarchy**

```mermaid
graph TB
    subgraph "Format Components"
        KF["KernelFormat&lt;Lhs, Rhs&gt;"] --> LHS_KSF["Lhs: KernelSideFormat"]
        KF --> RHS_KSF["Rhs: KernelSideFormat"]
        
        LHS_KSF --> LHS_CF["CellFormat&lt;Width, Depth, Order&gt;"]
        LHS_KSF --> LHS_CELLS["Cell Count"]
        
        RHS_KSF --> RHS_CF["CellFormat&lt;Width, Depth, Order&gt;"]  
        RHS_KSF --> RHS_CELLS["Cell Count"]
    end
    
    subgraph "Cell Orders"
        DM["DepthMajor"] --> "LHS: Column-major<br/>RHS: Row-major"
        WM["WidthMajor"] --> "LHS: Row-major<br/>RHS: Column-major" 
        DIAG["Diagonal"] --> "Diagonal traversal pattern"
    end
    
    subgraph "Example: NEON_32_Kernel12x4Depth2"
        EX_LHS["LHS: KernelSideFormat&lt;<br/>CellFormat&lt;4,2&gt;, 3&gt;"]
        EX_RHS["RHS: KernelSideFormat&lt;<br/>CellFormat&lt;4,2&gt;, 1&gt;"]
        EX_LHS --> "3 cells of 4x2"
        EX_RHS --> "1 cell of 4x2"
        EX_LHS --> "Total: 12x2"
        EX_RHS --> "Total: 4x2"
    end
```

### Cell Layout Example

For a `CellFormat<4, 2, DepthMajor>`, the memory layout in the LHS (column-major) would be:

```
0  4
1  5  
2  6
3  7
```

Sources: [internal/kernel.h:121-179](), [internal/kernel.h:84-119](), [internal/kernel_neon.h:34-37]()

## Platform-Specific Implementations

### ARM NEON Kernels

The NEON implementation provides highly optimized kernels for ARM processors, with separate variants for 32-bit and 64-bit architectures.

**NEON Kernel Variants**

```mermaid
graph LR
    subgraph "NEON 32-bit"
        N32_STD["NEON_32_Kernel12x4Depth2"] --> "Standard uint8 kernel"
        N32_12BIT["NEON_32_Kernel12x4Depth2Assuming12BitProducts"] --> "Optimized for small products"
        N32_INT8["NEON_32bit_GEMM_Int8Operands_LhsNonzero"] --> "Signed int8 operands"
    end
    
    subgraph "NEON 64-bit"  
        N64_STD["NEON_64_Kernel12x8Depth2"] --> "Standard 64-bit kernel"
        N64_DOT["NEON_64_Kernel12x8Depth4_dotprod"] --> "ARM v8.2 dot product"
        N64_INT8["NEON_64bit_GEMM_Int8Operands_LhsNonzero"] --> "Signed int8 variant"
    end
```

The NEON kernels use sophisticated register allocation and instruction scheduling. For example, `NEON_32_Kernel12x4Depth2` uses a 12x4 accumulator block stored in 32-bit registers q4-q15, with careful load/store scheduling to maximize throughput.

Sources: [internal/kernel_neon.h:31-292](), [internal/kernel_default.h:67-87]()

### MIPS MSA Kernels  

The MSA (MIPS SIMD Architecture) implementation provides optimized kernels for MIPS processors with MSA extensions.

**MSA Kernel Structure**

```mermaid
graph TB
    subgraph "MSA Implementation"
        MSA_MAIN["MSA_Kernel12x8Depth2"] --> "12x8 accumulator block"
        MSA_INT8["MSA_GEMM_Int8Operands_LhsNonzero"] --> "4x4 int8 optimized"
    end
    
    subgraph "MSA Register Usage"
        MSA_MAIN --> "24 MSA registers (w0-w23)"
        MSA_MAIN --> "dpadd_u.w instructions"
        MSA_MAIN --> "Depth-2 processing"
    end
    
    subgraph "Architecture Compatibility"  
        MIPS32["MIPS32 with MSA"] --> "32-bit addressing"
        MIPS64["MIPS64 with MSA"] --> "64-bit addressing"
    end
```

Sources: [internal/kernel_msa.h:44-272](), [internal/kernel_msa.h:281-427]()

### Intel SSE Kernels

The SSE implementation provides optimized kernels for x86 processors with SSE4 extensions.

| Kernel | Format | Target Architecture |
|---|---|---|
| `SSE4_32_Kernel4x4Depth2` | 4x4 blocks, depth 2 | 32-bit x86 with SSE4 |
| `SSE4_64_Kernel12x4Depth2` | 12x4 blocks, depth 2 | 64-bit x86 with SSE4 |
| `AVX2_64_Kernel24x8Depth2` | 24x8 blocks, depth 2 | 64-bit x86 with AVX2 |

Sources: [internal/kernel_default.h:92-100]()

### Reference Implementation

The reference kernel provides a portable fallback implementation that works on any architecture without SIMD optimizations.

```mermaid
graph TB
    REF["ReferenceKernel"] --> CF["CellFormat&lt;4,16,WidthMajor&gt;"]
    REF --> "Pure C++ implementation"
    REF --> "No SIMD dependencies"
    REF --> "Debugging and verification"
```

Sources: [internal/kernel_default.h:102-109]()

## Integration with GEMM Pipeline

Kernels integrate into the broader GEMM execution pipeline through a standardized interface defined by `KernelBase`.

**Kernel Execution Interface**

```mermaid
graph LR
    subgraph "GEMM Pipeline Integration"
        PACK["Data Packing"] --> KERNEL["Kernel::Run()"]
        KERNEL --> UNPACK["Data Unpacking"]
    end
    
    subgraph "Kernel::Run() Parameters"
        KERNEL --> DST["dst_ptr: result pointer"]
        KERNEL --> STRIDES["dst_row_stride, dst_col_stride"]  
        KERNEL --> LHS_PTR["lhs_ptr: packed LHS data"]
        KERNEL --> RHS_PTR["rhs_ptr: packed RHS data"]
        KERNEL --> DEPTH["start_depth, run_depth"]
    end
```

The `Run()` method signature provides a uniform interface across all kernel implementations:

```cpp
virtual void Run(std::int32_t* dst_ptr, std::size_t dst_row_stride,
                 std::size_t dst_col_stride, const std::uint8_t* lhs_ptr,
                 const std::uint8_t* rhs_ptr, std::size_t start_depth,
                 std::size_t run_depth) const = 0;
```

Sources: [internal/kernel.h:223-226](), [internal/dispatch_gemm_shape.h:199-202]()

---

# Page: Kernel Architecture

# Kernel Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/dispatch_gemm_shape.h](internal/dispatch_gemm_shape.h)
- [internal/kernel.h](internal/kernel.h)
- [internal/kernel_default.h](internal/kernel_default.h)
- [internal/kernel_neon.h](internal/kernel_neon.h)
- [internal/pack_sse.h](internal/pack_sse.h)
- [public/bit_depth.h](public/bit_depth.h)

</details>



This document covers the kernel architecture system in gemmlowp, including the `KernelFormat` template hierarchy, the `KernelBase` interface, and the `DefaultKernel` selection mechanism. For information about specific platform optimizations, see [ARM NEON Optimizations](#6.2) and [Intel SSE Optimizations](#6.3). For details about the mathematical foundations underlying kernels, see [FixedPoint Arithmetic](#5.1) and [SIMD Abstractions](#5.2).

## Overview

The kernel architecture in gemmlowp provides a flexible system for defining optimized matrix multiplication kernels while maintaining type safety and compile-time optimization. The system consists of three main components:

1. **Format System**: Template-based data layout specification through `CellFormat`, `KernelSideFormat`, and `KernelFormat`
2. **Kernel Interface**: The `KernelBase` virtual interface that all kernels implement
3. **Selection System**: The `DefaultKernel` template system for automatic kernel selection based on bit depth parameters

## Kernel Format System

### Data Layout Hierarchy

The kernel format system uses a hierarchical approach to specify how data should be laid out in memory for optimal kernel performance.

```mermaid
graph TD
    CellFormat["CellFormat&lt;Width, Depth, Order&gt;<br/>Basic memory layout unit"] --> KernelSideFormatLhs["KernelSideFormat&lt;CellFormat, Cells&gt;<br/>LHS data layout"]
    CellFormat --> KernelSideFormatRhs["KernelSideFormat&lt;CellFormat, Cells&gt;<br/>RHS data layout"]
    KernelSideFormatLhs --> KernelFormat["KernelFormat&lt;LhsFormat, RhsFormat&gt;<br/>Complete kernel specification"]
    KernelSideFormatRhs --> KernelFormat
    KernelFormat --> ConcreteKernel["Concrete Kernel Implementation<br/>(e.g., NEON_32_Kernel12x4Depth2)"]
    ConcreteKernel --> KernelBase["KernelBase<br/>Virtual interface"]
```

**Sources:** [internal/kernel.h:122-179]()

### CellFormat Template

The `CellFormat` template defines the basic unit of data organization within kernels:

| Template Parameter | Purpose | Valid Values |
|-------------------|---------|--------------|
| `tWidth` | Cell width dimension | Positive integer |
| `tDepth` | Cell depth dimension | Positive integer |
| `tOrder` | Memory layout order | `DepthMajor`, `WidthMajor`, `Diagonal` |

The `CellOrder` enum defines three possible storage patterns:
- **DepthMajor**: Column-major for LHS, row-major for RHS
- **WidthMajor**: Row-major for LHS, column-major for RHS  
- **Diagonal**: Specialized diagonal storage (currently unused)

**Sources:** [internal/kernel.h:122-134]()

### KernelSideFormat Template

`KernelSideFormat` extends `CellFormat` by specifying how multiple cells are arranged for either the LHS or RHS matrix:

```mermaid
graph LR
    Cell1["Cell 1<br/>(CellFormat)"] --> Cell2["Cell 2<br/>(CellFormat)"]
    Cell2 --> Cell3["Cell 3<br/>(CellFormat)"]
    Cell3 --> CellN["Cell N<br/>(CellFormat)"]
    
    subgraph "KernelSideFormat&lt;CellFormat, N&gt;"
        Cell1
        Cell2
        Cell3
        CellN
    end
```

The template also defines scalar type variants:
- `KernelSideFormat`: Standard uint8 scalars
- `KernelSideFormatInt8`: Int8 scalars with uint8 inputs (requires conversion)
- `KernelSideFormatInt8Inputs`: Int8 scalars with int8 inputs (no conversion)

**Sources:** [internal/kernel.h:142-166]()

### KernelFormat Template

`KernelFormat` combines LHS and RHS side formats into a complete kernel specification, enforcing that both sides have matching depth dimensions:

```mermaid
graph TB
    subgraph "KernelFormat&lt;LhsFormat, RhsFormat&gt;"
        LhsFormat["LhsFormat<br/>KernelSideFormat for LHS"]
        RhsFormat["RhsFormat<br/>KernelSideFormat for RHS"]
        
        LhsFormat -.->|"kDepth must match"| RhsFormat
    end
    
    Properties["Properties:<br/>• kDepth (common depth)<br/>• kRows (LHS total width)<br/>• kCols (RHS total width)"]
    
    KernelFormat --> Properties
```

**Sources:** [internal/kernel.h:170-179]()

## KernelBase Interface

All kernels implement the `KernelBase` virtual interface, which provides a uniform API for the GEMM execution engine:

### Core Interface Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `Name()` | Returns kernel description | None |
| `Run()` | Executes kernel computation | `dst_ptr`, `dst_row_stride`, `dst_col_stride`, `lhs_ptr`, `rhs_ptr`, `start_depth`, `run_depth` |

The `Run()` method is the core kernel implementation that performs the matrix multiplication for a specific block size, reading from packed LHS and RHS data and accumulating results into the destination matrix.

**Sources:** [internal/kernel.h:217-229]()

### Zero Point Support

The kernel system includes templates for handling zero-point conversions between different scalar types:

```mermaid
graph TD
    ZeroPointInputValue["ZeroPointInputValue&lt;InputType, KernelType&gt;"]
    
    Uint8ToUint8["uint8 → uint8<br/>kValue = 0"]
    Uint8ToInt8["uint8 → int8<br/>kValue = 128"]
    Int8ToInt8["int8 → int8<br/>kValue = 0"]
    
    ZeroPointInputValue --> Uint8ToUint8
    ZeroPointInputValue --> Uint8ToInt8
    ZeroPointInputValue --> Int8ToInt8
```

**Sources:** [internal/kernel.h:231-247]()

## DefaultKernel Selection System

The `DefaultKernel` system automatically selects the optimal kernel implementation based on bit depth parameters and platform capabilities.

### Selection Logic Flow

```mermaid
graph TD
    BitDepthParams["BitDepthParams<br/>(LhsRange, RhsRange)"] --> DefaultKernel["DefaultKernel&lt;BitDepthParams&gt;"]
    
    DefaultKernel --> Conditions{"Kernel Selection Conditions"}
    
    Conditions -->|"MaxProduct < 4096"| MaxProductOpt["MaxProductIsLessThan4096 = true"]
    Conditions -->|"LhsRange::kMinValue >= 0"| IsUnsigned["IsUnsigned = true"]
    Conditions -->|"LhsRange::kMinValue > 0"| LhsNonZero["LhsNonZero = true"]
    
    MaxProductOpt --> DefaultKernelImpl["DefaultKernelImpl&lt;true/false, true/false, true/false&gt;"]
    IsUnsigned --> DefaultKernelImpl
    LhsNonZero --> DefaultKernelImpl
    
    DefaultKernelImpl --> FallbackLogic["Fallback Logic:<br/>• MaxProduct optimizations → generic<br/>• LhsNonZero optimizations → generic"]
```

**Sources:** [internal/kernel_default.h:28-54]()

### Platform-Specific Registration

Kernels are registered for specific platforms using the `GEMMLOWP_SET_DEFAULT_KERNEL` macro:

| Platform | Preprocessor Symbol | Example Kernel |
|----------|-------------------|----------------|
| ARM NEON 32-bit | `GEMMLOWP_NEON_32` | `NEON_32_Kernel12x4Depth2` |
| ARM NEON 64-bit | `GEMMLOWP_NEON_64` | `NEON_64_Kernel12x8Depth2` |
| MIPS MSA | `GEMMLOWP_MSA` | `MSA_Kernel12x8Depth2` |
| Intel SSE4 32-bit | `GEMMLOWP_SSE4_32` | `SSE4_32_Kernel4x4Depth2` |
| Intel SSE4 64-bit | `GEMMLOWP_SSE4_64` | `SSE4_64_Kernel12x4Depth2` |
| Intel AVX2 | `GEMMLOWP_AVX2_64` | `AVX2_64_Kernel24x8Depth2` |
| Reference | None (fallback) | `DefaultReferenceKernel` |

**Sources:** [internal/kernel_default.h:67-110]()

### Kernel Selection Examples

The selection system handles different scenarios based on input characteristics:

```mermaid
graph LR
    subgraph "Standard uint8 inputs"
        Standard["NEON_32_Kernel12x4Depth2<br/>MaxProduct=false, IsUnsigned=true, LhsNonZero=false"]
    end
    
    subgraph "12-bit product optimization"
        Optimized["NEON_32_Kernel12x4Depth2Assuming12BitProducts<br/>MaxProduct=true, IsUnsigned=true, LhsNonZero=false"]
    end
    
    subgraph "Int8 with LHS non-zero"
        Int8Opt["NEON_32bit_GEMM_Int8Operands_LhsNonzero<br/>MaxProduct=false, IsUnsigned=true, LhsNonZero=true"]
    end
    
    subgraph "Int8 inputs with LHS non-zero"
        Int8Inputs["NEON_32bit_GEMM_Int8Operands_LhsNonzero_Int8Inputs<br/>MaxProduct=false, IsUnsigned=false, LhsNonZero=true"]
    end
```

**Sources:** [internal/kernel_default.h:69-75]()

## Integration with GEMM Pipeline

The kernel architecture integrates with the broader GEMM system through the dispatch mechanism:

```mermaid
graph TB
    DispatchGemmShape["DispatchGemmShape"] --> DefaultKernel["DefaultKernel&lt;BitDepthParams&gt;"]
    DefaultKernel --> SelectedKernel["Selected Kernel Implementation"]
    SelectedKernel --> MultiThreadGemm["MultiThreadGemm&lt;Kernel::Format, ...&gt;"]
    MultiThreadGemm --> PackingStage["Data Packing Stage"]
    PackingStage --> KernelRun["Kernel::Run()"]
    KernelRun --> UnpackingStage["Data Unpacking Stage"]
```

**Sources:** [internal/dispatch_gemm_shape.h:199-202]()

---

# Page: ARM NEON Optimizations

# ARM NEON Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/kernel_msa.h](internal/kernel_msa.h)
- [internal/output_msa.h](internal/output_msa.h)
- [internal/pack_msa.h](internal/pack_msa.h)
- [internal/simd_wrappers_msa.h](internal/simd_wrappers_msa.h)
- [standalone/encode.py](standalone/encode.py)
- [standalone/neon-gemm-kernel-benchmark.cc](standalone/neon-gemm-kernel-benchmark.cc)

</details>



This document covers the ARM NEON and MSA (MIPS SIMD Architecture) optimizations within gemmlowp, focusing on the specialized kernel implementations, SIMD abstractions, and assembly code generation for ARM and MIPS architectures. For general kernel architecture and selection mechanisms, see [Kernel Architecture](#6.1). For Intel SSE optimizations, see [Intel SSE Optimizations](#6.3).

## Architecture-Specific Kernel Ecosystem

The gemmlowp library provides highly optimized kernels for ARM NEON and MIPS MSA architectures, implemented through a combination of intrinsics, inline assembly, and code generation tools.

```mermaid
graph TB
    subgraph "ARM NEON Kernels"
        NEON32["NEON_32bit_GEMM_Uint8Operands_Uint32Accumulators"]
        NEON_NOEXP["NEON_32bit_GEMM_Uint8Operands_Uint32Accumulators_noexpand"]
        NEON_INT8["NEON_32bit_GEMM_Int8Operands_AccumTwoWithin16Bits"]
        NEON_F32["NEON_32bit_GEMM_Float32_MLA_WithVectorDuplicatingScalar"]
        NEON_INT32["NEON_32bit_GEMM_Int32_WithScalar"]
    end
    
    subgraph "MSA Kernels"
        MSA12x8["MSA_Kernel12x8Depth2"]
        MSA_INT8["MSA_GEMM_Int8Operands_LhsNonzero"]
    end
    
    subgraph "SIMD Abstractions"
        NEON_WRAP["ARM NEON Wrappers<br/>arm_neon.h intrinsics"]
        MSA_WRAP["MSA Wrappers<br/>simd_wrappers_msa.h"]
        MSA_OUT["MSA Output Processing<br/>output_msa.h"]
        MSA_PACK["MSA Packing<br/>pack_msa.h"]
    end
    
    subgraph "Code Generation"
        ENCODE["encode.py<br/>Assembly Encoder"]
        BENCH["neon-gemm-kernel-benchmark.cc<br/>Standalone Testing"]
    end
    
    NEON32 --> NEON_WRAP
    NEON_NOEXP --> NEON_WRAP
    NEON_INT8 --> NEON_WRAP
    NEON_F32 --> NEON_WRAP
    NEON_INT32 --> NEON_WRAP
    
    MSA12x8 --> MSA_WRAP
    MSA_INT8 --> MSA_WRAP
    MSA_WRAP --> MSA_OUT
    MSA_WRAP --> MSA_PACK
    
    ENCODE --> NEON32
    BENCH --> NEON32
    BENCH --> MSA12x8
```

Sources: [standalone/neon-gemm-kernel-benchmark.cc:1-2500](), [internal/kernel_msa.h:1-580](), [internal/simd_wrappers_msa.h:1-192]()

## NEON Kernel Implementations

### Primary UINT8 GEMM Kernel

The `NEON_32bit_GEMM_Uint8Operands_Uint32Accumulators` kernel represents the current standard implementation for 8-bit unsigned integer matrix multiplication using ARM NEON instructions.

```mermaid
graph LR
    subgraph "Kernel Format"
        LHS["LHS: 3 cells of 4x2<br/>CellOrder::DepthMajor"]
        RHS["RHS: 1 cell of 4x2<br/>CellOrder::DepthMajor"]
    end
    
    subgraph "Register Layout"
        RHSREG["RHS in d0-d1 (q0)<br/>2x4 cell expanded to 16bit"]
        LHSREG["LHS in d2-d7 (q1-q3)<br/>12x2 block in 16bit"]
        ACCREG["Accumulators in q4-q15<br/>12x4 block in 32bit"]
    end
    
    subgraph "Assembly Operations"
        VMOVL["vmovl.u8 - expand to 16bit"]
        VMLAL["vmlal.u16 - multiply-accumulate"]
        LOAD["vldr/vld1 - data loading"]
    end
    
    LHS --> LHSREG
    RHS --> RHSREG
    LHSREG --> VMLAL
    RHSREG --> VMLAL
    VMOVL --> VMLAL
    VMLAL --> ACCREG
```

Sources: [standalone/neon-gemm-kernel-benchmark.cc:326-508]()

The kernel uses a sophisticated register allocation strategy where the 2x4 RHS cell is replicated across NEON registers and multiplied against the 12x2 LHS block. The inline assembly implementation at [standalone/neon-gemm-kernel-benchmark.cc:335-507]() demonstrates the careful interleaving of memory operations and SIMD computations.

### Optimized Non-Expanding Kernel

The `NEON_32bit_GEMM_Uint8Operands_Uint32Accumulators_noexpand` kernel implements Maciek Chociej's optimization that avoids expanding 8-bit operands to 16-bit, using different accumulation patterns.

```mermaid
graph TD
    subgraph "Data Flow"
        INPUT["8-bit operands<br/>no expansion"]
        VMULL["vmull.u8<br/>8x8->16 multiply"]
        VPADAL["vpadal.u16<br/>pairwise add and accumulate"]
        FINAL["32-bit accumulators"]
    end
    
    subgraph "Format Difference"
        OLD["Standard: 4x2 depth"]
        NEW["No-expand: 3x8 width-major"]
    end
    
    INPUT --> VMULL
    VMULL --> VPADAL
    VPADAL --> FINAL
    OLD -.->|"optimization"| NEW
```

Sources: [standalone/neon-gemm-kernel-benchmark.cc:515-624]()

### INT8 Specialized Kernel

The `NEON_32bit_GEMM_Int8Operands_AccumTwoWithin16Bits` kernel handles signed 8-bit integers with the constraint that one operand must be in the range [-127, 127] to prevent 16-bit overflow.

The implementation at [standalone/neon-gemm-kernel-benchmark.cc:640-873]() uses a unique approach where two products are accumulated into 16-bit intermediates before being promoted to 32-bit accumulators, maximizing throughput while maintaining correctness.

Sources: [standalone/neon-gemm-kernel-benchmark.cc:633-874]()

## MSA Architecture Support

### MSA Kernel Implementation

The `MSA_Kernel12x8Depth2` provides optimized matrix multiplication for MIPS MSA architecture with a 12x8 output block and depth-2 processing.

```mermaid
graph TB
    subgraph "MSA Register Layout"
        RHSBLK["RHS: 2x8 block<br/>w28-w31 registers"]
        LHSBLK["LHS: 12x2 block<br/>w24-w26 registers"]
        ACCBLK["Accumulators: 12x8<br/>w0-w23 registers"]
    end
    
    subgraph "MSA Operations"
        DPADD["dpadd_u.w<br/>dot product and add"]
        SPLATI["splati.w<br/>element replication"]
        ILVR["ilvr.b/ilvl.b<br/>interleave operations"]
    end
    
    LHSBLK --> DPADD
    RHSBLK --> SPLATI
    SPLATI --> DPADD
    DPADD --> ACCBLK
    ILVR --> LHSBLK
    ILVR --> RHSBLK
```

Sources: [internal/kernel_msa.h:44-272]()

The MSA implementation uses the `dpadd_u.w` instruction which performs dot-product-and-add operations, effectively doubling the multiplicand width and providing efficient accumulation patterns as shown in [internal/kernel_msa.h:188-222]().

### MSA SIMD Abstractions

The MSA SIMD wrapper system provides a unified interface for MSA operations through type aliases and function templates:

| Type Alias | MSA Type | Purpose |
|------------|----------|---------|
| `Int32x4` | `v4i32` | 32-bit integer vectors |
| `Int16x8` | `v8i16` | 16-bit integer vectors |
| `Uint8x16` | `v16i8` | 8-bit unsigned integer vectors |

Sources: [internal/simd_wrappers_msa.h:24-46]()

The wrapper functions like `LoadInt32x4`, `StoreInt32x4`, and `GetLane` provide consistent interfaces that abstract MSA builtin functions at [internal/simd_wrappers_msa.h:47-118]().

## Assembly Code Generation and Encoding

### Instruction Encoding Tool

The `encode.py` script provides automatic encoding of ARM assembly instructions into machine code, specifically targeting `udot` and `sdot` instructions that may not be supported by older toolchains.

```mermaid
graph LR
    subgraph "Encoding Process"
        ASM["ARM Assembly<br/>udot v16.4s, v4.16b, v0.16b"]
        REGEX["Regex Pattern Matching<br/>encode_udot_sdot_vector"]
        MCODE["Machine Code<br/>.word 0x6e809490"]
        COMMENT["Commented Assembly<br/>// udot v16.4s, v4.16b, v0.16b"]
    end
    
    ASM --> REGEX
    REGEX --> MCODE
    MCODE --> COMMENT
```

Sources: [standalone/encode.py:32-82]()

The encoding functions at [standalone/encode.py:32-50]() and [standalone/encode.py:52-74]() handle both vector and element forms of dot product instructions, computing the appropriate machine code encoding based on register numbers and immediate values.

### Standalone Benchmarking Framework

The `neon-gemm-kernel-benchmark.cc` provides a comprehensive testing and benchmarking environment for NEON and MSA kernels, including:

- Kernel correctness verification
- Performance benchmarking with configurable cache sizes
- Support for both ARM and MIPS architectures through conditional compilation
- CPU affinity control for big.LITTLE architectures

The benchmark framework at [standalone/neon-gemm-kernel-benchmark.cc:88-95]() defines cache-aware parameters and provides detailed performance measurement capabilities for evaluating kernel implementations across different hardware configurations.

Sources: [standalone/neon-gemm-kernel-benchmark.cc:88-95](), [standalone/neon-gemm-kernel-benchmark.cc:42-56]()

## MSA Output Processing and Packing

The MSA-specific output processing and packing optimizations provide efficient data transformation and storage operations optimized for MIPS MSA architecture, including saturating casts, truncating operations, and specialized register block storage patterns that complement the core MSA kernel implementations.

Sources: [internal/output_msa.h:1-345](), [internal/pack_msa.h:1-432]()

---

# Page: Intel SSE Optimizations

# Intel SSE Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [CONTRIBUTORS](CONTRIBUTORS)
- [doc/less-than-8-bit.md](doc/less-than-8-bit.md)
- [internal/kernel_reference.h](internal/kernel_reference.h)
- [internal/kernel_sse.h](internal/kernel_sse.h)
- [internal/output_sse.h](internal/output_sse.h)

</details>



This document covers gemmlowp's Intel SSE (Streaming SIMD Extensions) optimizations for x86 architectures. These optimizations provide platform-specific kernels and output processing implementations that leverage SSE4.2 instruction sets to achieve high performance on Intel and AMD processors.

The SSE optimizations complement the generic kernel system described in [Kernel Architecture](#6.1). For ARM-specific optimizations, see [ARM NEON Optimizations](#6.2).

## Architecture Overview

The Intel SSE optimizations in gemmlowp consist of two main components: optimized computation kernels and specialized output processing stages. These work together within the broader GEMM execution pipeline to provide efficient matrix multiplication on x86 platforms.

```mermaid
graph TB
    subgraph "Kernel Selection System"
        KD["DefaultKernel<br/>Selection Logic"]
        CD["Platform Detection<br/>GEMMLOWP_SSE4_*"]
    end
    
    subgraph "SSE Kernel Implementations"
        SSE32["SSE4_32_Kernel4x4Depth2<br/>32-bit x86 Kernel"]
        SSE64["SSE4_64_Kernel12x4Depth2<br/>64-bit x86 Kernel"]
    end
    
    subgraph "SSE Output Processing"
        OSE["OutputStageEvalBufferImpl<br/>SSE Specializations"]
        SFO["StoreFinalOutputImpl<br/>SSE Register Blocks"]
        TRANS["Transpose<br/>Matrix Transposition"]
    end
    
    subgraph "Core GEMM Pipeline"
        PACK["Data Packing"]
        COMP["Compute Stage"]
        UNPACK["Output Pipeline"]
    end
    
    KD --> CD
    CD -->|"GEMMLOWP_SSE4_32"| SSE32
    CD -->|"GEMMLOWP_SSE4_64"| SSE64
    
    SSE32 --> COMP
    SSE64 --> COMP
    
    COMP --> OSE
    OSE --> SFO
    SFO --> TRANS
    
    PACK --> COMP
    COMP --> UNPACK
    
    style SSE32 fill:#e1f5fe
    style SSE64 fill:#e1f5fe
    style OSE fill:#f3e5f5
    style SFO fill:#f3e5f5
```

Sources: [internal/kernel_sse.h:1-519](), [internal/output_sse.h:1-561]()

## SSE Computation Kernels

The SSE kernel implementations provide optimized matrix multiplication cores using inline assembly with SSE4.2 instructions. Two main kernels are available depending on the target architecture.

### SSE4_32_Kernel4x4Depth2

The 32-bit SSE kernel processes 4x4 output blocks with depth-2 operations, using `KernelFormat` with `CellFormat<4, 2, CellOrder::WidthMajor>` for both LHS and RHS sides.

```mermaid
graph LR
    subgraph "Input Layout"
        LHS["LHS Matrix<br/>4x2 Cells<br/>WidthMajor"]
        RHS["RHS Matrix<br/>2x4 Cells<br/>WidthMajor"]
    end
    
    subgraph "SSE Register Usage"
        XMM0["xmm0<br/>LHS Cell Data"]
        XMM1["xmm1<br/>RHS Cell Data"]
        ACC["xmm4-xmm7<br/>4x4 Accumulators"]
    end
    
    subgraph "Processing Flow"
        LOAD["pmovzxbw<br/>Zero-extend uint8->uint16"]
        SHUFFLE["pshufd<br/>Broadcast RHS values"]
        MADD["pmaddwd<br/>Multiply-accumulate"]
        STORE["movdqu<br/>Store results"]
    end
    
    LHS --> XMM0
    RHS --> XMM1
    XMM0 --> LOAD
    XMM1 --> LOAD
    LOAD --> SHUFFLE
    SHUFFLE --> MADD
    MADD --> ACC
    ACC --> STORE
    
    style XMM0 fill:#fff3e0
    style XMM1 fill:#fff3e0
    style ACC fill:#e8f5e8
```

Sources: [internal/kernel_sse.h:32-204]()

### SSE4_64_Kernel12x4Depth2

The 64-bit kernel scales up to 12x4 output blocks, using three 4x2 LHS cells and one 2x4 RHS cell. This larger kernel size improves register utilization on 64-bit systems with more available XMM registers.

| Component | SSE4_32 | SSE4_64 |
|-----------|---------|---------|
| Output Block Size | 4x4 | 12x4 |
| LHS Cells | 1x (4x2) | 3x (4x2) |
| RHS Cells | 1x (2x4) | 1x (2x4) |
| Accumulator Registers | xmm4-xmm7 | xmm4-xmm15 |
| Loop Unrolling | 2x/4x depth | 2x/4x depth |

Sources: [internal/kernel_sse.h:207-514]()

### Kernel Assembly Implementation

Both kernels use carefully optimized inline assembly with several key optimizations:

- **Zero-extension with `pmovzxbw`**: Converts uint8 input data to uint16 for processing
- **Broadcast with `pshufd`**: Efficiently distributes RHS values across SIMD lanes  
- **Multiply-accumulate with `pmaddwd`**: Performs two 16-bit multiplications and accumulates to 32-bit
- **Loop unrolling**: Processes 2 or 4 depth iterations per loop to reduce overhead
- **Prefetching**: Uses `prefetcht0` to improve memory access patterns

Sources: [internal/kernel_sse.h:73-202](), [internal/kernel_sse.h:261-512]()

## SSE Output Processing Optimizations

The output processing system provides SSE-optimized implementations for converting computed results to final output formats. These specializations handle saturating casts and register block storage operations.

### OutputStageEvalBufferImpl Specializations

```mermaid
graph TD
    subgraph "Input Types"
        I4["RegBufferInt32<4><br/>4 int32 values"]
        I8["RegBufferInt32<8><br/>8 int32 values"] 
        I16["RegBufferInt32<16><br/>16 int32 values"]
        I32["RegBufferInt32<32><br/>32 int32 values"]
    end
    
    subgraph "SSE Operations"
        PACK32["_mm_packs_epi32<br/>Saturate 32->16 bit"]
        PACK16["_mm_packus_epi16<br/>Saturate 16->8 bit unsigned"]
        EXTRACT["_mm_extract_epi*<br/>Extract individual elements"]
    end
    
    subgraph "Output Types"
        O4["RegBufferUint8<4><br/>4 uint8 values"]
        O8["RegBufferUint8<8><br/>8 uint8 values"]
        O16U["RegBufferUint8<16><br/>16 uint8 values"]
        O16S["RegBufferInt16<16><br/>16 int16 values"]
    end
    
    I4 --> PACK32
    I8 --> PACK32
    I16 --> PACK32
    I32 --> PACK32
    
    PACK32 --> PACK16
    PACK32 --> EXTRACT
    PACK16 --> O4
    PACK16 --> O8
    PACK16 --> O16U
    EXTRACT --> O16S
    
    style PACK32 fill:#e3f2fd
    style PACK16 fill:#e3f2fd
```

Sources: [internal/output_sse.h:26-180]()

### Register Block Storage Operations

The `StoreFinalOutputImpl` specializations handle efficient storage of computed results to destination matrices, with optimizations for different matrix layouts and sizes.

#### Column-Major vs Row-Major Optimization

```mermaid
graph LR
    subgraph "Register Block"
        RB["RegBlockInt32<4,4><br/>4x4 Result Block"]
    end
    
    subgraph "Column-Major Path"
        CM_DIRECT["Direct Store<br/>StoreInt32x4<br/>per column"]
    end
    
    subgraph "Row-Major Path"  
        RM_TRANS["Transpose<br/>_mm_unpacklo/hi_epi*"]
        RM_STORE["StoreInt32x4<br/>per row"]
    end
    
    RB -->|"ColMajor"| CM_DIRECT
    RB -->|"RowMajor"| RM_TRANS
    RM_TRANS --> RM_STORE
    
    style RM_TRANS fill:#fff3e0
```

Sources: [internal/output_sse.h:247-276](), [internal/output_sse.h:294-322]()

### Matrix Transposition

The transpose operation for 4x4 int32 blocks uses SSE shuffle instructions to efficiently rearrange data layout:

```mermaid
graph TB
    subgraph "Transpose Steps"
        INPUT["Input: 4x4 Block<br/>src.buf.reg[0-3]"]
        UNPACK_LO["_mm_unpacklo_epi32<br/>Interleave lower pairs"]
        UNPACK_HI["_mm_unpackhi_epi32<br/>Interleave upper pairs"] 
        UNPACK_64["_mm_unpacklo/hi_epi64<br/>Final 64-bit interleave"]
        OUTPUT["Output: Transposed<br/>result.buf.reg[0-3]"]
    end
    
    INPUT --> UNPACK_LO
    INPUT --> UNPACK_HI
    UNPACK_LO --> UNPACK_64
    UNPACK_HI --> UNPACK_64
    UNPACK_64 --> OUTPUT
```

Sources: [internal/output_sse.h:247-259]()

## Register Management and Data Flow

The SSE optimizations carefully manage XMM register usage to maximize throughput while avoiding register spills. The data flow follows a consistent pattern across both kernel sizes.

### XMM Register Allocation

| Register Range | Purpose | Usage Pattern |
|----------------|---------|---------------|
| xmm0-xmm1 | Input data | LHS/RHS cell loading |
| xmm2-xmm3 | Temporary | Shuffle/broadcast operations |
| xmm4-xmm7 | Accumulators | 4x4 output block (32-bit) |
| xmm8-xmm15 | Extended accumulators | Additional 8x4 block (64-bit only) |

### Memory Access Patterns

The kernels optimize memory access through:

- **Sequential loading**: LHS and RHS data loaded in predictable patterns
- **Prefetching**: Strategic `prefetcht0` instructions for cache warming
- **Stride calculation**: Efficient address computation using LEA instructions
- **Aligned operations**: `movdqu` for unaligned but efficient 128-bit transfers

Sources: [internal/kernel_sse.h:73-202](), [internal/kernel_sse.h:261-512]()

## Integration with Kernel Selection

The SSE kernels integrate with gemmlowp's kernel selection system through compile-time macros `GEMMLOWP_SSE4_32` and `GEMMLOWP_SSE4_64`. When these are defined, the corresponding kernel implementations become available for selection by the `DefaultKernel` system based on the target platform architecture.

The kernel selection process evaluates available kernels and chooses the most appropriate implementation based on the matrix dimensions, data types, and target architecture capabilities.

Sources: [internal/kernel_sse.h:31-32](), [internal/kernel_sse.h:206-207]()

---

# Page: Public APIs

# Public APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eight_bit_int_gemm/eight_bit_int_gemm.cc](eight_bit_int_gemm/eight_bit_int_gemm.cc)
- [internal/multi_thread_gemm.h](internal/multi_thread_gemm.h)
- [internal/single_thread_gemm.h](internal/single_thread_gemm.h)
- [meta/multi_thread_gemm.h](meta/multi_thread_gemm.h)
- [public/gemmlowp.h](public/gemmlowp.h)
- [scripts/ci-test.sh](scripts/ci-test.sh)
- [test/correctness_meta_gemm.cc](test/correctness_meta_gemm.cc)

</details>



This page covers the user-facing interfaces that applications use to perform matrix multiplication operations with gemmlowp. These APIs provide different levels of abstraction and specialization for various use cases. For information about the internal execution engine that powers these APIs, see [Core Architecture](#3). For details about the data processing pipeline, see [Data Processing Pipeline](#4).

The public APIs are organized into three main categories: specialized eight-bit integer GEMM functions, the core GEMM interface with flexible output pipelines, and fundamental data structures for matrix representation.

## API Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        APP[Application Code]
    end
    
    subgraph "Public API Layer"
        EBI_API[EightBitIntGemm<br/>Specialized 8-bit API]
        CORE_API[Core GEMM Interface<br/>GemmWithOutputPipeline]
        UTILS[Data Structures<br/>MatrixMap, VectorMap]
    end
    
    subgraph "Internal Implementation" 
        DISPATCH[DispatchGemmShape]
        STG[SingleThreadGemm]
        MTG[MultiThreadGemm]
    end
    
    APP --> EBI_API
    APP --> CORE_API
    APP --> UTILS
    
    EBI_API --> CORE_API
    CORE_API --> DISPATCH
    DISPATCH --> STG
    DISPATCH --> MTG
    
    UTILS -.-> EBI_API
    UTILS -.-> CORE_API
```

**Sources:** [public/gemmlowp.h:1-87](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:1-418]()

## API Entry Points and Function Mapping

```mermaid
graph TB
    subgraph "EightBitIntGemm Functions"
        EBI_MAIN["EightBitIntGemm<br/>(uint8_t output)"]
        EBI_FLOAT["EightBitIntGemm<br/>(float output)"]
        EBI_THREADS["SetMaxNumThreads"]
        EBI_CLEANUP["FreePersistentResources"]
    end
    
    subgraph "Core GEMM Functions"
        GEMM_PC["GemmWithOutputPipelinePC<br/>(per-channel quantization)"]
        GEMM_LEGACY["GemmWithOutputPipeline<br/>(legacy interface)"]
        GEMM_SIMPLE["Gemm<br/>(simple interface)"]
    end
    
    subgraph "Context Management"
        GCTX["GemmContext"]
        GLOBAL_CTX["global_context"]
    end
    
    EBI_MAIN --> GEMM_LEGACY
    EBI_FLOAT --> GEMM_LEGACY
    EBI_THREADS --> GCTX
    EBI_CLEANUP --> GLOBAL_CTX
    
    GEMM_LEGACY --> GEMM_PC
    GEMM_SIMPLE --> GEMM_LEGACY
    
    GEMM_PC --> GCTX
    GEMM_LEGACY --> GCTX
```

**Sources:** [public/gemmlowp.h:28-83](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:301-414]()

## 7.1 Eight-bit Integer GEMM

The eight-bit integer GEMM API provides a specialized interface optimized for 8-bit quantized neural network operations. This API handles the most common use case in mobile inference workloads.

### Primary Functions

| Function | Output Type | Purpose |
|----------|-------------|---------|
| `EightBitIntGemm` | `uint8_t` | Quantized 8-bit output with scaling and shifting |
| `EightBitIntGemm` | `float` | Floating-point output for mixed-precision workflows |
| `SetMaxNumThreads` | - | Configure threading for all subsequent operations |
| `FreePersistentResources` | - | Clean up global state and memory |

The main `EightBitIntGemm` function supports various transpose combinations and includes built-in quantization parameters:

```mermaid
graph LR
    INPUT_A["Matrix A<br/>(uint8_t)"] --> EIGHT_BIT["EightBitIntGemm"]
    INPUT_B["Matrix B<br/>(uint8_t)"] --> EIGHT_BIT
    OFFSET_A["a_offset"] --> EIGHT_BIT
    OFFSET_B["b_offset"] --> EIGHT_BIT
    QUANT_PARAMS["c_offset, c_mult_int, c_shift"] --> EIGHT_BIT
    EIGHT_BIT --> OUTPUT_C["Matrix C<br/>(uint8_t or float)"]
```

**Sources:** [eight_bit_int_gemm/eight_bit_int_gemm.cc:301-336](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:338-402]()

### Global State Management

The eight-bit API maintains global state through a singleton pattern:

- **Global Context**: `GetOrCreateGlobalContext()` returns a persistent `GemmContext` instance
- **Global Scratch**: `GetOrCreateGlobalScratch()` manages temporary memory for meta-path optimizations  
- **Thread Safety**: All entry points use `ScopedLock` with `GlobalMutexes::EightBitIntGemm()`

**Sources:** [eight_bit_int_gemm/eight_bit_int_gemm.cc:53-66](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:173-185](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:307-308]()

### Meta-Path Optimizations

When compiled with `GEMMLOWP_USE_META_FASTPATH` and NEON support, the API can use optimized code paths:

```mermaid
graph TB
    ENTRY["EightBitIntGemm Entry Point"]
    CHECK["CanHandleMetaFastpath?"]
    META_Q8["MetaGemmQuantized8Bit"]
    META_F["MetaGemmFloat"] 
    FALLBACK["Standard Implementation"]
    
    ENTRY --> CHECK
    CHECK -->|"Yes, uint8_t output"| META_Q8
    CHECK -->|"Yes, float output"| META_F
    CHECK -->|"No"| FALLBACK
```

**Sources:** [eight_bit_int_gemm/eight_bit_int_gemm.cc:310-317](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:347-354](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:217-246]()

## 7.2 Core GEMM Interface

The core GEMM interface in `public/gemmlowp.h` provides the main public API for general matrix multiplication operations with flexible output processing pipelines.

### Function Hierarchy

The core API consists of three main function templates with increasing levels of abstraction:

```mermaid
graph TB
    APP_CALL["Application Call"]
    
    GEMM_SIMPLE["Gemm<br/>(result_offset, result_mult_int, result_shift)"]
    GEMM_LEGACY["GemmWithOutputPipeline<br/>(uniform offsets)"]
    GEMM_PC["GemmWithOutputPipelinePC<br/>(per-channel offsets)"]
    DISPATCH["DispatchGemmShape"]
    
    APP_CALL --> GEMM_SIMPLE
    APP_CALL --> GEMM_LEGACY  
    APP_CALL --> GEMM_PC
    
    GEMM_SIMPLE --> GEMM_LEGACY
    GEMM_LEGACY --> GEMM_PC
    GEMM_PC --> DISPATCH
```

**Sources:** [public/gemmlowp.h:72-83](), [public/gemmlowp.h:53-66](), [public/gemmlowp.h:34-43]()

### Template Parameters

All core GEMM functions are heavily templated to support various data types and memory layouts:

| Parameter | Purpose | Common Values |
|-----------|---------|---------------|
| `InputScalar` | Input matrix element type | `uint8_t`, `int8_t` |
| `OutputScalar` | Output matrix element type | `uint8_t`, `int32_t`, `float` |
| `BitDepthParams` | Precision configuration | `DefaultL8R8BitDepthParams` |
| `LhsOrder`, `RhsOrder`, `ResultOrder` | Memory layout | `MapOrder::ColMajor`, `MapOrder::RowMajor` |
| `LhsOffset`, `RhsOffset` | Zero-point offset types | `VectorDup`, `VectorMap` |
| `OutputPipelineType` | Post-processing pipeline | Output stage combinations |

**Sources:** [public/gemmlowp.h:30-40](), [public/gemmlowp.h:50-58](), [public/gemmlowp.h:72-79]()

### Context Management

The core API uses `GemmContext` for configuration and resource management:

```mermaid
graph LR
    GCTX["GemmContext"]
    MTGCTX["MultiThreadGemmContext"]
    STGCTX["SingleThreadGemmContext"]
    
    GCTX --> MTGCTX
    MTGCTX --> STGCTX
    
    subgraph "Configuration"
        THREADS["max_num_threads"]
        L1["l1_bytes_to_use"]
        L2["l2_bytes_to_use"]
        L2RHS["l2_rhs_factor"]
    end
    
    subgraph "Resources"
        ALLOC["Allocator"]
        WORKERS["WorkersPool"]
    end
    
    GCTX -.-> THREADS
    GCTX -.-> L1
    GCTX -.-> L2
    GCTX -.-> L2RHS
    GCTX -.-> ALLOC
    GCTX -.-> WORKERS
```

**Sources:** [public/gemmlowp.h:26](), [internal/multi_thread_gemm.h:542-575](), [internal/single_thread_gemm.h:41-60]()

## 7.3 Data Structures and Utilities

The public API relies on several fundamental data structures for matrix representation and parameter specification.

### Matrix Representation

```mermaid
graph TB
    subgraph "MatrixMap Template"
        MM_SCALAR["Scalar Type<br/>(uint8_t, int32_t, float)"]
        MM_ORDER["MapOrder<br/>(ColMajor, RowMajor)"]
        MM_DATA["Data Pointer"]
        MM_DIMS["Dimensions<br/>(rows, cols, stride)"]
    end
    
    subgraph "VectorMap Template"  
        VM_SCALAR["Scalar Type"]
        VM_SHAPE["VectorShape<br/>(Col, Row)"]
        VM_DATA["Data Pointer"]
        VM_SIZE["Size"]
    end
    
    subgraph "VectorDup"
        VD_VALUE["Duplicated Value"]
        VD_SIZE["Size"]
    end
```

**Sources:** [public/map.h]() (referenced from includes), [internal/single_thread_gemm.h:68-70]()

### Offset Types

The API supports different offset specifications for quantization:

| Type | Purpose | Usage |
|------|---------|-------|
| `VectorDup<const int32_t, VectorShape::Col>` | Uniform LHS offset | Same offset for all LHS elements |
| `VectorDup<const int32_t, VectorShape::Row>` | Uniform RHS offset | Same offset for all RHS elements |
| `VectorMap` | Per-channel offsets | Different offset per channel (row/column) |

**Sources:** [public/gemmlowp.h:59-62]()

### Output Pipeline Types

The output pipeline system allows flexible post-processing of GEMM results:

```mermaid
graph TB
    PACKED_RESULT["PackedResult<br/>(int32_t accumulation)"]
    
    subgraph "Output Stages"
        BIAS["OutputStageBiasAddition"]
        SCALE["OutputStageScaleInt32ByFixedPointAndExponent"] 
        CLAMP["OutputStageClamp"]
        SATURATE["OutputStageSaturatingCast"]
    end
    
    FINAL_OUTPUT["Final Output<br/>(uint8_t, float, etc.)"]
    
    PACKED_RESULT --> BIAS
    BIAS --> SCALE
    SCALE --> CLAMP  
    CLAMP --> SATURATE
    SATURATE --> FINAL_OUTPUT
```

**Sources:** [public/output_stages.h]() (referenced from includes), [public/gemmlowp.h:82]()

### BitDepth Parameters

Precision configuration is handled through bit-depth parameter types:

| Parameter Type | LHS Bits | RHS Bits | Usage |
|----------------|----------|----------|-------|
| `DefaultL8R8BitDepthParams` | 8 | 8 | Standard 8x8 bit multiplication |
| `DefaultL7R5BitDepthParams` | 7 | 5 | Reduced precision for faster computation |

**Sources:** [public/bit_depth.h]() (referenced from includes), [eight_bit_int_gemm/eight_bit_int_gemm.cc:99-100]()

---

# Page: Eight-bit Integer GEMM

# Eight-bit Integer GEMM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eight_bit_int_gemm/eight_bit_int_gemm.cc](eight_bit_int_gemm/eight_bit_int_gemm.cc)
- [meta/multi_thread_gemm.h](meta/multi_thread_gemm.h)
- [scripts/ci-test.sh](scripts/ci-test.sh)
- [test/correctness_meta_gemm.cc](test/correctness_meta_gemm.cc)

</details>



## Purpose and Scope

The Eight-bit Integer GEMM API provides a specialized, high-level interface for performing 8-bit integer matrix multiplication operations. This API sits above the core GEMM engine and offers simplified function signatures with built-in quantization, offset handling, and optimized execution paths for common use cases.

For information about the underlying GEMM execution engine, see [Core GEMM Interface](#7.2). For details about the mathematical foundations of quantization, see [FixedPoint Arithmetic](#5.1).

## API Overview

The Eight-bit Integer GEMM API is implemented in the `gemmlowp::eight_bit_int_gemm` namespace and provides two primary function overloads of `EightBitIntGemm`, along with utility functions for resource management.

```mermaid
graph TB
    subgraph "Public API Functions"
        EBI1["EightBitIntGemm<br/>(uint8_t output)"]
        EBI2["EightBitIntGemm<br/>(float output)"]
        SMT["SetMaxNumThreads"]
        FPR["FreePersistentResources"]
    end
    
    subgraph "Global State"
        GC["global_context<br/>(GemmContext*)"]
        GS["global_scratch<br/>(Scratch*)"]
        LOCK["EightBitIntGemmLockId<br/>(Global Mutex)"]
    end
    
    subgraph "Execution Paths"
        META["Meta Fastpath<br/>(ARM/NEON optimized)"]
        IMPL1["EightBitIntGemmImpl<br/>(template dispatch)"]
        IMPL2["EightBitIntGemmInt32Impl<br/>(int32 intermediate)"]
    end
    
    subgraph "Core Integration"
        GEMM["Gemm<uint8_t>"]
        GWOP["GemmWithOutputPipeline"]
        CTX["GemmContext"]
    end
    
    EBI1 --> GC
    EBI1 --> META
    EBI1 --> IMPL1
    EBI2 --> GC
    EBI2 --> META
    EBI2 --> IMPL2
    
    SMT --> GC
    FPR --> GC
    FPR --> GS
    
    META --> GWOP
    IMPL1 --> GEMM
    IMPL2 --> GWOP
    
    GEMM --> CTX
    GWOP --> CTX
    
    GC -.-> LOCK
    GS -.-> LOCK
```

Sources: [eight_bit_int_gemm/eight_bit_int_gemm.cc:44-417]()

## Function Signatures and Parameters

### Primary GEMM Functions

The API provides two main function overloads that differ in their output data type and post-processing:

| Function | Output Type | Post-processing |
|----------|-------------|-----------------|
| `EightBitIntGemm` (quantized) | `std::uint8_t*` | Quantization with offset, multiplier, and shift |
| `EightBitIntGemm` (float) | `float*` | Direct conversion to floating-point |

#### Quantized Output Version

```cpp
void EightBitIntGemm(bool transpose_a, bool transpose_b, bool transpose_c,
                     int m, int n, int k, 
                     const std::uint8_t* a, std::int32_t a_offset, int lda,
                     const std::uint8_t* b, std::int32_t b_offset, int ldb,
                     std::uint8_t* c, std::int32_t c_offset, 
                     std::int32_t c_mult_int, std::int32_t c_shift, int ldc,
                     BitDepthSetting bit_depth);
```

#### Float Output Version

```cpp
void EightBitIntGemm(bool transpose_a, bool transpose_b, bool transpose_c,
                     int m, int n, int k,
                     const std::uint8_t* a, std::int32_t a_offset, std::int32_t lda,
                     const std::uint8_t* b, std::int32_t b_offset, std::int32_t ldb,
                     float* c, float c_offset, std::int32_t ldc,
                     BitDepthSetting bit_depth);
```

### Parameter Details

| Parameter | Purpose |
|-----------|---------|
| `transpose_a/b/c` | Matrix transpose flags for operands and result |
| `m, n, k` | Matrix dimensions (M×K) × (K×N) = (M×N) |
| `a/b_offset` | Zero-point offsets for input quantization |
| `lda/ldb/ldc` | Leading dimensions (stride) for matrix storage |
| `c_offset` | Result offset (int32 for quantized, float for float output) |
| `c_mult_int, c_shift` | Quantization parameters for scaling (quantized version only) |
| `bit_depth` | Bit depth setting (`A8B8` or `A5B7`) |

Sources: [eight_bit_int_gemm/eight_bit_int_gemm.cc:301-336](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:338-402]()

## Global State Management

The Eight-bit Integer GEMM API maintains global state through two primary components managed with thread-safe singleton patterns:

```mermaid
graph LR
    subgraph "Global State Lifecycle"
        INIT1["GetOrCreateGlobalContext()"]
        INIT2["GetOrCreateGlobalScratch()"]
        DESTROY["FreePersistentResources()"]
    end
    
    subgraph "Managed Resources"
        GC["global_context<br/>(GemmContext*)"]
        GS["global_scratch<br/>(Scratch*)"]
    end
    
    subgraph "Thread Safety"
        MUTEX["GlobalMutexes::EightBitIntGemm()"]
        LOCK["ScopedLock"]
    end
    
    INIT1 --> GC
    INIT2 --> GS
    DESTROY --> GC
    DESTROY --> GS
    
    LOCK --> MUTEX
    LOCK -.-> GC
    LOCK -.-> GS
```

### GemmContext Management

The global `GemmContext` manages threading and provides the execution environment for GEMM operations. It is created lazily on first use and persists until explicitly destroyed.

### Scratch Memory Management

The `Scratch` class provides 32-byte aligned memory allocation for temporary storage during computations. It automatically grows as needed and maintains alignment requirements for SIMD operations.

### Utility Functions

| Function | Purpose |
|----------|---------|
| `SetMaxNumThreads(int n)` | Configure maximum thread count for parallel execution |
| `FreePersistentResources()` | Explicitly release global context and scratch memory |

Sources: [eight_bit_int_gemm/eight_bit_int_gemm.cc:53-66](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:143-185](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:404-414]()

## Meta Fastpath Optimization

When compiled with `GEMMLOWP_USE_META_FASTPATH` and on ARM/NEON platforms, the API can utilize highly optimized meta-programmed kernels for specific matrix configurations.

```mermaid
flowchart TD
    START["EightBitIntGemm() called"]
    CHECK["CanHandleMetaFastpath()"]
    
    subgraph "Fastpath Conditions"
        DEPTH["bit_depth == A8B8"]
        K_RANGE["8 <= k <= 2048"]
        LHS_LAYOUT["LHS: Row Major or Vector"]
        RHS_LAYOUT["RHS: Column Major or Vector"]
        RESULT_LAYOUT["Result: Any supported layout"]
    end
    
    FAST_Q8["MetaGemmQuantized8Bit()"]
    FAST_F["MetaGemmFloat()"]
    FALLBACK["Standard Implementation"]
    
    START --> CHECK
    CHECK --> DEPTH
    DEPTH --> K_RANGE
    K_RANGE --> LHS_LAYOUT
    LHS_LAYOUT --> RHS_LAYOUT
    RHS_LAYOUT --> RESULT_LAYOUT
    
    RESULT_LAYOUT -->|All Pass| FAST_Q8
    RESULT_LAYOUT -->|All Pass| FAST_F
    RESULT_LAYOUT -->|Any Fail| FALLBACK
    CHECK -->|Any Fail| FALLBACK
```

### Fastpath Requirements

The meta fastpath is enabled when:
- **Platform**: ARM with NEON support
- **Bit Depth**: Only `A8B8` (8-bit × 8-bit)
- **K Dimension**: Between 8 and 2048
- **Matrix Layouts**: Specific row/column major requirements

### Layout Requirements

| Matrix | Required Layout |
|--------|-----------------|
| LHS (A) | Row major or vector (single row) |
| RHS (B) | Column major or vector (single column) |
| Result (C) | Row major, column major, or vector |

Sources: [eight_bit_int_gemm/eight_bit_int_gemm.cc:187-296](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:310-316]()

## Integration with Core GEMM Engine

The Eight-bit Integer GEMM API serves as a high-level wrapper that dispatches to the core GEMM engine with appropriate template instantiation and parameter mapping.

```mermaid
graph TB
    subgraph "API Layer"
        EBI_API["EightBitIntGemm Functions"]
        TEMPLATE_DISPATCH["Template Dispatch<br/>(transpose combinations)"]
    end
    
    subgraph "Implementation Layer"
        IMPL1["EightBitIntGemmImpl<ta,tb,tc>"]
        IMPL2["EightBitIntGemmInt32Impl<ta,tb,tc>"]
    end
    
    subgraph "Core GEMM Interface"
        GEMM_FUNC["Gemm<uint8_t, BitDepthParams>"]
        GWOP_FUNC["GemmWithOutputPipeline<uint8_t, int32_t>"]
    end
    
    subgraph "Matrix Mapping"
        LHS_MAP["MatrixMap<uint8_t, LhsOrder>"]
        RHS_MAP["MatrixMap<uint8_t, RhsOrder>"]
        RESULT_MAP["MatrixMap<uint8_t/int32_t, ResultOrder>"]
    end
    
    EBI_API --> TEMPLATE_DISPATCH
    TEMPLATE_DISPATCH --> IMPL1
    TEMPLATE_DISPATCH --> IMPL2
    
    IMPL1 --> GEMM_FUNC
    IMPL2 --> GWOP_FUNC
    
    GEMM_FUNC --> LHS_MAP
    GEMM_FUNC --> RHS_MAP
    GEMM_FUNC --> RESULT_MAP
    
    GWOP_FUNC --> LHS_MAP
    GWOP_FUNC --> RHS_MAP
    GWOP_FUNC --> RESULT_MAP
```

### Template Dispatch Mechanism

The API uses compile-time template dispatch to handle all eight combinations of transpose flags efficiently:

```cpp
#define GEMMLOWP_HANDLE_CASE(ta, tb, tc)
  if (transpose_a == ta && transpose_b == tb && transpose_c == tc) {
    EightBitIntGemmImpl<ta, tb, tc>(...);
  }
```

### Bit Depth Support

The implementation supports two bit depth configurations:
- **A8B8**: 8-bit × 8-bit using `DefaultL8R8BitDepthParams`
- **A5B7**: 5-bit × 7-bit using `DefaultL7R5BitDepthParams`

Sources: [eight_bit_int_gemm/eight_bit_int_gemm.cc:68-105](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:319-335]()

## Memory Management and Performance

### Scratch Memory Allocation

The `Scratch` class provides optimized memory management for temporary buffers:

```mermaid
graph LR
    subgraph "Scratch Memory Management"
        REQUEST["AssureSize(required_size)"]
        CHECK["size_ >= required_size?"]
        ALLOC["Allocate buffer_ + 32 bytes"]
        ALIGN["Align to 32-byte boundary"]
        STORE["Store aligned pointer in buffer_32_"]
    end
    
    REQUEST --> CHECK
    CHECK -->|No| ALLOC
    CHECK -->|Yes| STORE
    ALLOC --> ALIGN
    ALIGN --> STORE
```

### Thread Safety

All public API functions use `ScopedLock` with the global Eight-bit Integer GEMM mutex to ensure thread-safe access to global state:

```cpp
ScopedLock sl(GlobalMutexes::EightBitIntGemm());
```

Sources: [eight_bit_int_gemm/eight_bit_int_gemm.cc:143-171](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:307]()

---

# Page: Core GEMM Interface

# Core GEMM Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/multi_thread_gemm.h](internal/multi_thread_gemm.h)
- [internal/single_thread_gemm.h](internal/single_thread_gemm.h)
- [public/gemmlowp.h](public/gemmlowp.h)

</details>



This document covers the main public interface for general matrix multiplication operations in gemmlowp. This interface provides the primary entry points for performing GEMM operations with various levels of customization and optimization control.

For specialized 8-bit integer operations, see [Eight-bit Integer GEMM](#7.1). For details about the underlying execution engines, see [GEMM Execution Engine](#3.1). For information about data structures used with this interface, see [Data Structures and Utilities](#7.3).

## Overview

The Core GEMM Interface is defined in [public/gemmlowp.h]() and provides three main function templates that serve different use cases:

- **`GemmWithOutputPipelinePC`** - Full-featured interface supporting per-channel quantization
- **`GemmWithOutputPipeline`** - Legacy interface with uniform quantization parameters  
- **`Gemm`** - Simplified interface using standard output processing

All functions use a common `GemmContext` for thread management and resource allocation, and internally dispatch to optimized implementations based on matrix dimensions and hardware capabilities.

## Public API Functions

### Function Hierarchy and Relationships

```mermaid
graph TD
    Gemm["Gemm<br/>Simplified Interface<br/>Lines 74-83"]
    GemmWithOutputPipeline["GemmWithOutputPipeline<br/>Legacy Interface<br/>Lines 53-66"]
    GemmWithOutputPipelinePC["GemmWithOutputPipelinePC<br/>Full Interface<br/>Lines 34-43"]
    
    MakeStandardOutputPipeline["MakeStandardOutputPipeline<br/>Standard Processing"]
    VectorDup["VectorDup<br/>Offset Vectors<br/>Lines 59-62"]
    DispatchGemmShape["DispatchGemmShape<br/>Internal Dispatcher<br/>Lines 41-42"]
    
    Gemm --> MakeStandardOutputPipeline
    Gemm --> GemmWithOutputPipeline
    GemmWithOutputPipeline --> VectorDup
    GemmWithOutputPipeline --> GemmWithOutputPipelinePC
    GemmWithOutputPipelinePC --> DispatchGemmShape
```

**Sources:** [public/gemmlowp.h:34-83]()

### GemmWithOutputPipelinePC - Full Interface

The most comprehensive interface supporting per-channel quantization with separate offset vectors for rows and columns:

```cpp
template <typename InputScalar, typename OutputScalar, typename BitDepthParams,
          MapOrder LhsOrder, MapOrder RhsOrder, MapOrder ResultOrder,
          typename LhsOffset, typename RhsOffset, typename OutputPipelineType,
          typename GemmContextType>
void GemmWithOutputPipelinePC(GemmContextType* context,
                              const MatrixMap<const InputScalar, LhsOrder>& lhs,
                              const MatrixMap<const InputScalar, RhsOrder>& rhs,
                              MatrixMap<OutputScalar, ResultOrder>* result,
                              const LhsOffset& lhs_offset,
                              const RhsOffset& rhs_offset,
                              const OutputPipelineType& output_pipeline)
```

**Key Features:**
- Per-channel quantization support via templated offset types
- Flexible output pipeline for post-processing
- Configurable matrix storage orders
- Direct dispatch to shape-optimized implementations

**Sources:** [public/gemmlowp.h:34-43]()

### GemmWithOutputPipeline - Legacy Interface

Simplified interface that converts scalar offsets to vector duplicates for backward compatibility:

```cpp
template <typename InputScalar, typename OutputScalar, typename BitDepthParams,
          MapOrder LhsOrder, MapOrder RhsOrder, MapOrder ResultOrder,
          typename OutputPipelineType, typename GemmContextType>
void GemmWithOutputPipeline(GemmContextType* context,
                            const MatrixMap<const InputScalar, LhsOrder>& lhs,
                            const MatrixMap<const InputScalar, RhsOrder>& rhs,
                            MatrixMap<OutputScalar, ResultOrder>* result,
                            int lhs_offset, int rhs_offset,
                            const OutputPipelineType& output_pipeline)
```

**Key Features:**
- Scalar offsets automatically converted to `VectorDup` objects
- Maintains compatibility with older code
- Same flexibility in output pipeline and matrix orders

**Sources:** [public/gemmlowp.h:53-66]()

### Gemm - Simplified Interface

The most straightforward interface using standard quantization parameters:

```cpp
template <typename Scalar, typename BitDepthParams, MapOrder LhsOrder,
          MapOrder RhsOrder, MapOrder ResultOrder, typename GemmContextType>
void Gemm(GemmContextType* context,
          const MatrixMap<const Scalar, LhsOrder>& lhs,
          const MatrixMap<const Scalar, RhsOrder>& rhs,
          MatrixMap<Scalar, ResultOrder>* result, int lhs_offset,
          int rhs_offset, int result_offset, int result_mult_int,
          int result_shift)
```

**Key Features:**
- Uses same scalar type for input and output
- Standard output pipeline with offset, multiplier, and shift
- Simplest parameter set for basic use cases

**Sources:** [public/gemmlowp.h:74-83]()

## Context Management

### GemmContext Class

The `GemmContext` class serves as the primary context for GEMM operations:

```cpp
class GemmContext : public MultiThreadGemmContext {};
```

This class inherits all functionality from `MultiThreadGemmContext`, providing:
- Thread pool management
- Memory allocation control
- Cache configuration settings
- Hardware detection and optimization selection

**Sources:** [public/gemmlowp.h:26]()

## Dispatch Mechanism

### API to Implementation Flow

```mermaid
graph TD
    subgraph "Public API Layer"
        API1["Gemm()"]
        API2["GemmWithOutputPipeline()"]
        API3["GemmWithOutputPipelinePC()"]
    end
    
    subgraph "Dispatch Layer"
        DispatchGemmShape["DispatchGemmShape<br/>Shape Analysis & Kernel Selection"]
        ShapeAnalysis["Shape Analysis<br/>Transpose Decision"]
        KernelSelection["Kernel Selection<br/>Platform Optimization"]
    end
    
    subgraph "Execution Layer"
        MultiThreadGemm["MultiThreadGemm<br/>Parallel Execution"]
        SingleThreadGemm["SingleThreadGemm<br/>Sequential Execution"]
    end
    
    subgraph "Processing Pipeline"
        Pack["Data Packing"]
        Compute["Compute Kernels"] 
        Unpack["Result Unpacking"]
        OutputPipeline["Output Processing"]
    end
    
    API1 --> API2
    API2 --> API3
    API3 --> DispatchGemmShape
    
    DispatchGemmShape --> ShapeAnalysis
    DispatchGemmShape --> KernelSelection
    
    ShapeAnalysis --> MultiThreadGemm
    ShapeAnalysis --> SingleThreadGemm
    
    MultiThreadGemm --> Pack
    SingleThreadGemm --> Pack
    Pack --> Compute
    Compute --> Unpack
    Unpack --> OutputPipeline
```

**Sources:** [public/gemmlowp.h:41-42](), [internal/dispatch_gemm_shape.h]()

### Template Parameter Resolution

The interface uses extensive templating to optimize performance:

| Template Parameter | Purpose | Common Values |
|-------------------|---------|---------------|
| `InputScalar` | Input matrix element type | `std::uint8_t`, `std::int8_t` |
| `OutputScalar` | Output matrix element type | `std::uint8_t`, `std::int32_t` |
| `BitDepthParams` | Quantization bit depths | `L8R8WithLhsNonzeroBitDepthParams` |
| `MapOrder` | Matrix storage order | `MapOrder::RowMajor`, `MapOrder::ColMajor` |
| `LhsOffset`/`RhsOffset` | Offset value types | `int`, `VectorMap`, `VectorDup` |
| `OutputPipelineType` | Post-processing pipeline | `StandardOutputPipeline` |
| `GemmContextType` | Execution context | `GemmContext` |

**Sources:** [public/gemmlowp.h:30-33](), [public/gemmlowp.h:50-52](), [public/gemmlowp.h:72-73]()

## Usage Patterns

### Standard GEMM Operation

The most common usage pattern employs the simplified `Gemm` function:

```cpp
GemmContext context;
// Matrix setup with MatrixMap objects
Gemm<std::uint8_t, L8R8WithLhsNonzeroBitDepthParams>(&context, lhs, rhs, &result, 
     lhs_offset, rhs_offset, result_offset, result_mult_int, result_shift);
```

### Advanced Output Processing

For custom post-processing, use `GemmWithOutputPipeline`:

```cpp
auto output_pipeline = std::make_tuple(
    quantization_stage, activation_stage, bias_addition_stage);
GemmWithOutputPipeline<std::uint8_t, std::uint8_t, BitDepthParams>(&context, 
                      lhs, rhs, &result, lhs_offset, rhs_offset, output_pipeline);
```

**Sources:** [public/gemmlowp.h:80-82](), [public/gemmlowp.h:57-58]()

## Code Entity Mapping

### Function Call Chain

```mermaid
graph LR
    subgraph "public/gemmlowp.h"
        Gemm_func["Gemm<br/>Line 74"]
        GemmWithOutputPipeline_func["GemmWithOutputPipeline<br/>Line 53"]
        GemmWithOutputPipelinePC_func["GemmWithOutputPipelinePC<br/>Line 34"]
        GemmContext_class["GemmContext<br/>Line 26"]
    end
    
    subgraph "internal/dispatch_gemm_shape.h"
        DispatchGemmShape_func["DispatchGemmShape"]
    end
    
    subgraph "internal/single_thread_gemm.h"
        SingleThreadGemm_func["SingleThreadGemm<br/>Line 66"]
        SingleThreadGemmContext_class["SingleThreadGemmContext<br/>Line 41"]
    end
    
    subgraph "internal/multi_thread_gemm.h"
        MultiThreadGemm_func["MultiThreadGemm<br/>Line 636"]
        MultiThreadGemmContext_class["MultiThreadGemmContext<br/>Line 566"]
    end
    
    Gemm_func --> GemmWithOutputPipeline_func
    GemmWithOutputPipeline_func --> GemmWithOutputPipelinePC_func
    GemmWithOutputPipelinePC_func --> DispatchGemmShape_func
    
    DispatchGemmShape_func --> SingleThreadGemm_func
    DispatchGemmShape_func --> MultiThreadGemm_func
    
    GemmContext_class -.-> MultiThreadGemmContext_class
    MultiThreadGemmContext_class -.-> SingleThreadGemmContext_class
```

**Sources:** [public/gemmlowp.h:26](), [public/gemmlowp.h:34](), [public/gemmlowp.h:53](), [public/gemmlowp.h:74](), [internal/single_thread_gemm.h:41](), [internal/single_thread_gemm.h:66](), [internal/multi_thread_gemm.h:566](), [internal/multi_thread_gemm.h:636]()

---

# Page: Data Structures and Utilities

# Data Structures and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/allocator.h](internal/allocator.h)
- [public/map.h](public/map.h)
- [test/test.h](test/test.h)
- [test/test_blocking_counter.cc](test/test_blocking_counter.cc)

</details>



This document covers the fundamental data structures and utility classes that form the public interface of gemmlowp. These components provide the primary mechanisms for users to interface with existing matrix data and manage memory efficiently during GEMM operations.

For information about the core GEMM execution interface, see [Core GEMM Interface](#7.2). For details about the specialized 8-bit integer API, see [Eight-bit Integer GEMM](#7.1).

## Purpose and Scope

The data structures and utilities in gemmlowp serve two primary functions:
- **Matrix and Vector Mapping**: Provide lightweight views over existing memory buffers without data ownership
- **Memory Management**: Offer efficient allocation strategies optimized for GEMM operations
- **Testing Infrastructure**: Supply additional data structures for validation and testing

## Core Matrix and Vector Data Structures

### MatrixMap: Non-owning Matrix Views

`MatrixMap` is the fundamental data structure for representing matrices in gemmlowp. It provides a view over existing memory buffers without taking ownership, making it efficient for interfacing with external data.

```mermaid
classDiagram
    class MatrixMap {
        +Scalar* data_
        +int rows_
        +int cols_
        +int stride_
        +MatrixMap(data, rows, cols)
        +MatrixMap(data, rows, cols, stride)
        +operator()(row, col) Scalar&
        +data(row, col) Scalar*
        +block(start_row, start_col, block_rows, block_cols) MatrixMap
        +rows() int
        +cols() int
        +stride() int
    }
    
    class MapOrder {
        <<enumeration>>
        ColMajor
        RowMajor
    }
    
    MatrixMap --> MapOrder : "template parameter tOrder"
    
    note for MatrixMap : "Template: MatrixMap<tScalar, tOrder>"
    note for MatrixMap : "Non-owning view of matrix data"
```

**Key Features:**
- **Template Parameters**: `tScalar` (data type) and `tOrder` (storage order)
- **Storage Orders**: `MapOrder::ColMajor` or `MapOrder::RowMajor`
- **Stride Support**: Flexible stride for working with sub-matrices
- **Block Operations**: Extract sub-matrix views via `block()` method

Sources: [public/map.h:31-77]()

### VectorMap and VectorDup: Vector Data Structures

Gemmlowp provides two vector data structures for different use cases:

```mermaid
classDiagram
    class VectorMap {
        +Scalar* data_
        +int size_
        +VectorMap(data, size)
        +operator()(index) Scalar&
        +data(index) Scalar*
        +block(start, len) VectorMap
        +size() int
    }
    
    class VectorDup {
        +Scalar data_
        +int size_
        +VectorDup(data, size)
        +operator()(index) Scalar&
        +block(start, len) VectorDup
        +size() int
    }
    
    class VectorShape {
        <<enumeration>>
        Col
        Row
    }
    
    VectorMap --> VectorShape : "template parameter tShape"
    VectorDup --> VectorShape : "template parameter tShape"
    
    note for VectorMap : "Non-owning view of vector data"
    note for VectorDup : "Duplicated value vector (all elements same)"
```

**VectorMap** provides a non-owning view of existing vector data, similar to `MatrixMap` but for one-dimensional arrays.

**VectorDup** represents vectors where all components have the same value, providing memory-efficient storage for uniform vectors commonly used in bias operations.

Sources: [public/map.h:83-138]()

## Data Structure Integration

The following diagram shows how these data structures integrate within gemmlowp's architecture:

```mermaid
graph TB
    subgraph "User Data Layer"
        EXTERNAL["External Memory Buffers"]
    end
    
    subgraph "Public Data Structures"
        MATRIXMAP["MatrixMap<Scalar, Order>"]
        VECTORMAP["VectorMap<Scalar, Shape>"] 
        VECTORDUP["VectorDup<Scalar, Shape>"]
    end
    
    subgraph "GEMM Engine Interface"
        GEMM_API["Gemm() Functions"]
        EBI_API["EightBitIntGemm()"]
    end
    
    subgraph "Internal Processing"
        PACK["PackLhs/PackRhs"]
        COMPUTE["Compute Engine"]
        UNPACK["UnpackResult"]
    end
    
    EXTERNAL --> MATRIXMAP
    EXTERNAL --> VECTORMAP
    EXTERNAL --> VECTORDUP
    
    MATRIXMAP --> GEMM_API
    VECTORMAP --> GEMM_API
    VECTORDUP --> GEMM_API
    
    MATRIXMAP --> EBI_API
    VECTORMAP --> EBI_API
    
    GEMM_API --> PACK
    EBI_API --> PACK
    
    PACK --> COMPUTE
    COMPUTE --> UNPACK
```

Sources: [public/map.h:31-138](), [public/gemmlowp.h]()

## Testing Infrastructure

### Matrix Class for Test Ownership

The testing framework provides a `Matrix` class that extends `MatrixMap` with data ownership capabilities:

| Feature | MatrixMap | Matrix (Test) |
|---------|-----------|---------------|
| Data Ownership | No | Yes |
| Memory Management | External | Internal (`std::vector`) |
| Primary Use Case | Production API | Testing |
| Inheritance | Base class | Extends `MatrixMap` |

```mermaid
classDiagram
    class MatrixMap {
        +Scalar* data_
        +int rows_, cols_, stride_
        +MatrixMap(data, rows, cols)
    }
    
    class Matrix {
        +std::vector~Scalar~ storage
        +Matrix()
        +Matrix(rows, cols)
        +Resize(rows, cols)
        +operator=(other) Matrix&
        +map() Map&
        +const_map() ConstMap
    }
    
    Matrix --|> MatrixMap : "inherits from"
    Matrix --> "std::vector" : "owns storage via"
    
    note for Matrix : "Test-only class with data ownership"
    note for MatrixMap : "Production class, non-owning"
```

Sources: [test/test.h:46-93]()

### Test Utility Functions

The testing framework provides several utility functions for matrix manipulation:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `MakeRandom<OperandRange>()` | Fill matrix with random values | `MatrixType* m` |
| `MakeConstant()` | Fill matrix with constant value | `MatrixType* m, Scalar val` |
| `MakeZero()` | Fill matrix with zeros | `MatrixType* m` |
| `RandomEngine()` | Get random number generator | Returns `std::mt19937&` |

Sources: [test/test.h:108-146]()

## Memory Management Utilities

### Allocator: Efficient Buffer Management

The `Allocator` class provides an optimized memory management system designed for gemmlowp's specific allocation patterns:

```mermaid
stateDiagram-v2
    [*] --> Unreserved : "Allocator()"
    
    Unreserved --> Reserving : "Reserve<T>(n)"
    Reserving --> Reserving : "Reserve<T>(n)"
    Reserving --> Committed : "Commit()"
    
    Committed --> Committed : "GetPointer<T>(handle)"
    Committed --> Unreserved : "Decommit()"
    
    Unreserved --> [*] : "~Allocator()"
    
    note right of Reserving : "Multiple Reserve() calls allowed"
    note right of Committed : "Storage allocated, pointers valid"
    note right of Unreserved : "Storage retained for reuse"
```

**Key Features:**
- **Pre-allocation Strategy**: All allocations must be reserved before committing
- **Persistent Storage**: Allocated memory is reused across commit cycles
- **Type Safety**: Handles include type information for validation
- **Alignment**: All allocations aligned to `kDefaultCacheLineSize`

**Core API:**

| Method | Purpose | State Requirement |
|--------|---------|------------------|
| `Reserve<T>(n)` | Reserve space for n elements of type T | Before commit |
| `Commit()` | Allocate all reserved blocks | After reserving |
| `GetPointer<T>(handle)` | Get pointer to allocated block | After commit |
| `Decommit()` | Free pointers, retain storage | After commit |

Sources: [internal/allocator.h:72-193]()

### Type System Integration

The allocator includes a type identification system for runtime type checking:

```mermaid
classDiagram
    class TypeId {
        <<enumeration>>
        Uint8
        Int8
        Uint16
        Int16
        Uint32
        Int32
    }
    
    class GetTypeIdImpl {
        <<template>>
        +Value TypeId
    }
    
    class Handle {
        +uint8_t index_
        +generation_t generation_
        +TypeId type_
    }
    
    GetTypeIdImpl --> TypeId : "provides"
    Handle --> TypeId : "stores"
    
    note for Handle : "Returned by Reserve(), used by GetPointer()"
    note for TypeId : "Runtime type identification"
```

Sources: [internal/allocator.h:46-70](), [internal/allocator.h:123-129]()

## Summary

The data structures and utilities in gemmlowp provide a clean separation between data ownership and data access:

- **`MatrixMap` and `VectorMap`**: Non-owning views for production use
- **`Matrix` (testing)**: Owning container for test scenarios  
- **`VectorDup`**: Memory-efficient uniform vectors
- **`Allocator`**: High-performance memory management
- **Type System**: Runtime type safety and validation

These components form the foundation for gemmlowp's efficient matrix operations while maintaining a simple and safe public interface.

Sources: [public/map.h](), [test/test.h](), [internal/allocator.h]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eight_bit_int_gemm/eight_bit_int_gemm.h](eight_bit_int_gemm/eight_bit_int_gemm.h)
- [internal/block_params.h](internal/block_params.h)
- [internal/common.h](internal/common.h)
- [internal/compute.h](internal/compute.h)
- [profiling/instrumentation.h](profiling/instrumentation.h)
- [profiling/profiler.h](profiling/profiler.h)
- [profiling/pthread_everywhere.h](profiling/pthread_everywhere.h)
- [test/benchmark.cc](test/benchmark.cc)
- [test/test.cc](test/test.cc)

</details>



This document covers the tools and frameworks available for testing, profiling, and developing with gemmlowp. It includes the comprehensive test suite for validating GEMM operations, profiling instrumentation for performance analysis, and benchmarking utilities for evaluating performance.

For information about the core GEMM APIs being tested, see [Public APIs](#7). For details about the underlying mathematical validation, see [Mathematical Foundation](#5).

## Testing Framework Architecture

The gemmlowp testing framework provides comprehensive validation of GEMM operations across different implementations, matrix layouts, and parameter combinations. The framework is built around wrapper classes that provide uniform interfaces to different GEMM implementations.

### Test Implementation Wrappers

```mermaid
graph TB
    subgraph "Test Wrapper System"
        TW["Test Wrapper Interface"]
        STW["SingleThreadGemmWrapper"]
        MTW["MultiThreadGemmWrapper"] 
        PGW["PublicGemmWrapper"]
        EBIW["EightBitIntGemmWrapper"]
        REF["ReferenceEightBitIntGemmWrapper"]
    end
    
    subgraph "GEMM Implementations Under Test"
        STG["SingleThreadGemm"]
        MTG["MultiThreadGemm"]
        PUB["public::Gemm"]
        EBI["eight_bit_int_gemm::EightBitIntGemm"]
        REFIMPL["ReferenceEightBitIntGemm"]
    end
    
    subgraph "Test Infrastructure"
        TEST["test_gemm()"]
        STATS["ResultStats"]
        BOUNDS["ResultStatsBounds"]
        VALID["GetResultStats()"]
    end
    
    TW --> STW
    TW --> MTW
    TW --> PGW
    TW --> EBIW
    TW --> REF
    
    STW --> STG
    MTW --> MTG
    PGW --> PUB
    EBIW --> EBI
    REF --> REFIMPL
    
    TEST --> TW
    TEST --> STATS
    STATS --> VALID
    VALID --> BOUNDS
```

The testing system uses several wrapper classes that implement a common interface for testing different GEMM implementations:

- `SingleThreadGemmWrapper` - Tests the single-threaded GEMM engine
- `MultiThreadGemmWrapper` - Tests the multi-threaded GEMM engine  
- `PublicGemmWrapper` - Tests the public API interface
- `EightBitIntGemmWrapper` - Tests the specialized 8-bit integer API
- `ReferenceEightBitIntGemmWrapper` - Provides reference implementation for validation

Sources: [test/test.cc:117-281]()

### Test Parameter Combinations

```mermaid
graph LR
    subgraph "Test Parameters"
        ORDER["Matrix Orders<br/>LhsOrder × RhsOrder × ResultOrder"]
        PARAMS["Offset Parameters<br/>lhs_offset, rhs_offset<br/>result_offset, result_mult_int"]
        SHIFT["Result Shift Values<br/>Adaptive Bisection Algorithm"]
    end
    
    subgraph "Test Scenarios"
        BASIC["Basic Cases<br/>WhatParamsToTest::All"]
        GENERIC["Generic Cases<br/>WhatParamsToTest::OnlyGenericCase"]
        RCC["RCC Layout<br/>WhatOrdersToTest::OnlyRCC"]
        ALL_ORDERS["All Layouts<br/>WhatOrdersToTest::All"]
    end
    
    ORDER --> BASIC
    ORDER --> GENERIC
    PARAMS --> BASIC
    SHIFT --> BASIC
    
    BASIC --> RCC
    BASIC --> ALL_ORDERS
    GENERIC --> RCC
```

The framework tests combinations of:
- **Matrix Orders**: All 8 combinations of `ColMajor`/`RowMajor` for LHS, RHS, and Result matrices
- **Offset Parameters**: Various offset, multiplier, and shift values for quantization
- **Shift Values**: Adaptive algorithm finds appropriate shift values to avoid excessive saturation

Sources: [test/test.cc:390-499](), [test/test.cc:501-534]()

### Result Validation System

The testing framework includes sophisticated statistical analysis to validate GEMM results:

```mermaid
graph TB
    subgraph "Statistical Analysis Pipeline"
        ACTUAL["Actual Results<br/>std::uint8_t* actual"]
        EXPECTED["Expected Results<br/>std::uint8_t* expected"]
        STATS["ResultStats<br/>count, med_val<br/>mean_signed_diff, med_signed_diff<br/>med_unsigned_diff, max_unsigned_diff"]
        BOUNDS["ResultStatsBounds<br/>Tolerance Thresholds"]
        VALID["CheckResultStatsBounds()"]
    end
    
    subgraph "Error Distribution Analysis"
        POT["count_diff_by_pot_slice[]<br/>Error buckets: 2^0, 2^1, ..., 2^8"]
        REPORT["ReportResultStats()"]
    end
    
    ACTUAL --> STATS
    EXPECTED --> STATS
    STATS --> VALID
    BOUNDS --> VALID
    STATS --> POT
    POT --> REPORT
```

The `ResultStats` class computes comprehensive statistics comparing actual vs expected results:
- **Central Tendencies**: Median values and mean differences
- **Error Metrics**: Signed and unsigned differences with median and maximum values  
- **Distribution Analysis**: Error counts binned by powers-of-two ranges

Sources: [test/test.cc:287-388]()

## Profiling and Instrumentation System

The profiling system provides lightweight, portable performance analysis using pseudo-stack sampling rather than traditional call-stack profiling.

### Profiling Architecture

```mermaid
graph TB
    subgraph "Instrumentation Layer"
        SPL["ScopedProfilingLabel<br/>RAII Profiling Labels"]
        REGTHREAD["RegisterCurrentThreadForProfiling()"]
        STACK["ProfilingStack<br/>labels[kMaxSize]<br/>size, lock"]
    end
    
    subgraph "Profiler Core"
        PROFTHREAD["ProfilerThread<br/>pthread_t"]
        PROFUNC["ProfilerThreadFunc()"]
        RECORD["RecordStack()"]
        SAMPLE["WaitOneProfilerTick()"]
    end
    
    subgraph "Data Analysis"
        STACKS["std::vector<ProfilingStack>"]
        TREEVIEW["ProfileTreeView"]
        NODE["Node<br/>children, label, weight"]
        PRINT["Print()"]
    end
    
    subgraph "Thread Management"
        THREADS["ThreadsUnderProfiling()<br/>std::set<ThreadInfo*>"]
        THREADINFO["ThreadInfo<br/>pthread_key_t key<br/>ProfilingStack stack"]
        MUTEX["GlobalMutexes::Profiler()"]
    end
    
    SPL --> STACK
    REGTHREAD --> THREADS
    STACK --> THREADINFO
    
    PROFTHREAD --> PROFUNC
    PROFUNC --> RECORD
    PROFUNC --> SAMPLE
    RECORD --> STACKS
    
    STACKS --> TREEVIEW
    TREEVIEW --> NODE
    NODE --> PRINT
    
    THREADS --> MUTEX
    THREADINFO --> MUTEX
```

### Profiling Label System

The profiling system uses `ScopedProfilingLabel` for RAII-based instrumentation:

```cpp
// Example usage pattern found throughout gemmlowp:
void SomeFunction() {
  ScopedProfilingLabel label("SomeFunction");
  // Function implementation
  // Label automatically removed when scope exits
}
```

When profiling is disabled (default), `ScopedProfilingLabel` compiles to zero overhead. When enabled, it maintains a pseudo-stack of string labels per thread.

Sources: [profiling/instrumentation.h:207-219](), [profiling/instrumentation.h:232-235]()

### Sampling Profiler Implementation

```mermaid
graph LR
    subgraph "Profiler Control Flow"
        START["StartProfiling()"]
        THREAD_CREATE["pthread_create()"]
        SAMPLE_LOOP["Sampling Loop"]
        FINISH["FinishProfiling()"]
        JOIN["pthread_join()"]
    end
    
    subgraph "Sample Collection"
        TICK["WaitOneProfilerTick()<br/>1ms interval (desktop)<br/>10ms interval (mobile)"]
        LOCK["ScopedLock"]
        COLLECT["Collect from all<br/>registered threads"]
        RECORD["RecordStack()"]
    end
    
    START --> THREAD_CREATE
    THREAD_CREATE --> SAMPLE_LOOP
    SAMPLE_LOOP --> TICK
    TICK --> LOCK
    LOCK --> COLLECT
    COLLECT --> RECORD
    RECORD --> SAMPLE_LOOP
    FINISH --> JOIN
```

The profiler runs in a separate thread, sampling all registered threads at regular intervals. It uses different sampling frequencies for different platforms to balance accuracy with overhead.

Sources: [profiling/profiler.h:323-346](), [profiling/profiler.h:259-275]()

## Benchmarking System

The benchmarking system provides systematic performance evaluation with realistic workloads and statistical analysis.

### Benchmark Architecture

```mermaid
graph TB
    subgraph "Benchmark Types"
        BASIC["benchmark()<br/>Standard sizes"]
        GOOGLENET["benchmark_googlenet()<br/>Real CNN workload"]
        SMALL["benchmark_small_model()<br/>Large batch sizes"]
    end
    
    subgraph "Matrix Pool System"
        POOL["Matrix Pool<br/>std::vector<LhsType> lhs<br/>std::vector<RhsType> rhs<br/>std::vector<ResultType> result"]
        WORKING_SET["min_working_set_size<br/>16MB minimum"]
        ROTATION["Pool Rotation<br/>Avoid cache effects"]
    end
    
    subgraph "Timing System"
        TIMING["time_for_gemms()"]
        ADAPTIVE["Adaptive Iteration Count"]
        MIN_TIME["min_accurate_duration<br/>0.1 seconds minimum"]
        GFLOPS["gflops_for_gemms()"]
    end
    
    BASIC --> POOL
    GOOGLENET --> POOL  
    SMALL --> POOL
    
    POOL --> WORKING_SET
    POOL --> ROTATION
    
    ROTATION --> TIMING
    TIMING --> ADAPTIVE
    ADAPTIVE --> MIN_TIME
    TIMING --> GFLOPS
```

### Performance Measurement Methodology

The benchmarking system uses several techniques to ensure accurate performance measurement:

1. **Matrix Pool**: Pre-allocates matrices larger than L2 cache to avoid allocation overhead during timing
2. **Adaptive Iteration**: Doubles iteration count until minimum duration is reached for statistical significance  
3. **Pool Rotation**: Cycles through different matrix instances to prevent unrealistic cache behavior
4. **Multiple Repetitions**: Records multiple runs and reports best performance to minimize noise

Sources: [test/benchmark.cc:70-136](), [test/benchmark.cc:138-148]()

### Benchmark Workloads

```mermaid
graph LR
    subgraph "Standard Benchmarks"
        SQUARE["Square Matrices<br/>10×10 to 1000×1000"]
        RECT["Rectangular Cases<br/>100×5000×100<br/>1×1000×1000"]
        THREADING["Threading Comparison<br/>Single vs Multi-thread"]
    end
    
    subgraph "Real Workloads"
        GN["GoogleNet GEMM Sizes<br/>12544×64×147<br/>3136×64×64<br/>...48 total operations"]
        SM["Small Model<br/>Large batch sizes<br/>29232×16×25"]
    end
    
    subgraph "Performance Metrics"
        LATENCY["Graph Latency<br/>min, max, mean<br/>trimmed mean, best mean"]
        GFLOPS["GFLOPS/second<br/>Peak throughput"]
    end
    
    SQUARE --> GFLOPS
    RECT --> GFLOPS
    THREADING --> GFLOPS
    
    GN --> LATENCY
    SM --> LATENCY
```

The system includes both synthetic benchmarks for basic performance characterization and real-world workloads extracted from production neural networks. GoogleNet workloads provide realistic GEMM size distributions from computer vision applications.

Sources: [test/benchmark.cc:279-313](), [test/benchmark.cc:315-335]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/test.cc](test/test.cc)

</details>



The Testing Framework provides comprehensive validation for all GEMM (General Matrix Multiply) operations in gemmlowp. It includes test harnesses for different implementation paths, statistical result validation, and specialized tests for quantization, multithreading, and output pipelines.

For information about the core GEMM execution engine being tested, see [GEMM Execution Engine](#3.1). For details about output pipeline functionality being validated, see [Output Pipeline](#4.4).

## Test Architecture Overview

The testing framework employs a wrapper-based architecture that provides uniform interfaces for testing different GEMM implementations while maintaining implementation-specific optimizations.

### Test Implementation Hierarchy

```mermaid
graph TB
    subgraph "Test Wrappers"
        STW["SingleThreadGemmWrapper&lt;Kernel, Scalar, BitDepthParams&gt;"]
        MTW["MultiThreadGemmWrapper&lt;Kernel, Scalar, BitDepthParams&gt;"]
        PGW["PublicGemmWrapper&lt;Scalar, BitDepthParams&gt;"]
        EBIGW["EightBitIntGemmWrapper&lt;Scalar, BitDepth&gt;"]
        REF["ReferenceEightBitIntGemmWrapper&lt;Scalar&gt;"]
    end
    
    subgraph "Core GEMM Implementations"
        STG["SingleThreadGemm"]
        MTG["MultiThreadGemm"]
        PUB["Public Gemm API"]
        EBIG["EightBitIntGemm"]
        REFIMPL["ReferenceEightBitIntGemm"]
    end
    
    subgraph "Validation"
        STATS["ResultStats"]
        BOUNDS["ResultStatsBounds"]
        CHECK["CheckResultStatsBounds"]
    end
    
    STW --> STG
    MTW --> MTG
    PGW --> PUB
    EBIGW --> EBIG
    REF --> REFIMPL
    
    STG --> STATS
    MTG --> STATS
    PUB --> STATS
    EBIG --> STATS
    
    STATS --> CHECK
    BOUNDS --> CHECK
    
    style STW fill:#f9f9f9
    style MTW fill:#f9f9f9
    style PGW fill:#f9f9f9
    style EBIGW fill:#f9f9f9
```

**Sources:** [test/test.cc:117-281]()

### Test Execution Flow

```mermaid
flowchart TD
    START["Test Execution"] --> GENERATE["Generate Test Matrices"]
    GENERATE --> WRAPPER["Execute via Test Wrapper"]
    WRAPPER --> REFERENCE["Execute via Reference Implementation"]
    REFERENCE --> COMPARE["Compare Results"]
    COMPARE --> STATS["Calculate ResultStats"]
    STATS --> VALIDATE["Validate Against Bounds"]
    VALIDATE --> REPORT["Report PASS/FAIL"]
    
    subgraph "Result Statistics"
        MEDIAN["Median Value"]
        MEANDIFF["Mean Signed Diff"]
        MEDDIFF["Median Signed Diff"]
        MAXDIFF["Max Unsigned Diff"]
        POTSLICE["Count by POT Slice"]
    end
    
    STATS --> MEDIAN
    STATS --> MEANDIFF
    STATS --> MEDDIFF
    STATS --> MAXDIFF
    STATS --> POTSLICE
```

**Sources:** [test/test.cc:400-489](), [test/test.cc:287-345]()

## Test Wrapper System

The framework uses template-based wrappers to provide a uniform testing interface across different GEMM implementations.

### Wrapper Interface

| Wrapper Class | Target Implementation | Context Type | Purpose |
|---------------|----------------------|--------------|---------|
| `SingleThreadGemmWrapper` | `SingleThreadGemm` | `SingleThreadGemmContext` | Test single-threaded execution |
| `MultiThreadGemmWrapper` | `MultiThreadGemm` | `MultiThreadGemmContext` | Test multi-threaded execution |
| `PublicGemmWrapper` | Public API | `GemmContext` | Test public interface |
| `EightBitIntGemmWrapper` | `EightBitIntGemm` | `void` | Test 8-bit integer API |
| `ReferenceEightBitIntGemmWrapper` | Reference implementation | N/A | Baseline validation |

**Sources:** [test/test.cc:117-281]()

### Wrapper Template Structure

Each wrapper implements a common interface:
- `Name()`: Returns descriptive name for test reporting
- `Gemm()`: Executes GEMM operation with specified parameters
- `BitDepthParams`: Typedef for bit depth configuration

The wrappers handle parameter translation between the test framework and the underlying implementations, including offset vector creation and output pipeline setup.

**Sources:** [test/test.cc:129-155](), [test/test.cc:169-196]()

## Result Validation System

### Statistical Analysis

The framework performs comprehensive statistical analysis of results to detect numerical differences and ensure accuracy within acceptable bounds.

```mermaid
graph TB
    subgraph "Input Data"
        ACTUAL["Actual Results"]
        EXPECTED["Expected Results"]
    end
    
    subgraph "Statistical Computation"
        SORT["Sort Values"]
        CALC["Calculate Statistics"]
    end
    
    subgraph "ResultStats Structure"
        COUNT["count: Total entries"]
        MEDVAL["med_val: Median result value"]
        MEANSIGN["mean_signed_diff: Average signed difference"]
        MEDSIGN["med_signed_diff: Median signed difference"]
        MEDUNSIGN["med_unsigned_diff: Median unsigned difference"]
        MAXUNSIGN["max_unsigned_diff: Maximum unsigned difference"]
        POTCOUNT["count_diff_by_pot_slice: Error distribution"]
    end
    
    subgraph "Validation"
        BOUNDS["ResultStatsBounds"]
        CHECK["CheckResultStatsBounds"]
        REPORT["ReportResultStats"]
    end
    
    ACTUAL --> SORT
    EXPECTED --> SORT
    SORT --> CALC
    CALC --> COUNT
    CALC --> MEDVAL
    CALC --> MEANSIGN
    CALC --> MEDSIGN
    CALC --> MEDUNSIGN
    CALC --> MAXUNSIGN
    CALC --> POTCOUNT
    
    COUNT --> CHECK
    MEANSIGN --> CHECK
    MEDSIGN --> CHECK
    MEDUNSIGN --> CHECK
    MAXUNSIGN --> CHECK
    
    BOUNDS --> CHECK
    CHECK --> REPORT
```

**Sources:** [test/test.cc:287-345](), [test/test.cc:347-388]()

### Tolerance and Error Distribution

The framework tracks error distribution across power-of-two ranges to identify systematic issues:
- No error: exact matches
- Error ranges: 1, 2-3, 4-7, 8-15, 16-31, 32-63, 64-127, 128-255
- Percentage reporting for each range

**Sources:** [test/test.cc:334-343](), [test/test.cc:381-387]()

## Test Categories

### Shift Value Optimization

The framework uses a bisection approach to find appropriate `result_shift` values that avoid excessive saturation while still exercising saturation code paths.

```mermaid
flowchart TD
    START["test_gemm_impl"] --> INITIAL["Initial shift range [0, 32]"]
    INITIAL --> COMPUTE["Compute median result"]
    COMPUTE --> CHECK_LOW{"Median < 32?"}
    CHECK_LOW -->|Yes| LOWER_MAX["Lower max shift"]
    CHECK_LOW -->|No| CHECK_HIGH{"Median > 224?"}
    CHECK_HIGH -->|Yes| RAISE_MIN["Raise min shift"]
    CHECK_HIGH -->|No| VALIDATE["Validate results"]
    LOWER_MAX --> RECURSE["Recurse with new range"]
    RAISE_MIN --> RECURSE
    RECURSE --> COMPUTE
    VALIDATE --> REPORT["Report PASS/FAIL"]
```

**Sources:** [test/test.cc:399-461]()

### Exhaustive Testing

The framework includes comprehensive test coverage across multiple dimensions:

| Test Dimension | Coverage |
|----------------|----------|
| Matrix sizes | 1x1 to 1024x1024, various aspect ratios |
| Storage orders | All combinations of LHS/RHS/Result orders |
| Offset values | Zero and non-zero offsets |
| Multipliers | Various scaling factors |
| Bit depths | A8B8, A5B7 configurations |

**Sources:** [test/test.cc:591-681](), [test/test.cc:1571-1605]()

### Specialized Test Functions

```mermaid
graph TB
    subgraph "Core Test Functions"
        TESTGEMM["test_gemm&lt;GemmWrapper&gt;"]
        TESTGEMV["test_gemv&lt;GemmWrapper&gt;"]
        TESTKERNEL["test_gemm_kernel&lt;Kernel&gt;"]
    end
    
    subgraph "Specialized Tests"
        SMALLDATA["TestWithSmallData"]
        REALDATA["TestWithRealData"]
        PERCHANNEL["TestWithSmallDataPerChannelQuantization"]
        MULTITHREAD["TestMultithreadedPerChannelQuantization"]
        OUTPUTSTAGES["TestOutputStages"]
    end
    
    subgraph "Test Parameters"
        WHATPARAMS["WhatParamsToTest"]
        WHATORDERS["WhatOrdersToTest"]
    end
    
    TESTGEMM --> SMALLDATA
    TESTGEMM --> REALDATA
    TESTGEMV --> PERCHANNEL
    TESTKERNEL --> MULTITHREAD
    
    WHATPARAMS --> TESTGEMM
    WHATORDERS --> TESTGEMM
    
    style SMALLDATA fill:#e1f5fe
    style REALDATA fill:#e1f5fe
    style PERCHANNEL fill:#e1f5fe
    style MULTITHREAD fill:#e1f5fe
```

**Sources:** [test/test.cc:1109-1165](), [test/test.cc:1170-1198](), [test/test.cc:733-796](), [test/test.cc:1009-1106]()

## Per-Channel Quantization Testing

The framework includes specialized tests for per-channel quantization, which uses different quantization parameters for each output channel.

### Per-Channel Test Structure

Per-channel quantization tests validate operations where offset and multiplier values vary per channel rather than being uniform across the entire result matrix.

**Key Components:**
- `OffsetColMap`: Column-wise offset vectors
- `OffsetRowMap`: Row-wise offset vectors  
- `GemmWithOutputPipelinePC`: Per-channel GEMM function
- Hand-calculated expected results for validation

**Sources:** [test/test.cc:733-796](), [test/test.cc:803-993]()

### Multithreaded Per-Channel Testing

The framework validates that per-channel quantization works correctly across multiple threads with proper synchronization:

- Tests matrices large enough to trigger multithreading (64+ rows)
- Validates correct indexing into per-channel parameters
- Ensures thread-safe access to quantization parameters

**Sources:** [test/test.cc:995-1106]()

## Output Pipeline Testing

The testing framework includes comprehensive validation of the output pipeline system, testing individual stages and stage combinations.

### Pipeline Stage Coverage

| Stage Type | Class | Purpose |
|------------|-------|---------|
| Quantization | `OutputStageQuantizeDownInt32ToUint8Scale` | Scale and shift int32 to uint8 range |
| Fixed-point Quantization | `OutputStageQuantizeDownInt32ByFixedPoint` | Fixed-point multiplier quantization |
| Scaling | `OutputStageScaleInt32ByFixedPointAndExponent` | Scale with exponent |
| Clamping | `OutputStageClamp` | Clamp values to specified range |
| Activation | `OutputStageTanh` | Apply tanh activation function |
| Bias Addition | `OutputStageBiasAddition` | Add bias vector |
| Type Conversion | `OutputStageSaturatingCastToUint8` | Cast with saturation |

**Sources:** [test/test.cc:1200-1567]()

### Pipeline Testing Flow

The output pipeline tests validate both individual stages and complex multi-stage pipelines by comparing against hand-calculated expected results for each transformation step.

**Sources:** [test/test.cc:1654-1664]()

## Test Data Sources

### Hand-Calculated Data

Small matrices with known results for basic validation:
- 4x3x2 matrix multiplication with explicit calculations
- Validates fundamental correctness before complex testing

**Sources:** [test/test.cc:1109-1165]()

### Real Neural Network Data

Captured matrices from actual neural network inference:
- Large matrices with realistic value distributions
- Tests performance and accuracy on production-like workloads
- Includes tolerance specifications for different bit depth settings

**Sources:** [test/test.cc:1170-1198]()

### Generated Test Data

Randomly generated matrices using `MakeRandom` with appropriate value ranges for each bit depth configuration:
- Systematic coverage of matrix sizes and configurations
- Controlled random seed for reproducible results

**Sources:** [test/test.cc:513-532]()

---

# Page: Profiling and Instrumentation

# Profiling and Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eight_bit_int_gemm/eight_bit_int_gemm.h](eight_bit_int_gemm/eight_bit_int_gemm.h)
- [profiling/instrumentation.h](profiling/instrumentation.h)
- [profiling/profiler.h](profiling/profiler.h)
- [profiling/pthread_everywhere.h](profiling/pthread_everywhere.h)

</details>



This document covers gemmlowp's lightweight sampling profiler and code instrumentation system. The profiling system enables performance analysis of GEMM operations by sampling pseudo-call stacks created through manual instrumentation. The system is designed to have zero overhead when profiling is disabled and minimal overhead when enabled.

For testing and benchmarking utilities, see [Testing Framework](#8.1) and [Benchmarking](#8.3).

## System Architecture

The profiling system is built on a two-tier architecture that separates always-available instrumentation from conditionally-compiled profiling functionality.

### Profiling System Overview

```mermaid
graph TB
    subgraph "Instrumentation Layer (Always Available)"
        SPL["ScopedProfilingLabel"]
        PS["ProfilingStack"]
        TI["ThreadInfo"]
        REG["RegisterCurrentThreadForProfiling()"]
    end
    
    subgraph "Profiler Layer (Conditional)"
        START["StartProfiling()"]
        FINISH["FinishProfiling()"]
        PTV["ProfileTreeView"]
        PTF["ProfilerThreadFunc()"]
    end
    
    subgraph "Threading Infrastructure"
        MUTEX["Mutex"]
        GM["GlobalMutexes"]
        PE["pthread_everywhere.h"]
    end
    
    subgraph "Compilation Control"
        MACRO["GEMMLOWP_PROFILING"]
        ENABLED["Profiling Enabled"]
        DISABLED["Profiling Disabled"]
    end
    
    SPL --> PS
    PS --> TI
    TI --> REG
    
    START --> PTF
    PTF --> PTV
    FINISH --> PTV
    
    SPL --> MUTEX
    PS --> MUTEX
    PTF --> GM
    
    MACRO --> ENABLED
    MACRO --> DISABLED
    ENABLED --> START
    DISABLED --> SPL
    
    MUTEX --> PE
```

Sources: [profiling/instrumentation.h:15-243](), [profiling/profiler.h:143-373]()

### Core Data Structures

```mermaid
classDiagram
    class ScopedProfilingLabel {
        -ProfilingStack* profiling_stack_
        +ScopedProfilingLabel(const char* label)
        +~ScopedProfilingLabel()
        +Update(const char* new_label)
    }
    
    class ProfilingStack {
        +const char* labels[kMaxSize]
        +size_t size
        +Mutex* lock
        +Push(const char* label)
        +Pop()
        +UpdateTop(const char* new_label)
    }
    
    class ThreadInfo {
        +pthread_key_t key
        +ProfilingStack stack
        +ThreadInfo()
        +ThreadExitCallback(void* ptr)
    }
    
    class ProfileTreeView {
        -Node root_
        +ProfileTreeView(vector~ProfilingStack~)
        +Print()
        -AddStack(ProfilingStack)
        -Sort()
    }
    
    class Mutex {
        -pthread_mutex_t m
        +Lock()
        +Unlock()
    }
    
    ScopedProfilingLabel --> ProfilingStack
    ProfilingStack --> Mutex
    ThreadInfo --> ProfilingStack
    ProfileTreeView --> ProfilingStack
```

Sources: [profiling/instrumentation.h:207-219](), [profiling/instrumentation.h:110-147](), [profiling/instrumentation.h:161-176](), [profiling/profiler.h:157-257]()

## Instrumentation Components

The instrumentation layer provides the foundation for collecting profiling data through manual code labeling. This layer is always compiled and has zero overhead when profiling is disabled.

### ScopedProfilingLabel

The `ScopedProfilingLabel` class is the primary instrumentation tool, implementing RAII (Resource Acquisition Is Initialization) pattern for automatic stack management:

```cpp
// When GEMMLOWP_PROFILING is enabled
class ScopedProfilingLabel {
  ProfilingStack* profiling_stack_;
public:
  explicit ScopedProfilingLabel(const char* label);
  ~ScopedProfilingLabel();
  void Update(const char* new_label);
};

// When GEMMLOWP_PROFILING is disabled
struct ScopedProfilingLabel {
  explicit ScopedProfilingLabel(const char*) {}
  void Update(const char*) {}
};
```

When profiling is enabled, the constructor pushes a label onto the thread-local profiling stack, and the destructor automatically pops it. When profiling is disabled, the class becomes an empty struct with zero runtime overhead.

Sources: [profiling/instrumentation.h:207-219](), [profiling/instrumentation.h:232-235]()

### ProfilingStack Structure

The `ProfilingStack` maintains a pseudo-call stack for each thread, storing pointers to literal string labels:

| Field | Type | Purpose |
|-------|------|---------|
| `labels` | `const char*[kMaxSize]` | Array of label pointers |
| `size` | `std::size_t` | Current stack depth |
| `lock` | `Mutex*` | Thread synchronization |
| `kMaxSize` | `static const std::size_t` | Maximum stack depth (30) |

The stack operations (`Push`, `Pop`, `UpdateTop`) are thread-safe and designed to be safe for concurrent sampling by the profiler thread.

Sources: [profiling/instrumentation.h:110-147]()

### Thread Registration

Each thread that participates in profiling must call `RegisterCurrentThreadForProfiling()` to initialize its thread-local profiling infrastructure:

```cpp
inline void RegisterCurrentThreadForProfiling() {
  ScopedLock sl(GlobalMutexes::Profiler());
  ThreadsUnderProfiling().insert(&ThreadLocalThreadInfo());
}
```

This function:
1. Acquires the global profiler mutex
2. Creates thread-local `ThreadInfo` if it doesn't exist
3. Registers the thread in the global set of threads under profiling

Sources: [profiling/instrumentation.h:222-225](), [profiling/instrumentation.h:178-199]()

## Profiler Components

The profiler layer implements the actual sampling and reporting functionality, only available when `GEMMLOWP_PROFILING` is defined.

### Sampling Strategy

The profiler uses a separate thread that periodically samples all registered threads:

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Profiler as "Profiler Thread"
    participant Worker as "Worker Threads"
    
    Main->>+Profiler: StartProfiling()
    Profiler->>Profiler: ProfilerThreadFunc()
    
    loop Every sampling interval
        Profiler->>Worker: RecordStack()
        Worker-->>Profiler: ProfilingStack copy
        Profiler->>Profiler: Store sample
    end
    
    Main->>Profiler: FinishProfiling()
    Profiler->>Profiler: Generate ProfileTreeView
    Profiler->>Main: Print results
    Profiler->>-Main: Thread termination
```

The sampling frequency varies by platform:
- ARM/AArch64: 10 milliseconds (reduced for mobile devices)
- Other platforms: 1 millisecond

Sources: [profiling/profiler.h:323-346](), [profiling/profiler.h:260-275]()

### ProfileTreeView

The `ProfileTreeView` class processes collected samples into a hierarchical tree structure for display:

```mermaid
graph TB
    subgraph "Sample Processing"
        SAMPLES["vector&lt;ProfilingStack&gt;"]
        ADDSTACK["AddStack()"]
        TREE["Tree Structure"]
    end
    
    subgraph "Tree Enhancement"
        ADDOTHER["AddOtherNodes()"]
        SORT["Sort()"]
        ENHANCED["Enhanced Tree"]
    end
    
    subgraph "Output Generation"
        PRINT["Print()"]
        STDOUT["Console Output"]
    end
    
    SAMPLES --> ADDSTACK
    ADDSTACK --> TREE
    TREE --> ADDOTHER
    ADDOTHER --> SORT
    SORT --> ENHANCED
    ENHANCED --> PRINT
    PRINT --> STDOUT
```

The tree view provides:
- Absolute percentages (not relative to parent)
- "other" nodes for unlabeled samples
- Hierarchical display with proper indentation
- Sorting by sample weight (most frequent first)

Sources: [profiling/profiler.h:157-257](), [profiling/profiler.h:241-256]()

## Threading and Synchronization

The profiling system uses a custom mutex implementation with cross-platform pthread compatibility.

### Mutex Implementation

```mermaid
classDiagram
    class Mutex {
        -pthread_mutex_t m
        +Mutex()
        +~Mutex()
        +Lock()
        +Unlock()
        -Mutex(const Mutex&) = delete
        -operator=(const Mutex&) = delete
    }
    
    class ScopedLock {
        -Mutex* _m
        +ScopedLock(Mutex* m)
        +~ScopedLock()
    }
    
    class GlobalMutexes {
        +static Profiler() Mutex*
        +static EightBitIntGemm() Mutex*
    }
    
    ScopedLock --> Mutex
    GlobalMutexes --> Mutex
```

The `GlobalMutexes` class provides static mutexes for:
- `Profiler()`: Protects profiler state and thread registration
- `EightBitIntGemm()`: Serializes eight-bit integer GEMM operations

Sources: [profiling/instrumentation.h:65-101](), [profiling/pthread_everywhere.h:21-77]()

### Cross-Platform Threading

The `pthread_everywhere.h` header provides pthread compatibility on non-Unix platforms by implementing a subset of pthread functionality on top of C++11 `<thread>`:

| pthread Function | C++11 Implementation |
|------------------|---------------------|
| `pthread_create` | `new std::thread` |
| `pthread_join` | `thread->join()` |
| `pthread_mutex_*` | `std::mutex` |
| `pthread_cond_*` | `std::condition_variable` |

Sources: [profiling/pthread_everywhere.h:25-75]()

## Usage Workflow

The typical profiling workflow involves compilation-time configuration, runtime registration, instrumentation, and execution control.

### Complete Profiling Workflow

```mermaid
flowchart TD
    START["Start Profiling Session"]
    
    COMPILE["#define GEMMLOWP_PROFILING"]
    INCLUDE["#include instrumentation.h"]
    
    REGISTER["RegisterCurrentThreadForProfiling()"]
    INSTRUMENT["Add ScopedProfilingLabel instances"]
    
    PROFILER_INCLUDE["#include profiler.h"]
    START_PROF["StartProfiling()"]
    
    EXECUTE["Execute instrumented code"]
    
    FINISH_PROF["FinishProfiling()"]
    RESULTS["Profile tree printed to stdout"]
    
    START --> COMPILE
    COMPILE --> INCLUDE
    INCLUDE --> REGISTER
    REGISTER --> INSTRUMENT
    INSTRUMENT --> PROFILER_INCLUDE
    PROFILER_INCLUDE --> START_PROF
    START_PROF --> EXECUTE
    EXECUTE --> FINISH_PROF
    FINISH_PROF --> RESULTS
    
    subgraph "Compilation Time"
        COMPILE
        INCLUDE
    end
    
    subgraph "Runtime Setup"
        REGISTER
        INSTRUMENT
        PROFILER_INCLUDE
    end
    
    subgraph "Profiling Execution"
        START_PROF
        EXECUTE
        FINISH_PROF
        RESULTS
    end
```

Sources: [profiling/profiler.h:67-108](), [profiling/profiler.h:349-369]()

### Integration with GEMM Operations

The profiling system integrates with gemmlowp's main execution paths through strategic placement of profiling labels and mutex usage:

```mermaid
graph LR
    subgraph "eight_bit_int_gemm API"
        EBI_ENTRY["EightBitIntGemm()"]
        EBI_MUTEX["GlobalMutexes::EightBitIntGemm()"]
    end
    
    subgraph "Core GEMM Operations"
        GEMM_OPS["Matrix operations"]
        PROFILING_LABELS["ScopedProfilingLabel instances"]
    end
    
    subgraph "Profiler Thread"
        SAMPLE["Sample collection"]
        PROFILER_MUTEX["GlobalMutexes::Profiler()"]
    end
    
    EBI_ENTRY --> EBI_MUTEX
    EBI_MUTEX --> GEMM_OPS
    GEMM_OPS --> PROFILING_LABELS
    
    PROFILING_LABELS -.->|"Samples"| SAMPLE
    SAMPLE --> PROFILER_MUTEX
```

The `EightBitIntGemm()` API uses `GlobalMutexes::EightBitIntGemm()` to ensure thread safety, while the profiler uses its own mutex to protect sampling operations.

Sources: [eight_bit_int_gemm/eight_bit_int_gemm.h:34-46](), [profiling/instrumentation.h:80-91]()

## Configuration and Compilation

The profiling system's behavior is controlled entirely through compile-time macros and conditional compilation.

### Compilation Modes

| Mode | `GEMMLOWP_PROFILING` | Available Components | Overhead |
|------|---------------------|---------------------|----------|
| Disabled | Undefined | `ScopedProfilingLabel` (empty), `RegisterCurrentThreadForProfiling()` (empty) | Zero |
| Enabled | Defined | Full profiling system, `profiler.h` interface | Minimal sampling overhead |

When profiling is disabled, instrumentation calls compile to empty inline functions, ensuring zero runtime overhead. When enabled, the full profiling infrastructure becomes available.

### Conditional Compilation Structure

```cpp
#ifdef GEMMLOWP_PROFILING
// Full profiling implementation
class ScopedProfilingLabel { /* actual implementation */ };
struct ProfilingStack { /* actual implementation */ };
inline void RegisterCurrentThreadForProfiling() { /* actual implementation */ }

#else  // not GEMMLOWP_PROFILING
// Zero-overhead stubs
struct ScopedProfilingLabel {
  explicit ScopedProfilingLabel(const char*) {}
  void Update(const char*) {}
};
inline void RegisterCurrentThreadForProfiling() {}

#endif
```

The `profiler.h` header requires `GEMMLOWP_PROFILING` to be defined and will produce a compilation error if included without profiling enabled.

Sources: [profiling/instrumentation.h:104-239](), [profiling/profiler.h:146-148]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/block_params.h](internal/block_params.h)
- [internal/common.h](internal/common.h)
- [internal/compute.h](internal/compute.h)
- [internal/kernel_msa.h](internal/kernel_msa.h)
- [internal/output_msa.h](internal/output_msa.h)
- [internal/pack_msa.h](internal/pack_msa.h)
- [internal/simd_wrappers_msa.h](internal/simd_wrappers_msa.h)
- [standalone/encode.py](standalone/encode.py)
- [standalone/neon-gemm-kernel-benchmark.cc](standalone/neon-gemm-kernel-benchmark.cc)
- [test/benchmark.cc](test/benchmark.cc)

</details>



This document covers gemmlowp's benchmarking infrastructure, which provides tools for measuring and evaluating GEMM performance across different workloads, threading configurations, and hardware platforms. The benchmarking system includes both comprehensive framework-level benchmarks and standalone kernel-specific performance tools.

For information about profiling and instrumentation during development, see [Profiling and Instrumentation](#8.2). For details on the testing framework used to validate correctness, see [Testing Framework](#8.1).

## Benchmarking Architecture

The gemmlowp benchmarking system consists of two main components: a comprehensive framework-level benchmark suite and standalone kernel benchmarking tools. These work together to provide performance analysis at different levels of the GEMM stack.

```mermaid
graph TB
    subgraph "Framework-Level Benchmarking"
        BenchAll["benchmark_all()"]
        BenchMulti["benchmark()"]
        BenchGoogle["benchmark_googlenet()"]
        BenchSmall["benchmark_small_model()"]
    end
    
    subgraph "Kernel-Level Benchmarking"
        StandaloneBench["standalone/neon-gemm-kernel-benchmark.cc"]
        KernelTest["Kernel Validation & Timing"]
    end
    
    subgraph "Core Measurement"
        TimeGemms["time_for_gemms()"]
        GflopsCalc["gflops_for_gemms()"]
        RealTime["real_time_in_seconds()"]
    end
    
    subgraph "Test Infrastructure"
        GemmContext["GemmContext"]
        TestData["Matrix Pool Management"]
        WorkingSet["Working Set Control"]
    end
    
    BenchAll --> BenchMulti
    BenchAll --> BenchGoogle
    BenchAll --> BenchSmall
    
    BenchMulti --> TimeGemms
    BenchGoogle --> TimeGemms
    BenchSmall --> TimeGemms
    
    TimeGemms --> GflopsCalc
    TimeGemms --> RealTime
    TimeGemms --> GemmContext
    TimeGemms --> TestData
    
    StandaloneBench --> KernelTest
    KernelTest --> RealTime
```

Sources: [test/benchmark.cc:1-371](), [standalone/neon-gemm-kernel-benchmark.cc:1-100]()

## Framework-Level Benchmarking

The main benchmarking framework in `test/benchmark.cc` provides comprehensive performance evaluation of the complete GEMM pipeline, including data packing, computation, and output processing.

### Benchmark Entry Points

```mermaid
graph LR
    Main["main()"] --> BenchAll["benchmark_all()"]
    
    BenchAll --> SmallModel["benchmark_small_model()"]
    BenchAll --> GoogleNet["benchmark_googlenet()"]
    BenchAll --> MultiThread["benchmark() (multi-threaded)"]
    BenchAll --> SingleThread["benchmark() (single-threaded)"]
    
    SmallModel --> BenchSizes["benchmark_gemm_sizes()"]
    GoogleNet --> BenchSizes
    MultiThread --> GflopsCalc["gflops_for_gemms()"]
    SingleThread --> GflopsCalc
    
    BenchSizes --> TimeGemms["time_for_gemms()"]
    GflopsCalc --> TimeGemms
```

The framework provides several benchmark configurations:

| Benchmark Function | Purpose | Workload Characteristics |
|-------------------|---------|-------------------------|
| `benchmark_small_model()` | Large batch, small model testing | High batch sizes: 29232x16x25, 7308x6x400, 203x3002x216 |
| `benchmark_googlenet()` | Typical CNN workload | GoogLeNet layer dimensions |
| `benchmark()` | General performance testing | Square matrices from 10x10x10 to 1000x1000x1000 |

Sources: [test/benchmark.cc:315-363](), [test/benchmark.cc:279-313](), [test/benchmark.cc:150-211]()

### Performance Measurement

The core measurement system uses adaptive timing to ensure accurate results across different workload sizes:

```mermaid
graph TB
    Start["time_for_gemms()"] --> Pool["Create Matrix Pool"]
    Pool --> SetupIters["iters_at_a_time = 1"]
    
    SetupIters --> TimingLoop["Timing Loop"]
    TimingLoop --> StartTime["starttime = real_time_in_seconds()"]
    StartTime --> RunGemms["Run GEMM iterations"]
    RunGemms --> EndTime["endtime = real_time_in_seconds()"]
    
    EndTime --> CheckDuration{"timing >= min_accurate_duration?"}
    CheckDuration -->|No| DoubleIters["iters_at_a_time *= 2"]
    DoubleIters --> TimingLoop
    CheckDuration -->|Yes| CalcPerIter["time_per_iter = timing / iters_at_a_time"]
    
    CalcPerIter --> Return["Return time_per_iter"]
```

The system maintains a working set larger than L2 cache to avoid unrealistic cache behavior:

```cpp
// From test/benchmark.cc:85-86
const std::size_t pool_size = 1 + min_working_set_size / combined_gemm_sizes;
const std::size_t min_working_set_size = 16 * 1024 * 1024;
```

Sources: [test/benchmark.cc:71-136](), [test/benchmark.cc:55-56]()

## Standalone Kernel Benchmarking

The standalone kernel benchmark provides direct performance measurement of individual GEMM kernels without the overhead of the full framework. This tool is particularly useful for kernel development and optimization.

### Supported Kernel Types

```mermaid
graph TB
    StandaloneBench["neon-gemm-kernel-benchmark.cc"]
    
    StandaloneBench --> Uint8Kernel["NEON_32bit_GEMM_Uint8Operands_Uint32Accumulators"]
    StandaloneBench --> Uint8NoExpand["NEON_32bit_GEMM_Uint8Operands_Uint32Accumulators_noexpand"]
    StandaloneBench --> Int8Kernel["NEON_32bit_GEMM_Int8Operands_AccumTwoWithin16Bits"]
    StandaloneBench --> Int32Kernel["NEON_32bit_GEMM_Int32_WithScalar"]
    StandaloneBench --> FloatKernel["NEON_32bit_GEMM_Float32_MLA_WithVectorDuplicatingScalar"]
    
    Uint8Kernel --> Format1["KernelFormat<br/>4x2 cells, 3x1 layout"]
    Uint8NoExpand --> Format2["KernelFormat<br/>3x8 cells, 1x1 layout"]
    Int8Kernel --> Format3["KernelFormat<br/>4x16 cells, 1x1 layout"]
```

Each kernel defines its own `KernelFormat` and implements a `Run()` method for direct performance testing:

- **Uint8 Kernels**: Standard 8-bit unsigned integer operations with 32-bit accumulators
- **Int8 Kernels**: Signed 8-bit operations with special handling for -128 values  
- **Int32/Float32 Kernels**: Experimental kernels for comparison studies

Sources: [standalone/neon-gemm-kernel-benchmark.cc:326-508](), [standalone/neon-gemm-kernel-benchmark.cc:515-624](), [standalone/neon-gemm-kernel-benchmark.cc:633-874]()

### Platform and Build Support

The standalone benchmark is designed for cross-platform kernel testing:

```mermaid
graph LR
    Build["Build Commands"] --> ARM32["ARM 32-bit Android"]
    Build --> ARM64["ARM 64-bit Android"]
    Build --> TaskSet["CPU Core Selection"]
    
    ARM32 --> Compiler1["arm-linux-androideabi-clang++"]
    ARM64 --> Compiler2["aarch64-linux-android-clang++"]
    TaskSet --> BigLittle["big.LITTLE Core Targeting"]
    
    BigLittle --> BigCores["taskset 30 (big cores)"]
    BigLittle --> LittleCores["taskset 0f (little cores)"]
```

The tool supports precise core targeting for big.LITTLE architectures:
- Nexus 5X: big cores (`taskset 30`), little cores (`taskset 0f`)
- Pixel XL: big cores (`taskset 0c`), little cores (`taskset 03`)

Sources: [standalone/neon-gemm-kernel-benchmark.cc:30-56]()

## Benchmark Workloads

### Real-World Model Workloads

The benchmark suite includes workloads derived from actual neural network models to ensure realistic performance evaluation:

```mermaid
graph TB
    subgraph "GoogleNet Workload"
        GoogleNet["GoogLeNet Layer Sizes"]
        GoogleNet --> Conv1["12544x64x147 (conv1)"]
        GoogleNet --> Conv2["3136x64x64 (conv2)"]
        GoogleNet --> Inception["784x128x256 (inception layers)"]
        GoogleNet --> FC["1x1024x2048 (fully connected)"]
    end
    
    subgraph "Small Model Workload"
        SmallModel["Large Batch Sizes"]
        SmallModel --> Batch1["29232x16x25"]
        SmallModel --> Batch2["7308x6x400"] 
        SmallModel --> Batch3["203x3002x216"]
    end
    
    subgraph "Synthetic Workload"
        Synthetic["Square Matrix Progression"]
        Synthetic --> Small["10x10x10 to 60x60x60"]
        Synthetic --> Medium["100x100x100"]
        Synthetic --> Large["1000x1000x1000"]
    end
```

The GoogleNet workload contains 48 different GEMM operations representing the full range of layer types in a production CNN model.

Sources: [test/benchmark.cc:281-302](), [test/benchmark.cc:317-331](), [test/benchmark.cc:154-167]()

### Performance Metrics and Analysis

The benchmarking system provides comprehensive performance analysis with statistical measures:

```mermaid
graph LR
    Measurements["Raw Timing Data"] --> Sort["Sort by Latency"]
    Sort --> Stats["Statistical Analysis"]
    
    Stats --> Best["Best (minimum)"]
    Stats --> Worst["Worst (maximum)"]
    Stats --> Mean["Overall Mean"]
    Stats --> TrimmedMean["25% Trimmed Mean"]
    Stats --> BestMean["Mean of 10% Best"]
    
    Stats --> GFLOPS["Convert to GFLOPS"]
    GFLOPS --> Display["Performance Report"]
```

For extended benchmark runs, the system calculates multiple statistical measures to account for system noise and provide robust performance characterization:

```cpp
// Performance calculation from test/benchmark.cc:144-147
double ops = 0;
for (auto gemm : gemms) {
  ops += 2.0 * gemm.rows * gemm.depth * gemm.cols;
}
return 1e-9 * ops / time_per_iter;
```

Sources: [test/benchmark.cc:214-277](), [test/benchmark.cc:139-148]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/platform.h](internal/platform.h)
- [meta/generators/neon_emitter.py](meta/generators/neon_emitter.py)
- [meta/generators/neon_emitter_64.py](meta/generators/neon_emitter_64.py)
- [meta/generators/streams_common.py](meta/generators/streams_common.py)
- [meta/multi_thread_common.h](meta/multi_thread_common.h)
- [meta/single_thread_gemm.h](meta/single_thread_gemm.h)
- [meta/transform_kernels_arm_64.h](meta/transform_kernels_arm_64.h)

</details>



This document covers advanced features of gemmlowp including code generation, meta-programming techniques, and platform-specific optimizations. These topics are primarily relevant for developers extending gemmlowp's functionality, adding new platform support, or understanding the internal architecture that enables high-performance low-precision matrix multiplication.

For basic usage of gemmlowp's public APIs, see [Core GEMM Interface](#7.2). For information about the core execution engine, see [GEMM Execution Engine](#3.1).

## Assembly Code Generation

Gemmlowp employs a sophisticated Python-based code generation system to produce optimized assembly kernels for different architectures. This system generates both ARM/NEON assembly code and provides infrastructure for creating efficient SIMD implementations.

### Code Generation Pipeline

The assembly generation system follows a structured pipeline from high-level specifications to optimized assembly code:

```mermaid
flowchart TD
    subgraph "Input Specifications"
        STREAM_SPEC["Stream Specifications<br/>lanes_count, pack_size, leftovers"]
        KERNEL_SPEC["Kernel Specifications<br/>m, n, k dimensions"]
    end
    
    subgraph "Python Code Generators"
        NEON32["NeonEmitter<br/>32-bit ARM/NEON<br/>meta/generators/neon_emitter.py"]
        NEON64["NeonEmitter64<br/>64-bit ARM/NEON<br/>meta/generators/neon_emitter_64.py"]
        STREAMS["StreamGenerator<br/>Data Layout Optimizations<br/>meta/generators/streams_common.py"]
    end
    
    subgraph "Generated Assembly"
        ASM32["32-bit NEON Assembly<br/>Register allocation<br/>Instruction scheduling"]
        ASM64["64-bit NEON Assembly<br/>Advanced SIMD operations<br/>Post-increment addressing"]
        STREAMS_ASM["Stream Packing Code<br/>RowMajorWithSum<br/>ColumnMajorWithSum"]
    end
    
    subgraph "Integration"
        HEADERS["Generated Headers<br/>Template specializations<br/>Inline assembly blocks"]
        KERNELS["Optimized Kernels<br/>Transform1DKernel<br/>Platform-specific variants"]
    end
    
    STREAM_SPEC --> STREAMS
    KERNEL_SPEC --> NEON32
    KERNEL_SPEC --> NEON64
    
    NEON32 --> ASM32
    NEON64 --> ASM64
    STREAMS --> STREAMS_ASM
    
    ASM32 --> HEADERS
    ASM64 --> HEADERS
    STREAMS_ASM --> HEADERS
    
    HEADERS --> KERNELS
```

**Sources:** [meta/generators/neon_emitter.py:1-842](), [meta/generators/neon_emitter_64.py:1-1370](), [meta/generators/streams_common.py:1-305]()

### ARM/NEON Assembly Emitters

The `NeonEmitter` and `NeonEmitter64` classes provide comprehensive support for generating ARM assembly with NEON SIMD instructions:

#### 32-bit NEON Emitter

The `NeonEmitter` class in [meta/generators/neon_emitter.py:175-842]() provides:

| Feature | Description | Example Methods |
|---------|-------------|----------------|
| Register Management | Automatic allocation of double/quad registers | `DoubleRegister()`, `QuadRegister()` |
| SIMD Operations | Vector arithmetic and manipulation | `EmitVAdd()`, `EmitVMul()`, `EmitVMovl()` |
| Memory Operations | Load/store with various addressing modes | `EmitVLoad()`, `EmitVStore()`, `EmitPld()` |
| Parameter Mapping | C variable to assembly register mapping | `MapParameter()`, `MapOutputParameter()` |

#### 64-bit NEON Emitter

The `NeonEmitter64` class in [meta/generators/neon_emitter_64.py:411-1370]() extends functionality for AArch64:

- **Advanced Type System**: Support for typed vector operations with automatic type checking
- **Post-increment Addressing**: Efficient memory access patterns for streaming data
- **Register Aliasing**: Flexible register casting between different bit widths

```mermaid
graph TD
    subgraph "Register Allocation System"
        REG_POOL["_NeonRegisters64Bit<br/>Register Pool Manager"]
        VECTOR["Vector Registers<br/>v0-v31 (128-bit)"]
        GENERAL["General Registers<br/>x0-x29 (64-bit)"]
        MAPPED["Mapped Parameters<br/>C variables → registers"]
    end
    
    subgraph "Code Generation"
        EMIT_OP["Instruction Emission<br/>EmitOp1(), EmitOp2(), EmitOp3()"]
        EMIT_SIMD["SIMD Instructions<br/>EmitVAdd(), EmitVMul(), EmitVLoad()"]
        EMIT_MEM["Memory Operations<br/>Load/Store with alignment"]
    end
    
    subgraph "Output Assembly"
        INLINE_ASM["Inline Assembly Blocks<br/>GCC extended assembly"]
        CONSTRAINTS["Register Constraints<br/>Input/output mappings"]
        CLOBBERS["Clobber Lists<br/>Modified registers"]
    end
    
    REG_POOL --> VECTOR
    REG_POOL --> GENERAL
    REG_POOL --> MAPPED
    
    VECTOR --> EMIT_SIMD
    GENERAL --> EMIT_OP
    MAPPED --> CONSTRAINTS
    
    EMIT_OP --> INLINE_ASM
    EMIT_SIMD --> INLINE_ASM
    EMIT_MEM --> INLINE_ASM
    
    CONSTRAINTS --> CLOBBERS
```

**Sources:** [meta/generators/neon_emitter_64.py:330-409](), [meta/generators/neon_emitter_64.py:411-503]()

### Stream Generation System

The stream generation system in [meta/generators/streams_common.py:1-305]() produces optimized data packing code for different memory layouts:

#### Generated Stream Types

| Stream Type | Purpose | Key Features |
|-------------|---------|-------------|
| `RowMajorWithSum` | Row-major data packing with accumulation | Horizontal lane aggregation, stride handling |
| `ColumnMajorWithSum` | Column-major data packing with accumulation | Vertical transposition, cache-friendly access |

The generators create specialized versions for different lane counts and leftover handling patterns.

**Sources:** [meta/generators/streams_common.py:141-203](), [meta/generators/streams_common.py:230-291]()

## Platform Abstraction

Gemmlowp provides a comprehensive platform abstraction layer that ensures consistent behavior across different operating systems and hardware architectures while enabling platform-specific optimizations.

### Cross-Platform Utilities

The platform abstraction layer in [internal/platform.h:15-117]() provides unified interfaces for:

```mermaid
graph LR
    subgraph "Platform APIs"
        MEM["Memory Management<br/>aligned_alloc()<br/>aligned_free()"]
        THREAD["Hardware Concurrency<br/>GetHardwareConcurrency()"]
        TIME["Timing Functions<br/>real_time_in_seconds()"]
    end
    
    subgraph "Windows Implementation"
        WIN_MEM["_aligned_malloc()<br/>_aligned_free()"]
        WIN_SYS["GetSystemInfo()<br/>dwNumberOfProcessors"]
        WIN_TIME["GetSystemTimeAsFileTime()"]
    end
    
    subgraph "POSIX Implementation"
        POSIX_MEM["posix_memalign()<br/>memalign() (Android)"]
        POSIX_SYS["sysconf(_SC_NPROCESSORS_CONF)"]
        POSIX_TIME["clock_gettime(CLOCK_REALTIME)<br/>gettimeofday() (macOS)"]
    end
    
    MEM --> WIN_MEM
    MEM --> POSIX_MEM
    THREAD --> WIN_SYS  
    THREAD --> POSIX_SYS
    TIME --> WIN_TIME
    TIME --> POSIX_TIME
```

**Sources:** [internal/platform.h:56-115]()

#### Memory Management

The platform layer provides aligned memory allocation with fallbacks for different systems:

- **Modern Systems**: Uses `posix_memalign()` for POSIX compliance
- **Android Compatibility**: Falls back to `memalign()` for older Android API levels
- **Windows**: Uses `_aligned_malloc()` and `_aligned_free()`

Special handling is provided for Android x86 devices where `posix_memalign` may be missing [internal/platform.h:33-47]().

#### Hardware Detection

The `GetHardwareConcurrency()` function provides cross-platform CPU core detection:

- **Automatic Detection**: Returns actual hardware thread count when `max_threads` is 0
- **Manual Override**: Respects user-specified thread limits
- **Platform-Specific**: Uses Windows `GetSystemInfo()` or POSIX `sysconf()`

**Sources:** [internal/platform.h:63-99]()

### Meta-Programming Infrastructure

Gemmlowp extensively uses C++ template meta-programming to provide compile-time optimizations and type safety.

#### Template-Based Execution

The meta-GEMM system in [meta/single_thread_gemm.h:15-688]() demonstrates advanced template techniques:

```mermaid
graph TD
    subgraph "Template Dispatch System"
        DISPATCH["Dispatch3DStage1<br/>Runtime → Compile-time<br/>Dimension resolution"]
        STAGE1["Stage 1: M dimension<br/>Dispatch3DStage1"]
        STAGE2["Stage 2: N dimension<br/>Dispatch3DStage2"] 
        STAGE3["Stage 3: K dimension<br/>Dispatch3DStage3"]
    end
    
    subgraph "Execution Strategies"
        PACK_RHS["GemmExecutorPackRHS<br/>Right-hand side packing<br/>Cache-friendly RHS chunks"]
        PACK_LHS["GemmExecutorPackLHS<br/>Left-hand side packing<br/>Cache-friendly LHS chunks"]
        CACHE_RHS["GemmExecutorPackRHSCacheFriendly<br/>Dynamic cache optimization"]
        CACHE_LHS["GemmExecutorPackLHSCacheFriendly<br/>Dynamic cache optimization"]
    end
    
    subgraph "Kernel Instantiation"
        KERNEL_FF["KernelFF<br/>Full × Full tiles"]
        KERNEL_FL["KernelFL<br/>Full × Leftover tiles"]
        KERNEL_LF["KernelLF<br/>Leftover × Full tiles"]
        KERNEL_LL["KernelLL<br/>Leftover × Leftover tiles"]
    end
    
    DISPATCH --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    
    STAGE3 --> PACK_RHS
    STAGE3 --> PACK_LHS
    PACK_RHS --> CACHE_RHS
    PACK_LHS --> CACHE_LHS
    
    CACHE_RHS --> KERNEL_FF
    CACHE_RHS --> KERNEL_FL
    CACHE_LHS --> KERNEL_LF
    CACHE_LHS --> KERNEL_LL
```

**Sources:** [meta/single_thread_gemm.h:631-683](), [meta/single_thread_gemm.h:28-215]()

#### Multi-Threading Abstractions

The multi-threading infrastructure in [meta/multi_thread_common.h:20-56]() provides:

- **Hardware Detection**: `ResolveMaxThreads()` for automatic thread count detection
- **Context Management**: `SimpleContext` template for worker pool abstraction
- **Cross-Platform Threading**: Unified interface over different threading models

**Sources:** [meta/multi_thread_common.h:23-51]()

### Generated Kernel Specializations

The code generation system produces highly optimized kernel specializations, as seen in [meta/transform_kernels_arm_64.h:26-103](). These kernels demonstrate:

#### Inline Assembly Integration

Generated kernels integrate seamlessly with C++ through inline assembly:

```cpp
template <>
inline void Transform1DKernel<int32_t, uint8_t, Requantize, 16, 0>::Transform(
    const int32_t* input, const Requantize& params, uint8_t* output)
```

Each specialization handles specific leftover counts (0-15 elements) with optimized assembly sequences tailored to the exact requirements.

#### Register Usage Optimization

The generated code demonstrates sophisticated register allocation:

- **Parameter Registers**: Efficient mapping of C++ parameters to ARM registers
- **Vector Register Management**: Optimal use of NEON vector registers `v0-v9`
- **Memory Prefetching**: Strategic use of `prfm` instructions for cache optimization

**Sources:** [meta/transform_kernels_arm_64.h:37-102]()

The advanced topics in gemmlowp showcase a mature system that balances performance, portability, and maintainability through careful abstraction and code generation techniques. This infrastructure enables gemmlowp to achieve high performance across diverse hardware platforms while maintaining a clean, extensible codebase.

---

# Page: Assembly Code Generation

# Assembly Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta/generators/neon_emitter.py](meta/generators/neon_emitter.py)
- [meta/generators/neon_emitter_64.py](meta/generators/neon_emitter_64.py)
- [meta/generators/streams_common.py](meta/generators/streams_common.py)
- [meta/single_thread_gemm.h](meta/single_thread_gemm.h)
- [meta/transform_kernels_arm_64.h](meta/transform_kernels_arm_64.h)

</details>



This document covers the Python-based code generation tools that produce optimized ARM/NEON assembly kernels for gemmlowp. These tools provide a structured approach to generating inline assembly code with automatic register management and instruction emission.

For information about the actual kernel implementations and architecture-specific optimizations, see [ARM NEON Optimizations](#6.2). For details about the meta-programming framework that uses these generators, see [Advanced Topics](#9).

## Architecture Overview

The assembly code generation system consists of Python modules that emit C++ inline assembly code for ARM/NEON processors. The system supports both 32-bit and 64-bit ARM architectures and provides high-level abstractions for register management, instruction emission, and code organization.

**Core Code Generation Flow**

```mermaid
flowchart TD
    PY["Python Generators"] --> EMI["NeonEmitter Classes"]
    EMI --> REG["Register Management"]
    EMI --> INST["Instruction Emission"]
    REG --> ASM["Inline Assembly Output"]
    INST --> ASM
    ASM --> CPP["C++ Template Specializations"]
    
    PY --> STREAM["Stream Generators"]
    STREAM --> PACK["Data Packing Routines"]
    PACK --> ASM
    
    subgraph "Target Architectures"
        ARM32["32-bit ARM/NEON"]
        ARM64["64-bit ARM/NEON"]
    end
    
    ASM --> ARM32
    ASM --> ARM64
```

**Sources:** [meta/generators/neon_emitter.py:1-842](), [meta/generators/neon_emitter_64.py:1-1310](), [meta/generators/streams_common.py:1-305]()

## NEON Assembly Emitters

The system provides two main emitter classes for generating ARM/NEON assembly code, each tailored to specific architecture requirements.

### 32-bit ARM Emitter (`NeonEmitter`)

The `NeonEmitter` class generates inline assembly for 32-bit ARM processors with NEON SIMD extensions. It provides methods for emitting ARM assembly instructions with proper register allocation and constraint management.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `NeonEmitter` | Main 32-bit assembly emitter | `EmitVAdd`, `EmitVMul`, `EmitVLoad`, `EmitVStore` |
| `_NeonRegisters32Bit` | Register allocation tracking | `QuadRegister`, `DoubleRegister`, `GeneralRegister` |
| Parameter mapping | C variable to register mapping | `MapParameter`, `MapOutputParameter` |

```mermaid
graph TB
    NE["NeonEmitter"] --> REG32["_NeonRegisters32Bit"]
    NE --> INST["Instruction Methods"]
    
    REG32 --> QUAD["QuadRegister (q0-q15)"]
    REG32 --> DOUBLE["DoubleRegister (d0-d31)"]
    REG32 --> GEN["GeneralRegister (r0-r15)"]
    
    INST --> ARITH["Arithmetic: EmitVAdd, EmitVMul"]
    INST --> MEM["Memory: EmitVLoad, EmitVStore"]
    INST --> CTRL["Control: EmitBneBack, EmitBeqFront"]
    
    REG32 --> PARAM["Parameter Mapping"]
    PARAM --> INPUT["MapParameter (input constraints)"]
    PARAM --> OUTPUT["MapOutputParameter (output constraints)"]
```

**Sources:** [meta/generators/neon_emitter.py:175-842](), [meta/generators/neon_emitter.py:81-174]()

### 64-bit ARM Emitter (`NeonEmitter64`)

The `NeonEmitter64` class targets 64-bit ARM processors (AArch64) with advanced NEON capabilities. It uses the newer instruction set and register naming conventions.

Key differences from 32-bit version:
- Uses `x`/`w` registers instead of `r` registers for general purpose
- Uses `v` registers for NEON instead of `q`/`d` naming
- Supports advanced AArch64 instructions like `uxtl`, `sxtl`, `sqxtun`

```mermaid
graph TB
    NE64["NeonEmitter64"] --> REG64["_NeonRegisters64Bit"]
    NE64 --> INST64["AArch64 Instructions"]
    
    REG64 --> VEC["Vector Registers (v0-v31)"]
    REG64 --> GEN64["General Registers (x0-x29, w0-w29)"]
    
    INST64 --> EXT["Extension: EmitVMovl, EmitVMovl2"]
    INST64 --> SAT["Saturation: EmitVQmovn, EmitVQmovun"]
    INST64 --> PERM["Permutation: EmitVUzp1, EmitVTrn1"]
    
    VEC --> BITS128["128-bit (QuadRegister)"]
    VEC --> BITS64["64-bit (DoubleRegister)"]
```

**Sources:** [meta/generators/neon_emitter_64.py:411-1310](), [meta/generators/neon_emitter_64.py:330-410]()

## Register Management System

Both emitters include sophisticated register allocation and tracking systems that manage register usage throughout code generation, preventing conflicts and ensuring proper constraints for inline assembly.

### Register Allocation Classes

| Class | Architecture | Register Types | Allocation Strategy |
|-------|-------------|---------------|-------------------|
| `_NeonRegisters32Bit` | 32-bit ARM | `q0-q15`, `d0-d31`, `r0-r15` | Linear allocation with conflict detection |
| `_NeonRegisters64Bit` | 64-bit ARM | `v0-v31`, `x0-x29`, `w0-w29` | Unified vector register space |

### Parameter Mapping

The register management system provides three types of parameter mapping for inline assembly constraints:

```mermaid
graph LR
    CVAR["C Variables"] --> MAPPING["Parameter Mapping"]
    
    MAPPING --> INPUT["MapParameter<br/>'r' constraint"]
    MAPPING --> MEM["MapMemoryParameter<br/>'m' constraint"]  
    MAPPING --> OUTPUT["MapOutputParameter<br/>'+r' constraint"]
    
    INPUT --> IREG["Input Register"]
    MEM --> ADDR["Memory Address"]
    OUTPUT --> OREG["Output Register"]
    
    IREG --> ASM["Inline Assembly"]
    ADDR --> ASM
    OREG --> ASM
```

**Sources:** [meta/generators/neon_emitter.py:92-108](), [meta/generators/neon_emitter_64.py:341-357]()

## Code Generation Workflow

The assembly generation follows a structured workflow that ensures proper register allocation, instruction sequencing, and constraint generation for GCC inline assembly.

### Assembly Generation Process

1. **Initialization**: Create emitter and register allocator
2. **Parameter Mapping**: Map C variables to assembly constraints  
3. **Register Allocation**: Allocate required registers
4. **Instruction Emission**: Generate assembly instructions
5. **Constraint Generation**: Output inline assembly with proper constraints

```mermaid
sequenceDiagram
    participant Gen as "Generator"
    participant Emit as "NeonEmitter"
    participant Reg as "RegisterManager"
    participant Out as "Assembly Output"
    
    Gen->>Emit: CreateRegisters()
    Emit->>Reg: Initialize register tracking
    
    Gen->>Reg: MapParameter("input", "params.data")
    Reg-->>Gen: Register constraint mapping
    
    Gen->>Reg: QuadRegister()
    Reg-->>Gen: Allocated register (e.g., "q0")
    
    Gen->>Emit: EmitVAdd("i32", dest, src1, src2)
    Emit->>Out: "vadd.i32 q0, q1, q2\\n"
    
    Gen->>Emit: EmitAsmEnd(registers)
    Emit->>Out: Generate constraint lists and clobbers
```

**Sources:** [meta/generators/neon_emitter.py:245-267](), [meta/generators/neon_emitter_64.py:481-503]()

## Stream Generators

Stream generators create specialized data packing and processing routines for different matrix layouts and access patterns. These generators produce complete functions that handle data transformation with SIMD optimization.

### Stream Generator Classes

The `streams_common.py` module provides generators for common data streaming patterns:

| Generator | Purpose | Data Layout | Key Features |
|-----------|---------|-------------|--------------|
| `RowMajorWithSumUInt8x8` | Row-major data with sum accumulation | Row-wise access | Lane aggregation, sum reduction |
| `ColumnMajorWithSumUInt8x8` | Column-major data with sum accumulation | Column-wise access | Transpose operations, stride handling |

### Stream Generation Pattern

```mermaid
graph TD
    STREAM["Stream Generator"] --> SETUP["Parameter Setup"]
    SETUP --> LOOP["Main Processing Loop"]
    LOOP --> LOAD["Load Operations"]
    LOAD --> AGG["Aggregation"]
    AGG --> STORE["Store Operations"]
    STORE --> REDUCE["Sum Reduction"]
    
    LOAD --> CLEAR["Clear Registers"]
    LOAD --> VLOAD["Vector Load (EmitVLoadE)"]
    
    AGG --> VADDW["Vector Add Wide (EmitVAddw)"]
    
    STORE --> VSTORE["Vector Store (EmitVStoreAE)"]
    
    REDUCE --> VPADD["Pairwise Add (EmitVPaddl)"]
    REDUCE --> VMUL["Scalar Multiply"]
```

**Sources:** [meta/generators/streams_common.py:141-204](), [meta/generators/streams_common.py:230-291]()

## Integration with Meta Programming

The assembly generators integrate with gemmlowp's meta-programming framework to produce optimized kernel specializations. The generated assembly becomes part of template specializations that are selected at compile time.

### Generated Code Integration

The Python generators produce C++ code that looks like the hand-written kernels found in transform headers:

```mermaid
graph LR
    PYGE["Python Generators"] --> SPEC["Template Specializations"]
    SPEC --> INLINE["Inline Assembly Blocks"]
    INLINE --> CONST["Assembly Constraints"]
    
    subgraph "Generated Output"
        TEMP["template<> inline void<br/>Transform1DKernel<...>::Transform()"]
        ASM["asm volatile(...)"]
        CLOBBER["clobber lists"]
    end
    
    SPEC --> TEMP
    INLINE --> ASM
    CONST --> CLOBBER
```

The generators create code similar to the patterns seen in existing kernel implementations, with proper parameter mapping, register allocation, and constraint generation for efficient compilation.

**Sources:** [meta/transform_kernels_arm_64.h:26-103](), [meta/generators/streams_common.py:293-305]()

---

# Page: Platform Abstraction

# Platform Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/platform.h](internal/platform.h)
- [meta/multi_thread_common.h](meta/multi_thread_common.h)

</details>



## Purpose and Scope

The Platform Abstraction layer in gemmlowp provides cross-platform utilities for memory management, threading, and hardware detection. This abstraction enables the library to function consistently across different operating systems (Windows, Linux, macOS, Android) and hardware architectures while leveraging platform-specific optimizations where available.

The platform abstraction focuses on four key areas: aligned memory allocation, hardware concurrency detection, high-precision timing, and platform-specific compilation directives. For core threading primitives and multi-threading coordination, see [Context Management and Threading](#3.2).

## Core Platform Abstraction Architecture

The platform abstraction is primarily implemented in [internal/platform.h:1-117]() with additional threading utilities in [meta/multi_thread_common.h:1-56](). The design uses compile-time platform detection and function overloading to provide unified interfaces across platforms.

**Platform Abstraction Overview**
```mermaid
graph TB
    subgraph "Platform Detection"
        WIN32["_WIN32<br/>Windows Platform"]
        APPLE["__APPLE__<br/>macOS Platform"] 
        ANDROID["ANDROID<br/>Android Platform"]
        POSIX["POSIX<br/>Unix-like Systems"]
    end
    
    subgraph "Core Abstractions"
        MEMORY["aligned_alloc()<br/>aligned_free()"]
        THREADS["GetHardwareConcurrency()"]
        TIME["real_time_in_seconds()"]
        RESOLVE["ResolveMaxThreads()"]
    end
    
    subgraph "Platform-Specific Implementations"
        WIN_IMPL["Windows APIs<br/>_aligned_malloc<br/>GetSystemInfo<br/>GetSystemTimeAsFileTime"]
        POSIX_IMPL["POSIX APIs<br/>posix_memalign<br/>sysconf<br/>clock_gettime"]
        APPLE_IMPL["Apple Extensions<br/>gettimeofday"]
        ANDROID_IMPL["Android Workarounds<br/>memalign<br/>API level checks"]
    end
    
    WIN32 --> WIN_IMPL
    APPLE --> APPLE_IMPL
    ANDROID --> ANDROID_IMPL
    POSIX --> POSIX_IMPL
    
    WIN_IMPL --> MEMORY
    WIN_IMPL --> THREADS
    WIN_IMPL --> TIME
    POSIX_IMPL --> MEMORY
    POSIX_IMPL --> THREADS
    POSIX_IMPL --> TIME
    APPLE_IMPL --> TIME
    ANDROID_IMPL --> MEMORY
    
    RESOLVE --> THREADS
```

Sources: [internal/platform.h:20-115](), [meta/multi_thread_common.h:23-36]()

## Memory Management Abstraction

The platform abstraction provides aligned memory allocation functions that are essential for SIMD operations and cache-friendly data layouts used throughout gemmlowp's kernel system.

| Function | Windows Implementation | POSIX Implementation | Purpose |
|----------|----------------------|---------------------|---------|
| `aligned_alloc()` | `_aligned_malloc()` | `posix_memalign()` or `memalign()` | Allocate aligned memory |
| `aligned_free()` | `_aligned_free()` | `free()` | Deallocate aligned memory |

**Memory Allocation Flow**
```mermaid
flowchart TD
    REQUEST["Memory Allocation Request<br/>size + alignment"]
    
    PLATFORM{Platform Check}
    REQUEST --> PLATFORM
    
    PLATFORM -->|"_WIN32"| WIN_PATH["_aligned_malloc(size, alignment)"]
    PLATFORM -->|"GEMMLOWP_USE_MEMALIGN"| MEMALIGN_PATH["memalign(alignment, size)"]
    PLATFORM -->|"Default POSIX"| POSIX_PATH["posix_memalign(&memptr, alignment, size)"]
    
    WIN_PATH --> WIN_PTR["Windows aligned pointer"]
    MEMALIGN_PATH --> POSIX_PTR["POSIX aligned pointer"]
    POSIX_PATH --> POSIX_PTR
    
    WIN_PTR --> RESULT["void* memptr"]
    POSIX_PTR --> RESULT
    
    subgraph "Deallocation"
        FREE_REQUEST["aligned_free(memptr)"]
        FREE_PLATFORM{Platform Check}
        FREE_REQUEST --> FREE_PLATFORM
        FREE_PLATFORM -->|"_WIN32"| WIN_FREE["_aligned_free(memptr)"]
        FREE_PLATFORM -->|"Default"| POSIX_FREE["free(memptr)"]
    end
```

The Android platform requires special handling due to API level differences. For Android API levels below 18, and specifically for x86_32 on API level 18, the `GEMMLOWP_USE_MEMALIGN` flag forces the use of `memalign()` instead of `posix_memalign()` [internal/platform.h:33-47]().

Sources: [internal/platform.h:57-90](), [internal/platform.h:101]()

## Hardware Concurrency Detection

The platform abstraction provides hardware concurrency detection to determine the optimal number of threads for multi-threaded GEMM operations. This is implemented through the `GetHardwareConcurrency()` function with platform-specific implementations.

**Hardware Concurrency Detection**
```mermaid
graph TB
    subgraph "Thread Count Resolution"
        INPUT["max_threads parameter"]
        CHECK{max_threads == 0?}
        INPUT --> CHECK
        
        CHECK -->|"No"| RETURN_PARAM["return max_threads"]
        CHECK -->|"Yes"| DETECT["Hardware Detection"]
    end
    
    subgraph "Platform-Specific Detection"
        DETECT --> PLATFORM{Platform}
        
        PLATFORM -->|"_WIN32"| WIN_API["GetSystemInfo(&sysinfo)<br/>return sysinfo.dwNumberOfProcessors"]
        PLATFORM -->|"POSIX"| POSIX_API["sysconf(_SC_NPROCESSORS_CONF)<br/>return hardware_threads_count"]
    end
    
    subgraph "Alternative Implementation"
        META_RESOLVE["ResolveMaxThreads(max_threads)"]
        META_CHECK{max_threads == 0?}
        META_RESOLVE --> META_CHECK
        
        META_CHECK -->|"No"| META_RETURN["return max_threads"]
        META_CHECK -->|"Yes"| META_DETECT["Inline hardware detection"]
    end
    
    WIN_API --> THREAD_COUNT["int thread_count"]
    POSIX_API --> THREAD_COUNT
    RETURN_PARAM --> THREAD_COUNT
    META_RETURN --> THREAD_COUNT
    META_DETECT --> THREAD_COUNT
```

The `ResolveMaxThreads()` function in [meta/multi_thread_common.h:23-36]() provides an alternative implementation that duplicates the hardware detection logic, primarily used in the meta programming framework.

Sources: [internal/platform.h:63-99](), [meta/multi_thread_common.h:23-36]()

## High-Precision Timing

The platform abstraction includes high-precision timing functionality through `real_time_in_seconds()`, which provides consistent time measurement across platforms for profiling and benchmarking.

| Platform | Implementation | Precision | Clock Source |
|----------|----------------|-----------|--------------|
| Windows | `GetSystemTimeAsFileTime()` | 100ns | System file time |
| macOS | `gettimeofday()` | 1μs | System time |
| POSIX | `clock_gettime(CLOCK_REALTIME)` | 1ns | Real-time clock |

**Timing Implementation Details**
```mermaid
flowchart TD
    TIME_REQUEST["real_time_in_seconds()"]
    
    PLATFORM_CHECK{Platform}
    TIME_REQUEST --> PLATFORM_CHECK
    
    PLATFORM_CHECK -->|"_WIN32"| WIN_TIME["GetSystemTimeAsFileTime()"]
    PLATFORM_CHECK -->|"__APPLE__"| APPLE_TIME["gettimeofday()"]
    PLATFORM_CHECK -->|"Default POSIX"| POSIX_TIME["clock_gettime(CLOCK_REALTIME)"]
    
    WIN_TIME --> WIN_CALC["Convert from<br/>1601 epoch to 1970 epoch<br/>100ns precision"]
    APPLE_TIME --> APPLE_CALC["tv_sec + 1e-6 * tv_usec<br/>microsecond precision"]
    POSIX_TIME --> POSIX_CALC["tv_sec + 1e-9 * tv_nsec<br/>nanosecond precision"]
    
    WIN_CALC --> SECONDS["double seconds"]
    APPLE_CALC --> SECONDS
    POSIX_CALC --> SECONDS
```

The Windows implementation requires conversion from the Windows epoch (January 1, 1601) to the Unix epoch (January 1, 1970) by subtracting `116444736000000000LL` [internal/platform.h:72-76]().

Sources: [internal/platform.h:72-113]()

## Platform-Specific Compilation Directives

The platform abstraction includes numerous compile-time directives that handle platform-specific quirks and optimizations. These directives ensure proper compilation and functionality across different environments.

**Key Platform Directives**
```mermaid
graph TB
    subgraph "Android Handling"
        ANDROID_DETECT["ANDROID || __ANDROID__"]
        API_CHECK["__ANDROID_API__ < 18"]
        X86_CHECK["API 18 + GEMMLOWP_X86_32"]
        
        ANDROID_DETECT --> API_CHECK
        ANDROID_DETECT --> X86_CHECK
        API_CHECK --> MEMALIGN_DEF["#define GEMMLOWP_USE_MEMALIGN"]
        X86_CHECK --> MEMALIGN_DEF
    end
    
    subgraph "Chrome Native Builds"
        CHROME_CHECK["!defined(_SC_NPROCESSORS_CONF)"]
        CHROME_CHECK --> CHROME_DEF["#define _SC_NPROCESSORS_CONF<br/>_SC_NPROCESSORS_ONLN"]
    end
    
    subgraph "Platform Includes"
        WIN_INCLUDES["Windows:<br/>#include <malloc.h><br/>#include <windows.h>"]
        POSIX_INCLUDES["POSIX:<br/>#include <stdlib.h><br/>#include <time.h><br/>#include <unistd.h>"]
        APPLE_INCLUDES["Apple:<br/>#include <sys/time.h>"]
        ANDROID_INCLUDES["Android:<br/>#include <malloc.h><br/>#include <android/api-level.h>"]
    end
```

The Android-specific handling addresses several compatibility issues:
- API levels below 18 lack `posix_memalign()` support
- x86_32 devices on API level 18 have unreliable `posix_memalign()` 
- Chrome native builds may lack `_SC_NPROCESSORS_CONF` definition

Sources: [internal/platform.h:20-52]()

## Integration with Threading Context

The platform abstraction integrates with gemmlowp's threading system through the `SimpleContext` template class, which provides a simplified interface for managing worker pools and thread counts.

**SimpleContext Integration**
```mermaid
classDiagram
    class SimpleContext {
        -int max_num_threads_
        -WorkersPool* pool_
        +SimpleContext(int max_num_threads, WorkersPool* pool)
        +WorkersPool* workers_pool()
        +int max_num_threads()
    }
    
    class ResolveMaxThreads {
        +int ResolveMaxThreads(int max_threads)
    }
    
    class GetHardwareConcurrency {
        +int GetHardwareConcurrency(int max_threads)
    }
    
    SimpleContext --> ResolveMaxThreads : uses
    ResolveMaxThreads --> GetHardwareConcurrency : similar logic
```

The `SimpleContext` class serves as a bridge between the platform abstraction and the higher-level threading coordination used in gemmlowp's multi-threaded GEMM operations [meta/multi_thread_common.h:38-51]().

Sources: [meta/multi_thread_common.h:38-51](), [internal/platform.h:92-99]()