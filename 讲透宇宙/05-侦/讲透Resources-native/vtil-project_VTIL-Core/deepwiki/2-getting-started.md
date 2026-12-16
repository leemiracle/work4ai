<!-- source: DeepWiki mcp.deepwiki.com · repo vtil-project/VTIL-Core · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VTIL-Architecture/CMakeLists.txt](VTIL-Architecture/CMakeLists.txt)
- [VTIL-Common/CMakeLists.txt](VTIL-Common/CMakeLists.txt)
- [VTIL-Compiler/CMakeLists.txt](VTIL-Compiler/CMakeLists.txt)
- [VTIL-SymEx/CMakeLists.txt](VTIL-SymEx/CMakeLists.txt)
- [VTIL-Tests/CMakeLists.txt](VTIL-Tests/CMakeLists.txt)
- [VTIL/CMakeLists.txt](VTIL/CMakeLists.txt)

</details>



This document provides instructions for building, installing, and getting started with VTIL-Core. It covers build requirements, cross-platform compilation, and an overview of the project structure to help new users understand how the components fit together.

For detailed information about the build system configuration, see [Build System](#2.1). For an overview of the individual components and their purposes, see [Project Structure](#2.2).

## Prerequisites

VTIL-Core requires the following dependencies and build tools:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| CMake | Version 3.14.5 or later | Build system with FetchContent support |
| C++ Compiler | C++20 standard support | Core language features |
| Capstone | Fetched automatically | Disassembly engine for native code |
| Keystone | Fetched automatically | Assembly engine for code generation |
| Threads | System threading library | Concurrent operations support |

The build system automatically handles external dependencies through CMake's FetchContent mechanism, so manual installation of Capstone and Keystone is not required.

Sources: [CMakeLists.txt:1-2](), [VTIL-Common/CMakeLists.txt:17-18](), [VTIL-Common/CMakeLists.txt:24-25]()

## Build Process

### Windows Build

```bash
cmake -B build
```

This generates a Visual Studio solution file at `build\VTIL-Core.sln` that can be opened in Visual Studio or any CMake-compatible IDE (Visual Studio, CLion, Qt Creator, VS Code).

### Linux/macOS Build

```bash
cmake -G Ninja -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

### Apple Silicon Compatibility

For Apple Silicon Macs, x86_64 architecture must be explicitly specified:

```bash
cmake -G Ninja -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=x86_64
cmake --build build
```

### Build Configuration Flow

```mermaid
flowchart TD
    START["Start Build Process"] --> CMAKE["CMake Configuration"]
    CMAKE --> DEPS["Fetch Dependencies"]
    DEPS --> CAPSTONE["Build Capstone"]
    DEPS --> KEYSTONE ["Build Keystone"]
    CAPSTONE --> COMMON["Build VTIL-Common"]
    KEYSTONE --> COMMON
    COMMON --> SYMEX["Build VTIL-SymEx"]
    COMMON --> ARCH["Build VTIL-Architecture"] 
    SYMEX --> ARCH
    ARCH --> COMPILER["Build VTIL-Compiler"]
    SYMEX --> COMPILER
    COMMON --> COMPILER
    COMPILER --> INTERFACE["Build VTIL Interface"]
    ARCH --> INTERFACE
    SYMEX --> INTERFACE
    COMMON --> INTERFACE
    INTERFACE --> TESTS["Build VTIL-Tests (Optional)"]
    TESTS --> END["Build Complete"]
    INTERFACE --> END
```

Sources: [CMakeLists.txt:18-34](), [README.md:44-57]()

## Component Dependencies

VTIL-Core follows a strict dependency hierarchy to ensure clean module separation:

```mermaid
graph TB
    subgraph "External Dependencies"
        CAPSTONE["capstone-static"]
        KEYSTONE["keystone"]
        THREADS["Threading Library"]
    end
    
    subgraph "VTIL Components"
        COMMON["VTIL-Common<br/>• Platform utilities<br/>• Math operations<br/>• I/O and formatting"]
        SYMEX["VTIL-SymEx<br/>• Expression system<br/>• Simplification engine<br/>• Symbolic mathematics"]
        ARCH["VTIL-Architecture<br/>• IR definitions<br/>• Instructions and blocks<br/>• Symbolic execution"]
        COMPILER["VTIL-Compiler<br/>• Optimization passes<br/>• Virtual machine<br/>• Code generation"]
        INTERFACE["VTIL Interface<br/>• Unified API<br/>• Header aggregation<br/>• External integration"]
        TESTS["VTIL-Tests<br/>• Unit tests<br/>• Integration tests<br/>• Pass validation"]
    end
    
    CAPSTONE --> COMMON
    KEYSTONE --> COMMON
    THREADS --> COMMON
    
    COMMON --> SYMEX
    COMMON --> ARCH
    COMMON --> COMPILER
    SYMEX --> ARCH  
    SYMEX --> COMPILER
    ARCH --> COMPILER
    
    COMMON --> INTERFACE
    SYMEX --> INTERFACE
    ARCH --> INTERFACE
    COMPILER --> INTERFACE
    
    INTERFACE --> TESTS
```

Sources: [CMakeLists.txt:23-29](), [VTIL-Common/CMakeLists.txt:17-18](), [VTIL-Architecture/CMakeLists.txt:16](), [VTIL-Compiler/CMakeLists.txt:16](), [VTIL/CMakeLists.txt:15]()

## Compiler Configuration

The build system applies platform-specific compiler settings automatically:

| Platform | Key Configurations |
|----------|-------------------|
| Windows (MSVC) | WIN32_LEAN_AND_MEAN, NOMINMAX, /permissive-, /STACK:67108864 |
| GCC | -fpermissive, -Wno-narrowing, -Wno-format-security, -Wvolatile |
| Clang | -Wno-unknown-attributes, -Wno-narrowing, -Wno-format-security |

The `VTIL-Common` target propagates these compiler flags to all dependent components, ensuring consistent build behavior across platforms.

Sources: [VTIL-Common/CMakeLists.txt:27-57](), [VTIL/CMakeLists.txt:17-21]()

## Testing

Tests are built automatically when VTIL-Core is compiled as the root project. To explicitly control test building:

```bash
# Enable tests
cmake -B build -DVTIL_BUILD_TESTS=ON

# Disable tests  
cmake -B build -DVTIL_BUILD_TESTS=OFF
```

Run tests using CTest:

```bash
ctest --version
cd build
ctest . -C Release --verbose
```

Sources: [CMakeLists.txt:16](), [CMakeLists.txt:37-41](), [.github/workflows/build.yml:38-42]()

## Project Structure Overview

VTIL-Core is organized into distinct libraries with specific responsibilities:

```mermaid
graph LR
    subgraph "Foundation"
        COMMON["VTIL-Common<br/>includes/vtil/common"]
    end
    
    subgraph "Core Systems"  
        SYMEX["VTIL-SymEx<br/>includes/vtil/symex"]
        ARCH["VTIL-Architecture<br/>includes/vtil/arch"]
    end
    
    subgraph "High-Level"
        COMPILER["VTIL-Compiler<br/>includes/vtil/compiler"] 
        INTERFACE["VTIL<br/>includes/vtil"]
    end
    
    subgraph "Development"
        TESTS["VTIL-Tests<br/>Test executables"]
    end
    
    COMMON --> SYMEX
    COMMON --> ARCH
    SYMEX --> COMPILER
    ARCH --> COMPILER  
    COMMON --> COMPILER
    
    COMMON --> INTERFACE
    SYMEX --> INTERFACE
    ARCH --> INTERFACE
    COMPILER --> INTERFACE
    
    INTERFACE --> TESTS
```

Each component provides a public include directory under `includes/` that exposes its API through header files. The `VTIL` interface target aggregates all components and provides a single entry point for external projects.

Sources: [VTIL-Common/CMakeLists.txt:15](), [VTIL-SymEx/CMakeLists.txt:15](), [VTIL-Architecture/CMakeLists.txt:15](), [VTIL-Compiler/CMakeLists.txt:15](), [VTIL/CMakeLists.txt:11]()

## Next Steps

After successfully building VTIL-Core:

1. **Explore the API**: The `VTIL` interface target provides access to all components through `#include <vtil/vtil.hpp>`
2. **Run Tests**: Execute the test suite to verify your build is working correctly
3. **Study Examples**: Review the [VTIL-Samples](https://github.com/vtil-project/VTIL-Samples) repository for usage examples
4. **Understand Core Concepts**: Read about the fundamental IR structures in [Core Architecture](#3)

The build system generates static libraries that can be linked into your own projects by adding VTIL-Core as a CMake subdirectory and linking against the `VTIL` target.

Sources: [CMakeLists.txt:32](), [VTIL-Tests/CMakeLists.txt:13]()

---

