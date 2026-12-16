<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · page 2 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/deps.cmake](cmake/deps.cmake)
- [codon/util/serialize.h](codon/util/serialize.h)
- [codon/util/tser.h](codon/util/tser.h)
- [test/main.cpp](test/main.cpp)

</details>



The Codon build system is responsible for compiling the Codon compiler, runtime library, standard library, and associated tools from source code. It uses CMake as the primary build configuration system, CPM for C++ dependency management, and GitHub Actions for continuous integration and deployment. This page covers the build configuration, dependencies, build targets, CI/CD pipeline, and testing infrastructure.

For information about the runtime library's functionality, see [Runtime System](#8). For details about compiler internals, see [Compiler Core](#3).

---

## Build Configuration Overview

The build system is configured through CMake and produces multiple artifacts: the `codon` executable, the compiler library (`libcodonc.so`), the runtime library (`libcodonrt.so`), a Jupyter kernel library, and a test runner. The build supports multiple platforms (Linux x86_64/aarch64, macOS x86_64/arm64) and requires C++20 with LLVM 18.1.7.

**Build System Architecture**

```mermaid
graph TB
    subgraph "Build Configuration"
        CMake["CMakeLists.txt<br/>Project: Codon 0.19.4"]
        DepsCMake["cmake/deps.cmake<br/>CPM Dependency Manager"]
        ConfigH["cmake/config.h.in<br/>Version Configuration"]
        
        CMake --> DepsCMake
        CMake --> ConfigH
    end
    
    subgraph "External Dependencies"
        LLVM["LLVM 18.1.7<br/>find_package"]
        CPMDeps["CPM-Managed Dependencies"]
        
        Peglib["peglib<br/>PEG parser"]
        Fmt["fmt 11.1.0<br/>Formatting"]
        GC["bdwgc 8.0.5<br/>Boehm GC"]
        RE2["re2<br/>Regex engine"]
        Zlib["zlibng 2.0.5<br/>Compression"]
        BZ2["bz2 1.0.8<br/>bzip2"]
        XZ["xz 5.2.5<br/>LZMA"]
        Backtrace["libbacktrace<br/>Stack traces"]
        Highway["highway 1.2.0<br/>SIMD"]
        FastFloat["fast_float 6.1.1<br/>Float parsing"]
        OpenBLAS["OpenBLAS 0.3.29<br/>Linux only"]
        TOML["tomlplusplus 3.2.0<br/>Config parsing"]
        Semver["semver 0.3.0<br/>Version handling"]
        
        CPMDeps --> Peglib
        CPMDeps --> Fmt
        CPMDeps --> GC
        CPMDeps --> RE2
        CPMDeps --> Zlib
        CPMDeps --> BZ2
        CPMDeps --> XZ
        CPMDeps --> Backtrace
        CPMDeps --> Highway
        CPMDeps --> FastFloat
        CPMDeps --> OpenBLAS
        CPMDeps --> TOML
        CPMDeps --> Semver
        
        DepsCMake --> CPMDeps
    end
    
    subgraph "Generated Sources"
        Peg2Cpp["peg2cpp<br/>Tool executable"]
        CodonRules["codon_rules.cpp<br/>From grammar.peg"]
        OMPRules["omp_rules.cpp<br/>From openmp.peg"]
        
        Peg2Cpp --> CodonRules
        Peg2Cpp --> OMPRules
    end
    
    subgraph "Build Targets"
        CodonRT["libcodonrt.so<br/>Runtime library"]
        CodonC["libcodonc.so<br/>Compiler library"]
        CodonExe["codon<br/>Main executable"]
        CodonJupyter["libcodon_jupyter.so<br/>Jupyter kernel"]
        CodonTest["codon_test<br/>Test runner"]
        StdlibRC["codon-stdlib<br/>Embedded resources"]
        
        CodonRules --> CodonC
        OMPRules --> CodonC
        StdlibRC --> CodonC
        
        GC --> CodonRT
        RE2 --> CodonRT
        Zlib --> CodonRT
        BZ2 --> CodonRT
        XZ --> CodonRT
        Backtrace --> CodonRT
        Highway --> CodonRT
        OpenBLAS --> CodonRT
        
        CodonRT --> CodonC
        LLVM --> CodonC
        Fmt --> CodonC
        Peglib --> CodonC
        TOML --> CodonC
        Semver --> CodonC
        FastFloat --> CodonC
        
        CodonC --> CodonExe
        CodonC --> CodonTest
        Fmt --> CodonExe
    end
    
    CMake --> Peg2Cpp
    CMake --> CodonRT
    CMake --> CodonC
    CMake --> CodonExe
    CMake --> CodonJupyter
    CMake --> CodonTest
    CMake --> StdlibRC
```

