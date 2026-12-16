<!-- source: DeepWiki mcp.deepwiki.com · repo WebAssembly/wabt · page 4 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [include/wabt/interp/interp-math.h](include/wabt/interp/interp-math.h)
- [scripts/gen-emscripten-exported-json.py](scripts/gen-emscripten-exported-json.py)
- [scripts/sha256sum.py](scripts/sha256sum.py)
- [src/config.cc](src/config.cc)
- [src/config.h.in](src/config.h.in)
- [src/interp/interp-wasi.cc](src/interp/interp-wasi.cc)
- [src/interp/wasi_api.def](src/interp/wasi_api.def)
- [src/option-parser.cc](src/option-parser.cc)
- [src/test-option-parser.cc](src/test-option-parser.cc)
- [test/binary/bad-data-size.txt](test/binary/bad-data-size.txt)
- [test/gen-spec-wast.py](test/gen-spec-wast.py)
- [test/interp/start-failure.txt](test/interp/start-failure.txt)
- [test/too-many-arguments.txt](test/too-many-arguments.txt)
- [test/wasi/clock.txt](test/wasi/clock.txt)
- [test/wasi/oob_trap.txt](test/wasi/oob_trap.txt)

</details>



The WABT Build System is designed to facilitate compiling the WebAssembly Binary Toolkit across multiple platforms with various configurations. This document describes the structure and usage of the build system, covering both CMake configurations and the convenience Makefile wrapper.

## Overview

WABT uses CMake as its primary build system with a Makefile wrapper for convenience. The build system supports:

- Multiple compilers (GCC, Clang, MSVC)
- Various build configurations (Debug, Release)
- Sanitizer options (ASAN, MSAN, LSAN, UBSAN)
- Platform-specific optimizations
- Emscripten compilation for web deployment
- Automated testing

```mermaid
flowchart TD
    subgraph "User Entry Points"
        UserMake["make (Makefile)"]
        UserCMake["CMake direct"]
    end

    subgraph "Build System Core"
        CMakeConfig["CMake Configuration"]
        NinjaGen["Ninja Build Files"]
        MakeGen["Make Build Files"]
        CMakeGeneric["Other CMake Generators"]
    end

    subgraph "Compilers"
        GCC["GCC"]
        Clang["Clang"]
        MSVC["MSVC"]
        Emscripten["Emscripten"]
    end

    subgraph "Build Products"
        WabtLib["libwabt.a/wabt.lib"]
        WasmRTLib["wasm-rt-impl"]
        Executables["Command-line Tools"]
        TestBinaries["Test Programs"]
    end

    UserMake --> CMakeConfig
    UserCMake --> CMakeConfig
    
    CMakeConfig --> NinjaGen
    CMakeConfig --> MakeGen
    CMakeConfig --> CMakeGeneric
    
    NinjaGen --> GCC
    NinjaGen --> Clang
    NinjaGen --> MSVC
    NinjaGen --> Emscripten
    MakeGen --> GCC
    MakeGen --> Clang
    CMakeGeneric --> MSVC
    
    GCC --> WabtLib
    GCC --> WasmRTLib
    GCC --> Executables
    GCC --> TestBinaries
    Clang --> WabtLib
    Clang --> WasmRTLib
    Clang --> Executables
    Clang --> TestBinaries
    MSVC --> WabtLib
    MSVC --> WasmRTLib
    MSVC --> Executables
    MSVC --> TestBinaries
    Emscripten --> WabtLib
```

Sources: [CMakeLists.txt:1-879](), [Makefile:1-178](), [README.md:96-186]()

## CMake Configuration

The core build system is defined in `CMakeLists.txt`, which controls the entire build process.

### Project Definition

WABT requires CMake 3.16 or newer and defines itself as a C++ project requiring C++17 support:

```mermaid
flowchart TD
    CMakeMinVer["cmake_minimum_required(3.16)"]
    ProjectDef["project(WABT VERSION 1.0.37)"]
    CppStd["C++17 Required"]
    CompileFlags["Platform-specific Compile Flags"]
    
    CMakeMinVer --> ProjectDef
    ProjectDef --> CppStd
    CppStd --> CompileFlags
```

Sources: [CMakeLists.txt:17-24]()

### Build Targets

The CMake configuration defines several key targets:

1. `wabt` - The core static library
2. `wasm-rt-impl` - WebAssembly runtime implementation library for wasm2c
3. Command-line tools (when `BUILD_TOOLS` is enabled)
4. Test binaries (when `BUILD_TESTS` is enabled)

