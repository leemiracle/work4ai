<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/rellic · page 5 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/diff_tests.yml](.github/workflows/diff_tests.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [README.md](README.md)
- [scripts/build-preset.sh](scripts/build-preset.sh)
- [scripts/build.sh](scripts/build.sh)
- [scripts/decompile.py](scripts/decompile.py)
- [scripts/roundtrip.py](scripts/roundtrip.py)

</details>



This document provides an overview of Rellic's build system, explaining how to build the project from source, the main components of the build configuration, and the various build options available. For information about Continuous Integration and Deployment, see [CI/CD Pipeline](#4.1). For testing details, see [Testing Framework](#4.2).

## Overview

Rellic uses CMake as its build system. The project is organized into a main library (`librellic`) and several executable tools that leverage this library. The build system manages dependencies, compilation settings, and testing integration.

### Build System Architecture

```mermaid
graph TD
    subgraph "Main Configuration"
        CMakeLists["CMakeLists.txt<br>Main project config"]
        Options["cmake/options.cmake<br>Build options"]
        Settings["cmake/settings.cmake<br>Build settings"]
    end

    subgraph "Component Definitions"
        LibCMake["lib/CMakeLists.txt<br>Library definition"]
        ToolsCMake["tools/CMakeLists.txt<br>Executables definition"]
        UnitTestCMake["unittests/<br>Unit tests"]
    end

    subgraph "Testing Scripts"
        RoundTrip["scripts/roundtrip.py<br>Roundtrip testing"]
        Decompile["scripts/decompile.py<br>Decompilation testing"]
        HeaderGenTest["scripts/test-headergen.py<br>Header generation testing"]
    end

    CMakeLists --> Options
    CMakeLists --> Settings
    CMakeLists --> LibCMake
    CMakeLists --> ToolsCMake
    CMakeLists --> UnitTestCMake
    CMakeLists --> RoundTrip
    CMakeLists --> Decompile
    CMakeLists --> HeaderGenTest
```

Sources: [CMakeLists.txt:9-146](), [lib/CMakeLists.txt:1-161](), [tools/CMakeLists.txt:1-158](), [scripts/roundtrip.py:1-139](), [scripts/decompile.py:1-80]()

## Dependencies

Rellic depends on several external libraries that are required for building:

| Dependency | Purpose | Minimum Version |
|------------|---------|----------------|
| gflags | Command-line flag parsing | - |
| glog | Logging framework | - |
| Z3 | Theorem prover | 4.8 |
| doctest | Unit testing framework | - |
| LLVM | Core libraries | - |
| Clang | C/C++ compiler infrastructure | - |

The dependencies are discovered using CMake's `find_package` mechanism:

```mermaid
graph TD
    subgraph "External Dependencies"
        GFLAGS["gflags"]
        GLOG["glog"]
        Z3["Z3 Theorem Prover"]
        DOCTEST["doctest"]
        LLVM["LLVM"]
        CLANG["Clang"]
    end

    subgraph "Rellic Components"
        LIBRELLIC["librellic"]
        TOOLS["Tools<br>rellic-decomp<br>rellic-headergen<br>rellic-xref<br>rellic-repl<br>rellic-dec2hex"]
    end

    GFLAGS --> TOOLS
    GLOG --> LIBRELLIC
    Z3 --> LIBRELLIC
    DOCTEST --> TESTS
    LLVM --> LIBRELLIC
    CLANG --> LIBRELLIC
```

Sources: [CMakeLists.txt:49-56](), [lib/CMakeLists.txt:112-122]()

## Build Configuration

### CMake Options

Rellic's build is controlled by several CMake options:

| Option | Description | Default |
|--------|-------------|---------|
| RELLIC_ENABLE_INSTALL | Enable installation targets | ON |
| RELLIC_ENABLE_TESTING | Enable testing | OFF |

These options can be specified when configuring the project with CMake:

```
cmake -DRELLIC_ENABLE_TESTING=ON ..
```

### C++ Settings

Rellic requires C++17 and sets up compiler flags for warnings and other settings:

```mermaid
graph TD
    CXX_SETTINGS["rellic_cxx_settings<br>Interface library"]
    COMPILER_FEATURES["C++17"]
    WARNING_FLAGS["Compiler warnings<br>-Werror<br>-pedantic"]

    CXX_SETTINGS --> COMPILER_FEATURES
    CXX_SETTINGS --> WARNING_FLAGS
    CXX_SETTINGS --> COMPONENTS["All Rellic components"]
```

Sources: [CMakeLists.txt:28-43]()

## Building from Source

### Basic Build Process

To build Rellic from source, follow these steps:

1. Clone the repository
2. Create a build directory
3. Configure with CMake
4. Build
5. Optionally install

```
git clone https://github.com/lifting-bits/rellic.git
cd rellic
mkdir build && cd build
cmake ..
make
```

### Build Outputs

The build generates the following artifacts:

| Component | Type | Description |
|-----------|------|-------------|
| librellic | Static Library | Core decompilation functionality |
| rellic-decomp | Executable | Batch decompilation tool |
| rellic-headergen | Executable | C header generation tool |
| rellic-xref | Executable | Web interface for interactive exploration |
| rellic-repl | Executable | Interactive command line |
| rellic-dec2hex | Executable | Utility for decimal to hex conversion |

```mermaid
graph TD
    subgraph "Output Artifacts"
        STATIC_LIB["librellic.a<br>Static Library"]
        EXECUTABLES["Executables"]
    end

    subgraph "Executables"
        DECOMP["rellic-decomp"]
        HEADERGEN["rellic-headergen"]
        XREF["rellic-xref"]
        REPL["rellic-repl"]
        DEC2HEX["rellic-dec2hex"]
    end

    STATIC_LIB --> DECOMP
    STATIC_LIB --> HEADERGEN
    STATIC_LIB --> XREF
    STATIC_LIB --> REPL
    STATIC_LIB --> DEC2HEX
```

Sources: [lib/CMakeLists.txt:92-102](), [tools/CMakeLists.txt:13-26](), [tools/CMakeLists.txt:32-45](), [tools/CMakeLists.txt:51-70](), [tools/CMakeLists.txt:76-105](), [tools/CMakeLists.txt:110-123]()

## Testing Integration

The build system integrates with several types of tests:

### Unit Tests

C++ unit tests using the doctest framework:

```
cmake -DRELLIC_ENABLE_TESTING=ON ..
make
ctest -V
```

### Roundtrip Tests

Tests that verify complete decompilation and recompilation:

```mermaid
flowchart LR
    subgraph "Roundtrip Test Flow"
        direction LR
        SOURCE["C Source"] --> COMPILE["Compile to LLVM IR"]
        COMPILE --> DECOMPILE["Decompile with Rellic"]
        DECOMPILE --> RECOMPILE["Recompile C Output"]
        RECOMPILE --> VERIFY["Verify Behavior"]
    end
```

Sources: [CMakeLists.txt:125-128](), [scripts/roundtrip.py:67-99]()

### Translation Tests

Tests that verify decompilation produces valid C code:

```mermaid
flowchart LR
    subgraph "Translation Test Flow"
        direction LR
        SOURCE["C Source"] --> COMPILE["Compile to LLVM IR"]
        COMPILE --> DECOMPILE["Decompile with Rellic"]
        DECOMPILE --> VERIFY["Verify C Output Exists"]
    end
```

Sources: [CMakeLists.txt:131-134](), [scripts/roundtrip.py:67-99]()

### Decompilation Tests

Tests that verify files can be decompiled:

```mermaid
flowchart LR
    subgraph "Decompile Test Flow"
        direction LR
        BC["LLVM Bitcode"] --> DECOMPILE["Decompile with Rellic"]
        DECOMPILE --> VERIFY["Verify Successful Decompilation"]
    end
```

Sources: [CMakeLists.txt:137-140](), [scripts/decompile.py:36-48]()

## Installation

If `RELLIC_ENABLE_INSTALL` is enabled, the build system generates installation targets:

```
cmake -DRELLIC_ENABLE_INSTALL=ON ..
make install
```

The installation includes:
- Library files
- Header files
- Executables
- Web assets for rellic-xref
- IDA plugin

Sources: [CMakeLists.txt:62-88](), [lib/CMakeLists.txt:136-160](), [tools/CMakeLists.txt:126-157]()

## Docker Support

While not directly visible in the provided source files, Docker support is available for Rellic. The Docker container provides a consistent environment for building and running Rellic. For more information about Docker support, see [Docker Support](#3.2).

---