Sources: [CMakeLists.txt:1-552](), [cmake/deps.cmake:1-182]()

---

## CMake Project Configuration

The root `CMakeLists.txt` defines the Codon project with version 0.19.4 and configures the build environment.

### Project Metadata

| Property | Value | Source |
|----------|-------|--------|
| Project Name | Codon | [CMakeLists.txt:2-6]() |
| Version | 0.19.4 | [CMakeLists.txt:4]() |
| JIT Python Version | 0.4.4 | [CMakeLists.txt:7]() |
| C++ Standard | C++20 | [CMakeLists.txt:17]() |
| Homepage | https://github.com/exaloop/codon | [CMakeLists.txt:5]() |

The version information is configured into header and Python files:
- [CMakeLists.txt:8-9](): Generates `codon/config/config.h` from `cmake/config.h.in`
- [CMakeLists.txt:10-11](): Generates `jit/codon/version.py` from `cmake/config.py.in`

### Compiler Flags

The build system sets different compiler flags based on the compiler and build type:

```mermaid
graph LR
    subgraph "Compiler Detection"
        DetectCompiler["CMAKE_CXX_COMPILER_ID"]
        IsClang{"Clang?"}
        IsGCC["GCC/Other"]
        
        DetectCompiler --> IsClang
        IsClang -->|Yes| ClangFlags
        IsClang -->|No| IsGCC
    end
    
    subgraph "Compiler Flags"
        ClangFlags["Clang Flags:<br/>-pedantic<br/>-fvisibility-inlines-hidden<br/>-Wno-return-type-c-linkage<br/>-Wno-gnu-zero-variadic-macro-arguments<br/>-Wno-deprecated-declarations"]
        GCCFlags["GCC Flags:<br/>-Wno-return-type"]
    end
    
    subgraph "Build Type Flags"
        BuildType{"Build Type"}
        DebugFlags["Debug:<br/>-g<br/>-fno-limit-debug-info (Clang)"]
        ReleaseFlags["Release:<br/>-O3"]
        
        BuildType -->|Debug| DebugFlags
        BuildType -->|Release| ReleaseFlags
    end
```

Sources: [CMakeLists.txt:17-30]()

### RPATH Configuration

The build uses `CMAKE_BUILD_WITH_INSTALL_RPATH` to embed relative runtime paths, making the installation relocatable:

| Platform | RPATH Configuration |
|----------|---------------------|
| macOS | `@loader_path;@loader_path/../lib/codon` |
| Linux | `$ORIGIN:$ORIGIN/../lib/codon` |

Sources: [CMakeLists.txt:47-52]()

---

## Dependency Management with CPM

The build system uses CPM (CMake Package Manager) version 0.40.8 to automatically download and configure external dependencies. The CPM script is downloaded at configure time if not already present.

**Dependency Resolution Flow**

