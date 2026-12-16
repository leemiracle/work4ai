<!-- source: DeepWiki mcp.deepwiki.com · repo apache/arrow · page 2 Build System and Development · fetched 2026-11-19 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [ci/scripts/cpp_build.sh](ci/scripts/cpp_build.sh)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [cpp/CMakePresets.json](cpp/CMakePresets.json)
- [cpp/build-support/trim-boost.sh](cpp/build-support/trim-boost.sh)
- [cpp/cmake_modules/BuildUtils.cmake](cpp/cmake_modules/BuildUtils.cmake)
- [cpp/cmake_modules/DefineOptions.cmake](cpp/cmake_modules/DefineOptions.cmake)
- [cpp/cmake_modules/SetupCxxFlags.cmake](cpp/cmake_modules/SetupCxxFlags.cmake)
- [cpp/cmake_modules/ThirdpartyToolchain.cmake](cpp/cmake_modules/ThirdpartyToolchain.cmake)
- [cpp/examples/minimal_build/CMakeLists.txt](cpp/examples/minimal_build/CMakeLists.txt)
- [cpp/examples/minimal_build/run.sh](cpp/examples/minimal_build/run.sh)
- [cpp/examples/minimal_build/run_static.bat](cpp/examples/minimal_build/run_static.bat)
- [cpp/examples/parquet/CMakeLists.txt](cpp/examples/parquet/CMakeLists.txt)
- [cpp/examples/parquet/parquet_arrow/CMakeLists.txt](cpp/examples/parquet/parquet_arrow/CMakeLists.txt)
- [cpp/src/arrow/CMakeLists.txt](cpp/src/arrow/CMakeLists.txt)
- [cpp/src/arrow/compute/api_vector.cc](cpp/src/arrow/compute/api_vector.cc)
- [cpp/src/arrow/compute/api_vector.h](cpp/src/arrow/compute/api_vector.h)
- [cpp/src/arrow/compute/kernels/CMakeLists.txt](cpp/src/arrow/compute/kernels/CMakeLists.txt)
- [cpp/src/arrow/compute/registry.cc](cpp/src/arrow/compute/registry.cc)
- [cpp/src/arrow/compute/registry_internal.h](cpp/src/arrow/compute/registry_internal.h)
- [cpp/src/arrow/flight/sql/odbc/install/windows/arrow-flight-sql-odbc-patch.xml](cpp/src/arrow/flight/sql/odbc/install/windows/arrow-flight-sql-odbc-patch.xml)
- [cpp/src/arrow/flight/sql/odbc/install/windows/arrow-flight-sql-odbc.wxs](cpp/src/arrow/flight/sql/odbc/install/windows/arrow-flight-sql-odbc.wxs)
- [cpp/src/arrow/flight/sql/odbc/install/windows/arrow-wix-banner.bmp](cpp/src/arrow/flight/sql/odbc/install/windows/arrow-wix-banner.bmp)
- [cpp/src/arrow/flight/sql/odbc/install/windows/versioninfo.rc.in](cpp/src/arrow/flight/sql/odbc/install/windows/versioninfo.rc.in)
- [cpp/src/arrow/flight/sql/odbc/odbc_impl/config/configuration.cc](cpp/src/arrow/flight/sql/odbc/odbc_impl/config/configuration.cc)
- [cpp/src/arrow/flight/sql/odbc/odbc_impl/config/configuration.h](cpp/src/arrow/flight/sql/odbc/odbc_impl/config/configuration.h)
- [cpp/src/parquet/CMakeLists.txt](cpp/src/parquet/CMakeLists.txt)
- [cpp/thirdparty/versions.txt](cpp/thirdparty/versions.txt)
- [dev/release/binary-task.rb](dev/release/binary-task.rb)
- [dev/release/verify-apt.sh](dev/release/verify-apt.sh)
- [dev/release/verify-release-candidate.sh](dev/release/verify-release-candidate.sh)
- [dev/release/verify-yum.sh](dev/release/verify-yum.sh)
- [dev/tasks/linux-packages/apache-arrow-apt-source/debian/changelog](dev/tasks/linux-packages/apache-arrow-apt-source/debian/changelog)
- [dev/tasks/linux-packages/apache-arrow-release/yum/Apache-Arrow.repo](dev/tasks/linux-packages/apache-arrow-release/yum/Apache-Arrow.repo)
- [dev/tasks/linux-packages/apache-arrow-release/yum/apache-arrow-release.spec.in](dev/tasks/linux-packages/apache-arrow-release/yum/apache-arrow-release.spec.in)
- [dev/tasks/linux-packages/apache-arrow/Rakefile](dev/tasks/linux-packages/apache-arrow/Rakefile)
- [dev/tasks/linux-packages/apache-arrow/apt/debian-bookworm/Dockerfile](dev/tasks/linux-packages/apache-arrow/apt/debian-bookworm/Dockerfile)
- [dev/tasks/linux-packages/apache-arrow/apt/ubuntu-jammy/Dockerfile](dev/tasks/linux-packages/apache-arrow/apt/ubuntu-jammy/Dockerfile)
- [dev/tasks/linux-packages/apache-arrow/debian/changelog](dev/tasks/linux-packages/apache-arrow/debian/changelog)
- [dev/tasks/linux-packages/apache-arrow/debian/control.in](dev/tasks/linux-packages/apache-arrow/debian/control.in)
- [dev/tasks/linux-packages/apache-arrow/debian/libarrow-dev.install](dev/tasks/linux-packages/apache-arrow/debian/libarrow-dev.install)
- [dev/tasks/linux-packages/apache-arrow/debian/rules](dev/tasks/linux-packages/apache-arrow/debian/rules)
- [dev/tasks/linux-packages/apache-arrow/yum/almalinux-8/Dockerfile](dev/tasks/linux-packages/apache-arrow/yum/almalinux-8/Dockerfile)
- [dev/tasks/linux-packages/apache-arrow/yum/almalinux-9/Dockerfile](dev/tasks/linux-packages/apache-arrow/yum/almalinux-9/Dockerfile)
- [dev/tasks/linux-packages/apache-arrow/yum/amazon-linux-2023/Dockerfile](dev/tasks/linux-packages/apache-arrow/yum/amazon-linux-2023/Dockerfile)
- [dev/tasks/linux-packages/apache-arrow/yum/arrow.spec.in](dev/tasks/linux-packages/apache-arrow/yum/arrow.spec.in)
- [dev/tasks/linux-packages/apache-arrow/yum/centos-9-stream/Dockerfile](dev/tasks/linux-packages/apache-arrow/yum/centos-9-stream/Dockerfile)
- [dev/tasks/linux-packages/package-task.rb](dev/tasks/linux-packages/package-task.rb)
- [dev/tasks/tasks.yml](dev/tasks/tasks.yml)

