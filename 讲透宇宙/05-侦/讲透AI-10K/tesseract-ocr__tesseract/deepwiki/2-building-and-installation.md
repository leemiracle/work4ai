<!-- source: DeepWiki mcp.deepwiki.com · repo tesseract-ocr/tesseract · page 2 Building and Installation · fetched 2026-11-19 -->

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [ChangeLog](ChangeLog)
- [Makefile.am](Makefile.am)
- [VERSION](VERSION)
- [cmake/Configure.cmake](cmake/Configure.cmake)
- [cmake/SourceLists.cmake](cmake/SourceLists.cmake)
- [configure.ac](configure.ac)
- [src/training/CMakeLists.txt](src/training/CMakeLists.txt)
- [sw.cpp](sw.cpp)

</details>



## Purpose and Scope

This section provides a high-level overview of the build systems, platform support, dependencies, architecture optimizations, continuous integration pipelines, and distribution formats for Tesseract OCR. Tesseract supports multiple build systems (`CMakeLists.txt`, `configure.ac`, `sw.cpp`) and targets diverse platforms with CPU-specific optimizations.

Since this is a parent page, detailed documentation is delegated to specialized child pages:
- For the traditional Unix build setup, see [Autotools Build System](#2.1).
- For the modern cross-platform configuration, see [CMake Build System](#2.2).
- For hardware acceleration and vector instruction sets, see [SIMD Optimization](#2.3).
- For automated testing and continuous integration, see [CI/CD Pipelines](#2.4).
- For installers, packages, and pkg-config integration, see [Packaging and Distribution](#2.5).

Sources: `[CMakeLists.txt:1-50]()`, `[configure.ac:1-30]()`, `[Makefile.am:1-20]()`, `[sw.cpp:1-15]()`

---

## Build Systems Overview

Tesseract provides multiple independent build pathways to accommodate different host environments, compiler toolchains, and package managers. The core library (`libtesseract`) and associated executables (`tesseract`, training tools) can be compiled via CMake, Autotools, or the `sw` build system.

Title: "Build System Architecture and Code Entities"
```mermaid
graph TB
    subgraph "CMakePath"
    CMAKE["CMakeLists.txt"]
    CMAKE_CFG["cmake/Configure.cmake"]
    end

    subgraph "AutotoolsPath"
    AUTOGEN["autogen.sh"]
    CONFIG["configure.ac"]
    MAKEFILE["Makefile.am"]
    end

    subgraph "SWPath"
    SW["sw.cpp"]
    end

    subgraph "CoreCompilation"
    ARCH["src/arch/simddetect.cpp"]
    LIB["libtesseract"]
    EXE["src/tesseract.cpp"]
    end

    CMAKE --> CMAKE_CFG
    AUTOGEN --> CONFIG
    CONFIG --> MAKEFILE
    SW --> LIB
    CMAKE_CFG --> ARCH
    MAKEFILE --> ARCH
    ARCH --> LIB
    LIB --> EXE
```
Sources: `[CMakeLists.txt:46-50]()`, `[configure.ac:9-25]()`, `[Makefile.am:9-20]()`, `[sw.cpp:8-15]()`

---

## 2.1 Autotools Build System

The Autotools-based build system provides traditional Unix configuration and compilation support via `autogen.sh`, `configure.ac`, and `Makefile.am`. It performs feature detection, manages conditional compilation flags for optional modules, and generates standard `Makefile` outputs.

For detailed configuration flags, platform-specific setups, and bootstrap procedures, see [Autotools Build System](#2.1).

Sources: `[configure.ac:1-117]()`, `[Makefile.am:1-100]()`

---

## 2.2 CMake Build System

CMake serves as the modern, cross-platform build configuration system defined by `CMakeLists.txt` and auxiliary scripts in the `cmake/` directory. It supports advanced features such as precompiled headers, unity builds, link-time optimization (LTO), and granular control over optional dependencies like Leptonica, ICU, and libarchive.

For comprehensive CMake options, generator workflows, and integration examples, see [CMake Build System](#2.2).

Sources: `[CMakeLists.txt:1-120]()`, `[cmake/Configure.cmake:1-30]()`

---

## 2.3 SIMD Optimization

Tesseract implements high-performance CPU-specific optimizations for vector instruction sets including AVX, AVX2, AVX512F, SSE4.1, ARM NEON, and RISC-V Vector (RVV) extensions. The `SIMDDetect` class dynamically identifies CPU capabilities at runtime, routing matrix operations to specialized dot-product and integer SIMD kernels (`dotproduct.cpp`, `intsimdmatrix.cpp`).

For detailed implementation of vector kernels and hardware feature dispatching, see [SIMD Optimization](#2.3).

Title: "SIMD Architecture and Dispatch Flow"
```mermaid
graph LR
    DETECT["src/arch/simddetect.cpp"] -->|RuntimeCheck| KERNELS
    subgraph KERNELS ["SIMDKernels"]
    DP["src/arch/dotproduct.cpp"]
    AVX2["src/arch/intsimdmatrixavx2.cpp"]
    SSE["src/arch/dotproductsse.cpp"]
    NEON["src/arch/dotproductneon.cpp"]
    end
    KERNELS --> LIBTESS["libtesseract"]
```
Sources: `[CMakeLists.txt:175-210]()`, `[Makefile.am:147-210]()`, `[src/arch/simddetect.cpp:1-30]()`

---

## 2.4 CI/CD Pipelines

Continuous integration is handled across multiple platforms using GitHub Actions, AppVeyor, and the `sw` build system. Build matrices validate compilation across various operating systems (Linux, macOS, Windows), compiler versions, and sanitizers, alongside automated unit test execution using Google Test.

For full workflow definitions, build matrix configurations, and testing strategies, see [CI/CD Pipelines](#2.4).

Sources: `[sw.cpp:1-50]()`

---

## 2.5 Packaging and Distribution

Tesseract supports packaging via standard mechanisms including `pkg-config` (`tesseract.pc.in`), CMake package configuration files, Snap packages, and NSIS Windows installers. These facilitate downstream consumption and system-wide deployment of libraries, headers, and model data directories.

For packaging scripts, installer configurations, and distribution formats, see [Packaging and Distribution](#2.5).

Sources: `[Makefile.am:65-80]()`, `[CMakeLists.txt:989]()`

---