```mermaid
flowchart TD
    WabtLibrary["wabt (static library)"]
    WasmRTLib["wasm-rt-impl (static library)"]
    
    subgraph "Command-line Tools"
        Wat2Wasm["wat2wasm"]
        Wasm2Wat["wasm2wat"]
        Wasm2c["wasm2c"]
        WasmStats["wasm-stats"]
        WasmObjdump["wasm-objdump"]
        WasmInterp["wasm-interp"]
        SpectestInterp["spectest-interp"]
        WatDesugar["wat-desugar"]
        WasmValidate["wasm-validate"]
        WasmStrip["wasm-strip"]
        WasmDecompile["wasm-decompile"]
        Wast2Json["wast2json"]
    end
    
    subgraph "Test Targets"
        HexfloatTest["hexfloat_test"]
        WabtUnitTests["wabt-unittests"]
        RunTests["run-tests"]
        RunUnitTests["run-unittests"]
        CApiTests["run-c-api-tests"]
    end
    
    WabtLibrary --> Wat2Wasm
    WabtLibrary --> Wasm2Wat
    WabtLibrary --> Wasm2c
    WabtLibrary --> WasmStats
    WabtLibrary --> WasmObjdump
    WabtLibrary --> WasmInterp
    WabtLibrary --> SpectestInterp
    WabtLibrary --> WatDesugar
    WabtLibrary --> WasmValidate
    WabtLibrary --> WasmStrip
    WabtLibrary --> WasmDecompile
    WabtLibrary --> Wast2Json
    
    WabtLibrary --> HexfloatTest
    WabtLibrary --> WabtUnitTests
    
    HexfloatTest --> RunUnitTests
    WabtUnitTests --> RunUnitTests
    RunUnitTests --> CApiTests
    CApiTests --> RunTests
```

Sources: [CMakeLists.txt:292-643](), [CMakeLists.txt:702-753]()

### Build Options

The CMake configuration provides numerous build options that control which components are built and how they're built:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_TESTS` | ON | Build GTest-based tests |
| `USE_SYSTEM_GTEST` | OFF | Use system GTest instead of building it |
| `BUILD_TOOLS` | ON | Build WABT command-line tools |
| `BUILD_FUZZ_TOOLS` | OFF | Build tools for fuzzing |
| `BUILD_LIBWASM` | ON | Build libwasm |
| `USE_ASAN` | OFF | Use Address Sanitizer |
| `USE_MSAN` | OFF | Use Memory Sanitizer |
| `USE_LSAN` | OFF | Use Leak Sanitizer |
| `USE_UBSAN` | OFF | Use Undefined Behavior Sanitizer |
| `CODE_COVERAGE` | OFF | Build with code coverage enabled |
| `WITH_EXCEPTIONS` | OFF | Build with exceptions enabled |
| `WERROR` | OFF | Treat warnings as errors |
| `WITH_WASI` | OFF | Build with WASI support via uvwasi |
| `USE_INTERNAL_SHA256` | OFF | Use internal PicoSHA2 instead of OpenSSL |

Sources: [CMakeLists.txt:61-77]()

## Makefile Wrapper

The top-level Makefile provides a simpler interface to the CMake build system, allowing quick access to common build configurations.

### Directory Structure

The Makefile creates a structured output directory hierarchy:

```
out/
├── clang/              # Clang compiler builds
│   ├── Debug/          # Debug build type
│   │   ├── normal/     # Standard configuration
│   │   ├── asan/       # Address Sanitizer
│   │   ├── msan/       # Memory Sanitizer
│   │   └── ...         # Other configurations
│   └── Release/        # Release build type
│       └── ...
├── gcc/                # GCC compiler builds
│   └── ...
├── emscripten/         # Emscripten compiler builds
│   └── ...
└── ...
```

Sources: [Makefile:34-48]()

### Makefile Targets

The Makefile provides combinations of compiler, build type, and configuration:

```mermaid
flowchart TD
    subgraph "Compiler Options"
        GCC["gcc"]
        GCC_I686["gcc-i686"]
        Clang["clang"]
        Clang_I686["clang-i686"]
        Emscripten["emscripten"]
    end
    
    subgraph "Build Types"
        Debug["-debug"]
        Release["-release"]
    end
    
    subgraph "Configurations"
        Normal[""]
        ASAN["-asan"]
        MSAN["-msan"]
        LSAN["-lsan"]
        UBSAN["-ubsan"]
        Fuzz["-fuzz"]
        Cov["-cov"]
        NoTests["-no-tests"]
    end
    
    GCC --> Debug & Release
    GCC_I686 --> Debug & Release
    Clang --> Debug & Release
    Clang_I686 --> Debug & Release
    Emscripten --> Debug & Release
    
    Debug & Release --> Normal & ASAN & MSAN & LSAN & UBSAN & Fuzz & Cov & NoTests
    
    Normal & ASAN & MSAN & LSAN & UBSAN & Fuzz & Cov & NoTests --> BuildTarget["Build Target Example: clang-debug-asan"]
```

