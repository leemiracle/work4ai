<!-- source: DeepWiki mcp.deepwiki.com · repo google/highway · page 5 Build System and CI/CD · fetched 2026-11-17 -->

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_test.yml](.github/workflows/build_test.yml)
- [.github/workflows/meson_build_test.yml](.github/workflows/meson_build_test.yml)
- [.github/workflows/multiarch.yml](.github/workflows/multiarch.yml)
- [.gitignore](.gitignore)
- [BUILD](BUILD)
- [CMakeLists.txt](CMakeLists.txt)
- [hwy/contrib/sort/BUILD](hwy/contrib/sort/BUILD)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [subprojects/gtest.wrap](subprojects/gtest.wrap)

</details>



This document covers Highway's multi-platform build infrastructure and continuous integration system. It explains the primary build systems (CMake, Bazel, Meson), configuration options, multi-target compilation strategy, and the comprehensive CI/CD pipeline that validates the library across dozens of compiler and architecture combinations.

For information about the runtime dispatch mechanism and target detection, see [Core Architecture](#2). For platform-specific build considerations, see [Platform-Specific Implementations](#3).

## Overview

Highway uses a sophisticated build system designed to support:
- **Multi-target SIMD compilation**: Single source generates optimized code for all available instruction sets.
- **Cross-platform compatibility**: Native builds on x86, ARM, RISC-V, PowerPC, and WebAssembly.
- **Multiple build systems**: CMake (primary), Bazel (secondary), Meson (alternative).
- **Comprehensive testing**: Automated CI across 50+ compiler/architecture combinations.

**Build System Architecture**

```mermaid
graph TB
    subgraph "Build Systems"
        CMAKE["CMakeLists.txt<br/>Primary build system"]
        BAZEL["BUILD<br/>Bazel for Google integration"] 
        MESON["meson.build<br/>Fast alternative builds"]
    end
    
    subgraph "Target Configuration"
        DETECT["hwy/detect_targets.h<br/>Compile-time target detection"]
        DISPATCH["hwy/highway.h<br/>HWY_EXPORT/HWY_DYNAMIC_DISPATCH"]
        FOREACH["hwy/foreach_target.h<br/>Multi-target compilation"]
    end
    
    subgraph "Platform Outputs"
        X86_OUT["x86 Libraries<br/>SSE2, AVX2, AVX3 variants"]
        ARM_OUT["ARM Libraries<br/>NEON, SVE variants"] 
        RVV_OUT["RISC-V Libraries<br/>RVV support"]
        OTHER_OUT["Other Platforms<br/>PPC, WASM, Scalar"]
    end
    
    CMAKE --> DETECT
    BAZEL --> DETECT
    MESON --> DETECT
    
    DETECT --> DISPATCH
    DISPATCH --> FOREACH
    
    FOREACH --> X86_OUT
    FOREACH --> ARM_OUT
    FOREACH --> RVV_OUT
    FOREACH --> OTHER_OUT
```

Sources: [CMakeLists.txt:18-89](), [BUILD:140-198](), [meson.build:1-15](), [hwy/highway.h:1-20]()

## CMake Build System

CMake serves as the primary build system, providing comprehensive platform detection, compiler configuration, and target management.

**Core Build Targets**

| Target | Purpose | Definition |
|--------|---------|-----------|
| `hwy` | Main SIMD library | [BUILD:140-198]() |
| `hwy_contrib` | Additional algorithms | [CMakeLists.txt:215-225]() |
| `nanobenchmark` | Micro-benchmarking | [BUILD:235-250]() |
| `stats` | Statistical utilities | [BUILD:201-207]() |

**Key Configuration Options**

```cmake
# Architecture-specific options
HWY_CMAKE_ARM7         # Enable Armv7 with NEON (requires vfpv4)
HWY_CMAKE_SSE2         # Set SSE2 baseline for 32-bit x86  
HWY_CMAKE_RVV          # Enable RISC-V Vector extension

# Build configuration
HWY_WARNINGS_ARE_ERRORS    # Treat warnings as errors
HWY_CMAKE_HEADER_ONLY      # Experimental header-only mode
HWY_ENABLE_CONTRIB         # Include contrib/ libraries
HWY_ENABLE_TESTS          # Build test suite
HWY_TEST_STANDALONE       # Disable GoogleTest dependency
```

**Compiler Flag Management**

The build system applies target-specific compiler flags based on the detected architecture and compiler. For example, RISC-V builds utilize specific `-march` and `-menable-experimental-extensions` flags [BUILD:113-116]().

Sources: [CMakeLists.txt:69-94](), [BUILD:106-120]()

## Multi-Target Compilation Strategy

Highway's build system generates optimized code for multiple SIMD instruction sets from a single source file using the `HWY_EXPORT` and `HWY_DYNAMIC_DISPATCH` mechanism.

**Target Selection Process**

```mermaid
graph TD
    subgraph "Source Code"
        SRC["user_function.cc<br/>Contains HWY_NAMESPACE code"]
        EXPORT["HWY_EXPORT(MyFunction)<br/>Creates dispatch table"]
    end
    
    subgraph "Compilation Process"  
        FOREACH["hwy/foreach_target.h<br/>Multi-target compilation"]
        DETECT["HWY_TARGETS detection<br/>Compile-time flags"]
        NAMESPACES["Target Namespaces<br/>N_SSE2, N_AVX2, N_NEON"]
    end
    
    subgraph "Runtime Dispatch"
        TABLE["Function Pointer Table<br/>HWY_DISPATCH_TABLE(MyFunction)"]
        CHOOSE["ChooseAndCall<br/>CPU feature detection"]
        CALL["HWY_DYNAMIC_DISPATCH(MyFunction)<br/>Optimal target selection"]
    end
    
    SRC --> EXPORT
    EXPORT --> FOREACH
    FOREACH --> DETECT
    DETECT --> NAMESPACES
    NAMESPACES --> TABLE
    TABLE --> CHOOSE
    CHOOSE --> CALL
```

**Supported Target Matrix**

| Architecture | Implementation Files |
|--------------|---------|
| x86/x64 | `x86_128-inl.h`, `x86_256-inl.h`, `x86_512-inl.h`, `x86_avx3-inl.h` |
| ARM | `arm_neon-inl.h`, `arm_sve-inl.h` |
| RISC-V | `rvv-inl.h` |  
| WebAssembly | `wasm_128-inl.h`, `wasm_256-inl.h` |
| Fallback | `scalar-inl.h`, `emu128-inl.h` |

Sources: [BUILD:175-197](), [meson.build:87-104]()

## Bazel Build System

Bazel provides an alternative build system optimized for Google's internal infrastructure and supports hermetic, reproducible builds.

**Compiler Configuration Selection**

```mermaid
graph LR
    subgraph "Compiler Detection"
        CLANG_CONFIG[":compiler_clang"]
        GCC_CONFIG[":compiler_gcc"] 
        MSVC_CONFIG[":compiler_msvc"]
        EMSCRIPTEN_CONFIG[":compiler_emscripten"]
    end
    
    subgraph "Flag Sets"
        CLANG_FLAGS["CLANG_ONLY_COPTS<br/>-Wthread-safety-analysis"]
        GCC_FLAGS["CLANG_GCC_COPTS<br/>-Wunused, -Wextra-semi"]
        MSVC_FLAGS["No additional warnings"]
        WASM_FLAGS["-march=rv64gcv1p0<br/>-menable-experimental-extensions"]
    end
    
    subgraph "Output Libraries"
        HWY_LIB["//:hwy"]
    end
    
    CLANG_CONFIG --> CLANG_FLAGS
    GCC_CONFIG --> GCC_FLAGS  
    MSVC_CONFIG --> MSVC_FLAGS
    EMSCRIPTEN_CONFIG --> WASM_FLAGS
    
    CLANG_FLAGS --> HWY_LIB
    GCC_FLAGS --> HWY_LIB
    MSVC_FLAGS --> HWY_LIB
    WASM_FLAGS --> HWY_LIB
```

Sources: [BUILD:25-68](), [BUILD:71-119]()

## Continuous Integration Pipeline

Highway's CI system validates builds across a comprehensive matrix of compilers, architectures, and build systems using GitHub Actions.

**CI/CD Workflow Architecture**  

```mermaid
graph TB
    subgraph "Triggers"
        PUSH["git push"]
        PR["Pull Request"]
    end
    
    subgraph "Build Matrix Jobs"
        CMAKE_JOB["cmake workflow<br/>build_test.yml"]
        MULTIARCH_JOB["multiarch workflow<br/>multiarch.yml"]
        MESON_JOB["meson workflow<br/>meson_build_test.yml"]
    end
    
    subgraph "Test Environments"
        UBUNTU_22["Ubuntu 22.04<br/>GCC 9-12, Clang 11-15"]
        UBUNTU_24["Ubuntu 24.04<br/>GCC 14, Clang 16-19"]
        FOREIGN_ARCH["Foreign Architectures<br/>ARM, PPC, RISC-V, LoongArch"]
        WINDOWS["Windows<br/>Clang-cl"]
    end
    
    PUSH --> CMAKE_JOB
    PR --> CMAKE_JOB
    
    CMAKE_JOB --> UBUNTU_22
    CMAKE_JOB --> UBUNTU_24  
    MULTIARCH_JOB --> FOREIGN_ARCH
    MESON_JOB --> WINDOWS
```

**Compiler Matrix Testing**

The main build workflow tests multiple compiler versions with different C++ standards. For instance, it disables certain AVX3 targets on Clang 16+ to work around specific compiler crashes [.github/workflows/build_test.yml:156-161]().

**Multi-Architecture Testing**

| Runner | Architectures | Method |
|--------|---------------|--------|
| `ubuntu-22.04` | `armv7`, `ppc64le` | `run-on-arch-action` (QEMU) |
| `ubuntu-24.04-arm` | `aarch64` | Native Execution |
| `ubuntu-24.04` | `loongarch64` | Cross-tools + `qemu-loongarch64` |

Sources: [.github/workflows/build_test.yml:23-199](), [.github/workflows/multiarch.yml:13-126](), [.github/workflows/meson_build_test.yml:11-175]()

## Test Infrastructure Integration

The build system integrates with Highway's comprehensive test suite, supporting both GoogleTest-based and standalone testing modes.

**Test Utilities**

| File | Purpose |
|------|---------|
| `hwy/tests/hwy_gtest.h` | Integration with GoogleTest |
| `hwy/tests/test_util-inl.h` | SIMD-specific test helpers |
| `hwy/tests/test_util.cc` | Common test implementation logic |

**Test Execution**

In CI, tests are executed via `ctest` [.github/workflows/build_test.yml:144]() or `meson test` [.github/workflows/meson_build_test.yml:62](). For foreign architectures like LoongArch64, a `CMAKE_CROSSCOMPILING_EMULATOR` (QEMU) is used to run the binaries [.github/workflows/multiarch.yml:123]().

Sources: [meson.build:188-196](), [.github/workflows/multiarch.yml:123-125]()

---

