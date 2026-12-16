<!-- source: DeepWiki mcp.deepwiki.com · repo unicorn-engine/unicorn · page 5 Building and Distribution · fetched 2026-11-16 -->

# Building and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Crate-publishing.yml](.github/workflows/Crate-publishing.yml)
- [.github/workflows/Nuget-publishing.yml](.github/workflows/Nuget-publishing.yml)
- [.github/workflows/build-uc2.yml](.github/workflows/build-uc2.yml)
- [.github/workflows/build-wheels-publish.yml](.github/workflows/build-wheels-publish.yml)
- [.github/workflows/prerelease.yml](.github/workflows/prerelease.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/zigbuild.yml](.github/workflows/zigbuild.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Cargo.toml](Cargo.toml)
- [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj](bindings/dotnet/UnicornEngine/UnicornEngine.fsproj)
- [bindings/dotnet/UnicornSamples/UnicornSamples.csproj](bindings/dotnet/UnicornSamples/UnicornSamples.csproj)
- [bindings/java/pom.xml](bindings/java/pom.xml)
- [bindings/python/pyproject.toml](bindings/python/pyproject.toml)
- [bindings/ruby/Makefile](bindings/ruby/Makefile)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb)
- [build.zig.zon](build.zig.zon)

</details>



This document provides an overview of the Unicorn Engine build system and its distribution mechanisms. It covers how to build Unicorn Engine from source across different platforms, the continuous integration pipeline, and the various distribution channels available. For detailed instructions on using the built libraries, see [Getting Started](#1.1).

## Build System Overview

Unicorn Engine uses CMake as its primary build system, supporting a wide range of platforms and architectures. The build system generates both static and shared libraries that can be used in applications or distributed through various package managers.

```mermaid
flowchart TB
    subgraph "Build System Components"
        CMakeLists["CMakeLists.txt<br>Primary Build Definition"]
        BundleStatic["cmake/bundle_static.cmake<br>Static Archive Helper"]
        ZigBuild["build.zig<br>Zig Build Support"]
    end

    subgraph "Build Targets"
        LibUnicorn["libunicorn<br>Core Library"]
        Tests["Tests<br>Verification"]
        Samples["Sample Code<br>Examples"]
        Bindings["Language Bindings<br>API Integration"]
    end

    subgraph "Distribution Channels"
        PyPI["Python Packages<br>PyPI (cibuildwheel)"]
        Crates["Rust Crates<br>crates.io"]
        NuGet[".NET Packages<br>NuGet"]
        GithubRel["Binary Releases<br>GitHub Actions"]
    end

    CMakeLists --> LibUnicorn
    CMakeLists --> Tests
    CMakeLists --> Samples
    CMakeLists --> Bindings
    
    LibUnicorn --> PyPI
    LibUnicorn --> Crates
    LibUnicorn --> NuGet
    LibUnicorn --> GithubRel
```

Sources: [CMakeLists.txt:1-90](), [.github/workflows/build-uc2.yml:1-35]()

## Supported Platforms and Architectures

Unicorn Engine supports a wide variety of platforms and architectures, ensuring broad compatibility for different use cases. The engine can be configured to include specific architectures using the `UNICORN_ARCH` option [CMakeLists.txt:89-95]().

| Platform | Architectures | Compilers | Build Types |
|----------|---------------|-----------|-------------|
| Windows  | x86, x64      | MSVC, MinGW | Static, Shared |
| Linux    | x86, x64, aarch64, ppc64le, s390x | GCC, Clang | Static, Shared |
| macOS    | x86_64, arm64 | Clang (Universal) | Static, Shared |
| Alpine Linux | x86, x64, aarch64, ppc64le | GCC | Static, Shared |
| Android  | x86_64, arm64 | NDK       | Shared     |

Sources: [.github/workflows/build-uc2.yml:36-127](), [.github/workflows/build-uc2.yml:256-301](), [CMakeLists.txt:33-49]()

## Building from Source

For detailed, platform-specific instructions, see [Building from Source](#5.1).

### Prerequisites

Before building Unicorn Engine, ensure you have the following dependencies installed:
- CMake (3.15 or later is required for MSVC support [CMakeLists.txt:65-67]())
- A C compiler (GCC, Clang, or MSVC)
- Python 3 (for constant generation and certain build scripts)

### Using CMake (Recommended)

The CMake build system is the primary approach for building Unicorn Engine. It handles architecture selection and platform-specific quirks like MSVC runtime library settings [CMakeLists.txt:148-166]().

```mermaid
flowchart TB
    subgraph "CMake Configuration Logic"
        MSVC_Logic["MSVC Runtime<br>CMAKE_MSVC_RUNTIME_LIBRARY"]
        Arch_Select["Architecture Selection<br>UNICORN_ARCH"]
        OSX_Arch["macOS Universal Binary<br>CMAKE_OSX_ARCHITECTURES"]
    end

    subgraph "Build Process"
        Configure["cmake -S . -B build"]
        Build["cmake --build build"]
        Install["cmake --install build"]
    end

    MSVC_Logic --> Configure
    Arch_Select --> Configure
    OSX_Arch --> Configure
    Configure --> Build
    Build --> Install
```

Sources: [CMakeLists.txt:10-49](), [CMakeLists.txt:89-95](), [.github/workflows/build-uc2.yml:161-170]()

#### Common Build Commands

```bash
# Configure for shared library
cmake -S . -B build -DBUILD_SHARED_LIBS=ON

# Configure for specific architectures
cmake -S . -B build -DUNICORN_ARCH="x86;arm;aarch64"

# Build and Install
cmake --build build --config Release
cmake --install build --prefix /usr/local
```

Sources: [CMakeLists.txt:83-89](), [.github/workflows/build-uc2.yml:161-170]()

## CI/CD Pipeline

Unicorn Engine utilizes GitHub Actions for its CI/CD pipeline, ensuring stability across its massive architecture matrix. For details, see [CI/CD Pipeline](#5.2).

The pipeline covers:
- **Matrix Builds**: Running builds for MSVC, MinGW, GCC, and Clang across Windows, Linux, and macOS [.github/workflows/build-uc2.yml:39-127]().
- **Automated Testing**: Executing `ctest` for the C core and `unittest` for Python regressions [.github/workflows/build-uc2.yml:170](), [.github/workflows/build-wheels-publish.yml:121]().
- **Artifact Management**: Packaging pre-built binaries as `.7z` archives for releases [.github/workflows/build-uc2.yml:50-122]().

Sources: [.github/workflows/build-uc2.yml:1-127](), [.github/workflows/release.yml:8-53]()

## Package Distribution

Unicorn is distributed through several official package managers. For details, see [Package Distribution](#5.3).

### Distribution Channels

| Channel | Target Language | Mechanism |
|---------|-----------------|-----------|
| **PyPI** | Python | Uses `cibuildwheel` to produce manylinux, musllinux, Windows, and macOS wheels [.github/workflows/build-wheels-publish.yml:43-60](). |
| **NuGet** | .NET (C#/F#) | Packages native runtimes for multiple OS/Arch combinations into a single `.nupkg` [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:47-49](). |
| **Crates.io** | Rust | Managed via `unicorn-engine-sys` (FFI) and `unicorn-engine` (High-level) crates [.github/workflows/Crate-publishing.yml:59-64](). |
| **GitHub** | C/C++ | Binary assets attached to releases via automated workflows [.github/workflows/release.yml:46-53](). |

Sources: [.github/workflows/build-wheels-publish.yml:1-181](), [.github/workflows/Nuget-publishing.yml:1-140](), [Cargo.toml:33-51]()

### Language Binding Versioning
Version information is synchronized across the project, often referencing the core version (e.g., 2.1.4 or 2.1.5).
- **Rust**: [Cargo.toml:7]()
- **Python**: [bindings/python/pyproject.toml:7]()
- **.NET**: [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:9]()
- **Ruby**: [bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb]()

Sources: [Cargo.toml:7](), [bindings/python/pyproject.toml:7](), [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:9]()

---