The full target name combines compiler, build type, and configuration. For example:
- `make clang-debug` - Debug build with Clang
- `make gcc-release-asan` - Release build with GCC and Address Sanitizer
- `make emscripten-release` - Release build with Emscripten

Sources: [Makefile:159-177](), [README.md:135-150]()

## Building on Different Platforms

### Linux and macOS

On Linux and macOS, you can build using either the Makefile or CMake directly:

Using the Makefile:
```bash
make                    # Default build (clang-debug)
make clang-release      # Release build with Clang
make gcc-debug-lsan     # Debug build with GCC and Leak Sanitizer
```

Using CMake directly:
```bash
mkdir build
cd build
cmake ..
cmake --build .
```

Sources: [README.md:96-150]()

### Windows

On Windows, CMake is typically used directly:

```bash
mkdir build
cd build
cmake .. -DCMAKE_BUILD_TYPE=DEBUG -DCMAKE_INSTALL_PREFIX=..\ -G "Visual Studio 16 2019"
cmake --build . --config DEBUG --target install
```

Visual Studio 2017 and later include CMake integration, allowing you to open the WABT directory directly.

Sources: [README.md:152-194]()

### Emscripten

The build system supports Emscripten to compile WABT for the web:

```mermaid
flowchart TD
    EmscriptenBuild["Emscripten Build Process"]
    WabtJS["libwabt.js"]
    HTMLDemo["Web Demo Files"]
    
    EmscriptenBuild --> WabtJS
    WabtJS --> HTMLDemo
```

To build with Emscripten:
```bash
make emscripten-release
```

This creates JavaScript modules in the `out/emscripten/Release/` directory.

Sources: [CMakeLists.txt:808-843](), [README.md:30-36]()

## Testing

The build system includes comprehensive testing support:

```mermaid
flowchart TD
    subgraph "Test Binaries"
        WabtUnitTests["wabt-unittests"]
        HexfloatTest["hexfloat_test"]
    end
    
    subgraph "Test Runner Scripts"
        RunTests["run-tests.py"]
        RunCApiTests["run-c-api-examples.py"]
    end
    
    subgraph "Test Targets"
        RunUnitTestsTarget["run-unittests"]
        RunTestsTarget["run-tests"]
        RunCApiTestsTarget["run-c-api-tests"]
        CheckTarget["check"]
    end
    
    WabtUnitTests --> RunUnitTestsTarget
    RunTests --> RunTestsTarget
    RunCApiTests --> RunCApiTestsTarget
    
    RunUnitTestsTarget --> CheckTarget
    RunTestsTarget --> CheckTarget
    RunCApiTestsTarget --> CheckTarget
```

To run all tests:
```bash
make check              # Run all tests
make test-clang-debug   # Run tests for clang-debug configuration
```

For sanitizer builds, there are specific test targets:
```bash
make test-asan          # Run tests with Address Sanitizer
```

Sources: [CMakeLists.txt:730-753](), [README.md:300-342]()

## Installing WABT

The build system provides installation targets that copy the built tools to standard system locations:

```mermaid
flowchart TD
    InstallTarget["install target"]
    
    subgraph "Installation Components"
        Runtime["wabt-runtime (executables)"]
        Development["wabt-development (libraries, headers)"]
        Documentation["wabt-documentation (man pages)"]
    end
    
    InstallTarget --> Runtime
    InstallTarget --> Development
    InstallTarget --> Documentation
```

To install WABT:
```bash
cmake --build . --target install
```

The build system also generates CMake package configuration files, allowing WABT to be easily consumed in other CMake projects through `find_package(wabt)`.

Sources: [CMakeLists.txt:793-877]()

## Advanced Build Options

### Sanitizers

The build system supports various sanitizers to detect runtime issues:

| Sanitizer | Purpose | Usage |
|-----------|---------|-------|
| ASAN | Address Sanitizer - finds memory errors | `make clang-debug-asan` |
| MSAN | Memory Sanitizer - finds uninitialized reads | `make clang-debug-msan` |
| LSAN | Leak Sanitizer - finds memory leaks | `make clang-debug-lsan` |
| UBSAN | Undefined Behavior Sanitizer | `make clang-debug-ubsan` |

Sources: [CMakeLists.txt:221-255](), [README.md:305-323]()

### Fuzzing

For fuzzing WebAssembly binary parsing:

```bash
make clang-debug-fuzz
```

This builds fuzzing targets that can be used with LLVM's LibFuzzer.

Sources: [CMakeLists.txt:460-468](), [README.md:345-362]()

---

