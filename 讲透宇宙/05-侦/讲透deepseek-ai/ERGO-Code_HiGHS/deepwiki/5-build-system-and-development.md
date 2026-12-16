<!-- source: DeepWiki mcp.deepwiki.com · repo ERGO-Code/HiGHS · page 5 Build System and Development · fetched 2026-11-19 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/julia/build_tarballs.jl](.github/julia/build_tarballs.jl)
- [.github/workflows/build-bazel.yml](.github/workflows/build-bazel.yml)
- [.github/workflows/hipo-fetch.yml](.github/workflows/hipo-fetch.yml)
- [.github/workflows/hipo-vcpkg.yml](.github/workflows/hipo-vcpkg.yml)
- [.github/workflows/hipo.yml](.github/workflows/hipo.yml)
- [.github/workflows/julia-tests.yml](.github/workflows/julia-tests.yml)
- [.github/workflows/release-cpack.yml](.github/workflows/release-cpack.yml)
- [.gitignore](.gitignore)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [app/CMakeLists.txt](app/CMakeLists.txt)
- [app/highs_webdemo_shell.html](app/highs_webdemo_shell.html)
- [build_webdemo.sh](build_webdemo.sh)
- [check/CMakeLists.txt](check/CMakeLists.txt)
- [cmake/FindHipoDeps.cmake](cmake/FindHipoDeps.cmake)
- [cmake/cpp-highs.cmake](cmake/cpp-highs.cmake)
- [cmake/sources.cmake](cmake/sources.cmake)
- [extern/CMakeLists.txt](extern/CMakeLists.txt)
- [highs/CMakeLists.txt](highs/CMakeLists.txt)
- [highs/HConfig.h.in](highs/HConfig.h.in)
- [highs/meson.build](highs/meson.build)

</details>



This document describes the HiGHS build system and development infrastructure. The build system is primarily based on CMake and supports comprehensive CI/CD pipelines, automated testing, and multi-platform package distribution. This guide covers CMake configuration, continuous integration workflows, and package generation for developers and contributors.

## Development Environment Overview

HiGHS uses CMake (version 3.15 to 3.27) as its build system generator with extensive CI/CD automation. The development infrastructure supports cross-platform building, automated testing, and package distribution through GitHub Actions workflows.

### Development Infrastructure Overview

```mermaid
flowchart TD
    subgraph "Development Workflow"
        SourceCode["Source Code\n(C++, CUDA, Fortran)"]
        GitCommit["Git Commit/PR"]
        CITrigger["CI/CD Trigger"]
    end
    
    subgraph "Build Configuration"
        RootCMakeLists["CMakeLists.txt\n(Root configuration)"]
        HighsCMakeLists["highs/CMakeLists.txt\n(Library targets)"]
        AppCMakeLists["app/CMakeLists.txt\n(highs-bin executable)"]
        CheckCMakeLists["check/CMakeLists.txt\n(unit_tests, capi_unit_tests)"]
        CppHighsCmake["cmake/cpp-highs.cmake\n(Installation config)"]
    end
    
    subgraph "CI/CD Workflows"
        HipoFetch["hipo-fetch.yml"]
        HipoWorkflow["hipo.yml"]
        JuliaTests["julia-tests.yml"]
        ReleaseCPack["release-cpack.yml"]
    end
    
    subgraph "Build Artifacts"
        LibTarget["highs library target"]
        BinTarget["highs-bin executable"]
        TestTargets["unit_tests, capi_unit_tests, fortrantest"]
        CudaTarget["cudalin (if CUPDLP_GPU=ON)"]
    end
    
    GitCommit --> CITrigger
    CITrigger --> HipoFetch
    CITrigger --> HipoWorkflow
    CITrigger --> JuliaTests
    
    RootCMakeLists --> HighsCMakeLists
    RootCMakeLists --> AppCMakeLists
    RootCMakeLists --> CheckCMakeLists
    
    HighsCMakeLists --> LibTarget
    AppCMakeLists --> BinTarget
    CheckCMakeLists --> TestTargets
    LibTarget --> CudaTarget
```

Sources: [CMakeLists.txt:1-26](), [app/CMakeLists.txt:1-32](), [check/CMakeLists.txt:1-155](), [cmake/cpp-highs.cmake:1-64]()

## Prerequisites

To build HiGHS from source, you need:

- **CMake 3.15 to 3.27**: Required minimum version [CMakeLists.txt:7-7]().
- **C++11 compliant compiler**: Set as the project standard [CMakeLists.txt:32-34]().
- **Git**: Used for versioning and githash identification [CMakeLists.txt:44-58]().
- **CUDA Toolkit**: Required if building with GPU acceleration (`CUPDLP_GPU=ON`) [CMakeLists.txt:209-214]().

## CMake Configuration