</details>



This document covers the build infrastructure, continuous integration, dependency management, and release engineering for the Apache Arrow project. The build system orchestrates compilation across multiple languages (C++, Python, R, Java, etc.) and platforms, manages 50+ third-party dependencies, and produces distribution packages for various ecosystems.

For language-specific build details, see [C++ Implementation](#3), [Python (PyArrow)](#4), [R Package](#5), and [Other Language Bindings](#6).

## Overview: Build System Architecture

The Arrow build system consists of several interconnected components that work together to produce libraries, bindings, and distribution artifacts.

```mermaid
graph TB
    subgraph "Build Configuration"
        CMakeLists["cpp/CMakeLists.txt<br/>Main CMake entry point"]
        DefineOptions["DefineOptions.cmake<br/>Build options and features"]
        SetupCxxFlags["SetupCxxFlags.cmake<br/>Compiler flags and SIMD"]
        Versions["versions.txt<br/>Dependency versions"]
    end
    
    subgraph "Dependency Resolution"
        ThirdpartyToolchain["ThirdpartyToolchain.cmake<br/>Dependency management<br/>ARROW_DEPENDENCY_SOURCE"]
        ResolveMacro["resolve_dependency()<br/>AUTO/BUNDLED/SYSTEM"]
        BuildMacro["build_dependency()<br/>ExternalProject builds"]
    end
    
    subgraph "Build Outputs"
        LibArrow["libarrow.so / libarrow.a<br/>Core C++ library"]
        LibArrowPython["_lib.so<br/>Python bindings"]
        LibArrowR["arrow.so<br/>R bindings"]
        JavaJars["arrow-*.jar<br/>Java libraries"]
    end
    
    subgraph "Distribution Packages"
        Wheels["Python wheels<br/>PyPI distribution"]
        RBinaries["R binaries<br/>CRAN distribution"]
        DebRpm["apt/yum packages<br/>Linux distribution"]
        MavenJars["Maven artifacts<br/>Maven Central"]
    end
    
    CMakeLists --> DefineOptions
    CMakeLists --> SetupCxxFlags
    CMakeLists --> ThirdpartyToolchain
    ThirdpartyToolchain --> Versions
    ThirdpartyToolchain --> ResolveMacro
    ResolveMacro --> BuildMacro
    
    CMakeLists --> LibArrow
    LibArrow --> LibArrowPython
    LibArrow --> LibArrowR
    LibArrow --> JavaJars
    
    LibArrow --> Wheels
    LibArrow --> RBinaries
    LibArrow --> DebRpm
    LibArrowR --> RBinaries
    JavaJars --> MavenJars
```

Sources: [cpp/CMakeLists.txt](), [cpp/cmake_modules/DefineOptions.cmake](), [cpp/cmake_modules/SetupCxxFlags.cmake](), [cpp/cmake_modules/ThirdpartyToolchain.cmake](), [cpp/thirdparty/versions.txt]()

## C++ Build System (CMake)

The C++ library uses CMake as its build system, with the main configuration file at [cpp/CMakeLists.txt:1-430](). The build supports both shared and static libraries, multiple build types (Debug, Release, RelWithDebInfo, MinSizeRel), and extensive feature configuration.

### Core Build Configuration Files

| File | Purpose | Key Responsibilities |
|------|---------|---------------------|
| `cpp/CMakeLists.txt` | Main build entry point | Project setup, compiler detection, build orchestration |
| `cpp/cmake_modules/DefineOptions.cmake` | Feature configuration | Defines 100+ `ARROW_*` options for enabling/disabling features |
| `cpp/cmake_modules/SetupCxxFlags.cmake` | Compiler configuration | Sets C++ standard (C++20), SIMD flags, warning levels |
| `cpp/cmake_modules/BuildUtils.cmake` | Build utilities | Helper macros for adding tests, benchmarks, libraries |
| `cpp/cmake_modules/ThirdpartyToolchain.cmake` | Dependency management | Resolves and builds third-party dependencies |

### Build Options and Feature Flags

Arrow uses a comprehensive option system defined in [cpp/cmake_modules/DefineOptions.cmake:1-850](). Options are categorized by function:

```mermaid
graph LR
    subgraph "Build Options Categories"
        Core["Core Options<br/>ARROW_BUILD_SHARED<br/>ARROW_BUILD_STATIC<br/>ARROW_BUILD_TESTS"]
        Compute["Compute Options<br/>ARROW_COMPUTE<br/>ARROW_DATASET<br/>ARROW_ACERO"]
        IO["I/O Options<br/>ARROW_CSV<br/>ARROW_JSON<br/>ARROW_PARQUET<br/>ARROW_ORC"]
        Storage["Storage Options<br/>ARROW_S3<br/>ARROW_GCS<br/>ARROW_AZURE<br/>ARROW_HDFS"]
        Network["Network Options<br/>ARROW_FLIGHT<br/>ARROW_FLIGHT_SQL"]
        Advanced["Advanced Options<br/>ARROW_GANDIVA<br/>ARROW_SUBSTRAIT<br/>ARROW_CUDA"]
    end
    
    Core --> LibArrowCore["libarrow core"]
    Compute --> LibArrowCompute["libarrow_compute<br/>libarrow_acero"]
    IO --> LibArrowCore
    Storage --> LibArrowCore
    Network --> LibArrowFlight["libarrow_flight"]
    Advanced --> LibArrowGandiva["libarrow_gandiva"]
```

Common build configurations:

```bash
# Minimal build (core only)
cmake -DARROW_BUILD_SHARED=ON -DARROW_COMPUTE=OFF -DARROW_DATASET=OFF

# Full-featured build
cmake -DARROW_COMPUTE=ON -DARROW_DATASET=ON -DARROW_PARQUET=ON \
      -DARROW_FLIGHT=ON -DARROW_S3=ON -DARROW_GCS=ON

# Development build with tests
cmake -DARROW_BUILD_TESTS=ON -DARROW_BUILD_BENCHMARKS=ON \
      -DCMAKE_BUILD_TYPE=Debug
```

Sources: [cpp/cmake_modules/DefineOptions.cmake:1-850](), [cpp/CMakeLists.txt:103-108]()

### Compiler Configuration and SIMD Support

The build system detects CPU architecture and configures SIMD instruction sets in [cpp/cmake_modules/SetupCxxFlags.cmake:1-700](). It supports runtime dispatch for x86_64, ARM64, and PowerPC.

**SIMD Level Configuration:**

| Architecture | SIMD Levels | Compiler Flags |
|--------------|-------------|----------------|
| x86_64 | SSE4.2, AVX2, AVX512 | `-msse4.2`, `-march=haswell`, `-march=skylake-avx512` |
| ARM64 | NEON, SVE | `-march=armv8-a`, `-march=armv8-a+sve` |
| PowerPC | AltiVec | `-maltivec` |

The build system uses the `ARROW_SIMD_LEVEL` variable to set the baseline instruction set and `ARROW_RUNTIME_SIMD_LEVEL` for runtime dispatch capabilities [cpp/cmake_modules/SetupCxxFlags.cmake:124-126]().

Sources: [cpp/cmake_modules/SetupCxxFlags.cmake:18-141]()

## Dependency Management

Arrow manages 50+ third-party dependencies through a sophisticated resolution system in [cpp/cmake_modules/ThirdpartyToolchain.cmake:1-6000](). Dependencies include compression libraries (Brotli, LZ4, Zstandard), compute libraries (RE2, UTF8Proc), cloud SDKs (AWS, Azure, GCS), and protocol implementations (Thrift, gRPC, Protobuf).

### Dependency Resolution Strategy

```mermaid
graph TD
    Start["resolve_dependency()<br/>macro invoked"]
    CheckSource{"ARROW_DEPENDENCY_SOURCE<br/>or {DEP}_SOURCE?"}
    
    Auto["AUTO strategy"]
    Bundled["BUNDLED strategy"]
    System["SYSTEM strategy"]
    Conda["CONDA strategy"]
    Vcpkg["VCPKG strategy"]
    
    FindPackage["find_package()<br/>search system"]
    Found{"Package<br/>found?"}
    CheckVersion{"Version<br/>compatible?"}
    
    BuildDep["build_dependency()<br/>ExternalProject"]
    UseSysDep["Use system<br/>dependency"]
    
    Start --> CheckSource
    CheckSource -->|AUTO| Auto
    CheckSource -->|BUNDLED| Bundled
    CheckSource -->|SYSTEM| System
    CheckSource -->|CONDA| Conda
    CheckSource -->|VCPKG| Vcpkg
    
    Auto --> FindPackage
    FindPackage --> Found
    Found -->|Yes| CheckVersion
    Found -->|No| BuildDep
    CheckVersion -->|Yes| UseSysDep
    CheckVersion -->|No| BuildDep
    
    System --> FindPackage
    Bundled --> BuildDep
    Conda --> FindPackage
    Vcpkg --> FindPackage
```

**Dependency Source Options:**

- **`AUTO`**: Try to find system package, fall back to bundled build if not found or incompatible
- **`BUNDLED`**: Always build from source using `ExternalProject_Add`
- **`SYSTEM`**: Require system package, fail if not found
- **`CONDA`**: Use packages from Conda environment (`$CONDA_PREFIX`)
- **`VCPKG`**: Use Microsoft vcpkg package manager

Sources: [cpp/cmake_modules/ThirdpartyToolchain.cmake:249-363]()

### Dependency Version Management

All dependency versions are pinned in [cpp/thirdparty/versions.txt:1-182]() to ensure reproducible builds:

```bash
# Example entries from versions.txt
ARROW_AWSSDK_BUILD_VERSION=1.11.587
ARROW_BOOST_BUILD_VERSION=1.88.0
ARROW_BROTLI_BUILD_VERSION=v1.0.9
ARROW_GRPC_BUILD_VERSION=v1.46.3
ARROW_PROTOBUF_BUILD_VERSION=v21.3
ARROW_ZSTD_BUILD_VERSION=1.5.7
```

The versions file is parsed by CMake [cpp/cmake_modules/ThirdpartyToolchain.cmake:446-466]() and used to construct download URLs and verify checksums.

**Major Dependency Categories:**

| Category | Dependencies | Usage |
|----------|-------------|-------|
| Compression | Brotli, BZ2, LZ4, Snappy, Zstandard, ZLIB | Data compression in file formats |
| Compute | RE2, UTF8Proc, Boost | Regular expressions, Unicode, algorithms |
| Serialization | FlatBuffers, Protobuf, Thrift | IPC format, Flight protocol, Parquet |
| Cloud Storage | AWS SDK, Azure SDK, Google Cloud C++ | S3, Azure Blob, GCS integration |
| RPC | gRPC, c-ares | Flight RPC protocol |
| Build Tools | GoogleTest, Google Benchmark | Testing and benchmarking |

Sources: [cpp/thirdparty/versions.txt:18-179](), [cpp/cmake_modules/ThirdpartyToolchain.cmake:44-73]()

### External Project Builds

When dependencies are built from source (BUNDLED mode), the `build_dependency()` macro [cpp/cmake_modules/ThirdpartyToolchain.cmake:171-231]() invokes specific build functions. These use CMake's `ExternalProject_Add` or `FetchContent` to download, configure, build, and install dependencies.

Common build configuration options are defined in [cpp/cmake_modules/ThirdpartyToolchain.cmake:933-984]():

```cmake
set(EP_COMMON_CMAKE_ARGS
    -DBUILD_SHARED_LIBS=OFF
    -DBUILD_STATIC_LIBS=ON
    -DBUILD_TESTING=OFF
    -DCMAKE_BUILD_TYPE=${CMAKE_BUILD_TYPE}
    -DCMAKE_C_COMPILER=${EP_C_COMPILER}
    -DCMAKE_CXX_COMPILER=${EP_CXX_COMPILER}
    -DCMAKE_CXX_STANDARD=${CMAKE_CXX_STANDARD}
    -DCMAKE_INSTALL_PREFIX=${CMAKE_INSTALL_PREFIX}
)
```

Sources: [cpp/cmake_modules/ThirdpartyToolchain.cmake:850-1002]()

## CI/CD Pipeline

The Arrow project uses GitHub Actions for continuous integration, with workflows defined in `.github/workflows/`. The CI system builds and tests across multiple platforms, compilers, and configurations.

### GitHub Actions Workflow Structure

```mermaid
graph TB
    subgraph "CI Workflows"
        CppYml["cpp.yml<br/>C++ builds and tests"]
        PythonYml["python.yml<br/>Python builds and tests"]
        RYml["r.yml<br/>R package checks"]
        JavaYml["java.yml<br/>Java/Maven builds"]
        IntegrationYml["integration.yml<br/>Cross-language tests"]
    end
    
    subgraph "Docker Infrastructure"
        Dockerfiles["ci/docker/*<br/>Build environment images"]
        ComposeYml["docker-compose.yml<br/>Service orchestration"]
        Env[".env<br/>Version configuration"]
    end
    
    subgraph "Build Scripts"
        CppBuild["ci/scripts/cpp_build.sh"]
        PythonBuild["ci/scripts/python_build.sh"]
        RBuild["ci/scripts/r_build.sh"]
        JavaBuild["ci/scripts/java_build.sh"]
    end
    
    subgraph "Test Execution"
        CppTest["ci/scripts/cpp_test.sh"]
        PythonTest["ci/scripts/python_test.sh"]
        RTest["ci/scripts/r_test.sh"]
        IntegrationTest["ci/scripts/integration_*"]
    end
    
    CppYml --> Dockerfiles
    PythonYml --> Dockerfiles
    RYml --> Dockerfiles
    
    Dockerfiles --> Env
    Dockerfiles --> ComposeYml
    
    CppYml --> CppBuild
    CppBuild --> CppTest
    
    PythonYml --> PythonBuild
    PythonBuild --> PythonTest
    
    IntegrationYml --> IntegrationTest
```

Sources: [.env:1-110](), [ci/scripts/cpp_build.sh:1-300]()

### Docker-Based Build Environments

Arrow uses Docker extensively to ensure reproducible builds across platforms. Build environment definitions are in `ci/docker/` with specific images for each combination of OS, compiler, and language.

**Example Docker Build Workflow** [ci/scripts/cpp_build.sh:20-112]():

1. Set environment variables from `.env` file
2. Configure Conda environment if present
3. Detect CPU architecture and set SIMD flags
4. Run CMake configuration with appropriate options
5. Build using Ninja or Make
6. Run tests via CTest

Environment configuration in [.env:52-79]():

```bash
UBUNTU=22.04
DEBIAN=13
FEDORA=42
CLANG_TOOLS=18
LLVM=18
PYTHON=3.10
R=4.5
```

Sources: [.env:52-79](), [ci/scripts/cpp_build.sh:29-112]()

## Task Definition System (tasks.yml)

The release and packaging infrastructure is orchestrated through [dev/tasks/tasks.yml:1-886](), which defines 400+ distinct build tasks covering all combinations of:

- Language bindings (Python, R, Java, C#, Ruby)
- Platforms (Linux x86_64/aarch64, macOS Intel/ARM, Windows)
- Package types (wheels, binaries, Docker images)
- Distribution channels (PyPI, CRAN, Maven, apt, yum)

### Task Definition Structure

```mermaid
graph TB
    subgraph "Task Groups"
        Wheel["wheel group<br/>Python wheels"]
        RPkg["r-binary-packages<br/>R binaries"]
        Verify["verify-rc group<br/>Release verification"]
        Test["test group<br/>Integration tests"]
    end
    
    subgraph "Python Wheel Tasks"
        WheelLinux["wheel-manylinux-*-cp3*<br/>Linux wheels"]
        WheelMac["wheel-macos-*-cp3*<br/>macOS wheels"]
        WheelWin["wheel-windows-cp3*<br/>Windows wheels"]
    end
    
    subgraph "R Package Tasks"
        RWindows["r-libarrow-windows-x86_64"]
        RLinux["r-libarrow-linux-x86_64"]
        RMacArm["r-libarrow-darwin-arm64"]
        RMacIntel["r-libarrow-darwin-x86_64"]
    end
    
    subgraph "Verification Tasks"
        VerifySource["verify-rc-source-*<br/>Source verification"]
        VerifyBinary["Binary verification"]
        VerifyApt["verify-apt.sh"]
        VerifyYum["verify-yum.sh"]
    end
    
    Wheel --> WheelLinux
    Wheel --> WheelMac
    Wheel --> WheelWin
    
    RPkg --> RWindows
    RPkg --> RLinux
    RPkg --> RMacArm
    RPkg --> RMacIntel
    
    Verify --> VerifySource
    Verify --> VerifyBinary
    VerifyBinary --> VerifyApt
    VerifyBinary --> VerifyYum
```

**Task Definition Example** [dev/tasks/tasks.yml:188-200]():

```yaml
wheel-manylinux-2-28-cp310-cp310-amd64:
  ci: github
  template: python-wheels/github.linux.yml
  params:
    arch: "amd64"
    linux_wheel_kind: "manylinux"
    linux_wheel_version: "2-28"
    python_abi_tag: "cp310"
    python_version: "3.10"
    wheel_platform_tag: "manylinux_2_28_x86_64"
  artifacts:
    - pyarrow-{no_rc_version}-cp310-cp310-manylinux_2_28_x86_64.whl
```

Sources: [dev/tasks/tasks.yml:18-886]()

### Wheel Build Matrix

Python wheels are built for multiple combinations [dev/tasks/tasks.yml:174-243]():

| Platform | Architectures | Python Versions | ABI Tags |
|----------|---------------|-----------------|----------|
| manylinux 2.28 | x86_64, aarch64 | 3.10, 3.11, 3.12, 3.13, 3.14 | cp310, cp311, cp312, cp313, cp313t, cp314, cp314t |
| musllinux 1.2 | x86_64, aarch64 | 3.10, 3.11, 3.12, 3.13, 3.14 | Same as above |
| macOS 12+ | x86_64 (Intel), arm64 (Apple Silicon) | Same | Same |
| Windows | AMD64 | Same | Same |

The `cp313t` and `cp314t` tags indicate free-threaded Python builds.

Sources: [dev/tasks/tasks.yml:174-243]()

## Package Building and Distribution

Arrow produces distribution packages for multiple ecosystems. Each package type has specific build requirements and distribution channels.

### Python Wheels

Python wheels bundle pre-compiled Arrow C++ libraries with Python bindings. The build process is defined in `dev/tasks/python-wheels/`:

**Wheel Build Process:**

1. **C++ Library Build**: Compile Arrow C++ with vcpkg dependencies [cpp/cmake_modules/ThirdpartyToolchain.cmake:116-118]()
2. **Python Extension**: Build Cython extensions linking against bundled Arrow C++
3. **Platform-Specific Packaging**:
   - **Linux**: Use manylinux/musllinux Docker images for broad compatibility
   - **macOS**: Universal2 builds for Intel and ARM
   - **Windows**: MSVC-compiled binaries

**Key Configuration** [dev/tasks/tasks.yml:204-216]():

- `ARROW_JEMALLOC=ON` for Intel macOS, `OFF` for ARM (not supported)
- `vcpkg_arch` set appropriately per platform
- `macos_deployment_target=12.0` for modern macOS compatibility

Sources: [dev/tasks/tasks.yml:174-243]()

### Linux System Packages

Arrow provides native packages for Debian/Ubuntu (apt) and RHEL/CentOS/AlmaLinux (yum).

**Package Types:**

```mermaid
graph LR
    subgraph "APT Packages (Debian/Ubuntu)"
        AptSource["apache-arrow-apt-source<br/>Repository configuration"]
        LibArrow["libarrow2400<br/>Core runtime library"]
        LibArrowDev["libarrow-dev<br/>Development headers"]
        LibArrowGLib["libarrow-glib2400<br/>GLib bindings"]
        GirRepo["gir1.2-arrow-1.0<br/>GObject introspection"]
    end
    
    subgraph "YUM Packages (RHEL/AlmaLinux)"
        YumSource["apache-arrow-release<br/>Repository configuration"]
        Arrow2400Libs["arrow2400-libs<br/>Core runtime library"]
        ArrowDevel["arrow-devel<br/>Development headers"]
        ArrowGLib["arrow-glib2400-libs<br/>GLib bindings"]
    end
    
    AptSource --> LibArrow
    LibArrow --> LibArrowDev
    LibArrow --> LibArrowGLib
    LibArrowGLib --> GirRepo
    
    YumSource --> Arrow2400Libs
    Arrow2400Libs --> ArrowDevel
    Arrow2400Libs --> ArrowGLib
```

**Build Specifications:**

- **APT**: [dev/tasks/linux-packages/apache-arrow/debian/rules:1-150]() defines DEB package build
- **YUM**: [dev/tasks/linux-packages/apache-arrow/yum/arrow.spec.in:1-900]() defines RPM package build

Both use CMake builds with system dependencies where possible and bundled builds for unavailable dependencies [dev/tasks/linux-packages/apache-arrow/yum/arrow.spec.in:134-169]().

Sources: [dev/tasks/linux-packages/apache-arrow/debian/control.in:1-400](), [dev/tasks/linux-packages/apache-arrow/yum/arrow.spec.in:68-227]()

### R Binary Packages

R binaries are pre-compiled for Windows and macOS to avoid users needing C++ build tools. The build task [dev/tasks/tasks.yml:270-286]() produces:

- `r-libarrow-windows-x86_64-{version}.zip`: Pre-built Arrow C++ for Windows
- `r-libarrow-darwin-arm64-{version}.zip`: Pre-built Arrow C++ for macOS ARM
- `r-libarrow-darwin-x86_64-{version}.zip`: Pre-built Arrow C++ for macOS Intel
- `r-pkg__bin__windows__contrib__4.5__arrow_{version}.zip`: R package binary for Windows
- `r-pkg__bin__macosx__*__arrow_{version}.tgz`: R package binaries for macOS

The R package `configure` script detects and downloads appropriate pre-built binaries during installation.

Sources: [dev/tasks/tasks.yml:270-286]()

### Maven Artifacts

Java artifacts are published to Maven Central. The build uses Maven multi-module project structure with modules for:

- `arrow-vector`: In-memory columnar data structures
- `arrow-memory`: Memory management
- `arrow-flight`: Flight RPC implementation
- `arrow-jdbc`: JDBC integration
- And 20+ other modules

Sources: [dev/tasks/tasks.yml:260-268]()

## Release Process

The Arrow release process follows Apache Software Foundation guidelines with rigorous verification of both source and binary distributions.

### Release Preparation and Verification

```mermaid
graph TB
    Prepare["01-prepare.sh<br/>Update versions<br/>Create RC tag"]
    TasksYml["tasks.yml execution<br/>Build all artifacts"]
    
    subgraph "Source Verification"
        VerifyRC["verify-release-candidate.sh"]
        CppTest["test_and_install_cpp()"]
        PythonTest["test_python()"]
        GLibTest["test_glib()"]
        RubyTest["test_ruby()"]
        IntegrationTest["test_integration()"]
    end
    
    subgraph "Binary Verification"
        VerifyBinary["test_binary()<br/>Download and verify signatures"]
        VerifyApt["verify-apt.sh<br/>Test apt repositories"]
        VerifyYum["verify-yum.sh<br/>Test yum repositories"]
        VerifyWheels["test_wheels()<br/>Install and test wheels"]
    end
    
    subgraph "Distribution"
        Vote["PMC vote"]
        PublishPyPI["Publish to PyPI"]
        PublishCRAN["Publish to CRAN"]
        PublishMaven["Publish to Maven Central"]
        PublishLinux["Publish apt/yum repos"]
    end
    
    Prepare --> TasksYml
    TasksYml --> VerifyRC
    VerifyRC --> CppTest
    VerifyRC --> PythonTest
    VerifyRC --> GLibTest
    VerifyRC --> RubyTest
    VerifyRC --> IntegrationTest
    
    TasksYml --> VerifyBinary
    VerifyBinary --> VerifyApt
    VerifyBinary --> VerifyYum
    VerifyBinary --> VerifyWheels
    
    VerifyRC --> Vote
    VerifyBinary --> Vote
    Vote --> PublishPyPI
    Vote --> PublishCRAN
    Vote --> PublishMaven
    Vote --> PublishLinux
```

### Source Verification Workflow

The [dev/release/verify-release-candidate.sh:1-1100]() script performs comprehensive source verification:

1. **Source Acquisition** [dev/release/verify-release-candidate.sh:709-774]():
   - Download source tarball from Apache dist server
   - Verify GPG signatures
   - Verify SHA256 and SHA512 checksums

2. **C++ Build and Test** [dev/release/verify-release-candidate.sh:444-535]():
   - Configure CMake with extensive feature flags
   - Build Arrow C++ libraries
   - Run CTest suite with `--label-regex unittest`

3. **Python Build and Test** [dev/release/verify-release-candidate.sh:537-610]():
   - Build PyArrow with `pip install -e`
   - Verify all optional extensions import correctly
   - Run pytest suite

4. **C GLib and Ruby Tests** [dev/release/verify-release-candidate.sh:612-682]():
   - Build GLib bindings with Meson
   - Run Ruby test suites for Red Arrow packages

5. **Integration Tests** [dev/release/verify-release-candidate.sh:685-707]():
   - Test IPC format compatibility
   - Test Flight RPC across languages
   - Test C Data Interface

Sources: [dev/release/verify-release-candidate.sh:444-826]()

### Binary Verification Workflow

Binary verification tests actual distribution packages:

**APT Repository Verification** [dev/release/verify-apt.sh:1-400]():

```bash
# Test on multiple Debian/Ubuntu versions
for target in "debian:bookworm" "ubuntu:jammy" "ubuntu:noble"; do
  docker run --rm --volume "${ARROW_DIR}":/arrow:delegated \
    "${target}" /arrow/dev/release/verify-apt.sh "${VERSION}" "rc"
done
```

**YUM Repository Verification** [dev/release/verify-yum.sh:1-300]():

```bash
# Test on multiple RHEL-based distributions
for target in "almalinux:10" "almalinux:9" "amazonlinux:2023"; do
  docker run --rm --volume "${ARROW_DIR}":/arrow:delegated \
    "${target}" /arrow/dev/release/verify-yum.sh "${VERSION}" "rc"
done
```

**Wheel Verification**:
- Install wheels in clean virtualenvs
- Import pyarrow and all optional modules
- Run basic functionality tests

Sources: [dev/release/verify-apt.sh:20-259](), [dev/release/verify-yum.sh:20-310](), [dev/release/verify-release-candidate.sh:847-950]()

### Release Artifact Management

The [dev/release/binary-task.rb:1-1300]() Ruby script manages binary artifact uploads to Apache Artifactory and Maven staging repositories. It uses thread pools to parallelize operations while respecting rate limits:

**Thread Pool Configuration** [dev/release/binary-task.rb:38-82]():

- **Artifactory uploads**: 6 concurrent workers
- **Maven repository**: 4 concurrent workers (ASF infra policy)
- **GPG signing**: 2 concurrent workers (gpg-agent limitations)

**Progress Reporting** [dev/release/binary-task.rb:84-256]():

The `ProgressReporter` class provides real-time feedback during multi-artifact operations, showing elapsed time, remaining time, throughput, and percentage complete.

Sources: [dev/release/binary-task.rb:35-256]()

## Development Workflow

### Local Development Build

**Minimal C++ build**:

```bash
cd cpp
mkdir build
cd build
cmake .. -DCMAKE_BUILD_TYPE=Debug \
         -DARROW_COMPUTE=ON \
         -DARROW_DATASET=ON \
         -DARROW_BUILD_TESTS=ON
cmake --build . -j8
ctest --output-on-failure
```

**Python development build**:

```bash
# Build C++ first, then:
cd python
export PYARROW_WITH_PARQUET=1
export PYARROW_WITH_DATASET=1
pip install -e . --no-build-isolation
pytest pyarrow
```

**R development build**:

```bash
cd r
R CMD INSTALL .
# Or for development:
R CMD build .
R CMD check arrow_*.tar.gz
```

Sources: [ci/scripts/cpp_build.sh:178-260]()

### Using Docker for Development

The project provides Docker Compose configurations for reproducible development environments:

```bash
# Build and enter a development environment
docker compose build ubuntu-cpp
docker compose run --rm ubuntu-cpp

# Run specific CI tasks
docker compose run --rm conda-python
```

Environment variables are configured in [.env:1-110]() and can be overridden.

Sources: [.env:1-110]()

### CMake Presets

Arrow provides CMake presets for common configurations in [cpp/CMakePresets.json:1-600](). Use these for standardized builds:

```bash
# List available presets
cmake --list-presets

# Use a preset
cmake --preset=ninja-debug-minimal
cmake --build --preset=ninja-debug-minimal

# Example presets:
# - ninja-debug-minimal: Minimal debug build
# - ninja-release: Optimized release build  
# - ninja-debug-emscripten: WebAssembly build
```

Sources: [cpp/CMakePresets.json:8-100]()

### Compiler and Tool Configuration

**Compiler Caching**:

The build system supports ccache and sccache for faster rebuilds [cpp/CMakeLists.txt:244-285]():

```bash
cmake -DARROW_USE_CCACHE=ON ..
# OR set environment
export CMAKE_C_COMPILER_LAUNCHER=ccache
export CMAKE_CXX_COMPILER_LAUNCHER=ccache
```

**Unity Builds**:

Enable unity builds for faster compilation [cpp/CMakeLists.txt:174-175]():

```bash
cmake -DCMAKE_UNITY_BUILD=ON ..
```

Sources: [cpp/CMakeLists.txt:244-285]()

---

