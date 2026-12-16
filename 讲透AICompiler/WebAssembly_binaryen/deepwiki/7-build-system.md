<!-- source: DeepWiki mcp.deepwiki.com · repo WebAssembly/binaryen · page 7 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/create_release.yml](.github/workflows/create_release.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [check.py](check.py)
- [requirements-dev.txt](requirements-dev.txt)
- [scripts/auto_update_tests.py](scripts/auto_update_tests.py)
- [scripts/binaryen-lit.in](scripts/binaryen-lit.in)
- [scripts/clang-format-diff.sh](scripts/clang-format-diff.sh)
- [scripts/clang-tidy-diff.sh](scripts/clang-tidy-diff.sh)
- [scripts/emcc-tests.sh](scripts/emcc-tests.sh)
- [scripts/foreach.py](scripts/foreach.py)
- [scripts/port_passes_tests_to_lit.py](scripts/port_passes_tests_to_lit.py)
- [scripts/test/binaryenjs.py](scripts/test/binaryenjs.py)
- [scripts/test/shared.py](scripts/test/shared.py)
- [scripts/test/wasm2js.py](scripts/test/wasm2js.py)
- [scripts/test/wasm_opt.py](scripts/test/wasm_opt.py)
- [src/analysis/CMakeLists.txt](src/analysis/CMakeLists.txt)
- [src/asmjs/CMakeLists.txt](src/asmjs/CMakeLists.txt)
- [src/cfg/CMakeLists.txt](src/cfg/CMakeLists.txt)
- [src/emscripten-optimizer/CMakeLists.txt](src/emscripten-optimizer/CMakeLists.txt)
- [src/interpreter/CMakeLists.txt](src/interpreter/CMakeLists.txt)
- [src/ir/CMakeLists.txt](src/ir/CMakeLists.txt)
- [src/passes/RemoveStart.cpp](src/passes/RemoveStart.cpp)
- [src/support/CMakeLists.txt](src/support/CMakeLists.txt)
- [src/wasm/CMakeLists.txt](src/wasm/CMakeLists.txt)
- [test/lit/binary/dylink.test](test/lit/binary/dylink.test)
- [test/lit/binary/dylink.test.wasm](test/lit/binary/dylink.test.wasm)
- [test/lit/lit.cfg.py](test/lit/lit.cfg.py)
- [test/lit/passes/merge-similar-functions_recursion.wast](test/lit/passes/merge-similar-functions_recursion.wast)
- [test/lit/passes/remove-unused-brs_all-features.wast](test/lit/passes/remove-unused-brs_all-features.wast)
- [test/lit/passes/untee.wast](test/lit/passes/untee.wast)
- [third_party/CMakeLists.txt](third_party/CMakeLists.txt)

</details>



This document explains how to build Binaryen from source, the available configuration options, and the structure of the build system itself. It covers the process of configuring, compiling, and packaging the Binaryen compiler and toolchain infrastructure.

## Build System Overview

Binaryen uses CMake as its build system. The build system supports multiple platforms (Linux, macOS, Windows) and can produce both native binaries and WebAssembly/JavaScript libraries.

### System Architecture

The following diagram illustrates the relationship between the CMake configuration files, build options, third-party dependencies, and the resulting build targets.

```mermaid
graph TD
    subgraph "Build Configuration Files"
        CMakeLists["CMakeLists.txt"]
        ConfigH["config.h.in"]
        ThirdPartyCMake["third_party/CMakeLists.txt"]
        SubdirCMake["src/*/CMakeLists.txt"]
    end
    
    subgraph "Build Options"
        CoreOptions["Core Build Options"]
        FeatureOptions["Feature Options"]
        PlatformOptions["Platform-Specific Options"]
        CompilerFlags["Compiler Flags"]
    end
    
    subgraph "Build Targets"
        LibBinaryen["libbinaryen"]
        WasmOpt["wasm-opt"]
        WasmAs["wasm-as"]
        WasmDis["wasm-dis"]
        Wasm2JS["wasm2js"]
        BinaryenJS["binaryen.js/binaryen_wasm"]
        Tests["Test Targets"]
    end
    
    subgraph "Third-Party Dependencies"
        GoogleTest["GoogleTest"]
        LLVMDwarf["LLVM DWARF"]
        FuzzTest["FuzzTest"]
        MiMalloc["MiMalloc"]
    end
    
    CMakeLists --> CoreOptions
    CMakeLists --> FeatureOptions
    CMakeLists --> PlatformOptions
    CMakeLists --> CompilerFlags
    CMakeLists --> ConfigH
    CMakeLists --> ThirdPartyCMake
    CMakeLists --> SubdirCMake
    
    CoreOptions --> LibBinaryen
    FeatureOptions --> LibBinaryen
    PlatformOptions --> LibBinaryen
    
    ThirdPartyCMake --> GoogleTest
    ThirdPartyCMake --> LLVMDwarf
    ThirdPartyCMake --> FuzzTest
    ThirdPartyCMake --> MiMalloc
    
    GoogleTest --> Tests
    FuzzTest --> Tests
    
    LibBinaryen --> WasmOpt
    LibBinaryen --> WasmAs
    LibBinaryen --> WasmDis
    LibBinaryen --> Wasm2JS
    LibBinaryen --> BinaryenJS
    LibBinaryen --> Tests
```

Sources: [CMakeLists.txt:1-113](), [third_party/CMakeLists.txt:1-40]()

## CMake Build System Components

The build system consists of several key files:

1.  **Main CMakeLists.txt**: Defines the project, options, compiler flags, and targets. [CMakeLists.txt:1-113]()
2.  **config.h.in**: Template for generating configuration-specific header. [CMakeLists.txt:113-113]()
3.  **Subdirectory CMakeLists.txt files**: Configure sources for different subsystems. For example, `src/ir/CMakeLists.txt` defines `ir_SOURCES`. [src/ir/CMakeLists.txt:1-32]()
4.  **Helper functions**: Utility functions for consistent configuration. [CMakeLists.txt:122-181]()

### Build Configuration Logic

The build system maps high-level options to specific compiler and linker configurations.

```mermaid
graph LR
    subgraph "Logic Entities"
        OptionAssert["BYN_ENABLE_ASSERTIONS"]
        OptionLTO["BYN_ENABLE_LTO"]
        OptionShared["BUILD_SHARED_LIBS"]
        Standard["REQUIRED_CXX_STANDARD"]
    end

    subgraph "Code Implementation"
        SetAssert["if(BYN_ENABLE_ASSERTIONS)"]
        SetLTO["set(CMAKE_INTERPROCEDURAL_OPTIMIZATION ON)"]
        SetCXX["set(CMAKE_CXX_STANDARD 20)"]
    end

    OptionAssert --> SetAssert
    OptionLTO --> SetLTO
    Standard --> SetCXX
```

Sources: [CMakeLists.txt:14-22](), [CMakeLists.txt:30-40](), [CMakeLists.txt:55-60]()

### Helper Functions

The build system defines several helper functions to manage platform-specific details:

| Function | Purpose | Location |
| :--- | :--- | :--- |
| `add_compile_flag` | Add flags to C/C++ compilation | [CMakeLists.txt:122-132]() |
| `add_debug_compile_flag` | Add debug-only flags | [CMakeLists.txt:134-141]() |
| `add_nondebug_compile_flag` | Add release-only flags | [CMakeLists.txt:143-150]() |
| `add_link_flag` | Add linker flags | [CMakeLists.txt:152-157]() |
| `binaryen_setup_rpath` | Configure RPATH settings | [CMakeLists.txt:159-181]() |

Sources: [CMakeLists.txt:122-181]()

## Build Configuration Options

Binaryen's build system provides numerous configuration options that control features, optimizations, and build targets.

### Core Build Options

| Option | Default | Description |
| :--- | :--- | :--- |
| `REQUIRED_CXX_STANDARD` | 20 | The C++ standard required (C++20). [CMakeLists.txt:14-16]() |
| `BUILD_TOOLS` | ON | Build command-line tools. [CMakeLists.txt:47-47]() |
| `BUILD_TESTS` | ON | Build GTest-based tests. [CMakeLists.txt:42-42]() |
| `INSTALL_LIBS` | ON | Install libraries along with tools. [CMakeLists.txt:71-71]() |
| `CMAKE_BUILD_TYPE` | Release | Build type (Debug, Release, etc.). [CMakeLists.txt:23-26]() |
| `BYN_ENABLE_LTO` | OFF/ON | Build with Link-Time Optimization. [CMakeLists.txt:32-39]() |
| `BYN_ENABLE_ASSERTIONS` | ON | Enable assertions even in release builds. [CMakeLists.txt:30-30]() |
| `BUILD_SHARED_LIBS` | ON | Build using shared libraries (OFF on MSVC/Emscripten). [CMakeLists.txt:55-60]() |

### Feature and Extension Options

| Option | Default | Description |
| :--- | :--- | :--- |
| `BUILD_LLVM_DWARF` | ON | Enable full DWARF support (OFF for Emscripten). [CMakeLists.txt:49-53]() |
| `BUILD_FUZZTEST` | OFF | Build fuzztest-based tests and fuzzers. [CMakeLists.txt:44-44]() |
| `BUILD_MIMALLOC` | OFF | Build with mimalloc allocator for performance. [CMakeLists.txt:68-68]() |
| `BUILD_EMSCRIPTEN_TOOLS_ONLY` | OFF | Build only tools needed by Emscripten. [CMakeLists.txt:74-74]() |

### Emscripten-Specific Options

| Option | Default | Description |
| :--- | :--- | :--- |
| `EMSCRIPTEN_ENABLE_WASM_EH` | OFF | Enable Wasm Exception Handling. [CMakeLists.txt:83-83]() |
| `EMSCRIPTEN_ENABLE_PTHREADS` | OFF | Enable pthreads in Emscripten build. [CMakeLists.txt:88-88]() |
| `EMSCRIPTEN_ENABLE_WASM64` | OFF | Enable memory64 in Emscripten build. [CMakeLists.txt:85-85]() |
| `JS_OF_OCAML` | OFF | Build binaryen.js for js_of_ocaml. [CMakeLists.txt:77-77]() |

Sources: [CMakeLists.txt:14-94]()

## Build Process

The build process is orchestrated through CMake and validated by a Python-based test runner.

### Build Workflow Diagram

```mermaid
graph TD
    subgraph "Configuration Phase"
        CMake["cmake -S . -B out"]
        Detect["Detect OS & Arch"]
        StandardCheck["Check C++20 Support"]
    end
    
    subgraph "Build Phase"
        Compile["cmake --build out"]
        GenParser["scripts/gen-s-parser.py"]
        Link["Link libbinaryen & tools"]
    end
    
    subgraph "Validation Phase"
        CheckPy["python3 check.py"]
        Lit["binaryen-lit"]
        VersionTest["run_version_tests()"]
    end
    
    CMake --> Detect
    Detect --> StandardCheck
    StandardCheck --> Compile
    Compile --> GenParser
    GenParser --> Link
    Link --> CheckPy
    CheckPy --> Lit
    CheckPy --> VersionTest
```

Sources: [CMakeLists.txt:1-113](), [check.py:1-68](), [.github/workflows/ci.yml:49-128]()

### Building Binaryen

#### Prerequisites
- **CMake**: 3.16.3 or later. [CMakeLists.txt:3]()
- **Compiler**: C++20 support is required. [CMakeLists.txt:14](), [scripts/test/shared.py:30]()
- **Python**: 3.10 or later for the test runner. [check.py:31]()

#### Basic Build Steps
1.  **Configure**:
    `cmake -S . -B build -DCMAKE_BUILD_TYPE=Release`
2.  **Build**:
    `cmake --build build`
3.  **Test**:
    `python3 check.py --binaryen-bin=build/bin`

Sources: [CMakeLists.txt:3-26](), [check.py:31](), [.github/workflows/ci.yml:95-128]()

## Library and Tool Targets

The build system organizes source files into logical targets.

### Target Source Organization

| Directory | Content / Role | Citation |
| :--- | :--- | :--- |
| `src/ir/` | IR representation and utilities | [src/ir/CMakeLists.txt:1-32]() |
| `src/wasm/` | Binary format, parsing, and types | [src/wasm/CMakeLists.txt:1-20]() |
| `src/analysis/` | CFG and data flow analysis | [src/analysis/CMakeLists.txt]() |
| `src/passes/` | Optimization and transformation passes | [src/passes/RemoveStart.cpp]() |
| `src/support/` | Common utilities | [src/support/CMakeLists.txt]() |

### Command-Line Tools
The primary tools built are:
- `wasm-opt`: The main optimizer. [scripts/test/wasm_opt.py:24]()
- `wasm-dis`: Disassembler. [check.py:70]()
- `wasm-as`: Assembler. [check.py:154]()
- `wasm2js`: Wasm to JS converter. [scripts/test/wasm2js.py:60]()
- `wasm-reduce`: Test case reducer. [check.py:143]()
- `wasm-metadce`: Meta-DCE tool. [check.py:129]()

Sources: [check.py:70-154](), [scripts/test/wasm_opt.py:24-90](), [scripts/test/wasm2js.py:60-139]()

## Continuous Integration and Release

Binaryen uses GitHub Actions for CI/CD, testing across multiple operating systems and configurations.

### CI Workflows
The `ci.yml` workflow performs:
- **Linting**: Ruff and Clang-format. [.github/workflows/ci.yml:18-42]()
- **Multi-OS Builds**: Ubuntu, macOS, Windows. [.github/workflows/ci.yml:51-58]()
- **Sanitizers**: ASan (AddressSanitizer). [.github/workflows/ci.yml:187-222]()
- **Fuzzing**: Integration with FuzzTest. [.github/workflows/ci.yml:159-184]()

### Release Process
The `create_release.yml` workflow triggers on tags to:
- Build release binaries for x86_64 and arm64. [.github/workflows/create_release.yml:41-42]()
- Build Alpine Linux binaries using `musl` and `mimalloc`. [.github/workflows/create_release.yml:113-153]()
- Package and upload artifacts with SHA256 sums. [.github/workflows/create_release.yml:66-109]()

Sources: [.github/workflows/ci.yml:1-222](), [.github/workflows/create_release.yml:1-184]()

---

