<!-- source: DeepWiki mcp.deepwiki.com · repo google/gemmlowp · page 2 Getting Started · fetched 2026-11-17 -->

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