```mermaid
graph TB
    ConfigureTime["CMake Configure Time"]
    CPMDownload{"CPM.cmake exists?"}
    DownloadCPM["Download CPM 0.40.8<br/>from GitHub"]
    IncludeCPM["Include CPM.cmake"]
    
    ConfigureTime --> CPMDownload
    CPMDownload -->|No| DownloadCPM
    CPMDownload -->|Yes| IncludeCPM
    DownloadCPM --> IncludeCPM
    
    IncludeCPM --> CPMAddPackages
    
    subgraph CPMAddPackages["CPMAddPackage Calls"]
        Peglib_Call["peglib<br/>exaloop/cpp-peglib:codon"]
        Fmt_Call["fmt<br/>fmtlib/fmt:11.1.0"]
        TOML_Call["tomlplusplus<br/>marzer/tomlplusplus:v3.2.0"]
        Semver_Call["semver<br/>Neargye/semver:v0.3.0"]
        Zlib_Call["zlib-ng<br/>zlib-ng/zlib-ng:2.0.5"]
        XZ_Call["xz<br/>xz-mirror/xz:5.2.5"]
        BZ2_Call["bz2<br/>bzip2-1.0.8.tar.gz"]
        GC_Call["bdwgc<br/>exaloop/bdwgc:8.0.5"]
        Backtrace_Call["libbacktrace<br/>ianlancetaylor/libbacktrace"]
        RE2_Call["re2<br/>google/re2:2022-06-01"]
        FastFloat_Call["fast_float<br/>fastfloat/fast_float:v6.1.1"]
        OpenBLAS_Call["OpenBLAS<br/>OpenMathLib/OpenBLAS:v0.3.29"]
        Highway_Call["highway<br/>google/highway:1.2.0"]
    end
    
    CPMAddPackages --> BuildTargets["Available for Linking"]
```

Sources: [cmake/deps.cmake:1-182]()

### Key Dependencies

| Dependency | Version | Purpose | Build Options |
|------------|---------|---------|---------------|
| **peglib** | codon branch | PEG parser generator | `BUILD_TESTS OFF` |
| **fmt** | 11.1.0 | String formatting | `CMAKE_POSITION_INDEPENDENT_CODE ON`, `FMT_INSTALL ON` |
| **tomlplusplus** | v3.2.0 | TOML configuration parsing | Header-only |
| **semver** | v0.3.0 | Semantic versioning | Header-only |
| **zlibng** | 2.0.5 | Compression (zlib-compatible) | `ZLIB_COMPAT ON`, `ZLIB_ENABLE_TESTS OFF` |
| **xz** | 5.2.5 | LZMA compression | `BUILD_SHARED_LIBS OFF` |
| **bz2** | 1.0.8 | bzip2 compression | Custom build (static library) |
| **bdwgc** | 8.0.5 | Boehm garbage collector | `enable_threads ON`, `enable_large_config ON` |
| **libbacktrace** | Latest | Stack trace generation | Custom build configuration |
| **re2** | 2022-06-01 | Regular expression engine | `RE2_BUILD_TESTING OFF` |
| **fast_float** | v6.1.1 | Fast floating-point parsing | Header-only |
| **OpenBLAS** | v0.3.29 | Linear algebra (Linux only) | `DYNAMIC_ARCH ON`, `NUM_THREADS 64` |
| **highway** | 1.2.0 | SIMD operations | `HWY_ENABLE_CONTRIB ON` |

Sources: [cmake/deps.cmake:9-182]()

### Special Dependency Handling

**Boehm GC Configuration** [cmake/deps.cmake:78-92]():
- Threads enabled for concurrent collection
- Large configuration support for handling large heaps
- Thread-local allocation optimization
- Fork handling enabled

**libbacktrace Configuration** [cmake/deps.cmake:94-140]():
- Platform-specific configuration (ELF on Linux, Mach-O on macOS)
- Generates `backtrace-supported.h` and `config.h` at configure time
- Enables unwind tables and GNU extensions

**OpenBLAS** (Linux only) [cmake/deps.cmake:158-170]():
- Requires Fortran compiler
- Dynamic architecture detection
- Configured for up to 64 threads

---

## Build Targets

The build produces several libraries and executables. Below is a complete listing:

### Primary Build Targets

| Target | Type | Description | Output |
|--------|------|-------------|--------|
| **codon** | Executable | Command-line compiler tool | `codon` |
| **codonc** | Shared Library | Compiler library containing all compilation infrastructure | `libcodonc.so`/`.dylib` |
| **codonrt** | Shared Library | Runtime library with GC, exceptions, I/O | `libcodonrt.so`/`.dylib` |
| **codon_jupyter** | Shared Library | Jupyter kernel integration | `libcodon_jupyter.so`/`.dylib` |
| **codon_test** | Executable | Google Test test runner | `codon_test` |
| **peg2cpp** | Executable | PEG grammar to C++ converter (build tool) | `peg2cpp` |
| **codonfloat** | Static Library | Floating-point conversion routines | `libcodonfloat.a` |
| **codon-stdlib** | Resource Library | Embedded standard library files | (embedded in `libcodonc`) |