HiGHS supports two build modes, controlled by the `FAST_BUILD` option. By default, it uses modern target-based CMake patterns.

### Build Mode Architecture

```mermaid
flowchart TD
    BuildConfig["FAST_BUILD option\n(CMakeLists.txt:42)"]
    
    subgraph "Standard Build (FAST_BUILD=OFF)"
        StdPath["Legacy Build Logic"]
        LibhighsTarget["libhighs target"]
        HiGHSExe["highs executable"]
    end
    
    subgraph "Fast Build (FAST_BUILD=ON)"
        FastPath["Modern Build Logic"]
        HiGHSTarget["highs target"]
        HiGHSBinExe["highs-bin executable"]
        CppHighsInclude["cpp-highs.cmake"]
    end
    
    BuildConfig -->|OFF| StdPath
    BuildConfig -->|ON| FastPath
    
    StdPath --> LibhighsTarget
    StdPath --> HiGHSExe
    
    FastPath --> HiGHSTarget
    FastPath --> HiGHSBinExe
    FastPath --> CppHighsInclude
```

Sources: [CMakeLists.txt:42-42](), [app/CMakeLists.txt:1-124](), [cmake/cpp-highs.cmake:1-7]()

### Core Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_CXX` | ON | Build C++ library [CMakeLists.txt:77-77]() |
| `BUILD_CXX_EXE` | ON | Build C++ executable [CMakeLists.txt:80-80]() |
| `BUILD_TESTING` | ON | Build test suite [CMakeLists.txt:83-83]() |
| `FORTRAN` | OFF | Build Fortran interface [CMakeLists.txt:94-94]() |
| `CSHARP` | OFF | Build C# interface [CMakeLists.txt:96-96]() |
| `CUPDLP_GPU` | OFF | Build PDLP with GPU support [CMakeLists.txt:150-150]() |
| `HIPO` | OFF | Build HiPO interior point solver [CMakeLists.txt:103-103]() |
| `BUILD_OPENBLAS` | OFF | Fetch and build OpenBLAS for HiPO [CMakeLists.txt:173-173]() |

For details on CMake variables, target organization, and HiPO dependency management, see [CMake Configuration](#5.1).

## CI/CD Pipelines

HiGHS uses GitHub Actions for comprehensive continuous integration across Linux, macOS, and Windows. The pipelines validate builds using multiple compilers and configurations, including ARM and 32-bit targets.

### Quality Control and Testing
The CI system runs:
- **Unit Tests**: Using the Catch2 framework to test core logic [check/CMakeLists.txt:19-21]().
- **C API Tests**: Validating the stable C interface via `TestCAPI.c` [check/CMakeLists.txt:155-163]().
- **HiPO Validation**: Specialized workflows for the interior point solver using OpenBLAS [hipo-fetch.yml:33-49]().
- **Julia Integration**: Automated testing of Julia bindings and binary artifacts [.github/workflows/julia-tests.yml:1-124]().

For details on continuous integration workflows, automated testing across platforms, and release processes, see [CI/CD Pipelines](#5.2).

## Package Distribution

HiGHS is distributed through several platform-specific package managers and formats.

### Distribution Channels
- **CPack Releases**: Automated generation of `.tar.gz` and `.zip` artifacts for Linux, Windows, and macOS [.github/workflows/release-cpack.yml:26-101]().
- **Julia**: Binary artifacts are built using `BinaryBuilder.jl` and distributed via `Yggdrasil` [.github/julia/build_tarballs.jl:69-80]().
- **NuGet**: Support for C# users via the `CSHARP` option [CMakeLists.txt:96-97]().
- **Python**: Support for Python wheel distribution via `cibuildwheel` (managed via `pyproject.toml`).
- **Bazel**: Alternative build support via `BUILD.bazel` for integration into Bazel-based monorepos [BUILD.bazel:52-131]().
- **Meson**: Alternative build support via `meson.build` [highs/meson.build:1-10]().

For details on NuGet packages, Python wheels, Bazel support, and distribution across package managers, see [Package Distribution](#5.3).

## Development Workflow

1. **Out-of-source builds**: Required; the system prevents building in the source directory [CMakeLists.txt:36-41]().
2. **Compiler Preference**: The build system prioritizes Clang and Intel compilers over GCC [CMakeLists.txt:9-16]().
3. **Testing**: New features should include tests added to `TEST_SOURCES` in `check/CMakeLists.txt` [check/CMakeLists.txt:30-86]().
4. **Versioning**: Version information is derived from Git tags or the root configuration [CMakeLists.txt:23-26]().

Sources: [CMakeLists.txt:1-221](), [check/CMakeLists.txt:1-190](), [.github/workflows/hipo-fetch.yml:1-50](), [BUILD.bazel:1-255]()

---

