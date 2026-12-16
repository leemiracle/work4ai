<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/llama2.c · page 5 Build System · fetched 2026-11-26 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [build_msvc.bat](build_msvc.bat)

</details>



This document describes the build system for llama2.c, which handles the compilation of the C-based inference engines with various optimization options and platform support. The build system enables users to compile the code for different use cases, from debugging to high-performance inference across multiple operating systems.

For information about using the compiled inference engines, see [Using the Inference Engines](#2.4).

## Overview

The llama2.c build system is designed to be simple yet flexible, primarily utilizing a Makefile for Unix-based systems and a dedicated batch script for Windows with MSVC. The system provides various compilation targets optimized for different scenarios, including debug builds, highly optimized builds, and builds with multi-threading support.

```mermaid
flowchart TD
    subgraph "Build System Core"
        makefile["Makefile"]
        msvc["build_msvc.bat"]
    end

    subgraph "Source Files"
        run_c["run.c"]
        runq_c["runq.c"]
        win_c["win.c"]
    end

    subgraph "Build Targets"
        run["run (Basic)"]
        rundebug["rundebug (Debug)"]
        runfast["runfast (Optimized)"]
        runomp["runomp (OpenMP)"]
        win64["win64 (MinGW)"]
        msvc_build["MSVC Build"]
        rungnu["rungnu (GNU-compatible)"]
    end

    makefile --> run & rundebug & runfast & runomp & win64 & rungnu
    msvc --> msvc_build
    
    run_c --> run & rundebug & runfast & runomp & win64 & rungnu & msvc_build
    runq_c --> run & rundebug & runfast & runomp & win64 & rungnu & msvc_build
    win_c --> win64 & msvc_build
```

Sources: [Makefile:1-77](), [build_msvc.bat:1-2]()

## Compilation Targets

The build system provides several compilation targets to accommodate different use cases:

| Target | Description | Optimization Level | Features | Use Case |
|--------|-------------|-------------------|----------|----------|
| `run` | Basic build | -O3 | Standard math lib | General use |
| `rundebug` | Debug build | None (-g) | Debug symbols | Debugging, memory analysis |
| `runfast` | Fast build | -Ofast | Fast math | Performance critical applications |
| `runomp` | OpenMP build | -Ofast | Multi-threading | Multi-core systems |
| `win64` | Windows cross-compile | -Ofast | MinGW support | Windows deployment |
| `rungnu` | GNU standard build | -Ofast | GNU C11 compatibility | Older systems compatibility |
| `runompgnu` | GNU with OpenMP | -Ofast | GNU C11 + Multi-threading | Older multi-core systems |

```mermaid
flowchart LR
    subgraph "User Requirements"
        debugging["Debugging Needs"]
        performance["Performance Needs"]
        platform["Platform Constraints"]
        threads["Threading Requirements"]
    end

    subgraph "Build Target Selection"
        target["Select Appropriate Target"]
    end

    subgraph "Compilation"
        compile["Compile run.c/runq.c"]
    end

    subgraph "Output"
        run_exe["run executable"]
        runq_exe["runq executable"]
    end

    debugging --> target
    performance --> target
    platform --> target
    threads --> target
    target --> compile
    compile --> run_exe
    compile --> runq_exe
```

Sources: [Makefile:5-53]()

## Optimization Levels

The build system provides multiple optimization levels to balance between compilation speed, debugging capabilities, and runtime performance:

| Flag | Description | Compatibility | Performance Impact |
|------|-------------|---------------|-------------------|
| -O3 | Full optimization | Standard-compliant | High |
| -g | Debug symbols | Standard-compliant | Low, enables debugging |
| -Ofast | Aggressive optimization | May violate standards | Very high |
| -march=native | CPU-specific optimization | Hardware-specific | Further increased |

The default build uses `-O3` optimization, which provides a good balance between performance and standard compliance. The `-Ofast` flag enables more aggressive optimizations, including fast math operations that may not strictly conform to IEEE standards but can significantly improve performance for LLM inference.

Sources: [Makefile:17-29]()

## Platform Support

### Unix-based Systems (Linux/macOS)

The primary build system is the Makefile, which works on most Unix-based systems. It automatically compiles both the full-precision (`run.c`) and quantized (`runq.c`) inference engines:

```mermaid
flowchart TB
    subgraph "Unix Build Process"
        makefile["Makefile"]
        gcc["GCC/Clang Compiler"]
        run_c["run.c"]
        runq_c["runq.c"]
        math["Math Library (-lm)"]
        
        run_exe["run executable"]
        runq_exe["runq executable"]
    end
    
    makefile -->|"selects compiler"| gcc
    run_c -->|"source"| gcc
    runq_c -->|"source"| gcc
    math -->|"links"| gcc
    gcc -->|"compiles"| run_exe
    gcc -->|"compiles"| runq_exe
```

The Makefile is designed to work with both GCC and Clang compilers, defaulting to GCC but allowing override through the `CC` variable.

Sources: [Makefile:1-9]()

### Windows Support

Windows is supported through two different methods:

1. **MinGW cross-compilation**: The `win64` target uses MinGW to compile Windows executables from a Unix environment.
2. **Native MSVC compilation**: The `build_msvc.bat` script enables building directly on Windows using Microsoft Visual C++.

Both methods include the Windows compatibility layer (`win.c`) which provides POSIX-like functions for the Windows environment.

```mermaid
flowchart TD
    subgraph "Windows Build Options"
        direction LR
        
        subgraph "Cross-compilation (Unix)"
            mingw["MinGW Compiler"]
            win64_target["win64 target"]
        end
        
        subgraph "Native Windows"
            msvc["Microsoft Visual C++"]
            bat["build_msvc.bat"]
        end
    end
    
    subgraph "Source Files"
        run_c["run.c"]
        runq_c["runq.c"]
        win_c["win.c"]
    end
    
    subgraph "Output"
        run_exe["run.exe"]
        runq_exe["runq.exe"]
    end
    
    win64_target --> mingw
    bat --> msvc
    
    run_c & win_c --> mingw
    run_c & win_c --> msvc
    runq_c & win_c --> mingw
    runq_c & win_c --> msvc
    
    mingw --> run_exe & runq_exe
    msvc --> run_exe & runq_exe
```

Sources: [Makefile:39-42](), [build_msvc.bat:1-2]()

## Multi-threading Support

The build system provides targets with OpenMP support for multi-threaded inference, which can significantly improve performance on multi-core systems:

| Target | OpenMP Support | Usage |
|--------|---------------|-------|
| `runomp` | Yes | Set `OMP_NUM_THREADS=N` before running |
| `runompgnu` | Yes (with GNU compatibility) | Set `OMP_NUM_THREADS=N` before running |
| MSVC build | Yes | Set `OMP_NUM_THREADS=N` before running |

OpenMP-enabled builds leverage multiple CPU cores to parallelize parts of the inference computation, particularly matrix operations.

Sources: [Makefile:31-37](), [Makefile:50-53](), [build_msvc.bat:1-2]()

## Testing Framework

The build system includes several targets for testing:

| Target | Description |
|--------|-------------|
| `test` | Runs all Python-based tests using pytest |
| `testc` | Runs only tests for the C implementation |
| `testcc` | Compiles and runs C-only tests without Python dependencies |

The testing framework ensures the correctness of the implementation across different compilation options and platforms.

```mermaid
flowchart LR
    subgraph "Testing Framework"
        test["test target (full test suite)"]
        testc["testc target (C-specific tests)"]
        testcc["testcc target (pure C tests)"]
    end
    
    subgraph "Test Tools"
        pytest["pytest"]
        test_c["test.c"]
    end
    
    test --> pytest
    testc --> pytest
    testcc --> test_c
    
    subgraph "Build Artifacts"
        run["run executable"]
        runq["runq executable"]
        testc_exe["testc executable"]
    end
    
    pytest -->|"tests"| run
    pytest -->|"tests"| runq
    test_c -->|"compiles to"| testc_exe
    testc_exe -->|"validates"| run
    testc_exe -->|"validates"| runq
```

Sources: [Makefile:55-71]()

## Usage Examples

### Basic Compilation

To compile the basic version of both inference engines:

```bash
make run
```

This will produce two executables: `run` (full-precision) and `runq` (quantized).

### Debug Build

For debugging or analysis with tools like Valgrind:

```bash
make rundebug
valgrind --leak-check=full ./run out/model.bin -n 3
```

### Multi-threaded Build

To compile with OpenMP support for multi-threading:

```bash
make runomp
OMP_NUM_THREADS=4 ./run out/model.bin
```

### Windows Build

Using MinGW for cross-compilation:

```bash
make win64
```

Using MSVC on Windows:

```cmd
build_msvc.bat
```

Sources: [Makefile:5-53](), [build_msvc.bat:1-2]()

## Relationship to Other System Components

The build system connects the model export process with the inference engine runtime:

```mermaid
flowchart LR
    subgraph "Model Export"
        export["export.py"]
        model_bin["model.bin (fp32)"]
        model_q_bin["model_q.bin (int8)"]
    end
    
    subgraph "Build System"
        makefile["Makefile"]
        msvc["build_msvc.bat"]
        run_c["run.c"]
        runq_c["runq.c"]
    end
    
    subgraph "Runtime"
        run_exe["run executable"]
        runq_exe["runq executable"]
        inference["Inference"]
    end
    
    export -->|"generates"| model_bin
    export -->|"generates"| model_q_bin
    
    makefile -->|"compiles"| run_c
    makefile -->|"compiles"| runq_c
    msvc -->|"compiles"| run_c
    msvc -->|"compiles"| runq_c
    
    run_c -->|"becomes"| run_exe
    runq_c -->|"becomes"| runq_exe
    
    model_bin -->|"loaded by"| run_exe
    model_q_bin -->|"loaded by"| runq_exe
    
    run_exe -->|"performs"| inference
    runq_exe -->|"performs"| inference
```

Sources: [Makefile:1-77](), [build_msvc.bat:1-2]()

## Conclusion

The llama2.c build system balances simplicity with flexibility, providing a range of compilation options to support different use cases and platforms. It enables users to optimize for debugging, performance, or compatibility depending on their specific requirements.

---