**Build Dependency Graph**

```mermaid
graph TD
    subgraph "Tool Targets"
        peg2cpp["peg2cpp<br/>Tool Executable"]
    end
    
    subgraph "Generated Sources"
        codon_rules["codon_rules.cpp<br/>grammar.peg → C++"]
        omp_rules["omp_rules.cpp<br/>openmp.peg → C++"]
    end
    
    subgraph "Support Libraries"
        codonfloat["codonfloat<br/>Static Library"]
        codon_stdlib["codon-stdlib<br/>Resource Library"]
    end
    
    subgraph "Core Libraries"
        codonrt["codonrt<br/>Runtime Shared Library"]
        codonc["codonc<br/>Compiler Shared Library"]
    end
    
    subgraph "Executables"
        codon["codon<br/>Main Executable"]
        codon_test["codon_test<br/>Test Runner"]
    end
    
    subgraph "Special Targets"
        codon_jupyter["codon_jupyter<br/>Jupyter Kernel"]
        headers["headers<br/>Custom Target"]
        libs["libs<br/>Custom Target"]
    end
    
    peg2cpp --> codon_rules
    peg2cpp --> omp_rules
    
    codon_rules --> codonc
    omp_rules --> codonc
    codon_stdlib --> codonc
    
    codonfloat --> codonrt
    codonrt --> codonc
    
    codonc --> codon
    codonc --> codon_test
    
    codonrt --> headers
    codonc --> headers
    
    codonrt --> libs
    codonc --> libs
```

Sources: [CMakeLists.txt:54-515]()

### Parser Generation

The build system generates C++ code from PEG grammar files using the `peg2cpp` tool:

1. **Build peg2cpp** [CMakeLists.txt:54-56](): A tool executable that converts PEG grammars to C++ parsers
2. **Generate codon_rules.cpp** [CMakeLists.txt:57-61](): Converts `codon/parser/peg/grammar.peg` to C++ parser code
3. **Generate omp_rules.cpp** [CMakeLists.txt:62-66](): Converts `codon/parser/peg/openmp.peg` to OpenMP parser code

These generated files are then compiled into the `codonc` library.

### Runtime Library (codonrt)

The runtime library contains core services required at program execution time:

**Runtime Library Components** [CMakeLists.txt:73-172]():

```mermaid
graph TB
    subgraph "Source Files"
        lib_h["codon/runtime/lib.h"]
        lib_cpp["codon/runtime/lib.cpp"]
        re_cpp["codon/runtime/re.cpp"]
        exc_cpp["codon/runtime/exc.cpp"]
        numpy_sort["codon/runtime/numpy/sort.cpp"]
        numpy_loops["codon/runtime/numpy/loops.cpp"]
        numpy_zmath["codon/runtime/numpy/zmath.cpp"]
    end
    
    subgraph "Static Dependencies"
        codonfloat["codonfloat<br/>Float conversions"]
        zlibstatic["zlibstatic"]
        gc["gc<br/>Boehm GC"]
        bz2["bz2"]
        liblzma["liblzma"]
        re2["re2"]
        hwy["hwy"]
        hwy_contrib["hwy_contrib"]
    end
    
    subgraph "System Libraries"
        libgfortran["libgfortran"]
        libquadmath["libquadmath"]
        libgcc["libgcc_s"]
        OpenBLAS["OpenBLAS<br/>(Linux)"]
        Accelerate["Accelerate<br/>(macOS)"]
    end
    
    subgraph "Linking Strategy"
        WholeArchive["Whole Archive Linking<br/>(forces all symbols)"]
        RegularLink["Regular Linking"]
    end
    
    lib_h --> codonrt
    lib_cpp --> codonrt
    re_cpp --> codonrt
    exc_cpp --> codonrt
    numpy_sort --> codonrt
    numpy_loops --> codonrt
    numpy_zmath --> codonrt
    
    codonfloat --> WholeArchive
    zlibstatic --> WholeArchive
    gc --> WholeArchive
    bz2 --> WholeArchive
    liblzma --> WholeArchive
    re2 --> WholeArchive
    hwy --> WholeArchive
    hwy_contrib --> WholeArchive
    OpenBLAS --> WholeArchive
    
    WholeArchive --> codonrt
    
    libgfortran --> RegularLink
    libquadmath --> RegularLink
    libgcc --> RegularLink
    Accelerate --> RegularLink
    
    RegularLink --> codonrt
    
    codonrt["libcodonrt.so<br/>Shared Library"]
```

