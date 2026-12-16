<!-- source: DeepWiki mcp.deepwiki.com · repo asmjit/asmjit · page 5 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [configure.sh](configure.sh)
- [configure_sanitizers.sh](configure_sanitizers.sh)
- [configure_vs2022_x64.bat](configure_vs2022_x64.bat)
- [configure_vs2022_x86.bat](configure_vs2022_x86.bat)

</details>



This page provides a comprehensive guide to AsmJit's CMake-based build system, covering library types, feature flags, platform detection, and compiler configuration.

## Overview

AsmJit uses CMake (minimum version 3.24) as its build system [CMakeLists.txt:46-46](). The build system is responsible for:

- Configuring library types (embed/static/shared) [CMakeLists.txt:8-9]()
- Managing feature flags and modular compilation [CMakeLists.txt:72-97]()
- Detecting platform capabilities and linking dependencies [CMakeLists.txt:450-500]()
- Setting compiler-specific flags and optimizations [CMakeLists.txt:384-427]()
- Building test suites and benchmarks [CMakeLists.txt:598-712]()

The build system produces a single unified target `asmjit::asmjit` that can be consumed in three different ways depending on configuration [CMakeLists.txt:4-9]().

**Related Pages:**
- **[CMake Configuration](#5.1)**: Detailed CMake target setup and library types
- **[Feature Flags and Modularity](#5.2)**: Feature dependency hierarchy and build options
- **[Platform Detection and Dependencies](#5.3)**: Platform-specific dependency resolution
- **[Compiler Flags and Optimization](#5.4)**: Compiler-specific flag configuration

Sources: [CMakeLists.txt:1-46](), [CMakeLists.txt:536-568]()

## Build System Architecture

**Diagram: CMake Build System Structure**

```mermaid
graph TB
    subgraph "CMakeLists.txt"
        CMAKE_OPTIONS["CMake Options<br/>ASMJIT_EMBED/STATIC/TEST<br/>Feature flags<br/>Backend selection"]
        CMAKE_UTILS["CMake Utilities<br/>asmjit_detect_target_arch()<br/>asmjit_detect_cflags()<br/>asmjit_detect_sanitizers()<br/>asmjit_add_target()"]
        CMAKE_PLATFORM["Platform Detection<br/>Windows/Linux/macOS/BSD<br/>Dependency resolution<br/>pthread/librt/libc"]
        CMAKE_COMPILER["Compiler Configuration<br/>MSVC/GCC/Clang flags<br/>Sanitizer setup<br/>Optimization levels"]
    end
    
    subgraph "Build Output"
        ASMJIT_SRC["ASMJIT_SRC<br/>Source file list<br/>asmjit/core.h, etc."]
        ASMJIT_LIBS["ASMJIT_LIBS<br/>Platform libraries<br/>c/pthread/rt/root"]
        ASMJIT_CFLAGS["ASMJIT_CFLAGS<br/>Public flags<br/>ASMJIT_STATIC"]
        ASMJIT_PRIVATE_CFLAGS["ASMJIT_PRIVATE_CFLAGS<br/>Private flags<br/>Warnings/optimizations"]
    end
    
    subgraph "CMake Targets"
        EMBED_TARGET["asmjit_embed<br/>INTERFACE library"]
        STATIC_TARGET["asmjit (STATIC)<br/>Static library"]
        SHARED_TARGET["asmjit (SHARED)<br/>Shared library"]
        ALIAS["asmjit::asmjit<br/>Target alias"]
    end
    
    CMAKE_OPTIONS --> CMAKE_UTILS
    CMAKE_OPTIONS --> CMAKE_PLATFORM
    CMAKE_OPTIONS --> CMAKE_COMPILER
    
    CMAKE_UTILS --> ASMJIT_SRC
    CMAKE_PLATFORM --> ASMJIT_LIBS
    CMAKE_COMPILER --> ASMJIT_CFLAGS
    CMAKE_COMPILER --> ASMJIT_PRIVATE_CFLAGS
    
    ASMJIT_SRC --> EMBED_TARGET
    ASMJIT_SRC --> STATIC_TARGET
    ASMJIT_SRC --> SHARED_TARGET
    
    ASMJIT_LIBS --> EMBED_TARGET
    ASMJIT_LIBS --> STATIC_TARGET
    ASMJIT_LIBS --> SHARED_TARGET
    
    EMBED_TARGET --> ALIAS
    STATIC_TARGET --> ALIAS
    SHARED_TARGET --> ALIAS
    
    style ALIAS stroke-width:3px
```

The build system determines `ASMJIT_TARGET_TYPE` based on options and creates the appropriate CMake target [CMakeLists.txt:111-118](). All variations are exposed through the `asmjit::asmjit` alias [CMakeLists.txt:565-568]().

Sources: [CMakeLists.txt:111-118](), [CMakeLists.txt:359-382](), [CMakeLists.txt:536-568]()

## Library Types and Integration

**Diagram: Library Type Selection**

```mermaid
graph TD
    OPTIONS["CMake Options"]
    
    EMBED_CHECK{ASMJIT_EMBED?}
    STATIC_CHECK{ASMJIT_STATIC?}
    
    EMBED_TYPE["ASMJIT_TARGET_TYPE=EMBED"]
    STATIC_TYPE["ASMJIT_TARGET_TYPE=STATIC"]
    SHARED_TYPE["ASMJIT_TARGET_TYPE=SHARED"]
    
    EMBED_TARGET["add_library(asmjit_embed INTERFACE)<br/>target_sources(INTERFACE)<br/>Header-only integration"]
    STATIC_TARGET["asmjit_add_target(asmjit STATIC)<br/>add_library(asmjit STATIC)<br/>Compiled static library"]
    SHARED_TARGET["asmjit_add_target(asmjit SHARED)<br/>add_library(asmjit SHARED)<br/>Compiled shared library"]
    
    ALIAS["add_library(asmjit::asmjit ALIAS)"]
    
    OPTIONS --> EMBED_CHECK
    EMBED_CHECK -->|ON| EMBED_TYPE
    EMBED_CHECK -->|OFF| STATIC_CHECK
    STATIC_CHECK -->|ON| STATIC_TYPE
    STATIC_CHECK -->|OFF| SHARED_TYPE
    
    EMBED_TYPE --> EMBED_TARGET
    STATIC_TYPE --> STATIC_TARGET
    SHARED_TYPE --> SHARED_TARGET
    
    EMBED_TARGET --> ALIAS
    STATIC_TARGET --> ALIAS
    SHARED_TARGET --> ALIAS
```

Sources: [CMakeLists.txt:64-65](), [CMakeLists.txt:111-118](), [CMakeLists.txt:538-568]()

### Embed Mode (INTERFACE Library)

When `ASMJIT_EMBED=ON`, the build system creates an INTERFACE library named `asmjit_embed` that includes source files directly [CMakeLists.txt:538-544](). No compilation occurs at this stage; AsmJit is compiled with the consumer target [CMakeLists.txt:11-15]().

### Static Library Mode

When `ASMJIT_STATIC=ON`, the build system creates a static library [CMakeLists.txt:558-563](). This mode defines `ASMJIT_STATIC` which affects symbol visibility [CMakeLists.txt:502-504]().

### Shared Library Mode

By default (when `ASMJIT_STATIC=OFF` and `ASMJIT_EMBED=OFF`), AsmJit builds as a shared library (.dll/.so/.dylib) [CMakeLists.txt:111-118]().

## Configuration Options

### Feature Flags and Backends

| Option | Default | Description |
|--------|---------|-------------|
| `ASMJIT_NO_X86` | `OFF` | Disable X86/X64 backend [CMakeLists.txt:72-72]() |
| `ASMJIT_NO_AARCH64` | `OFF` | Disable AArch64 backend [CMakeLists.txt:73-73]() |
| `ASMJIT_NO_JIT` | `OFF` | Disable `VirtMem`, `JitAllocator`, and `JitRuntime` [CMakeLists.txt:75-75]() |
| `ASMJIT_NO_LOGGING` | `${ASMJIT_NO_TEXT}` | Disable logging features [CMakeLists.txt:77-77]() |
| `ASMJIT_NO_BUILDER` | `OFF` | Disable `BaseBuilder` emitter [CMakeLists.txt:79-79]() |
| `ASMJIT_NO_COMPILER` | Auto | Disable `BaseCompiler` emitter [CMakeLists.txt:81-88]() |

For a complete list of modularity flags, see **[Feature Flags and Modularity](#5.2)**.

## Continuous Integration and Sanitizers

AsmJit employs a robust CI pipeline via GitHub Actions, testing across multiple compilers (GCC 9-14, Clang 14-19, MSVC) and architectures [build.yml:33-118]().

**Diagram: Diagnostic Build Flow**

```mermaid
graph LR
    subgraph "Sanitizers (ASMJIT_SANITIZE)"
        ASAN["ASMJIT_SANITIZE=address<br/>AddressSanitizer"]
        MSAN["ASMJIT_SANITIZE=memory<br/>MemorySanitizer"]
        UBSAN["ASMJIT_SANITIZE=undefined<br/>UBSan"]
    end
    
    subgraph "CI Verification"
        ANALYZE["analyze-build<br/>Static Analysis"]
        VALGRIND["valgrind<br/>Memory Tracking"]
        VERIFY["node enumgen.js --verify<br/>Source Consistency"]
    end
    
    ASAN --> TEST_RUNNER["asmjit_test_runner"]
    MSAN --> TEST_RUNNER
    UBSAN --> TEST_RUNNER
    VALGRIND --> TEST_RUNNER
```

Sources: [build.yml:38-43](), [build-config.json:2-6](), [CMakeLists.txt:61-62]()

### Integration Methods

The recommended way to consume AsmJit is via `add_subdirectory()` [CMakeLists.txt:20-29]():

```cmake
set(ASMJIT_STATIC ON)
add_subdirectory(3rdparty/asmjit asmjit)
target_link_libraries(test_app asmjit::asmjit)
```

Sources: [CMakeLists.txt:26-33]()

## Summary

AsmJit provides a flexible CMake-based build system that can be configured for shared, static, or embedded use. It features deep platform detection and extensive modularity through feature flags. For details on specific areas, refer to the child pages:

- **[CMake Configuration](#5.1)**
- **[Feature Flags and Modularity](#5.2)**
- **[Platform Detection and Dependencies](#5.3)**
- **[Compiler Flags and Optimization](#5.4)**

---

