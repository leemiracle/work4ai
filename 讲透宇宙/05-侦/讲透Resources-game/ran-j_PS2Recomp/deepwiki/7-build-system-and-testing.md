<!-- source: DeepWiki mcp.deepwiki.com · repo ran-j/PS2Recomp · page 7 Build System and Testing · fetched 2026-11-16 -->

# Build System and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [ps2xAnalyzer/CMakeLists.txt](ps2xAnalyzer/CMakeLists.txt)
- [ps2xTest/CMakeLists.txt](ps2xTest/CMakeLists.txt)
- [ps2xTest/src/main.cpp](ps2xTest/src/main.cpp)
- [ps2xTest/src/ps2_recompiler_tests.cpp](ps2xTest/src/ps2_recompiler_tests.cpp)

</details>



This document covers the CMake-based build system, CI/CD pipeline, and comprehensive testing infrastructure for PS2Recomp. The build system supports multiple platforms (Linux, Windows, ARM64) with automated testing and continuous integration.

Related pages: [ps2xAnalyzer: ELF Analysis and Configuration](#4), [ps2xRecomp: Static Recompilation System](#5), [ps2xRuntime: Execution Environment](#6).

## Build System Overview

PS2Recomp uses CMake 3.21+ with a multi-project structure. Each subsystem (`ps2xRecomp`, `ps2xRuntime`, `ps2xAnalyzer`, `ps2xTest`) has its own CMakeLists.txt. The build system enforces C++20 compliance and supports x86/x64 with SSE4.1 optimizations and ARM64 via sse2neon translation layer.

```mermaid
graph TB
    Root["CMakeLists.txt<br/>Root Project"] --> Recomp["ps2xRecomp/<br/>CMakeLists.txt"]
    Root --> Runtime["ps2xRuntime/<br/>CMakeLists.txt"]
    Root --> Analyzer["ps2xAnalyzer/<br/>CMakeLists.txt"]
    Root --> Test["ps2xTest/<br/>CMakeLists.txt"]
    
    Recomp --> RecompLib["ps2_recomp_lib<br/>(Static Library)"]
    Recomp --> RecompExe["ps2_recomp<br/>(Executable)"]
    
    Runtime --> RuntimeLib["ps2_runtime<br/>(Static Library)"]
    Runtime --> Runner["ps2EntryRunner<br/>(Executable)"]
    
    Analyzer --> AnalyzerLib["ps2_analyzer_lib<br/>(Static Library)"]
    Analyzer --> AnalyzerExe["ps2_analyzer<br/>(Executable)"]
    
    Test --> TestExe["ps2x_tests<br/>(Executable)"]
    
    RecompLib --> AnalyzerLib
    RecompLib --> TestExe
    AnalyzerLib --> TestExe
    RuntimeLib --> TestExe
```

**Project Structure and Build Targets**

The root CMakeLists.txt detects ARM64 platforms and configures sse2neon automatically. Each subsystem produces library and/or executable targets with appropriate linkage.

Sources: [CMakeLists.txt:1-52](), [ps2xTest/CMakeLists.txt:1-34](), [ps2xAnalyzer/CMakeLists.txt:1-35]()

## Dependencies Management

The project manages external dependencies through different mechanisms depending on the component requirements.

### External Library Dependencies

| Library | Version | Usage | Fetch Method |
|---------|---------|-------|--------------|
| raylib | 5.5 | Graphics and windowing for runtime | FetchContent from GitHub |
| fmt | Latest | String formatting for analyzer | find_package (system) |

The `ps2xRuntime` subsystem uses FetchContent to automatically download and build raylib:

```cmake
FetchContent_Declare(
    raylib
    GIT_REPOSITORY "https://github.com/raysan5/raylib.git"
    GIT_TAG "5.5"
    GIT_PROGRESS TRUE
)
```

### Internal Component Dependencies

```mermaid
graph LR
    A["ps2_recomp"] --> B["ps2_analyzer"]
    C["ps2_runtime"] --> D["ps2EntryRunner"]
    
    subgraph "ps2xRecomp Headers"
        E["include/"]
    end
    
    subgraph "ps2xRuntime Headers"  
        F["include/"]
    end
    
    E --> B
    F --> D
    
    G["raylib"] --> C
    G --> D
    H["fmt::fmt"] --> B
```

**Internal Dependencies Flow**

Sources: [ps2xRuntime/CMakeLists.txt:33-39](), [ps2xAnalyzer/CMakeLists.txt:13-21]()

## Build Targets and Components

### ps2xRuntime Build Targets

The runtime subsystem produces two primary build artifacts:

**ps2_runtime Static Library**:
- Source files: `ps2_memory.cpp`, `ps2_runtime.cpp`, `ps2_stubs.cpp`, `ps2_syscalls.cpp`
- Provides core runtime functionality for executing recompiled PS2 code
- Links privately with raylib for system services

**ps2EntryRunner Executable**:
- Source files: `register_functions.cpp`, `main.cpp`
- Main executable that loads and runs recompiled PS2 applications
- Links with both `ps2_runtime` library and raylib

### ps2xAnalyzer Build Targets

**ps2_analyzer Executable**:
- Sources discovered via `GLOB_RECURSE` pattern matching in `src/` directory
- Command-line tool for analyzing PS2 ELF binaries
- Links with `fmt::fmt` for output formatting and `ps2_recomp` for ELF parsing

```mermaid
graph TB
    subgraph "Build Targets"
        A["ps2_runtime.a"] --> B["ps2EntryRunner"]
        C["ps2_analyzer"] 
        D["ps2_recomp.a"] --> C
    end
    
    subgraph "Source Files"
        E["ps2_memory.cpp"] --> A
        F["ps2_runtime.cpp"] --> A  
        G["ps2_stubs.cpp"] --> A
        H["ps2_syscalls.cpp"] --> A
        I["register_functions.cpp"] --> B
        J["main.cpp"] --> B
        K["src/*.cpp (GLOB)"] --> C
    end
    
    subgraph "External Links"
        L["raylib"] --> A
        L --> B
        M["fmt::fmt"] --> C
    end
```

**Build Targets and Source Mapping**

Sources: [ps2xRuntime/CMakeLists.txt:21-31](), [ps2xAnalyzer/CMakeLists.txt:7-11]()

## Configuration Requirements

### Compiler Requirements

All subsystems enforce consistent compilation standards:

- **CMake Version**: 3.20 minimum required
- **C++ Standard**: C++20 with `CMAKE_CXX_STANDARD_REQUIRED ON`
- **Language Support**: C++ only (no C sources)

### Build Configuration Options

The build system configures external dependencies with specific options to minimize build scope:

```cmake
set(BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(BUILD_GAMES OFF CACHE BOOL "" FORCE)
```

These settings disable unnecessary raylib components during the FetchContent build process.

Sources: [ps2xRuntime/CMakeLists.txt:5-6](), [ps2xRuntime/CMakeLists.txt:10-11](), [ps2xAnalyzer/CMakeLists.txt:4-5]()

## Build Process Workflow

### Development Build Process

```mermaid
flowchart TD
    A["mkdir build && cd build"] --> B["cmake .."]
    B --> C["make/ninja build"]
    C --> D["FetchContent Downloads"]
    D --> E["raylib Build"]
    E --> F["ps2_runtime Library Build"]
    F --> G["ps2EntryRunner Executable"]
    
    B --> H["fmt Package Discovery"]
    H --> I["ps2_recomp Dependency"]
    I --> J["ps2_analyzer Executable"]
    
    subgraph "Parallel Build Paths"
        direction TB
        F --> G
        I --> J
    end
```

**Standard Build Workflow**

### Installation Targets

The build system provides installation rules for distributing built components:

**ps2xRuntime Installation**:
- Library files installed to `lib/` destination
- Header files from `include/` installed to system include path

**ps2xAnalyzer Installation**:
- Executable installed to `bin/` destination for command-line access

Sources: [ps2xRuntime/CMakeLists.txt:41-48](), [ps2xAnalyzer/CMakeLists.txt:23-25]()

## Build Artifacts and Output Structure

### Generated Build Artifacts

The build system is configured to avoid common build artifacts through `.gitignore` patterns:

| Artifact Type | Pattern | Description |
|---------------|---------|-------------|
| Build directories | `/bin/`, `/intermediate/`, `build/`, `out/` | Compiled binaries and intermediate files |
| IDE files | `.vs/`, `.vscode/` | Visual Studio and VSCode configuration |
| Executable files | `*.exe` | Windows executables |
| Linker artifacts | `*.ilk`, `*.exp` | Incremental link files and export files |
| Log files | `*.log`, `*.tlog` | Build and link logs |

Sources: [.gitignore:1-13]()

---