**Platform-Specific Linking** [CMakeLists.txt:139-159]():
- **macOS**: Uses `-Wl,-force_load` to include all symbols; links with Accelerate framework
- **Linux**: Uses `-Wl,--whole-archive` and `-Wl,--no-whole-archive`; statically links OpenBLAS

**System Libraries** [CMakeLists.txt:106-131]():
The build requires system Fortran libraries. The `CODON_SYSTEM_LIBRARIES` environment variable must point to a directory containing:
- `libgfortran.so.5` (or `.dylib` on macOS)
- `libquadmath.so.0` (optional, x86_64 only)
- `libgcc_s.so.1` (or `.dylib` on macOS)

These are copied into the build directory using the `scripts/get_system_libs.sh` script.

Sources: [CMakeLists.txt:98-172]()

### Compiler Library (codonc)

The compiler library contains all compiler infrastructure: parsing, type checking, IR generation, optimization, and code generation.

**Compiler Library Structure** [CMakeLists.txt:174-440]():

| Component | File Count | Description |
|-----------|------------|-------------|
| Headers | 103 files | Public API in `CODON_HPPFILES` variable |
| Source Files | 100 files | Implementation in `CODON_CPPFILES` variable |
| Generated | 2 files | `codon_rules.cpp`, `omp_rules.cpp` |
| Embedded Resources | ~200 files | Standard library `.codon` files via CMakeRC |

The standard library files are embedded as resources using the CMakeRC system [CMakeLists.txt:429-438]():
```cmake
cmrc_add_resource_library(
  codon-stdlib
  NAMESPACE codon
  ${CODON_STDLIB_RESOURCES}
)
```

This allows the compiler to access standard library files without requiring them to be installed separately.

Sources: [CMakeLists.txt:177-440]()

### Main Executable (codon)

The `codon` executable is the command-line interface to the compiler [CMakeLists.txt:482-484]():
- Source: `codon/app/main.cpp`
- Links: `fmt`, `codonc`, `codon_jupyter`, `Threads::Threads`

### Custom Targets

**headers** [CMakeLists.txt:443-453](): Collects all `.h` files into `include/codon/` directory for plugin development

**libs** [CMakeLists.txt:456-480](): Collects all shared libraries into `lib/codon/` directory for plugin compilation

These targets enable external plugins to compile against the Codon compiler.

---

## Testing Infrastructure

The build system integrates Google Test for comprehensive testing of compiler functionality.

### Test Runner Configuration

The `codon_test` executable is built with Google Test framework [CMakeLists.txt:486-517]():

**Test Components**

```mermaid
graph TB
    subgraph "Test Framework"
        FetchGTest["FetchContent<br/>Download googletest<br/>03597a01ee50ed33"]
        GTestMain["gtest_main<br/>Library"]
    end
    
    subgraph "Test Source Files"
        main_cpp["test/main.cpp<br/>Main test runner"]
        
        subgraph "CIR Tests"
            dominator["test/cir/analyze/dominator.cpp"]
            reaching["test/cir/analyze/reaching.cpp"]
            base["test/cir/base.cpp"]
            constant["test/cir/constant.cpp"]
            flow["test/cir/flow.cpp"]
            func["test/cir/func.cpp"]
            instr["test/cir/instr.cpp"]
            module["test/cir/module.cpp"]
            manager["test/cir/transform/manager.cpp"]
            types["test/cir/types/types.cpp"]
            matching["test/cir/util/matching.cpp"]
            value["test/cir/value.cpp"]
            var["test/cir/var.cpp"]
        end
        
        types_test["test/types.cpp"]
    end
    
    subgraph "Custom Test Passes"
        TestOutliner["TestOutliner<br/>IR pass for outlining tests"]
        TestInliner["TestInliner<br/>IR pass for inlining tests"]
        EscapeValidator["EscapeValidator<br/>Capture analysis validation"]
    end
    
    FetchGTest --> GTestMain
    
    main_cpp --> codon_test
    dominator --> codon_test
    reaching --> codon_test
    base --> codon_test
    constant --> codon_test
    flow --> codon_test
    func --> codon_test
    instr --> codon_test
    module --> codon_test
    manager --> codon_test
    types --> codon_test
    matching --> codon_test
    value --> codon_test
    var --> codon_test
    types_test --> codon_test
    
    GTestMain --> codon_test
    
    codon_test --> TestOutliner
    codon_test --> TestInliner
    codon_test --> EscapeValidator
    
    codon_test["codon_test<br/>Test Executable"]
```

Sources: [CMakeLists.txt:486-517](), [test/main.cpp:1-602]()

### Test Suites

The test infrastructure defines multiple test suites using Google Test's parameterized testing [test/main.cpp:415-595]():

| Test Suite | Description | File Count | Test Mode |
|------------|-------------|------------|-----------|
| **TypeTests** | Type system and type checking tests | 16 files | Compile + Run |
| **CoreTests** | Core language features | 16 files | Compile + Run (Debug & Release) |
| **NumericsTests** | Python-compatible numerics | 1 file | Compile + Run (Python numerics mode) |
| **StdlibTests** | Standard library functionality | 13 files | Compile + Run (Debug & Release) |
| **OptTests** | IR optimization passes | 11 files | Compile + Run (Debug & Release) |
| **GpuTests** | GPU kernel compilation | 1 file | Compile only (no execution) |
| **NumPyTests** | NumPy compatibility | 22 files | Compile + Run (Debug & Release) |

**Type Test Discovery** [test/main.cpp:380-413]():
The type tests use a special format with `#%%` markers to define multiple test cases within a single file:
```
#%% test_name, options
test code here
#%% another_test
more code
```

Each section becomes a separate parameterized test case.

### Custom Test Utilities

The test runner includes custom IR passes for testing specific compiler features [test/main.cpp:34-182]():

1. **TestOutliner** [test/main.cpp:34-78](): Tests the outlining transformation by detecting `__outline_begin__` and `__outline_end__` markers
2. **TestInliner** [test/main.cpp:80-102](): Tests inlining by detecting functions with `inline_me` in their name
3. **EscapeValidator** [test/main.cpp:140-182](): Validates capture analysis results using `expect_capture` function calls

Sources: [test/main.cpp:1-602]()

---

## CI/CD Pipeline

The continuous integration and deployment pipeline is implemented using GitHub Actions and builds the compiler for multiple platforms.

**CI/CD Workflow Overview**

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMaster["Push to master"]
        PushDevelop["Push to develop"]
        PullRequest["Pull Request to develop"]
        TagRelease["Tag push (v*)"]
    end
    
    subgraph "Jobs"
        CreateRelease["create_release<br/>Job<br/>(tags only)"]
        Build["build<br/>Job<br/>(matrix strategy)"]
        BuildDocs["build_documentation<br/>Job"]
    end
    
    PushMaster --> Build
    PushDevelop --> Build
    PullRequest --> Build
    TagRelease --> CreateRelease
    TagRelease --> Build
    
    CreateRelease --> ReleaseOutput["GitHub Release<br/>with upload_url"]
    
    subgraph "Build Matrix Platforms"
        Linux_x64["ubuntu-latest<br/>linux-x86_64"]
        Linux_arm["ubuntu-24.04-arm<br/>linux-aarch64"]
        Manylinux_x64["ubuntu-latest<br/>manylinux2014-x86_64"]
        Manylinux_arm["ubuntu-24.04-arm<br/>manylinux2014-aarch64"]
        Mac_x64["macos-15-intel<br/>darwin-x86_64"]
        Mac_arm["macos-14<br/>darwin-arm64"]
    end
    
    Build --> Linux_x64
    Build --> Linux_arm
    Build --> Manylinux_x64
    Build --> Manylinux_arm
    Build --> Mac_x64
    Build --> Mac_arm
    
    Linux_x64 --> Tarball_x64["codon-linux-x86_64.tar.gz"]
    Linux_arm --> Tarball_arm["codon-linux-aarch64.tar.gz"]
    Manylinux_x64 --> Tarball_many_x64["codon-manylinux2014-x86_64.tar.gz"]
    Manylinux_arm --> Tarball_many_arm["codon-manylinux2014-aarch64.tar.gz"]
    Mac_x64 --> Tarball_mac_x64["codon-darwin-x86_64.tar.gz"]
    Mac_arm --> Tarball_mac_arm["codon-darwin-arm64.tar.gz"]
    
    Tarball_x64 --> Artifacts["Upload Artifacts"]
    Tarball_arm --> Artifacts
    Tarball_many_x64 --> Artifacts
    Tarball_many_arm --> Artifacts
    Tarball_mac_x64 --> Artifacts
    Tarball_mac_arm --> Artifacts
    
    ReleaseOutput --> UploadAssets["Upload Release Assets"]
    Artifacts --> UploadAssets
    
    Manylinux_x64 --> PyPI["Publish to PyPI<br/>(linux-x86_64 only)"]
    
    Artifacts --> BuildDocs
    BuildDocs --> MkDocsAPI["Generate API docs<br/>codon doc command"]
    MkDocsAPI --> MkDocsBuild["mkdocs build --strict"]
    MkDocsBuild --> DeployPages["Deploy to GitHub Pages<br/>docs.exaloop.io"]
```

Sources: [.github/workflows/ci.yml:1-145]()

### Build Matrix

The CI builds Codon for six platform/architecture combinations [.github/workflows/ci.yml:29-43]():

| OS | Architecture | Runner | Purpose |
|----|--------------|--------|---------|
| ubuntu-latest | linux-x86_64 | ubuntu-latest | Standard Linux x86_64 build |
| ubuntu-latest | manylinux2014-x86_64 | ubuntu-latest | PyPI-compatible wheel (x86_64) |
| ubuntu-24.04-arm | linux-aarch64 | ubuntu-24.04-arm | Standard Linux ARM64 build |
| ubuntu-24.04-arm | manylinux2014-aarch64 | ubuntu-24.04-arm | PyPI-compatible wheel (ARM64) |
| macos-15-intel | darwin-x86_64 | macos-15-intel | macOS Intel build |
| macos-14 | darwin-arm64 | macos-14 | macOS Apple Silicon build |

### Build Process

**Linux Build** [.github/workflows/ci.yml:58-62]():
1. Uses Docker with custom Dockerfiles: `.github/build-linux/Dockerfile.{arch}`
2. Mounts current directory into container
3. Runs build script inside Docker

**macOS Build** [.github/workflows/ci.yml:64-71]():
1. Installs LLVM from GitHub release: `exaloop/llvm-project:codon-20.1.7`
2. Installs GCC via Homebrew
3. Runs build script: `.github/build-linux/entrypoint.sh`

### Release Process

When a version tag (starting with `v`) is pushed:

1. **Create Release** [.github/workflows/ci.yml:15-26](): Uses `ncipollo/release-action@v1` to create a GitHub release
2. **Build All Platforms** [.github/workflows/ci.yml:28-88](): Builds tarballs for all six platforms
3. **Upload Release Assets** [.github/workflows/ci.yml:79-88](): Attaches tarballs to the GitHub release
4. **Publish to PyPI** [.github/workflows/ci.yml:90-92](): Publishes the `linux-x86_64` package to PyPI (requires PyPI trusted publishing setup)

### Documentation Build

The documentation build process [.github/workflows/ci.yml:94-144]():

1. **Download Artifact**: Gets the `linux-x86_64` build artifact
2. **Extract Codon**: Unpacks the tarball
3. **Generate API Docs** [.github/workflows/ci.yml:127-132]():
   ```bash
   codon doc codon-deploy-linux-x86_64/lib/codon/stdlib > docs.json
   python scripts/docgen.py docs.json docs/libraries/api $(pwd)/codon-deploy-linux-x86_64/lib/codon/stdlib
   ```
4. **Build MkDocs Site** [.github/workflows/ci.yml:134-135](): Runs `mkdocs build --strict`
5. **Deploy** [.github/workflows/ci.yml:137-144](): Publishes to `docs.exaloop.io` using GitHub Pages (only on `master` branch)

Sources: [.github/workflows/ci.yml:1-145]()

---

## Installation Layout

The build produces a relocatable installation with the following structure:

**Installation Directory Structure**

```mermaid
graph TB
    InstallRoot["Installation Root<br/>(CMAKE_INSTALL_PREFIX)"]
    
    BinDir["bin/"]
    LibDir["lib/codon/"]
    IncludeDir["include/"]
    PythonDir["python/"]
    
    InstallRoot --> BinDir
    InstallRoot --> LibDir
    InstallRoot --> IncludeDir
    InstallRoot --> PythonDir
    
    BinDir --> CodonExe["codon<br/>Main executable"]
    
    LibDir --> CodonRT["libcodonrt.so"]
    LibDir --> CodonC["libcodonc.so"]
    LibDir --> CodonJupyter["libcodon_jupyter.so"]
    LibDir --> LibOMP["libomp.so"]
    LibDir --> LibGfortran["libgfortran.so.5"]
    LibDir --> LibQuadmath["libquadmath.so.0<br/>(optional)"]
    LibDir --> LibGCC["libgcc_s.so.1"]
    LibDir --> StdlibDir["stdlib/<br/>Standard library .codon files"]
    LibDir --> PluginsDir["plugins/<br/>Plugin directory"]
    
    IncludeDir --> CodonHeaders["codon/<br/>Compiler headers"]
    IncludeDir --> LLVMHeaders["llvm/<br/>LLVM headers"]
    IncludeDir --> LLVMCHeaders["llvm-c/<br/>LLVM C API headers"]
    
    PythonDir --> JITModule["JIT Python module<br/>for embedding"]
```

### Installation Targets

The installation is configured with `install()` commands [CMakeLists.txt:519-536]():

| Component | Source | Destination |
|-----------|--------|-------------|
| Libraries | `codonrt`, `codonc`, `codon_jupyter` | `lib/codon/` |
| OpenMP | `libomp.so` | `lib/codon/` |
| System libs | `libgfortran`, `libquadmath`, `libgcc_s` | `lib/codon/` |
| Executable | `codon` | `bin/` |
| Headers | `include/codon/` | `include/codon/` |
| LLVM headers | LLVM installation | `include/llvm/`, `include/llvm-c/` |
| Standard library | `stdlib/` directory | `lib/codon/stdlib/` |
| JIT Python module | `jit/` directory | `python/` |
| Plugin directory | (empty) | `lib/codon/plugins/` |

### RPATH Fixup (macOS)

On macOS, after installation, a script adjusts library paths to use `@loader_path` [CMakeLists.txt:538-551]():
```cmake
install(CODE [[
  if(APPLE)
    execute_process(
      COMMAND /bin/bash "${CMAKE_SOURCE_DIR}/scripts/fix_loader_paths.sh" "${_root}"
    )
  endif()
]])
```

This ensures all libraries can find their dependencies relative to their installation location, making the installation portable.

Sources: [CMakeLists.txt:519-551]()

---

## Development Workflow

### Building from Source

Basic build commands:
```bash
# Configure
cmake -B build -DCMAKE_BUILD_TYPE=Release \
  -DCODON_SYSTEM_LIBRARIES=/path/to/system/libs

# Build
cmake --build build -j$(nproc)

# Install
cmake --install build --prefix /opt/codon
```

### Debug Build

For development with debug symbols [CMakeLists.txt:26-29]():
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build -j$(nproc)
```

Debug builds include:
- `-g` flag for debug symbols
- `-fno-limit-debug-info` (Clang only) for complete debug information
- Optimized parser generation (`-O2` for `codon_rules.cpp`) even in debug mode [CMakeLists.txt:395-398]()

### AddressSanitizer Support

The build supports ASan for memory error detection [CMakeLists.txt:160-167](), [CMakeLists.txt:387-393]():
```bash
cmake -B build -DASAN=ON
cmake --build build -j$(nproc)
```

ASan is enabled for both `codonrt` and `codonc` when the `ASAN` option is set.

### Running Tests

```bash
# Build tests
cmake --build build --target codon_test

# Run all tests
cd build && ./codon_test

# Run specific test suite
./codon_test --gtest_filter='CoreTests/*'
```

Sources: [CMakeLists.txt:1-552](), [test/main.cpp:597-601]()

---

